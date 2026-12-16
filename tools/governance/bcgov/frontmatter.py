"""Strict parser for the restricted front-matter subset used in this repository.

The subset is deliberately small so that it can be parsed without any third-party
dependency and stays valid YAML for tools that read it with a real YAML parser
(Claude Code reads the agent profiles that way):

    ---
    key: plain value
    key: "quoted value"
    key: [item, item]
    key:
      - item
      - item
    # comment
    ---

Anything outside this subset is reported as an error instead of being guessed.
"""

from __future__ import annotations

import re

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ ](.*))?$")
ITEM_RE = re.compile(r"^  - (.*)$")
# Characters that start a YAML construct other than a plain scalar.
UNSAFE_START = set("&*!|>%@`{}#,?")


class FrontMatterError(ValueError):
    pass


def split(text: str) -> tuple[list[str], str]:
    """Return (front-matter lines, body). Raise FrontMatterError if absent."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise FrontMatterError("le fichier ne commence pas par un bloc '---'")
    end = text.find("\n---\n", 3)
    if end == -1:
        if text.rstrip("\n").endswith("\n---"):
            end = text.rstrip("\n").rfind("\n---")
            return text[4:end].split("\n"), ""
        raise FrontMatterError("bloc '---' non terminé")
    return text[4:end].split("\n"), text[end + 5:]


def _scalar(raw: str, lineno: int) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        inner = raw[1:-1]
        if raw[0] in inner or "\\" in inner:
            raise FrontMatterError(f"ligne {lineno} : guillemets ou échappements imbriqués non pris en charge")
        return inner
    if raw and raw[0] in UNSAFE_START:
        raise FrontMatterError(f"ligne {lineno} : valeur non citée commençant par {raw[0]!r}")
    if raw.startswith("- ") or raw == "-":
        raise FrontMatterError(f"ligne {lineno} : valeur non citée commençant par '-'")
    if ": " in raw or raw.endswith(":") or " #" in raw:
        raise FrontMatterError(f"ligne {lineno} : valeur non citée contenant ': ' ou ' #' (à mettre entre guillemets)")
    if raw[:1] in "\"'":
        raise FrontMatterError(f"ligne {lineno} : guillemet non fermé")
    return raw


def _inline_list(raw: str, lineno: int) -> list[str]:
    raw = raw.strip()
    if not raw.endswith("]"):
        raise FrontMatterError(f"ligne {lineno} : liste '[...]' non fermée")
    inner = raw[1:-1].strip()
    if not inner:
        return []
    if "[" in inner or "]" in inner:
        raise FrontMatterError(f"ligne {lineno} : listes imbriquées non prises en charge")
    return [_scalar(part, lineno) for part in inner.split(",")]


def parse_lines(lines: list[str]) -> dict[str, object]:
    meta: dict[str, object] = {}
    current_list_key: str | None = None
    for idx, line in enumerate(lines, start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            if line.strip() and line.startswith(" "):
                raise FrontMatterError(f"ligne {idx} : commentaire indenté non pris en charge")
            continue
        item = ITEM_RE.match(line)
        if item:
            if current_list_key is None:
                raise FrontMatterError(f"ligne {idx} : élément de liste hors d'une clé")
            value = meta[current_list_key]
            assert isinstance(value, list)
            value.append(_scalar(item.group(1), idx))
            continue
        if line[:1].isspace():
            raise FrontMatterError(f"ligne {idx} : indentation non prise en charge")
        match = KEY_RE.match(line)
        if not match:
            raise FrontMatterError(f"ligne {idx} : syntaxe non reconnue : {line!r}")
        key, raw = match.group(1), match.group(2)
        if key in meta:
            raise FrontMatterError(f"ligne {idx} : clé dupliquée {key!r}")
        current_list_key = None
        if raw is None or raw.strip() == "":
            meta[key] = []
            current_list_key = key
        elif raw.strip().startswith("["):
            meta[key] = _inline_list(raw, idx)
        else:
            meta[key] = _scalar(raw, idx)
    return meta


def parse(text: str) -> tuple[dict[str, object], str]:
    lines, body = split(text)
    return parse_lines(lines), body
