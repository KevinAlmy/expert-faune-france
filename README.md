# Expert faune de France

Une méthode d'expertise naturaliste, sous forme de skill pour une IA, sur la **faune sauvage de France métropolitaine**, Corse comprise, tous groupes animaux : vertébrés, invertébrés, poissons et faune marine.

Elle sert à :
- répondre à une question ponctuelle ;
- vérifier une affirmation ;
- identifier prudemment un animal ;
- comparer des espèces ;
- préparer une fiche ;
- définir un catalogue d'espèces.

Ce que fait la méthode :
- **Elle répond à la mesure de la demande.** Une question simple reçoit une réponse courte. Une fiche ou un export structuré ne sont produits que s'ils sont demandés.
- **Elle source ses réponses.** Elle distingue ce qui est établi, corroboré, incertain, contradictoire ou inconnu. Elle ne prétend jamais avoir lu ce qu'elle n'a pas lu, et n'invente ni valeur, ni référence, ni identifiant, ni licence.
- **Elle respecte les droits.** Une source publique n'est pas une licence. La réutilisation est décidée sans autorisation implicite, et la méthode ne déclare jamais une conformité juridique.
- **Elle protège la faune.** Aucun emplacement sensible n'est divulgué, et aucun conseil de dérangement n'est donné.

Le skill ne contient ni base de données, ni script obligatoire, ni compte, ni serveur, et ne fournit lui-même aucune collecte ni aucun stockage. Il utilise les capacités de l'environnement qui l'exécute (recherche, lecture de pages, lecture d'images). Cet environnement, par exemple le service d'IA, peut conserver ou journaliser des échanges selon ses propres conditions : le skill ne peut pas le garantir. Quand une capacité manque, il le dit.

## Installer

### Claude Code (environnement vérifié)

Vérifié avec Claude Code 2.1.332, en mode non interactif, avec le plugin chargé depuis une copie locale du dépôt :

```
claude --plugin-dir <dossier du dépôt>
```

Le skill lit ses fichiers de référence à la demande. Si Claude Code demande l'autorisation de lire les fichiers du plugin, acceptez-la : sans cela, le skill ne dispose que de ses consignes principales. Les évaluations l'ont confirmé.

L'installation par la place de marché des plugins (`/plugin marketplace add`, puis `/plugin install expert-faune-france@faune-france`) suppose que le dépôt soit accessible à l'utilisateur. Elle **n'a pas été vérifiée**, et aucune installation publique n'est promise pendant la phase actuelle.

### Autres environnements (non vérifiés)

Le skill n'est fait que de fichiers Markdown (`skills/expert-faune/`). Dans un environnement sans installation native, vous pouvez fournir `SKILL.md` comme instructions, puis les fichiers de `references/` selon le besoin. Aucune compatibilité native n'est promise hors de l'environnement vérifié.

## Utiliser

```
/expert-faune-france:expert-faune Le rouge-gorge reste-t-il en France l'hiver ?
/expert-faune-france:expert-faune Vérifie : « l'orvet est un petit serpent »
/expert-faune-france:expert-faune Fiche courte sur la Salamandre tachetée, surtout la reproduction
```

Le skill se déclenche aussi sans la commande, dès qu'une question porte sur la faune sauvage de France.

## Contenu du dépôt

| Chemin | Rôle |
|---|---|
| `skills/expert-faune/SKILL.md` | Instructions principales |
| `skills/expert-faune/references/` | Méthode détaillée, sources par domaine, droits et éthique, formes de réponse |
| `skills/expert-faune/examples/` | Exemples de réponses, pour 8 groupes animaux |
| `evaluations/` | Scénarios, grille, outil d'exécution et résultats versionnés |
| `tests/` | Contrôles de structure du skill (`test_skill.py`) |
| `docs/bilans/` | Bilans conservés sans contenu tiers (champs exclus en 2026) |
| `docs/SPECIFICATION-v1.0.md` | Spécification de la version 1.0 |
| `MIGRATION.md` | Éléments retirés ou conservés, et défauts connus du code retiré |

## Évaluations et contrôles

```
python3 -m pip install -r requirements-dev.txt
./ci.sh
python3 evaluations/executer.py evaluations/resultats/<date>
```

`ci.sh` vérifie la structure du skill, l'outil d'évaluation et le plugin. Il ne prouve ni la qualité scientifique ni la conformité juridique. `executer.py` fait passer les 34 scénarios au skill installé. Il consomme l'usage Claude du compte qui l'exécute : 91 exécutions ont coûté 16 $ le 29/11/2026. Résultats et jugement : `evaluations/resultats/`.

## Licences

- **Instructions et code** : licence MIT ([LICENSE](LICENSE)).
- **Contenus consultés** : chacun garde ses propres droits ([NOTICE.md](NOTICE.md)). La licence du skill ne s'y applique pas.
- Rien dans ce dépôt n'est un avis juridique.

## Versions et contributions

Journal : [CHANGELOG.md](CHANGELOG.md). Contributions par pull request : [CONTRIBUTING.md](CONTRIBUTING.md).

Créé pour l'application Daffut et mis à disposition de toute personne souhaitant accéder à une expertise sourcée sur la faune française.
