# Contrat entre le skill et l'outil qui l'utilise

Le skill est sans état durable : il extrait, vérifie et remet. Tout ce qui doit durer appartient à l'outil de l'utilisateur, par exemple une application, un tableur ou un dépôt. Ce contrat dit qui fait quoi.

## Ce que le skill garantit

- **Une fiche au format courant**, validée par schéma et par invariants. Elle n'est publiée que si les contrôles exigés sont exécutés, à jour et réussis, ou déclarés non exécutés avec leur motif.
- **Un export public** (`fiche-publique.json`) qui ne contient que des contenus autorisés pour le profil fourni, avec leurs obligations (`reutilisation_fiche`), et aucune localisation précise.
- **Des rattachements versionnés** (`identite.identifiants_externes` : TAXREF CD_NOM/CD_REF et version, Catalogue of Life et version, GBIF), les synonymes, et les désaccords entre référentiels.
- **Les usages de la fiche** (`execution.usages` via `efr.py journal`) : jeux d'origine, versions, éléments, opérations.
- **Aucune écriture hors du dossier de sortie neuf**, et jamais sur une fiche fournie.

## Ce que l'outil de l'utilisateur prend en charge

| Sujet | Responsabilité de l'outil |
|---|---|
| **Identité** | Garder un identifiant interne pérenne. Pour une nouvelle extraction, rapprocher d'abord par les rattachements (CD_REF et version, identifiant Catalogue of Life, synonymes) avant de créer une fiche : un identifiant TAXREF ou COL est un rattachement, pas une clé de dédoublonnage aveugle. En cas de scission ou de fusion signalée par le skill, appliquer les règles « Noms » de `decisions.md`. |
| **Historique** | Fournir la fiche existante au skill pour une mise à jour : les remplacements sont décidés par contexte et inscrits dans `historique_valeurs`. Conserver les versions successives. |
| **Usages** | Tenir le journal des usages (`efr.py journal ajouter --journal usages.jsonl --fiche fiche.json`), en ajout seul et verrouillé. Le relire avec `efr.py journal cumul`. Les alertes de seuil sont des indicateurs de gestion, pas des autorisations. |
| **Publication** | N'afficher que `fiche-publique.json`, avec les attributions de `reutilisation_fiche`. Remplacer l'export publié de façon atomique. |
| **Reprise et différentiel** | Relancer le skill avec la fiche fournie quand un déclencheur survient : nouvel export TAXREF, nouvelle publication, champ incertain ou contradictoire, source redevenue accessible. Ne pas relancer toutes les espèces à chaque vérification. |
| **Concurrence** | Une seule extraction à la fois par espèce. Le journal est verrouillé ; les fiches sont remplacées de façon atomique. |
| **Profil** | Fournir un `profil-projet.json` valide. Sans profil, le profil prudent (usage commercial supposé) s'applique. |

## Limites assumées

Le cumul des fichiers présents dans un dossier ne suffit pas à représenter l'historique des extractions ni à gérer la concurrence : c'est le rôle du journal et de l'outil.

Le skill ne garantit ni l'exactitude biologique de toutes les valeurs, ni la conformité juridique d'un usage. Il documente ses décisions et ses incertitudes pour que l'outil et ses responsables puissent en juger.
