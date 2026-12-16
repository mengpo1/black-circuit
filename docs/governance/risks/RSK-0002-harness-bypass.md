---
id: RSK-0002
title: "Contournement du harnais par un contributeur ou un agent"
status: acceptee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
probability: moyen
impact: eleve
refs: [LOT-00A, ADR-0003, ARB-0003]
---

# RSK-0002 — Contournement du harnais

## Description
Les contrôles lisent des fichiers modifiables par la même PR : un agent peut
écrire `decided_by: Jean-François`, modifier `policy.json`, le workflow de CI
ou les tests eux-mêmes.

## Déclencheurs
Pression pour obtenir une CI verte ; mandat ambigu ; agent sans relecture.

## Mesures de réduction
- Les fichiers du harnais (`tools/governance/`, `.github/`, `.claude/`) sont
  attribués au propriétaire dans `.github/CODEOWNERS` (inerte tant que la
  revue des propriétaires de code n'est pas exigée, ARB-0003) ; toute
  modification est signalée par HAR001.
- Le verrou des décisions exige un ARB déjà fusionné sur `main` (ADR-0003).
- Relecture indépendante A13 de chaque lot, qui cherche explicitement les contournements.
- Protection de `main` ([ARB-0003](../arbitrages/ARB-0003-main-branch-protection.md)).

## Indicateurs de suivi
Modifications de `policy.json`, des tests ou du workflow dans une PR : à
signaler dans le rapport de livraison.
