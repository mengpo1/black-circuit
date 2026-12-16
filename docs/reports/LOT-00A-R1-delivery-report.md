# Rapport de livraison — LOT-00A-R1

Corrections demandées par la [contre-expertise de LOT-00A](LOT-00A-counter-expertise.md)
(réserves R1 à R5). Rapport initial : [LOT-00A-delivery-report.md](LOT-00A-delivery-report.md).
Relecture : [LOT-00A-independent-review.md](LOT-00A-independent-review.md),
section « LOT-00A-R1 ». Chaque résultat cite sa commande ou son run (R08) ;
les hypothèses et estimations sont signalées (R09).

## Validation du propriétaire

Le 2026-12-15, le propriétaire a validé, par le choix « Valider tout et lancer
R1 » transmis par la session de coordination, les arbitrages recommandés par
la contre-expertise et le lancement de LOT-00A-R1 sur la branche et la PR
existantes :

- ARB-0001 option 1 ;
- ARB-0002 option 1 ;
- ARB-0003 option 1 puis 2 ;
- ARB-0004 option 2, avec les priorités P0, P1 et P2 ;
- ARB-0005 option 1 ;
- ARB-0006 option 1 ;
- ARB-0007 option 1 puis 2 ;
- ARB-0008 option 1.

**Ces validations ne sont pas encore enregistrées dans les fiches ARB**, qui
restent au statut `proposition`. Un agent ne pose jamais `decided_by` au nom
du propriétaire (R05). L'enregistrement se fait par le propriétaire, selon
le flux d'ARB-0008 : une branche `gouvernance-*`, puis une PR. Le lot n'a
appliqué que ce que R1 à R5 demandent, sans aucun réglage GitHub.

## 1. URL de la PR

<https://github.com/mengpo1/black-circuit/pull/1>, toujours en brouillon et non
fusionnée.

## 2. Branche

`lot-00a-production-harness`, la même que LOT-00A.

## 3. SHA du dernier commit

Voir « État final ».

## 4. Agents réellement mobilisés

| Agent | Proposé par la contre-expertise | Mobilisation réelle | Preuve vérifiable |
|---|---|---|---|
| A01, A14, A16, A12 | sous-agents distincts | **Session de production elle-même**, sur Opus 5.5 | historique des commits de la branche |
| A13 | Opus, Max, lecture seule | **Sous-agent du profil `a13-relecture-independante`**, une relecture de l'arbre de travail avant commit | type d'agent et paramètres `model: opus`, `effort: max` de l'appel |

**Écart motivé.** Les corrections R3 et R4 touchaient les mêmes fichiers
(`checks.py`, workflow, tests) et dépendaient l'une de l'autre. Les répartir
entre sous-agents aurait multiplié les transmissions sans gain mesurable.
La contre-expertise juge cet écart acceptable pour l'amorçage (R5) ;
LOT-00B devra mobiliser les profils. Au plus deux agents actifs en même temps
(R17).

## 5. Modèles et niveaux d'effort réellement utilisés

| Rôle | Demandé | Configuré | Vérifiable |
|---|---|---|---|
| Production (A01, A14, A16, A12) | Opus Max, Opus Max, Sonnet High, Haiku Medium | session Opus 5.5 | modèle de la session : Opus 5.5 ; effort non attesté par l'environnement |
| A13 | Opus Max | `model: opus`, `effort: max` à l'appel ; profil `opus` / `max` | paramètres de l'appel ; résolution effective du modèle non attestée (R09) |

## 6. Répartition du travail

- **Charge prévue par la contre-expertise :** A01 20 %, A14 25 %, A16 30 %,
  A12 10 %, A13 15 %.
- **Mesure disponible :** une seule session de production, plus un appel
  d'A13. Aucune mesure n'est disponible par rôle.
- **Estimation par réserve :**

  | Réserve | Part |
  |---|---|
  | R3 (A16 et A14) | 45 % |
  | R1 (A01) | 15 % |
  | R2 (A14) | 15 % |
  | R4 (A14) | 10 % |
  | R5 et documentation (A12) | 15 % |

## 7. Inventaire des fichiers

