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
Chaque contrôle a au moins un test positif (le dépôt réel est propre) et un
test négatif par code d'erreur (mutation ciblée d'une copie du dépôt).

## Correspondance avec le mandat

| Exigence (mandat §8) | Contrôle | Codes |
|---|---|---|
| Validité des profils d'agents | `agents` | AGT001–AGT010 |
| Cohérence des instructions | `instructions` | INS001–INS005 |
| Présence des documents obligatoires | `documents` | DOC001–DOC003 |
| Unicité des identifiants | `registries` | REG001–REG008 |
| Validité des références croisées | `references` | REF001–REF003 |
| Cohérence des statuts | `statuses` | STA001–STA010 |
| Respect du périmètre des mandats | `scope` | SCO000–SCO006 |
| Traçabilité des décisions | `traceability` | TRC001–TRC004 |
| Détection des modifications de décisions acceptées | `lock` (+ `statuses` STA008) | LCK001–LCK006 |
| Présence des rapports de production | `reports` | RPT001–RPT003 |
| Absence de secrets dans les livrables | `secrets` | SEC001–SEC003 |
| Validation des configurations (mandat §9) | `configs` | CFG001–CFG006 |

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
suppression d'un enregistrement décidé.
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
Avec `--base` : une empreinte existante ne change, et ne disparaît, que si un
ARB **accepté par le propriétaire sur la branche de base** l'autorise.
**Limites** : sans `--base`, un contributeur peut recalculer le verrou dans
le même commit (le contrôle différentiel de la CI le détecte) ; l'autorisation
repose, comme `statuses`, sur l'intégrité de `main`. Les fins de ligne sont
normalisées (`.gitattributes`, LF) ; les espaces de début et de fin du corps
sont ignorés.

### `reports`
Tout LOT `implementee` ou au-delà déclare un rapport existant, qui cite le
lot et contient les quinze sections exigées par le mandat (§14).
**Limites** : vérifie les titres, pas l'exactitude du contenu (SHA, résultats
de CI) : c'est l'objet de la relecture et de la contre-expertise.

### `scope`
Avec `--base` : le lot actif est déduit de la branche (`lot-00a-…` →
`LOT-00A`) ou de `--lot` ; il doit exister et être `acceptee` ou
`implementee` ; la branche doit être celle du mandat ; chaque fichier modifié
(commis, non commis ou non suivi) doit correspondre à `scope_allowed` et à
aucun motif de `scope_forbidden` ni des extensions de jeu interdites
(`*.cs`, `*.godot`, …).
**Limites** : motifs `fnmatch` (`*` traverse les `/`) ; une branche hors
convention n'a pas de périmètre (avertissement SCO004) ; le contrôle ne voit
que des chemins, pas l'intention d'un changement (un fichier autorisé peut
contenir du travail hors mandat) ; les fichiers ignorés par `.gitignore` ne
sont pas vus.

### `secrets`
Noms de fichiers d'identifiants ; motifs connus (AWS, GitHub, Anthropic,
OpenAI, Slack, Google, clés privées, URL avec identifiants) ; affectations
`password|secret|token|api_key = "…"` de forte entropie. Analyse les fichiers
suivis et non suivis non ignorés, hors binaires.
**Limites** : détection par motifs : un secret de format inconnu, encodé,
découpé ou de faible entropie passe ; l'historique git n'est pas analysé ;
les fichiers de plus de 2 Mo sont signalés et non analysés. Recommandation :
activer *secret scanning* et *push protection* sur GitHub.

### `configs`
`.claude/settings.json` et les JSON du harnais bien formés ; scripts de hooks
présents ; règles `permissions.deny` présentes ; workflows avec bloc
`permissions` racine limité à `contents: read`, permissions de job dans la
même limite, déclencheurs `pull_request_target` et `workflow_run` interdits,
actions épinglées sur un SHA complet.
**Limites** : analyse ligne à ligne du YAML des workflows, pas un parseur
YAML complet (la CI vérifie en plus que les YAML sont bien formés avec
PyYAML) ; ne vérifie pas que le SHA épinglé correspond à une version saine.

## Hooks Claude Code

`.claude/hooks/guard_protected_records.py` refuse une modification du contenu
figé d'une décision acceptée et toute édition manuelle du verrou ;
`.claude/hooks/guard_bash.py` refuse fusion, push sur `main`, push forcé,
`--no-verify`.
**Limites** : ne s'appliquent qu'aux outils de Claude Code de ce dépôt ;
reconnaissance par motifs, contournable (scripts, alias, variables) ; en cas
d'erreur interne, le hook de décisions laisse passer. Ce sont des garde-fous :
**la CI et la protection de `main` font foi**.

## Contrôle croisé YAML (CI)

`tools/governance/yaml_crosscheck.py` vérifie avec PyYAML (épinglé par
empreinte dans `requirements-ci.txt`) que chaque en-tête est lu à l'identique
par un vrai parseur YAML, donc par Claude Code.

## Reproductibilité

La sortie JSON est triée et sans horodatage. La CI exécute les contrôles deux
fois par plateforme et compare les sorties, puis compare les sorties de
Linux, macOS et Windows entre elles.
