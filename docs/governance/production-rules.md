# Règles de production

Ces règles s'appliquent à tout contributeur, humain ou agent. Elles reprennent
la section 11 du mandat [LOT-00A](../mandates/LOT-00A-production-harness.md) et
les règles de gouvernance qui en découlent. Chaque règle porte un identifiant
stable `Rxx`, cité par [AGENTS.md](../../AGENTS.md), [CLAUDE.md](../../CLAUDE.md)
et les profils d'agents. Le contrôle `instructions` vérifie que toute règle
citée existe et que `AGENTS.md` les reprend toutes.

La colonne « Contrôle » indique si la règle est vérifiée automatiquement. Une
règle sans contrôle automatique reste obligatoire : elle relève de la relecture.

### R01 — Une branche par lot
Chaque lot est produit sur une branche dédiée `lot-<id>-<sujet>` (exemple :
`lot-00a-production-harness`), déclarée dans le champ `branch` du mandat.
Contrôle : `scope` (SCO004, SCO005).

### R02 — Une pull request par lot
Une seule PR par lot, sauf justification écrite dans la PR et dans le rapport
de livraison. Contrôle : aucun (relecture).

### R03 — PR en brouillon à la livraison initiale
La PR est ouverte en brouillon. Seul le propriétaire la passe en revue prête.
Contrôle : aucun (relecture).

### R04 — Aucun élargissement silencieux du mandat
Les fichiers modifiés restent dans `scope_allowed` du mandat et hors de
`scope_forbidden`. Tout besoin hors périmètre fait l'objet d'un arbitrage (ARB).
Contrôle : `scope` (SCO001, SCO002, SCO003).

### R05 — Aucun arbitrage fonctionnel implicite
Une mécanique de jeu (MEC), un arbitrage (ARB), un mandat (LOT) ou une décision
d'architecture (ADR) n'est accepté que par le propriétaire du projet.
Contrôle : `statuses` (STA003, STA004), `traceability` (TRC002).

### R06 — Aucun changement de décision acceptée sans autorisation
Le contenu figé d'un enregistrement accepté ne change qu'avec un arbitrage
accepté par le propriétaire, déjà présent sur `main`, qui le cite dans
`authorizes`. Contrôle : `lock` (LCK001 à LCK006), `statuses` (STA008).

### R07 — Aucun test supprimé pour masquer une anomalie
Un test qui échoue est corrigé ou documenté par une anomalie (ANO), jamais
supprimé ni désactivé pour obtenir une CI verte. Contrôle : aucun (relecture).

### R08 — Aucune affirmation de réussite sans preuve
Toute affirmation de réussite cite sa preuve : commande, sortie, lien de run CI.
Un statut `verifiee` exige le champ `verification`. Contrôle : `statuses` (STA006).

### R09 — Toute hypothèse est signalée
Une hypothèse est écrite comme telle dans le livrable concerné et dans le
rapport de livraison. Contrôle : aucun (relecture).

### R10 — Toute limitation est documentée
Les limites des contrôles sont décrites dans
[governance-checks.md](../testing/governance-checks.md) ; celles d'un lot dans
son rapport. Contrôle : `reports` (RPT002).

### R11 — Aucun secret dans le dépôt public
Aucune clé, aucun jeton, aucun mot de passe, aucun fichier d'identifiants.
Contrôle : `secrets` (SEC001, SEC002).

### R12 — Aucune fusion automatique
Aucun agent ne fusionne une PR ni ne pousse sur `main`. La fusion appartient au
propriétaire. Contrôle : hook `guard_bash.py` (côté Claude Code uniquement).

### R13 — Aucune publication de ressources propriétaires
Aucun élément (graphisme, son, nom, circuit, code) issu des jeux de référence
ou d'un tiers sans licence compatible. Le projet s'inspire de mécaniques, pas
de contenus. Contrôle : aucun (relecture).

### R14 — Pas de surarchitecture sans besoin démontré
Toute structure nouvelle répond à un besoin écrit dans un mandat ou une ADR.
Contrôle : `scope` pour les répertoires techniques interdits ; sinon relecture.

### R15 — Une proposition ne constitue jamais une décision validée
Seuls les statuts `acceptee` et suivants valent décision. Une décision ne
s'appuie pas sur une proposition (`depends_on`). Contrôle : `statuses`
(STA003, STA007).

### R16 — Relecture indépendante avant livraison
L'agent A13 relit chaque lot en lecture seule après la production. Les
producteurs corrigent, A13 vérifie les corrections. Contrôle : `agents` (AGT008
vérifie que le profil A13 n'a pas d'outil d'écriture), `reports` (RPT004 exige
un rapport de relecture déclaré) ; sinon relecture.

### R17 — Cinq agents actifs au plus
Au plus cinq agents sont actifs simultanément sur un lot ; les autres profils
ne sont mobilisés que sur besoin écrit. Contrôle : aucun (rapport de livraison).