| Fichier | Nature | Réserve |
|---|---|---|
| `.github/workflows/governance.yml` | étape « Base des contrôles », concurrence | R3 |
| `tools/governance/bcgov/{core,cli,checks}.py` | mode `--audit`, BAS002, SCO008, `--base` validée, politique de la base, extinction de l'amorçage, CFG007 hors commentaires | R3, R4 |
| `tools/governance/policy.json` | étapes requises du workflow | R3 |
| `tools/governance/tests/test_checks.py`, `test_cli_hooks.py` | 27 tests ajoutés | R3, R4, R1 |
| `.claude/hooks/guard_bash.py` | refus des écritures sur les rulesets et la protection de branche | R1 (A13-85) |
| `docs/governance/main-protection.md` | nouveau | R1 |
| `docs/architecture/harness-proportionality.md` | nouveau | R2 |
| `docs/governance/templates/report.md` | demandé, vérifiable, estimé | R5 |
| `docs/governance/lifecycle.md` | extinction de l'amorçage | R4 |
| `docs/testing/governance-checks.md` | base par événement et limites | R3 |
| `docs/anomalies/ANO-0023…`, `ANO-0024…`, index | nouvelles anomalies | R3, R4 |
| `docs/governance/README.md`, `docs/architecture/README.md` | index ; rôle à la place du prénom | données personnelles |
| `docs/reports/LOT-00A-counter-expertise.md`, ce rapport, relecture | rapports | — |

## 8. Contrôles implémentés

Le tableau R1 à R5 ci-dessous résume les réponses.

| Réserve | Réponse | Preuve |
|---|---|---|
| **R1** Protection de `main` (majeure) | État réel constaté : aucune protection, aucun ruleset, fusion automatique désactivée. Réglages à appliquer par le propriétaire, procédure de vérification, limites de l'identité partagée (droits d'administration, A13-85) et plan de séparation. **Aucun réglage modifié.** | [main-protection.md](../governance/main-protection.md) |
| **R2** Proportionnalité (majeure) | Volume mesuré par partie, redondances avec GitHub, stratégie de réduction de `guard_bash` (propositions, R15). Aucune réécriture. | [harness-proportionality.md](../architecture/harness-proportionality.md) |
| **R3** Contrôles différentiels sur `main` (majeure) | Reproduit **avant** correction, puis corrigé : base selon l'événement, `--audit`, runs de push jamais annulés, SHA nul en erreur, politique de la base appliquée aux fichiers interdits. | [ANO-0023](../anomalies/ANO-0023-push-audit-blind.md), section 9 |
| **R4** Exception d'amorçage (mineure) | S'éteint dès qu'un mandat figure sur la base. Réutilisation de LOT-00A, du nom de branche et modification du mandat testées. | [ANO-0024](../anomalies/ANO-0024-bootstrap-extinction.md), [lifecycle.md](../governance/lifecycle.md) |
| **R5** Mobilisation des agents (mineure) | Modèle de rapport séparant demandé, configuré, vérifiable et estimé ; sections 4 à 6 de ce rapport. | [templates/report.md](../governance/templates/report.md) |
| Données personnelles | Rôle à la place du prénom dans la gouvernance. Valeur technique `decided_by` et texte du mandat conservés ; historique non réécrit. | section 13 |

## 9. Résultats réels des tests

**R3, reproduction avant correction.** Clone jetable, `main` à `2088267`,
un commit poussé, puis `origin/main` placé sur ce commit comme le fait
`actions/checkout` :

| Commit poussé | Avant : `--base origin/main` | Après : `--base <before> --audit` |
|---|---|---|
| Doc ordinaire (témoin) | 0 erreur | 0 erreur |
| Mandat verrouillé modifié | LCK002 | LCK002 |
| Mandat modifié et verrou recalculé | **0 erreur** | LCK003, HAR001 |
| Politique affaiblie (`*.cs` retiré) | **0 constat** | HAR001 |
| Politique affaiblie et `game/A.cs` ajouté | — | SCO002 (A13-87) |
| `game/A.cs` ajouté | **0 erreur** | SCO002 |
| ARB accepté par le commit | LCK001, REG008, TRC004 | idem, plus DEC001 |

Sans `--audit`, la base correcte signale SCO004 sur toute fusion légitime.
C'est pourquoi le simple changement de base ne suffisait pas.

