---
id: ARB-0007
title: "Preuve vérifiable de l'acceptation par le propriétaire"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 pendant les lots de mise en place, puis option 2 dès qu'une identité d'agent distincte existe."
owner_role: A14
refs: [LOT-00A, ANO-0002, RSK-0002]
authorizes: []
---

# ARB-0007 — Preuve vérifiable de l'acceptation

## Question
Le harnais lit `decided_by: Jean-François` comme une chaîne : il ne peut pas
prouver que le propriétaire l'a écrite. Aujourd'hui il signale chaque
décision d'une PR (avertissements DEC001, DEC002, repris dans le résumé de la
CI) sans la bloquer. Faut-il exiger une preuve vérifiable ?

## Options
1. Statu quo : signalement en CI, confirmation par le propriétaire à la fusion.
2. Exiger l'approbation de la PR par le compte du propriétaire pour toute PR
   qui contient une décision (demande une identité d'agent distincte,
   ARB-0003 option 2, et une permission `pull-requests: read` en CI).
3. Exiger que les décisions soient commitées et signées par le propriétaire
   (vérification de signature en CI).

## Recommandation
Option 1 pendant les lots de mise en place, option 2 dès qu'une identité
d'agent distincte existe.

## Décision du propriétaire
Option 1 pendant les lots de mise en place (signalement DEC001, DEC002, confirmation à la fusion), puis option 2 dès qu'une identité d'agent distincte existe (ARB-0003).
