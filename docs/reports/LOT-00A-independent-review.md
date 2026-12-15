# Relecture indépendante — LOT-00A

Relecteur : A13, exécuté comme sous-agent distinct (modèle `opus`, effort
`max`), en lecture seule sur le dépôt (expériences dans des copies
temporaires hors dépôt). Il n'a pas contribué à la production. Ce document
reprend ses conclusions ; le texte est condensé, les constats, niveaux et
preuves sont repris sans modification de fond.

## Première relecture (commit `6190181`)

Base : `origin/main` = `d1319e3`. Commandes exécutées par A13 :
`check.py` (0 erreur), `check.py --base origin/main` (0 erreur),
`unittest` (128 tests réussis, Python 3.13, 3.12 et 3.11),
`yaml_crosscheck.py` (0 divergence), 16 mutations du code du harnais.

**Avis rendu : non livrable en l'état** — 1 bloquant, 10 majeurs, 6 mineurs,
4 observations.

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-01 | Bloquant | Sortie JSON en cp1252 et CRLF sous Windows : la comparaison inter-plateformes échoue (démontré par simulation) | [ANO-0001](../anomalies/ANO-0001-windows-output.md) |
| A13-02 | Majeur | Un agent peut écrire `decided_by: Jean-François`, accepter un ARB, valider ou clore un lot : CI verte, aucun signal | [ANO-0002](../anomalies/ANO-0002-agent-acceptance.md) |
| A13-03 | Majeur | Une autorisation par ARB est permanente, réutilisable, même après clôture de l'ARB | [ANO-0003](../anomalies/ANO-0003-permanent-authorization.md) |
| A13-04 | Majeur | Reporter ou abandonner une décision acceptée est impossible (LCK004, LCK006) alors que le cycle de vie l'autorise | [ANO-0004](../anomalies/ANO-0004-defer-abandon-locked.md) |
| A13-05 | Majeur | Périmètre désactivé par une branche hors convention ; un mandat ajouté dans la PR définit son propre périmètre | [ANO-0005](../anomalies/ANO-0005-scope-bypass.md) |
| A13-06 | Majeur | Permissions, déclencheurs et épinglage contournables par des syntaxes YAML valides (clé citée, espace, style en ligne) | [ANO-0006](../anomalies/ANO-0006-workflow-syntax.md) |
| A13-07 | Majeur | Secrets non détectés : clés préfixées, valeurs non citées, fichiers UTF-16 ou contenant un NUL | [ANO-0007](../anomalies/ANO-0007-secret-detection.md) |
| A13-08 | Majeur | Le workflow principal peut être renommé ; les modifications du harnais ne produisent aucun constat | [ANO-0008](../anomalies/ANO-0008-harness-tamper.md) |
| A13-09 | Majeur | ARB-0003 vise une vérification inexistante ; job de synthèse ignoré compté comme réussi ; identité des agents et sécurité GitHub absentes | [ANO-0009](../anomalies/ANO-0009-main-protection.md) |
| A13-10 | Majeur | L'en-tête de LOT-00A, rédigé par le producteur, porte la décision du propriétaire et a été verrouillé | [ANO-0010](../anomalies/ANO-0010-lot-00a-header.md) |
| A13-11 | Majeur | 9 mutations sur 16 survivent à la suite de tests (conditions du verrou notamment) | [ANO-0011](../anomalies/ANO-0011-lock-negative-tests.md) |
| A13-12 | Mineur | `reports` accepte 15 titres vides ; la relecture A13 n'est pas contrôlée | RPT002 (sections vides), RPT004 |
| A13-13 | Mineur | `guard_bash.py` laisse passer `--all`, `--mirror`, `git push` sans branche, `-uf`, `gh pr ready` ; bloque à tort `feature/main-menu` | hook réécrit, tests |
| A13-14 | Mineur | Base introuvable (`origin/mian`) : contrôles différentiels verts en silence | BAS001 |
| A13-15 | Mineur | AGT008 ignore MultiEdit et Agent | liste blanche `readonly_allowed_tools` |
| A13-16 | Mineur | Contradictions documentaires (R17, rôle A15, LCK006, workflows, propositions déjà mises en œuvre, livraison annoncée sans preuve, champs non définis, responsable des risques, prérequis) | documentation corrigée |
| A13-17 | Mineur | Hooks non portables (`python3` sous Windows, annotations sous Python < 3.10) | `from __future__ import annotations`, limite documentée |
| A13-18 | Observation | Complexité : environ 1 400 lignes, codes surchargés, double tenue des statuts (index), interdictions dupliquées dans 16 profils, listes codées en dur, `CRITICAL` inutilisé, commit unique | `CRITICAL` retiré ; reste noté pour LOT-00B |
| A13-19 | Observation | CI : double exécution push + PR, `|| true` masquant un plantage, PyYAML épinglé pour un seul environnement, SHA d'actions non vérifiés, JSON comparé quasi constant | push limité à `main`, `|| true` retiré, environnement documenté |
| A13-20 | Observation | Dépôt public : aucun secret ni ressource propriétaire ; prénom du propriétaire et identifiant GitHub publiés (issus du mandat) ; pas de licence ; `.gitignore` et `forbidden_names` divergents ; `deny` ne couvre pas `cat` | ARB-0006 (licence), `.env.*` aligné ; reste au rapport |
| A13-21 | Observation | `model-adaptations.md` sans sortie de commande citée ; REF001 rejette les identifiants futurs | sortie `claude --version` citée |

