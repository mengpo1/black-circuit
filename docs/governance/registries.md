# Registres

Un enregistrement est un fichier Markdown, un par entrée, nommé
`<ID>-<sujet>.md` et rangé dans le répertoire de son registre. Il commence par
un en-tête au format restreint décrit plus bas. Les modèles se trouvent dans
[templates/](templates/README.md).

| Préfixe | Registre | Répertoire | Format d'ID | Statuts autorisés | Acceptation | Protégé |
|---|---|---|---|---|---|---|
| ADR | Décisions architecturales | [docs/decisions](../decisions/README.md) | `ADR-NNNN` | tous | propriétaire | oui |
| MEC | Mécaniques de jeu | [docs/gameplay/mechanics](../gameplay/mechanics/README.md) | `MEC-NNNN` | tous | propriétaire | oui |
| ANO | Anomalies | [docs/anomalies](../anomalies/README.md) | `ANO-NNNN` | tous sauf `remplacee` | A01 ou propriétaire | non |
| ARB | Arbitrages | [docs/governance/arbitrages](arbitrages/README.md) | `ARB-NNNN` | `proposition`, `etude`, `acceptee`, `cloturee`, `reportee`, `abandonnee`, `remplacee` | propriétaire | oui |
| RSK | Risques | [docs/governance/risks](risks/README.md) | `RSK-NNNN` | sans `validee` ni `remplacee` | A01 ou propriétaire | non |
| LOT | Mandats | [docs/mandates](../mandates/README.md) | `LOT-NNX` | sans `etude` ni `remplacee` | propriétaire | oui |
| EXP | Expérimentations | [docs/research/experiments](../research/experiments/README.md) | `EXP-NNNN` | sans `validee` ni `remplacee` | A01 ou propriétaire | non |

**Adaptation du format LOT.** Le mandat annonce `LOT-XXXX` mais nomme ses lots
`LOT-00A` et `LOT-00B`. Le harnais suit l'usage réel : deux chiffres et une
lettre (`LOT-[0-9]{2}[A-Z]`). Ce choix est soumis à
[ARB-0001](arbitrages/ARB-0001-lot-id-format.md).

« Protégé » signifie que le contenu figé est verrouillé dès l'acceptation
(voir [lifecycle.md](lifecycle.md)). Les ANO, RSK et EXP évoluent au fil de
leur traitement et ne sont pas verrouillés ; leur historique est celui de git.

## En-tête

```yaml
---
id: ADR-0001
title: "Titre court"
status: proposition
date: 2026-12-15
owner_role: A14
refs: [LOT-00A]
---
```

Champs communs obligatoires : `id`, `title`, `status`, `date` (AAAA-MM-JJ),
`owner_role` (agent ou propriétaire responsable), `refs` (liste, peut être vide).

Champs selon le registre ou le statut :

| Champ | Quand | Contrôle |
|---|---|---|
| `decided_by`, `decision_date` | statut `acceptee` et suivants | STA003, STA004 |
| `verification` | `verifiee` et suivants | STA006 |
| `validated_by`, `validation_date` | `validee` et suivants (registres qui l'autorisent) | STA005 |
| `reason` | `reportee`, `abandonnee` | STA002 |
| `superseded_by` | `remplacee` | STA010 |
| `supersedes` | décision qui en remplace une autre (facultatif) | REF002 |
| `closed_date` | `cloturee` (facultatif) | — |
| `depends_on` | décisions qui s'appuient sur d'autres | STA007 |
| `authorizes` | ARB autorisant la modification d'une décision | LCK003 |
| `decision` | ARB accepté : réponse du propriétaire | TRC004 |
| `severity` | ANO : `bloquant`, `majeur`, `mineur`, `observation` | STA009 |
| `probability`, `impact` | RSK : `faible`, `moyen`, `eleve` | STA009 |
| `branch`, `scope_allowed`, `scope_forbidden`, `report`, `review` | LOT | SCO, RPT |

Format de l'en-tête : `cle: valeur`, `cle: "valeur citée"`, `cle: [a, b]` ou
une liste à tirets indentée de deux espaces. Une valeur contenant `: ` ou ` #`
doit être citée. Tout autre élément YAML est refusé, ce qui garde le fichier
lisible par un vrai parseur YAML comme par le harnais sans dépendance.

## Traçabilité

- Tout identifiant cité dans un document Markdown doit exister (REF001), sauf
  les identifiants réservés de `policy.json` (`LOT-00B`), qui peuvent être
  cités avant d'exister puis créés normalement dans leur registre.
- Les champs `refs`, `depends_on`, `authorizes`, `superseded_by` ne citent que
  des enregistrements existants (REF002).
- Une ADR ou MEC décidée cite un LOT ou un ARB (TRC001) ; une MEC décidée cite
  un ARB (TRC002) ; une ANO ou une EXP cite son lot (TRC003).
- Les identifiants sont uniques tous registres confondus (REG005) et ne sont
  jamais réutilisés, même après abandon.
- Les constats de relecture classés bloquants ou majeurs deviennent des ANO.
