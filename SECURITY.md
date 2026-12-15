# Sécurité

Ce dépôt est **public**. Tout ce qui y est poussé, y compris dans une branche
ou un commit supprimé ensuite, doit être considéré comme publié.

## Secrets

- Ne jamais versionner de jeton, clé, mot de passe ou fichier d'identifiants.
- Le contrôle `secrets` (`python3 tools/governance/check.py --only secrets`)
  s'exécute en CI ; il ne détecte que des motifs connus (voir
  [governance-checks.md](docs/testing/governance-checks.md)).
- Si un secret a été poussé : **le révoquer immédiatement** auprès du service
  émetteur, puis prévenir le propriétaire. Réécrire l'historique ne suffit pas.

## Signaler une vulnérabilité

Utiliser le signalement privé de vulnérabilité de GitHub (onglet *Security*)
plutôt qu'un ticket public.