Points solides relevés : architecture claire et sans dépendance, codes
stables, limites documentées, tests isolés, verrou résistant à une
réécriture dans la même PR et à la désactivation d'un registre, permissions
de CI minimales, aucun secret.

Le premier run de CI (`49504144165`) a par ailleurs échoué sur les quatre
jobs de la matrice pour une cause que la relecture n'avait pas vue : les
sorties JSON étaient écrites dans l'arbre de travail
([ANO-0012](../anomalies/ANO-0012-ci-reproducibility-output.md)).

## Vérification des corrections (commit `81465d4`)

Seconde exécution d'A13 (sous-agent distinct, `opus`, effort `max`, lecture
seule ; expériences dans des copies, 61 mutations du code). Tests : 173
réussis sous Python 3.13, 3.12 et 3.11 ; `check.py --base origin/main` :
0 erreur, 1 DEC001, 39 HAR001.

**Avis rendu : aucun constat bloquant ouvert** ; lot pas encore « corrigé »
au sens du rapport de livraison.

| Constat | Verdict d'A13 |
|---|---|
| A13-01 | Corrigé (démontré par simulation cp1252/CRLF ; CI Windows verte ensuite, run `49510447001`) |
| A13-02 | Partiellement corrigé : signal DEC001, CI verte ; le reste dépend d'ARB-0003 et ARB-0007 |
| A13-03 | Corrigé pour le verrou, avec réserves (deux mutants survivants) |
| A13-04 | Corrigé |
| A13-05 | Partiellement corrigé (voir A13-23, A13-24, A13-26) |
| A13-06 | Corrigé pour les syntaxes démontrées ; échappements YAML vus seulement par PyYAML en CI (conforme à la documentation) |
| A13-07 | Partiellement corrigé : UTF-16 sans BOM et UTF-32 non décodés |
| A13-08 | Partiellement corrigé : un workflow vidé en gardant les chaînes exigées passe ; limite documentée |
| A13-09 | Corrigé dans le dépôt ; application par le propriétaire |
| A13-10 | Accepté comme limite documentée (ARB-0005) |
| A13-11 | Partiellement corrigé : 11 mutants survivants sur le code ajouté |
| A13-12 | Partiellement corrigé : « À compléter » passe RPT002 |
| A13-13 | Partiellement corrigé, avec régressions (A13-25) |
| A13-14, A13-15, A13-17, A13-19 | Corrigés |
| A13-16 | Corrigé pour les points cités ; nouvelles incohérences (A13-31) |
| A13-18 | Non corrigé (observation maintenue : +26 % de code) |
| A13-20, A13-21 | Partiellement corrigés |
| ANO-0012 | Corrigé en local |

