# Contribuer

Les contributions sont bienvenues par pull request ; elles sont relues puis fusionnées par le mainteneur.

## Processus

1. Une issue ou une description claire du changement voulu.
2. Pour une règle du skill : modifier la référence concernée dans `skills/expert-faune/references/`, ajouter ou adapter un scénario dans `evaluations/scenarios.json` (et un exemple si la forme de réponse change).
3. `./ci.sh` doit réussir : structure du skill, outil d'évaluation, plugin.
4. Faire passer les scénarios concernés : `python3 evaluations/executer.py evaluations/resultats/<date> S01 …`, puis noter les résultats avec `evaluations/grille.md`.

## Où placer quoi

| Contenu | Emplacement |
|---|---|
| Instructions principales (courtes) | `skills/expert-faune/SKILL.md` |
| Règles scientifiques | `skills/expert-faune/references/methode.md` |
| Sources, domaines de compétence, constats sur les droits | `skills/expert-faune/references/sources.md` |
| Réutilisation, photos, localisations, observation | `skills/expert-faune/references/droits-et-ethique.md` |
| Formes de réponse | `skills/expert-faune/references/formats.md` |
| Exemples (sans valeur ni référence inventées) | `skills/expert-faune/examples/` |
| Dossiers de droits des ressources | `skills/expert-faune/references/qualification-des-sources.md` |

## Règles

- Aucune dépendance nouvelle sans justification (besoin, poids, licence, maintenance) ; le skill n'a aucune dépendance, l'outillage est dans `requirements-dev.txt`.
- Aucun secret dans le dépôt, les messages ou les journaux.
- Toute affirmation sur les droits d'une ressource cite la page officielle lue et sa date, ou indique qu'elle n'a pas pu être lue.
- Le skill ne contient que du Markdown ; aucune commande ne doit y devenir obligatoire.
- Une méthode modifiée met à jour `CHANGELOG.md` ; une rupture de périmètre met aussi à jour `MIGRATION.md`.
- Messages de commit clairs, à l'impératif, en français.
