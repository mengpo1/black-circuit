# Cycle de vie des enregistrements

Tous les registres partagent un vocabulaire de statuts unique. Chaque registre
n'en utilise qu'un sous-ensemble (voir [registries.md](registries.md)). Les
valeurs sont écrites sans accent pour rester stables entre systèmes.

## Statuts

| Statut | Sens | Qui le pose | Preuve exigée |
|---|---|---|---|
| `proposition` | Idée formulée, **sans valeur de décision** | Tout contributeur | — |
| `etude` | Analyse en cours (options, mesures, risques) | Agent responsable | — |
| `acceptee` | Décision acceptée | Propriétaire pour ADR, MEC, ARB, LOT ; responsable désigné pour ANO, RSK, EXP | `decided_by`, `decision_date` |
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
`superseded_by`, `reason`, `report`.

Pour modifier une décision acceptée :

1. ouvrir un arbitrage `ARB-XXXX` qui cite l'identifiant dans `authorizes` ;
2. le propriétaire l'accepte et le fusionne sur `main` ;
3. dans un lot ultérieur, modifier l'enregistrement puis exécuter
   `python3 tools/governance/check.py lock --authorize ARB-XXXX`.

Le plus souvent, il vaut mieux créer une nouvelle décision et passer
l'ancienne en `remplacee`.
