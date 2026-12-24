---
id: LOT-00Y
title: "Isolation des tests du harnais vis-à-vis de l'état réel du dépôt"
status: acceptee
date: 2026-12-24
owner_role: propriétaire
decided_by: Jean-François
decision_date: 2026-12-24
refs: [LOT-00A, LOT-00X, ANO-0026]
branch: lot-00y-isolation-tests
scope_allowed:
  - tools/governance/tests/*
  - docs/reports/LOT-00Y-delivery-report.md
  - docs/reports/LOT-00Y-independent-review.md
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
# report: docs/reports/LOT-00Y-delivery-report.md
review: docs/reports/LOT-00Y-independent-review.md
---

# LOT-00Y — Isolation des tests du harnais vis-à-vis de l'état réel du dépôt

Projet validé par le propriétaire le 2026-12-24, avec les recommandations Y-01 à
Y-12 de la direction de projet. L'en-tête a été préparé par l'agent ; le propriétaire le confirme en
fusionnant cette inscription. Ce mandat ne vaut pas autorisation de fusion du
correctif.

**Convention.** Un identifiant fictif ou futur est écrit sans tiret
(« ARB 0009 ») : REF001 refuse un identifiant absent des registres.

## Objet

Traiter les dépendances accidentelles des tests du harnais à l'état réel du
dépôt, décrites par ANO-0026 et par la section 13 du rapport de LOT-00X. Elles
rendront la CI rouge lors d'événements de gouvernance normaux, sur des branches
qui n'ont pas le droit de corriger les tests (SCO007).

## Périmètre

- Production limitée à `tools/governance/tests/*` et aux deux rapports.
- Rapport de livraison prévu : `docs/reports/LOT-00Y-delivery-report.md`.
- Relecture prévue : `docs/reports/LOT-00Y-independent-review.md`.
- Au dépôt du mandat, le champ `review` est déclaré et le chemin `report` est
  écrit en commentaire : REF003 refuse un rapport qui n'existe pas encore. Une
  branche de gouvernance active `report` après la fusion du correctif. Ces deux
  champs de cycle de vie ne sont pas figés par le verrou.

59 tests examinés, 57 à traiter, 2 inchangés. À traiter :

1. les 46 dépendances accidentelles parmi les 49 tests signalés ;
2. `RealRepositoryTests.test_repository_is_clean_against_itself_as_base` : test
   gardé sur le dépôt réel, avec une branche valide passée au contrôle, sans
   neutraliser la vérification ;
3. les 8 autres tests qui passeraient sans plus rien prouver et les 2 tests
   sensibles au champ `review` de LOT-00A, nommés dans ANO-0026.

`ScopeTests.test_forbidden_game_code` et
`ScopeTests.test_game_files_are_forbidden_on_any_branch` vérifient un contrat
voulu : ils restent inchangés, sur la politique réelle.

## Équipe

| Agent | Mission | Modèle et effort | Part prévue |
|---|---|---|---|
| A01 | Coordination | Opus, High | 10 % |
| A14 | Architecture et isolation des tests | Opus, High | 20 % |
| A16 | Correction des tests | Sonnet, High | 50 % |
| A13 | Relecture indépendante, lecture seule | Opus, Max | 20 % |

## Principes

- Une solution simple et mutualisée dans `tests/helpers.py`. Solution
  retenue : un registre fictif cohérent dans la copie temporaire du test, à la
  place des fiches réelles.
- Vérifier que l'état de départ est propre avant de muter la donnée testée.
- Conserver sur le dépôt réel les tests d'intégration qui vérifient un contrat
  voulu, et en donner la liste nominative.
- Pour une règle d'interdiction, vérifier le refus sur une donnée interdite par
  la politique testée.
- Justifier chaque cas écarté.

## Interdictions

- Dans la PR corrective, aucune modification des contrôles de production, de la
  politique, du verrou, de la CI, des hooks ou des registres réels.
- Aucune modification des protections GitHub.
- Aucune assertion affaiblie, aucun test ignoré, désactivé ou supprimé.
- Aucune nouvelle fonctionnalité du harnais.
- Aucune fusion par un agent. Aucun démarrage de LOT-00B.

## Ordre

1. Mandat accepté par le propriétaire et fusionné sur `main`, audit vert.
2. Production sur `lot-00y-isolation-tests`, depuis `main` à jour.
3. Rejeu des scénarios, relecture A13, PR en brouillon, CI verte.
4. Contre-expertise, puis fusion autorisée par le propriétaire et audit.
5. Branche de gouvernance : champ `report`, deux rapports vérifiés, statut
   `implementee`, suivi d'ANO-0026. Ce statut n'est pas la clôture définitive.
6. Ensuite seulement : clôture de LOT-00A, puis dépôt de LOT-00B, réservé à
   l'étude comparative des trois jeux. ARB 0009 reste réservé au prochain
   arbitrage réel.

## Critères de réception

1. Tableau avant/après des scénarios, sur la base réelle du lot, avec les SHA :
   dépôt de LOT-00B, ARB 0009 proposé et accepté, LOT-00A vérifié, clos,
   amendé, LOT 01A, ANO-0012, ADR 0007, ADR 0009, champs `report` et `review` de
   LOT-00A, politique des fichiers de jeu, feuille de route. Aucun échec après
   correction, sauf les deux tests de contrat voulu si la politique est ouverte.
2. Pour chaque famille, un cas positif et un cas négatif. Chaque test négatif
   corrigé échoue si sa condition fautive est retirée, assertion inchangée.
3. Pour les huit faux succès possibles, mutations et preuves de détection
   fournies : le test détecte un contrôle volontairement abîmé après l'événement
   concerné. Ces mutations restent dans des copies jetables.
4. Au moins 246 tests exécutés, aucun nouveau test ignoré, noms conservés.
5. Différentiel limité au périmètre ; `check.py` sans erreur.
6. Performance comparée sur deux exécutions normales, à base et nombre de fiches
   identiques : versions, commandes, nombre de processus git, durée du job
   Windows et marge sur 600 secondes. Le nombre de processus git diminue.
7. Transition vers `implementee` simulée avant la fusion du correctif, avec les
   deux rapports complets et le champ `report` actif : `check.py` sans erreur.
8. Sept jobs verts. Relecture A13 sans constat bloquant ni majeur ouvert.

## Durée du job Windows

Le délai reste de 600 secondes et le constat A13-123 reste ouvert. En cas de
dépassement isolé, relever l'étape atteinte et relancer une fois, à SHA
inchangé. En cas de répétition, transmettre les journaux et une proposition
distincte. Aucun changement de CI dans ce lot.
