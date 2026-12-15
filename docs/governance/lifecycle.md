# Cycle de vie des enregistrements

Tous les registres partagent un vocabulaire de statuts unique. Chaque registre
n'en utilise qu'un sous-ensemble (voir [registries.md](registries.md)). Les
valeurs sont écrites sans accent pour rester stables entre systèmes.

## Statuts

| Statut | Sens | Qui le pose | Preuve exigée |
|---|---|---|---|
| `proposition` | Idée formulée, **sans valeur de décision** | Tout contributeur | — |
| `etude` | Analyse en cours (options, mesures, risques) | Agent responsable | — |
| `acceptee` | Décision acceptée | Propriétaire pour ADR, MEC, ARB, LOT ; directeur technique (A01) ou propriétaire pour ANO, RSK, EXP | `decided_by`, `decision_date` |
| `implementee` | Décision mise en œuvre | Agent producteur | — |
| `verifiee` | Vérification automatisée réussie | Agent producteur ou A11/A16 | `verification` (commande, run CI) |
| `validee` | Validation manuelle | Propriétaire uniquement | `validated_by`, `validation_date` |
| `cloturee` | Enregistrement clos | Propriétaire (LOT, ARB, ADR, MEC), responsable sinon | — |
| `reportee` | Mis en attente, reprise possible | Propriétaire ou responsable | `reason` |
| `abandonnee` | Abandonné définitivement | Propriétaire ou responsable | `reason` |
| `remplacee` | Remplacée par un autre enregistrement | Propriétaire | `superseded_by` |

## Transitions

```text
proposition → etude → acceptee → implementee → verifiee → validee → cloturee
      │          │        │                                        
      └──────────┴────────┴──→ reportee ──→ proposition | etude | abandonnee
                              abandonnee  (terminal)
            acceptee et suivants ──→ remplacee (terminal, via ARB)
```

Règles vérifiées par le contrôle `statuses` lorsque `--base` est fourni :

- pas de retour en arrière dans la chaîne principale (STA008) ;
- un statut terminal (`cloturee`, `abandonnee`, `remplacee`) ne change plus ;
- un enregistrement `reportee` ne reprend qu'en `proposition` ou `etude`, ou est abandonné ;
- un enregistrement décidé n'est jamais supprimé.

Les étapes peuvent être sautées vers l'avant (une ADR peut passer de
`proposition` à `acceptee`), mais chaque statut atteint exige sa preuve.

## Une proposition n'est jamais une décision

- `proposition` et `etude` n'autorisent aucune production qui en dépende.
- Une décision ne peut pas déclarer `depends_on` vers une proposition (STA007).
- Un statut décidé sans `decided_by` et `decision_date` est refusé (STA003).
- Pour ADR, MEC, ARB et LOT, `decided_by` doit être le propriétaire (STA004).

## Décisions acceptées et immuabilité

À partir de `acceptee`, le contenu figé d'un ADR, MEC, ARB ou LOT (corps du
document et champs d'en-tête hors champs de cycle de vie) est enregistré dans
[`tools/governance/accepted.lock.json`](../../tools/governance/accepted.lock.json)
sous forme d'empreinte SHA-256. Champs de cycle de vie modifiables :
`status`, `verification`, `validated_by`, `validation_date`, `closed_date`,
`superseded_by`, `reason`, `report`, `review`.

Pour modifier une décision acceptée :

1. ouvrir un arbitrage `ARB-XXXX` qui cite l'identifiant dans `authorizes` ;
2. le propriétaire l'accepte et le fusionne sur `main` ;
3. dans un lot ultérieur, modifier l'enregistrement puis exécuter
   `python3 tools/governance/check.py lock --authorize ARB-XXXX`.

Chaque arbitrage ne sert qu'**une fois** par enregistrement : il est consigné
dans l'entrée du verrou (`authorizations`) et refusé ensuite (LCK003). Seul un
ARB au statut `acceptee` autorise ; un ARB clos n'autorise plus rien.

