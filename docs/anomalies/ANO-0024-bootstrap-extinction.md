---
id: ANO-0024
title: "Exception d'amorçage applicable alors qu'un autre mandat figure sur la base"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: mineur
refs: [LOT-00A]
---

# ANO-0024 — Extinction incomplète de l'exception d'amorçage

Source : réserve R4 de la contre-expertise de LOT-00A.

## Constat

L'exception d'amorçage (périmètre lu dans la branche) s'appliquait à LOT-00A
dès qu'il était absent de la base, même si la base contenait déjà d'autres
mandats. Une base sans LOT-00A, mais avec LOT-00B, aurait ainsi permis de
déposer un LOT-00A auto-déclaré. Les autres cas étaient déjà couverts :
mandat présent sur la base, mandat modifié, lot clos, autre branche. Ils
n'avaient toutefois pas tous un test.

## Correction

L'exception ne s'applique que si la base ne contient aucun mandat (SCO003
sinon). Cinq tests dans `ScopeTests` : exception active sur une base sans
mandat, éteinte par un autre mandat, éteinte une fois LOT-00A sur la base,
lot clos, autre branche. Conditions d'extinction documentées dans
`docs/governance/lifecycle.md`.

## Vérification

À vérifier indépendamment par A13 (rapport LOT-00A-R1).
