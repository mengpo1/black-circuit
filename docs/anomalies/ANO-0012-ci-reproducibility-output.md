---
id: ANO-0012
title: "Reproductibilité CI : sorties JSON écrites dans le dépôt"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0012 — Reproductibilité CI : sorties JSON écrites dans le dépôt

Source : CI run 49504144165.

## Constat

Le premier run de CI a échoué sur toutes les plateformes : run1.json, écrit dans l'arbre de travail, était vu comme fichier non suivi par la seconde exécution (SCO001), d'où deux sorties différentes.

## Correction

Sorties écrites dans $RUNNER_TEMP ; comparaison des codes de sortie ; suppression de || true.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
