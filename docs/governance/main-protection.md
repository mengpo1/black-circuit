# Protection de `main` : état réel, réglages et vérification

Réponse à la réserve R1 de la contre-expertise de LOT-00A et mise en œuvre
d'[ARB-0003](arbitrages/ARB-0003-main-branch-protection.md), dont le propriétaire a
validé les options 1 puis 2 (voir le [rapport LOT-00A-R1](../reports/LOT-00A-R1-delivery-report.md)).
**Ces réglages relèvent du seul propriétaire du dépôt.** Ce document les
décrit sans les appliquer.

**Limite constatée (A13-85).** Les agents travaillent aujourd'hui avec
l'identité du propriétaire. Cette identité a les droits d'administration :
la commande `gh api repos/mengpo1/black-circuit --jq .permissions` renvoie
`admin: true` depuis une session d'agent. Un agent *peut* donc
techniquement créer, désactiver ou supprimer un ruleset, et une liste de
contournement vide ne l'en empêche pas. Seules l'interdiction des règles
(R12, ARB-0003) et le hook `guard_bash` s'y opposent. Ce hook refuse
désormais les écritures par `gh api` sur `rulesets` ou
`branches/*/protection` (toute méthode autre que GET, explicite, même en
minuscules ou dans un groupe d'options courtes comme `-iX DELETE`, ou
déduite d'un corps), ainsi que les mutations GraphQL `…RepositoryRuleset` et
`…BranchProtectionRule`. Il reste contournable (variables, scripts,
interface web) et ne couvre pas un changement de branche par défaut. La garantie réelle ne
viendra que de la séparation des identités (option 2).

## Pourquoi

Une PR peut modifier ses propres contrôles (`tools/governance/`, le
workflow). Le harnais le signale (HAR001), mais rien ne l'empêche
techniquement. Sans protection de `main`, un push direct ou une fusion avec la
CI en échec reste possible, et les garanties du verrou et des statuts
(ADR-0003) ne tiennent que par discipline.

## État constaté

Lecture seule par l'API GitHub, le 2026-12-15 :

| Élément | Commande | Résultat |
|---|---|---|
| Protection classique de `main` | `gh api repos/mengpo1/black-circuit/branches/main --jq .protected` | `false` |
| Rulesets du dépôt | `gh api repos/mengpo1/black-circuit/rulesets` | `[]` (aucun) |
| Fusion automatique | `gh api repos/mengpo1/black-circuit --jq .allow_auto_merge` | `false` |
| Visibilité | `gh api repos/mengpo1/black-circuit --jq .visibility` | `public` |

**Aucune protection n'est active.** Seuls jouent la CI, qui signale sans
bloquer, et les hooks locaux de Claude Code, qui sont des garde-fous
contournables.

## Réglages à appliquer par le propriétaire (option 1)

Dans *Settings → Rules → Rulesets → New branch ruleset* :

| Réglage | Valeur |
|---|---|
| Nom | `protection-main` |
| Enforcement status | **Active** |
| Bypass list | **vide**, aucun contournement, administrateur compris |
| Target branches | *Include by pattern* : `main` (nommée explicitement : la protection ne doit pas suivre un changement de branche par défaut, A13-101) |
| Restrict deletions | coché |
| Block force pushes | coché |
| Require a pull request before merging | coché ; *Required approvals* : **0** |
| Require status checks to pass | coché ; *Require branches to be up to date before merging* : coché |
| Status check requis | **`governance`** (source : GitHub Actions) |

**Approbation obligatoire différée.** Elle reste à 0 tant que les identités
ne sont pas séparées (option 2). Aujourd'hui, les agents poussent avec le
compte du propriétaire, qui ne peut pas approuver sa propre PR : une
approbation obligatoire bloquerait toute fusion.

**Fusion automatique.** Laisser *Allow auto-merge* désactivé dans
*Settings → General*.

**Sécurité du code.** Dans *Settings → Code security*, activer
*Secret scanning*, *Push protection* et *Private vulnerability reporting*,
que `SECURITY.md` annonce.

**Source du check.** `integration_id: 15368` est l'application GitHub
Actions. Sans cette source, n'importe quelle identité ayant le droit
d'écriture pourrait publier un statut `governance` réussi par l'API
Statuses et satisfaire le check sans CI (A13-89). Dans l'interface,
choisir « GitHub Actions » comme source du check.

Le check `governance` est le job d'agrégation du workflow. Il échoue si un
job du workflow est en échec, annulé ou ignoré. Le rendre obligatoire suffit :
il n'est pas utile de lister chaque job de la matrice.

Équivalent par l'API, à lancer par le propriétaire avec ses droits (pour
mémoire, non exécuté) :