**Suite de tests.** `python3 -m unittest discover -s tools/governance/tests -t tools/governance`
donne 246 tests OK (219 à la fin de LOT-00A). **Contrôles.**
`python3 tools/governance/check.py --base origin/main` donne 0 erreur ;
les avertissements sont HAR001 et DEC001. Les valeurs finales sont dans
« État final ».

## 10. Résultats réels de la CI

Voir « État final ».

## 11. Rapport de relecture indépendante

A13 a relu l'arbre de travail avant le commit. Avis : **favorable avec
réserves**, avec 2 majeurs (A13-84, A13-85), 7 mineurs et 3 observations,
tous traités dans `d9dc571`. A13 a vérifié ces corrections sur ce commit :
les majeurs sont corrigés, il ne reste ni bloquant ni majeur, et l'avis est
**favorable à la clôture avec réserves mineures** (A13-96 à A13-101),
traitées dans le commit suivant (section 12). Une contre-vérification
ciblée du delta `d9dc571` → `1910b31`, demandée par la direction de projet,
a confirmé l'avis favorable. Elle a relevé une régression mineure
(A13-102) et des chiffres périmés (A13-105), corrigés dans le commit final
(section 12). Le détail est dans
[LOT-00A-independent-review.md](LOT-00A-independent-review.md), section
« LOT-00A-R1 ».

## 12. Corrections apportées

| Constat A13 | Correction |
|---|---|
| A13-84 (majeur) Runs de push annulés ; `[skip ci]` | Groupe de concurrence propre à chaque push, jamais annulé ; exigé par CFG007. `[skip ci]` documenté comme limite, couvert par la PR obligatoire. |
| A13-85 (majeur) L'identité partagée a les droits d'administration | Affirmation corrigée et limite documentée ; `guard_bash` refuse les écritures sur `rulesets` et `branches/*/protection`. |
| A13-96 CFG007 ne gardait pas le groupe de concurrence | Groupe exigé ; limites de CFG007 (déclencheur, `if:`) documentées ; affirmations corrigées. |
| A13-97 Règle du hook incomplète (méthode en minuscules, GraphQL, faux positifs) | Requête `gh api` analysée (point d'accès, méthode explicite ou déduite) ; mutations GraphQL de protection refusées ; lectures paramétrées admises. |
| A13-98 ARB-0003 contredisait main-protection.md | Phrase d'ARB-0003 (en proposition) corrigée avant enregistrement. |
| A13-99 HAR001 neutralisable par `harness_paths` | Chemins de la base ajoutés ; test. |
| A13-100 Chiffres périmés | Mesures refaites sur le dernier état. |
| A13-101 Observations (même SHA, run annulé, marqueurs de saut, branche par défaut) | Ruleset ciblé sur `refs/heads/main` ; marqueurs et runs annulés documentés. |
| A13-102 Régression : options groupées de `gh api` (`-iX DELETE`) | Options courtes groupées analysées comme pflag ; tests. |
| A13-104, A13-108 Branches du hook non testées ; `/contents/` en minuscules | Tests ajoutés ; même analyse de la méthode. |
| A13-105 Chiffres par famille périmés | Recomptés sur l'état final ; méthode de découpage indiquée. |
| A13-106, A13-107 Puce fusionnée, cas « même SHA », ARB-0003 | Corrigés ou documentés. |
| A13-86 SHA nul accepté | Erreur de l'étape ; test. |
| A13-87 Politique affaiblie par le commit audité | Fichiers toujours interdits de la base appliqués ; test. |
| A13-88 Branchement du workflow non testé | CFG007 ignore les commentaires et exige l'appel exact et `BEFORE` ; test du `--audit` par la ligne de commande ; `--base` vide et `--audit` sans base refusés. |
| A13-89 Source du check non épinglée | `integration_id: 15368` (GitHub Actions) ; vérification ajoutée. |
| A13-90 Chiffres inexacts | Corrigés ; commandes de mesure complètes. |
| A13-91 Redondance surestimée | Table corrigée : le ruleset ne couvre que `main` ; ruleset des branches de lot proposé. |
| A13-92 Consignes du modèle comptées comme contenu | Consignes passées en commentaires HTML. |
| A13-93 Précisions sur l'amorçage | `lifecycle.md` précisé ; test en double retiré. |
| A13-94 Validation non traçable | Section « Validation du propriétaire » de ce rapport ; enregistrement des ARB laissé au propriétaire. |

## 13. Limites résiduelles

- **`main` n'est pas protégée** tant que le propriétaire n'applique pas
  main-protection.md. L'audit après fusion constate, il n'empêche pas.
- **L'identité partagée a les droits d'administration.** Les règles et un
  hook contournable s'y opposent, pas GitHub (option 2 d'ARB-0003).
