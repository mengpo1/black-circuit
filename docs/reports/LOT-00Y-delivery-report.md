# Rapport de livraison — LOT-00Y

Lot : LOT-00Y, isolation des tests du harnais vis-à-vis de l'état réel du dépôt
([mandat](../mandates/LOT-00Y-test-isolation.md)). Anomalie traitée :
[ANO-0026](../anomalies/ANO-0026-tests-coupled-to-repository-state.md).
Relecture : [LOT-00Y-independent-review.md](LOT-00Y-independent-review.md).

**Convention d'écriture.** Le contrôle REF001 refuse un identifiant absent des
registres. Les identifiants fictifs ou futurs sont écrits sans tiret :
« ARB 0009 », « LOT 99Y ».

## 1. URL de la PR

<https://github.com/mengpo1/black-circuit/pull/7>, en brouillon, non fusionnée.

## 2. Branche

`lot-00y-isolation-tests`, créée depuis `main` à `c018fea`, après l'audit vert du
mandat ([run 51559950914](https://github.com/mengpo1/black-circuit/actions/runs/51559950914)).

## 3. SHA du dernier commit

Correctif, en cinq commits :

| Commit | Contenu |
|---|---|
| `f0b6b01` | registre fictif, 57 tests |
| `0bc2e26` | vérification de départ d'un test, en-tête ; version relue par A13 |
| `05c6dca` | corrections A13-129 et A13-130 |
| `d24ec3b` | 58e test, accord du propriétaire |
| `9c84604` | 59e test, accord du propriétaire ; **version finale du correctif** |

Les commits suivants n'ajoutent que les deux rapports. Un fichier ne pouvant
citer son propre commit, la tête de branche est à lire dans la PR.

## 4. Agents réellement mobilisés

| Agent | Mission | Mobilisation réelle |
|---|---|---|
| A01 | Coordination | Session de production elle-même : rejeu des événements, mesures, rapport |
| A14 | Architecture et isolation | Deux appels du sous-agent `a14-architecture-harnais` : analyse avant le mandat, vérification du correctif |
| A16 | Correction | Deux appels du sous-agent `a16-automatisation-regression` : scénarios avant le mandat, correctif |
| A13 | Relecture | Deux appels du sous-agent `a13-relecture-independante` : relecture, contrôle des corrections |

Quatre rôles en tout : la limite de cinq agents simultanés est respectée (R17).

## 5. Modèles et niveaux d'effort réellement utilisés

| Agent | Demandé | Configuré à l'appel |
|---|---|---|
| A01 | Opus, High | session Opus 5.6, effort non attesté |
| A14 | Opus, High | `opus`, `high` |
| A16 | Sonnet, High | `sonnet`, `high` |
| A13 | Opus, Max | `opus`, `max` |

Le modèle et l'effort effectivement résolus par l'environnement ne sont pas
attestés (R09).

## 6. Répartition du travail

Prévu : A01 10 %, A14 20 %, A16 50 %, A13 20 %. La part réelle n'est pas
mesurable en pourcentage (R10).

## 7. Inventaire des fichiers

| Fichier | Changement |
|---|---|
| `tools/governance/tests/helpers.py` | registre fictif, modification de la politique de la copie, refus d'un identifiant déjà pris par `add_record` |
| `tools/governance/tests/test_checks.py` | 52 des 57 tests, les 2 tests supplémentaires approuvés, un test ajouté |
| `tools/governance/tests/test_cli_hooks.py` | 5 des 57 tests |
| `docs/reports/LOT-00Y-delivery-report.md` | ce rapport |
| `docs/reports/LOT-00Y-independent-review.md` | relecture A13 |

Aucun contrôle, politique, verrou, hook, workflow, registre réel ou réglage
GitHub n'a changé.

## 8. Contrôles implémentés

Aucun contrôle de production nouveau.

**Registre fictif.** `RepoCase.use_fictive_registry` retire de la copie
temporaire les fiches réelles et leurs lignes d'index, puis dépose un mandat
LOT-00A fictif au statut `implementee`, son rapport, sa relecture, une anomalie
et un verrou recalculé. Elle vérifie que ce départ est propre. La politique, les
documents, le workflow et les hooks restent ceux du dépôt.

**59 tests traités.** Le mandat en examinait 59 et en faisait traiter 57, les
deux autres étant des contrats à garder tels quels. Le propriétaire en a ajouté
deux, hors de cette liste, le 24 décembre 2026 :

| Mécanisme | Tests | Lesquels |
|---|---|---|
| Registre fictif, classe entière | 20 | 12 `LockTests`, 8 `ReportTests` |
| Registre fictif, appel nommé | 30 | 16 `StatusTests`, 6 `ScopeTests`, 2 `RegistryTests`, 1 `ReferenceTests`, 3 `CliTests`, 2 `HookTests` |
| Identifiant réservé fictif (LOT 99Y) | 2 | `test_reserved_identifier_can_be_deposited_on_a_governance_branch`, `test_reserved_identifier_in_text_is_allowed` |
| Motif interdit fictif | 3 | `test_non_ascii_path_is_seen`, `test_forbidden_game_file_is_detected`, `test_weakened_policy_does_not_hide_forbidden_file` |
| Note propre au test | 1 | `test_unknown_identifier_in_text` |
| Branche valide sur le dépôt réel | 1 | `test_repository_is_clean_against_itself_as_base` |
| Registre fictif, ajoutés par le propriétaire | 2 | `test_bootstrap_is_extinguished_by_another_mandate_on_base`, `test_deleted_decided_record_against_base` |
| Inchangés, contrat voulu | 2 | `test_forbidden_game_code`, `test_game_files_are_forbidden_on_any_branch` |

- **Test ajouté** : `FictiveRegistryTests.test_fictive_registry_is_clean`, avec et
  sans base. La suite passe de 246 à 247 tests ; 64 utilisent le registre fictif.
- **Effet de l'isolation par classe** : 11 autres `LockTests`, hors des 59,
  utilisent aussi le registre fictif. Leurs assertions sont inchangées.
- **Assertions** : aucune n'est retirée. Une seule ligne existante change : le test
  de santé du dépôt réel passe `branch="main"`. Tous les contrôles y restent
  exécutés. Il ne vérifie plus le statut ni la branche de LOT-00A (SCO003,
  SCO005), qui étaient la dépendance accidentelle.
- **Données de test** : deux tests d'arbitrage visaient une fiche absente du
  registre fictif, ce qui affaiblissait leur détection (A13-129). Ils visent
  maintenant l'anomalie fictive.
- **Gardés sur la copie réelle** : les deux `RealRepositoryTests`, le dépôt d'un
  réservé, `test_governance_branch_accept_and_lock_is_clean`,
  `test_regular_merge_is_clean`, `test_well_formed_acceptance_is_clean`,
  `test_reserved_identifier_in_text_is_allowed`,
  `test_unknown_identifier_in_text`, `test_non_ascii_path_is_seen`,
  `test_forbidden_game_file_is_detected`,
  `test_weakened_policy_does_not_hide_forbidden_file`, les deux contrats, et tous
  les autres tests non cités ci-dessus.

## 9. Résultats réels des tests

Linux, Python 3.13.18, git 2.43.0, PyYAML présent, aucun test ignoré.

**Événements, avant et après.** Chaque événement est joué dans une copie
indépendante, avec la suite complète. Avant : `c018fea`, 246 tests. Après :
`9c84604`, 247 tests. `check.py` ne relève aucune erreur dans les 38 essais.

| Événement | Échecs avant | Échecs après |
|---|---|---|
| Dépôt de LOT-00B, proposé / accepté | 1 / 1 | 0 / 0 |
| ARB 0009, proposé / accepté | 8 / 9 | 0 / 0 |
| LOT-00A `verifiee` / `cloturee` | 15 / 15 | 0 / 0 |
| ARB accepté qui autorise l'amendement de LOT-00A | 3 | 0 |
| LOT-00A amendé | 4 | 0 |
| LOT 01A, proposé / accepté | 0 / 1 | 0 / 0 |
| ANO-0012 `verifiee` / `cloturee` | 1 / 2 | 0 / 0 |
| ADR 0007 créée | 1 | 0 |
| ADR 0009, proposée / acceptée | 8 / 9 | 0 / 0 |
| Champ `report` de LOT-00A modifié | 6 | 0 |
| Champ `review` de LOT-00A modifié | 2 | 0 |
| Politique ouverte aux fichiers de jeu | 5 | 2, les deux contrats voulus |
| Phrase de la feuille de route modifiée | 1 | 0 |

**Pouvoir de détection** (scripts d'A16, copies jetables, rejoués à `9c84604`) :

- 45 altérations volontaires de contrôles : chacun des 57 tests et le test ajouté
  échouent face à celle qui les vise, sur l'état actuel et après un cumul
  d'événements. Elles rendent muet, inversent ou élargissent un contrôle :
  arbitrages et verrou, statuts et décisions, références et registres, rapports
  et relecture, périmètre et politique, ligne de commande et hook.
- Condition fautive retirée : les 43 tests négatifs échouent, assertion inchangée.
  Les 14 tests positifs échouent quand le contrôle devient trop strict ou, pour
  l'un d'eux, quand `lock` n'ajoute plus rien.
- Tests corrigés ou ajoutés après la relecture : chaque test échoue face à
  l'altération correspondante, dans l'état actuel, après clôture de LOT-00A et
  avec un index sans saut de ligne final. À `0bc2e26`, les pannes visées par
  A13-129 passaient inaperçues, celles des 58e et 59e tests l'étaient après la
  clôture de LOT-00A.
- Les huit faux succès possibles détectent de nouveau la panne après l'événement
  concerné :

| Test | Contrôle altéré, désormais détecté |
|---|---|
| `test_proposed_arbitration_does_not_authorize` | statut et décideur de l'arbitrage ignorés |
| `test_arbitration_accepted_by_agent_does_not_authorize` | décideur ignoré |
| `test_closed_arbitration_does_not_authorize` | statut ignoré |
| `test_arbitration_for_another_record_does_not_authorize` | cible ignorée |
| `test_two_authorizations_at_once_are_refused` | nombre d'autorisations ignoré |
| `test_reserved_identifier_in_text_is_allowed` | identifiants réservés ignorés |
| `test_forward_transition_is_clean` | toute transition refusée |
| `test_subsections_count_as_content` | sous-section comptée comme section |

**Performance.** Exécutions normales, même base `c018fea`, mêmes fiches réelles,
même machine :

| Mesure | Avant, `c018fea` | Après, `9c84604` | Écart |
|---|---|---|---|
| Tests exécutés | 246 | 247 | +1 |
| Processus git lancés | 8 641 | 5 148 | −40,4 % |
| Durée locale, quatre processus en parallèle | 122,8 s | 88,3 s | −28 %, indicatif |

A13 a mesuré séparément, avec la commande de référence en un seul processus,
442 s à `c018fea` et 284 s à `0bc2e26`, soit −36 %. Cette commande est
`python3 -m unittest discover -s tools/governance/tests -t tools/governance`.

Les autres chiffres viennent d'un lanceur jetable, `suite.py`, hors dépôt. Il
répartit les mêmes tests `unittest` entre quatre processus :
`python3 suite.py <racine> <sortie.json> 4 normal`. Un compteur enregistre chaque
lancement de git par Python, sous-processus de la ligne de commande compris.

**Transition vers `implementee`** (critère 7). Simulée dans une copie, avec les
deux rapports de cette PR, le champ `report` actif, LOT-00Y et ANO-0026 à
`implementee`, sur une branche de gouvernance : `check.py` à 0 erreur,
2 DEC001 attendus, verrou inchangé, 247 tests réussis. Sans `report` : RPT001.
Résultat identique chez A13.

## 10. Résultats réels de la CI

Correctif final `9c84604` :
[run 51594904758](https://github.com/mengpo1/black-circuit/actions/runs/51594904758),
7 jobs sur 7 verts. Version relue `0bc2e26` :
[run 51571640124](https://github.com/mengpo1/black-circuit/actions/runs/51571640124),
7 sur 7 également.

| Job Windows | Durée | Marge sur 600 s |
|---|---|---|
| Avant, `main` à `c018fea` | 457 s | 143 s |
| `0bc2e26` | 427 s | 173 s |
| `9c84604` | 363 s | 237 s |

Ces durées varient beaucoup d'un run à l'autre : 605 puis 383 s le même jour, au
même commit, avant ce lot.
Elles ne prouvent donc pas seules un gain ; le nombre de processus git est la
mesure fiable. A13 a aussi comparé les durées par test dans les journaux : les 61
tests passés au registre fictif prennent 92 s au lieu de 188 s sous Windows. Le
résultat sur la tête finale est à lire dans la PR.

## 11. Rapport de relecture indépendante

[LOT-00Y-independent-review.md](LOT-00Y-independent-review.md) : avis favorable
avec réserves, 0 bloquant, 0 majeur, 5 mineurs, 2 observations. Elle porte sur
`0bc2e26` ; le contrôle des corrections y figure aussi.

## 12. Corrections apportées

Les 57 tests d'ANO-0026, puis :

| Constat | Suite donnée |
|---|---|
| Vérification d'A14 | vérification de départ dans `test_subsections_count_as_content`, en-tête de `test_checks.py` |
| A13-129 | corrigé : les deux tests visent l'anomalie fictive |
| A13-130 | corrigé : la ligne ajoutée commence par un saut de ligne |
| Neuvième faux succès (A14), puis A13-131 | corrigés avec l'accord du propriétaire, un commit chacun |
| A13-132 | sections 8 et 13 complétées |
| A13-133 | section 9 complétée |
| A13-134, A13-135 | consignés en sections 13 et 15 |
| A13-136, A13-138 | sections 4, 9, 12 et 13 corrigées |
| A13-137 | consigné en section 13, sans changement de code |

## 13. Limites résiduelles

- **Couverture du dépôt réel.** Ces refus ne sont plus vérifiés que sur des fiches
  fictives : STA008, STA011, DEC001, DEC002, RPT001 à RPT004, REF003, LCK001,
  LCK004 à LCK007, SCO003 par statut et par extinction de l'amorçage.
  Les deux `RealRepositoryTests` et la CI exécutent toujours tous les contrôles
  sur le vrai dépôt.
- L'interdiction réelle de `*.cs` n'est plus vérifiée en mode audit après fusion.
  Elle l'est toujours dans une PR, par un des deux contrats ; l'autre porte sur
  `*.gd`.
- **Numéros lointains.** ADR 0099, ARB 0042 et LOT 07C, s'ils existaient un jour,
  feraient échouer trois tests, et LOT 99Y
  un quatrième. Avec ANO 0099, `test_unprotected_registry_deferral_needs_no_arbitration`
  passerait sans rien prouver.
- **Dépendances restantes au vrai LOT-00A et à son index** (A13-132, A13-136) : les
  mentions « LOT-00B » et « FIN DU MANDAT » dans son texte, `docs/*` et
  `tools/governance/*` autorisés, `tools/simulation/*` interdit, l'écriture
  `| [LOT-00A]` dans l'index des mandats. Onze tests en dépendent : un amendement
  de LOT-00A pourrait les faire échouer, visiblement. Un douzième,
  `test_record_guard_blocks_frozen_change`, passerait sans rien prouver si « FIN DU
  MANDAT » disparaissait ; un autre test vérifie la même règle sur le registre
  fictif.
- **Registre fictif minimal** (A13-134) : trois altérations du type « seul le
  dernier élément est lu » ne sont plus détectées ; 19 autres le sont désormais.
  Un nouveau champ obligatoire des mandats demandera d'adapter le registre fictif ;
  renommer la section « Limites résiduelles », trois tests de rapport.
- **Variante étroite d'A13-129** (A13-137) : un contrôle qui accepterait un
  arbitrage visant n'importe quelle fiche protégée ou verrouillée, sans la comparer
  à la fiche modifiée, ne serait pas vu. `c018fea` le détectait. A13 n'exige pas de
  correction.
- **Durée** : chaque fiche réelle ajoutée coûte encore environ 84 processus git à
  la suite, contre 162 avant (mesure A13 à `0bc2e26`).
- RPT004 accepte une relecture presque vide : contenu à vérifier à la main avant
  `implementee` (A13-135).
- Un nouveau test qui oublierait d'appeler le registre fictif dépendrait de l'état
  réel sans avertissement.
- Ouvrir la politique aux fichiers de jeu fera échouer les deux contrats voulus.
  Le lot qui le fera devra inclure `tools/governance/tests/*`.
- Événements rejoués sous Linux, avec une lecture groupée des fiches de base,
  plus rapide. Windows et macOS sont couverts par la CI, sans les événements.
- Le constat A13-123 (durée du job Windows) reste ouvert. Le délai est inchangé.

## 14. Arbitrages nécessaires

Aucun arbitrage ouvert. Le propriétaire a accepté le 24 décembre 2026, dans le
projet, deux ajouts au périmètre des 57 tests :

- `ScopeTests.test_bootstrap_is_extinguished_by_another_mandate_on_base` ;
- `StatusTests.test_deleted_decided_record_against_base`.

Aucun enregistrement ARB n'est nécessaire : le mandat n'est pas modifié, et le
fichier est dans son périmètre.

## 15. Recommandations pour le lot suivant

1. Après fusion autorisée et audit de `main`, une branche de gouvernance active
   `report` dans le mandat, passe LOT-00Y à `implementee` et suit ANO-0026.
2. Ensuite, clore LOT-00A, puis déposer LOT-00B, réservé à l'étude comparative des
   trois jeux.
3. Garder ARB 0009 pour le prochain arbitrage réel.
4. Citer LOT-00X et LOT-00Y dans `docs/reports/README.md` et `CHANGELOG.md`, hors
   du périmètre de ce lot (A13-135).
