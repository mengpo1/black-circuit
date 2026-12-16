---
id: ARB-0003
title: "Protection de main, identité des agents et sécurité GitHub"
status: acceptee
date: 2026-12-15
decided_by: Jean-François
decision_date: 2026-12-15
decision: "Option 1 immédiatement, puis option 2 (identité d'agent distincte) quand le rythme des lots le justifie."
owner_role: A01
refs: [LOT-00A, ADR-0003, RSK-0001, RSK-0002, ANO-0009]
authorizes: []
---

# ARB-0003 — Protection de main, identité des agents et sécurité GitHub

## Question
Le harnais suppose que seul le propriétaire fusionne sur `main` (R12) et que
ce qui est sur `main` a été relu par lui. Rien ne l'impose techniquement
aujourd'hui. Toutes les garanties du verrou (ADR-0003) et des statuts en
dépendent.

## Options
1. Activer dans *Settings → Rules → Rulesets* une règle sur `main` :
   - PR obligatoire, pas de push direct, pas de force-push ni de suppression ;
   - vérification obligatoire : **`governance`** (job d'agrégation du
     workflow `governance`, qui échoue si un job est en échec, annulé ou ignoré) ;
   - revue obligatoire d'un propriétaire de code (`.github/CODEOWNERS`) ;
   - aucun contournement accordé, administrateur compris (liste de
     contournement vide, voir `docs/governance/main-protection.md`).
   Et dans *Settings → Code security* : *secret scanning*, *push protection*,
   *private vulnerability reporting* (promis par `SECURITY.md`).
2. Option 1, plus une **identité GitHub dédiée aux agents** (compte machine ou
   application sans droit de contournement). Aujourd'hui les agents poussent
   avec les accès du propriétaire : la PR #1 est attribuée à son compte, il ne
   peut donc pas l'approuver lui-même, et « seul le propriétaire fusionne »
   n'est pas vérifiable par GitHub.
3. Ne rien activer ; s'en remettre à la discipline (risque [RSK-0002](../risks/RSK-0002-harness-bypass.md)).

## Recommandation
Option 1 immédiatement (sans la revue obligatoire tant que l'option 2 n'est
pas en place, sinon aucune PR d'agent ne pourrait être fusionnée), puis
option 2 quand le rythme des lots le justifie. Ces réglages sont des actions
manuelles du propriétaire ; aucun agent ne doit les faire. Tant que les
identités sont partagées, l'identité des agents a techniquement les droits
d'administration (voir `docs/governance/main-protection.md`).

## Décision du propriétaire
Option 1 immédiatement, puis option 2 quand le rythme des lots le justifie. Option 1 appliquée par le propriétaire le 2026-12-16 : ruleset `Protection-main` sur `refs/heads/main`, sans contournement, PR obligatoire à 0 approbation, check `governance` (GitHub Actions) obligatoire et à jour, suppression et force-push bloqués. La revue obligatoire attend l'option 2.