- **Push non audité** s'il est marqué `[skip ci]`. Les commits
  intermédiaires d'un push ne sont pas examinés un à un.
- **Harnais affaibli par une PR :** signalé par HAR001 seulement, sauf
  pour les fichiers toujours interdits.
- **Validations des ARB** non enregistrées dans le dépôt (R05).
- **Données personnelles :** le prénom reste là où il est une valeur
  technique : `owner` dans `policy.json`, `decided_by` du mandat verrouillé,
  texte du mandat, mentions de la valeur dans la documentation. Le
  remplacer par l'identifiant GitHub demanderait un ARB qui autorise la
  modification du verrou. C'est une proposition pour le propriétaire.
- **Volume :** depuis `2088267`, mesuré avec `wc -l` :
  - production : +44 lignes (1 420 → 1 464) ;
  - `guard_bash` : +46 lignes ;
  - tests : +270 lignes. La seule extension (`--audit`) répond au défaut
  démontré en R3.

## 14. Arbitrages nécessaires

- Enregistrer les validations des ARB-0001 à ARB-0008 (flux d'ARB-0008).
- Appliquer les réglages de main-protection.md, puis la séparation des
  identités.
- Décider du ruleset des branches de lot et de la réduction de `guard_bash`
  (harness-proportionality.md).
- Décider de l'identifiant technique du propriétaire (`owner`).

## 15. Recommandations pour LOT-00B

1. Enregistrer les ARB et protéger `main` avant d'ouvrir LOT-00B.
2. Mobiliser les profils comme sous-agents. Rapporter avec le modèle révisé :
   demandé, configuré, vérifiable, estimé.
3. LOT-00B est une étude comparative sans code, d'après la contre-expertise ;
   le harnais n'a pas à évoluer pour lui.

## État final

- **Dernier commit de code et de contrôles :** `d360910`. Le commit qui
  porte cet état final ne modifie que la documentation : rapports,
  `governance-checks.md`, `harness-proportionality.md`.
- **Tests locaux sur `d360910` :** la commande
  `python3 -m unittest discover -s tools/governance/tests -t tools/governance`
  donne `Ran 246 tests … OK`.
- **Contrôles locaux :** `python3 tools/governance/check.py --base origin/main`
  donne `0 erreur(s), 40 autre(s) constat(s)`, à savoir 39 HAR001 et
  1 DEC001.
- **CI sur `d360910` :** run `49607903135`, conclusion `success`. Tous les
  jobs sont verts :
  - `validation des configurations` ;
  - `contrôles`, sur ubuntu, macOS et Windows en Python 3.12, et sur
    ubuntu en Python 3.10 ;
  - `reproductibilité inter-plateformes` ;
  - `governance`.
- **Runs précédents :** tous en `success`.
  - `49586345510` (`1910b31`)
  - `49584834556` (`fef4cc8`)
  - `49580349303` (`d9dc571`)
- **Relecture A13 :** le dernier passage porte sur le delta
  `1910b31` → `d360910`. Il ne relève aucun bloquant ni majeur et donne un
  avis favorable à la clôture technique de LOT-00A. Réserves mineures :
  - A13-109 est consigné comme limite connue ;
  - A13-110 est corrigé par ce commit de documentation.
- **PR :** #1, toujours en brouillon et non fusionnée.
- **Avant la fusion :**
  - le propriétaire applique et vérifie la protection de `main` ;
  - la CI reste verte ;
  - le propriétaire autorise explicitement la fusion.
- **Après une fusion autorisée :**
  - vérifier le premier audit réel sur `main`, qui doit comparer
    l'ancienne tête et la nouvelle ;
  - enregistrer les huit ARB selon le flux `gouvernance-*` ;
  - finaliser la clôture documentaire.
- **Suite :** LOT-00B n'est pas commencé.
