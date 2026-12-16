---
id: ANO-0004
title: "Report et abandon d'une décision acceptée impossibles"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0004 — Report et abandon d'une décision acceptée impossibles

Source : constat A13-04 de la relecture indépendante.

## Constat

Le verrou rejetait toute décision sortie des statuts décidés (LCK004, LCK006) alors que le cycle de vie autorise report et abandon.

## Correction

Une entrée verrouillée le reste quel que soit le statut ; LCK004 ne vise plus que les entrées sans enregistrement ; passage d'une décision à reportee, abandonnee ou remplacee soumis à un ARB du propriétaire sur la base (STA011). Tests associés.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
