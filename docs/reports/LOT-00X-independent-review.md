# Relecture indépendante — LOT-00X

Relecteur : A13, sous-agent distinct (`a13-relecture-independante`), en lecture
seule, essais dans des clones temporaires. Il n'a pas contribué à la production.
Objet : correctif `99063eb` et rapport au commit `dbfe5ce`. Texte condensé et
transcrit par la session de production ; constats, niveaux et preuves repris sans
modification de fond. Les identifiants absents des registres sont écrits sans
tiret (REF001).

## Synthèse

**Avis favorable : 0 bloquant, 0 majeur, 3 mineurs, 2 observations.** Le
correctif est conforme au mandat et n'appelle aucune modification. Les
corrections demandées portent sur le rapport et la description de la PR.

- Périmètre : cinq fichiers, tous autorisés, aucun fichier de production.
  246 tests avant et après, mêmes noms, aucun saut ajouté.
- Assertions identiques. Seule la cible du test du hook change, ce qui est
  nécessaire.
- Isolation : les cinq tests passent quel que soit le statut des fiches réelles.
- Détection équivalente à celle des anciens tests.

## Constats

| ID | Niveau | Constat | Suite donnée par la production |
|---|---|---|---|
| A13-117 | Mineur | Chiffres inexacts dans l'inventaire (section 13) : 48 tests dans le tableau et 49 au total au lieu de 44 ; 7 ou 8 pertes de sens avec ARB 0009 au lieu de 6 ; cinq événements bloquants au lieu de trois ; un seul test a déjà perdu de son isolement | Rapport corrigé |
| A13-118 | Mineur | Inventaire non nominatif, traces éphémères ; proposer une anomalie pour ce reliquat | Liste nominative ajoutée ; anomalie proposée au propriétaire (section 14) |
| A13-119 | Mineur | Surcoût des vérifications de départ (environ 4,7 % de processus git) et faible marge du job Windows : 542 s atteints sur 600 s sans ce correctif, 483 s avec | Documenté en section 13. Variante facultative, moins coûteuse, non retenue : elle retirerait la comparaison à la base de l'état de départ |
| A13-120 | Observation | Référence A13-115 introuvable dans le dépôt | Remplacée par la description du constat ; relecture de la PR nº 4 résumée ci-dessous |
| A13-121 | Observation | Description de la PR provisoire, run de CI à citer, 5 SCO007 au lieu de 3 avec les rapports | PR et rapport complétés |

## Contrôles exécutés par A13

| Contrôle | Résultat |
|---|---|
| `check.py --base origin/main` sur `dbfe5ce` | 0 erreur, 3 HAR001 |
| Trace des cinq tests | départ propre ; base commitée avant mutation pour les deux tests différentiels ; seule la condition testée change |
| 16 variantes changeant le statut de toutes les fiches réelles | 5 réussis sur 5 à chaque fois |
| Cinq tests sur la PR nº 2 (`1642932`) sans correctif | 5 échecs |
| Cinq tests sur `dbfe5ce` + `1642932` | 5 réussis, aucun conflit |
| 13 mutations des tests, sur la branche et l'intégration | 26 échecs attendus sur 26 |
| 16 affaiblissements des contrôles ou du hook | 15 détectés, comme avec les anciens tests ; la panne interne du hook ne l'est pas, limite déclarée |
| Intégration, base = branche du lot | 0 erreur, 11 DEC001, 1 HAR001 |
| LOT-00B, ARB 0009, LOT-00A vérifié ou clos, LOT 01A, ARB autorisant LOT-00A (suite entière) | échecs conformes à l'inventaire |
| LOT-00X à `implementee` avec `report` et `review` (suite entière) | 246 réussis |
| Intégration, toutes les fiches closes sauf LOT-00A et ANO-0012 | 246 réussis |
| Runs 51378870141 et 51386666866 | verts, 7 sur 7 |

## Limites déclarées par A13

- Suite entière non rejouée sur les deux états livrés ; journaux relus.
- Lignes de l'inventaire sans † vérifiées seulement dans les sorties d'A14.
- Intégration avec la PR nº 2 testée sous Linux et Python 3.13 seulement.
- Agents mobilisés, efforts et jetons déclarés non vérifiables par A13.
- Les corrections du rapport faites après cette relecture n'ont pas été relues
  par A13.

## Relecture de la PR nº 4 (commit `4c8d185`, sous LOT-00A)

Avis favorable, 0 bloquant, 0 majeur.

| ID | Niveau | Constat |
|---|---|---|
| A13-113 | Mineur | Justifier la deuxième PR de LOT-00A (R02) : fait dans la PR nº 4 et en section 1 du rapport |
| A13-114 | Mineur | Le test corrigé dépend encore du statut de LOT-00A, comme d'autres : voir l'inventaire |
| A13-115 | Observation | `test_bootstrap_is_extinguished_by_another_mandate_on_base` passe sans son mandat fictif une fois LOT-00X sur `main` |
| A13-116 | Observation | La PR nº 3 devait être mise à jour depuis `main` après cette fusion : fait |
