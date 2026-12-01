# Qualification des ressources prioritaires

Ces dossiers appliquent la grille de `droits-et-ethique.md` (§ 11). Ils décrivent l'état des preuves aux dates indiquées, entre le 27 novembre et le 1er décembre 2026. Ce ne sont ni des avis juridiques ni des autorisations générales : les conditions changent, et un usage récurrent doit être revérifié sur l'objet exact (jeu, fichier, version, canal).

## Comment lire un dossier

| Rubrique | Sens |
|---|---|
| Objet | Producteur, jeu ou fichier, version, identifiant, canal |
| Preuves | Adresse exacte, date de consultation, et ce qui a réellement été lu : **lu** (lecture directe), **rapporté** (indiqué par un tiers, non relu), **non lu** (avec la cause technique observée) |
| Droits sur le contenu | Ce que la licence, l'autorisation ou le régime légal permet de faire du contenu |
| Conditions du canal | Conditions propres au service (site, API, quotas, compte). Elles sont distinctes des droits sur le contenu |
| Décision | **établi**, **sous conditions**, **non établi** ou **refusé**, pour la réutilisation **systématique ou durable**. « Non établi » ne veut pas dire « interdit » |

- Une licence de contenu établie n'est pas annulée par une condition de canal non vérifiée. Mais cette condition reste signalée pour l'opération concernée.
- Un **fait isolé**, licitement consulté et rapporté avec sa référence dans une réponse ponctuelle, n'a pas besoin de licence de texte (`droits-et-ethique.md`, § 4).
- Un échec technique (403, connexion impossible, défi anti-robots) est décrit comme tel. Ce n'est ni une interdiction juridique ni une permission.
- Un **échantillon** de jeux d'un producteur ne prouve pas la licence de tous ses jeux. La licence se lit sur chaque jeu réellement utilisé.

---

## TAXREF (MNHN-PatriNat)

TAXREF est diffusé par plusieurs canaux. On applique la licence **du canal et de la version réellement utilisés**.

| Canal | Version | Preuve | Licence |
|---|---|---|---|
| Archive `TAXREF_v18_2025.zip` (assets.patrinat.fr) | 18 | Documentation incluse (`TAXREFv18.pdf`), **lue** le 27/11/2026 | Licence Ouverte 2.0 |
| data.gouv.fr, « Référentiel Taxonomique TaxRef », MNHN | Non précisée par la métadonnée | https://www.data.gouv.fr/api/1/datasets/?q=TAXREF, **lu** le 01/12/2026 | « fr-lo » : Licence Ouverte, version non précisée par la métadonnée |
| data.gouv.fr, « Référentiel Taxonomique TaxRef », SIB | Non précisée | Idem | « lov2 » : Licence Ouverte 2.0 |
| GBIF, jeu « TAXREF » (DOI 10.15468/vqueam) | Celle du jeu GBIF | https://api.gbif.org/v1/dataset/search?q=TAXREF&limit=5, **lu** le 01/12/2026 | CC BY 4.0 |

- **Texte de la Licence Ouverte 2.0** : https://raw.githubusercontent.com/etalab/licence-ouverte/master/LO.md, **lu** les 29/11 et 01/12/2026. Il permet la réutilisation commerciale, l'adaptation et l'extraction, sous condition de mentionner la source et la date de dernière mise à jour, sans suggérer de caution. Il comporte un paragraphe sur les données personnelles.
- **Décision** : **sous conditions** (attribution selon la licence du canal utilisé).
- **Limites** :
  - le site de consultation taxref.mnhn.fr a des conditions non lues ;
  - un fait lu sur ce site ne devient « TAXREF v18 » qu'après vérification dans l'export ;
  - on n'attribue pas une version de licence à partir de la seule date d'une adresse.

## Catalogue of Life

| Objet | Preuve | Décision |
|---|---|---|
| Ressource ChecklistBank « 3LR », version 2026-11-11, DOI 10.48580/dgzy8 | https://api.checklistbank.org/dataset/3LR, **lu** le 01/12/2026 : licence « cc by », **sans version** | Citer un nom ou une classification avec la référence au jeu et à sa version. Réutilisation systématique : **non établi**, faute de version de licence |
| Distribution GBIF « Catalogue of Life », DOI 10.48580/dgyy9, modifiée le 21/09/2026 | https://api.gbif.org/v1/dataset/7ddf754f-d193-4cc9-b351-99906754a03b, **lu** le 01/12/2026 : CC BY 4.0 | **Sous conditions** (CC BY 4.0), pour **cette** distribution et sa date |

- La distribution GBIF a un autre DOI et une autre date que la ressource 3LR : sa licence **ne se transfère pas** à 3LR, ni aux autres jeux de ChecklistBank.
- Pour un usage systématique, il faut utiliser la distribution dont la licence est lue, et citer **sa** provenance, sans la présenter comme 3LR.
- La page de licence de catalogueoflife.org était introuvable (404) le 01/12/2026.

