---
id: ANO-0009
title: "Protection de main incomplète"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0009 — Protection de main incomplète

Source : constat A13-09 de la relecture indépendante.

## Constat

ARB-0003 visait une vérification inexistante ; le job de synthèse pouvait être ignoré ; identité des agents et réglages de sécurité absents.

## Correction

Job d'agrégation governance (if: always(), échoue si un job n'est pas success) ; ARB-0003 complété (vérification exacte, identité des agents, secret scanning, push protection, signalement privé). Application : action du propriétaire.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
