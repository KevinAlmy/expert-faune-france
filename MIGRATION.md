# Migration 0.x → 1.0 : rupture de périmètre

La version 1.0.0 applique la spécification « Skill Expert faune de France » v1.0 du 28 novembre 2026 (`docs/SPECIFICATION-v1.0.md`).

Le skill devient une **méthode d'expertise** utilisable par une IA :
- sans script obligatoire ;
- sans base de données ;
- sans format imposé ;
- sans publication.

Les versions 0.x étaient une chaîne de production de fiches. Cette chaîne a été inventoriée, puis réexprimée en règles de méthode ou déplacée hors du skill. Rien n'a été effacé : l'historique Git est conservé, et le code déplacé garde tous ses tests.

**Le déplacement du code ne corrige pas ses défauts.** Les limites connues de `outils/efr` restent celles du rapport `docs/historique-0.x/revision/RAPPORT.md` (§ 6). Un projet qui réutilise ce code doit les traiter.

## Ce que devient chaque élément

Légende :
- **Conservé** : reste dans le skill, éventuellement réécrit.
- **Réexprimé** : la règle est désormais écrite dans la méthode, en langage naturel, et le code reste disponible comme référence.
- **Déplacé** : sort du skill, vers `outils/` ou vers l'outil qui consomme le skill.
- **Retiré** : n'a plus d'équivalent.

### Instructions du skill

| Avant (0.x) | Après (1.0) | Statut |
|---|---|---|
| `skills/fiche/SKILL.md` : procédure en 8 étapes, commandes `efr.py`, fiche JSON et HTML obligatoires | `skills/expert-faune/SKILL.md` : mission, capacités, 8 règles absolues, méthode courte, réponse proportionnée | Conservé et réécrit ; commandes et formats imposés retirés |
| `reference/methode.md` | `references/methode.md` : taxon, présence, codes TAXREF, noms, preuves, contradictions, états, identification | Conservé et enrichi |
| `reference/decisions.md` (tableaux de décision du code) | Règles réexprimées dans `references/methode.md` et `references/droits-et-ethique.md` ; version d'origine dans `outils/REGLES-0.x.md` | Réexprimé |
| `reference/sources.md` | `references/sources.md` : sources par domaine, constats datés sur les droits, références juridiques lues et non lues | Conservé et réécrit |
| `reference/enrichissement.md` (11 familles de la fiche) | `references/formats.md` : rubriques de fiche adaptées à la demande, autres formes de réponse | Réexprimé |
| — | `references/droits-et-ethique.md` | Nouveau |
| — | `examples/` : 8 exemples, 8 groupes animaux | Nouveau |

### Code du paquet `efr` (désormais `outils/efr`)

| Module | Rôle | Statut et destination |
|---|---|---|
| `admission.py`, `preuves.py`, `contextes.py`, `affirmations.py` | Admission, corroboration, compétence, contextes, unités | Réexprimé dans `methode.md` ; code de référence dans `outils/` |
| `reutilisation.py`, `registre.py`, `licences.py`, `profils.py`, `config/ressources.json`, profils d'exemple | Décision de réutilisation par ressource et par usage | Réexprimé dans `droits-et-ethique.md` et `sources.md` ; code et registre dans `outils/`, à reprendre par un consommateur |
| `diffusion.py` | Décision des photos et du grain de localisation | Réexprimé dans `droits-et-ethique.md` (§ 6 et 7) ; code dans `outils/` |
| `config/taxref-v18.json` | Table des codes de présence | Réexprimé dans `methode.md` (§ 2) ; fichier dans `outils/config/` |
| `taxref.py` | Téléchargement et lecture de l'export TAXREF | Déplacé : collecte et téléchargement de bases (spécification § 4) |
| `photos.py` | Collecte de photos candidates sur Commons et iNaturalist | Déplacé : collecte ; la sélection de photos n'est plus imposée |
| `publication.py`, `html.py`, `validation.py`, `controles.py`, `schemas/*.json` | Export public, page HTML, validation de format, traces de contrôle | Déplacé : publication et format applicatif |
| `journal.py`, `migration.py`, `dossier.py` | Journal des usages, migration de fiches, dossiers de décision | Déplacé : persistance et migrations d'une base |
| `reseau.py`, `fichiers.py`, `erreurs.py`, `texte.py` | Réseau sûr, écritures atomiques, erreurs, normalisation | Déplacé : infrastructure d'un consommateur |
| `cli.py`, `scripts/efr.py` | Commandes | Déplacé |

### Tests, outils et documentation

| Avant | Après | Statut |
|---|---|---|
| `tests/` : 152 tests du paquet, dont les 40 cas de décision et les non-régressions D1 à D26 | Inchangés, ils testent `outils/efr` | Conservé |
| — | `tests/test_skill.py` : structure du skill (liens, absence de script obligatoire, de marque applicative, de validation humaine imposée, couverture des groupes) | Nouveau |
| — | `evaluations/` : 15 scénarios, outil d'exécution sur le skill installé, résultats versionnés | Nouveau |
| `tests/outils/` | `tests/mesures/` (mesure de lots de fiches, échantillon, démonstration) | Conservé, outils de développement |
| `docs/ARCHITECTURE.md`, `docs/CONTRAT.md` | `outils/ARCHITECTURE.md`, `outils/CONTRAT.md` | Déplacé avec le code qu'ils décrivent |
| `docs/cadrage-v0.7.md`, `docs/essais-10/`, `docs/exemples/`, `docs/demonstration/`, `docs/revision/`, `docs/contre-analyse/` | `docs/historique-0.x/` | Conservé comme historique |

### Retiré du skill (spécification § 4)

- Commandes obligatoires et dépendance à Python et à `jsonschema`.
- Fiche JSON, page HTML et export public imposés.
- Dossiers de sortie et identifiants de fiche.
- Journal des usages et profils de projet.
- Collecte de photos et sélection imposée.
- Téléchargement de TAXREF.

Tout cela reste disponible dans `outils/`.

## Pour un utilisateur de la version 0.x

- **Commande à utiliser** : `/expert-faune-france:expert-faune` remplace `/expert-faune-france:fiche`.
- **Fiche structurée** : il faut la demander explicitement, et le format se convient avec le skill. Les fiches 0.x restent lisibles ; `outils/scripts/efr.py migrer` les convertit au format 0.3.
- **Outil qui produisait des fiches en série** : il doit reprendre les composants de `outils/` dont il a besoin, avec leurs tests et leurs limites connues. Le skill ne sert plus que de référence de méthode, dans une version explicitement fixée.
