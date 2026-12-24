---
id: ADR-0002
title: "Harnais de gouvernance en Python 3, bibliothèque standard uniquement"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
owner_role: A14
refs: [LOT-00A, ARB-0002]
---

# ADR-0002 — Harnais en Python 3, bibliothèque standard uniquement

## Contexte
Les contrôles critiques doivent s'exécuter indépendamment de Claude Code, en
local comme en CI, sur Linux, macOS et Windows, sans installer Godot.

## Options étudiées
1. Scripts shell : portabilité Windows médiocre.
2. Python 3 avec dépendances (PyYAML, framework de test) : chaîne
   d'approvisionnement à surveiller dans un dépôt public.
3. Python 3 (>= 3.10), bibliothèque standard uniquement, `unittest`.
4. Outillage .NET/C# : cohérent avec le futur client, mais impose le SDK .NET
   avant le moindre code de jeu.

## Décision proposée
Option 3. Point d'entrée unique `python3 tools/governance/check.py`, sortie
texte ou JSON déterministe, code de sortie non nul en cas d'erreur.

## Conséquences
- Aucune installation hors Python ; même commande en local et en CI.
- Le format d'en-tête est restreint pour rester analysable sans PyYAML (voir
  [registries.md](../governance/registries.md)).
- **Exception** : en CI seulement, PyYAML épinglé par empreinte vérifie que
  les en-têtes restent du YAML lu à l'identique par Claude Code et analyse la
  sémantique des workflows ; pour les workflows, cette analyse fait foi.
  Les contrôles locaux restent sans dépendance.
- L'option 4 pourra être reconsidérée quand le client Godot existera.

## Hypothèses
Python 3.10 ou plus récent est disponible sur les postes des contributeurs.

## Vérification prévue
Tests `tools/governance/tests`, CI sur trois systèmes.
