# Rapport de livraison — LOT-00X

Lot : LOT-00X, tests du harnais indépendants du statut réel des registres
([mandat](../mandates/LOT-00X-test-registry-isolation.md)). Relecture :
[LOT-00X-independent-review.md](LOT-00X-independent-review.md).

**Convention d'écriture.** Le contrôle REF001 refuse dans un document tout
identifiant absent des registres. Les identifiants fictifs, futurs ou présents
seulement dans la PR nº 2 sont donc écrits sans tiret : « ANO 0025 »,
« ADR 9999 », « ARB 0009 ».

## 1. URL de la PR

<https://github.com/mengpo1/black-circuit/pull/5>, en brouillon, non fusionnée.

PR préparatoires, fusionnées par le propriétaire :

- PR nº 4 (`eac4f72`), sous LOT-00A. Elle corrige un sixième test, qui
  supposait LOT-00A seul mandat du dépôt et bloquait l'inscription de tout
  autre mandat. Le propriétaire l'a autorisée le 2026-12-22. Cette deuxième PR
  de LOT-00A (R02) est justifiée par ce blocage.
- PR nº 3 (`e4d1d07`) : inscription du mandat LOT-00X.

## 2. Branche

`lot-00x-tests-registres`, créée depuis `main` à `e4d1d07`.

## 3. SHA du dernier commit

Correctif : `99063eb500b48c5ca7561dc74f94f372027b58cb`. Les commits suivants
n'ajoutent que les deux rapports du lot. Un fichier ne pouvant citer son propre
commit, la tête de branche est à lire dans la PR.

## 4. Agents réellement mobilisés

| Agent | Demandé | Mobilisation réelle | Preuve |
|---|---|---|---|
| A01 | Coordination | Session de production elle-même | commits de la branche |
| A16 | Correction | Sous-agent `a16-automatisation-regression`, un appel | type d'agent de l'appel, commit `99063eb` |
| A14 | Architecture du harnais | Sous-agent `a14-architecture-harnais`, un appel : inventaire des dépendances analogues | type d'agent de l'appel, section 13 |
| A13 | Relecture | Sous-agent `a13-relecture-independante` | rapport de relecture |

Au plus trois agents ont été actifs en même temps (R17).

## 5. Modèles et niveaux d'effort réellement utilisés

| Agent | Demandé | Configuré | Vérifiable |
|---|---|---|---|
| A01 | Opus, Max | session Opus 5.6 | modèle de la session ; effort non attesté |
| A16 | Sonnet, High | `sonnet`, `high` à l'appel | paramètres de l'appel |
| A14 | Opus, High | `opus`, `high` à l'appel | paramètres de l'appel |
| A13 | Opus, Max | profil `opus`, `max` | en-tête du profil |

Le profil d'A14 déclare l'effort Max. L'appel a imposé High, conformément au
mandat, sans modifier le profil. Le modèle et l'effort effectivement résolus
par l'environnement ne sont pas attestés (R09).

## 6. Répartition du travail

Prévu : A01 15 %, A16 55 %, A14 15 %, A13 15 %. La part réelle n'est pas
mesurable en pourcentage. Mesure disponible, en jetons consommés par le
sous-agent : A16 environ 101 000, A14 environ 139 000. L'inventaire a donc pesé
plus que prévu. A01 n'est pas mesuré.

## 7. Inventaire des fichiers

| Fichier | Changement |
|---|---|
| `tools/governance/tests/helpers.py` | `RepoCase.add_record` : dépose une fiche fictive et sa ligne d'index |
| `tools/governance/tests/test_checks.py` | quatre tests |
| `tools/governance/tests/test_cli_hooks.py` | un test |
| `docs/reports/LOT-00X-delivery-report.md` | ce rapport |
| `docs/reports/LOT-00X-independent-review.md` | relecture A13 |

Aucun changement des contrôles, de `policy.json`, du verrou, des hooks, de la
CI, des registres ni des protections GitHub.

## 8. Contrôles implémentés

Aucun contrôle nouveau. Chaque test crée ses fiches dans sa copie temporaire,
vérifie que l'état de départ est propre, puis ne change que la condition
testée. Les assertions d'origine sont conservées ; seules des vérifications de
départ sont ajoutées.

| Test | Données fictives | Seule mutation | Attendu |
|---|---|---|---|
| `LockTests.test_locking_a_proposal_is_refused` | ARB 9999 proposé, dans la base commitée | entrée ajoutée au verrou | LCK007 |
| `RegistryTests.test_index_status_out_of_date` | ADR 9999 proposée | statut de sa ligne d'index | REG008 |
| `StatusTests.test_decision_cannot_depend_on_proposal` | ADR 9999, qui dépend d'ADR 9998, toutes deux proposées | ADR 9999 acceptée | STA007 |
| `ScopeTests.test_governance_branch_accept_and_lock_is_clean` | ARB 9999 proposé, dans la base commitée | acceptation, index et verrou | aucune erreur, DEC001 |
| `HookTests.test_record_guard_allows_proposals` | ADR 9999 proposée | édition du corps | code 0 |

## 9. Résultats réels des tests

Suite complète, exécutée localement sous Linux, Python 3.13, PyYAML présent
(aucun test ignoré). Pour tenir compte de sa durée, elle est répartie en
processus parallèles ; les 246 tests sont tous exécutés.

