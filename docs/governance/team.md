# Équipe permanente

Seize profils spécialisés, définis dans `.claude/agents/`. La liste de
référence (identifiant, nom, modèle, effort) est `tools/governance/policy.json` ;
le contrôle `agents` vérifie chaque profil contre elle et le contrôle
`instructions` vérifie ce tableau et celui d'[AGENTS.md](../../AGENTS.md).

| ID | Rôle | Modèle | Effort | Profil | Charge LOT-00A |
|---|---|---|---|---|---|
| A01 | Directeur technique | opus | max | [a01-directeur-technique](../../.claude/agents/a01-directeur-technique.md) | 25 % |
| A02 | Game designer | opus | high | [a02-game-designer](../../.claude/agents/a02-game-designer.md) | — |
| A03 | Physique automobile | opus | max | [a03-physique-automobile](../../.claude/agents/a03-physique-automobile.md) | — |
| A04 | Intelligence artificielle | opus | max | [a04-intelligence-artificielle](../../.claude/agents/a04-intelligence-artificielle.md) | — |
| A05 | Gameplay | sonnet | high | [a05-gameplay](../../.claude/agents/a05-gameplay.md) | — |
| A06 | Rendu graphique | opus | high | [a06-rendu-graphique](../../.claude/agents/a06-rendu-graphique.md) | — |
| A07 | Conception des circuits | sonnet | high | [a07-conception-circuits](../../.claude/agents/a07-conception-circuits.md) | — |
| A08 | Économie et carrière | sonnet | high | [a08-economie-carriere](../../.claude/agents/a08-economie-carriere.md) | — |
| A09 | Interface et ergonomie | sonnet | medium | [a09-interface-ergonomie](../../.claude/agents/a09-interface-ergonomie.md) | — |
| A10 | Audio | sonnet | medium | [a10-audio](../../.claude/agents/a10-audio.md) | — |
| A11 | Qualité et tests | sonnet | high | [a11-qualite-tests](../../.claude/agents/a11-qualite-tests.md) | — |
| A12 | Documentation et CI | haiku | medium | [a12-documentation-ci](../../.claude/agents/a12-documentation-ci.md) | 10 % |
| A13 | Relecture indépendante | opus | max | [a13-relecture-independante](../../.claude/agents/a13-relecture-independante.md) | 10 % |
| A14 | Architecture du harnais | opus | max | [a14-architecture-harnais](../../.claude/agents/a14-architecture-harnais.md) | 35 % |
| A15 | Simulation et télémétrie | opus | high | [a15-simulation-telemetrie](../../.claude/agents/a15-simulation-telemetrie.md) | — |
| A16 | Automatisation et régression | sonnet | high | [a16-automatisation-regression](../../.claude/agents/a16-automatisation-regression.md) | 20 % |

Les modèles sont désignés par alias (`opus`, `sonnet`, `haiku`) : voir
[model-adaptations.md](model-adaptations.md) pour leur résolution réelle et
les adaptations.

## Équipe active du LOT-00A

Cinq agents au plus actifs simultanément (R17) : A01, A14, A16, A12, A13.
Les autres profils ne sont mobilisés que par un mandat qui le prévoit.

## Structure commune d'un profil

En-tête : `name`, `description`, `model`, `effort`, `tools` (et pour A13
`disallowedTools`, `permissionMode`). Corps : titre `# Axx — Rôle`, puis les
sections Mission, Périmètre, Permissions, Responsabilités, Interdictions,
Interactions, Livrables, Critères de validation, Escalade.

Les profils sont des **instructions** pour Claude Code. Ils ne donnent aucune
garantie technique : les permissions réelles d'un agent dépendent aussi des
réglages de la session qui le lance (voir [governance-checks.md](../testing/governance-checks.md)).