Une entrée verrouillée le reste quel que soit le statut ultérieur, et même si
son registre cesse d'être protégé dans `policy.json`. Passer une décision
acceptée à `reportee`, `abandonnee` ou `remplacee` exige aussi un ARB accepté
sur `main` qui la cite dans `authorizes` (STA011). **Exception** : ce
changement de statut ne consomme pas l'ARB (seule une modification du
contenu figé le consomme) ; le même ARB peut donc autoriser à la fois une
modification et un report du même enregistrement.

Le plus souvent, il vaut mieux créer une nouvelle décision et passer
l'ancienne en `remplacee`.

## Qui écrit une acceptation

Le propriétaire accepte en fusionnant sur `main` une modification qui pose
`status: acceptee`, `decided_by`, `decision_date` (et `decision` pour un ARB).
Un agent peut préparer cette modification à sa demande explicite, sur une
**branche de gouvernance** `gouvernance-<sujet>` : seuls des enregistrements,
leurs index et de nouvelles entrées du verrou peuvent y changer (SCO007).
Ce flux est une proposition soumise à
[ARB-0008](arbitrages/ARB-0008-governance-flow.md). Le statut d'un lot doit
être `acceptee` ou `implementee` à la fois sur `main` et dans la PR de
production : un mandat ne s'accepte pas dans sa propre PR de production. La CI signale chaque décision d'une PR
(avertissements DEC001, DEC002) pour que le propriétaire la confirme avant
fusion. Le harnais ne peut pas prouver qui a écrit `decided_by` : voir
[ARB-0007](arbitrages/ARB-0007-verifiable-acceptance.md).

## Exception d'amorçage (LOT-00A)

La branche `main` ne contenait aucun mandat ni verrou au démarrage. Pour
LOT-00A seulement (`policy.json`, `scope.bootstrap_lots`) :

- l'en-tête du mandat et son acceptation ont été écrits par la session de
  production à partir du mandat du propriétaire, puis verrouillés ; leur
  confirmation est demandée par [ARB-0005](arbitrages/ARB-0005-lot-00a-header.md) ;
- le périmètre est lu dans la branche du lot et non sur `main` ;
- le harnais met en œuvre ADR-0001 à ADR-0003 alors qu'elles sont des
  propositions : c'est une implémentation provisoire, soumise à
  [ARB-0002](arbitrages/ARB-0002-accept-lot-00a-adrs.md). Si elles sont
  refusées, le harnais sera modifié en conséquence.

Pour tout lot suivant, le mandat est accepté et fusionné sur `main` avant la
production (SCO003).

**Extinction de l'exception** (LOT-00A-R1, R4). L'exception ne s'applique
que si la base ne contient **aucun** mandat. Elle s'éteint donc dès qu'un
mandat, LOT-00A compris, figure sur `main` :

- une fois LOT-00A fusionné, son périmètre est lu sur la base ; le modifier
  dans une branche ne rouvre rien (LCK002, SCO001), le supprimer non plus
  (LCK004, STA008, SCO001) ;
- un LOT-00A ajouté à une base qui contient déjà un autre mandat est
  refusé (SCO003) ;
- un LOT-00A clos (`cloturee`) ne peut plus servir à produire (SCO003), et
  une autre branche ne peut pas le reprendre (SCO005).

Après la fusion, la branche `lot-00a-production-harness` peut encore
produire sous LOT-00A tant que le mandat reste `acceptee` ou `implementee`
sur `main`. C'est le chemin normal d'un lot, pas l'exception ; il se ferme
à la clôture du lot.

Chaque cas a un test (`ScopeTests`, `tests/test_checks.py`). L'entrée
`bootstrap_lots` de `policy.json` pourra être retirée après la fusion de
LOT-00A, par un lot qui touche au harnais.
