# Contrôles de gouvernance

Point d'entrée unique, exécutable **sans Claude Code**, avec Python 3.10 ou
plus récent et sans dépendance :

```sh
python3 tools/governance/check.py                          # tous les contrôles, vue locale
python3 tools/governance/check.py --base origin/main       # + contrôles différentiels (CI)
python3 tools/governance/check.py check --only lock,scope  # sous-ensemble
python3 tools/governance/check.py --base origin/main check --json   # sortie JSON déterministe
python3 tools/governance/check.py lock [--authorize ARB-XXXX]       # verrouiller les décisions
python3 -m unittest discover -s tools/governance/tests -t tools/governance -v
```

Codes de sortie : `0` aucune erreur, `1` au moins une erreur, `2` usage invalide.
Sévérités : `error` (bloque), `warning` (à examiner), `info`.

La configuration est dans [`policy.json`](../../tools/governance/policy.json).
Chaque contrôle a au moins un test positif (le dépôt réel est propre) et des
tests négatifs (mutation ciblée d'une copie du dépôt). Les codes surchargés
(plusieurs situations sous un même code) ont un test par situation
principale ; SCO006 (échec de `git diff`) n'a pas de test, faute de moyen
simple de le provoquer.

Avec `--base`, une base introuvable est une erreur (BAS001) pour `statuses`,
`lock`, `scope` : les contrôles différentiels ne passent jamais en silence.

### Base selon l'événement de CI (LOT-00A-R1, R3)

L'étape « Base des contrôles » du workflow choisit la base :

| Événement | Base | Mode |
|---|---|---|
| `pull_request` | `origin/<branche cible>` (`main`) | normal |
| `push` sur `main` | `github.event.before`, le commit précédent de `main` | `--audit` |
| `push` sans commit précédent (SHA nul : `main` supprimée puis recréée) | — | **échec** de l'étape |
| `push`, base inaccessible (historique réécrit ou incomplet) | — | **échec** de l'étape |
| `workflow_dispatch` | `origin/main` ; lancé sur `main`, c'est un contrôle non différentiel | normal |

Avant LOT-00A-R1, un push sur `main` utilisait `--base origin/main`. Or, au
moment du push, `origin/main` désigne le commit poussé lui-même : les
contrôles différentiels comparaient HEAD à lui-même et ne voyaient ni un
verrou réécrit (LCK003), ni un fichier de jeu (SCO002), ni une modification
du harnais (HAR001). Le comportement a été reproduit avant correction, voir
le rapport LOT-00A-R1 et `PostMergeAuditTests`.

En mode `--audit`, la base doit être un ancêtre de HEAD (BAS002 sinon :
historique de `main` réécrit). Le périmètre propre au lot, déjà contrôlé
dans la PR, n'est pas recontrôlé (SCO008, information). Les fichiers
toujours interdits, le verrou, les statuts et HAR001 le sont. Les fichiers
toujours interdits sont ceux de la politique du commit **et** de celle de
la base : une PR ou un push qui retire un motif de `always_forbidden` ne se
l'applique pas (A13-87). Les autres règles sont lues dans le commit
contrôlé. Un affaiblissement du code ou de la politique du harnais est
signalé par HAR001, et seulement par lui ; la revue du propriétaire
tranche.

`check.py` refuse un `--base` vide et un `--audit` sans `--base` (code 2).
Un run de push sur `main` n'est jamais annulé par un run plus récent, et
chacun a son propre groupe de concurrence (A13-84). CFG007 exige, hors
lignes de commentaire, la lecture de `github.event.before`, l'appel avec
`$GOV_AUDIT`, ce groupe de concurrence et `cancel-in-progress` limité aux
PR. CFG007 reste une recherche de texte : il ne voit ni la suppression du
déclencheur `push`, ni une condition `if:` ajoutée à une étape. Seule la
revue d'un changement du workflow, signalé par HAR001, couvre ces cas.
Les chemins du harnais (`harness_paths`) sont ceux du commit et de la base.

**Limites.**
- Un push marqué d'un marqueur de saut (`[skip ci]`, `[ci skip]`, `[no ci]`,
  `[skip actions]`, `[actions skip]`, `skip-checks: true`) n'est pas audité ;
  un run de push annulé ou interrompu n'est pas rattrapé.
