# Rapport de livraison — LOT-00A

Mandat : [LOT-00A](../mandates/LOT-00A-production-harness.md) — Gouvernance et
harnais de production. Relecture : [LOT-00A-independent-review.md](LOT-00A-independent-review.md).
Ce rapport ne contient que des faits vérifiés ; chaque résultat cite sa
commande ou son run (R08). Les hypothèses sont signalées comme telles (R09).

## 1. URL de la PR

<https://github.com/mengpo1/black-circuit/pull/1> — ouverte en **brouillon**
(R03), base `main`, non fusionnée. Le pilotage de LOT-00A tient en une seule
PR (R02).

## 2. Branche

`lot-00a-production-harness`, créée depuis le commit d'amorçage `d1319e3` de
`main` (autorisé par le mandat §13 : un `README.md` minimal).

## 3. SHA du dernier commit

Voir la section « État final » en fin de rapport (le SHA d'un commit ne peut
pas figurer dans ce même commit).

## 4. Agents réellement mobilisés

| Agent | Mobilisation réelle |
|---|---|
| A01, A14, A16, A12 | Rôles tenus par **la session de production elle-même** (une seule session Claude Code). Les profils `.claude/agents/` ont été créés pendant le lot et n'étaient pas chargeables comme types d'agents par cette session, démarrée avant leur création. |
| A13 | **Sous-agent distinct**, lancé huit fois : une relecture complète, puis sept vérifications des corrections. Les six premiers passages ont reçu la consigne du profil A13 ; le huitième a été lancé directement avec le profil `a13-relecture-independante`, devenu chargeable en cours de session. Toujours en lecture seule sur le dépôt. |
| A02 à A11, A15 | Non mobilisés. La note de cadrage H01–H09 a été rédigée par la session de production, pas par A15. |

Au plus deux agents actifs en même temps : la session et un passage d'A13 (R17 respectée).

## 5. Modèles et niveaux d'effort réellement utilisés

| Agent | Modèle demandé | Modèle réel | Effort |
|---|---|---|---|
| Session de production (A01, A14, A16, A12) | Opus / Sonnet / Haiku selon le rôle | Claude Opus 5.5 (`claude-opus-5-5`) pour tous les rôles | niveau de la session, non fixé par profil |
| A13 (sous-agent) | Opus, Max | `opus` (Claude Opus 5.5), effort `max` demandés à l'appel | `max` |

Écart : A16 (Sonnet) et A12 (Haiku) ont été tenus par Opus 5.5, faute de
sous-agents dédiés. Les alias et niveaux des profils sont vérifiés dans
[model-adaptations.md](../governance/model-adaptations.md) : tous les niveaux
du mandat sont disponibles sur l'API Anthropic, sans adaptation.

## 6. Répartition du travail

Répartition indicative (une seule session : pas de mesure possible par agent) :
conception du harnais et des contrôles (A14) environ 40 % ; tests, CI et
corrections (A16) environ 30 % ; gouvernance, registres, profils, cadrage
(A01) environ 20 % ; documentation (A12) environ 10 %. A13 : huit passages
indépendants, hors de ce décompte.

## 7. Inventaire des fichiers

