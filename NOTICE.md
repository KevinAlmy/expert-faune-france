# Données et contenus tiers

La licence MIT de ce dépôt couvre uniquement le code et les instructions originales. Elle ne s'applique pas aux données que le skill consulte, qui gardent leurs propres licences.

| Ressource | Producteur | Licence | Présence dans le dépôt |
|---|---|---|---|
| TAXREF v18 (export officiel) | Muséum national d'Histoire naturelle (MNHN), PatriNat | Licence Ouverte 2.0 (Etalab) | Non incluse. Seules la table de correspondance des codes de statut (`skills/fiche/config/taxref-v18.json`), recopiée de la documentation officielle (`statuts_note.csv`, `TAXREFv18.pdf`), et les comptages qui en sont tirés figurent ici. Source : MNHN & OFB, TAXREF v18, https://www.patrinat.fr |
| Catalogue of Life (via ChecklistBank) | Catalogue of Life | CC BY 4.0 | Non incluse, consultée à la demande |
| GBIF | Fournisseurs des jeux de données | Par enregistrement : CC0, CC BY ou CC BY-NC | Non incluse ; licence lue sur chaque enregistrement |
| Listes rouges, BDC Statuts, textes, médias | Producteurs respectifs | Selon la ressource | Non incluses ; conditions vérifiées avant tout usage |

Les fiches produites par le skill portent, pour chaque information, sa source, son origine et la décision de réutilisation qui s'y applique ; les obligations à reporter dans un export sont rassemblées dans `reutilisation_fiche`. Le détail des ressources, de leurs licences et des pages officielles lues est dans `skills/fiche/config/ressources.json` et `skills/fiche/reference/sources.md`.