- Les commits intermédiaires d'un push ne sont pas examinés un à un : un
  secret ajouté puis retiré dans le même push reste dans l'historique
  public. Seule la *push protection* de GitHub le couvre.
- Les tests `WorkflowBaseStepTests`, qui exécutent l'étape sous bash, ne
  sont pas lancés sous Windows.
- Deux push du même SHA (après une réécriture de `main`) partagent un groupe
  de concurrence : un run en attente peut alors être remplacé.
- `guard_bash` : formes connues non reconnues (A13-109, A13-112), qui relèvent
  du risque accepté de contournement des hooks :
  - une option booléenne suivie d'une valeur (`gh api -i=t -X DELETE …`) ;
  - une valeur d'en-tête qui ressemble à `-R` (`-H -R:x`) ;
  - `branch=` cité dans un autre champ de `/contents/`.

Une fusion de plusieurs commits est contrôlée en bloc, de `before` à HEAD.
L'audit constate après coup : seule la protection de `main` empêche.

## Correspondance avec le mandat

| Exigence (mandat §8) | Contrôle | Codes |
|---|---|---|
| Validité des profils d'agents | `agents` | AGT001–AGT010 |
| Cohérence des instructions | `instructions` | INS001–INS005 |
| Présence des documents obligatoires | `documents` | DOC001–DOC003 |
| Unicité des identifiants | `registries` | REG001–REG008 |
| Validité des références croisées | `references` | REF001–REF003 |
| Cohérence des statuts | `statuses` | STA001–STA011, DEC001–DEC002 (avertissements) |
| Respect du périmètre des mandats | `scope` | SCO000–SCO008 |
| Traçabilité des décisions | `traceability` | TRC001–TRC004 |
| Détection des modifications de décisions acceptées | `lock` (+ `statuses` STA008, STA011) | LCK001–LCK007 |
| Présence des rapports de production | `reports` | RPT001–RPT004 |
| Absence de secrets dans les livrables | `secrets` | SEC001–SEC004 |
| Validation des configurations (mandat §9) | `configs` | CFG001–CFG007, HAR001 (avertissement) |
| Base différentielle introuvable ou non ancêtre (audit) | `statuses`, `lock`, `scope` | BAS001, BAS002 |

## Détail et limites

### `documents`
Fichiers et répertoires obligatoires (`policy.json`), index de chaque
registre, liens relatifs Markdown (hors blocs de code).
**Limites** : ne juge pas la qualité du contenu ; ne vérifie ni les ancres
(`#section`) ni les liens web ; un document « non vide » peut être creux.

### `agents`
Seize profils exactement, un par entrée de la liste de référence ; en-tête
lisible ; `name` = nom de fichier ; modèle et effort conformes ; titre
`# Axx` ; neuf sections obligatoires ; profil A13 sans outil d'écriture,
`disallowedTools` complet, `permissionMode: plan`.
**Limites** : vérifie la **déclaration**, pas le comportement réel de Claude
Code (un champ inconnu y est ignoré sans erreur ; la session qui lance un
agent peut restreindre ou élargir ses droits). La présence d'une section ne
dit rien de sa pertinence. `Bash` permet techniquement d'écrire : la lecture
seule de A13 n'est pas une garantie technique.

### `instructions`
Règles `### Rxx` uniques ; toute règle citée dans AGENTS.md, CLAUDE.md,
CONTRIBUTING.md ou un profil existe ; AGENTS.md cite toutes les règles ;
CLAUDE.md importe `@AGENTS.md` ; tableaux d'équipe d'AGENTS.md et de team.md
conformes à la liste de référence.
**Limites** : ne détecte pas une contradiction exprimée en langage naturel
(par exemple deux phrases qui se contredisent sans citer de règle). C'est le
rôle de la relecture A13.

