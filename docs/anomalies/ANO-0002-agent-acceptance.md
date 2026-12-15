---
id: ANO-0002
title: "Acceptation ou validation par un agent invisible en CI"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0002 — Acceptation ou validation par un agent invisible en CI

Source : constat A13-02 de la relecture indépendante.

## Constat

Un agent pouvait écrire decided_by: Jean-François, accepter un ARB ou valider un lot : CI verte, aucun signal.

## Correction

Avec --base, avertissements DEC001 (toute décision, validation, clôture, report, abandon dans un registre protégé) et DEC002 (ARB portant authorizes), reportés dans le résumé du job CI. Preuve vérifiable de l'acceptation soumise à ARB-0007. Risque résiduel : voir RSK-0002.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
