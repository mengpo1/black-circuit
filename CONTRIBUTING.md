# Contribuer

Le projet avance **par lots**. Chaque lot naît d'un mandat (LOT) accepté par le
propriétaire, se produit sur sa branche et se livre par une PR en brouillon.

## Cycle d'un lot

1. Le mandat est déposé dans `docs/mandates/` sur une branche de gouvernance
   `gouvernance-<sujet>` (statut `acceptee`, branche et périmètre déclarés),
   verrouillé (`python3 tools/governance/check.py lock`) et fusionné sur `main`
   par le propriétaire **avant** la production (flux proposé par ARB-0008).
2. Production sur la branche du mandat (R01), dans son périmètre (R04).
3. Contrôles et tests sans erreur (R08) :
   ```sh
   python3 tools/governance/check.py --base origin/main
   python3 -m unittest discover -s tools/governance/tests -t tools/governance
   ```
4. Relecture indépendante A13 (R16) ; constats bloquants et majeurs en ANO ;
   corrections vérifiées par A13.
5. Rapport de livraison dans `docs/reports/`, mandat en `implementee`.
6. PR en brouillon (R03). Le propriétaire valide et fusionne (R12).

## Décisions

- Toute décision naît `proposition` (R15). Seul le propriétaire accepte une
  ADR, une MEC, un ARB ou un LOT (R05).
- Modifier une décision acceptée : voir [lifecycle.md](docs/governance/lifecycle.md) (R06).

## Commits et PR

- Messages de commit en français, à l'impératif, préfixés (`docs:`, `feat:`,
  `fix:`, `test:`, `ci:`, `chore:`) et citant le lot.
- Une PR par lot (R02), modèle `.github/pull_request_template.md`.
- Jamais de secret (R11) ni de ressource propriétaire (R13).

## Ajouter un contrôle

Un contrôle répond à un besoin écrit (R14), porte un code stable, des tests
positifs et négatifs, et ses limites sont décrites dans
[governance-checks.md](docs/testing/governance-checks.md) (R10).
