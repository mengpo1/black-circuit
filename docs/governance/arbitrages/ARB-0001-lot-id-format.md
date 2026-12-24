---
id: ARB-0001
title: "Format des identifiants de mandat : LOT-00A ou LOT-XXXX"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 : format LOT-[0-9]{2}[A-Z], tel qu'appliqué par policy.json."
owner_role: A01
refs: [LOT-00A]
authorizes: []
---

# ARB-0001 — Format des identifiants de mandat

## Question
Le mandat annonce le format `LOT-XXXX` (section 7) mais nomme ses lots
`LOT-00A` et `LOT-00B`. Quel format retenir ?

## Options
1. `LOT-[0-9]{2}[A-Z]` (deux chiffres, une lettre) : conforme aux lots existants.
2. `LOT-[0-9]{4}` : homogène avec les autres registres ; LOT-00A deviendrait par exemple `LOT-0001`.

## Recommandation
Option 1, appliquée provisoirement par le harnais (`policy.json`, `id_patterns`).
Elle n'impose aucun renommage.

## Décision du propriétaire
Option 1 retenue : format `LOT-[0-9]{2}[A-Z]`, déjà appliqué par `policy.json`. Aucun renommage.