Nouveaux constats :

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-22 | Majeur | `"protected": false` dans `policy.json` neutralise le verrou d'un registre (régression) | [ANO-0013](../anomalies/ANO-0013-lock-registry-flag.md) |
| A13-23 | Majeur | Aucun chemin vert pour déposer un mandat, accepter un ARB ou valider un lot | [ANO-0014](../anomalies/ANO-0014-governance-flow.md), ARB-0008 |
| A13-24 | Majeur | Chemins non ASCII sautés par `secrets`, mal lus par `scope` | [ANO-0015](../anomalies/ANO-0015-non-ascii-paths.md) |
| A13-25 | Majeur | Dix formes de push vers `main` passent le nouveau hook (régression) | [ANO-0016](../anomalies/ANO-0016-guard-bash-regressions.md) |
| A13-26 | Mineur | Lot accepté dans sa propre PR de production ; PR depuis une branche nommée `main` | statut exigé sur base et PR ; `main` sans lot seulement sans changement |
| A13-27 | Mineur | Épinglage contourné par une action composite locale | `.github/actions/**` contrôlé (local et PyYAML) |
| A13-28 | Mineur | Hook fondé sur le statut et non sur le verrou ; STA011 ne consomme pas l'ARB | hook fondé sur le verrou ; exception STA011 documentée |
| A13-29 | Mineur | Validation par un agent hors registre protégé sans signal | DEC001 pour `validee`, `cloturee` et tout acte au nom du propriétaire |
| A13-30 | Mineur | Faux positifs bloquants du motif de secrets élargi | valeur retenue seulement si lettres et chiffres, hors URL, chemin, nom qualifié |
| A13-31 | Mineur | Documentation non alignée (champ `review`, responsables, R16, ADR-0002/0003, CHANGELOG, RSK-0002, rapport §12) | documentation corrigée |
| A13-32 | Observation | RPT002 et sous-sections, faux CFG002 sur le mot « permissions », clés YAML dupliquées, `bootstrap_lots`, bruit HAR001, `review` ajouté aux champs modifiables dans la même PR | les trois premiers corrigés ; les autres notés |

Mutants survivants traités par des tests ajoutés : double autorisation,
réécriture d'historique sans changement, STA011 avec ARB d'un autre
enregistrement ou ajouté dans la PR, STA011 limité aux registres protégés,
DEC001 sur changement de statut et sur report, DEC002 sur `authorizes`,
CFG002 de repli, RPT003 sur titre. La suppression de `_utf8_streams()` n'est
détectable que sous Windows (job CI Windows).

## Vérification ciblée des secondes corrections (commit `db7bc9d`)

Troisième exécution d'A13 (`opus`, effort `max`, lecture seule ; 28 mutants
sur le code ajouté). Tests : 197 réussis sous Python 3.13, 3.12 et 3.11.

**Avis rendu : aucun bloquant ouvert ; deux majeurs ouverts (A13-33, A13-36).**

| Constat | Verdict d'A13 |
|---|---|
| A13-22 | Corrigé |
| A13-23 | Partiellement corrigé (dépôt de LOT-00B impossible, A13-33) |
| A13-24 | Corrigé pour les noms UTF-8 (reste A13-38) |
| A13-25 | Corrigé, avec régressions (A13-34, A13-35) |
| A13-26 | Corrigé |
| A13-27 | Partiellement corrigé (action locale hors `.github/actions`) |
| A13-28 | Corrigé |
| A13-29 | Partiellement corrigé (`decided_by` changé sans changement de statut) |
| A13-30 | Corrigé, au prix d'une régression (A13-36) |
| A13-31 | Partiellement corrigé (rapport de livraison périmé) |
| A13-32 | Corrigé pour les trois points traités |

Nouveaux constats :

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-33 | Majeur | Le mandat LOT-00B (identifiant réservé) ne peut pas être déposé | [ANO-0017](../anomalies/ANO-0017-reserved-lot-deposit.md) |
| A13-34 | Mineur | Hook : faux positifs sur un texte mentionnant `git push origin main`, `HEAD` toujours refusé, `--undo=false`, `#` entre guillemets | lecture mot à mot avec `shlex` (guillemets, commentaires, redirections), `HEAD` résolu, motifs `*` et `gh pr -R … merge` refusés |
| A13-35 | Mineur | Hook : coût quadratique de la règle brute (92 s pour 100 Ko) | règle brute retirée ; test de performance |
| A13-36 | Majeur | Régression de la détection de secrets (base64 avec `/`, JWT) | [ANO-0018](../anomalies/ANO-0018-secret-detection-regression.md) |
| A13-37 | Mineur | Mutants survivants sur le code ajouté ; affirmation inexacte du rapport | tests ajoutés (DEC001 sur statuts latéraux, repli CFG002, gouvernance acceptation + verrou, exclusions de secrets une à une, `--prune`, couches du hook) ; rapport corrigé |
| A13-38 | Mineur | Nom de fichier non UTF-8 non analysé, sans signal | SEC004 |
| A13-39 | Observation | Une proposition peut être verrouillée ; ARB-0008 mis en œuvre avant décision | LCK007 ; ARB-0008 laissé au propriétaire |

