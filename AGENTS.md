# AGENTS.md — Instructions pour tout agent contributeur

Ce fichier s'adresse à tout agent (Claude Code ou autre) qui travaille sur ce
dépôt. Il prime sur les habitudes générales de l'agent ; le mandat actif et le
propriétaire priment sur ce fichier.

## Projet

Black Circuit est un jeu **original** de course automobile arcade en vue de
dessus (Godot 4, C#), inspiré des mécaniques de jeux des années 1990 sans en
reprendre aucun contenu. Le dépôt est **public**.

État actuel : gouvernance et harnais de production uniquement. Aucun code de
jeu, de physique ou de client Godot n'existe ni ne doit être créé hors mandat.

## Avant toute production

1. Lire le mandat actif dans [docs/mandates/](docs/mandates/README.md) : branche,
   périmètre (`scope_allowed`, `scope_forbidden`), livrables.
2. Travailler sur la branche du mandat, jamais sur `main` (R01).
3. Lire les [règles de production](docs/governance/production-rules.md) et le
   [cycle de vie](docs/governance/lifecycle.md).

## Règles de production

| Règle | Résumé |
|---|---|
| R01 | Une branche par lot, déclarée dans le mandat |
| R02 | Une PR par lot sauf justification |
| R03 | PR en brouillon à la livraison initiale |
| R04 | Aucun élargissement silencieux du mandat |
| R05 | Aucun arbitrage fonctionnel implicite : ADR, MEC, ARB, LOT acceptés par le propriétaire seul |
| R06 | Aucun changement de décision acceptée sans ARB accepté et fusionné |
| R07 | Aucun test supprimé ou désactivé pour masquer une anomalie |
| R08 | Aucune affirmation de réussite sans preuve citée |
| R09 | Toute hypothèse est signalée |
| R10 | Toute limitation est documentée |
| R11 | Aucun secret dans le dépôt public |
| R12 | Aucune fusion automatique, aucun push sur `main` |
| R13 | Aucune ressource propriétaire des jeux de référence ou de tiers |
| R14 | Pas de surarchitecture sans besoin démontré |
| R15 | Une proposition n'est jamais une décision |
| R16 | Relecture indépendante (A13, lecture seule) avant livraison |
| R17 | Cinq agents au plus actifs simultanément |

Le texte complet fait foi : [production-rules.md](docs/governance/production-rules.md).

## Registres

ADR (décisions), MEC (mécaniques), ANO (anomalies), ARB (arbitrages), RSK
(risques), LOT (mandats), EXP (expérimentations). Un fichier par entrée ;
formats dans [registries.md](docs/governance/registries.md). Créer un
enregistrement au statut `proposition` ; ne jamais poser soi-même
`decided_by: Jean-François`.

## Contrôles à exécuter avant de livrer

```sh
python3 tools/governance/check.py --base origin/main
python3 -m unittest discover -s tools/governance/tests -t tools/governance
```

Aucune erreur ne doit subsister. Un constat que l'on ne sait pas corriger
devient une ANO, jamais une exception silencieuse.

## Équipe

| ID | Rôle | Modèle | Effort | Profil |
|---|---|---|---|---|
| A01 | Directeur technique | opus | max | `a01-directeur-technique` |
| A02 | Game designer | opus | high | `a02-game-designer` |
| A03 | Physique automobile | opus | max | `a03-physique-automobile` |
| A04 | Intelligence artificielle | opus | max | `a04-intelligence-artificielle` |
| A05 | Gameplay | sonnet | high | `a05-gameplay` |
| A06 | Rendu graphique | opus | high | `a06-rendu-graphique` |
| A07 | Conception des circuits | sonnet | high | `a07-conception-circuits` |
| A08 | Économie et carrière | sonnet | high | `a08-economie-carriere` |
| A09 | Interface et ergonomie | sonnet | medium | `a09-interface-ergonomie` |
| A10 | Audio | sonnet | medium | `a10-audio` |
| A11 | Qualité et tests | sonnet | high | `a11-qualite-tests` |
| A12 | Documentation et CI | haiku | medium | `a12-documentation-ci` |
| A13 | Relecture indépendante | opus | max | `a13-relecture-independante` |
| A14 | Architecture du harnais | opus | max | `a14-architecture-harnais` |
| A15 | Simulation et télémétrie | opus | high | `a15-simulation-telemetrie` |
| A16 | Automatisation et régression | sonnet | high | `a16-automatisation-regression` |

Détails : [team.md](docs/governance/team.md). Profils : `.claude/agents/`.

## Livraison d'un lot

PR en brouillon vers `main`, rapport de livraison et rapport de relecture A13
dans `docs/reports/`, déclarés dans le mandat (`report`, `review`). Ne pas
fusionner. Ne pas commencer le lot suivant sans mandat.
