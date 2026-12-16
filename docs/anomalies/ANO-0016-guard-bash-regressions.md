---
id: ANO-0016
title: "Régressions du hook guard_bash.py"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0016 — Régressions du hook guard_bash.py

Source : constat A13-25 de la vérification des corrections par A13.

## Constat

La lecture mot à mot introduite par la correction d'A13-13 laissait passer dix formes de push vers main auparavant bloquées (bash -c, eval, sous-shell, chemin absolu de git, --git-dir, HEAD:heads/main…).

## Correction

Double niveau : expressions régulières sur la commande brute (continuations jointes, commentaires retirés) et lecture mot à mot récursive (bash -c, sh -c, eval), options à valeur de git, suppression par :branche, mutations GraphQL ; faux positifs --no-verify et gh pr ready --undo levés ; tests pour chaque forme.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
