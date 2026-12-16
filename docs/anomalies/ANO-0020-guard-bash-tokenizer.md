---
id: ANO-0020
title: "Hook guard_bash.py : guillemets et chaînes multilignes masquaient la suite de la commande"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A, ANO-0019]
---

# ANO-0020 — Guillemets et chaînes multilignes masquaient la suite de la commande

Source : constat A13-47 de la contre-vérification du hook par A13, avec les
mineurs A13-48 à A13-51 et l'observation A13-53.

## Constat

La correction d'ANO-0019 découpait la commande par lignes avant l'analyse
lexicale `shlex` (mode non POSIX). Un « # » entre guillemets, un message de
commit multiligne, un guillemet non fermé ou un guillemet échappé faisaient
ignorer le reste de la commande, dont un push vers `main` ou un push forcé.
Mineurs associés : concaténation de guillemets (`"ma"in`) non recomposée,
faux positifs sur du texte cité (heredoc, `--body=`), cache de branche non
indexé par répertoire, `cd` dans un sous-shell persistant, `git commit -n`
non détecté.

## Correction

Analyseur lexical en une seule passe : guillemets sur plusieurs lignes,
échappements, commentaires seulement en début de mot non cité, opérateurs,
redirections, corps de heredoc ignorés, substitutions `$(...)` et backquotes
inspectées récursivement (hors guillemets simples). Les mots sont recomposés
après retrait des guillemets. Pile de répertoires pour les sous-shells, cache
de branche par répertoire, détection de `-n` dans les groupes d'options
courtes de `git commit` en tenant compte des options à valeur (`-m`, `-F`,
`-C`, `-c`, `-t`, `-S`, `-u`). Tests positifs et négatifs pour chaque forme
démontrée (`tests/test_cli_hooks.py`).

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
