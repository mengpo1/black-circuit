# Relecture indépendante — LOT-00Y

Relecteur : A13, sous-agent distinct (`a13-relecture-independante`), en lecture
seule. Il n'a pas contribué à la production. Objet : correctif `0bc2e26`, base
`c018fea`, et rapport de livraison présent dans l'arbre de travail, pas encore
commité. Essais dans des copies jetables, supprimées ensuite. Les identifiants
absents des registres sont écrits sans tiret (REF001).

*Transcription par la session de production. Les suites données aux constats
sont dans une section distincte, à la fin.*

## Synthèse

**Avis favorable avec réserves : 0 bloquant, 0 majeur, 5 mineurs,
2 observations.**

Le lot atteint son but. Les 57 tests résistent aux événements de gouvernance
prévus, les deux contrats sont intacts, aucun test n'est perdu, renommé ou
ignoré. J'ai réécrit et rejoué les 19 événements : les listes d'échecs sont
celles du rapport. La suite détecte un peu plus de pannes qu'avant.

À corriger dans les tests avant la fusion, une ou deux lignes à chaque fois :

1. deux tests visent une « autre fiche » qui n'existe plus (A13-129) ;
2. un test dépend désormais du saut de ligne final d'un index réel (A13-130) ;
3. si le propriétaire l'accepte, un dixième faux succès, antérieur au lot, avec
   le neuvième déjà signalé (A13-131). Je le recommande : tous deux apparaîtront
   à la clôture de LOT-00A, prévue juste après ce lot.

À corriger dans le rapport : les limites (A13-132) et les preuves citées
(A13-133). Tous les chiffres que j'ai pu vérifier sont exacts.

## Constats

### A13-129 — Mineur — L'« autre fiche » n'existe plus dans deux tests

- **Où** : `tools/governance/tests/test_checks.py:396` et `:638`,
  `StatusTests.test_deferring_with_arbitration_for_another_record` et
  `LockTests.test_arbitration_for_another_record_does_not_authorize`.
- **Fait** : ces tests vérifient qu'un arbitrage visant une autre fiche
  n'autorise rien. Ils visent ADR-0001, absente du registre fictif, qui ne
  contient que LOT-00A et une anomalie.
- **Preuve** : contrôle altéré pour accepter tout arbitrage dont la cible existe,
  sans la comparer à la fiche modifiée (STA011, puis LCK003). À `c018fea`, le
  test correspondant échoue. À `0bc2e26`, avec les deux altérations, la suite
  entière passe : 247 sur 247.
- **Conséquence** : une perte de détection introduite par le lot. Le défaut
  principal, cible totalement ignorée, reste détecté. « Aucune n'est affaiblie »
  (rapport, section 8) est vrai des assertions, pas de ces deux données.
- **Correction suggérée** : viser l'anomalie fictive, ANO 9990. Vérifié dans une
  copie : les deux altérations sont de nouveau détectées, et les tests passent
  sur le code sain.

### A13-130 — Mineur — Un test dépend du saut de ligne final d'un index réel

- **Où** : `tools/governance/tests/test_checks.py:228`,
  `RegistryTests.test_index_row_without_record`, un des 57.
- **Fait** : la ligne fantôme est collée à la fin de `docs/decisions/README.md`.
  `add_record` commence par un saut de ligne (`helpers.py:132`), ce test non.
- **Preuve** : index sans saut de ligne final, sur une branche de gouvernance.
  `check.py` donne 0 erreur ; le test passe à `c018fea` et échoue à `0bc2e26`
  (`AssertionError: False is not true : []`).
- **Conséquence** : une nouvelle dépendance accidentelle, du type que le lot doit
  supprimer. La branche peut rétablir le saut de ligne, mais le message
  n'aide pas à le comprendre.
- **Correction suggérée** : commencer la ligne ajoutée par `\n`. Vérifié.

### A13-131 — Mineur — Un dixième faux succès, antérieur au lot

- **Où** : `tools/governance/tests/test_checks.py:344`,
  `StatusTests.test_deleted_decided_record_against_base` ; contrôle
  `tools/governance/bcgov/checks.py:367`.
- **Fait** : le test supprime le vrai LOT-00A et attend STA008. Quand LOT-00A
  sera `cloturee`, STA008 viendra de son statut terminal, et non plus de la règle
  qui protège une fiche décidée.
