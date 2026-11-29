# Démonstration de bout en bout — export commercial

Produite le 29 novembre 2026 par `tests/outils/demo.py`, avec le profil `skills/fiche/config/profil-commercial.exemple.json` (usage commercial, localisation plafonnée à la maille de 10 km).

## Ce qui a été fait

Pour chacune des 14 fiches :
1. migration au format 0.3, sans nouvelle recherche ;
2. relecture du texte brut de chaque document secondaire, puis contrôle de similarité tracé (empreinte du document et des affirmations) ;
3. pour les 11 fiches migrées, report du contrôle visuel des photos fait le 28 novembre 2026 sur la planche des candidates, critère par critère ;
4. recalcul, validation, export public, vérification de l'export, puis page HTML, dans un dossier neuf.

| Groupe | Contenu | Publiées |
|---|---|---|
| `migrees/` | les 10 fiches de l'essai (`docs/essais-10/`) et la Grenouille rousse (`docs/exemples/`) | 11 / 11 |
| `recherches/` | Hérisson, Mésange, Pipistrelle, recherchés à nouveau le 28/11/2026 | 3 / 3 |

Chaque dossier contient `fiche-publique.json` (le seul fichier à afficher) et `fiche.html` (page rendue depuis l'export public). `recherches/herisson/fiche.json` montre en plus le document de travail complet, avec les contenus non repris et leur motif.

`bilan.json` donne, par fiche, les contrôles exécutés, les écarts de validation et les temps mesurés.

## Ce que la démonstration montre

- **La garde de publication fonctionne.** Au premier passage, la fiche Lucane a été refusée : son contrôle de similarité a trouvé 3 phrases reprises de Wikipédia. Après réécriture, elle est publiée.
- **Les contenus non autorisés sont absents de l'export.** Par exemple, une valeur sous licence CC BY-NC dans le profil commercial, une source absente du registre, ou un site sous droits réservés.
- **Les obligations sont présentes** : attributions, partage à l'identique pour un texte adapté de Wikipédia, références conservées sans reprise.
- **Aucune localisation précise**, et aucun lien vers une observation iNaturalist quand l'espèce n'est pas déclarée non sensible.

## Ce qu'elle ne montre pas

- Ce n'est pas une nouvelle extraction pour les 11 fiches migrées : leurs valeurs datent des essais du 27 et du 28 novembre 2026.
- Les pages Wikipédia relues sont la version du 28 ou du 29 novembre 2026, pas forcément celle lue lors de l'extraction.
- Le contrôle visuel des photos a été fait par Claude ; il n'est pas une garantie d'identification.
