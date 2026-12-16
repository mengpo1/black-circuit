---
id: ADR-0003
title: "Verrou par empreintes des décisions acceptées"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
owner_role: A14
refs: [LOT-00A, ARB-0002]
depends_on: []
---

# ADR-0003 — Verrou par empreintes des décisions acceptées

## Contexte
Règle R06 : aucun changement de décision acceptée sans autorisation. Il faut
détecter une modification, y compris si l'auteur modifie aussi le statut.

## Options étudiées
1. Comparer seulement avec git (`--base`) : rien n'est détecté hors CI ou sans historique.
2. Fichier de verrou `accepted.lock.json` (SHA-256 du contenu figé) seul :
   contournable en recalculant l'empreinte dans le même commit.
3. Les deux : le verrou détecte localement toute dérive, la comparaison avec
   la base détecte toute réécriture du verrou.

## Décision proposée
Option 3. Une réécriture d'empreinte n'est admise que si un ARB accepté par le
propriétaire **et déjà présent sur la branche de base** cite l'identifiant dans
`authorizes`. Un ARB ajouté dans la même PR ne suffit pas.

Précisions issues de la relecture (ANO-0003, ANO-0004, ANO-0013) :
- seul un ARB au statut `acceptee` autorise ; il est consigné dans l'entrée
  du verrou (`authorizations`) et ne sert qu'une fois par enregistrement ;
- une entrée verrouillée le reste quel que soit le statut ou le drapeau
  `protected` de son registre ;
- report, abandon ou remplacement d'une décision exigent aussi un ARB
  accepté sur la base (STA011).

## Conséquences
- Modifier une décision demande deux étapes (arbitrage fusionné, puis modification).
- Les champs de cycle de vie restent modifiables (voir [lifecycle.md](../governance/lifecycle.md)).

## Limites
Le harnais ne peut pas prouver qu'un humain a écrit `decided_by`. La garantie
repose sur le fait que seul le propriétaire fusionne sur `main` (R12) et sur
la protection de branche demandée par [ARB-0003](../governance/arbitrages/ARB-0003-main-branch-protection.md).

## Vérification prévue
Contrôle `lock` (LCK001 à LCK006) et tests négatifs associés.
