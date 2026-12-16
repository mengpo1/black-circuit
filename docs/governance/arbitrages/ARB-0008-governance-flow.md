---
id: ARB-0008
title: "Flux de dépôt des mandats et des acceptations (branches de gouvernance)"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 : branches de gouvernance gouvernance-<sujet>."
owner_role: A14
refs: [LOT-00A, ANO-0014, ARB-0003]
authorizes: []
---

# ARB-0008 — Flux de dépôt des mandats et des acceptations

## Question
Le contrôle de périmètre lit désormais le mandat sur `main` : un lot ne peut
pas définir son propre périmètre. Il faut donc un chemin, vert en CI, pour
déposer un mandat, accepter un arbitrage ou valider un lot **avant** ou
**après** la production. Quel flux retenir ?

## Options
1. **Branche de gouvernance** `gouvernance-<sujet>` (mise en œuvre provisoire
   dans `policy.json`, `governance_branch_pattern`) : seuls des
   enregistrements des registres, leurs index et de nouvelles entrées du
   verrou peuvent changer (SCO007) ; chaque décision est signalée (DEC001,
   DEC002) ; le propriétaire relit et fusionne.
2. Le propriétaire commite lui-même les mandats et acceptations sur `main`
   (contournement de la protection de branche réservé au propriétaire).
3. Autre flux à préciser.

## Recommandation
Option 1, cohérente avec la protection de `main` (ARB-0003) et avec la
préparation des décisions par les agents à la demande du propriétaire.

## Décision du propriétaire
Option 1 retenue : mandats et acceptations passent par des branches `gouvernance-<sujet>`, relues et fusionnées par le propriétaire.
