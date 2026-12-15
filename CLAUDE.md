# CLAUDE.md

Instructions de projet pour Claude Code. Les règles communes à tous les agents
sont dans AGENTS.md, importé ci-dessous ; ce fichier n'ajoute que ce qui est
propre à Claude Code.

@AGENTS.md

## Spécifique à Claude Code

- Les profils d'agents sont dans `.claude/agents/` ; les mobiliser selon le
  mandat actif, cinq au plus en même temps (R17).
- Les hooks de `.claude/settings.json` bloquent les écritures sur les
  décisions acceptées (R06) et les commandes de fusion ou de push sur `main`
  (R12). Ce sont des garde-fous, pas des garanties : la CI fait foi.
- Ne jamais contourner un hook ou un contrôle en échec ; signaler le blocage.
- Exécuter les contrôles avec la commande indiquée dans AGENTS.md avant
  d'affirmer qu'un travail est terminé (R08).
- Langue de travail : français pour la documentation et les messages.
