# Expert faune de France — consignes pour Claude Code

- Méthode de référence : `docs/cadrage-v0.7.md`. Procédure du skill : `skills/fiche/SKILL.md`.
- Toute modification d'une règle : le paquet `skills/fiche/efr` (règles pures, testées), `skills/fiche/reference/decisions.md` et un test (cas dans `tests/cas/` ou test de non-régression), puis `./ci.sh`.
- Les commandes (`scripts/efr.py`) appellent les fonctions du paquet ; aucune règle n'est réimplémentée ailleurs.
- Avant une pull request : `./ci.sh` (format, lint, typage, registre, tests, couverture, sécurité, plugin) doit réussir.
- Aucune décision du skill (données, fiches, photos) ne demande de validation humaine ; l'autonomie n'est pas présentée comme une garantie. Le skill ne stocke rien : l'outil de l'utilisateur conserve fiches, historique et journal des usages (docs/CONTRAT.md).
- Le dépôt ne contient ni l'export TAXREF (`data/`), ni les sorties d'essai (`expert-faune-sortie/`, `fiches/`), ni secret, ni donnée sous accès restreint.
- Les contributions passent par pull request et sont fusionnées par le mainteneur.
