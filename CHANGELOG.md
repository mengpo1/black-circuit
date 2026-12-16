# Journal des modifications

Format inspiré de *Keep a Changelog*. Une entrée par lot.

## [Non publié]

### LOT-00A — Gouvernance et harnais de production

#### Ajouté
- Règles de production R01 à R17, cycle de vie commun, sept registres
  (ADR, MEC, ANO, ARB, RSK, LOT, EXP) avec modèles.
- Seize profils d'agents dans `.claude/agents/`.
- Harnais de gouvernance `tools/governance/` (Python, bibliothèque standard) :
  douze familles de contrôles, verrou des décisions acceptées, tests positifs
  et négatifs.
- Hooks Claude Code de garde (décisions acceptées, fusion et push sur `main`).
- CI GitHub Actions en lecture seule sur Linux, macOS et Windows.
- Note de cadrage du harnais de simulation H01 à H09 (proposition).
- ADR-0001 à ADR-0003, ARB-0001 à ARB-0008, RSK-0001 à RSK-0004,
  ANO-0001 à ANO-0022 (constats de relecture et de CI, corrigés).
- Job d'agrégation `governance` et contrôle sémantique des workflows (PyYAML, CI).