## Légifrance et DILA

| Canal | Preuve | Décision |
|---|---|---|
| Consultation du site legifrance.gouv.fr | Réponses 403 et page de défi anti-robots les 28/11, 29/11 et 01/12/2026, **depuis l'environnement de travail** | Échec technique d'accès automatisé. Ce n'est pas une interdiction de réutiliser les textes |
| Export officiel LEGI (DILA) | Fiche data.gouv.fr https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides, **lue** le 01/12/2026 : producteur « Premier ministre », licence « Licence Ouverte / Open Licence » (version non précisée sur la fiche), accès libre par https://echanges.dila.gouv.fr/OPENDATA/ (répertoire LEGI **lu** le 01/12/2026, dernier export global du 08/11/2026) | **Sous conditions** : mention de la source et de la date de mise à jour |
| API Légifrance via PISTE | Fiche https://www.data.gouv.fr/dataservices/legifrance, **lue** le 01/12/2026 : « L'utilisation de ces données est soumise : à la licence ouverte 2.0 ; aux conditions générales d'utilisation de PISTE ; aux conditions générales d'utilisation de l'API Légifrance ; à des quotas détaillés sur le portail PISTE ». Compte obligatoire. https://piste.gouv.fr/cgu, **lu** le 01/12/2026 (version V3) : le fournisseur de l'API définit les conditions d'usage des données retournées. CGU de l'API Légifrance (PDF sur legifrance.gouv.fr) : **non lues** (403) | Données : **sous conditions** (Licence Ouverte 2.0). Conditions du canal : CGU de PISTE lues ; CGU de l'API **non lues** ; quotas consultables dans la gestion de l'application PISTE, **valeurs non relevées** |

- **Portée de LEGI** : selon sa fiche, c'est le texte consolidé des codes officiels, des lois, des décrets-lois, des ordonnances, des décrets depuis 1945, et d'**une sélection d'arrêtés**.
- **Limites** :
  - LEGI n'est donc pas exhaustif pour tous les arrêtés utiles à la protection des espèces : un arrêté non consolidé peut se trouver dans le fonds JORF ;
  - il ne couvre pas les textes locaux, comme les arrêtés préfectoraux ;
  - selon la même fiche, seul le site Légifrance authentifie le droit opposable issu du Journal officiel électronique.
- **Contenus éditoriaux tiers** (commentaires, résumés) : non couverts par cette qualification.

## INPN, PatriNat, OpenObs, SINP, programmes ABC, OFB