| Essai | SHA | Résultat |
|---|---|---|
| Avant correction, `main` + PR nº 2 | `e4d1d07` + `ca8b5b5` | 246 exécutés, **5 échecs**, exactement les cinq du mandat |
| Après correction, branche issue de `main` | `99063eb` | 246 exécutés, 0 échec |
| Après correction, intégration temporaire avec la PR nº 2 | `99063eb` + `1642932` (fusion locale `c41506f`, non poussée) | 246 exécutés, 0 échec, aucun conflit |

La PR nº 2 a été actualisée depuis `main` entre-temps : sa tête est passée de
`ef38c97`, citée par le mandat, à `ca8b5b5` puis `1642932`. Ses huit ARB et
trois ADR restent acceptés dans l'intégration.

Codes de `check.py` :

| Contrôle | Résultat |
|---|---|
| Branche du lot, base `origin/main` | 0 erreur, 3 HAR001 (les trois fichiers de test, RSK-0002) |
| Intégration, base = branche du lot, comme après fusion du correctif | 0 erreur, 11 DEC001 et 1 HAR001, attendus |
| Intégration, base = `main` actuelle | 3 SCO007, attendus : les tests modifiés y paraissent apportés par une branche de gouvernance |

**Pouvoir de détection** (A16, assertions inchangées, sur la branche et sur
l'intégration) :

| Condition retirée ou fautive | Échec obtenu |
|---|---|
| Entrée non ajoutée au verrou | LCK007 absent |
| Index non modifié | REG008 absent |
| Dépendance retirée, ou ADR 9999 laissée proposée | STA007 absent |
| Verrou non exécuté | LCK001 |
| Fichier hors registre ajouté | SCO007 |
| Acceptation par A01 | STA004 |
| Fiche du test du hook acceptée | code 2 au lieu de 0 |

## 10. Résultats réels de la CI

Audit de `main` après la fusion du mandat :
[run 51378870141](https://github.com/mengpo1/black-circuit/actions/runs/51378870141),
vert. Le résultat de la CI de ce lot est à lire dans la PR nº 5, sur sa tête.

## 11. Rapport de relecture indépendante

[LOT-00X-independent-review.md](LOT-00X-independent-review.md).

## 12. Corrections apportées

Les cinq tests d'ANO 0025. Le suivi de la fiche se fera dans la PR nº 2, où
elle se trouve, après fusion de ce lot.

## 13. Limites résiduelles

**D'autres tests dépendent encore de l'état réel des registres.** L'inventaire
d'A14, fait sur `e4d1d07` par simulation dans des clones, a trouvé 44 autres
tests qui échouent dans au moins un événement prévisible. Ils sont hors du
mandat et n'ont pas été corrigés (R04).

| Événement | Effet simulé |
|---|---|
| Dépôt du mandat LOT-00B, proposé ou accepté | 1 échec : `test_reserved_identifier_can_be_deposited_on_a_governance_branch` |
| Création d'ARB 0009, prochain numéro libre | 8 échecs si proposé, 9 si accepté ; 6 tests perdent leur sens |
| LOT-00A passe à `verifiee`, ou `cloturee` | 15 échecs |
| ARB accepté qui autorise un amendement de LOT-00A | 3 échecs, 4 une fois LOT-00A amendé |
| ANO-0012 change de statut ou de décideur | 1 échec dans chaque cas |
| Création d'ADR 0007 | 1 échec |
| Création d'ADR 0009 | 8 échecs si proposée, 9 si acceptée |
| LOT 01A accepté | 1 échec |
| Champ `report` de LOT-00A modifié | 6 échecs |
| Ouverture des fichiers de jeu dans la politique | 5 échecs |

Les trois premiers bloqueront la CI de la branche de gouvernance qui les porte,
et cette branche ne pourra pas corriger les tests (SCO007). C'est la même
impasse qu'ANO 0025. Clore LOT-00X ne provoque aucun échec.

Deux tests ont déjà perdu de leur isolement :
`test_bootstrap_is_extinguished_by_another_mandate_on_base` passe sans son
mandat fictif depuis que LOT-00X est sur `main` (A13-115), et
`test_reserved_identifier_in_text_is_allowed` perdra son sens au dépôt de
LOT-00B.

Autres limites :

- Les fiches fictives supposent libres les numéros 9998 et 9999.
- Les cinq tests partent d'une copie du dépôt réel : ils supposent ce dépôt
  propre pour les contrôles visés.
- `guard_protected_records.py` laisse passer en cas d'erreur interne. Le test du
  hook vérifie que la fiche est valide, mais ne verrait pas une panne sans
  rapport avec elle.
- `report` et `review` ne sont pas déclarés dans le mandat : `docs/mandates/`
  est hors du périmètre. Une branche de gouvernance devra les ajouter avant de
  passer LOT-00X à `implementee` (RPT001, RPT004). L'index des rapports et le
  CHANGELOG sont hors périmètre pour la même raison.

## 14. Arbitrages nécessaires

Un mandat complémentaire limité à `tools/governance/tests/*`, à intégrer
**avant** le dépôt de LOT-00B, le prochain arbitrage et la clôture de LOT-00A.
La décision appartient au propriétaire. Contenu proposé : numéros hors
séquence, mandat et anomalie fictifs au lieu de LOT-00A et d'ANO-0012,
identifiant réservé fictif, et rejeu des événements ci-dessus en réception.

## 15. Recommandations pour le lot suivant

1. Après fusion autorisée de cette PR et audit de `main`, actualiser la PR nº 2,
   y mettre à jour le suivi d'ANO 0025 et vérifier les sept jobs.
2. Soumettre la PR nº 2 au propriétaire.
3. Traiter le mandat complémentaire avant LOT-00B, qui n'est pas commencé.
