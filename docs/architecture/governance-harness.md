# Architecture du harnais de gouvernance

Proposition décrite par [ADR-0001](../decisions/ADR-0001-registry-format.md),
[ADR-0002](../decisions/ADR-0002-governance-tooling.md) et
[ADR-0003](../decisions/ADR-0003-accepted-record-lock.md).

```text
tools/governance/
├── check.py              point d'entrée (CLI)
├── policy.json           configuration : documents, registres, statuts, équipe, périmètre
├── accepted.lock.json    empreintes des décisions acceptées
├── requirements-ci.txt   PyYAML épinglé, pour la CI uniquement
├── yaml_crosscheck.py    contrôle croisé YAML (CI)
├── bcgov/
│   ├── frontmatter.py    parseur strict du format d'en-tête restreint
│   ├── core.py           constats, contexte, enregistrements, accès git en lecture
│   ├── checks.py         les douze familles de contrôles
│   └── cli.py            commandes check et lock
└── tests/                tests positifs et négatifs (unittest)
```

## Flux

1. `cli.py` charge `policy.json`, détermine la branche et la base.
2. `core.Context` charge paresseusement les enregistrements des registres ;
   avec `--base`, relit ceux de la base de fusion via `git show` (lecture seule).
3. Chaque contrôle renvoie des `Finding(code, path, message, severity)`.
4. Les constats sont dédupliqués et triés ; sortie texte ou JSON.

## Choix structurants

- **Aucune écriture** pendant `check` ; seul `lock` écrit le verrou.
- **Politique séparée du code** : ajouter un document obligatoire ou un
  agent se fait dans `policy.json`, sans toucher au code.
- **Git en lecture seule et facultatif** : sans git, les contrôles locaux
  fonctionnent ; les contrôles différentiels exigent `--base`.
- **Défense en profondeur** : hooks Claude Code (préventifs, contournables)
  → contrôles locaux → CI différentielle → protection de `main` et revue du
  propriétaire.
