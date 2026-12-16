---
id: ANO-0018
title: "Régression de la détection de secrets (exclusions trop larges)"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0018 — Régression de la détection de secrets (exclusions trop larges)

Source : constat A13-36 de la vérification ciblée par A13.

## Constat

Les exclusions ajoutées contre les faux positifs (ANO-0007) laissaient passer environ la moitié des clés base64 contenant '/' et les jetons JWT, dont les exemples publics AWS et jwt.io.

## Correction

Exclusion limitée aux URL et aux chemins explicites (/, ./, ../, ~/) et aux noms qualifiés courts ; motif JWT dédié ; tests de faux négatifs (clé AWS d'exemple, JWT) et un test par exclusion.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