- **Preuve** : j'ai retiré cette règle, ainsi que l'extinction d'amorçage visée
  par le neuvième faux succès (`checks.py:662`, test `:988`). Aujourd'hui, les
  deux tests échouent. Dans l'état prévu après la clôture de LOT-00A, la suite
  entière passe : 247 sur 247. Avec LOT-00A `reportee`, le dixième test échoue
  même sans altération.
- **Conséquence** : après cette clôture, plus aucun test ne protège ces deux
  règles. Les contrôles restent justes. Ni ANO-0026, ni le rapport, ni ma
  relecture de LOT-00X n'avaient vu le dixième.
- **Correction suggérée** : `self.use_fictive_registry()` en première ligne des
  deux tests. Vérifié. Le fichier est dans le périmètre, mais ces tests sont hors
  des 57 (R04) : étendre aux deux la question posée au propriétaire en
  section 14, puis citer sa réponse datée.

### A13-132 — Mineur — Limites incomplètes dans le rapport (R10)

- **Où** : `docs/reports/LOT-00Y-delivery-report.md`, sections 8 et 13.
- **Fait** : des dépendances à l'état réel subsistent sans être déclarées. Elles
  sont rares, et `check.py` accepte ces états.

| Dépendance restante | Tests concernés (`test_checks.py`, sauf mention) |
|---|---|
| « LOT-00B » cité dans le vrai LOT-00A | `test_reserved_identifier_in_text_is_allowed` (249), un des 57 |
| `docs/*` autorisé par le vrai LOT-00A | `test_non_ascii_path_is_seen` (1062), un des 57 |
| `tools/simulation/*` interdit par le vrai LOT-00A | `test_forbidden_directory` (913) |
| « FIN DU MANDAT » dans le vrai LOT-00A | quatre `PostMergeAuditTests` (521) et `test_lock_refuses_to_rewrite_without_authorization` (`test_cli_hooks.py:54`) |
| Écriture exacte `\| [LOT-00A]` dans l'index des mandats | `test_reserved_identifier_can_be_deposited_on_a_governance_branch` (190), un des 57, et `test_governance_branch_may_deposit_a_mandate` (1019) |
| LOT 99Y, s'il existait un jour | le même test (190), qui échouerait |
| ANO 0099, si elle existait un jour | `test_unprotected_registry_deferral_needs_no_arbitration` (411) : il passerait sans rien prouver, alors que les trois numéros déclarés font échouer un test |

- **Autres points à compléter** :
  - section 13, codes vérifiés seulement sur des fiches fictives : ajouter DEC001 ;
  - section 13, `*.cs` : un seul des deux contrats le vérifie, l'autre porte sur
    `*.gd` ;
  - section 8, tests gardés sur la copie réelle : cinq des 57 manquent
    (`test_reserved_identifier_in_text_is_allowed`,
    `test_unknown_identifier_in_text`, `test_non_ascii_path_is_seen`,
    `test_forbidden_game_file_is_detected`,
    `test_weakened_policy_does_not_hide_forbidden_file`) ;
  - la durée croît toujours avec les registres : chaque fiche réelle ajoutée
    coûte 84 processus git à la suite, contre 162 avant le lot. À relier à
    A13-123.
- **Preuve** : états simulés un par un, puis confirmés avec git réel.
- **Conséquence** : le lecteur croit que seuls trois numéros restent sensibles.
- **Correction suggérée** : compléter ces deux sections. Aucun code.

### A13-133 — Mineur — Preuves citées incomplètes (R08)

- **Où** : `docs/reports/LOT-00Y-delivery-report.md`, section 9.
- **Fait** :
  - la « commande de référence » n'a pas produit les durées du tableau. Elles
    viennent d'un lanceur propre à la production, à quatre processus, dont la
    commande n'est pas citée ; « après » a été mesuré à `f0b6b01` ;
  - les 45 altérations ne sont pas listées et leurs sorties n'ont pas été
    gardées ; les 14 tests positifs du critère 2 ne sont pas mentionnés ;
  - la simulation du critère 7 n'apparaît pas.
- **Preuve** : avec la commande de référence, j'obtiens 442 s avant et 284 s
  après, soit −36 %. Mes rejeux confirment les résultats annoncés.
- **Conséquence** : des résultats exacts, mais non reproductibles à partir du
  rapport seul.
- **Correction suggérée** : nommer le lanceur, ajouter ces deux durées, citer le
  critère 7 et renvoyer aux contrôles ci-dessous.

