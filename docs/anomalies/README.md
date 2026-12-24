# Registre des anomalies (ANO)

Sévérités : `bloquant`, `majeur`, `mineur`, `observation`. Les constats de
relecture indépendante bloquants ou majeurs y sont enregistrés. Modèle : [ANO](../governance/templates/ANO.md).

| ID | Titre | Sévérité | Statut |
|---|---|---|---|
| [ANO-0001](ANO-0001-windows-output.md) | CI rouge sous Windows : sortie en cp1252 et CRLF | bloquant | implementee |
| [ANO-0002](ANO-0002-agent-acceptance.md) | Acceptation ou validation par un agent invisible en CI | majeur | implementee |
| [ANO-0003](ANO-0003-permanent-authorization.md) | Autorisation par ARB permanente et réutilisable | majeur | implementee |
| [ANO-0004](ANO-0004-defer-abandon-locked.md) | Report et abandon d'une décision acceptée impossibles | majeur | implementee |
| [ANO-0005](ANO-0005-scope-bypass.md) | Périmètre désactivable par le nom de branche ou auto-défini | majeur | implementee |
| [ANO-0006](ANO-0006-workflow-syntax.md) | Contrôle des workflows contournable par syntaxe YAML | majeur | implementee |
| [ANO-0007](ANO-0007-secret-detection.md) | Détection de secrets trop étroite | majeur | implementee |
| [ANO-0008](ANO-0008-harness-tamper.md) | Harnais et CI modifiables sans signal | majeur | implementee |
| [ANO-0009](ANO-0009-main-protection.md) | Protection de main incomplète | majeur | implementee |
| [ANO-0010](ANO-0010-lot-00a-header.md) | En-tête de LOT-00A rédigé par le producteur au nom du propriétaire | majeur | implementee |
| [ANO-0011](ANO-0011-lock-negative-tests.md) | Tests négatifs insuffisants sur les conditions du verrou | majeur | implementee |
| [ANO-0012](ANO-0012-ci-reproducibility-output.md) | Reproductibilité CI : sorties JSON écrites dans le dépôt | majeur | implementee |
| [ANO-0013](ANO-0013-lock-registry-flag.md) | Verrou neutralisé par le drapeau protected de policy.json | majeur | implementee |
| [ANO-0014](ANO-0014-governance-flow.md) | Aucun chemin vert pour déposer un mandat ou accepter un arbitrage | majeur | implementee |
| [ANO-0015](ANO-0015-non-ascii-paths.md) | Chemins non ASCII ignorés ou mal lus | majeur | implementee |
| [ANO-0016](ANO-0016-guard-bash-regressions.md) | Régressions du hook guard_bash.py | majeur | implementee |
| [ANO-0017](ANO-0017-reserved-lot-deposit.md) | Le mandat LOT-00B ne pouvait pas être déposé | majeur | implementee |
| [ANO-0018](ANO-0018-secret-detection-regression.md) | Régression de la détection de secrets (exclusions trop larges) | majeur | implementee |
| [ANO-0019](ANO-0019-guard-bash-comments.md) | Hook guard_bash.py : un « # » masquait la suite de la commande | majeur | implementee |
| [ANO-0020](ANO-0020-guard-bash-tokenizer.md) | Hook guard_bash.py : guillemets et chaînes multilignes masquaient la suite de la commande | majeur | implementee |
| [ANO-0021](ANO-0021-guard-bash-substitutions.md) | Hook guard_bash.py : un heredoc dans une substitution masquait la suite de la commande | majeur | implementee |
| [ANO-0022](ANO-0022-guard-bash-heredoc-terminator.md) | Hook guard_bash.py : un terminateur « EOF) » masquait la suite de la commande | majeur | implementee |
| [ANO-0023](ANO-0023-push-audit-blind.md) | CI : sur un push vers main, les contrôles différentiels comparaient le commit à lui-même | majeur | implementee |
| [ANO-0024](ANO-0024-bootstrap-extinction.md) | Exception d'amorçage applicable alors qu'un autre mandat figure sur la base | mineur | implementee |
| [ANO-0025](ANO-0025-tests-coupled-to-live-records.md) | Tests du harnais dépendants du statut réel des registres | majeur | implementee |
| [ANO-0026](ANO-0026-tests-coupled-to-repository-state.md) | Tests du harnais encore dépendants de l'état réel du dépôt | majeur | acceptee |
