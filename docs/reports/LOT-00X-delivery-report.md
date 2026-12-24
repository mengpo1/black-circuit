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
sous-agent : A16 environ 101 000, A14 environ 139 000,
A13 environ 269 000. L'inventaire a donc pesé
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
| Intégration de `99063eb`, base = `main` actuelle | 3 SCO007, attendus : les fichiers du lot y paraissent apportés par une branche de gouvernance (5 avec les deux rapports) |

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
vert. Correctif `99063eb` :
[run 51386666866](https://github.com/mengpo1/black-circuit/actions/runs/51386666866),
7 jobs sur 7 verts. Le résultat sur la tête finale, qui n'ajoute que les
rapports, est à lire dans la PR nº 5.

## 11. Rapport de relecture indépendante

[LOT-00X-independent-review.md](LOT-00X-independent-review.md) : avis favorable,
0 bloquant, 0 majeur, 3 mineurs, 2 observations.

## 12. Corrections apportées

Les cinq tests d'ANO 0025. Le suivi de la fiche se fera dans la PR nº 2, où
elle se trouve, après fusion de ce lot.

Après relecture, ce rapport a été corrigé selon A13-117 à A13-121. Le code n'a
pas changé.

## 13. Limites résiduelles

**D'autres tests dépendent encore de l'état réel du dépôt.** L'inventaire
d'A14, fait sur `e4d1d07` par simulation dans des clones, trouve 49 autres tests
qui échouent dans au moins un événement prévisible : 48 dans le tableau
ci-dessous, et `test_unknown_identifier_in_text` si la phrase « Cette page »
quitte la feuille de route. Ils sont hors du mandat et n'ont pas été corrigés
(R04). A13 a rejoué les lignes marquées †.

| Événement | Échecs simulés | Liste |
|---|---|---|
| Dépôt du mandat LOT-00B, proposé ou accepté † | 1 | a |
| Création d'ARB 0009, prochain numéro libre † | 8 si proposé, 9 si accepté | b |
| LOT-00A passe à `verifiee` ou `cloturee` † | 15 | c |
| ARB accepté qui autorise un amendement de LOT-00A † | 3, puis 4 une fois LOT-00A amendé | d |
| LOT 01A accepté † | 1 | e |
| ANO-0012 quitte `implementee` ; close par le propriétaire | 1 ; 2 | f |
| Création d'ADR 0007 | 1 | g |
| Création d'ADR 0009 | 8 si proposée, 9 si acceptée | h |
| Champ `report` de LOT-00A modifié | 6 | i |
| Ouverture des fichiers de jeu dans la politique | 5 | j |

Les cinq premiers bloqueront la CI de la branche de gouvernance qui les porte,
et cette branche ne pourra pas corriger les tests (SCO007). C'est la même
impasse qu'ANO 0025. Clore LOT-00X ne provoque aucun échec.

Tests concernés (un test peut figurer dans plusieurs listes) :

- **a.** `RegistryTests` : `test_reserved_identifier_can_be_deposited_on_a_governance_branch`.
- **b.** `LockTests` : `test_authorization_added_in_same_change_is_not_enough`,
  `test_authorization_is_consumed`,
  `test_authorization_merged_on_base_allows_one_change`,
  `test_well_formed_authorization_in_lock_passes`. `StatusTests` :
  `test_authorizes_change_is_flagged`,
  `test_deferring_a_decision_with_owner_arbitration`,
  `test_new_decision_is_flagged_for_owner`. `CliTests` :
  `test_lock_accepts_owner_authorization` ; si accepté,
  `test_lock_refuses_unaccepted_authorization`.
- **c.** `HookTests` : `test_record_guard_allows_lifecycle_change`,
  `test_record_guard_protects_any_locked_record`. `LockTests` :
  `test_lifecycle_field_change_is_allowed`,
  `test_locked_record_stays_locked_when_deferred`. `RealRepositoryTests` :
  `test_repository_is_clean_against_itself_as_base`. `ScopeTests` :
  `test_bootstrap_applies_while_base_has_no_mandate`,
  `test_change_inside_scope_is_clean`, `test_closed_lot_cannot_be_reused`,
  `test_inactive_lot`,
  `test_mandate_proposed_on_base_cannot_be_accepted_in_production_pr`.
  `StatusTests` : `test_deferring_a_decision_requires_owner_arbitration`,
  `test_deferring_a_decision_with_owner_arbitration`,
  `test_deferring_with_arbitration_added_in_same_change`,
  `test_deferring_with_arbitration_for_another_record`,
  `test_status_change_of_existing_decision_is_flagged`.
- **d.** `StatusTests` : `test_deferring_a_decision_requires_owner_arbitration`,
  `test_deferring_with_arbitration_added_in_same_change`,
  `test_deferring_with_arbitration_for_another_record`. Après amendement,
  `LockTests.test_well_formed_authorization_in_lock_passes`.
- **e.** `ScopeTests` : `test_self_declared_mandate_is_refused`.
- **f.** `StatusTests` : `test_owner_only_act_outside_protected_registry_is_flagged` ;
  à la clôture par le propriétaire, `test_decider_switched_to_owner_is_flagged`.
- **g.** `RegistryTests` : `test_index_row_without_record`.
- **h.** `StatusTests` : `test_deferred_record_must_resume_as_proposal`,
  `test_deleted_terminal_record_against_base`,
  `test_new_decision_is_flagged_for_owner`,
  `test_new_record_created_beyond_acceptance_is_flagged`,
  `test_side_statuses_are_flagged`, `test_status_regression_against_base`,
  `test_terminal_status_change_against_base`. Si proposée,
  `RegistryTests.test_record_missing_from_index` ; si acceptée,
  `CliTests.test_lock_adds_new_decisions` et
  `LockTests.test_new_decision_must_be_locked`.
- **i.** `ReferenceTests` : `test_missing_report_file`. `ReportTests` :
  `test_citation_in_heading_only_is_not_enough`, `test_empty_section`,
  `test_implemented_lot_without_report_field`, `test_missing_section`,
  `test_report_must_cite_lot`.
- **j.** `PostMergeAuditTests` : `test_forbidden_game_file_is_detected`,
  `test_weakened_policy_does_not_hide_forbidden_file`. `ScopeTests` :
  `test_forbidden_game_code`, `test_game_files_are_forbidden_on_any_branch`,
  `test_non_ascii_path_is_seen`.

**Pertes de sens sans échec.** Des tests continueraient de passer sans plus rien
prouver. Avec ARB 0009, ils sont 7 s'il est accepté et 8 s'il est proposé, dont
les quatre `LockTests` en `…_does_not_authorize` et
`test_two_authorizations_at_once_are_refused`. Au dépôt de LOT-00B, ce sera le
cas de `test_reserved_identifier_in_text_is_allowed`. C'est déjà le cas, en
partie, de `test_bootstrap_is_extinguished_by_another_mandate_on_base` : depuis
que LOT-00X est sur `main`, il passe même sans son mandat fictif.

**Durée du job Windows (A13-119).** Il est limité à 600 s et a déjà atteint
542 s sans ce correctif (run 51379170748), contre 483 s pour ce lot. Les
vérifications de départ ajoutent environ 4,7 % de processus git à la suite. Un
dépassement rendrait la CI rouge sans défaut réel. La limite de durée est hors
périmètre.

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
La décision appartient au propriétaire, comme l'ouverture d'une anomalie pour ce
reliquat (A13-118). En attendant, donner au prochain arbitrage le numéro 0010
éviterait l'impasse du numéro 0009. Contenu proposé : numéros hors
séquence, mandat et anomalie fictifs au lieu de LOT-00A et d'ANO-0012,
identifiant réservé fictif, marge du job Windows, et rejeu des événements ci-dessus en réception.

## 15. Recommandations pour le lot suivant

1. Après fusion autorisée de cette PR et audit de `main`, actualiser la PR nº 2,
   y mettre à jour le suivi d'ANO 0025 et vérifier les sept jobs.
2. Soumettre la PR nº 2 au propriétaire.
3. Traiter le mandat complémentaire avant LOT-00B, qui n'est pas commencé.
