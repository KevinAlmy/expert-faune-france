# Expert faune de France — consignes pour Claude Code

- Référence : `docs/SPECIFICATION-v1.0.md`. Le skill est `skills/expert-faune/` : du Markdown seulement, sans script obligatoire, sans base, sans format imposé, sans publication, sans validation humaine imposée.
- Toute modification d'une règle du skill : le fichier de référence concerné (`references/`), un exemple si utile, un scénario dans `evaluations/scenarios.json`, puis `./ci.sh`. Le comportement se vérifie avec `evaluations/executer.py` (coût : usage Claude).
- Aucune marque applicative dans les instructions, les exemples ou les règles ; seule la phrase de provenance figure dans le README.
- L'ancienne chaîne de production de fiches (paquet `efr`) est retirée de la version courante (voir `MIGRATION.md`, défauts connus) ; ne pas la réintroduire dans le skill.
- Droits : aucune autorisation sans fondement lu ; qualifier ressource, contenu et opération (`references/droits-et-ethique.md`, `qualification-des-sources.md`) ; ne jamais présenter une page non lue comme lue.
- Évaluations : distinguer contrôles automatiques, notation par Claude (non indépendante) et revue indépendante.
- Avant une pull request : `./ci.sh` doit réussir.
- Le dépôt ne contient ni export TAXREF, ni sortie d'essai non documentée, ni secret, ni donnée sous accès restreint.
- Les contributions passent par pull request et sont fusionnées par le mainteneur.
