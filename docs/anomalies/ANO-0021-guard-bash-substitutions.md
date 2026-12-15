---
id: ANO-0021
title: "Hook guard_bash.py : un heredoc dans une substitution masquait la suite de la commande"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A, ANO-0020]
---

# ANO-0021 — Un heredoc dans une substitution masquait la suite

Source : constat A13-55 de la contre-vérification d'ANO-0020 par A13, avec
les mineurs A13-56 à A13-64 et les observations A13-65 à A13-67.

## Constat

La fin d'une substitution `$(...)` était cherchée par un balayage séparé qui
ignorait heredocs et commentaires. Une apostrophe, un guillemet impair ou
une parenthèse non fermée dans le corps d'un heredoc (l'idiome habituel des
messages de commit) faisait ignorer la suite, dont un push vers `main`
démontré sur un dépôt jetable. Mineurs associés : here-strings `<<<`,
délimiteurs cités (`\EOF`, `E"O"F`), cibles de redirection citées ou
`>&2`, `$'...'` et `$"..."`, continuation de ligne entre guillemets,
`${...}` imbriqués, accolades, corps de heredoc non cité non inspecté,
`HEAD` après `git checkout`/`switch`, `{ cd ...; }`, `pushd`, `--git-dir`,
`GIT_DIR=`, options abrégées (`--del`, `--no-verif`), chiffres dans un
groupe d'options (`-4f`), `--attr-source`, `git am -n`, `gh pr -Ro/r`,
GraphQL coupé par des guillemets, `bash -e -c`, `bash -c --`, lecture de
stdin hors UTF-8 sous Windows, imbrication profonde admise.

## Correction

Analyseur récursif : une substitution (`$(...)`, `<(...)`, backquotes) est
lue par le même analyseur que la commande, heredocs compris, puis jugée.
Redirections lues comme des mots complets ; `<<<` et délimiteurs cités
traités ; `$'...'` décodé ; corps de heredoc non cité inspecté ; accolades
développées ; branche suivie après `checkout`/`switch` ; `{`, `pushd`,
`--git-dir`, `GIT_DIR=` ; abréviations d'options refusées ; stdin lu en
UTF-8 ; au-delà de quatre niveaux d'imbrication, refus. Écritures sur `main`
par `git subtree push` et `gh api` (refs, contenus, `createCommitOnBranch`)
refusées. Tests pour chaque forme démontrée (`tests/test_cli_hooks.py`).

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