### `registries`
En-têtes au format restreint ; champs obligatoires ; format d'identifiant ;
nom de fichier commençant par l'identifiant ; unicité tous registres
confondus ; identifiants réservés non utilisés ; rangement dans le bon
registre ; pas de fichier étranger ; index `README.md` à jour (présence et
statut de chaque enregistrement).
**Limites** : l'unicité est vérifiée à un instant donné ; la non-réutilisation
d'un identifiant supprimé n'est détectée que pour les enregistrements décidés
(STA008, avec `--base`).

### `references`
Tout identifiant cité dans un document Markdown existe (sauf identifiants
réservés) ; champs `refs`, `depends_on`, `authorizes`, `superseded_by`,
`supersedes` valides ; rapport déclaré présent.
**Limites** : ne lit que les `.md` (pas le code, pas les messages de commit) ;
les modèles (`docs/governance/templates/`) sont exclus ; un identifiant écrit
autrement (`ADR 1`, `adr-0001`) n'est pas reconnu.

### `statuses`
Statut autorisé pour le registre ; preuves exigées par statut (`decided_by`,
`decision_date`, `verification`, `validated_by`, `reason`,
`superseded_by`) ; acceptation par le propriétaire pour ADR, MEC, ARB, LOT ;
pas de décision fondée sur une proposition ; sévérité et niveaux de risque.
Avec `--base` : pas de régression de statut, statut terminal figé, pas de
suppression d'un enregistrement décidé ; report, abandon ou remplacement
d'une décision d'un registre protégé seulement avec un ARB du propriétaire
présent sur la base (STA011) ; chaque décision, validation, clôture, report
ou abandon introduit par la PR est signalé (DEC001), ainsi que chaque ARB
portant `authorizes` (DEC002). Ces signalements sont repris dans le résumé
du job CI pour que le propriétaire les confirme.
**Limites** : **le harnais ne peut pas prouver qu'un humain a écrit
`decided_by: Jean-François`** ; seule la fusion par le propriétaire et la
protection de `main` ([ARB-0003](../governance/arbitrages/ARB-0003-main-branch-protection.md))
en font une garantie. Le champ `verification` est un texte libre : sa
véracité relève de la relecture. Sans `--base`, les transitions ne sont pas
contrôlées.

### `traceability`
ADR et MEC décidées citent un LOT ou un ARB ; MEC décidée cite un ARB ; ANO et
EXP citent leur lot ; ARB accepté porte sa `decision`.
**Limites** : vérifie l'existence du lien, pas sa pertinence.

### `lock`
Chaque ADR, MEC, ARB, LOT décidé figure dans `accepted.lock.json` avec
l'empreinte SHA-256 de son contenu figé (corps + champs hors cycle de vie).
Une entrée verrouillée le reste quel que soit le statut ultérieur ou le
drapeau `protected` de son registre ; avec `--base`, une nouvelle entrée pour
un enregistrement non décidé est refusée (LCK007).
Avec `--base` : une empreinte existante ne disparaît jamais (LCK006) et ne
change que si l'entrée consigne, dans `authorizations`, un ARB **au statut
`acceptee`, décidé par le propriétaire, présent sur la base**, qui cite
l'identifiant, et qui n'a pas déjà servi pour lui (LCK003).
**Limites** : sans `--base`, un contributeur peut recalculer le verrou dans
le même commit (le contrôle différentiel de la CI le détecte) ; l'autorisation
repose, comme `statuses`, sur l'intégrité de `main`. Les fins de ligne sont
normalisées (`.gitattributes`, LF) ; les espaces de début et de fin du corps
sont ignorés.

### `reports`
Tout LOT `implementee` ou au-delà déclare un rapport existant, qui cite le
lot dans son corps et contient les quinze sections exigées par le mandat
(§14), chacune non vide ; il déclare aussi un rapport de relecture
indépendante (`review`) non vide, avec une section de synthèse ou de bilan
(RPT004).
**Limites** : vérifie la présence de contenu, pas son exactitude (SHA,
résultats de CI) : c'est l'objet de la relecture et de la contre-expertise.