### A13-134 — Observation — Un registre fictif minimal et lié à la politique

- **Où** : `tools/governance/tests/helpers.py:38-76` et `:135-154`.
- **Fait** : LOT-00A y est la dernière des deux fiches. Trois altérations du type
  « seul le dernier élément est lu » ne sont plus détectées par aucun test : les
  fiches dans `check_reports` (7 tests en échec avant, 0 après), les identifiants
  d'un texte (1, puis 0), les motifs de la politique de base (1, puis 0). En sens
  inverse, 19 altérations autrefois inaperçues sont maintenant détectées.
- **Fait** : ses données suivent la politique. Un nouveau champ obligatoire pour
  les mandats ferait échouer 62 tests ensemble, contre 1 avant. Déplacer ou
  renommer la section « Limites résiduelles » en ferait échouer 2 ou 3, contre
  aucun avant.
- **Conséquence** : aucune erreur masquée. Ces échecs sont visibles et se
  corrigent dans le lot qui change la politique.
- **Suite suggérée** : aucune correction exigée ; citer ces deux points en
  section 13.

### A13-135 — Observation — Suites à donner

- RPT004 accepte une relecture réduite à un titre « Synthèse » suivi de
  « À venir. ». Vérifier le contenu à la main avant le statut `implementee`.
- `docs/reports/README.md` et `CHANGELOG.md` ne citent ni LOT-00X ni LOT-00Y. Ils
  sont hors du périmètre : à traiter par une autre branche.
- La description de la PR est provisoire. Sa phrase « ne dépendent plus de l'état
  réel des registres » est à nuancer selon A13-132.

## Contrôles exécutés

