"""Command line entry point: python3 tools/governance/check.py --help"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__, checks
from .core import ERROR, Context, load_policy


def _context(args: argparse.Namespace) -> Context:
    root = Path(args.root).resolve()
    policy = load_policy(root)
    ctx = Context(root, policy, base=args.base, branch=None, lot=args.lot)
    ctx.branch = args.branch or os.environ.get("GITHUB_HEAD_REF") or ctx.git.current_branch()
    return ctx


def cmd_check(args: argparse.Namespace) -> int:
    ctx = _context(args)
    only = args.only.split(",") if args.only else None
    unknown = [n for n in (only or []) if n not in checks.CHECKS]
    if unknown:
        print(f"contrôle(s) inconnu(s) : {', '.join(unknown)} ; disponibles : {', '.join(checks.CHECKS)}", file=sys.stderr)
        return 2
    findings = checks.run(ctx, only)
    errors = [f for f in findings if f.severity == ERROR]
    if args.json:
        payload = {
            "version": __version__,
            "checks": only or list(checks.CHECKS),
            "base": args.base,
            "lot": checks.resolve_lot(ctx),
            "findings": [f.as_dict() for f in findings],
            "errors": len(errors),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for finding in findings:
            print(finding.render())
        ran = ", ".join(only or checks.CHECKS)
        print(f"\n{len(errors)} erreur(s), {len(findings) - len(errors)} autre(s) constat(s) — contrôles : {ran}")
    return 1 if errors else 0


def cmd_lock(args: argparse.Namespace) -> int:
    """Add newly decided records to the lock. Never rewrites an existing entry
    unless --authorize names an ARB accepted by the owner that lists the ID."""
    ctx = _context(args)
    lock_path = ctx.root / checks.LOCK_PATH
    try:
        current = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        current = {"version": 1, "entries": {}}
    entries = current.setdefault("entries", {})
    computed = checks.compute_lock(ctx)
    authorized: set[str] = set()
    for arb_id in args.authorize or []:
        arb = ctx.record_map().get(arb_id)
        if arb is None or arb.prefix != "ARB" or not ctx.decided(arb.status) or arb.str_field("decided_by") != ctx.policy["owner"]:
            print(f"{arb_id} n'est pas un arbitrage accepté par {ctx.policy['owner']}", file=sys.stderr)
            return 2
        authorized.update(arb.list_field("authorizes"))
    refused = 0
    for rid, entry in sorted(computed.items()):
        old = entries.get(rid)
        if old is None:
            entries[rid] = entry
            print(f"ajout : {rid}")
        elif old.get("sha256") != entry["sha256"]:
            if rid in authorized:
                entries[rid] = entry
                print(f"mise à jour autorisée : {rid}")
            else:
                refused += 1
                print(f"REFUS : {rid} modifié sans arbitrage (--authorize ARB-XXXX)", file=sys.stderr)
        elif old.get("path") != entry["path"]:
            entries[rid] = entry
    current["entries"] = dict(sorted(entries.items()))
    lock_path.write_text(json.dumps(current, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 1 if refused else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="check.py", description="Contrôles de gouvernance Black Circuit")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[3]), help="racine du dépôt")
    parser.add_argument("--base", help="référence git de base (ex. origin/main) pour les contrôles différentiels")
    parser.add_argument("--branch", help="branche à contrôler (défaut : GITHUB_HEAD_REF ou branche courante)")
    parser.add_argument("--lot", help="identifiant du lot actif (défaut : déduit de la branche)")
    sub = parser.add_subparsers(dest="command")
    p_check = sub.add_parser("check", help="exécuter les contrôles (défaut)")
    p_lock = sub.add_parser("lock", help="ajouter au verrou les enregistrements nouvellement décidés")
    p_lock.add_argument("--authorize", action="append", help="ARB accepté autorisant la modification")
    for p in (parser, p_check):
        p.add_argument("--only", help="liste de contrôles séparés par des virgules")
        p.add_argument("--json", action="store_true", help="sortie JSON déterministe")
    args = parser.parse_args(argv)
    if args.command == "lock":
        return cmd_lock(args)
    return cmd_check(args)
