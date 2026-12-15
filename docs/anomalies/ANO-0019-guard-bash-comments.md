---
id: ANO-0019
title: "Hook guard_bash.py : un « # » masquait la suite de la commande"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0019 — Un « # » masquait la suite de la commande

Source : constat A13-40 de la vérification finale par A13 (régression
introduite par la correction d'A13-34).

## Constat

Les sauts de ligne étaient remplacés par « ; » avant l'analyse lexicale, qui
traitait tout « # » comme un commentaire jusqu'à la fin de la commande : une
ligne de commentaire en tête, `$#` ou une URL avec ancre suffisaient à faire
admettre un push vers `main`, un push forcé ou `--no-verify`.

## Correction

Analyse ligne par ligne ; seul un mot non cité commençant par « # » ouvre un
commentaire, limité à sa ligne. Substitutions `$(...)` et backquotes
inspectées aussi entre guillemets doubles (A13-41) ; `HEAD` résolu dans le
répertoire visé par `git -C` ou `cd` (A13-42). Tests pour chaque forme
démontrée.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