### `scope`
Avec `--base` : les extensions de jeu (`*.cs`, `*.gd`, `*.godot`, …) sont
interdites sur toute branche ; le lot actif est déduit de la branche
(`lot-00a-…` → `LOT-00A`) ou de `--lot`, une branche sans lot est une erreur
sauf `main` (SCO004) ; le mandat est lu **sur la base**, pas dans la PR, et
doit être `acceptee` ou `implementee` sur la base **et** dans la PR (SCO003 ;
exception d'amorçage pour LOT-00A) ; une branche de gouvernance
`gouvernance-…` ne peut modifier que des enregistrements, leurs index et de
nouvelles entrées du verrou (SCO007, proposition ARB-0008) ; `main` n'est
admise sans lot que si elle n'apporte aucun changement ; la branche doit être celle du mandat ; chaque fichier modifié
(commis, non commis ou non suivi) doit correspondre à `scope_allowed` et à
aucun motif de `scope_forbidden`.
**Limites** : motifs `fnmatch` (`*` traverse les `/`) ; le contrôle ne voit
que des chemins, pas l'intention d'un changement (un fichier autorisé peut
contenir du travail hors mandat) ; les fichiers ignorés par `.gitignore` ne
sont pas vus ; pendant l'amorçage, le périmètre de LOT-00A est celui de la
branche du lot.

### `secrets`
Noms de fichiers d'identifiants ; motifs connus (AWS, GitHub, Anthropic,
OpenAI, Slack, Google, clés privées, JWT, URL avec identifiants) ; affectations de
forte entropie à une clé contenant `password`, `secret`, `token`, `api_key`…
(avec préfixe ou suffixe, valeur citée ou non). Analyse les fichiers suivis
et non suivis non ignorés ; UTF-16 avec BOM décodé ; chaînes imprimables
extraites des fichiers binaires.
Pour limiter les faux positifs, une valeur n'est retenue que si elle mêle
lettres et chiffres et n'est ni une URL, ni un chemin explicite (`/`, `./`,
`../`, `~/`), ni un nom qualifié court (`Module.fonction`). Un nom de fichier
non UTF-8 est une erreur (SEC004).
**Limites** : détection par motifs : un secret de format inconnu, encodé
(base64…), découpé, sans chiffre ou de faible entropie passe ; UTF-16 sans
BOM et UTF-32 ne sont pas décodés ; l'historique git n'est pas analysé ;
les fichiers de plus de 2 Mo sont signalés et non analysés. Recommandation :
activer *secret scanning* et *push protection* sur GitHub.

### `configs`
`.claude/settings.json` et les JSON du harnais bien formés ; scripts de hooks
présents ; règles `permissions.deny` présentes ; workflows avec bloc
`permissions` racine limité à `contents: read`, permissions de job dans la
même limite, toute autre écriture de `permissions` refusée, déclencheurs
`pull_request_target` et `workflow_run` interdits, actions épinglées sur un
SHA complet (y compris en style `{uses: …}`) ; le workflow principal doit
exécuter `check.py --base`, les tests et le contrôle YAML (CFG007). Avec
`--base`, chaque fichier du harnais modifié est signalé (HAR001).
**Limites** : l'analyse ligne à ligne reste une approximation du YAML ; la
CI la double d'une analyse sémantique PyYAML (`yaml_crosscheck.py`), qui
seule fait foi pour les workflows. Ne vérifie pas que le SHA épinglé
correspond à une version saine. Une PR peut modifier le harnais lui-même : HAR001 le
rend visible tant que le workflow s'exécute encore ; une PR qui vide le
workflow (en gardant les chaînes exigées par CFG007, simple recherche de
sous-chaîne) ne produit plus aucun signal. Seules la revue du propriétaire
et la vérification `governance` obligatoire (ARB-0003) l'empêchent.
Les actions composites locales (`.github/actions/**/action.yml`) sont
contrôlées ; les images `container:` ne le sont pas.

## Hooks Claude Code

