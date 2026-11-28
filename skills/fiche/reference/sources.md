# Sources

Cadrage v0.7, section 8. Un skill n'a pas d'accès réseau propre : il consulte ce que l'environnement qui l'exécute autorise. Chaque exécution déclare les sources réellement consultées et les indisponibilités.

## Où chercher selon la question

| Question | Source prioritaire | Remarque |
|---|---|---|
| Nom de l'espèce | TAXREF (export local), puis Catalogue of Life (ChecklistBank) ou référentiel du groupe | Un identifiant officiel n'a pas besoin d'être confirmé ailleurs |
| Présence sauvage en métropole | Colonne `FR` de TAXREF, atlas, publication originale, occurrence remontée à son origine | Un catalogue mondial ne suffit pas |
| Protection juridique | Texte officiel en vigueur (Légifrance, EUR-Lex) | Jamais déduite de la menace |
| Risque de disparition | Évaluation Liste rouge datée et territorialisée | Territoire, population, date |
| Biologie, comportement, milieux | Publication scientifique, atlas, synthèse spécialisée aux références vérifiées | Stade, population, saison, unités |
| Restriction de diffusion d'une localisation | Règle du producteur et règle territoriale | Une règle régionale ne vaut pas partout |

## Sources secondaires (Wikipédia et sites naturalistes)

Les sources secondaires relaient un autre ouvrage. Elles sont consultées pour **tous** les champs utiles, en plus des sources de référence, et jamais écartées d'office : chaque valeur est comparée par contexte et par compétence (`decisions.md`, « Champs »). Une information lue sur une source secondaire est enregistrée comme telle :

- `source` et `url` : le document effectivement consulté ; `nature_source: "secondaire"` ;
- `origine` : l'ouvrage cité par ce document pour cette valeur (`reference_citee: false` s'il n'en cite aucun) ;
- `ouvrage_consulte` : vrai seulement si l'ouvrage cité a été lu pendant l'extraction ; `verification_originale` : `soutenue`, `partielle`, `non_soutenue` ou `non_verifiee` ;
- `passage` : localisation (section, paragraphe), empreinte SHA-256 du texte consulté, révision ;
- `limites` : ce qui restreint la portée de la valeur.

La présence d'une référence bibliographique ne permet jamais de déclarer l'information vérifiée dans l'ouvrage original. Quand l'ouvrage original peut lever une incertitude, chercher à y accéder par une voie autorisée (accès ouvert, HAL, BHL selon les droits de l'ouvrage, OpenAlex) ; en cas d'échec, garder l'information secondaire avec sa limite, et continuer les autres champs.

### Similarité textuelle

`scripts/reformulation.py` est un **détecteur de similarité**, pas une garantie juridique. Il signale toute suite d'au moins six mots identiques au document consulté (la valeur est alors réécrite) et mesure la proximité de structure : une valeur proche est marquée `texte_adapte` et porte les obligations de la licence du texte (attribution, mention de modification, partage à l'identique). Une reformulation peut rester une adaptation protégée ; une courte expression factuelle peut au contraire être librement utilisable. Le contrôle porte sur le texte complet et brut du document consulté et sa trace est enregistrée (`--enregistrer`).

### Réutilisation : une décision par ressource et par usage

Le registre `config/ressources.json` décrit chaque ressource par **jeu d'origine** (le même jeu diffusé par plusieurs sites reste un seul jeu) et par portée (faits, texte, données, images, sons) : licence ou autre fondement, attribution, modification, partage à l'identique, usage commercial, droits sur la base, conditions d'accès automatisé, date de vérification et pages réellement lues. `decider.decider_reutilisation` en tire, pour chaque contenu, une décision motivée :

| Politique de la ressource | Décision |
|---|---|
| `libre` (domaine public, CC0, faits sans droit de base opposable) | Contenu repris |
| `conditions` (Licence Ouverte, CC BY, CC BY-SA, informations publiques) | Contenu repris ; obligations portées par la fiche et ses exports |
| `reference_seulement` (droits réservés sur la base) | Contenu repris seulement si le cumul des prélèvements dans ce jeu, sur l'ensemble des fiches de l'utilisateur, reste sous le seuil fixé par son profil (0 par défaut) ; sinon référence conservée, autre source recherchée |
| `indeterminee` | Référence conservée, contenu non repris, autre source recherchée, réexamen |
| Droits fixés par élément (fichier Commons, photo iNaturalist, jeu GBIF, ouvrage BHL) | Licence de l'élément : NC refusée en profil commercial ; ND refusée si le contenu est adapté ou recadré |

