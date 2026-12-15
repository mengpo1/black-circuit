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

## Vérification des corrections

À compléter par A13 après sa seconde relecture.

## Synthèse

À compléter après vérification des corrections.