| Emplacement | Contenu |
|---|---|
| Racine | `AGENTS.md`, `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `.gitattributes`, `.gitignore` |
| `.claude/agents/` | 16 profils A01 à A16 |
| `.claude/hooks/`, `.claude/settings.json` | 2 hooks de garde, permissions `deny` |
| `.github/` | `workflows/governance.yml`, `CODEOWNERS`, modèle de PR |
| `tools/governance/` | `check.py`, `bcgov/` (parseur, cœur, contrôles, CLI), `policy.json`, `accepted.lock.json`, `yaml_crosscheck.py`, `requirements-ci.txt`, `tests/` |
| `docs/governance/` | règles R01–R17, cycle de vie, registres, équipe, adaptations, 8 ARB, 4 RSK, modèles |
| `docs/decisions/` | ADR-0001 à ADR-0003 (propositions) |
| `docs/anomalies/` | ANO-0001 à ANO-0022 |
| `docs/mandates/` | LOT-00A |
| `docs/research/` | note de cadrage H01–H09 |
| `docs/architecture/`, `docs/testing/`, `docs/roadmap/`, `docs/gameplay/`, `docs/reports/` | architecture du harnais, contrôles et limites, feuille de route, index, rapports |

Aucun répertoire technique de jeu (mandat §6) ; aucun code Godot ou C#.

## 8. Contrôles implémentés

Douze familles, exécutables sans Claude Code (`python3 tools/governance/check.py`),
détaillées avec leurs limites dans [governance-checks.md](../testing/governance-checks.md) :
`documents`, `agents`, `instructions`, `registries`, `references`, `statuses`,
`traceability`, `lock`, `reports`, `scope`, `secrets`, `configs`. Plus : contrôle
croisé YAML et sémantique des workflows (CI), deux hooks Claude Code.

## 9. Résultats réels des tests

Voir « État final ».

## 10. Résultats réels de la CI

Voir « État final ». Historique : le premier run (`49504144165`, commit
`6190181`) a échoué sur les quatre jobs de la matrice (ANO-0012) ; le job
`validation des configurations` était vert.

## 11. Rapport de relecture indépendante

[LOT-00A-independent-review.md](LOT-00A-independent-review.md).
- **Première relecture :** 1 bloquant, 10 majeurs, 6 mineurs et
  4 observations, avec un avis « non livrable en l'état ».
- **Sept vérifications ensuite :** chacune a contrôlé les corrections du
  passage précédent. Les constats vont d'A13-01 à A13-83.
- **Dernier passage, sur `e1bbbbd` :** aucun bloquant ni majeur.
- **Bilan :** aucun bloquant ni majeur ouvert (voir la synthèse de la
  relecture).

## 12. Corrections apportées

Tous les constats bloquants et majeurs ont été enregistrés et corrigés :
ANO-0001 à ANO-0022, dont ANO-0012, issu de la CI. ANO-0019 à ANO-0022
portent sur le hook `guard_bash`, qui est devenu un analyseur shell récursif. les mineurs ont été
corrigés ; les observations sont traitées ou reportées (voir le tableau de la
relecture). Principales corrections : sortie UTF-8/LF, verrou avec
autorisation à usage unique, report et abandon possibles sous arbitrage,
périmètre lu sur la base, analyse des workflows durcie et doublée par PyYAML,
détection de secrets élargie, harnais obligatoire et modifications signalées,
job d'agrégation `governance`, signalement des décisions d'une PR, contrôle
du rapport de relecture. La suite est passée de 128 tests (`6190181`) à
219 tests (`bbfc414`).

## 13. Limites résiduelles

- **Acceptation non prouvable.** Le harnais ne peut pas prouver qu'une
  acceptation vient du propriétaire ; il la signale (DEC001, DEC002). La
  garantie dépend de la protection de `main` ([ARB-0003](../governance/arbitrages/ARB-0003-main-branch-protection.md),
  non appliquée à ce jour) et de [ARB-0007](../governance/arbitrages/ARB-0007-verifiable-acceptance.md).
- **Identité des agents.** Les agents poussent avec les accès du propriétaire
  (la PR #1 est à son nom) : GitHub ne distingue pas leurs actions des siennes.
- **Amorçage.** L'en-tête de LOT-00A et son périmètre ont été écrits par le
  producteur (ARB-0005) ; pour cette PR, la base ne contient ni mandat ni
  verrou, donc les contrôles différentiels du verrou n'ont rien à comparer.
- **Propositions mises en œuvre.** Le harnais applique ADR-0001 à ADR-0003 et
  le format de lot d'ARB-0001, encore au statut `proposition`.
- **Harnais modifiable par la PR qu'il contrôle** ; HAR001 le signale, la
  revue du propriétaire seule l'empêche.
- **Détections par motifs** (secrets, hooks, workflows en local) : contournables
  par un auteur déterminé ; voir les limites de chaque contrôle.
- Hooks dépendants de `python3` (souvent absent sous Windows).
- Hook `guard_bash` : c'est un garde-fou par analyse du texte, pas une
  barrière. Il ne couvre pas les commandes indirectes, `git send-pack`,
  les alias, les scripts, un script passé à un shell, ni
  `push.default=upstream`. Une substitution y est jugée avec le répertoire
  initial. Ces limites et ses hypothèses (R09) sont écrites dans la section
  Hooks de governance-checks.md. Les compléments de `bbfc414` n'ont pas été
  revérifiés par A13.
- Secrets : les faux positifs d'A13-44 sont un compromis à arbitrer par le
  propriétaire. Des mutants survivent encore (A13-45).
- Complexité (A13-18) : environ 3 900 lignes de Python, tests compris. Le
  hook `guard_bash` en compte à lui seul près de 600, ce qui pèse sur R14 :
  sa simplification ou son retrait, une fois ARB-0003 appliqué, est à
  envisager.

## 14. Arbitrages nécessaires

| ARB | Question |
|---|---|
| [ARB-0001](../governance/arbitrages/ARB-0001-lot-id-format.md) | Format `LOT-00A` ou `LOT-XXXX` |
| [ARB-0002](../governance/arbitrages/ARB-0002-accept-lot-00a-adrs.md) | Acceptation des ADR-0001 à ADR-0003, délégation éventuelle à A01 |
| [ARB-0003](../governance/arbitrages/ARB-0003-main-branch-protection.md) | Protection de `main`, vérification `governance`, identité des agents, secret scanning |
| [ARB-0004](../governance/arbitrages/ARB-0004-simulation-harness-framing.md) | Note de cadrage H01–H09 |
| [ARB-0005](../governance/arbitrages/ARB-0005-lot-00a-header.md) | Confirmation de l'en-tête et du périmètre de LOT-00A |
| [ARB-0006](../governance/arbitrages/ARB-0006-license.md) | Licence |
| [ARB-0007](../governance/arbitrages/ARB-0007-verifiable-acceptance.md) | Preuve vérifiable de l'acceptation |
| [ARB-0008](../governance/arbitrages/ARB-0008-governance-flow.md) | Flux de dépôt et d'acceptation des mandats sur une branche `gouvernance-*` |

Point à confirmer hors registre : la publication du prénom du propriétaire et
de son identifiant GitHub (issus du mandat) dans un dépôt public.

## 15. Recommandations pour LOT-00B

1. Appliquer ARB-0003 avant LOT-00B ; déposer et accepter le mandat LOT-00B
   sur `main` avant sa production (le harnais l'exige désormais).
2. Mobiliser réellement les profils comme sous-agents (session démarrée dans
   le dépôt) et mesurer la répartition par agent.
3. Ne pas ajouter de contrôle sans constat qui le justifie (R14, RSK-0004) ;
   envisager de générer les index de registres plutôt que de les tenir à la main.
4. Une fois `main` protégée, réduire le hook `guard_bash` au strict
   nécessaire (R14) : la protection serveur rend la plupart de ses règles
   redondantes.
5. Si le mandat ouvre le code : cœur de simulation C# sans Godot et H01
   minimal, après une EXP sur l'arithmétique (note de cadrage, §5).

## État final

- **Dernier commit de code et de contrôles :** `bbfc414`. Le commit qui
  porte ce rapport le suit et ne modifie que `docs/reports/`. Son SHA et
  son run de CI sont donnés dans la PR.
- **Tests locaux sur `bbfc414` :** la commande
  `python3 -m unittest discover -s tools/governance/tests -t tools/governance`
  donne `Ran 219 tests … OK`.
- **Contrôles locaux sur `bbfc414` :** la commande
  `python3 tools/governance/check.py --base origin/main` donne
  `0 erreur(s), 40 autre(s) constat(s)`, à savoir 39 HAR001 (fichiers du
  harnais créés par ce lot) et 1 DEC001 (LOT-00A passé à `implementee`, à
  confirmer par le propriétaire).
- **CI sur `bbfc414` :** run `49540363490`, conclusion `success`. Tous les
  jobs sont verts :
  - `validation des configurations` ;
  - `contrôles`, sur ubuntu, macOS et Windows en Python 3.12, et sur
    ubuntu en Python 3.10 ;
  - `reproductibilité inter-plateformes` ;
  - `governance`.
- **Runs verts précédents :**
  - `49537811274` (`e1bbbbd`)
  - `49534633410` (`7f18a9a`)
  - `49530632566` (`95ba62e`)
  - `49527636509` (`87f227a`)
  - `49524386295` (`fb17f1b`)
  - `49517307247` (`db7bc9d`)
- **PR :** #1, en brouillon et non fusionnée.
- **Suite :** LOT-00B n'est pas commencé. La contre-expertise de ChatGPT et
  la validation du propriétaire sont attendues.
