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

Le skill ne contient ni base de données, ni script obligatoire, ni compte, ni serveur. Il utilise les capacités de l'environnement qui l'exécute (recherche, lecture de pages, lecture d'images). Quand l'une d'elles manque, il le dit.

## Installer

### Claude Code (environnement vérifié)

Vérifié avec Claude Code 2.1.332 en mode non interactif, plugin chargé depuis le dossier du dépôt (`claude --plugin-dir <dossier>`).

```
/plugin marketplace add KevinAlmy/expert-faune-france
/plugin install expert-faune-france@faune-france
```

L'installation depuis la place de marché GitHub suit la procédure standard des plugins. Elle n'a pas encore été vérifiée de bout en bout, car la version 1.0 n'est pas encore sur la branche principale.

Le skill lit ses fichiers de référence à la demande. Si Claude Code demande l'autorisation de lire les fichiers du plugin, acceptez-la, sinon le skill ne dispose que de ses consignes principales.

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
| `tests/` | Structure du skill (`test_skill.py`) et tests du code de `outils/` |
| `outils/` | Code des versions 0.x (paquet `efr`), **hors du skill** : référence pour un consommateur et outils de développement |
| `docs/SPECIFICATION-v1.0.md` | Spécification de la version 1.0 |
| `docs/historique-0.x/` | Cadrage, essais, révisions et démonstrations des versions 0.x |
| `MIGRATION.md` | Ce que chaque élément des versions 0.x est devenu |

## Évaluations et contrôles

```
python3 -m pip install -r requirements-dev.txt
./ci.sh
python3 evaluations/executer.py evaluations/resultats/<date>
```

`ci.sh` vérifie la structure du skill et le code de `outils/` : format, lint, typage, tests, couverture, sécurité et dépendances. `executer.py` fait passer les scénarios d'évaluation au skill installé. Il consomme l'usage Claude du compte qui l'exécute.

## Licences

- **Instructions et code** : licence MIT ([LICENSE](LICENSE)).
- **Contenus consultés** : chacun garde ses propres droits ([NOTICE.md](NOTICE.md)). La licence du skill ne s'y applique pas.
- Rien dans ce dépôt n'est un avis juridique.

## Versions et contributions

Journal : [CHANGELOG.md](CHANGELOG.md). Contributions par pull request : [CONTRIBUTING.md](CONTRIBUTING.md).

Créé pour l'application Daffut et mis à disposition de toute personne souhaitant accéder à une expertise sourcée sur la faune française.
