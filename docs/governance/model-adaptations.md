# Modèles et niveaux d'effort : vérification et adaptations

Vérifié le 2026-12-15 dans la documentation de Claude Code
(<https://code.claude.com/docs/en/sub-agents> et
<https://code.claude.com/docs/en/model-config>) et sur l'installation utilisée
pour produire LOT-00A : `claude --version` affichait `2.1.347 (Claude Code)`
(API Anthropic). Une autre installation npm, plus ancienne, existe sur la même
machine ; seule la version ci-dessus a été utilisée.

## Alias retenus

| Mandat | Alias dans les profils | Résolution sur l'API Anthropic |
|---|---|---|
| Opus | `opus` | Claude Opus 5.5 |
| Sonnet | `sonnet` | Claude Sonnet 5.5 |
| Haiku | `haiku` | Claude Haiku 5.5 |

Les alias suivent la version la plus récente ; ils évitent de figer un
identifiant de modèle complet qui deviendrait obsolète.

## Niveaux d'effort

Le champ `effort` des profils accepte `low`, `medium`, `high`, `xhigh`, `max`.
Opus 5.5, Sonnet 5.5 et Haiku 5.5 acceptent les cinq niveaux. Les niveaux du
mandat (Max, High, Medium) sont donc repris sans adaptation : `max`, `high`,
`medium`.

## Adaptations et limites

- **Autres fournisseurs.** Sur Amazon Bedrock ou Google Cloud, `sonnet` et
  `haiku` peuvent désigner des versions antérieures (Sonnet 4.5, Haiku 4.5)
  qui **n'acceptent aucun niveau d'effort** : le champ est alors ignoré.
  Sur Opus 4.6 et Sonnet 4.6, `xhigh` retombe sur `high`. Aucun profil
  n'utilise `xhigh`.
- **Variable d'environnement.** `CLAUDE_CODE_EFFORT_LEVEL` l'emporte sur le
  champ `effort` d'un profil.
- **Champs inconnus.** Claude Code ignore sans erreur un champ d'en-tête
  inconnu ou mal orthographié. Le contrôle `agents` compense en exigeant les
  champs attendus et leurs valeurs.
- **Lecture seule de A13.** `tools: Read, Grep, Glob, Bash` (liste blanche
  vérifiée par AGT008), `disallowedTools: Edit, Write, MultiEdit, NotebookEdit` et
  `permissionMode: plan` retirent les outils d'écriture ; l'outil `Bash` reste
  disponible pour exécuter contrôles et tests. Une commande shell peut
  techniquement écrire : la lecture seule de A13 repose aussi sur sa consigne.
- **Profils non chargés par la session de production.** La session qui a
  produit LOT-00A a démarré avant la création de `.claude/agents/` ; les
  profils n'étaient donc pas disponibles comme types d'agents. Voir le
  rapport de livraison pour les agents réellement mobilisés.
