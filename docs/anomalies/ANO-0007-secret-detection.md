---
id: ANO-0007
title: "Détection de secrets trop étroite"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0007 — Détection de secrets trop étroite

Source : constat A13-07 de la relecture indépendante.

## Constat

Mots-clés préfixés, valeurs non citées, fichiers UTF-16 ou contenant un octet NUL échappaient au contrôle.

## Correction

Motif d'affectation élargi (préfixes, suffixes, valeurs non citées), décodage UTF-16 avec BOM, extraction des chaînes imprimables des fichiers binaires, .env.* interdit. Activation du secret scanning demandée dans ARB-0003.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
