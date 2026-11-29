# Données et contenus tiers

La licence MIT de ce dépôt couvre uniquement le code et les instructions originales. Elle ne s'applique pas aux données que le skill consulte, qui gardent leurs propres licences.

| Ressource | Producteur | Licence | Présence dans le dépôt |
|---|---|---|---|
| TAXREF v18 (export officiel) | Muséum national d'Histoire naturelle (MNHN), PatriNat | Licence Ouverte 2.0 (Etalab) | Non incluse. Seules la table de correspondance des codes de statut (`outils/config/taxref-v18.json`, réexprimée dans `skills/expert-faune/references/methode.md`), recopiée de la documentation officielle (`statuts_note.csv`, `TAXREFv18.pdf`), et les comptages qui en sont tirés figurent ici. Source : MNHN & OFB, TAXREF v18, https://www.patrinat.fr |
| Catalogue of Life (via ChecklistBank) | Catalogue of Life | CC BY 4.0 | Non incluse, consultée à la demande |
| GBIF | Fournisseurs des jeux de données | Par enregistrement : CC0, CC BY ou CC BY-NC | Non incluse ; licence lue sur chaque enregistrement |
| Listes rouges, BDC Statuts, textes, médias | Producteurs respectifs | Selon la ressource | Non incluses ; conditions vérifiées avant tout usage |

Le skill rapporte des faits avec leurs sources ; il ne recopie pas de contenus tiers. Les constats sur les droits des ressources sont dans `skills/expert-faune/references/sources.md` (et, pour le code hors skill, `outils/config/ressources.json`).
