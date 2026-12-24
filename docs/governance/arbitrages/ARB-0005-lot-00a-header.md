---
id: ARB-0005
title: "Confirmation de l'en-tête du mandat LOT-00A (exception d'amorçage)"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 : en-tête du mandat LOT-00A confirmé tel quel."
owner_role: A01
refs: [LOT-00A, ANO-0010]
authorizes: []
---

# ARB-0005 — En-tête du mandat LOT-00A

## Question
Le mandat LOT-00A a été émis par le propriétaire, mais son en-tête
exploitable (branche, `scope_allowed`, `scope_forbidden`, rapport, relecture)
et le statut `acceptee` avec `decided_by` ont été écrits par la session de
production, puis verrouillés. C'est l'**exception d'amorçage** décrite dans
[lifecycle.md](../lifecycle.md) : la base `main` ne contenait aucun mandat.

Confirmez-vous cet en-tête, en particulier le périmètre autorisé
(`AGENTS.md`, `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`,
`SECURITY.md`, `.gitattributes`, `.gitignore`, `.editorconfig`, `docs/*`,
`.claude/*`, `.github/*`, `tools/governance/*`) et interdit (`src/*`,
`game/*`, `godot/*`, `assets/*`, `tools/simulation/*`) ?

## Options
1. Confirmer l'en-tête tel quel.
2. Demander une correction : un ARB accepté autorisant LOT-00A (`authorizes`)
   devra alors être fusionné avant la modification (R06).

## Recommandation
Option 1. Pour les lots suivants, le mandat et son en-tête sont déposés et
acceptés sur `main` **avant** la production (contrôle SCO003).

## Décision du propriétaire
Option 1 retenue : l'en-tête du mandat LOT-00A est confirmé tel quel.
