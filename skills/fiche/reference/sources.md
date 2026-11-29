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

`efr/controles.py` (commande `efr.py controler`) est un **détecteur de similarité, pas une validation juridique** :
- six mots identiques ne sont pas une frontière juridique : une suite de six mots repris du document est signalée et la valeur doit être réécrite ;
- la proximité de structure (part de triplets de mots communs ≥ 0,3) est une heuristique non calibrée : une valeur proche est marquée `texte_adapte` et porte les obligations de la licence du texte ;
- une paraphrase ou une traduction peut rester une adaptation protégée ; une expression factuelle commune peut être signalée sans être protégée.

La trace d'un contrôle relie le script et sa version, l'empreinte du document lu, les affirmations examinées (chemins et empreinte de leurs valeurs), le profil et le registre. La publication la recalcule : un contrôle absent, périmé (valeurs modifiées), vide (zéro affirmation) ou échoué bloque la publication ; un contrôle impossible est déclaré « non exécuté » avec son motif.

### Réutilisation : une décision par ressource et par usage

Le registre `config/ressources.json` (format 2, validé) décrit chaque ressource par **jeu d'origine** et par **portée** (faits, texte, données, images, sons) : licence ou autre fondement, attribution, modification, partage à l'identique, usage commercial, droits sur la base, conditions d'accès automatisé, pages officielles lues ou non lues. Une ressource n'est reconnue que par l'**hôte réel** de l'URL (exact, ou sous-domaine si le registre l'autorise), son **chemin** et son **DOI** ; aucun mot-clé (« article », « revue », « bulletin ») n'en tient lieu, et une licence n'est jamais étendue à tout un domaine. Les décisions sont décrites dans `decisions.md`, section « Réutilisation ».

Quelques champs prélevés dans chacune de milliers de fiches peuvent constituer une extraction répétée et systématique d'une base protégée (directive 96/9/CE, art. 7(5), texte non relu depuis l'environnement). C'est pourquoi une ressource sous droits réservés n'est **jamais** reprise automatiquement. Le **journal des usages** (`efr.py journal`) enregistre, dans l'outil de l'utilisateur, les jeux d'origine, versions, éléments et opérations de chaque fiche ; ses seuils ne produisent que des alertes de gestion. Rendre le skill sans état n'annule pas les actes d'extraction : le journal les trace.

### Wikipédia : ce qui s'applique réellement

