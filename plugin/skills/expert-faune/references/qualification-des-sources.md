# Qualification des ressources prioritaires

Ces dossiers appliquent la grille de `droits-et-ethique.md` (§ 10). Ils décrivent l'état des preuves entre le 27 novembre et le 1er décembre 2026. Ce ne sont ni des avis juridiques ni des autorisations générales : les conditions changent, et un usage récurrent doit être revérifié sur l'objet exact (jeu, fichier, version, canal). Cite ce registre comme une **vérification antérieure datée**, jamais comme une consultation faite pendant ta réponse.

## Lecture des dossiers

**Niveaux de preuve** :
- **lu** : texte officiel lu directement ;
- **rapporté** : indiqué par un tiers, non relu ;
- **non lu** : avec la cause technique observée.

**Règles de lecture** :
- **Décisions** (`droits-et-ethique.md`, § 2) : usage établi, usage établi sous conditions, usage non établi, usage refusé. « Non établi » veut dire « écarté par prudence dans cette méthode » ; ce n'est pas une conclusion d'illégalité.
- **Licence lue** : elle couvre les droits que le donneur de licence peut accorder sur l'objet exact. Elle ne garantit ni l'exactitude du contenu, ni l'absence de droits de tiers (personnes, œuvres reproduites, données personnelles).
- **Contenu et canal** : les droits sur le **contenu** se jugent d'après la licence lue. Les **conditions du service** qui diffuse ce contenu (site, API, portail) forment une question distincte.
  - Quand elles n'ont pas été lues, la **collecte automatisée répétée** par ce service reste **non établie**. La licence du contenu reste valable pour le contenu obtenu.
  - Une restriction propre à un service ne s'étend pas automatiquement au même contenu obtenu ailleurs avec une permission applicable.
- **Fait isolé** : un fait isolé, vérifié, licitement consulté et rapporté avec sa référence et une rédaction indépendante, est la pratique retenue par la méthode, sans licence de texte (`droits-et-ethique.md`, § 4).
- **Consultation** : lire une page publique sans contrôle d'accès pour vérifier un fait n'est pas une permission de reprise, d'extraction ou de collecte (`droits-et-ethique.md`, § 2).
- **Échec technique** : un 403 ou un défi anti-robots n'est ni une interdiction juridique ni une permission.
- **Échantillon** : un échantillon de jeux ne prouve pas la licence de tous les jeux d'un producteur.

---

## TAXREF (MNHN-PatriNat)

| Objet et canal | Preuve | Usage |
|---|---|---|
| Archive `TAXREF_v18_2025.zip` (assets.patrinat.fr), version 18 | Documentation incluse (`TAXREFv18.pdf`) : Licence Ouverte 2.0. **Lu** le 27/11/2026. Texte de la licence : https://raw.githubusercontent.com/etalab/licence-ouverte/master/LO.md, **lu** les 29/11 et 01/12/2026 | **Établi sous conditions** : téléchargement de l'archive, extraction, conservation, transformation et diffusion des données, y compris commerciales, avec mention de la source et de la date de mise à jour, sans suggérer de caution |
| Jeu GBIF « TAXREF », DOI 10.15468/vqueam | https://api.gbif.org/v1/dataset/search?q=TAXREF : CC BY 4.0, **lu** le 01/12/2026 | Contenu : **établi sous conditions** (CC BY 4.0). Collecte automatisée répétée par GBIF : **non établi**, car les conditions de GBIF n'ont pas été lues |
| Fiches data.gouv.fr (MNHN « fr-lo », SIB « lov2 ») | **Lu** le 01/12/2026 | Version de licence non précisée pour « fr-lo » : ce canal n'est pas utilisé ; l'archive officielle est préférée |
| Site taxref.mnhn.fr | Conditions non lues | Pages publiques consultées pour vérifier un fait rapporté avec sa référence : pratique de la méthode, sans reprise de contenu. Reprise de contenus et collecte : **non établi** |

