# Expert faune de France — résumé du projet pour contre-analyse

Document du 28 novembre 2026, rédigé pour une relecture critique externe. Il accompagne le dossier de code (`02-CODE-DU-SKILL.md`) et le prompt d'analyse (`03-PROMPT-CONTRE-ANALYSE.md`). Dépôt : `KevinAlmy/expert-faune-france`, branche `claude/skill-v0.1`, pull request n° 1 (non fusionnée).

## 1. Le projet en bref

**Expert faune de France** est un *skill* Claude Code, c'est-à-dire un ensemble d'instructions, de règles exécutables et de scripts que Claude suit quand on lui demande une fiche d'espèce. On lui demande un animal de la faune sauvage de France métropolitaine (Corse comprise), éventuellement avec des critères. Il **extrait et vérifie** le maximum d'informations sourcées, puis **remet** une fiche : `fiche.json`, données structurées, et `fiche.html`, page lisible.

Principes retenus :
- **Aucun stockage par le skill.** Il ne tient ni base, ni index, ni compteur. L'utilisateur conserve ses fiches dans son propre outil, choisit les données qu'il garde et valide les photos.
  - Premier utilisateur prévu : l'application mobile **Daffût**, appli de photographie animalière, potentiellement commerciale.
  - Le skill est destiné à être publié et réutilisé par d'autres.
- **Décisions entièrement automatiques pendant l'extraction.** Quand les preuves manquent : candidature, abstention ou champ qualifié (incertain, contradictoire), avec motif. Seule la **validation des photos** revient à l'humain, dans l'outil de l'utilisateur.
- **Identité et présence d'abord.** TAXREF v18 (référentiel national, MNHN-PatriNat, Licence Ouverte 2.0), avec une table de décision par code de présence. Une admission hors TAXREF est possible si l'identité et la présence sauvage sont étayées. Sinon, le skill rend une candidature.
- **Une preuve par information**, et **11 familles** d'informations à enrichir :
  - reconnaissance, répartition, habitats, alimentation, reproduction ;
  - développement, comportements, activité, interactions ;
  - conservation, observation respectueuse.
- **Licences** : MIT pour le code et les instructions. Les contenus repris gardent leurs propres licences et obligations.

## 2. Historique des étapes

