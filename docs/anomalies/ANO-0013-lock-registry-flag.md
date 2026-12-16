---
id: ANO-0013
title: "Verrou neutralisé par le drapeau protected de policy.json"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0013 — Verrou neutralisé par le drapeau protected de policy.json

Source : constat A13-22 de la vérification des corrections par A13.

## Constat

Passer un registre en protected: false permettait de réécrire un mandat verrouillé avec une CI verte (régression introduite par la correction d'ANO-0004).

## Correction

Toute entrée du verrou est contrôlée quel que soit le drapeau du registre et le statut ; test test_unprotecting_a_registry_keeps_the_lock.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