```sh
gh api -X POST repos/mengpo1/black-circuit/rulesets --input - <<'JSON'
{
  "name": "protection-main",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false}},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "governance", "integration_id": 15368}]}}
  ]
}
JSON
```

## Vérification après application

| Vérification | Commande | Attendu |
|---|---|---|
| Ruleset actif | `gh api repos/mengpo1/black-circuit/rulesets --jq '.[] \| {name, enforcement}'` | `protection-main`, `active` |
| Règles effectives sur `main` | `gh api repos/mengpo1/black-circuit/rules/branches/main --jq '[.[].type] \| sort'` | `deletion`, `non_fast_forward`, `pull_request`, `required_status_checks` |
| Aucun contournement | `gh api repos/mengpo1/black-circuit/rulesets/<id> --jq .bypass_actors` | `[]` |
| Check requis | `gh api repos/mengpo1/black-circuit/rulesets/<id> --jq '.rules[] \| select(.type=="required_status_checks") \| .parameters'` | `governance`, `integration_id: 15368` (GitHub Actions), `strict: true` |
| Fusion automatique | `gh api repos/mengpo1/black-circuit --jq .allow_auto_merge` | `false` |

Essais pratiques :

1. Un `git push origin main` direct doit être refusé par GitHub.
2. Une PR dont la CI échoue ne doit pas être fusionnable.

À refaire après tout changement des réglages, puis à consigner dans le rapport
du lot.

## Identité partagée et séparation (option 2)

**Limite actuelle.** Les agents travaillent avec les accès du propriétaire,
droits d'administration compris (voir plus haut).
GitHub attribue leurs commits, PR et commentaires à son compte. Il est donc
impossible de distinguer une action d'agent d'une action du propriétaire, de
lui faire approuver une PR d'agent, ou de prouver que « seul le propriétaire
fusionne » (R12, ARB-0007).

**Préparation de la séparation**, à décider et à réaliser par le
propriétaire :

1. Créer une identité dédiée aux agents : un compte machine, ou une
   application GitHub installée sur le seul dépôt.
2. Lui donner le droit d'écrire sur les branches, sans droit
   d'administration (rôle *Write*, pas *Maintain* ni *Admin*) et sans
   contournement du ruleset.
3. Faire pousser les agents avec cette identité ; le propriétaire garde la
   sienne pour approuver et fusionner.
4. Passer alors *Required approvals* à 1, avec *Require review from Code
   Owners*, en s'appuyant sur `.github/CODEOWNERS`.
5. Consigner la mise en place dans un ARB ou un rapport de lot, puis
   réexaminer ARB-0007 (preuve vérifiable de l'acceptation).

## Branches de lot (proposition)

Le ruleset ci-dessus ne protège que `main`. Les branches de lot partagées,
comme celle de la PR n° 1, restent exposées au push forcé et à la
suppression. Aujourd'hui, seul `guard_bash` les protège. Un second ruleset
sur `lot-*` et `gouvernance-*`, avec *Block force pushes* et *Restrict
deletions*, couvrirait ce cas côté serveur. C'est une proposition, à
arbitrer par le propriétaire.

## Ce que la protection ne couvre pas

- Le contenu d'une PR qui modifie ses propres contrôles. HAR001 le signale ;
  seule la revue du propriétaire l'arbitre.
- Les actions faites avec le compte du propriétaire, tant que l'option 2
  n'est pas en place.
- L'audit après fusion (`--audit`, événement `push`) constate après coup. Il
  n'empêche rien ; c'est la protection de `main` qui empêche.
- Un push dont le commit de tête contient un marqueur de saut (`[skip ci]`,
  `[ci skip]`, `[no ci]`, `[skip actions]`, `[actions skip]` ou le trailer
  `skip-checks: true`) ne lance aucun run, donc aucun audit. De même, un run
  de push annulé à la main ou interrompu par l'infrastructure n'est pas
  rattrapé par le push suivant, qui audite depuis son propre commit
  précédent : il faut le relancer. Le changement entre alors dans la base du push
  suivant sans avoir été audité (A13-84). Avec la protection de `main`, tout
  changement passe d'abord par une PR, dont le check `governance` est
  obligatoire : c'est elle qui couvre ce cas.