Quelques champs prélevés dans chacune de milliers de fiches peuvent constituer une extraction répétée et systématique d'une base protégée (directive 96/9/CE, art. 7(5)). Le skill ne garde rien : c'est l'outil de l'utilisateur qui additionne les prélèvements (`obligations.py cumul <dossier>`) et les fournit à l'exécution suivante (`--cumul`).

### Wikipédia : ce qui s'applique réellement

- **Faits** (une taille, une date de ponte) : non protégés par le droit d'auteur ; les contributeurs renoncent à leurs droits sui generis sur les bases couverts par CC BY-SA 4.0 (conditions d'utilisation de Wikimedia, §7a : « Where you own Sui Generis Database Rights covered by CC BY-SA 4.0, you waive these rights »). Reprendre des faits de Wikipédia n'impose donc pas la CC BY-SA à la base de fiches. La citation reste une bonne pratique.
- **Texte adapté** (une description reformulée trop près du texte) : c'est un matériel adapté au sens de CC BY-SA 4.0 (§1). Il porte attribution (lien vers la page, §7g des conditions Wikimedia ; §3(a) de la licence), mention de la modification et licence CC BY-SA pour **ce texte** (§3(b)), pas pour le reste de la fiche.
- La clause §4 de la licence (une base qui reprend une part substantielle d'une base sous CC BY-SA devient matériel adapté) ne joue que pour des droits sui generis effectivement détenus ; ceux des contributeurs sont renoncés. Un profil peut fixer `seuil_part_substantielle` pour être alerté par prudence.
- **Images** : chacune a sa propre licence (Commons).

### Ressources évaluées

| Ressource | Statut vérifié le 28/11/2026 | Usage |
|---|---|---|
| Wikipédia, Wikidata, Commons | Conditions Wikimedia lues ; Wikidata CC0 ; Commons : licence par fichier, sans garantie de la Fondation | Faits libres ; texte adapté sous obligations ; images selon leur licence |
| BHL | Droits fixés ouvrage par ouvrage : domaine public, ou sous droits et presque toujours CC BY-NC-SA 4.0 | Selon l'ouvrage : en profil commercial, seuls les ouvrages du domaine public sont repris |
| AVONET (oiseaux) | Article sous CC BY ; licence du dépôt de données non lue (figshare protégé contre les robots) | Indéterminé : référence et piste ; à reprendre quand la licence du dépôt est lue |
| AmphiBIO (amphibiens) | Dépôt non lu (figshare protégé contre les robots) | Indéterminé |
| EltonTraits 1.0 (régime des oiseaux et mammifères) | « Copyright Authors », aucune licence ouverte (archive ESA) | Référence seulement ; aide à cibler les publications d'origine |
| PanTHERIA (mammifères) | « Copyright Authors », aucune licence ouverte (archive ESA) | Référence seulement |
| Sites naturalistes sous droits réservés | Droits réservés | Référence seulement (cumul sous le seuil du profil) |

Exclus : contenus payants ou derrière un compte, réseaux sociaux, sites qui interdisent la collecte automatisée ; aucune protection anti-robots n'est contournée. Accès aux sites Wikimedia : User-Agent descriptif avec contact (`ExpertFauneFranceBot/0.1 (https://github.com/KevinAlmy/expert-faune-france)`), requêtes en série, recul en cas de refus.

### Références juridiques consultées

Lues le 28/11/2026 : conditions d'utilisation de Wikimedia (§7) ; licences CC BY-SA 4.0 et CC BY 4.0 (textes juridiques, §1 à §4 et §8) ; Wikidata:Licensing ; Commons:Reusing content outside Wikimedia ; politique User-Agent de Wikimedia et API:Etiquette ; page « Copyright and Reuse » de BHL ; métadonnées de licence du Catalogue of Life (API ChecklistBank) et du jeu iNaturalist sur GBIF ; pages des archives ESA d'EltonTraits et PanTHERIA.
Non lues (accès automatisé refusé) : directive 96/9/CE sur EUR-Lex, Code des relations entre le public et l'administration sur Légifrance, conditions d'iNaturalist, de GBIF et du Catalogue of Life, Licence Ouverte sur le site d'Etalab, dépôts figshare d'AVONET et d'AmphiBIO, Plazi. Les règles qui s'y appuient restent marquées « à confirmer » dans le registre.

## Photos

But : deux belles photos par espèce, une en paysage et une en portrait (`scripts/photos.py`, étape 4 bis de `SKILL.md`).

| Source | Pourquoi | Licence | Identification de l'espèce |
|---|---|---|---|
| Wikimedia Commons : *Featured pictures*, *Valued images*, *Quality images* de la catégorie de l'espèce | Photos primées ou validées par des jurys (qualité technique, valeur d'illustration) | Par fichier : CC0, domaine public, CC BY, CC BY-SA le plus souvent | Catégorie Commons reliée à l'élément Wikidata vérifié par le nom scientifique |
| Wikidata, image principale (P18) | Image choisie pour représenter l'espèce | Celle du fichier Commons | Élément Wikidata vérifié par le nom scientifique |
| iNaturalist, observations « qualité recherche » classées par favoris | Grand choix, photos récentes, souvent en milieu naturel | Par photo ; seules CC0, CC BY, CC BY-SA (et NC sans usage commercial) sont demandées | Espèce validée par plusieurs observateurs |

