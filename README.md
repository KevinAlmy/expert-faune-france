# Expert faune de France

Un skill Claude Code qui **extrait et vérifie le maximum d'informations sourcées sur un animal de la faune sauvage de France métropolitaine** (Corse comprise), tous groupes confondus, et remet une fiche structurée et une page lisible.

- **Sourcé.** Chaque information porte le document consulté, l'ouvrage cité, le fait que cet ouvrage a été lu ou non, le passage qui la soutient et ses limites. Aucune valeur n'est inventée.
- **Réutilisable pour l'usage demandé.** Chaque contenu passe par un registre des ressources qui décide, ressource par ressource, de ce qui peut être repris (par exemple dans une application commerciale) et de ce qui ne garde que sa référence. L'export public n'expose que les contenus autorisés, avec leurs obligations d'attribution.
- **Autonome, sans prétendre à l'infaillibilité.** Toutes les décisions sont automatiques et motivées : un champ incertain, contradictoire ou inutilisable ne bloque pas les autres ; une photo non fiable est écartée ; une fiche sans photo reste exploitable.
- **Sans état.** Le skill ne garde aucune fiche : l'outil de l'utilisateur conserve les fiches, l'historique et le journal des usages (contrat : [docs/CONTRAT.md](docs/CONTRAT.md)).

Méthode : [docs/cadrage-v0.7.md](docs/cadrage-v0.7.md). Architecture : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Révision du 29/11/2026 : [rapport](docs/revision/RAPPORT.md), [matrice](docs/revision/MATRICE.md), [démonstration commerciale](docs/demonstration/README.md).

## Installer

Dans Claude Code (version 2.1.275 ou ultérieure) :

```
/plugin install expert-faune-france --marketplace KevinAlmy/expert-faune-france
```

Ou en deux étapes : `/plugin marketplace add KevinAlmy/expert-faune-france`, puis `/plugin install expert-faune-france@faune-france`.

Le skill a besoin de Python 3.10 ou ultérieur et du paquet `jsonschema` : `python3 -m pip install -r requirements.txt` (la validation est obligatoire : sans `jsonschema`, la publication s'arrête avec un message clair).

## Utiliser

```
/expert-faune-france:fiche Grenouille rousse
/expert-faune-france:fiche Hérisson d'Europe, usage commercial, insiste sur l'alimentation
/expert-faune-france:fiche Brochet, territoire : Bretagne, 5 photos par orientation
/expert-faune-france:fiche Rana temporaria, vérifie et enrichis ./mes-fiches/grenouille-rousse.json
```

Chaque exécution crée un dossier neuf `expert-faune-sortie/<animal>/<horodatage>/` :
- `fiche.json` : document de travail complet (y compris les références conservées sans reprise et leurs motifs) ;
- `fiche-publique.json` : seul document publiable pour le profil d'usage ;
- `fiche.html` : page lisible de l'export public (sources numérotées, conditions de réutilisation, photos retenues).

Le profil d'usage se règle avec un fichier `profil-projet.json` (exemples dans `skills/fiche/config/`). Sans profil, le **profil prudent** s'applique : usage commercial supposé.

## Commandes

Toutes les règles sont dans le paquet `skills/fiche/efr`, appelé par une seule commande :

```
python3 skills/fiche/scripts/efr.py --help
```

`taxref`, `decider`, `photos`, `controler`, `recalculer`, `migrer`, `valider`, `publier`, `rendre`, `journal`, `registre`. Une fiche fournie en entrée n'est jamais réécrite.

## Licences

- **Code et instructions** : licence MIT ([LICENSE](LICENSE)).
- **Faits** : non appropriables par le droit d'auteur ; rapportés avec leurs sources.
- **Contenus originaux** rédigés par le skill pour une fiche : droits éventuels de l'utilisateur qui les produit.
- **Contenus tiers** : chacun garde sa licence. `reutilisation_fiche` liste ce que tout export doit afficher (auteur ou producteur, titre, source stable, jeu et version, date, licence exacte et son lien quand la version est connue, modifications, périmètre).
- Le registre ([skills/fiche/config/ressources.json](skills/fiche/config/ressources.json)) indique pour chaque ressource ce qui a été lu, ce qui ne l'a pas été et ce qui reste à confirmer. Il ne constitue pas un avis juridique.

## Contribuer et contrôler

```
python3 -m pip install -r requirements-dev.txt
./ci.sh
```

`ci.sh` enchaîne format, lint, typage statique, validation du registre, tests et couverture avec seuils bloquants, analyse de sécurité du code et audit des dépendances. Les contributions passent par pull request ([CONTRIBUTING.md](CONTRIBUTING.md)).

## Contenu du dépôt

| Chemin | Rôle |
|---|---|
| `skills/fiche/SKILL.md` | Procédure suivie par Claude |
| `skills/fiche/efr/` | Règles et outils (Python, bibliothèque standard + jsonschema) |
| `skills/fiche/scripts/efr.py` | Point d'entrée unique des commandes |
| `skills/fiche/reference/` | Décisions, sources et registre commentés, enrichissement, méthode |
| `skills/fiche/schemas/` | Contrats JSON : fiche, candidature, affirmation, états, rapport d'exécution, registre, profil |
| `skills/fiche/config/` | Registre des ressources, table TAXREF, profils d'exemple |
| `tests/` | Cas de décision, non-régression, sécurité, publication, intégrations simulées, outils de mesure |
| `docs/` | Cadrage, architecture, contrat, révision (matrice, preuves juridiques), exemples |

Créé pour l'application Daffut et mis à disposition de toute personne souhaitant accéder à une expertise sourcée sur la faune française.