## Vérification finale (commit `fb17f1b`)

Quatrième exécution d'A13 (`opus`, effort `max`, lecture seule, ciblée sur
A13-33 à A13-39 ; 34 mutants ciblés). Tests : 208 réussis ;
`check.py --base origin/main` : code 0, 0 erreur.

**Avis rendu : aucun bloquant ouvert ; un majeur ouvert (A13-40), régression
du hook introduite par la correction d'A13-34.**

| Constat | Verdict d'A13 |
|---|---|
| A13-33 | Corrigé (dépôt et acceptation de LOT-00B sur `gouvernance-lot-00b` : 0 erreur, DEC001) |
| A13-34 | Corrigé pour les cas signalés, avec régressions (A13-40 à A13-42) |
| A13-35 | Corrigé (99 Ko : 0,05 s contre plus de 120 s) ; règles `gh api` encore quadratiques (limite) |
| A13-36 | Corrigé (clé AWS d'exemple, base64 avec `/` et `+`, JWT détectés) ; base64 commençant par `/` et jetons de type Discord non détectés (limite) |
| A13-37 | Partiellement corrigé (mutants survivants, A13-45) |
| A13-38 | Partiellement corrigé : plantage avec `--base` (A13-43) |
| A13-39 | Corrigé avec `--base` ; limite documentée sans |

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-40 | Majeur | Hook : un « # » masque toute la suite de la commande | [ANO-0019](../anomalies/ANO-0019-guard-bash-comments.md) |
| A13-41 | Mineur | Hook : substitution `$(...)` entre guillemets non inspectée | ANO-0019 |
| A13-42 | Mineur | Hook : `HEAD` résolu dans le répertoire de la session, pas celui de la commande | ANO-0019 |
| A13-43 | Mineur | `check.py` plante à l'affichage d'un nom de fichier non UTF-8 | chemins et messages rendus affichables ; test avec `--base` |
| A13-44 | Observation | Faux positifs sur des chemins relatifs et noms qualifiés longs (compromis d'ANO-0018) | arbitrage du propriétaire, noté au rapport |
| A13-45 | Mineur | 11 mutants sur 22 survivent sur le code ajouté | tests ajoutés pour `~/`, `/bin/bash`, `--no-verify` sur push, les formes d'A13-40 à A13-42 ; le reste noté au rapport |
| A13-46 | Observation | La réservation de LOT-00B n'interdit plus rien | texte de `policy.json` aligné : identifiant citable avant d'exister |

## Contre-vérification du hook

Cinquième passage d'A13 (Opus, effort max, lecture seule) sur `87f227a`,
limité aux corrections d'A13-40 à A13-46. Aucun bloquant.

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-47 | Majeur | Hook : découpage par lignes et `shlex` non POSIX ; « # » cité, chaîne multiligne, guillemet non fermé ou échappé masquent la suite | [ANO-0020](../anomalies/ANO-0020-guard-bash-tokenizer.md) |
| A13-48 | Mineur | Hook : concaténation de guillemets (`"ma"in`, `"--for"ce`) non recomposée | ANO-0020 |
| A13-49 | Mineur | Hook : faux positifs sur du texte cité (heredoc de message de commit, `--body=`, backquotes entre guillemets simples) | ANO-0020 |
| A13-50 | Mineur | Hook : cache de branche non indexé par répertoire ; `cd` d'un sous-shell persistant | ANO-0020 |
| A13-51 | Mineur | Hook : `git commit -n` non détecté | ANO-0020 |
| A13-52 | Mineur | Le test d'A13-43 ne passe pas par le chemin HAR001 avec `--base` | test CLI ajouté (nom non UTF-8 sous `tools/governance`, sortie texte et JSON) |
| A13-53 | Observation | Hook : substitution imbriquée | analyse récursive, testée |
| A13-54 | Observation | Hook : performances | analyse linéaire, test de durée conservé |

### Contre-vérification d'ANO-0020

Sixième passage d'A13 (Opus, effort max, lecture seule) sur `95ba62e`, avec
pushes réels vers un dépôt nu jetable. 213 tests OK ; `check.py --base
origin/main` : 0 erreur. Aucun bloquant.

| ID | Verdict ou niveau | Constat | Suite |
|---|---|---|---|
| A13-47 | Partiellement corrigé | Formes signalées refusées ; autres masquages (A13-55 à A13-58) | ANO-0021 |
| A13-48 | Partiellement corrigé | `$'…'` et GraphQL coupé non recomposés | ANO-0021 |
| A13-49 | Corrigé | — | — |
| A13-50 | Corrigé | autres chemins vers `HEAD` (A13-60) | ANO-0021 |
| A13-51 | Corrigé (options courtes) | abréviations longues (A13-61) | ANO-0021 |
| A13-52 | Corrigé | le test détecte bien la régression (vérifié par mutation) | — |
| A13-53 | Partiellement corrigé | backquotes imbriquées échappées ; imbrication > 4 admise | ANO-0021 |
| A13-55 | Majeur | Heredoc dans `"$(…)"` : apostrophe, guillemet ou parenthèse du corps masquent la suite (push réel vers `main`) | [ANO-0021](../anomalies/ANO-0021-guard-bash-substitutions.md) |
| A13-56 | Mineur | Here-strings, délimiteurs `\EOF`, `E"O"F` | ANO-0021 |
| A13-57 | Mineur | Redirections `2>&1 main`, cible citée avec espace | ANO-0021 |
| A13-58 | Mineur | `$'…'`, `$"…"`, `\`+saut de ligne entre guillemets, `${…}` imbriqué, backquote suivie de `#`, accolades | ANO-0021 |
| A13-59 | Mineur | Corps de heredoc non cité non inspecté | ANO-0021 |
| A13-60 | Mineur | `HEAD` après `checkout`, `{ cd; }`, `pushd`, `--git-dir`, `GIT_DIR=` | ANO-0021 ; `cd x \| true` refusé par prudence |
| A13-61 | Mineur | `-4f`, `--del`, `--no-verif`, `--attr-source`, `git am` | ANO-0021 |
| A13-62 | Mineur | `gh pr -Ro/r merge`, GraphQL coupé par des guillemets | ANO-0021 |
| A13-63 | Mineur | `bash -e -u -x -c`, `bash -c --` | ANO-0021 |
| A13-64 | Mineur | stdin non UTF-8 sous Windows (simulé) | ANO-0021 |
| A13-65 | Observation | Laisse passer sur erreur ; imbrication > 4 admise | imbrication refusée ; comportement sur erreur documenté pour les deux hooks |
| A13-66 | Observation | `subtree push`, `gh api` refs et contenus, `createCommitOnBranch`, `.exe` | refusés ; `send-pack` reste une limite |
| A13-67 | Observation | Faux positifs résiduels | `>&2 #` et `  EOF` corrigés ; mot `git` hors position de commande : limite |

### Vérification d'ANO-0021

Septième passage d'A13 (Opus, effort max, lecture seule) sur `7f18a9a`, avec
pushes réels vers un dépôt nu jetable. 217 tests OK ; `check.py --base
origin/main` : 0 erreur. Aucun bloquant ; aucune régression sur les
commandes courantes.

| ID | Verdict ou niveau | Constat | Suite |
|---|---|---|---|
| A13-55 | Partiellement corrigé | Idiome canonique refusé ; variante `EOF)` (A13-68) | ANO-0022 |
| A13-56 à A13-59, A13-61 à A13-65, A13-67 | Corrigé | — | — |
| A13-60, A13-66 | Partiellement corrigé | Résidus A13-70, A13-73 | ANO-0022 |
| A13-68 | Majeur | Terminateur `EOF)` dans `$(...)` : suite masquée, push réel sur `main` | [ANO-0022](../anomalies/ANO-0022-guard-bash-heredoc-terminator.md) |
| A13-69 | Mineur | Refspec `"$(git branch --show-current)"` sur `main` | ANO-0022 |
| A13-70 | Mineur | `git switch -`, `if cd`, `export GIT_DIR=` ; substitution jugée avec le répertoire initial | ANO-0022 ; le dernier point reste une limite documentée |
| A13-71 | Observation | Script passé à un shell par heredoc ou substitution | limite documentée |
| A13-72 | Observation | `push.default=upstream` | limite documentée |
| A13-73 | Observation | `gh api …/pulls/$PR/merge`, `contents` sans `branch` | ANO-0022 |
| A13-74 | Observation | Faux positifs : nom GraphQL mentionné, `checkout main -- fichier` | ANO-0022 |

### Vérification d'ANO-0022

Huitième passage d'A13 (Opus, effort max, lecture seule) sur `e1bbbbd`,
27 essais comparés à bash 5.2 et à la version précédente du hook, pushes
réels vers un dépôt nu jetable. 218 tests OK ; `check.py --base
origin/main` : 0 erreur. **Aucun bloquant ni majeur** ; aucun faux positif
sur les commandes courantes.

| ID | Verdict ou niveau | Constat | Suite |
|---|---|---|---|
| A13-68, A13-69, A13-70, A13-73, A13-74 | Corrigé | Résidus ci-dessous | — |
| A13-75 | Mineur (régression) | Règle `EOF)` appliquée hors de `$(...)` | limitée aux substitutions ; testé |
| A13-76 | Mineur (régression) | Mutation GraphQL passée par heredoc à `gh api graphql` | refusée ; testé |
| A13-77 | Mineur (régression) | `git checkout main --` sans chemin | branche suivie ; testé |
| A13-78 | Mineur | Branche suivie non appliquée aux sous-répertoires | appliquée ; testé |
| A13-79 | Mineur | Tests manquants (`switch -`, `<<-` avec `EOF)`, `EOF)` hors substitution) | ajoutés |
| A13-80 | Observation | `EOF -)` clôt le heredoc pour bash | règle élargie à toute ligne qui commence par le délimiteur et contient `)` ; testé |
| A13-81 | Observation | Hypothèses non documentées (refspec calculé, `EOF)`, GraphQL) | documentées (section Hooks de governance-checks.md) |
| A13-82 | Observation | `-XPUT` accolé | reconnu ; testé |
| A13-83 | Observation | Faux positif : `cd "$(git rev-parse --show-toplevel)"` puis push de `HEAD` | limite documentée |

Ces derniers compléments (commit suivant `e1bbbbd`) n'ont pas été revérifiés
par A13 : aucun ne touche un constat bloquant ou majeur ; les tests ajoutés
reproduisent chaque forme signalée.

## Synthèse

A13 est intervenu huit fois, toujours comme sous-agent distinct en lecture
seule (Opus 5.5, effort max) : une relecture complète, puis sept
vérifications des corrections, de plus en plus ciblées.

- **Bloquants ouverts : aucun.** Le seul bloquant (A13-01) est corrigé
  depuis `81465d4` (ANO-0001).
- **Majeurs ouverts : aucun.** Les majeurs, enregistrés en ANO-0001 à
  ANO-0022, ont tous été corrigés et vérifiés par A13 au passage suivant. Le
  dernier passage, sur `e1bbbbd`, n'a relevé aucun bloquant ni majeur.
- **Restent ouverts, comme limites documentées ou arbitrages du
  propriétaire :**
  - A13-44 : faux positifs du contrôle de secrets. C'est un compromis
    d'ANO-0018, à arbitrer par le propriétaire.
  - A13-45 : une partie des mutants survivent encore sur le code ajouté.
  - A13-35 et A13-36 : coût des règles `gh api` sur des commandes
    géantes, et formes rares de jetons non détectées.
  - Hook `guard_bash` : A13-70 (une substitution est jugée avec le
    répertoire initial), A13-71 (script passé à un shell), A13-72
    (`push.default`) et A13-83 (faux positif après un `cd` calculé).
- **Non revérifié :** les compléments du commit `bbfc414` (A13-75 à
  A13-83, tous mineurs ou observations) n'ont pas été revus par A13.
  Chaque forme signalée y est reproduite par un test.

Le hook `guard_bash` a concentré la plupart des constats. Ce n'est qu'un
garde-fou : la protection de `main` (ARB-0003) et la CI font foi.

## LOT-00A-R1

### Relecture des corrections R1 à R5 (arbre de travail sur `2088267`)

Neuvième passage d'A13, lancé avec le profil `a13-relecture-independante`
(Opus, effort max, lecture seule), sur une copie jetable du dépôt. Environ
25 essais. Résultats : 238 tests OK, `check.py --base origin/main` sans
erreur. Les fusions légitimes de LOT-00A et R1 sur la vraie base `d1319e3`
passent, en no-ff, en squash et en fast-forward. **Avis : favorable avec
réserves.**

| ID | Niveau | Constat | Suite |
|---|---|---|---|
| A13-84 | Majeur | Runs de push annulés par la concurrence ; `[skip ci]` : changement absorbé sans audit | concurrence par push, jamais annulée, exigée par CFG007 ; `[skip ci]` documenté |
| A13-85 | Majeur | « Aucun agent n'a ce droit » est faux : l'identité partagée est administratrice | limite documentée ; `guard_bash` refuse les écritures sur les rulesets et la protection |
| A13-86 | Mineur | SHA nul accepté sans erreur | erreur de l'étape ; testé |
| A13-87 | Mineur | Audit jugé sur la politique du commit poussé | fichiers interdits de la base appliqués ; testé |
| A13-88 | Mineur | Mutations du branchement non détectées (M3, M4, M5) ; `--base ""` silencieux | CFG007 sans commentaires et exigences exactes ; test CLI `--audit` ; `--base` vide et `--audit` sans base refusés |
| A13-89 | Mineur | Source du check `governance` non épinglée | `integration_id: 15368` |
| A13-90 | Mineur | Deux chiffres de R2 inexacts | corrigés |
| A13-91 | Mineur | Ruleset limité à `main` : redondance surestimée | table corrigée ; ruleset des branches de lot proposé |
| A13-92 | Mineur | Consignes du modèle de rapport comptées comme contenu | commentaires HTML |
| A13-93 | Observation | R4 satisfaisant ; précisions ; test en double | `lifecycle.md` précisé ; doublon retiré |
| A13-94 | Observation | Validation du propriétaire non traçable | section dédiée du rapport R1 ; ARB laissés au propriétaire |
| A13-95 | Observation | Points confirmés : reproduction exacte, pas d'injection, compatibilité bash 3.2 et Git Bash | — |

### Vérification des corrections (commit `d9dc571`)

Dixième passage d'A13, avec le profil `a13-relecture-independante` (Opus,
effort max, lecture seule), environ 20 essais. Résultats : actionlint
1.7.12 sans diagnostic ; 243 tests OK ; 0 erreur de contrôle. Les fusions
réelles sur `d1319e3` passent, en no-ff, en squash et en fast-forward.
**Aucun bloquant ni majeur. Avis : favorable à la clôture, avec réserves
mineures.**

| ID | Verdict ou niveau | Constat | Suite |
|---|---|---|---|
| A13-84, A13-86, A13-88 à A13-94 | Corrigé | — | — |
| A13-85, A13-87 | Partiellement corrigé | Résidus A13-97 et A13-99 | voir ci-dessous |
| A13-96 | Mineur | CFG007 ne garde ni le groupe de concurrence ni le déclencheur | groupe exigé ; limites de CFG007 documentées |
| A13-97 | Mineur | Hook : méthode en minuscules, mutations GraphQL, faux positifs sur les lectures paramétrées | analyse du point d'accès et de la méthode ; GraphQL ; tests |
| A13-98 | Mineur | ARB-0003 contredit main-protection.md | ARB-0003 (en proposition) corrigé |
| A13-99 | Mineur | HAR001 neutralisable par `harness_paths` | chemins de la base ajoutés ; test |
| A13-100 | Mineur | Chiffres périmés | mesures refaites |
| A13-101 | Observation | Même SHA, run annulé, marqueurs de saut, branche par défaut | ruleset sur `refs/heads/main` ; limites documentées |

Ces compléments, tous mineurs, ont été contre-vérifiés au passage suivant.

### Contre-vérification des corrections A13-96 à A13-101 (delta `d9dc571` → `1910b31`)

Onzième passage d'A13, à la demande de la direction de projet. Profil
`a13-relecture-independante`, Opus, effort max, lecture seule, environ
16 essais, périmètre limité au delta. Résultats : 245 tests OK ; 0 erreur
de contrôle ; runs `49580349303`, `49584834556` et `49586345510` en
success ; PR n° 1 en brouillon. **Aucun bloquant ni majeur. Avis :
favorable à la clôture technique de LOT-00A, avec réserves mineures
(A13-102, A13-105).**

| ID | Verdict ou niveau | Preuve ou constat | Suite |
|---|---|---|---|
| A13-96 | Corrigé | W1, W2, W2b, W3 donnent CFG007 ; W4 et W9 restent des limites documentées | — |
| A13-97 | Partiellement corrigé | Minuscules, GraphQL, lectures paramétrées et corps citant le chemin corrigés ; régression A13-102 | voir A13-102 |
| A13-98 | Corrigé | ARB-0003 concorde avec main-protection.md | — |
| A13-99 | Corrigé | HAR001 sur `policy.json` et `guard_bash.py` malgré `harness_paths: []` ; effectif en PR une fois LOT-00A sur `main` | — |
| A13-100 | Partiellement corrigé | Tableau principal et rapport R1 exacts ; répartition par famille périmée (A13-105) | voir A13-105 |
| A13-101 | Partiellement corrigé | Ruleset sur `refs/heads/main`, marqueurs et runs annulés documentés ; puce fusionnée et cas « même SHA » restants (A13-106) | voir A13-106 |
| A13-102 | Mineur (régression du delta) | `gh api -iX DELETE …/rulesets/42` et formes groupées admises (2 → 0) ; gh envoie bien DELETE | options groupées analysées comme pflag ; tests |
| A13-103 | Observation | Faux positif : la mention d'une mutation de protection dans un message est refusée | refus par excès, sans enjeu de sécurité ; limite connue |
| A13-104 | Observation | Deux mutants survivent (clause GraphQL de `judge()`, `--input`) | tests ajoutés (forme sur deux lignes, `--input` sans `-X`) |
| A13-105 | Mineur | Répartition par famille et « six familles » périmées ; nombre de tests d'ANO-0023 | recomptés sur l'état final, avec la méthode de découpage |
| A13-106 | Observation | Puce fusionnée ; cas « même SHA » non documenté | puce séparée ; cas documenté (workflow, governance-checks.md) |
| A13-107 | Observation | ARB-0003 option 1 : contournement « sauf au propriétaire » | aligné sur une liste vide (ARB-0003 en proposition) |
| A13-108 | Observation | Règle `/contents/` limitée aux majuscules | méthode lue par la même analyse ; testé |

Les corrections d'A13-102 à A13-108 ont fait l'objet d'une dernière
vérification ciblée (section suivante).

### Vérification ciblée du delta `1910b31` → `d360910`

Douzième et dernier passage d'A13 : profil `a13-relecture-independante`,
Opus, effort max, lecture seule, 12 essais. Les requêtes envoyées par gh
2.89.0 ont été capturées par un proxy local. Résultats : 246 tests OK et
0 erreur de contrôle. **Aucun bloquant ni majeur. Avis : favorable à la
clôture technique de LOT-00A, avec réserves mineures (A13-109,
A13-110).**

| ID | Verdict ou niveau | Preuve ou constat | Suite |
|---|---|---|---|
| A13-102, A13-104, A13-106, A13-107 | Corrigé | Formes groupées refusées, gh envoie bien `DELETE` ; 15 lectures admises ; mutants d'A13-104 tués | — |
| A13-105 | Corrigé, avec un résidu | Chiffres conformes aux mesures ; résidu dans A13-110 | — |
| A13-108 | Corrigé, avec des résidus | `-X put`, `-iXPUT` refusés ; résidus dans A13-109, A13-111 et A13-112 | — |
| A13-109 | Mineur (régression du delta) | Une option booléenne suivie de `=` fausse l'analyse (`gh api -i=t -X DELETE …`) ; forme peu naturelle | consigné comme limite connue (governance-checks.md) : la direction de projet demande de ne plus étendre le harnais sans anomalie concrète, et le contournement des hooks est un risque accepté |
| A13-110 | Mineur | État final du rapport R1 et nombre de lignes du workflow périmés | corrigés dans ce commit de documentation |
| A13-111 | Observation | Quatre mutants du nouvel analyseur survivent (q/t/p, F, `=`, lecture de `contents`) ; le code refuse bien ces formes | reporté |
| A13-112 | Observation, préexistant | `-H -R:x` ; `branch=` cité dans un autre champ | limite connue (contournement des hooks) |

**Bilan de la relecture de LOT-00A.** Douze passages d'A13. Aucun bloquant
ni majeur n'est ouvert. Restent des réserves mineures et des observations,
toutes consignées comme limites. Le dernier avis est favorable à la clôture
technique.