Le contrôle visuel est obligatoire : les photos les plus appréciées ne sont pas toujours des portraits de l'animal (animal tenu en main, proie, cadrage lointain).

**Banques d'images (Unsplash, Pexels, Pixabay)** : non utilisées en V1.
- Les photos y sont souvent très belles et utilisables commercialement sans crédit obligatoire. Elles sont sous les licences propres à chaque site, pas sous Creative Commons. Ces licences interdisent notamment de constituer une collection qui concurrencerait le service.
- Mais l'espèce n'y est pas identifiée : les mots-clés disent « grenouille » ou « lézard », sans validation. Le risque d'une mauvaise espèce sur la fiche est élevé.
- Leur API demande une clé personnelle, et Unsplash impose d'afficher les images depuis ses serveurs.
- Elles pourront être ajoutées en dernier recours, avec le contrôle visuel et une mention « identification non vérifiée ».



État constaté lors de la construction du skill (27/11/2026). À revérifier à chaque usage.

| Source | Accès | Licence | État constaté |
|---|---|---|---|
| TAXREF v18, export officiel | `https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip` (empreinte dans `config/taxref-v18.json`) | Licence Ouverte 2.0 (Etalab) | Téléchargé et vérifié |
| TAXREF, service web (`taxref.mnhn.fr/api`) | API documentée | Licence Ouverte 2.0 | Refuse les accès automatisés (protection anti-robots) : ne pas contourner ; utiliser l'export |
| Catalogue of Life via ChecklistBank | `https://api.checklistbank.org/` (jeu `3LR`) | CC BY 4.0 | Accessible ; version 2026-11-11 constatée |
| GBIF (occurrences, noms) | `https://api.gbif.org/v1/` | Par enregistrement : CC0, CC BY, CC BY-NC | Accessible ; licence à lire sur chaque enregistrement |
| GBIF, copie de TAXREF (jeu `0e61f8fe-7d25-4f81-ada7-d970bbb2c6d6`) | API GBIF | CC BY 4.0 | Ancienne (03/2025), **sans statut de présence** : identité seulement |
| INPN, OpenObs, BDC Statuts | Sites et exports PatriNat | Selon la ressource | Hors ligne fin novembre 2026 (incident de sécurité signalé par le mainteneur) ; BDC disponible en export sur la page PatriNat (licence à vérifier avant usage) |
| Listes rouges (UICN France, régionales, mondiale) | Sites des évaluateurs | À vérifier par ressource | Non vérifié : conditions de réutilisation à contrôler avant reprise |
| iNaturalist | Directement ou via GBIF | Observations et médias sous licences distinctes | Non vérifié directement ; via GBIF, dédupliquer par identifiant d'origine |
| Atlas de la biodiversité communale (ABC) | Rapports et jeux des producteurs | Selon le producteur | Piste documentaire : une fiche de projet ne prouve rien sur une espèce |
| Littérature (HAL, revues) | API HAL, sites des revues | Selon l'éditeur | Lire le contenu avant toute affirmation |

## Origine des preuves

Plusieurs portails diffusent les mêmes jeux (INPN, BDC, UICN, GBIF, OpenObs, iNaturalist). Enregistrer le producteur et le jeu d'origine, et les identifiants d'origine des observations, pour ne compter chaque preuve qu'une fois. Le Catalogue of Life et ChecklistBank sont deux accès au même contenu : consigner le jeu et sa version.

Une indisponibilité déclenche la recherche d'une autre voie autorisée ; elle n'efface rien de ce qui était déjà étayé.
