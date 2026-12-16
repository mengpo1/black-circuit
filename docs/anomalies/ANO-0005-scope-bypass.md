---
id: ANO-0005
title: "Périmètre désactivable par le nom de branche ou auto-défini"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0005 — Périmètre désactivable par le nom de branche ou auto-défini

Source : constat A13-05 de la relecture indépendante.

## Constat

Une branche hors convention n'avait qu'un avertissement ; un mandat ajouté dans la même PR définissait son propre périmètre.

## Correction

SCO004 est une erreur hors main ; le mandat est lu sur la base (exception d'amorçage pour LOT-00A seulement, policy.json bootstrap_lots) ; les extensions de jeu (dont *.gd, *.gdshader) sont interdites sur toute branche.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
