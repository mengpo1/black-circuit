# Black Circuit

Jeu **original** de course automobile arcade en vue de dessus, inspiré des
mécaniques des jeux de course des années 1990 (Super Cars II, Nitro, Death
Rally), avec sa propre identité artistique, ses propres circuits, véhicules et
personnages. Aucun contenu de ces jeux n'est repris.

Orientations techniques : Godot 4 et C#, simulation indépendante du rendu,
architecture modulaire, déterminisme vérifiable, tests automatisés, Linux,
macOS et Windows.

## État

Le projet en est au lot **LOT-00A** : gouvernance et harnais de production.
Il n'existe encore aucun code de jeu.

## Démarrer

Prérequis : Python 3.10 ou plus récent (aucune dépendance) et git pour les
contrôles différentiels (`--base`). Sous Windows, remplacer `python3` par
`py -3` ou `python`.

```sh
python3 tools/governance/check.py                       # contrôles de gouvernance
python3 tools/governance/check.py --base origin/main    # + contrôles différentiels
python3 -m unittest discover -s tools/governance/tests -t tools/governance   # tests du harnais
```

## Se repérer

- [AGENTS.md](AGENTS.md) et [CLAUDE.md](CLAUDE.md) : instructions des agents
- [CONTRIBUTING.md](CONTRIBUTING.md) : comment contribuer
- [docs/](docs/README.md) : gouvernance, registres, mandats, rapports
- [docs/testing/governance-checks.md](docs/testing/governance-checks.md) : contrôles et limites
- [CHANGELOG.md](CHANGELOG.md) · [SECURITY.md](SECURITY.md)

## Licence

Aucune licence n'est encore choisie : en l'absence de licence, tous droits
sont réservés au propriétaire. Le choix d'une licence relève d'un arbitrage.
