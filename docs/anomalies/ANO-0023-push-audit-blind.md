---
id: ANO-0023
title: "CI : sur un push vers main, les contrôles différentiels comparaient le commit à lui-même"
status: implementee
date: 2026-12-15
owner_role: A16
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0023 — Contrôles différentiels aveugles après un push sur main

Source : réserve R3 de la contre-expertise de LOT-00A (ChatGPT), reproduite
par le producteur avant correction.

## Constat

Le workflow lançait `check.py --base origin/main` pour tous les événements.
Sur un `push` vers `main`, `origin/main` désigne le commit poussé : la base
était HEAD. Reproduction sur un clone jetable, `main` à `2088267` puis un
commit poussé :

| Commit poussé | `--base origin/main` | base = commit précédent |
|---|---|---|
| Doc ordinaire (témoin) | 0 erreur | SCO004 (production directe sur `main`) |
| Corps du mandat verrouillé modifié | LCK002 | LCK002, SCO004 |
| Mandat modifié **et** verrou recalculé | **0 erreur** | LCK003, SCO004, HAR001 |
| `policy.json` affaibli (`*.cs` retiré) | **0 constat** | SCO004, HAR001 |
| `game/A.cs` ajouté | **0 erreur** | SCO002, SCO004 |
| ARB accepté par le commit | LCK001, REG008, TRC004 | idem, plus SCO004 et DEC001 |

Les contrôles non différentiels (LCK002, LCK001) fonctionnaient. Les
contrôles différentiels (LCK003, SCO002, HAR001, DEC001) étaient aveugles.
Le simple changement de base ne suffisait pas : toute fusion légitime aurait
échoué sur SCO004.

## Correction

- **Base choisie selon l'événement**, dans l'étape « Base des contrôles » du
  workflow : `pull_request` utilise `origin/<cible>` ; `push` utilise
  `github.event.before` en mode `--audit` ; un push sans commit précédent
  (SHA nul) ou dont la base est inaccessible fait échouer l'étape ;
  `workflow_dispatch` utilise `origin/main`.
- **Mode `--audit` du harnais** : BAS002 si la base n'est pas un ancêtre de
  HEAD ; SCO008 (information) au lieu de SCO004, le périmètre du lot ayant
  été contrôlé dans la PR. Le reste des contrôles différentiels est
  inchangé.
- **Garde-fous** : `policy.json` exige dans le workflow, hors commentaires,
  la lecture de `github.event.before`, l'appel avec `$GOV_AUDIT`, le groupe
  de concurrence propre à chaque push et `cancel-in-progress` limité aux PR
  (CFG007, recherche de texte : voir ses limites).
- **Compléments après relecture A13** (A13-84 à A13-88) : un run de push
  n'est jamais annulé ; un SHA nul est une erreur ; les fichiers toujours
  interdits de la base restent appliqués ; `--base` vide et `--audit` sans
  base sont refusés.

Résultats après correction, avec `--base <before> --audit` :

| Commit poussé | Résultat |
|---|---|
| Témoin | 0 erreur |
| Mandat modifié | LCK002 |
| Mandat modifié et verrou recalculé | LCK003, HAR001 |
| Harnais affaibli | HAR001 (avertissement) |
| Fichier `.cs` ajouté | SCO002 |
| ARB accepté | LCK001, REG008, TRC004, DEC001 |

Tests :
- `PostMergeAuditTests` (11 tests) et `WorkflowBaseStepTests` (5 tests,
  qui exécutent le script de l'étape), dans `tests/test_checks.py` ;
- trois tests CFG007 ;
- deux tests de ligne de commande, dans `tests/test_cli_hooks.py`.

## Vérification

À vérifier indépendamment par A13 (rapport LOT-00A-R1). Un harnais affaibli
reste un simple avertissement après fusion : c'est voulu (HAR001), la
protection de `main` et la revue du propriétaire font foi.
