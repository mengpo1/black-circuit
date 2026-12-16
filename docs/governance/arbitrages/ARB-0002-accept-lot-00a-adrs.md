---
id: ARB-0002
title: "Acceptation des ADR-0001 à ADR-0003 et délégation des ADR techniques"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 : ADR-0001 à ADR-0003 acceptées ; acceptation des ADR réservée au propriétaire."
owner_role: A01
refs: [LOT-00A, ADR-0001, ADR-0002, ADR-0003]
authorizes: []
---

# ARB-0002 — Acceptation des ADR du LOT-00A

## Question
1. Acceptez-vous [ADR-0001](../../decisions/ADR-0001-registry-format.md),
   [ADR-0002](../../decisions/ADR-0002-governance-tooling.md) et
   [ADR-0003](../../decisions/ADR-0003-accepted-record-lock.md) ?
2. Le harnais exige aujourd'hui que **toute** ADR soit acceptée par le
   propriétaire (`policy.json`, `acceptance_requires_owner`). Souhaitez-vous
   déléguer l'acceptation des ADR purement techniques au directeur technique (A01) ?

## Options
1. Accepter les trois ADR ; garder l'acceptation des ADR réservée au propriétaire.
2. Accepter les trois ADR ; déléguer les ADR techniques à A01 (modification de `policy.json` dans un lot ultérieur).
3. Demander des modifications avant acceptation.

## Recommandation
Option 1 tant que le projet n'a pas de code de jeu : le volume d'ADR est faible
et la règle R05 reste simple à vérifier.

## Décision du propriétaire
Option 1 retenue : ADR-0001, ADR-0002 et ADR-0003 sont acceptées ; l'acceptation des ADR reste réservée au propriétaire.
