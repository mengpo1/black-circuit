---
id: LOT-00A
title: "Gouvernance et harnais de production"
status: implementee
date: 2026-12-15
owner_role: propriétaire
decided_by: Jean-François
decision_date: 2026-12-15
refs: []
branch: lot-00a-production-harness
scope_allowed:
  - AGENTS.md
  - CLAUDE.md
  - README.md
  - CONTRIBUTING.md
  - CHANGELOG.md
  - SECURITY.md
  - .gitattributes
  - .gitignore
  - .editorconfig
  - docs/*
  - .claude/*
  - .github/*
  - tools/governance/*
scope_forbidden:
  - src/*
  - game/*
  - godot/*
  - assets/*
  - tools/simulation/*
report: docs/reports/LOT-00A-delivery-report.md
review: docs/reports/LOT-00A-independent-review.md
---

# LOT-00A — Gouvernance et harnais de production

Mandat émis par le propriétaire le 2026-12-15, reproduit ci-dessous sans
modification. L'en-tête ci-dessus en est la traduction exploitable par le
harnais (branche, périmètre, rapport). Le périmètre `scope_allowed` /
`scope_forbidden` est une interprétation des sections 3, 6 et 10 du mandat par
le producteur ; il est figé avec le mandat et ne peut changer que par arbitrage.

```text
# BLACK CIRCUIT — LOT-00A
## Gouvernance et harnais de production

Dépôt : https://github.com/mengpo1/black-circuit
Branche principale : main
Branche de travail : lot-00a-production-harness
Statut : mandat initial

## 1. Objet du projet

Développer un jeu original de course automobile arcade
en vue de dessus, inspiré des mécaniques de trois références :

- Super Cars II (Amiga / Atari ST)
- Nitro (Amiga / Atari ST)
- Death Rally (DOS, 1996)

Le projet disposera de sa propre identité artistique,
de ses propres circuits, véhicules et personnages.

Orientations techniques retenues :

- Godot 4 avec C#
- Simulation indépendante du rendu
- Architecture modulaire
- Déterminisme vérifiable
- Tests automatisés
- Linux, macOS et Windows

## 2. Gouvernance

Propriétaire du projet :
- Jean-François
- Direction créative
- Arbitrages fonctionnels
- Validation manuelle

ChatGPT :
- Direction de projet
- Rédaction des mandats
- Contre-expertise
- Supervision des contributions

Claude Code :
- Direction technique
- Études
- Production
- Tests
- Documentation
- Relecture indépendante

## 3. Mission

Construire le harnais de production du projet.

Aucun développement du jeu, du moteur physique
ou du client Godot dans ce lot.

## 4. Équipe permanente

Créer les 16 profils spécialisés sous .claude/agents/.

ID  Rôle                         Modèle   Effort
A01 Directeur technique          Opus     Max
A02 Game designer                Opus     High
A03 Physique automobile          Opus     Max
A04 Intelligence artificielle    Opus     Max
A05 Gameplay                     Sonnet   High
A06 Rendu graphique              Opus     High
A07 Conception des circuits      Sonnet   High
A08 Économie et carrière         Sonnet   High
A09 Interface et ergonomie       Sonnet   Medium
A10 Audio                        Sonnet   Medium
A11 Qualité et tests             Sonnet   High
A12 Documentation et CI          Haiku    Medium
A13 Relecture indépendante       Opus     Max
A14 Architecture du harnais      Opus     Max
A15 Simulation et télémétrie     Opus     High
A16 Automatisation et régression Sonnet   High

Utiliser les alias compatibles avec l'installation réelle.
Vérifier la disponibilité des modèles et niveaux d'effort.
Documenter toute adaptation nécessaire.

Chaque profil doit définir :

- Sa mission
- Son périmètre
- Ses permissions
- Ses responsabilités
- Ses interdictions
- Ses interactions avec les autres agents
- Ses livrables
- Ses critères de validation
- Ses conditions d'escalade

## 5. Équipe active du LOT-00A

A01 — Coordination et architecture : 25 %
A14 — Conception du harnais : 35 %
A16 — Automatisation et contrôles : 20 %
A12 — Documentation : 10 %
A13 — Relecture indépendante : 10 %

Maximum de cinq agents actifs simultanément.
Mobilisation des autres profils uniquement si nécessaire.

## 6. Structure documentaire

Créer au minimum :

AGENTS.md
CLAUDE.md
README.md
CONTRIBUTING.md
CHANGELOG.md

docs/
  architecture/
  governance/
  gameplay/
  research/
  decisions/
  mandates/
  reports/
  anomalies/
  testing/
  roadmap/

.claude/
  agents/
  hooks/

.github/
  workflows/

tools/
  governance/

Ne pas créer de répertoires techniques de jeu
sans besoin identifié.

## 7. Registres obligatoires

Mettre en place les registres suivants :

- Décisions architecturales : ADR-XXXX
- Mécaniques de jeu : MEC-XXXX
- Anomalies : ANO-XXXX
- Arbitrages : ARB-XXXX
- Risques : RSK-XXXX
- Mandats : LOT-XXXX
- Expérimentations : EXP-XXXX

Chaque registre devra disposer d'un format documenté,
d'un cycle de vie et de règles de traçabilité.

Distinguer explicitement :

- Proposition
- Étude
- Décision acceptée
- Implémentation
- Vérification automatisée
- Validation manuelle
- Clôture
- Report
- Abandon

Une proposition ne constitue jamais une décision validée.

## 8. Harnais de production

Mettre en place des contrôles automatisés portant sur :

- Validité des profils d'agents
- Cohérence des instructions
- Présence des documents obligatoires
- Unicité des identifiants
- Validité des références croisées
- Cohérence des statuts
- Respect du périmètre des mandats
- Traçabilité des décisions
- Détection des modifications de décisions acceptées
- Présence des rapports de production
- Absence de secrets dans les livrables

Documenter les limites de chaque contrôle.

Les contrôles critiques doivent pouvoir être exécutés
indépendamment de Claude Code.

## 9. Intégration continue

Créer une CI GitHub Actions adaptée au périmètre actuel.

Prévoir :

- Validation documentaire
- Validation des configurations
- Exécution des contrôles de gouvernance
- Tests positifs et négatifs du harnais
- Vérification de la reproductibilité des contrôles

Ne pas installer Godot dans la CI à ce stade.

Limiter les permissions des workflows au strict nécessaire.

## 10. Harnais de simulation futur

Rédiger une première note de cadrage couvrant :

H01 — Déterminisme
H02 — Laboratoire de physique
H03 — Conduite comparative
H04 — Intelligence artificielle
H05 — Validation des circuits
H06 — Simulation économique
H07 — Replays et reproduction
H08 — Validation graphique
H09 — Robustesse

Cette note reste une proposition soumise à arbitrage.

Aucune implémentation dans ce lot.

## 11. Règles de production

- Une branche par lot.
- Une PR par lot sauf justification.
- PR en brouillon à la livraison initiale.
- Aucun élargissement silencieux du mandat.
- Aucun arbitrage fonctionnel implicite.
- Aucun changement de décision acceptée sans autorisation.
- Aucun test supprimé pour masquer une anomalie.
- Aucune affirmation de réussite sans preuve.
- Toute hypothèse doit être signalée.
- Toute limitation doit être documentée.
- Aucun secret dans le dépôt public.
- Aucune fusion automatique.
- Aucune publication de ressources propriétaires.
- Pas de surarchitecture sans besoin démontré.

## 12. Relecture indépendante

A13 intervient après la production.

Il travaille en lecture seule.

Il vérifie :

- Conformité au mandat
- Cohérence de la gouvernance
- Pertinence des contrôles
- Contournements possibles du harnais
- Qualité des tests négatifs
- Contradictions documentaires
- Complexité injustifiée
- Maintenabilité
- Risques liés au caractère public du dépôt

Classer les constats selon quatre niveaux :

- Bloquant
- Majeur
- Mineur
- Observation

Les producteurs corrigent les anomalies.
Le relecteur vérifie les corrections indépendamment.

## 13. Initialisation Git

Le dépôt étant initialement vide, autorisation
de créer un commit minimal d'amorçage sur main
si nécessaire pour permettre la création de la PR.

Tout le travail du LOT-00A doit ensuite être réalisé
sur la branche dédiée.

## 14. Rapport de livraison

Fournir :

- URL de la PR
- Branche
- SHA du dernier commit
- Liste des agents réellement mobilisés
- Modèles et niveaux d'effort réellement utilisés
- Répartition du travail
- Inventaire des fichiers
- Contrôles implémentés
- Résultats réels des tests
- Résultats réels de la CI
- Rapport de relecture indépendante
- Corrections apportées
- Limites résiduelles
- Arbitrages nécessaires
- Recommandations pour LOT-00B

## 15. Conditions de clôture

- Harnais opérationnel et documenté
- Seize profils disponibles
- Tests du harnais exécutés
- CI verte
- Relecture indépendante réalisée
- Aucun constat bloquant ouvert
- Rapport de livraison complet
- PR en brouillon

Ne pas fusionner.
Ne pas commencer LOT-00B.
Attendre la contre-expertise de ChatGPT.

FIN DU MANDAT
```
