---
id: ANO-0026
title: "Tests du harnais encore dépendants de l'état réel du dépôt"
status: acceptee
date: 2026-12-24
owner_role: A16
decided_by: Jean-François
decision_date: 2026-12-24
severity: majeur
refs: [LOT-00X, LOT-00Y, ANO-0025]
---

# ANO-0026 — Tests du harnais encore dépendants de l'état réel du dépôt

## Constat

Après la correction d'ANO-0025, 49 autres tests échouent dans au moins un
événement prévisible : 46 par dépendance accidentelle, 3 en vérifiant un
contrat voulu. Dix autres tests sont exposés : 8 passeraient sans plus rien
prouver, 2 échoueraient si le champ `review` de LOT-00A changeait.

## Reproduction

Simulé sous Linux, sur `main` augmentée des PR nº 5 puis nº 2. Déposer sur une
branche de gouvernance, chacun dans une copie indépendante :

| Événement | `check.py` | Tests en échec |
|---|---|---|
| Mandat LOT-00B | 0 erreur | 1 |
| ARB 0009 proposé, accepté | 0 erreur | 8, 9 |
| LOT-00A `verifiee` ou `cloturee` | 0 erreur | 15 |

La liste nominative des 49 est en section 13 du rapport de livraison de LOT-00X.

Tests qui passeraient sans plus rien prouver, hors des 49 :

| Test | Événement |
|---|---|
| `LockTests.test_proposed_arbitration_does_not_authorize` | ARB 0009 déposé, ou LOT-00A amendé par un autre arbitrage |
| `LockTests.test_arbitration_accepted_by_agent_does_not_authorize` | idem |
| `LockTests.test_closed_arbitration_does_not_authorize` | idem |
| `LockTests.test_arbitration_for_another_record_does_not_authorize` | idem |
| `LockTests.test_two_authorizations_at_once_are_refused` | idem |
| `ReferenceTests.test_reserved_identifier_in_text_is_allowed` | dépôt de LOT-00B |
| `StatusTests.test_forward_transition_is_clean` | ADR 0009 déposée |
| `ReportTests.test_subsections_count_as_content` | champ `report` de LOT-00A modifié |

Tests en échec si le champ `review` de LOT-00A change :
`ReportTests.test_lot_without_review` et
`ReportTests.test_review_without_synthesis`.

## Attendu

Un événement de gouvernance valide ne rend pas la CI rouge.

## Analyse

Les tests partent d'une copie du dépôt réel et supposent des numéros libres,
ou un contenu précis de LOT-00A, d'ANO-0012 et de la feuille de route. Une
branche de gouvernance ne peut pas les corriger (SCO007).

Effet lié : la suite lit chaque fiche réelle par des processus git séparés. Sa
durée croît donc avec les registres. Le job Windows, limité à 600 secondes, a
dépassé cette limite sur la PR nº 2 (run 51524218652, 605 secondes, après
246 tests réussis), puis réussi en 383 secondes après une relance au même
commit. Constat A13-123, ouvert : le délai reste de 600 secondes, un
dépassement isolé se relance une fois à SHA inchangé.

## Correction

À réaliser dans LOT-00Y.

## Vérification

À faire dans LOT-00Y.
