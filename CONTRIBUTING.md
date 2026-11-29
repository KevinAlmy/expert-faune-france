# Contribuer

Les contributions sont bienvenues par pull request ; elles sont relues puis fusionnées par le mainteneur.

## Processus

1. Une issue ou une description claire du changement voulu.
2. Test d'abord : un cas dans `tests/cas/` pour une règle de décision, un test de non-régression pour un défaut, un test de sécurité pour une entrée externe.
3. Code minimal dans le paquet `skills/fiche/efr`, puis refactorisation.
4. `./ci.sh` doit réussir (format, lint, typage, registre, tests, couverture avec seuils bloquants, analyse de sécurité, audit des dépendances).

## Où placer le code

| Type de code | Emplacement |
|---|---|
| Règles pures (preuves, réutilisation, admission, diffusion) | `efr/preuves.py`, `efr/reutilisation.py`, `efr/admission.py`, `efr/diffusion.py` |
| Contrats et validation | `skills/fiche/schemas/`, `efr/schemas.py`, `efr/validation.py` |
| Réseau et fichiers | `efr/reseau.py`, `efr/fichiers.py` (jamais d'accès direct ailleurs) |
| Export | `efr/publication.py`, `efr/html.py` |
| Commandes | `efr/cli.py` (appelle les fonctions ci-dessus, sans règle propre) |
| Ressources et licences | `skills/fiche/config/ressources.json`, avec une preuve officielle pour chaque affirmation |

## Règles

- Aucune dépendance nouvelle sans justification (besoin, poids, licence, maintenance) ; les dépendances d'exécution sont dans `requirements.txt`.
- Aucun secret dans le dépôt, les messages ou les journaux.
- Toute affirmation juridique du registre cite la page officielle lue, ou indique qu'elle n'a pas pu être lue.
- Une méthode modifiée met à jour `docs/cadrage-v0.7.md` (section 0) et `CHANGELOG.md`.
- Messages de commit clairs, à l'impératif, en français.
