"""Governance checks. Each check takes a Context and returns a list of Findings.

Codes are stable: tests and documentation refer to them. See
docs/testing/governance-checks.md for the purpose and the limits of each check.
"""

from __future__ import annotations

import fnmatch
import json
import math
import re
from collections import Counter
from pathlib import PurePosixPath

from . import frontmatter
from .core import ERROR, INFO, WARNING, Context, Finding, Record, frozen_digest

LOCK_PATH = "tools/governance/accepted.lock.json"
POLICY_PATH = "tools/governance/policy.json"


# --------------------------------------------------------------------------
# DOC — required documents, directories, relative links
# --------------------------------------------------------------------------
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def check_documents(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for rel in ctx.policy["required_files"]:
        if not (ctx.root / rel).is_file():
            out.append(Finding("DOC001", rel, "document obligatoire absent"))
        elif not (ctx.read(rel) or "").strip():
            out.append(Finding("DOC001", rel, "document obligatoire vide"))
    for rel in ctx.policy["required_dirs"]:
        if not (ctx.root / rel).is_dir():
            out.append(Finding("DOC002", rel, "répertoire obligatoire absent"))
    for prefix, reg in sorted(ctx.policy["registries"].items()):
        readme = reg["dir"].rstrip("/") + "/README.md"
        if not (ctx.root / readme).is_file():
            out.append(Finding("DOC002", readme, f"index du registre {prefix} absent"))
    for rel in ctx.markdown_files():
        text = ctx.read(rel) or ""
        in_fence = False
        for line in text.splitlines():
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (PurePosixPath(rel).parent / path_part).as_posix()
                if path_part.startswith("/"):
                    resolved = path_part.lstrip("/")
                if not (ctx.root / resolved).exists():
                    out.append(Finding("DOC003", rel, f"lien relatif cassé : {target}"))
    return out


# --------------------------------------------------------------------------
# AGT — agent profiles
# --------------------------------------------------------------------------
def _split_tools(value: object) -> list[str]:
    if isinstance(value, list):
        items = value
    elif isinstance(value, str):
        items = value.split(",")
    else:
        return []
    return [re.sub(r"\(.*\)$", "", t.strip()) for t in items if t.strip()]


def check_agents(ctx: Context) -> list[Finding]:
    cfg = ctx.policy["agents"]
    out: list[Finding] = []
    directory = ctx.root / cfg["dir"]
    roster = {entry["name"]: entry for entry in cfg["roster"]}
    ids = Counter(entry["id"] for entry in cfg["roster"])
    for rid, count in ids.items():
        if count > 1:
            out.append(Finding("AGT010", "tools/governance/policy.json", f"identifiant d'agent {rid} dupliqué dans la liste de référence"))
    seen: dict[str, str] = {}
    files = sorted(directory.glob("*.md")) if directory.is_dir() else []
    for path in files:
        rel = ctx.rel(path)
        text = ctx.read(rel)
        if text is None:
            out.append(Finding("AGT003", rel, "profil illisible"))
            continue
        try:
            meta, body = frontmatter.parse(text)
        except frontmatter.FrontMatterError as exc:
            out.append(Finding("AGT003", rel, f"en-tête invalide : {exc}"))
            continue
        for key in ("name", "description", "model", "effort"):
            if not isinstance(meta.get(key), str) or not meta.get(key):
                out.append(Finding("AGT004", rel, f"champ obligatoire '{key}' absent ou vide"))
        name = meta.get("name") if isinstance(meta.get("name"), str) else ""
        if not name:
            continue
        if name in seen:
            out.append(Finding("AGT010", rel, f"nom '{name}' déjà utilisé par {seen[name]}"))
        seen[name] = rel
        if path.stem != name:
            out.append(Finding("AGT009", rel, f"le nom de fichier ne correspond pas au champ name '{name}'"))
        entry = roster.get(name)
        if entry is None:
            out.append(Finding("AGT002", rel, f"profil '{name}' absent de la liste de référence"))
            continue
        model, effort = meta.get("model"), meta.get("effort")
        if model not in cfg["allowed_models"]:
            out.append(Finding("AGT005", rel, f"modèle '{model}' non autorisé ({', '.join(cfg['allowed_models'])})"))
        elif model != entry["model"]:
            out.append(Finding("AGT005", rel, f"modèle '{model}' différent de la référence '{entry['model']}'"))
        if effort not in cfg["allowed_efforts"]:
            out.append(Finding("AGT006", rel, f"effort '{effort}' non autorisé"))
        elif effort != entry["effort"]:
            out.append(Finding("AGT006", rel, f"effort '{effort}' différent de la référence '{entry['effort']}'"))
        if not body.lstrip().startswith("# " + entry["id"]):
            out.append(Finding("AGT009", rel, f"le titre du profil doit commencer par '# {entry['id']}'"))
        headings = {h.strip().lower() for h in re.findall(r"^## +(.+)$", body, re.M)}
        for section in cfg["required_sections"]:
            if not any(h.startswith(section.lower()) for h in headings):
                out.append(Finding("AGT007", rel, f"section obligatoire '## {section}' absente"))
        if entry.get("readonly"):
            tools = _split_tools(meta.get("tools"))
            denied = set(_split_tools(meta.get("disallowedTools")))
            missing = [t for t in cfg["write_tools"] if t not in denied]
            granted = [t for t in tools if t not in cfg["readonly_allowed_tools"]]
            if not tools:
                out.append(Finding("AGT008", rel, "profil en lecture seule : liste 'tools' explicite obligatoire"))
            if missing:
                out.append(Finding("AGT008", rel, f"profil en lecture seule : disallowedTools doit contenir {', '.join(missing)}"))
            if granted:
                out.append(Finding("AGT008", rel, f"profil en lecture seule : outils hors liste blanche ({', '.join(granted)})"))
            if meta.get("permissionMode") != "plan":
                out.append(Finding("AGT008", rel, "profil en lecture seule : permissionMode doit valoir 'plan'"))
    for name, entry in sorted(roster.items()):
        if name not in seen:
            out.append(Finding("AGT001", f"{cfg['dir']}/{name}.md", f"profil {entry['id']} ({entry['role']}) absent"))
    return out


# --------------------------------------------------------------------------
# INS — instruction coherence
# --------------------------------------------------------------------------
def _roster_rows(text: str) -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    for line in text.splitlines():
        m = re.match(r"^\|\s*(A[0-9]{2})\s*\|(.*)\|\s*$", line)
        if m:
            rows.setdefault(m.group(1), [c.strip() for c in m.group(2).split("|")])
    return rows


def check_instructions(ctx: Context) -> list[Finding]:
    cfg = ctx.policy["instructions"]
    out: list[Finding] = []
    rules_text = ctx.read(cfg["rules_file"]) or ""
    rule_ids = re.findall(r"^###\s+(" + cfg["rule_pattern"] + r")\b", rules_text, re.M)
    dup = [r for r, c in Counter(rule_ids).items() if c > 1]
    for rid in dup:
        out.append(Finding("INS005", cfg["rules_file"], f"règle {rid} définie plusieurs fois"))
    if not rule_ids:
        out.append(Finding("INS005", cfg["rules_file"], "aucune règle '### Rxx' trouvée"))
    known = set(rule_ids)
    ref_re = re.compile(r"(?<![A-Za-z0-9])(" + cfg["rule_pattern"] + r")(?![A-Za-z0-9])")
    instruction_files = ["AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md"]
    agent_dir = ctx.root / ctx.policy["agents"]["dir"]
    if agent_dir.is_dir():
        instruction_files += [ctx.rel(p) for p in sorted(agent_dir.glob("*.md"))]
    for rel in instruction_files:
        text = ctx.read(rel)
        if text is None:
            continue
        for rid in sorted(set(ref_re.findall(text))):
            if rid not in known:
                out.append(Finding("INS002", rel, f"référence à une règle inexistante {rid}"))
    for rel in cfg["must_reference_all_rules"]:
        text = ctx.read(rel) or ""
        found = set(ref_re.findall(text))
        for rid in sorted(known - found):
            out.append(Finding("INS003", rel, f"la règle {rid} n'est pas reprise"))
    claude = ctx.read("CLAUDE.md") or ""
    if not re.search(r"^" + re.escape(cfg["claude_md_must_import"]) + r"\s*$", claude, re.M):
        out.append(Finding("INS001", "CLAUDE.md", f"doit importer {cfg['claude_md_must_import']} sur une ligne dédiée"))
    roster = {e["id"]: e for e in ctx.policy["agents"]["roster"]}
    for rel in cfg["roster_tables"]:
        text = ctx.read(rel)
        if text is None:
            continue
        rows = _roster_rows(text)
        for aid in sorted(set(roster) - set(rows)):
            out.append(Finding("INS004", rel, f"agent {aid} absent du tableau de l'équipe"))
        for aid in sorted(set(rows) - set(roster)):
            out.append(Finding("INS004", rel, f"agent {aid} inconnu dans le tableau de l'équipe"))
        for aid, cells in sorted(rows.items()):
            if aid not in roster:
                continue
            lowered = [c.lower() for c in cells]
            entry = roster[aid]
            if entry["model"] not in lowered or entry["effort"] not in lowered:
                out.append(Finding("INS004", rel, f"agent {aid} : modèle/effort attendus {entry['model']}/{entry['effort']}"))
    return out


# --------------------------------------------------------------------------
# REG — registry records: format and uniqueness
# --------------------------------------------------------------------------
def check_registries(ctx: Context) -> list[Finding]:
    out = list(ctx.record_errors())
    seen: dict[str, str] = {}
    required = ctx.policy["record_required_fields"]
    for rec in ctx.records():
        pattern = ctx.policy["id_patterns"][rec.prefix]
        if not re.fullmatch(pattern, rec.rid):
            actual = ctx.prefix_of(rec.rid)
            if actual:
                out.append(Finding("REG006", rec.path, f"{rec.rid} rangé dans le registre {rec.prefix}"))
            else:
                out.append(Finding("REG003", rec.path, f"identifiant '{rec.rid}' hors format {pattern}"))
        name = PurePosixPath(rec.path).name
        if not (name == rec.rid + ".md" or name.startswith(rec.rid + "-")):
            out.append(Finding("REG004", rec.path, f"le nom de fichier doit commencer par {rec.rid}"))
        if rec.rid in seen:
            out.append(Finding("REG005", rec.path, f"identifiant {rec.rid} déjà utilisé par {seen[rec.rid]}"))
        else:
            seen[rec.rid] = rec.path
        fields = required + ctx.policy["registry_required_fields"].get(rec.prefix, [])
        for key in fields:
            if key not in rec.meta:
                out.append(Finding("REG002", rec.path, f"champ obligatoire '{key}' absent"))
        date = rec.str_field("date")
        if date and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
            out.append(Finding("REG002", rec.path, f"date '{date}' hors format AAAA-MM-JJ"))
    # Registry indexes (README.md) list every record with its current status.
    by_prefix: dict[str, list[Record]] = {}
    for rec in ctx.records():
        by_prefix.setdefault(rec.prefix, []).append(rec)
    statuses = set(ctx.policy["statuses"]["order"]) | set(ctx.policy["statuses"]["side"])
    for prefix, reg in sorted(ctx.policy["registries"].items()):
        index = reg["dir"].rstrip("/") + "/README.md"
        text = ctx.read(index)
        if text is None:
            continue
        rows: dict[str, str] = {}
        for line in text.splitlines():
            m = re.match(r"^\|\s*\[([A-Z]{3}-[0-9A-Z]+)\]\([^)]*\)\s*\|(.*)\|\s*$", line)
            if m:
                cells = [c.strip().strip("`") for c in m.group(2).split("|")]
                rows[m.group(1)] = next((c for c in reversed(cells) if c in statuses), "")
        for rec in by_prefix.get(prefix, []):
            if rec.rid not in rows:
                out.append(Finding("REG008", index, f"{rec.rid} absent de l'index du registre"))
            elif rows[rec.rid] != rec.status:
                out.append(Finding("REG008", index, f"{rec.rid} indiqué '{rows[rec.rid]}' alors que son statut est '{rec.status}'"))
        known = {r.rid for r in by_prefix.get(prefix, [])}
        for rid in sorted(set(rows) - known):
            out.append(Finding("REG008", index, f"{rid} listé dans l'index sans enregistrement"))
    # Stray markdown files inside registry directories.
    for prefix, reg in sorted(ctx.policy["registries"].items()):
        directory = ctx.root / reg["dir"]
        if not directory.is_dir():
            continue
        for path in sorted(directory.iterdir()):
            if path.is_dir():
                out.append(Finding("REG007", ctx.rel(path), "sous-répertoire non prévu dans un registre", WARNING))
            elif path.suffix != ".md":
                out.append(Finding("REG007", ctx.rel(path), "fichier non Markdown dans un registre"))
    return out


# --------------------------------------------------------------------------
# REF — cross references
# --------------------------------------------------------------------------
REF_FIELDS = ("refs", "depends_on", "authorizes", "superseded_by", "supersedes")


def check_references(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    known = set(ctx.record_map())
    reserved = set(ctx.policy.get("reserved_ids", {}))
    id_re = ctx.id_regex()
    for rel in ctx.markdown_files():
        text = ctx.read(rel) or ""
        for rid in sorted(set(id_re.findall(text))):
            if rid not in known and rid not in reserved:
                out.append(Finding("REF001", rel, f"référence à {rid}, absent des registres"))
    for rec in ctx.records():
        for field in REF_FIELDS:
            for target in rec.list_field(field):
                if ctx.prefix_of(target) is None:
                    out.append(Finding("REF002", rec.path, f"{field} : '{target}' n'est pas un identifiant valide"))
                elif target not in known:
                    out.append(Finding("REF002", rec.path, f"{field} : {target} absent des registres"))
                elif target == rec.rid:
                    out.append(Finding("REF002", rec.path, f"{field} : auto-référence"))
        report = rec.str_field("report")
        if report and not (ctx.root / report).is_file():
            out.append(Finding("REF003", rec.path, f"rapport '{report}' introuvable"))
    return out


# --------------------------------------------------------------------------
# STA — status coherence
# --------------------------------------------------------------------------
def check_statuses(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    pol = ctx.policy
    owner = pol["owner"]
    records = ctx.record_map()
    for rec in ctx.records():
        reg = pol["registries"][rec.prefix]
        allowed = pol["statuses"]["per_registry"][rec.prefix]
        status = rec.status
        if status not in allowed:
            out.append(Finding("STA001", rec.path, f"statut '{status}' invalide pour {rec.prefix} ({', '.join(allowed)})"))
            continue
        if status in pol["statuses"]["requires_reason"] and not rec.str_field("reason"):
            out.append(Finding("STA002", rec.path, f"statut '{status}' sans champ 'reason'"))
        decided = ctx.decided(status) or (status == "remplacee")
        if decided:
            if not rec.str_field("decided_by") or not rec.str_field("decision_date"):
                out.append(Finding("STA003", rec.path, f"statut '{status}' sans 'decided_by' et 'decision_date' : une proposition n'est pas une décision"))
            elif reg.get("acceptance_requires_owner") and rec.str_field("decided_by") != owner:
                out.append(Finding("STA004", rec.path, f"seul le propriétaire ({owner}) peut accepter un enregistrement {rec.prefix}"))
        rank = ctx.status_rank(status)
        validated_rank = ctx.status_rank("validee")
        if rank is not None and validated_rank is not None and rank >= validated_rank and "validee" in allowed:
            if rec.str_field("validated_by") != owner or not rec.str_field("validation_date"):
                out.append(Finding("STA005", rec.path, f"validation manuelle sans 'validated_by: {owner}' et 'validation_date'"))
        verified_rank = ctx.status_rank("verifiee")
        if rank is not None and verified_rank is not None and rank >= verified_rank and "verifiee" in allowed:
            if not rec.str_field("verification"):
                out.append(Finding("STA006", rec.path, "statut vérifié sans preuve 'verification' (commande, run CI)"))
        if decided:
            for dep in rec.list_field("depends_on"):
                target = records.get(dep)
                if target is not None and not ctx.decided(target.status):
                    out.append(Finding("STA007", rec.path, f"décision fondée sur {dep} au statut '{target.status}' (non décidé)"))
        if status == "remplacee" and not rec.list_field("superseded_by"):
            out.append(Finding("STA010", rec.path, "statut 'remplacee' sans 'superseded_by'"))
        if rec.prefix == "ANO" and rec.str_field("severity") not in pol["severities"]:
            out.append(Finding("STA009", rec.path, f"sévérité invalide ({', '.join(pol['severities'])})"))
        if rec.prefix == "RSK":
            for key in ("probability", "impact"):
                if rec.str_field(key) not in pol["levels"]:
                    out.append(Finding("STA009", rec.path, f"{key} invalide ({', '.join(pol['levels'])})"))
    if not ctx.base:
        return out
    errors = base_error(ctx, "statuses")
    if errors:
        return out + errors
    base = ctx.base_records() or {}
    terminal = set(pol["statuses"]["terminal"])
    grants = owner_authorizations(ctx, base)
    granted = set().union(*grants.values()) if grants else set()
    for rid, old in sorted(base.items()):
        new = records.get(rid)
        if new is None:
            if ctx.decided(old.status) or old.status in terminal:
                out.append(Finding("STA008", old.path, f"{rid} ({old.status}) supprimé : un enregistrement décidé ne se supprime pas"))
            continue
        if old.status == new.status:
            continue
        if old.status in terminal:
            out.append(Finding("STA008", new.path, f"{rid} : statut terminal '{old.status}' modifié en '{new.status}'"))
            continue
        o, n = ctx.status_rank(old.status), ctx.status_rank(new.status)
        if o is not None and n is not None and n < o:
            out.append(Finding("STA008", new.path, f"{rid} : régression de statut '{old.status}' -> '{new.status}'"))
        if old.status == "reportee" and new.status not in ("proposition", "etude", "abandonnee"):
            out.append(Finding("STA008", new.path, f"{rid} : un enregistrement reporté reprend en 'proposition' ou 'etude'"))
        protected = pol["registries"][new.prefix].get("protected")
        if (protected and (ctx.decided(old.status)) and new.status in ("reportee", "abandonnee", "remplacee")
                and rid not in granted):
            out.append(Finding("STA011", new.path, f"{rid} : '{old.status}' -> '{new.status}' exige un ARB accepté par le propriétaire sur la base"))
    # Decisions made in this change are listed for the owner's review (R05, R15).
    owner_only = ("validee", "cloturee")
    for rid, new in sorted(records.items()):
        old = base.get(rid)
        if old is not None and old.status == new.status:
            for key in ("decided_by", "validated_by"):
                if new.str_field(key) == owner and old.str_field(key) != owner:
                    out.append(Finding("DEC001", new.path, f"{rid} : {key} passé au propriétaire — à confirmer par le propriétaire avant fusion", WARNING))
            continue
        protected = pol["registries"][new.prefix].get("protected")
        flagged = (ctx.decided(new.status) or new.status in ("remplacee", "reportee", "abandonnee")) if protected \
            else (new.status in owner_only or new.str_field("decided_by") == owner or new.str_field("validated_by") == owner)
        if flagged:
            before = old.status if old else "nouveau"
            out.append(Finding("DEC001", new.path, f"{rid} : {before} -> {new.status} — à confirmer par le propriétaire avant fusion", WARNING))
    for rid, new in sorted(records.items()):
        if new.prefix == "ARB" and new.list_field("authorizes"):
            old = base.get(rid)
            if old is None or old.list_field("authorizes") != new.list_field("authorizes") or old.status != new.status:
                out.append(Finding("DEC002", new.path, f"{rid} autorise la modification de {', '.join(new.list_field('authorizes'))} — à confirmer par le propriétaire", WARNING))
    return out


# --------------------------------------------------------------------------
# TRC — decision traceability
# --------------------------------------------------------------------------
def check_traceability(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for rec in ctx.records():
        refs = rec.list_field("refs")
        prefixes = {ctx.prefix_of(r) for r in refs}
        if rec.prefix in ("ADR", "MEC") and ctx.decided(rec.status):
            if not prefixes & {"LOT", "ARB"}:
                out.append(Finding("TRC001", rec.path, "décision sans référence à un mandat (LOT) ou un arbitrage (ARB)"))
        if rec.prefix == "MEC" and ctx.decided(rec.status) and "ARB" not in prefixes:
            out.append(Finding("TRC002", rec.path, "mécanique acceptée sans arbitrage fonctionnel explicite (ARB)"))
        if rec.prefix in ("ANO", "EXP") and "LOT" not in prefixes:
            out.append(Finding("TRC003", rec.path, f"{rec.prefix} sans référence au lot concerné"))
        if rec.prefix == "ARB" and ctx.decided(rec.status) and not rec.str_field("decision"):
            out.append(Finding("TRC004", rec.path, "arbitrage accepté sans champ 'decision' résumant la réponse"))
    return out


# --------------------------------------------------------------------------
# LCK — accepted records are immutable
# --------------------------------------------------------------------------
def _load_lock(text: str | None) -> dict[str, dict] | None:
    if text is None:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    entries = data.get("entries") if isinstance(data, dict) else None
    return entries if isinstance(entries, dict) else None


def protected_records(ctx: Context, previous: dict | None = None) -> list[Record]:
    """Records of protected registries that are decided, or that were locked
    once (a locked record stays locked whatever its later status)."""
    previous = previous or {}
    return [r for r in ctx.records()
            if r.rid in previous
            or (ctx.policy["registries"][r.prefix].get("protected")
                and (ctx.decided(r.status) or r.status == "remplacee"))]


def compute_lock(ctx: Context, previous: dict | None = None) -> dict[str, dict]:
    previous = previous or {}
    result: dict[str, dict] = {}
    for r in sorted(protected_records(ctx, previous), key=lambda r: r.rid):
        entry: dict = {"path": r.path, "sha256": frozen_digest(r.meta, r.body)}
        history = previous.get(r.rid, {}).get("authorizations")
        if history:
            entry["authorizations"] = list(history)
        result[r.rid] = entry
    return result


def owner_authorizations(ctx: Context, records: dict[str, Record] | None) -> dict[str, set[str]]:
    """ARB id -> IDs it authorizes, for ARBs at status 'acceptee' decided by the owner."""
    result: dict[str, set[str]] = {}
    for rec in (records or {}).values():
        if (rec.prefix == "ARB" and rec.status == "acceptee"
                and rec.str_field("decided_by") == ctx.policy["owner"]):
            result[rec.rid] = set(rec.list_field("authorizes"))
    return result


def base_error(ctx: Context, check: str) -> list[Finding]:
    if ctx.base and ctx.git.merge_base(ctx.base) is None:
        return [Finding("BAS001", "", f"{check} : base '{ctx.base}' introuvable, contrôles différentiels impossibles")]
    if ctx.base and ctx.audit and not ctx.git.is_ancestor(ctx.base):
        return [Finding("BAS002", "", f"{check} : base '{ctx.base}' non ancêtre de HEAD : historique de main réécrit (R12)")]
    return []


def check_lock(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    lock = _load_lock(ctx.read(LOCK_PATH))
    if lock is None:
        return [Finding("LCK005", LOCK_PATH, "fichier de verrou absent ou invalide")]
    records = ctx.record_map()
    current = compute_lock(ctx, lock)
    for rid, entry in sorted(current.items()):
        if rid not in lock:
            out.append(Finding("LCK001", entry["path"], f"{rid} décidé mais absent du verrou (python3 tools/governance/check.py lock)"))
        elif lock[rid].get("sha256") != entry["sha256"]:
            out.append(Finding("LCK002", entry["path"], f"{rid} : contenu figé modifié depuis son acceptation"))
    for rid in sorted(set(lock) - set(records)):
        out.append(Finding("LCK004", LOCK_PATH, f"entrée {rid} sans enregistrement correspondant"))
    if not ctx.base:
        return out
    errors = base_error(ctx, "lock")
    if errors:
        return out + errors
    base_lock = _load_lock(ctx.git.show(ctx.base, LOCK_PATH)) or {}
    grants = owner_authorizations(ctx, ctx.base_records())
    for rid in sorted(set(lock) - set(base_lock)):
        rec = records.get(rid)
        if rec is not None and not (ctx.decided(rec.status) or rec.status == "remplacee"):
            out.append(Finding("LCK007", rec.path, f"{rid} verrouillé au statut '{rec.status}' : seul ce qui est décidé se verrouille"))
    for rid, old in sorted(base_lock.items()):
        new = lock.get(rid)
        if new is None:
            out.append(Finding("LCK006", LOCK_PATH, f"entrée {rid} retirée du verrou"))
            continue
        old_hist = list(old.get("authorizations", []))
        new_hist = list(new.get("authorizations", []))
        if new.get("sha256") == old.get("sha256"):
            if new_hist != old_hist:
                out.append(Finding("LCK003", LOCK_PATH, f"{rid} : historique d'autorisations modifié sans changement de contenu"))
            continue
        used = new_hist[len(old_hist):] if new_hist[:len(old_hist)] == old_hist else None
        if used is None or len(used) != 1:
            out.append(Finding("LCK003", LOCK_PATH, f"{rid} : décision acceptée modifiée sans autorisation consignée (lock --authorize ARB-XXXX)"))
            continue
        arb = used[0]
        if arb not in grants:
            out.append(Finding("LCK003", LOCK_PATH, f"{rid} : {arb} n'est pas un arbitrage 'acceptee' par le propriétaire sur la branche de base"))
        elif rid not in grants[arb]:
            out.append(Finding("LCK003", LOCK_PATH, f"{rid} : {arb} n'autorise pas cet enregistrement"))
        elif arb in old_hist:
            out.append(Finding("LCK003", LOCK_PATH, f"{rid} : {arb} a déjà servi ; une autorisation ne vaut que pour une modification"))
    return out


# --------------------------------------------------------------------------
# RPT — production reports
# --------------------------------------------------------------------------
def _sections(text: str) -> dict[str, str]:
    """Heading (lower case, numbering removed) -> section body."""
    result: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^## +(?:[0-9]+\.\s*)?(.+)$", line)
        if m:
            current = m.group(1).strip().lower()
            result.setdefault(current, "")
        elif current is not None:
            result[current] += line + "\n"
    return result


def check_reports(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    impl = ctx.status_rank("implementee")
    for rec in ctx.records():
        if rec.prefix != "LOT":
            continue
        rank = ctx.status_rank(rec.status)
        if rank is None or impl is None or rank < impl:
            continue
        report = rec.str_field("report")
        if not report:
            out.append(Finding("RPT001", rec.path, f"lot '{rec.status}' sans champ 'report'"))
        else:
            text = ctx.read(report)
            if text is None:
                out.append(Finding("RPT001", rec.path, f"rapport {report} introuvable"))
            else:
                sections = _sections(text)
                for section in ctx.policy["report_required_sections"]:
                    found = [body for h, body in sections.items() if h.startswith(section.lower())]
                    if not found:
                        out.append(Finding("RPT002", report, f"section '{section}' absente du rapport"))
                    elif not re.sub(r"<!--.*?-->", "", found[0], flags=re.S).strip():
                        out.append(Finding("RPT002", report, f"section '{section}' vide"))
                if rec.rid not in re.sub(r"^#.*$", "", text, flags=re.M):
                    out.append(Finding("RPT003", report, f"le corps du rapport ne cite pas {rec.rid}"))
        review = rec.str_field("review")
        if not review or not (ctx.read(review) or "").strip():
            out.append(Finding("RPT004", rec.path, "lot livré sans rapport de relecture indépendante (champ 'review', R16)"))
        elif not re.search(r"(?im)^##+ .*(synth[eè]se|bilan)", ctx.read(review) or ""):
            out.append(Finding("RPT004", review, "rapport de relecture sans section de synthèse ou de bilan"))
    return out


# --------------------------------------------------------------------------
# SCO — mandate scope (changed files must stay inside the active lot)
# --------------------------------------------------------------------------
def _match(rel: str, patterns: list[str]) -> bool:
    """A pattern with '/' matches the whole path; without, it matches the path or the file name."""
    name = PurePosixPath(rel).name
    for p in patterns:
        if "/" in p:
            if fnmatch.fnmatchcase(rel, p):
                return True
        elif fnmatch.fnmatchcase(rel, p) or fnmatch.fnmatchcase(name, p):
            return True
    return False


def resolve_lot(ctx: Context) -> str | None:
    if ctx.lot:
        return ctx.lot
    if not ctx.branch:
        return None
    m = re.match(ctx.policy["scope"]["branch_pattern"], ctx.branch)
    return f"LOT-{m.group(1).upper()}" if m else None


def _governance_scope(ctx: Context, changed: list[str]) -> list[Finding]:
    """Governance branch (ARB-0008, provisional): only registry records, their
    indexes and new lock entries may change; every decision is flagged (DEC001)."""
    out: list[Finding] = []
    dirs = {reg["dir"].rstrip("/") for reg in ctx.policy["registries"].values()}
    for rel in changed:
        p = PurePosixPath(rel)
        if rel != LOCK_PATH and not (p.suffix == ".md" and p.parent.as_posix() in dirs):
            out.append(Finding("SCO007", rel, "branche de gouvernance : seuls les enregistrements, leurs index et le verrou changent"))
    base_lock = _load_lock(ctx.git.show(ctx.base, LOCK_PATH)) or {}
    lock = _load_lock(ctx.read(LOCK_PATH)) or {}
    for rid, entry in base_lock.items():
        if lock.get(rid) != entry:
            out.append(Finding("SCO007", LOCK_PATH, f"branche de gouvernance : l'entrée {rid} du verrou ne peut pas changer"))
    return out


def check_scope(ctx: Context) -> list[Finding]:
    if not ctx.base:
        return [Finding("SCO000", "", "contrôle de périmètre ignoré : aucune référence --base", INFO)]
    errors = base_error(ctx, "scope")
    if errors:
        return errors
    out: list[Finding] = []
    changed = ctx.git.changed_files(ctx.base)
    if changed is None:
        return [Finding("SCO006", "", f"impossible de calculer les fichiers modifiés depuis {ctx.base}")]
    always = list(ctx.policy["scope"]["always_forbidden"])
    # Une PR ou un push qui affaiblit sa propre politique reste jugé aussi sur
    # celle de la base (A13-87).
    try:
        base_policy = json.loads(ctx.git.show(ctx.base, POLICY_PATH) or "{}")
        always += [p for p in base_policy.get("scope", {}).get("always_forbidden", []) if p not in always]
    except (json.JSONDecodeError, AttributeError):
        pass
    for rel in changed:
        if _match(rel, always):
            out.append(Finding("SCO002", rel, "fichier de jeu interdit tant qu'aucun mandat ne l'ouvre"))
    lot_id = resolve_lot(ctx)
    if lot_id is None:
        gov = ctx.policy["scope"].get("governance_branch_pattern")
        if gov and ctx.branch and re.match(gov, ctx.branch):
            return out + _governance_scope(ctx, changed)
        if ctx.audit and ctx.branch in ctx.policy["scope"].get("unscoped_branches", []):
            return out + [Finding("SCO008", "", "audit après fusion : périmètre du lot contrôlé dans la PR ; "
                                  "fichiers toujours interdits contrôlés ici", INFO)]
        if ctx.branch in ctx.policy["scope"].get("unscoped_branches", []) and not changed:
            return out + [Finding("SCO004", "", f"branche '{ctx.branch}' : aucun changement à contrôler", INFO)]
        return out + [Finding("SCO004", "", f"branche '{ctx.branch}' sans lot identifiable : toute production passe par une branche de lot (R01)")]
    base_lot = (ctx.base_records() or {}).get(lot_id)
    lot = base_lot
    if lot is None:
        if lot_id not in ctx.policy["scope"].get("bootstrap_lots", []):
            return out + [Finding("SCO003", "", f"lot {lot_id} absent du registre des mandats sur la base : un mandat est accepté et fusionné avant sa production")]
        # Exception d'amorçage : seulement tant que la base ne contient aucun mandat
        # (elle s'éteint dès qu'un mandat, LOT-00A compris, figure sur main).
        if any(r.prefix == "LOT" for r in (ctx.base_records() or {}).values()):
            return out + [Finding("SCO003", "", f"exception d'amorçage éteinte : la base contient déjà un mandat ; {lot_id} doit être accepté et fusionné avant sa production")]
        lot = ctx.record_map().get(lot_id)
        if lot is None or lot.prefix != "LOT":
            return out + [Finding("SCO003", "", f"lot {lot_id} absent du registre des mandats")]
    current = ctx.record_map().get(lot_id)
    for where, rec in (("base", base_lot), ("branche", current)):
        if rec is not None and rec.status not in ("acceptee", "implementee"):
            out.append(Finding("SCO003", lot.path, f"lot {lot_id} au statut '{rec.status}' ({where}) : production non autorisée"))
    if ctx.branch and lot.str_field("branch") and lot.str_field("branch") != ctx.branch:
        out.append(Finding("SCO005", lot.path, f"branche '{ctx.branch}' différente de la branche du mandat '{lot.str_field('branch')}'"))
    allowed = lot.list_field("scope_allowed")
    forbidden = lot.list_field("scope_forbidden")
    for rel in changed:
        if _match(rel, always):
            continue
        if _match(rel, forbidden):
            out.append(Finding("SCO002", rel, f"chemin interdit par le mandat {lot_id}"))
        elif not _match(rel, allowed):
            out.append(Finding("SCO001", rel, f"hors du périmètre autorisé par {lot_id}"))
    return out


# --------------------------------------------------------------------------
# SEC — secrets
# --------------------------------------------------------------------------
SECRET_PATTERNS = [
    ("clé d'accès AWS", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("jeton GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("jeton GitHub fin", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("clé Anthropic", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("clé OpenAI", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}\b")),
    ("jeton Slack", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("clé API Google", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("clé privée", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")),
    ("jeton JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("URL avec identifiants", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s:@]{6,}@")),
]
ASSIGN_RE = re.compile(
    r"(?i)\b[a-z0-9_.-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[a-z0-9_]*"
    r"[\"']?\s*[:=]\s*[\"']?([^\"'\s,;()]{16,})")
PRINTABLE_RUN = re.compile(rb"[\x20-\x7e]{8,}")


def _entropy(value: str) -> float:
    counts = Counter(value)
    return -sum(c / len(value) * math.log2(c / len(value)) for c in counts.values())


def _looks_secret(value: str) -> bool:
    """High entropy, letters mixed with digits, and not a URL, an explicit path
    or a short dotted name (token_url = https://..., res://..., /usr/...,
    Module.function). Base64 values containing '/' are still examined."""
    if "://" in value or value.startswith(("/", "./", "../", "~/")):
        return False
    parts = value.split(".")
    if len(parts) in (2, 3) and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,40}", p) for p in parts) \
            and not value.startswith("eyJ"):
        return False
    if not (re.search(r"[A-Za-z]", value) and re.search(r"[0-9]", value)):
        return False
    return _entropy(value) >= 3.5


def _decode_for_scan(data: bytes) -> str:
    """Text to scan: UTF-16 with BOM is decoded; other files containing NUL bytes
    (binaries) are reduced to their printable ASCII runs, like `strings`."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    if b"\0" in data:
        return "\n".join(run.decode("ascii") for run in PRINTABLE_RUN.findall(data))
    return data.decode("utf-8", errors="replace")


def check_secrets(ctx: Context) -> list[Finding]:
    cfg = ctx.policy["secrets"]
    out: list[Finding] = []
    files = ctx.git.tracked_and_untracked() if ctx.git.available() else None
    if files is None:
        files = sorted(ctx.rel(p) for p in ctx.root.rglob("*") if p.is_file())
    for rel in files:
        if rel.split("/")[0] in cfg["skip_dirs"]:
            continue
        try:
            rel.encode("utf-8")
        except UnicodeEncodeError:
            out.append(Finding("SEC004", rel.encode("utf-8", "replace").decode("utf-8"), "nom de fichier non UTF-8 : renommer le fichier"))
            continue
        path = ctx.root / rel
        if not path.is_file():
            continue
        if _match(rel, cfg["forbidden_names"]):
            out.append(Finding("SEC001", rel, "nom de fichier réservé aux secrets"))
        try:
            if path.stat().st_size > cfg["max_file_bytes"]:
                out.append(Finding("SEC003", rel, "fichier trop volumineux pour l'analyse", WARNING))
                continue
            data = path.read_bytes()
        except OSError:
            continue
        text = _decode_for_scan(data)
        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    out.append(Finding("SEC002", f"{rel}:{lineno}", f"motif de secret détecté ({label})"))
            m = ASSIGN_RE.search(line)
            if m and _looks_secret(m.group(1)):
                out.append(Finding("SEC002", f"{rel}:{lineno}", "affectation d'une valeur secrète probable"))
    return out


# --------------------------------------------------------------------------
# CFG — configuration files (Claude settings, hooks, workflows)
# --------------------------------------------------------------------------
def check_configs(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    settings_rel = ".claude/settings.json"
    text = ctx.read(settings_rel)
    if text is not None:
        try:
            settings = json.loads(text)
        except json.JSONDecodeError as exc:
            out.append(Finding("CFG001", settings_rel, f"JSON invalide : {exc}"))
            settings = None
        if isinstance(settings, dict):
            for script in sorted(set(re.findall(r"\.claude/hooks/[A-Za-z0-9_.-]+", text))):
                if not (ctx.root / script).is_file():
                    out.append(Finding("CFG005", settings_rel, f"script de hook absent : {script}"))
            deny = settings.get("permissions", {}).get("deny", [])
            if not deny:
                out.append(Finding("CFG006", settings_rel, "aucune règle permissions.deny"))
    for rel in (LOCK_PATH, "tools/governance/policy.json"):
        t = ctx.read(rel)
        if t is not None:
            try:
                json.loads(t)
            except json.JSONDecodeError as exc:
                out.append(Finding("CFG001", rel, f"JSON invalide : {exc}"))
    wf = ctx.policy["workflows"]
    wdir = ctx.root / wf["dir"]
    files = sorted(list(wdir.glob("*.yml")) + list(wdir.glob("*.yaml"))) if wdir.is_dir() else []
    if not files:
        out.append(Finding("CFG002", wf["dir"], "aucun workflow d'intégration continue"))
    for path in files:
        rel = ctx.rel(path)
        lines = (ctx.read(rel) or "").splitlines()
        out.extend(_check_workflow(rel, lines, wf))
    local_actions: set = set()
    if (ctx.root / ".github" / "actions").is_dir():
        local_actions |= set((ctx.root / ".github" / "actions").rglob("action.y*ml"))
    for path in files:
        for ref in USES.findall(ctx.read(ctx.rel(path)) or ""):
            if ref.startswith("./"):
                for name in ("action.yml", "action.yaml"):
                    candidate = ctx.root / ref[2:] / name
                    if candidate.is_file():
                        local_actions.add(candidate)
    for path in sorted(local_actions):
        rel = ctx.rel(path)
        for i, line in enumerate((ctx.read(rel) or "").splitlines()):
            for ref in USES.findall(line.split(" #", 1)[0]):
                if not ref.startswith("./") and not re.search(r"@[0-9a-f]{40}$", ref):
                    out.append(Finding("CFG004", f"{rel}:{i + 1}", f"action '{ref}' non épinglée sur un SHA complet"))
    main_wf = "\n".join(l for l in (ctx.read(wf["main_workflow"]) or "").splitlines()
                        if not l.lstrip().startswith("#"))  # un commentaire ne compte pas (A13-88)
    for needle in wf["required_steps"]:
        if needle not in main_wf:
            out.append(Finding("CFG007", wf["main_workflow"], f"le workflow principal doit exécuter '{needle}'"))
    if ctx.base and not base_error(ctx, "configs"):
        changed = ctx.git.changed_files(ctx.base) or []
        paths = list(ctx.policy["harness_paths"])
        try:  # la politique de la base compte aussi : un commit ne s'exclut pas lui-même (A13-99)
            paths += json.loads(ctx.git.show(ctx.base, POLICY_PATH) or "{}").get("harness_paths", [])
        except (json.JSONDecodeError, AttributeError):
            pass
        harness = [r for r in changed if _match(r, paths)]
        for rel in harness:
            out.append(Finding("HAR001", rel, "fichier du harnais modifié : à signaler dans la PR et le rapport (RSK-0002)", WARNING))
    return out


PERM_KEY = re.compile(r"""^(\s*)(?:-\s*)?["']?permissions["']?\s*:\s*(.*)$""")
PERM_ITEM = re.compile(r"""^\s*["']?([a-z-]+)["']?\s*:\s*["']?([a-z-]+)["']?\s*$""")
USES = re.compile(r"""["']?\buses["']?\s*:\s*["']?([^\s,}"']+)""")


def _check_workflow(rel: str, lines: list[str], wf: dict) -> list[Finding]:
    """Line-based reading of a workflow. Any syntax variant it cannot classify for
    'permissions' is an error rather than a silent pass; CI adds a semantic check
    with a real YAML parser (yaml_crosscheck.py)."""
    out: list[Finding] = []
    top_perm = False
    for i, line in enumerate(lines):
        stripped = line.split(" #", 1)[0].rstrip() if not line.lstrip().startswith("#") else ""
        if not stripped:
            continue
        for trig in wf["forbidden_triggers"]:
            if re.search(r"\b" + trig + r"\b", stripped):
                out.append(Finding("CFG003", f"{rel}:{i + 1}", f"déclencheur interdit '{trig}'"))
        m = PERM_KEY.match(stripped)
        if m is None and re.search(r"""\bpermissions["']?\s*:""", stripped):
            out.append(Finding("CFG002", f"{rel}:{i + 1}", "déclaration de permissions non reconnue (écrire 'permissions:' en bloc)"))
        if m:
            indent, inline = m.group(1), m.group(2).strip()
            if indent == "":
                top_perm = True
            if inline:
                if inline != "{}":
                    out.append(Finding("CFG002", f"{rel}:{i + 1}", f"permissions '{inline}' : déclarer chaque portée explicitement, en bloc"))
                continue
            for sub in lines[i + 1:]:
                s2 = sub.split(" #", 1)[0].rstrip()
                if not s2 or s2.lstrip().startswith("#"):
                    continue
                if len(s2) - len(s2.lstrip()) <= len(indent):
                    break
                km = PERM_ITEM.match(s2)
                if not km:
                    out.append(Finding("CFG002", f"{rel}:{i + 1}", f"permission illisible : {s2.strip()}"))
                    continue
                scope, level = km.group(1), km.group(2)
                allowed = wf["allowed_permissions"].get(scope)
                if level != "none" and (allowed is None or level != allowed):
                    out.append(Finding("CFG002", f"{rel}:{i + 1}", f"permission '{scope}: {level}' au-delà du strict nécessaire"))
        if wf["require_pinned_actions"]:
            for ref in USES.findall(stripped):
                if not ref.startswith("./") and not re.search(r"@[0-9a-f]{40}$", ref):
                    out.append(Finding("CFG004", f"{rel}:{i + 1}", f"action '{ref}' non épinglée sur un SHA complet"))
    if not top_perm:
        out.append(Finding("CFG002", rel, "bloc 'permissions:' de niveau racine absent"))
    return out


CHECKS = {
    "documents": check_documents,
    "agents": check_agents,
    "instructions": check_instructions,
    "registries": check_registries,
    "references": check_references,
    "statuses": check_statuses,
    "traceability": check_traceability,
    "lock": check_lock,
    "reports": check_reports,
    "scope": check_scope,
    "secrets": check_secrets,
    "configs": check_configs,
}

def run(ctx: Context, only: list[str] | None = None) -> list[Finding]:
    names = only or list(CHECKS)
    findings: list[Finding] = []
    for name in names:
        findings.extend(CHECKS[name](ctx))
    def printable(text: str) -> str:  # non UTF-8 file names arrive as surrogates
        return text.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
    findings = [Finding(f.code, printable(f.path), printable(f.message), f.severity) for f in findings]
    return sorted(set(findings), key=lambda f: (f.code, f.path, f.message))


__all__ = ["CHECKS", "run", "compute_lock", "LOCK_PATH", "ERROR", "WARNING", "INFO"]