`.claude/hooks/guard_protected_records.py` refuse une modification du contenu
figé d'une décision acceptée et toute édition manuelle du verrou ;
`.claude/hooks/guard_bash.py` refuse fusion, sortie de brouillon, push sur
`main` (y compris `HEAD` quand la branche courante est `main`), push forcé,
`--all`, `--mirror`, `--prune`, suppression distante, motifs `*`, push sans
branche explicite, `--no-verify` (et ses abréviations), `git commit -n`,
`git am -n`, `git subtree push` vers `main` et les écritures sur `main` par
`gh api`. Il analyse la commande en une seule passe récursive : guillemets
sur plusieurs lignes, `$'...'`, échappements, concaténations comme `"ma"in`
recomposées, accolades développées, commentaires seulement en début de mot
non cité, redirections (cible lue comme un mot entier), here-strings,
heredocs (corps ignoré, sauf les substitutions d'un corps non cité),
`bash -c`, `eval`, sous-shells avec leur propre répertoire, substitutions
`$(...)`, `<(...)` et backquotes lues par le même analyseur, imbrication
au-delà de quatre niveaux refusée. `HEAD` est résolu dans le répertoire de
`git -C`, `--git-dir`, `GIT_DIR=`, `cd`, `pushd`, et après un
`git checkout` ou `git switch` vu plus tôt dans la même commande. Il ne
refuse donc pas un texte qui ne fait que mentionner `git push origin main`
(message de commit, `--body`, heredoc).
Non couverts : commandes indirectes (`$x push`, `$(which git)`),
`git send-pack`, alias git, scripts et fonctions shell, `<<` dans une
expression arithmétique `(( ))`, motifs `case` dans `$(...)` (refusés à
tort au pire), script passé à un shell par heredoc (`bash <<'EOF'`) ou par
substitution (`bash -c "$(cat …)"`), effets de `push.default=upstream`
(une branche qui suit `main` y pousse). Une substitution est jugée avec le
répertoire et la branche connus au début de la commande (un `cd` ou un
`checkout` placé avant elle dans la même commande n'est pas pris en compte
pour elle). **Hypothèses** (R09) : un refspec issu d'une substitution
(`"$(git branch --show-current)"`) est supposé désigner la branche
courante, et un push vers la branche par défaut calculée autrement n'est
pas reconnu ; dans `$(...)`, une ligne qui commence par le délimiteur d'un
heredoc et contient `)` le clôt, comme bash 5.2 ; les noms de mutations
GraphQL ne sont cherchés que dans `gh api` ou dans une commande qui
contient `gh … api … graphql`. Faux positifs connus : un mot `git`
n'importe où dans une commande simple (`echo Ne pas lancer git push origin
main`) ; un push de `HEAD` après un `cd` vers un chemin calculé
(`cd "$(git rev-parse --show-toplevel)"`), à remplacer par le nom de la
branche.
**Limites** : ne s'appliquent qu'aux outils de Claude Code de ce dépôt ;
reconnaissance par motifs, contournable (scripts, alias, variables) ; en cas
d'erreur interne, **les deux hooks** laissent passer et l'écrivent sur la
sortie d'erreur. Ce sont des garde-fous : **la CI et la protection de `main`
font foi**.

## Contrôle croisé YAML (CI)

`tools/governance/yaml_crosscheck.py` vérifie avec PyYAML (épinglé par
empreinte dans `requirements-ci.txt` ; l'empreinte est celle du paquet pour
Python 3.12 sous Linux x86_64, seul environnement où il est installé) que
chaque en-tête est lu à l'identique par un vrai parseur YAML, donc par
Claude Code, et contrôle la sémantique des workflows.

## Reproductibilité

La sortie (texte et JSON) est triée, sans horodatage, en UTF-8 avec fins de
ligne LF sur toutes les plateformes. La CI exécute les contrôles deux fois
par plateforme (sorties écrites hors du dépôt), compare sorties et codes de
retour, puis compare les sorties de Linux, macOS et Windows entre elles. Le
job `governance` agrège tous les résultats.