- **Faits** (une taille, une date de ponte) : non protégés par le droit d'auteur. Les contributeurs renoncent aux droits sui generis **qu'ils détiennent** (conditions d'utilisation de Wikimedia, §7a : « Where you own Sui Generis Database Rights covered by CC BY-SA 4.0, you waive these rights ») ; cette renonciation ne couvre pas les droits de tiers (texte importé, citation d'un autre ouvrage).
- **Texte adapté** : un texte qui reprend l'expression protégée d'un article est un matériel adapté (CC BY-SA 4.0, §1) ; le périmètre dépend de l'œuvre adaptée, pas du découpage en champs JSON. Il porte attribution (lien vers la page et son historique, §7g des conditions ; §3(a) de la licence), mention de modification et licence CC BY-SA pour cette œuvre adaptée (§3(b)). Le partage à l'identique ne s'étend pas au logiciel ni aux faits.
- **Section 4 de la licence** (base qui reprend une part substantielle d'une base sous CC BY-SA) : ne s'applique qu'à des droits sui generis effectivement détenus et licenciés ; elle est à apprécier selon ces conditions réelles, pas présumée.
- **Images** : licence propre à chaque fichier (Commons).

### Ressources évaluées (registre du 28/11/2026)

| Ressource | Ce qui a été vérifié | Décision |
|---|---|---|
| TAXREF v18 | Licence Ouverte 2.0 annoncée par la documentation de l'export ; page Etalab non lue | Conditions (mention de la source et de la version), limitées à l'export identifié |
| Catalogue of Life (jeu 3LR) | API ChecklistBank : « cc by », version 2026-11-11 ; version de la licence non indiquée | Conditions ; les autres jeux de ChecklistBank ne sont pas couverts |
| GBIF, iNaturalist | Licence par jeu, observation ou média (le jeu iNaturalist RG sur GBIF est CC BY-NC 4.0) ; conditions générales non lues (403) | Licence de chaque élément ; aucune généralisation |
| Wikipédia, Wikidata, Commons | Conditions Wikimedia, Wikidata:Licensing, réutilisation Commons lus | Faits libres ; textes sous CC BY-SA ; données Wikidata CC0 ; images par fichier |
| BHL | Statut de droits par ouvrage | Licence de chaque ouvrage ; faits libres |
| BDC Statuts, sensibilité, DHFF (PatriNat) | Aucune licence affichée ; fondement « informations publiques » (CRPA, art. L321-1 et suivants, non relu) ; éléments compilés gardant les droits de leurs producteurs | Faits : conditions (mention de la source) ; données : indéterminées |
| Listes rouges France (UICN CF) | Mentions légales lues : photos et graphismes protégés | Catégories et critères : faits libres avec référence ; textes et photos : non repris |
| Liste rouge mondiale (UICN) | Conditions non lues (403) | Indéterminée |
| AVONET | DataCite : CC BY 4.0 (dépôt 10.6084/m9.figshare.16586228, v7) | Conditions (attribution) |
| AmphiBIO | DataCite : CC BY 4.0 (10.6084/m9.figshare.4644424, v4) | Conditions (attribution) |
| EltonTraits 1.0, PanTHERIA | DataCite : CC BY 3.0 US (collections figshare des articles d'*Ecology*) ; l'archive ESA indique « Copyright Authors » | Conditions (attribution) ; les deux mentions sont conservées |
| Publications identifiées par DOI | Faits non protégés ; texte selon la licence de l'article | Faits libres avec référence ; texte selon l'élément |
| Sites naturalistes sous droits réservés | Droits réservés | Jamais repris automatiquement ; référence conservée |
| OpenObs, ABC, OFB, SINP, Plazi | Non inscrits : à rattacher au jeu et au producteur exacts avant tout usage | Indéterminés |

Les preuves officielles lues (métadonnées DataCite, Crossref, ChecklistBank, GBIF) sont conservées dans `docs/revision/preuves-juridiques/`. Accès aux sites Wikimedia : User-Agent descriptif avec contact (`ExpertFauneFranceBot`), requêtes en série, recul en cas de refus ; aucune protection anti-robots contournée.

### Références juridiques

Lues : conditions d'utilisation de Wikimedia (§7) ; CC BY-SA 4.0 et CC BY 4.0 (§1 à §4, §8) ; Wikidata:Licensing ; Commons:Reusing content outside Wikimedia ; politique User-Agent de Wikimedia et API:Etiquette ; BHL « Copyright and Reuse » ; mentions légales d'uicn.fr ; métadonnées DataCite et Crossref citées ci-dessus.
Non lues (accès automatisé refusé) : directive 96/9/CE (EUR-Lex), CRPA (Légifrance), conditions d'iNaturalist, de GBIF, du Catalogue of Life et de la Liste rouge mondiale, Licence Ouverte (Etalab), Plazi. Les règles qui s'y appuient restent marquées « à confirmer » dans le registre. Rien de ce document n'est un avis juridique.

## Photos

Candidates collectées par `efr.py photos` (`efr/photos.py`), classées par qualité : photos primées de Wikimedia Commons (*Featured*, *Valued*, *Quality images*) de la catégorie reliée à l'élément Wikidata de l'espèce, puis observations iNaturalist « qualité recherche » les plus appréciées. Chaque candidate porte sa licence (sans version inventée), son auteur, ses dimensions et un **indice** d'identité (`indice_fort` ou `indice`, jamais une garantie). La décision est automatique (`decisions.md`, « Photos »), après un contrôle visuel détaillé critère par critère ; les licences ND sont exclues par politique de simplicité (un redimensionnement purement technique reste permis par les licences CC 4.0, §2(a)(4), mais un recadrage est une adaptation). Les banques d'images (Unsplash, Pexels, Pixabay) ne sont pas utilisées : licences propres à chaque site et espèce non identifiée.

## Origine des preuves

Plusieurs portails diffusent les mêmes jeux (INPN, BDC, UICN, GBIF, OpenObs, iNaturalist). Enregistrer le producteur et le jeu d'origine, et les identifiants d'origine des observations, pour ne compter chaque preuve qu'une fois. Le Catalogue of Life et ChecklistBank sont deux accès au même contenu : consigner le jeu et sa version.

Une indisponibilité déclenche la recherche d'une autre voie autorisée ; elle n'efface rien de ce qui était déjà étayé.