## Catalogue of Life

| Objet | Preuve | Usage |
|---|---|---|
| Ressource ChecklistBank « 3LR », version 2026-11-11, DOI 10.48580/dgzy8 | https://api.checklistbank.org/dataset/3LR : licence « cc by » **sans version**, **lu** le 01/12/2026 | Citer un nom avec la référence : simple référence. Réutilisation systématique : **non établi** (version de licence inconnue) |
| Distribution GBIF, DOI 10.48580/dgyy9, modifiée le 21/09/2026 | https://api.gbif.org/v1/dataset/7ddf754f-d193-4cc9-b351-99906754a03b : CC BY 4.0, **lu** le 01/12/2026 | Contenu : **établi sous conditions** (CC BY 4.0), pour **cette** distribution, citée sous son propre nom. Collecte répétée par GBIF : **non établi** |

La licence de la distribution GBIF ne se transfère pas à 3LR, ni aux autres jeux de ChecklistBank.

## Légifrance et DILA

| Canal | Preuve | Usage |
|---|---|---|
| Site legifrance.gouv.fr | 403 et défi anti-robots, du 28/11 au 01/12/2026, depuis l'environnement de travail | Échec technique, pas une interdiction. Ne pas contourner |
| Export LEGI (DILA), https://echanges.dila.gouv.fr/OPENDATA/LEGI/ | Fiche data.gouv.fr https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides, **lue** le 01/12/2026 : licence « Licence Ouverte / Open Licence », **version non précisée** ; répertoire de l'export **lu** | Citer un texte et son article : simple référence. Extraction et rediffusion du fonds : **non établi** (version de licence non précisée) |
| API Légifrance via PISTE | Fiche https://www.data.gouv.fr/dataservices/legifrance, **lue** le 01/12/2026 : Licence Ouverte 2.0, CGU de PISTE, CGU de l'API, quotas. CGU de PISTE (https://piste.gouv.fr/cgu, V3), **lues** le 01/12/2026. CGU de l'API : **non lues** (403) | **Non établi** : les CGU de l'API ne sont pas lues et les quotas pas relevés. Compte requis : aucun compte n'est créé par cette méthode |

**Limites de LEGI** : selon sa fiche, il ne contient qu'une sélection d'arrêtés, ne couvre pas les textes locaux, et seul le site Légifrance authentifie le droit opposable issu du Journal officiel électronique.

## INPN, PatriNat, OpenObs, SINP, programmes ABC, OFB

| Objet | Preuve | Usage |
|---|---|---|
| Jeux publiés par l'UAR PatriNat sur GBIF. Exemple : « Regroupement d'études et inventaires-Données opportunistes », DOI 10.15468/s0aafx | https://api.gbif.org/v1/dataset/0b3f2e17-b68e-4f9b-a5d4-4557fe95bbce : CC BY 4.0, **lu** le 01/12/2026 (et 100 sur 100 dans un échantillon) | Contenu du jeu lu : **établi sous conditions** (CC BY 4.0). Chaque autre jeu doit être lu. Collecte répétée par GBIF : **non établi** |
| BDC Statuts (version 18) | data.gouv.fr : licence « notspecified », **lu** le 01/12/2026 ; page de PatriNat sans licence, **lue** le 01/12/2026 | **Non établi** |
| Référentiel de sensibilité, DHFF | Aucune licence trouvée | **Non établi** |
| OpenObs, SINP | Site 403 ; fiche data.gouv.fr « other-open » sans précision, **lue** le 01/12/2026 | **Non établi** |
| Jeux de l'OFB sur data.gouv.fr | Plusieurs en « lov2 », **lu** le 01/12/2026 | Jeu par jeu, d'après la licence lue |

Une permission lue sur un jeu ne s'étend ni aux photos, ni aux fiches rédigées, ni à la BDC Statuts. Les règles de diffusion des localisations s'appliquent (`droits-et-ethique.md`, § 8).

