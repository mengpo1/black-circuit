---
id: ARB-0003
title: "Protection de la branche main et propriétaires de code"
status: proposition
date: 2026-12-15
owner_role: A01
refs: [LOT-00A, ADR-0003, RSK-0002]
authorizes: []
---

# ARB-0003 — Protection de la branche main

## Question
Le harnais suppose que seul le propriétaire fusionne sur `main` (R12). Rien ne
l'impose techniquement aujourd'hui. Faut-il activer la protection de branche ?

## Options
1. Activer dans les paramètres GitHub une règle sur `main` : PR obligatoire,
   revue d'un propriétaire de code (`.github/CODEOWNERS`), vérification
   `governance` obligatoire, pas de force-push ni de suppression.
2. Ne rien activer ; s'en remettre à la discipline (risque [RSK-0002](../risks/RSK-0002-harness-bypass.md)).

## Recommandation
Option 1. Action manuelle du propriétaire dans *Settings → Rules* du dépôt ;
aucun agent n'a ni ne doit avoir ce droit.

## Décision du propriétaire
En attente.
