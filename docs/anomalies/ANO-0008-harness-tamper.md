---
id: ANO-0008
title: "Harnais et CI modifiables sans signal"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-0008 — Harnais et CI modifiables sans signal

Source : constat A13-08 de la relecture indépendante.

## Constat

Le workflow principal pouvait être renommé ou vidé ; la modification du harnais ne produisait aucun constat.

## Correction

Workflow et fichiers du harnais obligatoires (DOC001) ; le workflow principal doit exécuter check.py --base, les tests et le contrôle YAML (CFG007) ; avertissement HAR001 pour tout fichier du harnais modifié.

## Vérification

À vérifier indépendamment par A13 (voir le rapport de relecture).