| Étape | Contenu |
|---|---|
| Cadrage v0.4 → v0.7 | Méthode écrite, relue plusieurs fois (dont par ChatGPT), puis passage à « extraction sans stockage » |
| Version 0.1 du skill | TAXREF local vérifié par empreinte ; règles exécutables (`decider.py`) ; schémas JSON ; 21 cas de test ; essais réels (Grenouille rousse en fiche, Grenouille des bois en candidature) |
| Sources de complément | Ajout de Wikipédia et de sites naturalistes pour les champs vides ; reformulation obligatoire avec un contrôle « 6 mots identiques » |
| Essai sur 10 espèces | Hérisson, Pipistrelle, Mésange charbonnière, Lézard des murailles, Salamandre tachetée, Brochet, Lucane, Machaon, Escargot de Bourgogne, Écrevisse à pattes blanches ; rapport soumis à ChatGPT |
| Photos | Une photo paysage et une photo portrait par espèce, sous licence réutilisable, puis passage à des **propositions** (jusqu'à 3 par orientation, une recommandée) validées par l'utilisateur |
| Révision après la relecture de ChatGPT | Objet de ce document (sections 3 à 6) |

## 3. Ce que la relecture de ChatGPT a demandé, et ce qui a été fait

### 3.1 Règles de réutilisation

- **Registre des ressources** (`config/ressources.json`) :
  - une entrée par **jeu d'origine** : le même jeu diffusé par plusieurs sites reste un seul jeu ;
  - une description par **portée** : faits, texte, données, images, sons ;
  - pour chaque portée : licence ou autre fondement, attribution, modification, partage à l'identique, usage commercial, droits sur la base, conditions d'accès automatisé, date de vérification, et **pages officielles réellement lues ou non lues**.
- **Décision motivée par ressource et par usage** (`decider.decider_reutilisation`). Elle remplace l'ancienne catégorie « usage ponctuel ». Politiques possibles :
  - `libre` ;
  - `conditions` ;
  - `reference_seulement` : contenu repris seulement si le **cumul des prélèvements dans ce jeu**, sur l'ensemble des fiches de l'utilisateur, reste sous un seuil du profil, fixé à 0 par défaut ;
  - `indeterminee` : contenu non repris, référence conservée, autre source recherchée.
- **Droits par élément**, quand ils varient d'un élément à l'autre : fichier Commons, photo iNaturalist, jeu GBIF, ouvrage BHL. Une licence NC est refusée en profil commercial, une licence ND est refusée si le contenu est adapté ou recadré.
- **Prélèvements cumulés** : chaque fiche compte ses prélèvements par jeu (`execution.prelevements`). L'outil de l'utilisateur les additionne (`obligations.py cumul`) et les fournit à l'exécution suivante (`--cumul`). Le skill, lui, ne garde rien.
- **Profil commercial** (`config/profil-commercial.exemple.json`).
- **Obligations portées par les exports** (`obligations.py`, bloc `reutilisation_fiche`) : attributions et crédits, mentions de modification, contenus en partage à l'identique, contenus non commerciaux, références conservées sans reprise. `valider.py` **refuse** une fiche dont un contenu repris n'a pas son attribution dans l'export.
- **Wikipédia corrigé.** La version précédente affirmait qu'une part importante reprise de Wikipédia imposait la CC BY-SA à toute la base : c'était faux et c'est corrigé.
  - Les faits ne sont pas protégés par le droit d'auteur.
  - Les contributeurs renoncent à leurs droits sui generis sur les bases. Citation des conditions d'utilisation de Wikimedia, §7a : « Where you own Sui Generis Database Rights covered by CC BY-SA 4.0, you waive these rights. »
  - Un **texte adapté** reste un matériel adapté au sens de CC BY-SA 4.0 : attribution, mention de modification et partage à l'identique pour **ce texte seulement**.
- **Contrôle des six mots requalifié** : c'est un **détecteur de similarité**, pas une garantie juridique.
  - Il mesure aussi la proximité de structure, en part de triplets de mots communs.
  - Une valeur proche est marquée `texte_adapte` et porte les obligations de la licence du texte.

### 3.2 Preuves représentées honnêtement

Chaque affirmation distingue :
- le **document consulté** (`source`, `url`, `nature_source` : primaire, synthèse ou secondaire) ;
- l'**ouvrage cité** par ce document (`origine`, `reference_citee`) ;
- si cet ouvrage a été **lu** (`ouvrage_consulte`, `verification_originale` : soutenue, partielle, non soutenue ou non vérifiée) ;
- le **passage** qui soutient la valeur (localisation, empreinte SHA-256 du texte, révision) ;
- les **limites**.

Une information lue sur Wikipédia reste une preuve secondaire tant que l'ouvrage cité n'a pas été lu. Deux sources secondaires **réellement indépendantes**, qui citent des ouvrages différents, peuvent corroborer, en gardant leur nature secondaire. Deux copies d'un même ouvrage comptent pour une seule origine.

### 3.3 Divergences

- **Supprimé** : l'éviction automatique d'un complément dès qu'une référence renseigne le champ.
- **Désormais**, la comparaison se fait par contexte : taxon, territoire, période, population, stade, captivité, unité. Puis par compétence : nature de la source, méthode, désignation explicite.
  - Si une source est nettement plus compétente, sa valeur est retenue et les autres sont **conservées** dans `divergences`.
  - Sinon, le champ est `contradictoire`, et la contradiction reste limitée à ce champ.
- **Remplacement** d'une valeur d'une fiche fournie : seulement s'il est justifié, et historisé dans `historique_valeurs` (ancienne valeur, nouvelle valeur, preuves, motif).

### 3.4 Enrichissement

- Un tableau des sources adaptées à chaque famille.
- Tout champ documenté **seulement** par des sources secondaires déclenche une recherche ciblée d'une source primaire ou d'une synthèse, notée dans `recherches_complementaires`. Il n'y a pas de quota.
- Jeux de traits évalués :

| Jeu | Constat |
|---|---|
| AVONET | Article sous CC BY ; licence du dépôt de données non lue (site protégé contre les robots) : statut indéterminé |
| AmphiBIO | Dépôt non lu : statut indéterminé |
| EltonTraits 1.0, PanTHERIA | « Copyright Authors », aucune licence ouverte : référence seulement |

- Réexamen des candidatures déclenché aussi par une nouvelle publication ou une autre preuve pertinente.

### 3.5 Contrôles vérifiables

- `execution.controles` enregistre chaque contrôle réellement exécuté : script, version (empreinte), document examiné (URL, empreinte SHA-256, taille), paramètres, résultat.
- Un contrôle non exécuté porte le statut `non_execute` et son motif.
- `valider.py` vérifie, en plus du schéma :
  - qu'aucun contrôle n'est annoncé sans trace d'exécution ;
  - que chaque document secondaire a son contrôle de similarité ;
  - que les attributions figurent dans l'export ;
  - qu'un profil commercial ne contient aucun contenu non commercial.
- Tests ajoutés, couvrant les dix situations demandées :
  - référence citée qui ne soutient pas la valeur ;
  - ouvrage cité non consulté ;
  - contradiction entre référence et complément ;
  - deux compléments indépendants, et deux copies d'une même origine ;
  - valeur d'une autre région, d'un autre stade ou d'une population captive ;
  - licence NC en profil commercial ;
  - droits différents sur un même site ;
  - prélèvements cumulés sur plusieurs fiches ;
  - attribution absente de l'export ;
  - contrôle annoncé mais non exécuté.
- Au total : **68 tests**, tous réussis. `claude plugin validate .` réussit aussi.

### 3.6 Migration

`migrer.py` convertit une fiche 0.1 au format 0.2, sans nouvelle recherche : nature des preuves, consultation des ouvrages cités, états recalculés, obligations, contrôles manquants déclarés « non exécutés ».

## 4. Résultats mesurés (11 fiches : les 10 de l'essai et la Grenouille rousse ; profil commercial)

Mesures produites par `tests/outils/mesurer.py`. **Avant** = fiches 0.1. **Après migration** = mêmes fiches, règles révisées, aucune nouvelle recherche.

| Indicateur | Avant | Après migration |
|---|---|---|
| Champs examinés | 632 | 632 |
| Documentés par une source de référence | 341 | 331 |
| Documentés seulement par des sources secondaires | 173 | 169 |
| Corroborés | 6 | 8 |
| Incertains | 82 | 63 |
| Contradictoires | 1 | 26 |
| Non renseignés | 29 | 35 |
| Affirmations dont l'ouvrage cité n'a pas été lu | 308 | 308 |
| Contenus non repris (droits ou licence) | — | 9 |
| Attributions à porter dans les exports | non calculé | 429 |
| Contenus en partage à l'identique (texte adapté) | non calculé | 25 |
| Contrôles de similarité exécutés et tracés | 0 tracé | 22 |

Lecture :
- **Contradictoires (1 → 26)** : les divergences sont désormais visibles au lieu d'être tranchées en silence.
- **Non renseignés (+6)** : principalement des données de jeux GBIF sous licence CC BY-NC (données de description et comptage d'occurrences), écartées en profil commercial.
- **Provenance des 829 affirmations** :
  - Wikipédia 313 ;
  - publications 177 ;
  - GBIF 151 ;
  - TAXREF 106 ;
  - listes rouges 51 ;
  - PatriNat (BDC) 13 ;
  - Catalogue of Life 11 ;
  - Wikidata 7.
- **Erreurs détectées** :
  - 3 reprises textuelles de 6 à 7 mots dans la fiche du Lucane, détectées puis réécrites ;
  - 1 affirmation fausse trouvée par l'échantillon (voir plus bas) ;
  - 1 défaut de l'outil, corrigé et testé : il classait certaines pages Wikipédia parmi les publications parce que le mot « article » figurait dans leur titre.

**Échantillon d'exactitude** (`tests/outils/echantillon.py`) : 33 affirmations, 3 par fiche, tirées avec la graine 20261128 parmi celles dont le document consulté peut être relu. Chacune est confrontée au passage du document.

| Jugement | Nombre |
|---|---|
| Soutenue | 30 |
| Partielle | 2 (Lézard : une partie de la valeur absente du passage) |
| Non soutenue | 1 (Pipistrelle) |

- Taux : 90,9 % soutenues, 97 % soutenues ou partielles.
- Le cas non soutenu : le document dit que les gîtes sont *inaccessibles* au chat et à la fouine, et la fiche disait l'inverse.
- Limites de cette mesure :
  - le document relu est la version actuelle de la page ;
  - surtout des pages Wikipédia, les seules relisibles automatiquement ;
  - un seul relecteur, qui n'est pas expert de chaque groupe ;
  - la mesure porte sur la fidélité à la source, pas sur la vérité biologique.

**Réexamen des 10 fiches avec le skill révisé** (relance réelle, avec la fiche fournie, en profil commercial, mésange en priorité) : **en cours au moment de ce document**. Les résultats après réexamen seront transmis séparément.

## 5. Références juridiques

**Lues le 28 novembre 2026 :**
- conditions d'utilisation de Wikimedia, §7 ;
- textes juridiques de CC BY-SA 4.0 et CC BY 4.0 (§1 à §4 et §8) ;
- Wikidata:Licensing ;
- Commons : « Reusing content outside Wikimedia » ;
- politique User-Agent de Wikimedia et API:Etiquette ;
- page « Copyright and Reuse » de BHL ;
- métadonnées de licence du Catalogue of Life (API ChecklistBank : CC BY, version 2026-11-11) et du jeu iNaturalist sur GBIF (CC BY-NC 4.0) ;
- pages des archives ESA d'EltonTraits et de PanTHERIA.

**Non lues** (le site refuse les accès automatisés) :
- directive 96/9/CE sur EUR-Lex ;
- Code des relations entre le public et l'administration sur Légifrance ;
- conditions d'iNaturalist, de GBIF et du Catalogue of Life ;
- Licence Ouverte sur le site d'Etalab ;
- dépôts figshare d'AVONET et d'AmphiBIO ;
- Plazi.

Les règles qui s'appuient sur ces textes sont marquées « à confirmer » dans le registre.

## 6. Points encore indéterminés

1. **Droit des bases de données** : le seuil de cumul (0 par défaut pour les bases sous droits réservés) est un choix prudent, pas un seuil juridique. La notion de partie substantielle n'est pas quantifiée.
2. **Statuts PatriNat (BDC)** : traités comme informations publiques réutilisables (Code des relations entre le public et l'administration, art. L321-1 et suivants), mais ce texte n'a pas été relu et la page de téléchargement n'affiche pas de licence.
3. **Licences d'AVONET et d'AmphiBIO** : non établies.
4. **Licences des photos** : déclarées par les plateformes, sans garantie de leur part. La validation humaine des photos se fait dans l'outil de l'utilisateur.
5. **Exactitude** : mesurée sur un petit échantillon, essentiellement Wikipédia. Les ouvrages cités n'ont pas été lus dans 308 cas.
6. **Classement « texte adapté »** : il repose sur un seuil de proximité (0,3 de triplets communs), choisi sans calibration.
7. **Aucun avis juridique professionnel** n'a été demandé.

*Ce skill a été créé pour l'application Daffut. Nous le mettons à la disposition de toute personne souhaitant avoir accès à un expert en faune française.*
