---
id: LOT-00X
title: "Tests du harnais indépendants du statut réel des registres"
status: implementee
date: 2026-12-21
owner_role: propriétaire
decided_by: Jean-François
decision_date: 2026-12-21
refs: [LOT-00A]
branch: lot-00x-tests-registres
scope_allowed:
  - tools/governance/tests/*
  - docs/reports/LOT-00X-delivery-report.md
  - docs/reports/LOT-00X-independent-review.md
scope_forbidden:
  - tools/governance/bcgov/*
  - tools/governance/check.py
  - tools/governance/yaml_crosscheck.py
  - tools/governance/policy.json
  - tools/governance/accepted.lock.json
  - .github/*
  - .claude/*
  - docs/anomalies/*
  - docs/decisions/*
  - docs/gameplay/*
  - docs/governance/*
  - docs/mandates/*
report: docs/reports/LOT-00X-delivery-report.md
review: docs/reports/LOT-00X-independent-review.md
---

# LOT-00X — Tests du harnais indépendants du statut réel des registres

Mandat correctif validé par le propriétaire le 2026-12-21. Les deux textes
reçus sont reproduits ci-dessous. L'en-tête en est la traduction exploitable
par le harnais ; il a été préparé par l'agent et le propriétaire le confirme en
fusionnant cette inscription.

**Seule adaptation du texte.** L'anomalie est écrite « ANO 0025 », sans tiret,
aux endroits où les textes d'origine portent le tiret. Sa fiche n'existe que
dans la PR nº 2, et le contrôle REF001 refuse la citation d'un identifiant
absent des registres de `main`.

## Message du propriétaire

```text
BLACK CIRCUIT — CORRECTION ANO 0025

Je valide les conclusions de la contre-expertise
de ChatGPT et le mandat correctif joint.

Identifiant proposé : LOT-00X, sous réserve
de disponibilité.

Objectif : supprimer la dépendance des tests
aux statuts réels des registres du projet.

Équipe mobilisée :

A01 — Coordination technique
Opus / Max / 15 %

A16 — Correction et automatisation des tests
Sonnet / High / 55 %

A14 — Architecture du harnais
Opus / High / 15 %

A13 — Relecture indépendante
Opus / Max / 15 %

Instructions :

1. Préparer l'inscription du mandat correctif
   selon le flux de gouvernance existant.

2. Après intégration du mandat, créer une branche
   corrective indépendante depuis main.

3. Corriger les cinq tests concernés en utilisant
   des données fictives isolées et reproductibles.

4. Rechercher les autres dépendances analogues
   dans la suite de tests et les signaler.

5. Conserver intégralement les exigences des
   assertions et les contrôles de production.

6. Vérifier la suite complète sur main puis sur
   une intégration temporaire avec la PR nº 2.

7. Effectuer une relecture indépendante ciblée.

8. Livrer le correctif dans une PR en brouillon
   avec CI verte et rapport de production.

Interdictions :

- Aucun affaiblissement des contrôles.
- Aucune désactivation de test.
- Aucune modification des protections GitHub.
- Aucune modification des arbitrages validés.
- Aucune extension injustifiée du harnais.
- Aucune fusion sans autorisation.
- Aucun démarrage de LOT-00B.

Après livraison, transmettre le compte rendu
à ChatGPT pour contre-expertise.

Fin du mandat.
```

## Mandat correctif joint

```text
# Black Circuit — Projet de mandat correctif ANO 0025

À soumettre au propriétaire. Identifiant proposé LOT-00X, sous réserve de disponibilité. LOT-00B reste réservé à l’étude comparative. Ce document ne vaut ni acceptation du mandat ni autorisation de fusion.

## Objet

La PR nº 2, branche gouvernance-arbitrages-lot-00a à ef38c97, passe huit ARB et trois ADR au statut accepté. Le run 49802713421 échoue sur les quatre configurations de tests. Cinq tests supposent un état provisoire des registres. Rendre leurs préconditions indépendantes des décisions réelles.

## Ordre et périmètre

1. A01 prépare depuis main une PR de gouvernance distincte pour inscrire le mandat, son index et le verrou selon les règles applicables. Vérifier la disponibilité de LOT-00X. Mentionner ANO 0025 dans le texte sans référence structurée tant que la fiche existe seulement dans la PR nº 2. Réserver au propriétaire la confirmation de la décision. Attendre l’intégration du mandat avant production.
2. A16 intervient depuis main actualisée sur lot-00x-tests-registres. Périmètre autorisé à inscrire dans le mandat : tools/governance/tests/* et les deux rapports docs/reports/LOT-00X-delivery-report.md et docs/reports/LOT-00X-independent-review.md. Aucun changement de production, de CI, de hooks, de registres réels, de politique ou de protection de branche.
3. Dans un dépôt temporaire isolé, créer les fiches fictives nécessaires avec identifiants libres, index et verrou cohérents. Pour les contrôles différentiels, enregistrer une base valide avant la mutation. Ne modifier ensuite que la condition testée.
4. A13 relit uniquement le correctif et les preuves, en lecture seule. Livrer une PR brouillon. Aucune fusion automatique.

## Cas à conserver

- LockTests.test_locking_a_proposal_is_refused — verrouillage d’une proposition refusé.
- RegistryTests.test_index_status_out_of_date — divergence volontaire entre index et fiche détectée.
- ScopeTests.test_governance_branch_accept_and_lock_is_clean — acceptation et verrouillage autorisés sur branche de gouvernance.
- StatusTests.test_decision_cannot_depend_on_proposal — dépendance non autorisée détectée.
- HookTests.test_record_guard_allows_proposals — modification permise d’une proposition.

Conserver les assertions spécifiques et la couverture. Aucun test ignoré ou neutralisé. Examiner les autres hypothèses de statut analogues et signaler les découvertes hors périmètre.

## Réception

Reproduire les cinq échecs avant correction. Exécuter ensuite la suite complète sur la base de production puis sur une intégration temporaire avec la PR nº 2. Rapporter les SHA et les résultats des deux essais, les codes de contrôle attendus et les limites. Vérifier que chaque test négatif échoue encore si sa condition fautive est retirée sans adapter son assertion. CI verte et revue A13 attendues.

Après fusion autorisée du correctif et audit de main, actualiser la PR nº 2, conserver les huit décisions et les trois ADR, actualiser le suivi d’ANO 0025 et vérifier les sept jobs. Soumettre la PR nº 2 à la décision du propriétaire. Ne pas démarrer LOT-00B.
```