## Plazi

| Objet | Preuve | Usage |
|---|---|---|
| Jeu GBIF « Order Carnivora », DOI 10.15468/tegmsw | https://api.gbif.org/v1/dataset/3f0f641c-cd4b-4694-8e47-c47be23ac2a9 : CC0, **lu** le 01/12/2026 (et 20 sur 20 dans un échantillon de jeux Plazi) | Contenu du jeu : **établi** (CC0). Collecte répétée par GBIF : **non établi** |
| Figures, PDF, article source | Non qualifiés | **Non établi** |

## HAL et dataHAL

| Objet | Preuve | Usage |
|---|---|---|
| Métadonnées HAL | https://about.hal.science/principles/, **lu** le 01/12/2026 : « Les métadonnées sont réutilisables sous licence CC0 » | Contenu : **établi** (CC0). Collecte par un canal autre que dataHAL : **non établi**, conditions du canal non lues |
| Canal dataHAL | https://data.hal.science/doc/schema, **lu** le 01/12/2026 : « Pas d'utilisation commerciale des données extraites », « Obligation de citer la source » | Commercial : **refusé**. Non commercial : **établi sous conditions** (citer la source) |
| Fichiers déposés | https://doc.hal.science/aspects-juridiques/conditions-de-reutilisation/, **lu** le 01/12/2026 : condition propre à chaque fichier ; l'Autorisation HAL « n'est pas une condition de réutilisation » | Selon la condition du fichier et de la version. Fichier « Copyright » : **non établi** pour une reprise |

## GBIF et iNaturalist

| Objet | Preuve | Usage |
|---|---|---|
| Services GBIF (site, API) | Conditions https://www.gbif.org/terms/data-user : **non lues** (403, 28/11 et 01/12/2026) | Pages publiques consultées pour vérifier un fait rapporté avec sa référence : pratique de la méthode. Contenu d'un jeu identifié : selon **sa** licence lue. Toute opération qui dépend des conditions du service (collecte automatisée, volume, compte) : **non établi** |
| Jeu « iNaturalist Research-grade Observations » sur GBIF | https://api.gbif.org/v1/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7 : CC BY-NC 4.0, **lu** le 28/11/2026 | Commercial : **refusé**. Non commercial : **établi sous conditions** |
| Observations et photos iNaturalist | API iNaturalist : `license_code` par observation et par photo, **lu** le 28/11/2026 | Selon la licence de **chaque** élément |
| Conditions d'iNaturalist | https://www.inaturalist.org/pages/terms.json (version HTML des conditions), **lu** le 01/12/2026, clause 7 « Prohibited Use for Commercial AI Training » | Entraînement commercial de modèles avec des données iNaturalist : **refusé**. La clause ne vise ni la consultation ni l'utilisation d'un modèle existant |

## UICN

| Objet | Preuve | Usage |
|---|---|---|
| Photos et graphismes d'uicn.fr | https://uicn.fr/mentions-legales/, **lu** les 28/11 et 01/12/2026 | **Refusé** sans accord |
| Liste rouge mondiale (site, exports, API v4) | Conditions et aide de l'API : **non lues** (403). Restriction commerciale de l'API : **rapportée** | **Non établi** |
| Catégorie d'un taxon, citée ponctuellement | — | Fait rapporté avec la liste, le territoire, la date et la référence |

## Jeux de traits

