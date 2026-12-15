# Contre-expertise de LOT-00A (ChatGPT, direction de projet)

Texte reçu du propriétaire le 2026-12-15 et versé tel quel comme mandat
correctif de LOT-00A-R1. Les orientations sur les arbitrages ont été validées
par le propriétaire (voir le rapport LOT-00A-R1) ; leur enregistrement dans
les fiches ARB reste à faire selon le flux de gouvernance.

```text
# Black Circuit — Contre-expertise LOT-00A

ChatGPT • Direction de projet • 15 décembre 2026  
[PR nº 1](https://github.com/mengpo1/black-circuit/pull/1) • branche `lot-00a-production-harness` • commit `20882672f35f2c8e119b69d2a3035c007006e6b3`

**Avis favorable avec réserves. Corrections complémentaires demandées avant clôture.**

Ce compte rendu est destiné à Claude Code. Les recommandations restent soumises à la validation du propriétaire. Ne pas les enregistrer comme décisions acceptées sans son accord. Ne pas fusionner, ne pas démarrer LOT-00B et ne pas modifier les paramètres administratifs de GitHub sans autorisation explicite.

## 1. Bilan

La structuration documentaire, les seize profils, la séparation des responsabilités, les registres et leur verrouillage, l'indépendance du harnais vis-à-vis de Claude Code, les tests positifs et négatifs, la CI multiplateforme et la relecture indépendante répondent globalement au mandat. Les limitations et écarts ont été documentés.

La contre-expertise porte sur le rapport, le différentiel et les résultats GitHub Actions. Les sept jobs du run 49541317660 ont réussi. Les 219 tests rapportés par le producteur n'ont pas été reproduits localement lors de la contre-expertise en raison d'une erreur de certificat au clonage.

## 2. Réserves à traiter dans LOT-00A-R1 après validation

### R1 — Protection de main · Majeure

Une contribution peut modifier ses propres contrôles. Documenter les protections réellement actives, les réglages recommandés et la procédure de vérification. Expliquer les limites de l'identité GitHub partagée et préparer la séparation des identités.

Recommandations pour main à appliquer par le propriétaire ou sur autorisation explicite :

- PR obligatoire, contrôle governance obligatoire et branche à jour avant fusion.
- Interdire le push forcé, la suppression de main et le contournement administrateur.
- Maintenir la fusion automatique désactivée.
- Différer l'approbation GitHub obligatoire jusqu'à la séparation effective des identités.

### R2 — Proportionnalité du harnais · Majeure

Le rapport annonce environ 3 900 lignes de Python, tests compris, dont près de 600 pour guard_bash. Les huit passages de relecture ont mis en évidence les limites de l'analyse textuelle des commandes.

Quantifier séparément le code de production, les tests et les hooks. Identifier les contrôles redondants avec GitHub et les parties simplifiables. Proposer une réduction de guard_bash après activation des protections. Conserver les tests de non-régression pertinents. Documenter les limites du hook. Aucune réécriture générale demandée. Justifier toute extension par un besoin concret documenté.

### R3 — Contrôles différentiels sur main · Majeure

Risque à reproduire avant de conclure. Après un push sur main, la commande suivante peut comparer le commit à lui-même.

```bash
python tools/governance/check.py --base origin/main
```

1. Reproduire expérimentalement le comportement et présenter les résultats avant correction.
2. Distinguer pull_request, push et workflow_dispatch. Définir une base pertinente pour chaque événement.
3. Pour push, examiner github.event.before. Traiter le premier push, le SHA nul, l'historique indisponible, la fusion de plusieurs commits et la référence inaccessible.
4. Corriger les anomalies démontrées. Ajouter des tests de non-régression sur les modifications des décisions verrouillées et du harnais. Comparer les résultats avant et après.

### R4 — Exception d'amorçage · Mineure

Vérifier que l'exception s'éteint dès que le mandat figure sur main. Tester la réutilisation de LOT-00A, celle du nom de branche et la modification du mandat existant. Documenter les conditions d'extinction en privilégiant une solution simple.

### R5 — Mobilisation effective des agents · Mineure

L'écart lié à la session Opus unique pour A01, A14, A16 et A12 est acceptable pour l'amorçage sous réserve de validation du propriétaire. Dès LOT-00B, mobiliser les profils spécialisés lorsque l'environnement le permet. Indiquer séparément profils, modèles et efforts demandés et effectivement vérifiables, charge prévisionnelle, mesures disponibles, estimations et écarts motivés. Distinguer toute estimation d'une mesure.

## 3. Arbitrages recommandés, en attente du propriétaire

| Arbitrage | Option | Orientation |
|---|---|---|
| ARB-0001 | 1 | Garder le format LOT-00A |
| ARB-0002 | 1 | Accepter ADR-0001 à ADR-0003 sans délégation générale |
| ARB-0003 | 1 puis 2 | Protéger main puis séparer les identités |
| ARB-0004 | 2 | Retenir le cadrage modifié ci-dessous |
| ARB-0005 | 1 | Confirmer exceptionnellement l'en-tête d'amorçage |
| ARB-0006 | 1 | Différer le choix de licence |
| ARB-0007 | 1 puis 2 | Traçabilité documentaire puis identité distincte |
| ARB-0008 | 1 | Adopter les branches gouvernance-* |

**ARB-0002.** Avis favorable aux registres Markdown avec cycle de vie commun, au harnais Python sur bibliothèque standard et au verrouillage par empreintes. A01 conserve son autonomie sur les choix internes réversibles compris dans un mandat accepté. Soumettre à arbitrage les choix structurants, transversaux ou modifiant une orientation validée.

**ARB-0004.** Priorités proposées :

- P0 — H01 déterminisme, H02 laboratoire physique, H03 conduite comparative, H07 replays et reproduction.
- P1 — H09 robustesse, H04 IA, H05 validation des circuits.
- P2 — H06 simulation économique, H08 validation graphique.

Commencer le volet documentaire et les mesures de H03 dès LOT-00B. Étudier expérimentalement le déterminisme interplateforme avant de choisir l'arithmétique. Développer chaque module progressivement selon les besoins avec ses propres critères d'acceptation. Les mesures complètent la validation manuelle de la conduite par le propriétaire. Aucune implémentation du harnais de simulation dans LOT-00A.

**ARB-0006.** Ne pas ajouter de licence sans arbitrage explicite. Réexaminer ce point avant les contributions externes ou les ressources graphiques définitives.

## 4. Données personnelles

Dans les documents techniques publics, privilégier les rôles de propriétaire du projet, direction créative, direction de projet, producteur et relecteur indépendant. Conserver les identifiants GitHub techniquement nécessaires. Ne pas réécrire l'historique Git.

## 5. Organisation proposée pour LOT-00A-R1

Après validation du propriétaire, travailler sur la branche existante et dans la PR nº 1. Ne pas élargir le périmètre.

| Agent | Mission | Modèle | Effort | Charge indicative |
|---|---|---|---|---:|
| A01 | Coordination et gouvernance | Opus | Max | 20 % |
| A14 | Architecture et proportionnalité | Opus | Max | 25 % |
| A16 | CI et tests différentiels | Sonnet | High | 30 % |
| A12 | Documentation et traçabilité | Haiku | Medium | 10 % |
| A13 | Relecture indépendante en lecture seule | Opus | Max | 15 % |

Cinq agents simultanés au maximum.

## 6. Réception et rapport attendu

Traiter R1 à R5 individuellement, démontrer le comportement de R3, vérifier l'extinction de l'exception, fournir les tests positifs et négatifs, le bilan de complexité, la stratégie de simplification, les protections GitHub et les limites résiduelles. Respecter les seuls arbitrages validés.

La réception requiert une CI multiplateforme verte sur le dernier commit, un avis indépendant favorable et aucun constat bloquant ou majeur non traité. Isoler les interventions dépendant du propriétaire.

Fournir l'URL de la PR, la branche et le SHA final, les agents, modèles et efforts vérifiables, le tableau R1 à R5, les résultats avant et après correction, les fichiers modifiés, l'évolution du volume du harnais, les tests, la CI, la relecture indépendante, les anomalies résiduelles, les interventions attendues et l'avis de clôture.

## 7. LOT-00B à venir

Étude comparative uniquement. Couvrir Super Cars II et Nitro sur Amiga et Atari ST, ainsi que Death Rally DOS 1996. Examiner les différences de plateformes, la physique, les sensations de conduite, la caméra, l'échelle, les circuits, les adversaires, les règles de course, l'économie, la progression, les interfaces et le son.

Distinguer faits documentés, observations directes, mesures reproductibles, déductions, hypothèses, inconnues et propositions propres à Black Circuit. Aucune implémentation C#, Godot ou simulation dans LOT-00B. Un mandat distinct sera émis après clôture du LOT-00A.

**Maintenir la PR nº 1 en brouillon. Soumettre le rapport correctif à ChatGPT pour nouvelle contre-expertise.**

```