| Objet | Preuve | Décision |
|---|---|---|
| Jeux publiés par l'UAR PatriNat sur GBIF (25 276 jeux) | https://api.gbif.org/v1/organization/1928bdf0-f5d2-11dc-8c12-b8a03c50a862/publishedDataset?limit=100, **lu** le 01/12/2026 : les 100 jeux de l'échantillon sont sous CC BY 4.0. Exemple : « Regroupement d'études et inventaires-Données opportunistes », DOI 10.15468/s0aafx, https://api.gbif.org/v1/dataset/0b3f2e17-b68e-4f9b-a5d4-4557fe95bbce, **lu** le 01/12/2026, CC BY 4.0 | **Sous conditions** (CC BY 4.0) pour le jeu dont la licence est lue. Chaque autre jeu doit être vérifié |
| BDC Statuts (version 18) | data.gouv.fr « INPN – Espèces protégées et réglementées » : licence « notspecified », **lu** le 01/12/2026. Page de PatriNat (https://www.patrinat.fr/fr/page-temporaire-de-telechargement-des-referentiels-de-donnees-lies-linpn-7353), **lue** le 01/12/2026 : versions listées, aucune licence | **Non établi** pour l'extraction systématique. Pour un statut de protection : texte officiel par LEGI |
| Référentiel de sensibilité, DHFF | Aucune licence trouvée (archives lues le 27/11/2026, page PatriNat lue le 01/12/2026) | **Non établi** |
| OpenObs, SINP | Site openobs.mnhn.fr : 403 le 29/11/2026. Fiche data.gouv.fr « INPN – Données d'observation… » : licence « other-open », sans précision, lu le 01/12/2026 | **Non établi** par ce canal ; passer par le jeu GBIF du producteur quand il existe |
| Jeux de l'OFB sur data.gouv.fr | Plusieurs jeux en « lov2 », par exemple « Espèces exotiques envahissantes (données INPN, traitement OFB 2020) », lu le 01/12/2026 | Jeu par jeu, selon la licence lue |
| ABC | Non qualifiés | Jeu par jeu |

- Une permission lue sur un jeu ne s'étend ni aux photos, ni aux fiches rédigées, ni à la BDC Statuts, ni aux autres canaux.
- Les observations peuvent porter des règles de diffusion de la localisation (`droits-et-ethique.md`, § 9).
- **Régime de réutilisation des informations publiques** : voir `droits-et-ethique.md`, § 3. La seule qualité publique de l'organisme ne suffit pas.

## Plazi

| Objet | Preuve | Décision |
|---|---|---|
| Traitements taxonomiques publiés sur GBIF (56 479 jeux) | https://api.gbif.org/v1/organization/7ce8aef0-9e92-11dc-8738-b8a03c50a862/publishedDataset?limit=20, **lu** le 01/12/2026 : les 20 jeux de l'échantillon sont sous CC0. Exemple : « Order Carnivora », DOI 10.15468/tegmsw, https://api.gbif.org/v1/dataset/3f0f641c-cd4b-4694-8e47-c47be23ac2a9, **lu** le 01/12/2026, CC0 | **Établi** pour le jeu dont la licence CC0 est lue |
| Figures, PDF, article source, dépôts associés | Non qualifiés | **Non établi** : qualifier l'objet exact |

## HAL et dataHAL

| Objet | Preuve | Décision |
|---|---|---|
| Métadonnées HAL | https://about.hal.science/principles/, **lu** le 01/12/2026 : « Les métadonnées sont réutilisables sous licence CC0 » | **Établi** (CC0) |
| Fichiers déposés | https://doc.hal.science/aspects-juridiques/conditions-de-reutilisation/, **lu** le 01/12/2026 : chaque fichier a sa condition de réutilisation (licence Creative Commons, Licence Ouverte Etalab ou « Copyright ») ; mention obligatoire pour les dépôts par formulaire depuis février 2026 | Selon la condition du **fichier et de la version** |
| « Autorisation HAL » | Même page : « accord de diffusion accordé au CCSD… Ce n'est pas une condition de réutilisation » | Ne vaut **pas** permission pour un réutilisateur |
| Canal dataHAL (graphe de données) | https://data.hal.science/doc/schema, **lu** le 01/12/2026 : « Pas d'utilisation commerciale des données extraites », « Obligation de citer la source » | Par ce canal : usage commercial **refusé** ; usage non commercial **sous conditions** |

- **Divergence documentée** : les métadonnées sont annoncées sous CC0 par les principes de HAL, mais le canal dataHAL affiche une restriction commerciale.
- Pour un usage commercial des métadonnées, il faut passer par un canal dont les conditions sont compatibles, ou obtenir une clarification. On ne déclare pas tout HAL interdit commercialement.

## GBIF et iNaturalist

| Objet | Preuve | Décision |
|---|---|---|
| Jeux publiés sur GBIF | Licence de chaque jeu, lue sur l'API GBIF. Conditions d'utilisation de GBIF (https://www.gbif.org/terms/data-user) : **non lues**, 403 les 28/11 et 01/12/2026 | Selon la licence du jeu. Obligations de provenance et de citation propres à GBIF : **rapportées, non relues** |
| Jeu « iNaturalist Research-grade Observations » sur GBIF | API GBIF, **lu** les 28 et 29/11/2026 : CC BY-NC 4.0 | Usage commercial : **refusé** ; non commercial : **sous conditions** |
| Observations et photos sur iNaturalist | API iNaturalist (`license_code` par observation et par photo), **lu** le 28/11/2026 | Licence de **chaque** observation et de **chaque** photo, qui peuvent différer |
| Conditions d'iNaturalist | https://www.inaturalist.org/pages/terms.json (version HTML des conditions), **lu** le 01/12/2026, clause 7 « Prohibited Use for Commercial AI Training » : « Users may not use any iNaturalist data for training artificial intelligence, machine learning models, large language models, or similar networks, algorithms, or systems for commercial purposes » | **Refusé** : entraînement commercial de modèles avec des données iNaturalist. Cette clause ne vise ni la consultation, ni une réponse ponctuelle, ni l'inférence ; ces opérations restent régies par la licence de chaque élément et par les autres conditions |

## UICN

| Objet | Preuve | Décision |
|---|---|---|
| Site du Comité français (uicn.fr) | https://uicn.fr/mentions-legales/, **lu** les 28/11 et 01/12/2026 : photos sous droit d'auteur, reprise soumise à l'accord de l'auteur ; graphismes et illustrations : demande aux détenteurs ; rien sur les données d'évaluation | Photos et graphismes : **refusé** sans accord |
| Liste rouge mondiale : site et API v4 | https://www.iucnredlist.org/terms/terms-of-use et https://api.iucnredlist.org/help : **non lus**, 403 le 01/12/2026. Restriction commerciale de l'API : **rapportée**, non relue | **Non établi** pour toute alimentation par l'API ou par export ; pas de transfert d'une permission d'un autre canal |
| Catégorie d'un taxon, en usage ponctuel | — | Citer la catégorie avec la liste, le territoire, la date et la référence reste un fait rapporté |

- Une version ancienne des conditions ne prouve pas les conditions actuelles.

## Jeux de traits

| Jeu et objet | Preuve | Décision |
|---|---|---|
| AVONET | DataCite, 10.6084/m9.figshare.16586228 (versions 1 à 7) : CC BY 4.0, **lu** le 28/11/2026 | **Sous conditions** (attribution), pour le fichier de la version citée |
| AmphiBIO | DataCite, 10.6084/m9.figshare.4644424.v4 : CC BY 4.0, **lu** le 28/11/2026 | Idem |
| EltonTraits 1.0, dépôt figshare 10.6084/m9.figshare.3559887.v1 (fichiers `BirdFuncDat.txt`, `MamFuncDat.txt`, sources, `default.htm`, `metadata.htm`) | https://api.figshare.com/v2/articles/3559887, **lu** le 01/12/2026 : CC0. Ce dépôt est le seul article de la collection 10.6084/m9.figshare.c.3306933.v1 (https://api.figshare.com/v2/collections/3306933/articles, **lu**) | Voir la divergence ci-dessous |
| PanTHERIA, dépôt figshare 10.6084/m9.figshare.3531875.v1 (`ECOL_90_184.zip`, `default.htm`) | https://api.figshare.com/v2/articles/3531875, **lu** le 01/12/2026 : CC0 ; seul article de la collection 10.6084/m9.figshare.c.3301274.v1 | Idem |

**Divergence documentée** pour EltonTraits et PanTHERIA. Trois mentions portent sur des objets différents, toutes ouvertes :
- **dépôts figshare** : CC0 (lu le 01/12/2026) ;
- **collections figshare** : CC BY 3.0 US selon DataCite (lu le 28/11/2026) ;
- **archive de l'éditeur** : https://esapubs.org/archive/copyright.htm (**lu** le 01/12/2026) indique « Except where otherwise noted, Ecological Archives are covered under the Creative Commons Attribution (CC BY 4.0) license ».

Aucune ne restreint l'usage commercial. **Décision : sous conditions**, en respectant l'attribution. Ce choix ne retient pas la mention la plus permissive : respecter l'attribution satisfait les trois mentions à la fois, quelle que soit celle qui s'applique.

Le « Copyright Authors » cité dans les versions précédentes de ce dossier était une **erreur de lecture**. Dans les pages `default.htm` (lues le 01/12/2026), « Copyright » est un lien de navigation vers la page de l'éditeur, et « Authors » une ancre séparée.

## OpenAlex

| Objet | Preuve | Décision |
|---|---|---|
| Données OpenAlex (notices) | https://raw.githubusercontent.com/ourresearch/openalex-docs/main/license.md, **lu** les 29/11 et 01/12/2026 : « OpenAlex data is made available under the CC0 license », sauf l'instantané au format MAG (ODC-BY) | **Établi** pour les notices |
| Articles, PDF et résumés liés | Non couverts par cette licence ; statut des résumés non vérifié | Qualifier l'objet lié |
| Conditions de l'API | Limites non lues | Signalées pour la collecte en volume |

## Wikipédia, Wikidata, Wikimedia Commons

| Objet | Preuve | Décision |
|---|---|---|
| Faits et textes de Wikipédia | https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use, **lu** les 28/11 et 01/12/2026, § 7 : renonciation des contributeurs à leurs droits sui generis (« facts you contribute to the projects may be reused freely without attribution ») ; textes sous CC BY-SA 4.0 | Faits : **établi**. Textes repris ou adaptés : **sous conditions** (CC BY-SA 4.0) |
| Wikidata | https://www.wikidata.org/wiki/Wikidata:Licensing, **lu** le 28/11/2026 : CC0 | **Établi** |
| Fichiers de Commons | https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia, **lu** le 28/11/2026 | Selon la licence du **fichier exact** |
| Accès automatisé | Politique User-Agent et API:Etiquette, **lues** le 28/11/2026 | Agent identifiable, requêtes en série |

- La renonciation des contributeurs ne couvre pas les droits de tiers, par exemple un texte importé d'ailleurs.

## BHL (Biodiversity Heritage Library)

| Objet | Preuve | Décision |
|---|---|---|
| Métadonnées BHL | https://about.biodiversitylibrary.org/help/copyright-and-reuse/, **lu** le 01/12/2026 : « BHL makes its metadata available for public use under the CC0 1.0 » | **Établi** (CC0) |
| Ouvrages numérisés | Même page : statut de droits propre à chaque ouvrage | Selon le statut de l'**ouvrage exact** |
