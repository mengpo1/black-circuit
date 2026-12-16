---
id: ANO-0022
title: "Hook guard_bash.py : un terminateur « EOF) » masquait la suite de la commande"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A, ANO-0021]
---

# ANO-0022 — Un terminateur « EOF) » masquait la suite

Source : constat A13-68 de la vérification d'ANO-0021 par A13, avec les
mineurs A13-69 et A13-70 et les observations A13-73 et A13-74.

## Constat

Dans `$(...)`, bash termine un heredoc sur une ligne qui commence par le
délimiteur suivi de `)` (`EOF)`), puis relit la suite de la ligne. Le hook
exigeait une ligne strictement égale au délimiteur et prenait tout le reste
de la commande pour le corps : `git commit -m "$(cat <<'EOF'⏎…⏎EOF)" && git
push origin main` était admis et poussait réellement sur `main`.
Mineurs associés : refspec calculé par substitution
(`"$(git branch --show-current)"`), `git switch -`, `if cd …; then`,
`export GIT_DIR=`, numéro de PR non littéral dans `gh api …/merge`,
écriture de contenu par l'API sans branche ; faux positifs sur la simple
mention d'un nom GraphQL et sur `git checkout main -- fichier`.

## Correction

Un délimiteur suivi de `)` clôt le heredoc et la suite de la ligne est
relue. Un refspec issu d'une substitution est résolu comme `HEAD` (branche
courante). `git switch -` rend la branche inconnue (push de `HEAD` refusé).
Mots-clés `if`, `then`, `while`… ignorés en tête ; `export GIT_DIR=` suivi.
`gh api` : numéro de PR quelconque, `contents` en `PUT`/`DELETE` sans
`branch=` refusés. Noms GraphQL cherchés dans les mots de `gh api` seulement ;
`checkout … -- fichiers` ne change pas la branche suivie. Tests pour chaque
forme (`tests/test_cli_hooks.py`).

Complément après vérification par A13 (A13-75 à A13-82) : la règle `EOF)`
ne s'applique qu'à l'intérieur de `$(...)` et couvre toute ligne qui
commence par le délimiteur et contient `)` ; une mutation GraphQL passée
par heredoc ou substitution à `gh api graphql` est refusée ;
`git checkout main --` sans chemin change la branche suivie ; la branche
suivie vaut aussi pour les sous-répertoires ; `-XPUT` accolé reconnu.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
