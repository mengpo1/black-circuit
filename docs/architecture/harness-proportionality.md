# Proportionnalité du harnais : bilan de volume et stratégie de simplification

Réponse à la réserve R2 de la contre-expertise de LOT-00A. Ce document
mesure, compare et **propose**. Il ne décide rien (R15) : toute réduction
effective passe par un mandat ou un ARB accepté par le propriétaire, après
l'activation de la protection de `main` ([main-protection.md](../governance/main-protection.md)).
Aucune réécriture générale n'est faite dans LOT-00A-R1.

## Bilan de volume

Les lignes physiques sont comptées avec `wc -l`. Les lignes de code excluent
les lignes vides et les commentaires (script reproductible ci-dessous).

| Partie | Fichiers | Fin de LOT-00A (`2088267`) | LOT-00A-R1 | dont code |
|---|---|---:|---:|---:|
| Production du harnais | `check.py`, `bcgov/*.py` | 1 420 | 1 464 | 1 254 |
| Contrôle croisé YAML (CI seulement) | `yaml_crosscheck.py` | 135 | 135 | 111 |
| Hook `guard_bash` | `.claude/hooks/guard_bash.py` | 605 | 651 | 582 |
| Hook `guard_protected_records` | `.claude/hooks/…` | 90 | 90 | 79 |
| **Sous-total code exécuté** | | **2 250** | **2 340** | **2 026** |
| Tests | `tools/governance/tests/*.py` | 1 633 | 1 903 | 1 549 |
| Workflow CI (YAML) | `governance.yml` | 147 | 182 | — |
| Politique (JSON) | `policy.json` | 194 | 198 | — |

Nombre de tests : 219 à la fin de LOT-00A, 246 après LOT-00A-R1 (+27 pour
R3, R4 et les constats de relecture).

### Répartition de `bcgov/checks.py`, par famille de contrôles

État de LOT-00A-R1 : 921 lignes. Chaque famille est comptée du commentaire
`# XXX — …` qui l'ouvre jusqu'au suivant.

| Famille | Lignes | | Famille | Lignes |
|---|---:|---|---|---:|
| CFG configurations, HAR001 | 148 | | DOC documents | 43 |
| LCK verrou | 104 | | REF références | 31 |
| STA statuts | 97 | | TRC traçabilité | 20 |
| SCO périmètre | 103 | | En-tête commun | 23 |
| SEC secrets | 88 | | | |
| AGT profils | 84 | | | |
| REG registres | 66 | | | |
| INS instructions | 63 | | | |
| RPT rapports | 51 | | | |

Le hook `guard_bash` à lui seul (651 lignes) pèse plus que les six
familles les plus lourdes réunies (CFG, LCK, SCO, STA, SEC, AGT :
624 lignes). C'est aussi lui qui a
concentré la plupart des constats de relecture (ANO-0019 à ANO-0022) : il
devine par analyse du texte ce que fera bash, sans jamais pouvoir être
complet.

## Redondances avec GitHub, une fois `main` protégée

| Élément | Couvert par la protection de `main` ? | Proposition |
|---|---|---|
| `guard_bash` : push sur `main`, et push forcé ou suppression de `main` | **Oui** : PR obligatoire, *Block force pushes*, *Restrict deletions*, aucun contournement | Retirer ces règles. |
| `guard_bash` : push forcé, suppression, `--all`, `--mirror`, `--prune` sur les **branches de lot** | **Non** : le ruleset recommandé ne vise que `main` (A13-91) | Garder, ou ajouter le ruleset proposé sur `lot-*` et `gouvernance-*` (main-protection.md). Une fois ce ruleset en place, retirer toute l'analyse de `git push` et l'analyseur shell (estimation : environ 70 % du hook). |
| `guard_bash` : `gh pr merge`, `gh pr ready`, fusions par `gh api` ou GraphQL | **Non**, tant que les identités sont partagées (zéro approbation requise, compte du propriétaire) | Garder une règle simple, par mots, sans analyseur shell récursif. Estimation : moins de 150 lignes. |
| `guard_bash` : `--no-verify`, `commit -n` | Sans objet : le dépôt n'installe aucun hook git client | Retirer. |
| `guard_bash` entier | **Oui**, après l'option 2 d'ARB-0003 (identité d'agent sans droit de fusion, approbation obligatoire) | Supprimer le hook. |
| SEC : motifs connus (jetons GitHub, AWS…) | En partie : *secret scanning* et *push protection*, s'ils sont activés | Garder, car le contrôle tourne aussi hors GitHub. Réexaminer l'heuristique d'entropie, source des faux positifs (A13-44). |
| CFG : permissions et épinglage des workflows | Non | Garder. |
| `yaml_crosscheck.py` (double lecture des en-têtes et workflows) | Non | Garder tant que le parseur maison reste un sous-ensemble ; à retirer si le harnais accepte un jour une dépendance YAML. |
| LCK, STA, SCO, REG, REF, TRC, RPT, INS, AGT, DOC | Non : ce sont des règles propres au projet | Garder. |
| Audit après fusion (`--audit`) | Non : il constate après coup ce qui serait passé | Garder ; il est peu coûteux (environ 20 lignes). |

## Stratégie de simplification proposée

Rien de ce qui suit n'est engagé sans validation du propriétaire.

1. **Préalable.** Le propriétaire active le ruleset de `main` (ARB-0003,
   option 1) et le vérifie avec les commandes de main-protection.md.
2. **Réduction de `guard_bash`**, dans un lot dédié ou dans le premier lot
   qui y touche :
   - retirer l'analyseur récursif et les règles `git push`, `--no-verify`
     et `commit -n` ;
   - garder une détection simple de `gh pr merge`, `gh pr ready` et des
     fusions par l'API ;
   - garder les tests de non-régression qui portent sur ces formes ;
   - retirer les tests de syntaxe shell qui ne servaient qu'à l'analyseur,
     en les listant dans le rapport du lot.

   Gain estimé : environ 450 lignes de code et environ 60 sous-tests.
3. **Suppression de `guard_bash`** une fois l'option 2 d'ARB-0003 en place.
4. **Secrets** : soumettre à arbitrage le retrait de l'heuristique
   d'entropie (moins de faux positifs, mais aussi moins de détection) si
   *push protection* est active.
5. **Aucune extension** du harnais sans constat documenté qui la justifie
   (R14, RSK-0004). Ainsi, la seule extension de LOT-00A-R1 (`--audit`)
   répond au défaut démontré en R3.

## Limites du hook `guard_bash` (rappel)

Elles sont décrites dans [governance-checks.md](../testing/governance-checks.md),
section « Hooks Claude Code ». En bref, c'est un garde-fou contre les erreurs
honnêtes, pas une barrière : commandes indirectes, alias, scripts et
`push.default` lui échappent, et il laisse passer en cas d'erreur interne.

## Reproduire les mesures

```sh
wc -l tools/governance/check.py tools/governance/bcgov/*.py
wc -l tools/governance/tests/*.py .claude/hooks/*.py
# lignes de code (ni vides ni commentaires) d'une liste de fichiers
code() { python3 -c "import sys;print(sum(1 for p in sys.argv[1:] for l in open(p,encoding='utf-8') if l.strip() and not l.strip().startswith('#')))" "$@"; }
code tools/governance/check.py tools/governance/bcgov/*.py   # production
code tools/governance/yaml_crosscheck.py
code .claude/hooks/guard_bash.py
code .claude/hooks/guard_protected_records.py
code tools/governance/tests/*.py
```
