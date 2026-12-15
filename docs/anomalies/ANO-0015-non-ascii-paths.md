---
id: ANO-0015
title: "Chemins non ASCII ignorés ou mal lus"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0015 — Chemins non ASCII ignorés ou mal lus

Source : constat A13-24 de la vérification des corrections par A13.

## Constat

git citait et échappait les chemins non ASCII : le contrôle des secrets sautait ces fichiers et le périmètre les lisait mal.

## Correction

Appels git avec -c core.quotepath=off et sorties séparées par NUL (-z) ; tests avec noms accentués (secrets, périmètre).

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
