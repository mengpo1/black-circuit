---
id: RSK-0001
title: "Fuite de secret dans un dépôt public"
status: acceptee
date: 2026-12-15
owner_role: A16
decided_by: A01
decision_date: 2026-12-15
probability: moyen
impact: eleve
refs: [LOT-00A]
---

# RSK-0001 — Fuite de secret dans un dépôt public

## Description
Le dépôt est public. Un jeton, une clé ou un fichier d'identifiants poussé,
même retiré ensuite, reste dans l'historique et peut être indexé.

## Déclencheurs
Copie d'un fichier `.env`, sortie de commande collée dans un rapport, URL
contenant des identifiants.

## Mesures de réduction
- Contrôle `secrets` (SEC001, SEC002) en local et en CI.
- `.gitignore` excluant les fichiers d'identifiants usuels.
- Règles `permissions.deny` de `.claude/settings.json` sur la lecture de ces
  fichiers par l'outil `Read` (elles n'empêchent pas une lecture par `cat`
  dans `Bash`).
- [SECURITY.md](../../../SECURITY.md) : conduite à tenir (révoquer d'abord, nettoyer ensuite).
- Recommandé : activer *secret scanning* et *push protection* de GitHub (gratuits pour un dépôt public).

## Indicateurs de suivi
Nombre de constats SEC en CI ; alertes GitHub de secret scanning.