| Objet | Preuve | Usage |
|---|---|---|
| AVONET, fichier de la version citée (DOI 10.6084/m9.figshare.16586228, versions 1 à 7) | https://api.datacite.org/dois/10.6084/m9.figshare.16586228.v7 : CC BY 4.0, **lu** le 28/11/2026 | **Établi sous conditions** (attribution CC BY 4.0) pour le fichier identifié. Collecte répétée par figshare : **non établi** |
| AmphiBIO, 10.6084/m9.figshare.4644424.v4 | https://api.datacite.org/dois/10.6084/m9.figshare.4644424.v4 : CC BY 4.0, **lu** le 28/11/2026 | Idem |
| EltonTraits 1.0 : dépôt 10.6084/m9.figshare.3559887.v1 (`BirdFuncDat.txt`, `MamFuncDat.txt`, sources) | Voir la divergence ci-dessous | **Non établi** pour la reprise des fichiers |
| PanTHERIA : dépôt 10.6084/m9.figshare.3531875.v1 (`ECOL_90_184.zip`) | Idem | **Non établi** pour la reprise des fichiers |

**Divergence EltonTraits et PanTHERIA**. Trois mentions portent sur trois objets différents :
- les **dépôts** figshare indiquent CC0 (https://api.figshare.com/v2/articles/3559887 et …/3531875, **lu** le 01/12/2026) ;
- les **collections** qui les contiennent indiquent CC BY 3.0 US selon DataCite (**lu** le 28/11/2026) ;
- la **politique générale** de l'éditeur indique « Except where otherwise noted, Ecological Archives are covered under the Creative Commons Attribution (CC BY 4.0) license » (https://esapubs.org/archive/copyright.htm, **lu** le 01/12/2026).

Ces licences n'ont pas les mêmes effets. CC0 renonce aux droits. CC BY 4.0 exige l'attribution et couvre les droits des producteurs de bases. CC BY 3.0 US porte sur l'œuvre protégée par le droit d'auteur. On ne sait donc pas laquelle régit les fichiers.

Il n'est pas établi que respecter l'attribution satisfasse indistinctement ces trois mentions. La reprise des fichiers est donc **écartée par prudence** : cela ne constitue pas une conclusion d'illégalité. Citer les publications et rapporter des faits isolés avec leur référence reste possible.

Les versions antérieures de ce dossier citaient un « Copyright Authors ». C'était une erreur de lecture : dans les pages `default.htm`, « Copyright » et « Authors » sont deux liens de navigation distincts.

## OpenAlex

| Objet | Preuve | Usage |
|---|---|---|
| Notices OpenAlex | https://raw.githubusercontent.com/ourresearch/openalex-docs/main/license.md, **lu** les 29/11 et 01/12/2026 : « OpenAlex data is made available under the CC0 license », sauf l'instantané au format MAG (ODC-BY) | Contenu : **établi** (CC0). Collecte en volume par l'API : **non établi**, limites non lues |
| Articles, PDF et résumés liés | Non couverts | **Non établi** |

## Wikipédia, Wikidata, Wikimedia Commons

| Objet | Preuve | Usage |
|---|---|---|
| Faits de Wikipédia | https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use, § 7, **lu** les 28/11 et 01/12/2026 : renonciation des contributeurs à leurs droits sui generis | **Établi** pour les rapporter avec rédaction indépendante. Leur exactitude se vérifie séparément. La renonciation ne couvre pas les droits de tiers |
| Textes de Wikipédia | CC BY-SA 4.0 (code juridique **lu** le 29/11/2026) | **Établi sous conditions** : attribution, modifications, partage à l'identique |
| Wikidata | https://www.wikidata.org/wiki/Wikidata:Licensing, **lu** le 28/11/2026 : CC0 | **Établi** |
| Fichiers de Commons | https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia, **lu** le 28/11/2026 | Selon la licence du **fichier exact** |

## BHL (Biodiversity Heritage Library)

| Objet | Preuve | Usage |
|---|---|---|
| Métadonnées BHL | https://about.biodiversitylibrary.org/help/copyright-and-reuse/, **lu** le 01/12/2026 : « BHL makes its metadata available for public use under the CC0 1.0 » | **Établi** (CC0) |
| Ouvrages numérisés | Même page : statut propre à chaque ouvrage | Selon l'**ouvrage exact** |
