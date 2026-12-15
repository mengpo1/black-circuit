---
id: ANO-0001
title: "CI rouge sous Windows : sortie en cp1252 et CRLF"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: bloquant
refs: [LOT-00A]
---

# ANO-0001 — CI rouge sous Windows : sortie en cp1252 et CRLF

Source : constat A13-01 de la relecture indépendante.

## Constat

La sortie de check.py dépendait de l'encodage et des fins de ligne de la plateforme ; la comparaison inter-plateformes ne pouvait pas réussir.

## Correction

cli.py force UTF-8 et LF sur stdout et stderr ; test test_output_bytes_are_utf8_with_lf (capture en octets).

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
