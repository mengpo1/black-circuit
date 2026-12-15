---
id: ANO-0006
title: "Contrôle des workflows contournable par syntaxe YAML"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0006 — Contrôle des workflows contournable par syntaxe YAML

Source : constat A13-06 de la relecture indépendante.

## Constat

Clés citées, espace avant les deux-points, styles en ligne échappaient à l'analyse ligne à ligne.

## Correction

Analyse ligne à ligne durcie (toute mention de permissions non reconnue est une erreur, uses en style en ligne, déclencheurs cités) et contrôle sémantique PyYAML en CI (yaml_crosscheck.py) avec tests dédiés.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
