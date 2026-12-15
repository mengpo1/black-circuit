---
id: ANO-0003
title: "Autorisation par ARB permanente et réutilisable"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0003 — Autorisation par ARB permanente et réutilisable

Source : constat A13-03 de la relecture indépendante.

## Constat

Un ARB accepté autorisait indéfiniment la modification des enregistrements cités, même clos.

## Correction

Seul un ARB au statut acceptee, décidé par le propriétaire sur la base, autorise ; l'ARB utilisé est consigné dans l'entrée du verrou (authorizations) et ne peut plus servir pour cet enregistrement (LCK003). Tests : proposition, accepté par A01, clôturé, autre enregistrement, réutilisation.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