| Contrôle | Résultat |
|---|---|
| `check.py --base origin/main`, arbre de travail avec les deux rapports | code 0, 0 erreur, 3 HAR001 |
| Suite complète, commande de référence | `c018fea` : 246 réussis ; `0bc2e26` : 247 réussis ; aucun ignoré |
| Comparaison des arbres syntaxiques | 246 noms conservés, 1 ajouté ; 38 corps de test modifiés, tous parmi les 57 ; deux contrats identiques ; aucun saut ni décorateur ajouté ; une seule assertion existante changée, celle que déclare le rapport |
| Processus git, avec mon propre compteur | 8 642 avant, 5 401 après (rapport : 8 641 et 5 400) ; avec dix fiches de plus, 10 262 et 6 241 |
| 19 événements, réécrits et rejoués sur les deux versions | listes d'échecs identiques à celles de la production, 19 sur 19 avant et après |
| 38 résultats bruts de la production | `check.py` à 0 erreur, aucun test ignoré, conformes au tableau du rapport |
| 20 autres états valides : lots clos, fiches abandonnées ou remplacées, registres étoffés, numéros lointains, etc. | aucun échec dans 14 ; les 6 autres relèvent d'A13-131, d'A13-132 ou d'un choix de politique |
| 40 états valides tirés au hasard | au moins un échec dans 11 avant, dans 3 après (A13-130, A13-132) |
| 1 018 altérations systématiques des contrôles | 747 détectées avant, 748 après ; aucune perdue |
| 370 autres altérations : boucles tronquées, défauts écrits à la main | 229 détectées avant, 243 après ; 19 gagnées, 5 perdues (A13-129, A13-134) |
| Mêmes altérations après la clôture des lots | aucun des 57 tests ne perd la détection de la panne qu'il vise ; deux tests deviennent inopérants, le neuvième et le dixième faux succès |
| Scripts d'A16 rejoués à `0bc2e26` | 45 altérations sur 45 détectées par les 58 tests, dans l'état actuel et après cumul ; les huit anciens faux succès détectent leur panne dans six états ; 43 échecs sur 43 sans la condition fautive |
| Critère 7, dans un clone | PR avec rapports : 0 erreur ; audit après fusion : 0 erreur ; branche de gouvernance avec `report` actif, LOT-00Y et ANO-0026 à `implementee` : 0 erreur, 2 DEC001, verrou inchangé, 247 tests réussis ; sans `report` : RPT001, comme attendu |
| Étapes suivantes enchaînées : clôture de LOT-00A, dépôt de LOT-00B, ARB 0009 accepté | `check.py` à 0 erreur pour chaque PR et chaque audit ; 247 tests réussis à chaque étape |
| Politique et gabarits modifiés : champ, section, registre, modèle | aucune erreur masquée ; des échecs nouveaux, mais visibles (A13-134) |
| [Run 51571640124](https://github.com/mengpo1/black-circuit/actions/runs/51571640124) | tête `0bc2e26`, 7 jobs verts sur 7, 247 tests sur les 4 jobs de la matrice ; sauts inchangés (12 Windows, 7 macOS, 5 Linux) ; job Windows en 427 s |
| Durées par test sous Windows, dans les journaux de CI | les 61 tests passés au registre fictif prennent 92 s au lieu de 188 s, alors que les 185 autres ont été plus lents (292 s au lieu de 232 s) : le gain est réel |
| Les cinq lignes suggérées (A13-129 à A13-131), dans une copie | 247 tests réussis, dans l'état actuel et après la clôture de LOT-00A |

## Critères de réception

| Critère | État | Motif |
|---|---|---|
| 1. Événements avant et après | Satisfait | 19 événements rejoués ; seuls les deux contrats échouent si la politique est ouverte |
| 2. Cas positif et négatif, condition fautive | Satisfait | 43 négatifs et 14 positifs ; positifs à citer (A13-133) |
| 3. Huit faux succès | Satisfait | altérations rejouées, toutes détectées |
| 4. Nombre, sauts et noms des tests | Satisfait | 247 tests, aucun nouveau saut, noms conservés |
| 5. Périmètre et `check.py` | Satisfait | trois fichiers et deux rapports, tous autorisés ; 0 erreur |
| 6. Performance | Satisfait | −37,5 % de processus git ; marge Windows de 173 s ; présentation à compléter (A13-133) |
| 7. Transition vers `implementee` | Satisfait | par ma simulation ; absente du rapport (A13-133) |
| 8. Sept jobs verts, relecture sans bloquant ni majeur | Partiel | vrai à `0bc2e26` ; à relire sur la tête finale, avec les corrections et les rapports |

## Périmètre et règles

- **Périmètre** : trois fichiers sous `tools/governance/tests/`. Aucun contrôle,
  politique, verrou, hook, workflow ou registre modifié.
- **Respectées** : R01, R02, R03 (PR nº 7 en brouillon), R04 (neuvième faux succès
  signalé, non corrigé), R05, R06, R07, R09, R11, R12, R13, R14 (une méthode
  commune, sans dépendance), R15 et R16.
- **Partielles** : R08 (A13-133) et R10 (A13-132).
- **R17** : quatre rôles déclarés ; non vérifiable par moi.

## Non vérifié

- Les corrections qui suivront cette relecture, la tête finale, sa CI et la
  description finale de la PR.
- Windows et macOS : journaux de CI lus, aucun événement rejoué sur ces systèmes.
- La plupart des événements et des altérations ont été joués sur les 145 tests
  liés aux registres, avec un modèle de git en mémoire. Ce modèle donne les mêmes
  résultats que git réel sur les deux versions. Les constats A13-129 à A13-132
  ont été confirmés avec git réel.
- Les durées locales dépendent de ma machine et restent indicatives.
- Les modèles, efforts et parts de travail déclarés.

## Contrôle des corrections (9c84604)

Même relecteur, toujours en lecture seule, le 24 décembre 2026. Objet :
`git diff 0bc2e26..9c84604` et le rapport de livraison présent dans l'arbre de
travail, avec trois emplacements encore à remplir.

**Avis favorable : 0 bloquant, 0 majeur. Nouveaux constats : 1 mineur et
2 observations, sans aucun code à reprendre avant la fusion.**

Le diff touche un seul fichier : trois lignes modifiées, deux ajoutées, rien
d'autre. Les trois défauts de test sont corrigés, et aucune panne détectée à
`0bc2e26` n'est perdue. Avant publication, il reste à corriger la section 13 du
rapport (A13-136) et quelques formulations (A13-138).

### État des constats

| Constat | État | Motif |
|---|---|---|
| A13-129 | Levé | un arbitrage visant une autre fiche existante est de nouveau refusé dans les deux tests ; une variante étroite reste (A13-137) |
| A13-130 | Levé | le test passe avec un index sans saut de ligne final, et échoue si le contrôle devient muet |
| A13-131 | Levé | après la clôture de LOT-00A, les deux tests détectent toujours le retrait de la règle qu'ils visent |
| A13-132 | Levé | tous les points demandés figurent en sections 8 et 13 ; mon propre tableau était incomplet (A13-136) |
| A13-133 | Levé, une fois les trois emplacements remplis | lanceur, commande, durées, 43 négatifs, 14 positifs et critère 7 sont cités |
| A13-134 | Levé | consigné en section 13 ; une précision en A13-138 |
| A13-135 | Partiel | RPT004 et les documents à citer sont consignés ; la description de la PR est encore provisoire |

### Nouveaux constats

#### A13-136 — Mineur — Limites inexactes en section 13 (R10)

- **Où** : `docs/reports/LOT-00Y-delivery-report.md:241` et `:251-255`.
- **Fait 1** : depuis les 58e et 59e tests, STA008 n'est plus vérifié que sur des
  fiches fictives, y compris pour la suppression d'une fiche décidée. Il en va
  de même de SCO003 pour l'extinction de l'amorçage. La liste ne le dit pas.
- **Fait 2** : onze tests dépendent du vrai LOT-00A ou de son index, pas dix. Il
  manque `test_scope_is_read_from_base_mandate` (`test_checks.py:1066`), qui
  exige `tools/governance/*` dans son périmètre. L'oubli vient de mon tableau
  d'A13-132.
- **Fait 3** : un douzième, `test_record_guard_blocks_frozen_change`
  (`test_cli_hooks.py:436`), passerait sans rien prouver si « FIN DU MANDAT »
  disparaissait de LOT-00A. `test_record_guard_protects_any_locked_record`
  vérifie la même règle sur le registre fictif.
- **Preuve** : vrai LOT-00A réécrit dans une copie, `check.py` à 0 erreur :
  11 échecs sur 79 tests, les mêmes en changeant un fait à la fois. Hook altéré
  pour tout accepter et phrase retirée : le douzième passe, l'autre échoue.
- **Conséquence** : des limites sous-estimées ; aucune erreur masquée.
- **Correction suggérée** :
  - ligne 241 : « SCO003 par statut et par extinction de l'amorçage, STA008. » ;
  - lignes 252 à 255 : « `docs/*` et `tools/governance/*` autorisés », « Onze
    tests en dépendent », puis ajouter : « Un douzième,
    `test_record_guard_blocks_frozen_change`, passerait sans rien prouver si
    « FIN DU MANDAT » disparaissait ; un autre test vérifie la même règle sur le
    registre fictif. »

#### A13-137 — Observation — Une variante étroite d'A13-129 reste invisible

- **Où** : `tools/governance/tests/test_checks.py:397` et `:639`.
- **Fait** : l'anomalie fictive n'est ni dans un registre protégé, ni
  verrouillée. Un contrôle qui accepterait toute cible protégée (STA011) ou
  verrouillée (LCK003), sans la comparer à la fiche modifiée, ne serait pas vu.
  C'est la cible que j'avais moi-même suggérée.
- **Preuve** : ces deux altérations ensemble, sur les 109 tests qui exercent les
  statuts, le verrou et le périmètre : 2 échecs à `c018fea`, aucun à `9c84604`.
- **Conséquence** : panne très particulière. Une cible ignorée, quelconque,
  existante ou décidée reste bien refusée.
- **Suite suggérée** : aucune correction exigée. Si ces tests sont repris un jour,
  viser une décision fictive ADR 0009, acceptée, présente sur la base et
  verrouillée. Vérifié dans une copie : ces variantes sont alors détectées.

#### A13-138 — Observation — Formulations à ajuster avant publication

Où : `docs/reports/LOT-00Y-delivery-report.md`, et la description de la PR.

| Ligne | Point | À écrire |
|---|---|---|
| 42 | un rapport d'A16 du 23 décembre, sur les scénarios, précède le mandat ; l'appel d'A14 du même soir est compté, pas celui-ci | « Deux appels : scénarios avant le mandat, correctif », si cet appel se rattache au lot |
| 43 | nombre d'appels d'A13 absent | « Deux appels : relecture, contrôle des corrections » |
| 154 | `test_lock_adds_new_decisions` échoue parce que `lock` n'ajoute plus rien, pas parce qu'il est trop strict | « … trop strict ou, pour l'un d'eux, quand `lock` n'ajoute plus rien » |
| 194 | emplacement du critère 7 | « `check.py` à 0 erreur, 2 DEC001 attendus, verrou inchangé ; sans `report`, RPT001. » |
| 209 | emplacements Windows | 363 s, marge 237 s |
| 211 | 363 s est hors de l'intervalle « 383 à 605 s » | « 605 puis 383 s le même jour, au même commit, avant ce lot » |
| 235 | A13-135 est aussi traité en section 15 | « consignés en sections 13 et 15 » |
| 258 | le registre fictif suit seul les sections de la politique | « Un nouveau champ obligatoire des mandats demandera d'adapter le registre fictif ; renommer la section « Limites résiduelles », trois tests de rapport. » |
| PR | « ne dépendent plus de l'état réel des registres » | « Les tests visés par ANO-0026 ne dépendent plus de l'état réel des registres ; les dépendances restantes sont en section 13 du rapport. » |

### Vérifications exécutées

| Contrôle | Résultat |
|---|---|
| Comparaison des arbres syntaxiques, `0bc2e26` et `9c84604` | cinq corps de test changés ; 247 noms conservés ; aucune assertion changée, aucun saut ajouté ; 64 tests sur registre fictif |
| Cinq tests, code sain | réussis dans quatre états : actuel, LOT-00A clos, LOT-00A reporté, index sans saut de ligne final |
| 22 altérations écrites pour ce contrôle | `9c84604` : 20 détectées dans chacun des quatre états, les 2 autres relèvent d'A13-137. `0bc2e26` : 13 dans l'état actuel, 8 après la clôture. Aucune perdue |
| Condition fautive retirée, assertion inchangée | les cinq tests échouent, par assertion |
| `check.py --base origin/main`, arbre de travail avec les deux rapports | code 0, 0 erreur, 3 HAR001 |
| Rejeu des événements par la production à `9c84604` | terminé ; résultats bruts relus, 19 sur 19 : 247 tests, aucun échec sauf les deux contrats quand la politique est ouverte, `check.py` à 0 erreur |
| Tableau des événements, colonne « avant » | conforme aux 19 résultats bruts |
| Scripts d'A16, recomptés | 45 altérations visant les 57 tests et le test ajouté ; 43 négatifs, 14 positifs ; copies d'essai aux tests identiques à `9c84604` |
| Processus git | compteur de la production : 8 641, 5 400, puis 5 148. Mon compteur : les deux tests ajoutés passent de 291 à 39, soit 252 de moins, l'écart exact |
| Critère 7 dans un clone, avec les deux rapports actuels | PR et audit après fusion : 0 erreur ; branche de gouvernance avec `report` : 0 erreur, 2 DEC001, verrou inchangé ; sans `report` : RPT001 |
| [Run 51594904758](https://github.com/mengpo1/black-circuit/actions/runs/51594904758) | tête `9c84604`, 7 jobs verts sur 7, job Windows en 363 s |

### Critères mis à jour

| Critère | État | Motif |
|---|---|---|
| 2. Cas positif et négatif, condition fautive | Satisfait | 43 négatifs et 14 positifs cités ; les cinq tests corrigés ensuite échouent sans leur condition fautive |
| 6. Performance | Satisfait | −40,4 % de processus git ; job Windows en 363 s, marge de 237 s |
| 7. Transition vers `implementee` | Satisfait | simulée par la production et par moi ; à rejouer sur le texte définitif des deux rapports |
| 8. Sept jobs verts, relecture sans bloquant ni majeur | Satisfait à `9c84604` | reste la CI du commit qui ajoute les deux rapports |

### Limites de ce contrôle

- Je n'ai pas relancé la suite complète ; la CI et le rejeu la couvrent. Mes essais
  portent sur les tests ciblés, pas sur toute la campagne d'altérations de la
  première relecture.
- Windows et macOS : résultats de la CI seulement.
- L'accord du propriétaire pour les deux tests ajoutés est cité dans le rapport et
  dans les commits ; je ne peux pas l'attester moi-même.
- Restent à vérifier après publication : le texte définitif des deux rapports, la
  CI de la tête finale et la description de la PR.

## Suites données par la production

Section écrite par la session de production, après la relecture.

| Constat | Suite |
|---|---|
| A13-129, A13-130 | corrigés par `05c6dca` |
| A13-131 | corrigé par `d24ec3b` et `9c84604`, avec l'accord du propriétaire |
| A13-132, A13-133, A13-134 | rapport de livraison complété |
| A13-135 | limites et recommandation consignées ; description de la PR réécrite |
| A13-136, A13-138 | rapport de livraison corrigé |
| A13-137 | limite consignée, sans changement de code |
