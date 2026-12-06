# Expert faune de France — consignes pour Claude Code

- Le paquet distribué est `plugin/` : le skill `plugin/skills/expert-faune/` (Markdown seulement), sa licence et sa notice. Sans script, base, collecte, stockage ni validation humaine imposée.
- Aucune mention d'une application cliente dans le paquet, le README ou les instructions.
- Toute modification d'une règle du skill : la référence concernée (`plugin/skills/expert-faune/references/`), un scénario dans `evaluations/scenarios.json`, puis `./ci.sh`. Le comportement se vérifie avec `evaluations/executer.py` (coût : usage Claude).
- Droits : politique de prudence (usage établi, établi sous conditions, non établi, refusé) ; ne jamais présenter une page non lue comme lue ; aucune promesse de conformité ni de risque nul.
- Évaluations : distinguer contrôles automatiques, relecture sémantique, auto-évaluation par Claude et revue indépendante.
- Le dépôt ne contient ni données d'espèces, ni réponses brutes de modèles, ni secret.
- Les contributions passent par pull request et sont fusionnées par le mainteneur.
