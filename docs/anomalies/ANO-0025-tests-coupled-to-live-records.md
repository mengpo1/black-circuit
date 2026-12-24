---
id: ANO-0025
title: "Tests du harnais dépendants du statut réel des registres"
status: implementee
date: 2026-12-16
owner_role: A16
decided_by: A01
decision_date: 2026-12-24
severity: majeur
refs: [LOT-00A, LOT-00X, ARB-0002, ARB-0005, ARB-0007, ARB-0008]
---

# ANO-0025 — Tests du harnais dépendants du statut réel des registres

## Constat
L'inscription des décisions de LOT-00A (branche
`gouvernance-arbitrages-lot-00a`) fait échouer 5 des 246 tests du harnais,
alors que `check.py --base origin/main` ne relève aucune erreur. Ces tests
utilisent comme jeu d'essai les enregistrements réels du dépôt et supposent
qu'ils sont encore au statut `proposition` :

| Test | Hypothèse rompue |
|---|---|
| `LockTests.test_locking_a_proposal_is_refused` | ARB-0007 est une proposition |
| `RegistryTests.test_index_status_out_of_date` | l'index des ADR affiche `proposition` |
| `ScopeTests.test_governance_branch_accept_and_lock_is_clean` | ARB-0005 est une proposition |
| `StatusTests.test_decision_cannot_depend_on_proposal` | ADR-0001 est une proposition |
| `HookTests.test_record_guard_allows_proposals` | ADR-0001 est une proposition |

## Impact
Toute acceptation d'ADR-0001, ARB-0005 ou ARB-0007 rend la CI rouge. Avec la
protection de `main` (check `governance` obligatoire), le flux de
gouvernance (ARB-0008) ne peut donc pas enregistrer ces décisions. Le défaut
ne touche pas les contrôles eux-mêmes, seulement leurs tests.

## Correction proposée
Faire créer par chaque test son propre enregistrement au statut voulu (un
enregistrement fictif de numéro inutilisé, au statut `proposition`) au lieu de s'appuyer sur
le statut des enregistrements réels. La correction touche
`tools/governance/tests/`, hors du périmètre d'une branche de gouvernance
(SCO007) : elle demande un mandat correctif, à fusionner avant
l'inscription des décisions.

## Correction
Mandat LOT-00X, PR nº 5, correctif `99063eb`. Chacun des cinq tests crée ses
fiches fictives dans sa copie temporaire, vérifie que l'état de départ est
propre, puis ne change que la condition testée. Les assertions d'origine et les
contrôles sont inchangés. Un sixième test, qui supposait LOT-00A seul mandat du
dépôt, a été corrigé sous LOT-00A par la PR nº 4.

## Vérification
Suite complète de 246 tests : 5 échecs avant correction sur `main` et la
PR nº 2 réunies, 0 après. Relecture A13 favorable. Détail dans le
[rapport de livraison](../reports/LOT-00X-delivery-report.md) et la
[relecture](../reports/LOT-00X-independent-review.md).

D'autres tests dépendent encore de l'état réel du dépôt : voir la section 13 du
rapport. Ils ne font pas partie de cette anomalie.
