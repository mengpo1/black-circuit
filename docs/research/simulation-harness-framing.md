# Note de cadrage — Harnais de simulation futur (H01 à H09)

> **Statut : proposition soumise à arbitrage**
> ([ARB-0004](../governance/arbitrages/ARB-0004-simulation-harness-framing.md)).
> Aucune implémentation dans LOT-00A. Rien dans cette note ne vaut décision
> (R15) ; chaque choix technique fera l'objet d'une ADR dans le lot qui le
> mettra en œuvre.

Rédaction : session de production du LOT-00A (rôles A01 et A14 ; le profil A15
n'a pas été mobilisé). Date : 2026-12-15. À reprendre par A15 lorsqu'un mandat
le mobilisera.

## 1. Pourquoi un harnais de simulation

Le mandat fixe quatre orientations qui ne se vérifient qu'avec un outillage
dédié : simulation indépendante du rendu, déterminisme vérifiable, tests
automatisés, trois plateformes. Le harnais de simulation est cet outillage.
Il doit exister **avant** les fonctionnalités qu'il vérifie, mais pas avant
le besoin : chaque brique est réalisée par le lot qui en a besoin (R14).

## 2. Principes proposés

1. **Cœur de simulation sans Godot.** Une bibliothèque C# (.NET) contenant
   l'état et les règles du jeu, sans dépendance au moteur. Godot l'affiche et
   lui transmet les entrées. Conséquence : le harnais tourne en ligne de
   commande, en CI, sans Godot.
2. **Pas de temps fixe.** La simulation avance par pas entiers (par exemple
   60 ou 120 par seconde) ; le rendu interpole. Aucune lecture de l'horloge
   réelle dans la simulation.
3. **Entrées comme seule source de variation.** Un tour de jeu = état initial
   + graine + suite d'entrées horodatées en pas. Tout aléa passe par un
   générateur semé, propre à la simulation.
4. **Empreinte d'état.** À intervalle régulier, un condensé de l'état (par
   exemple SHA-256 d'une sérialisation canonique) permet de comparer deux
   exécutions sans comparer des fichiers volumineux.
5. **Traces structurées.** Télémétrie en format texte ligne à ligne (JSON
   Lines ou CSV), versionnée par un numéro de schéma.

**Question ouverte majeure (pour ADR) :** arithmétique de la physique.
Flottants IEEE 754 avec discipline stricte (pas de fonctions transcendantes
de la plateforme, ordre des opérations figé) ou virgule fixe. Les flottants
sont plus simples à écrire mais le déterminisme inter-plateformes en .NET
n'est pas garanti par défaut ; la virgule fixe le garantit au prix de la
lisibilité. Cette question doit être tranchée par une EXP mesurée avant tout
code de physique.

## 3. Harnais proposés

| ID | Harnais | Objectif | Préalable | Priorité proposée |
|---|---|---|---|---|
| H01 | Déterminisme | Même entrée → même empreinte, partout | Cœur de simulation | 1 |
| H07 | Replays et reproduction | Rejouer une course à partir de ses entrées | H01 | 1 |
| H02 | Laboratoire de physique | Mesurer la physique sur scénarios unitaires | H01 | 2 |
| H05 | Validation des circuits | Vérifier automatiquement les données de circuit | Format de circuit | 2 |
| H03 | Conduite comparative | Comparer deux versions de physique ou d'IA | H01, H07 | 3 |
| H04 | Intelligence artificielle | Mesurer IA et difficulté sans rendu | H01, H05 | 3 |
| H09 | Robustesse | Entrées aléatoires semées, longues sessions | H01 | 3 |
| H06 | Simulation économique | Simuler des carrières complètes | Modèle économique (MEC) | 4 |
| H08 | Validation graphique | Détecter les régressions visuelles | Client Godot | 5 |

### H01 — Déterminisme
- **Objectif** : prouver qu'une exécution est entièrement déterminée par
  (version, état initial, graine, entrées).
- **Approche** : exécuter un scénario N fois et sur trois plateformes en CI ;
  comparer les empreintes d'état à chaque intervalle ; en cas d'écart,
  désigner le premier pas divergent et le sous-système.
- **Critère de réussite** : zéro divergence sur l'ensemble de scénarios de
  référence, Linux, macOS, Windows.
- **Risques** : flottants (voir question ouverte), itération sur des
  collections non ordonnées, parallélisme.

### H02 — Laboratoire de physique
- **Objectif** : caractériser la physique par des mesures, pas des impressions.
- **Approche** : scénarios élémentaires (accélération 0-100, freinage,
  rayon de braquage, adhérence, collision mur et véhicule) ; sortie en
  traces ; comparaison à des enveloppes attendues définies dans des MEC.
- **Critère de réussite** : chaque paramètre véhicule a une mesure associée
  et une tolérance.

### H03 — Conduite comparative
- **Objectif** : comparer deux versions (physique, IA) sur les mêmes entrées.
- **Approche** : rejouer un corpus de replays de référence sur deux versions ;
  rapport des écarts (temps au tour, trajectoires, incidents).
- **Critère de réussite** : tout changement de physique livré avec son rapport
  comparatif.

### H04 — Intelligence artificielle
- **Objectif** : mesurer les pilotes IA sans rendu.
- **Approche** : courses IA contre IA accélérées, graines multiples ;
  métriques : temps au tour, dispersion, sorties de piste, blocages,
  écarts entre niveaux de difficulté.
- **Critère de réussite** : niveaux de difficulté ordonnés et séparés de façon
  mesurable ; aucun blocage sur les circuits de référence.

### H05 — Validation des circuits
- **Objectif** : refuser un circuit invalide avant qu'un humain y joue.
- **Approche** : invariants sur les données (tracé fermé, points de passage
  ordonnés et atteignables, largeur minimale, positions de départ valides,
  absence de raccourci non voulu), puis tour IA de référence.
- **Critère de réussite** : tout circuit du dépôt passe la validation en CI.

### H06 — Simulation économique
- **Objectif** : détecter impasses et déséquilibres de carrière.
- **Approche** : simuler des milliers de carrières avec des stratégies de
  joueur types (prudente, agressive, aléatoire semée) ; distributions de
  gains et de durée de progression.
- **Critère de réussite** : aucune impasse ; distributions dans les plages
  arbitrées par le propriétaire.

### H07 — Replays et reproduction
- **Objectif** : rejouer n'importe quelle course, et transformer tout rapport
  d'anomalie en replay.
- **Approche** : fichier de replay = version + état initial + graine + entrées
  + empreintes de contrôle ; lecture refusée si la version diffère.
- **Critère de réussite** : un replay enregistré rejoue à l'identique sur les
  trois plateformes ; toute ANO de gameplay a un replay associé.

### H08 — Validation graphique
- **Objectif** : détecter les régressions visuelles du client.
- **Approche** : captures du client Godot en mode sans fenêtre sur des états
  rejoués (H07) ; comparaison tolérante (seuils) à des images de référence.
- **Critère de réussite** : à définir quand le client existera. Exigera
  Godot en CI : **hors périmètre tant qu'un mandat ne l'ouvre pas.**

### H09 — Robustesse
- **Objectif** : éprouver la simulation hors des chemins prévus.
- **Approche** : entrées aléatoires semées (fuzzing), sessions longues,
  valeurs extrêmes, nombre maximal de véhicules ; surveillance des NaN, des
  dépassements et de la mémoire.
- **Critère de réussite** : aucune exception ni état invalide sur le budget de
  graines défini ; toute graine fautive devient un replay et une ANO.

## 4. Ce que le harnais de gouvernance apportera

Les harnais H01 à H09 s'appuieront sur les registres existants : chaque
mesure de calibrage est une EXP, chaque écart une ANO, chaque choix une ADR,
chaque plage de jeu une MEC arbitrée.

## 5. Proposition d'enchaînement

1. Lot fondateur : squelette du cœur de simulation C# sans Godot, pas fixe,
   générateur semé, empreinte d'état, H01 minimal en CI (.NET seulement).
2. EXP sur l'arithmétique (flottants contre virgule fixe), puis ADR.
3. H07 (replays) puis H02 (laboratoire) avec la première physique.
4. Le reste au rythme des fonctionnalités.

## 6. Hypothèses (R09)

- Le SDK .NET peut être installé en CI sur les trois plateformes sans Godot.
- Godot 4 en C# peut consommer une bibliothèque .NET indépendante.
- Les performances d'une simulation sans rendu permettent des milliers de
  courses en CI (à mesurer).

## 7. Arbitrages attendus

- Retenir ou modifier ce cadrage et l'ordre des priorités (ARB-0004).
- Plus tard, par ADR : arithmétique de la physique, fréquence de simulation,
  format de replay, format de télémétrie.
