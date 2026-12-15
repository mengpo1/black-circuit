"""Shared model for the governance checks: findings, policy, records, git access."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

from . import frontmatter

ERROR = "error"
WARNING = "warning"
INFO = "info"

# Front-matter fields that may evolve along a record's life cycle without
# changing the decision itself. Every other field is frozen once the record
# reaches a protected status (see accepted.lock.json).
MUTABLE_FIELDS = {
    "status",
    "verification",
    "validated_by",
    "validation_date",
    "closed_date",
    "superseded_by",
    "reason",
    "report",
    "review",
}


@dataclasses.dataclass(frozen=True, order=True)
class Finding:
    code: str
    path: str
    message: str
    severity: str = ERROR

    def as_dict(self) -> dict[str, str]:
        return dataclasses.asdict(self)

    def render(self) -> str:
        return f"[{self.severity.upper():7}] {self.code} {self.path or '-'} : {self.message}"


@dataclasses.dataclass
class Record:
    prefix: str
    rid: str
    path: str  # posix, relative to root
    meta: dict[str, object]
    body: str

    @property
    def status(self) -> str:
        value = self.meta.get("status", "")
        return value if isinstance(value, str) else ""

    def list_field(self, key: str) -> list[str]:
        value = self.meta.get(key, [])
        if isinstance(value, str):
            return [value] if value else []
        return list(value)  # type: ignore[arg-type]

    def str_field(self, key: str) -> str:
        value = self.meta.get(key, "")
        return value if isinstance(value, str) else ""


def frozen_digest(meta: dict[str, object], body: str) -> str:
    """Digest of the frozen part of a record (body + non-mutable fields)."""
    frozen = {k: v for k, v in meta.items() if k not in MUTABLE_FIELDS}
    payload = json.dumps(frozen, sort_keys=True, ensure_ascii=False)
    norm_body = body.replace("\r\n", "\n").strip()
    data = (payload + "\n---\n" + norm_body + "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()


class Git:
    """Thin read-only wrapper around the git CLI. Never writes."""

    def __init__(self, root: Path):
        self.root = root

    def _run(self, *args: str) -> str | None:
        try:
            out = subprocess.run(
                ["git", "-C", str(self.root), "-c", "core.quotepath=off", *args],
                capture_output=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError):
            return None
        return out.stdout.decode("utf-8", errors="surrogateescape")

    def available(self) -> bool:
        return self._run("rev-parse", "--is-inside-work-tree") is not None

    def merge_base(self, base: str) -> str | None:
        out = self._run("merge-base", base, "HEAD")
        return out.strip() if out else None

    def is_ancestor(self, base: str) -> bool:
        return self._run("merge-base", "--is-ancestor", base, "HEAD") is not None

    def changed_files(self, base: str) -> list[str] | None:
        mb = self.merge_base(base)
        if mb is None:
            return None
        diff = self._run("diff", "-z", "--name-only", "--no-renames", mb)
        others = self._run("ls-files", "-z", "--others", "--exclude-standard")
        if diff is None or others is None:
            return None
        return sorted({f for f in (diff + others).split("\0") if f})

    def show(self, base: str, path: str) -> str | None:
        mb = self.merge_base(base)
        if mb is None:
            return None
        return self._run("show", f"{mb}:{path}")

    def list_tree(self, base: str) -> list[str] | None:
        mb = self.merge_base(base)
        if mb is None:
            return None
        out = self._run("ls-tree", "-r", "-z", "--name-only", mb)
        return [f for f in out.split("\0") if f] if out is not None else None

    def tracked_and_untracked(self) -> list[str] | None:
        out = self._run("ls-files", "-z", "--cached", "--others", "--exclude-standard")
        return sorted({f for f in out.split("\0") if f}) if out is not None else None

    def current_branch(self) -> str | None:
        out = self._run("rev-parse", "--abbrev-ref", "HEAD")
        return out.strip() if out else None


class Context:
    def __init__(self, root: Path, policy: dict, base: str | None = None,
                 branch: str | None = None, lot: str | None = None, audit: bool = False):
        self.root = root
        self.audit = audit
        self.policy = policy
        self.base = base
        self.branch = branch
        self.lot = lot
        self.git = Git(root)
        self._records: list[Record] | None = None
        self._record_errors: list[Finding] = []

    # ---- paths ---------------------------------------------------------
    def rel(self, path: Path) -> str:
        return PurePosixPath(path.relative_to(self.root).as_posix()).as_posix()

    def read(self, rel: str) -> str | None:
        path = self.root / rel
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None

    def excluded(self, rel: str) -> bool:
        return any(rel == d or rel.startswith(d.rstrip("/") + "/")
                   for d in self.policy.get("scan_exclude_dirs", []))

    def markdown_files(self) -> list[str]:
        files = []
        for path in sorted(self.root.rglob("*.md")):
            rel = self.rel(path)
            if rel.split("/")[0] == ".git" or self.excluded(rel):
                continue
            files.append(rel)
        return files

    # ---- identifiers ---------------------------------------------------
    def id_regex(self) -> re.Pattern[str]:
        alts = "|".join(self.policy["id_patterns"].values())
        return re.compile(r"(?<![A-Za-z0-9-])(" + alts + r")(?![A-Za-z0-9])")

    def prefix_of(self, rid: str) -> str | None:
        for prefix, pattern in self.policy["id_patterns"].items():
            if re.fullmatch(pattern, rid):
                return prefix
        return None

    # ---- records -------------------------------------------------------
    def records(self) -> list[Record]:
        if self._records is None:
            self._records, self._record_errors = self._load_records()
        return self._records

    def record_errors(self) -> list[Finding]:
        self.records()
        return self._record_errors

    def record_map(self) -> dict[str, Record]:
        result: dict[str, Record] = {}
        for rec in self.records():
            result.setdefault(rec.rid, rec)
        return result

    def _load_records(self) -> tuple[list[Record], list[Finding]]:
        records: list[Record] = []
        errors: list[Finding] = []
        for prefix, reg in sorted(self.policy["registries"].items()):
            directory = self.root / reg["dir"]
            if not directory.is_dir():
                continue
            for path in sorted(directory.glob("*.md")):
                rel = self.rel(path)
                if path.name == "README.md":
                    continue
                text = self.read(rel)
                if text is None:
                    errors.append(Finding("REG001", rel, "fichier illisible (UTF-8 attendu)"))
                    continue
                try:
                    meta, body = frontmatter.parse(text)
                except frontmatter.FrontMatterError as exc:
                    errors.append(Finding("REG001", rel, f"en-tête invalide : {exc}"))
                    continue
                rid = meta.get("id")
                if not isinstance(rid, str) or not rid:
                    errors.append(Finding("REG002", rel, "champ 'id' absent"))
                    continue
                records.append(Record(prefix, rid, rel, meta, body))
        return records, errors

    def parse_record_text(self, prefix: str, rel: str, text: str) -> Record | None:
        try:
            meta, body = frontmatter.parse(text)
        except frontmatter.FrontMatterError:
            return None
        rid = meta.get("id")
        if not isinstance(rid, str):
            return None
        return Record(prefix, rid, rel, meta, body)

    def base_records(self) -> dict[str, Record] | None:
        """Records as they were at the merge base, or None without --base."""
        if not self.base:
            return None
        tree = self.git.list_tree(self.base)
        if tree is None:
            return None
        result: dict[str, Record] = {}
        for prefix, reg in self.policy["registries"].items():
            d = reg["dir"].rstrip("/") + "/"
            for rel in tree:
                if not rel.startswith(d) or "/" in rel[len(d):] or not rel.endswith(".md"):
                    continue
                if rel.endswith("/README.md"):
                    continue
                text = self.git.show(self.base, rel)
                if text is None:
                    continue
                rec = self.parse_record_text(prefix, rel, text)
                if rec is not None:
                    result.setdefault(rec.rid, rec)
        return result

    # ---- status helpers -----------------------------------------------
    def decided(self, status: str) -> bool:
        return status in self.policy["statuses"]["decided"]

    def status_rank(self, status: str) -> int | None:
        order = self.policy["statuses"]["order"]
        return order.index(status) if status in order else None


def load_policy(root: Path) -> dict:
    path = root / "tools" / "governance" / "policy.json"
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)
