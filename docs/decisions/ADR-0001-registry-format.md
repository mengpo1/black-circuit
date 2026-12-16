---
id: ADR-0001
title: "Registres en Markdown, un fichier par enregistrement, cycle de vie commun"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
owner_role: A14
refs: [LOT-00A, ARB-0002]
---

# ADR-0001 — Registres en Markdown, un fichier par enregistrement

## Contexte
Le mandat [LOT-00A](../mandates/LOT-00A-production-harness.md) exige sept
registres (ADR, MEC, ANO, ARB, RSK, LOT, EXP) avec format documenté, cycle de
vie et traçabilité, vérifiables automatiquement.

## Options étudiées
1. Un fichier tableau par registre (un Markdown ou un CSV unique).
2. Un fichier Markdown par enregistrement avec en-tête structuré.
3. Un outil externe (tickets GitHub, base de données).

## Décision proposée
Option 2. Un fichier par enregistrement, en-tête au format restreint décrit
dans [registries.md](../governance/registries.md), vocabulaire de statuts
commun décrit dans [lifecycle.md](../governance/lifecycle.md).

## Conséquences
- Diff lisibles, historique git par enregistrement, conflits de fusion rares.
- Vérification possible sans dépendance (parseur strict maison).
- L'option 3 rendrait la gouvernance dépendante d'un service et de droits
  d'accès ; elle est écartée pour ce lot.

## Hypothèses
Le volume reste de l'ordre de quelques centaines d'enregistrements ; au-delà,
un index généré pourrait devenir utile (non nécessaire aujourd'hui, R14).

## Vérification prévue
Contrôles `registries`, `references`, `statuses`, `traceability`.
