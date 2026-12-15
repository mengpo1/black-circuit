---
id: ANO-0011
title: "Tests négatifs insuffisants sur les conditions du verrou"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0011 — Tests négatifs insuffisants sur les conditions du verrou

Source : constat A13-11 de la relecture indépendante.

## Constat

Neuf mutations du code survivaient à la suite de tests.

## Correction

Tests ajoutés pour chaque mutation survivante (ARB non accepté, accepté par un agent, champs figés, reprise après report, suppression d'un enregistrement terminal, ligne d'index fantôme, fichier suivi modifié non commité, agent inconnu, nom dupliqué, SEC003).

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
