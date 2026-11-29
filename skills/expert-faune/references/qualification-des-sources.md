# Qualification des ressources prioritaires

Ces dossiers appliquent la grille de `droits-et-ethique.md` (§ 10). Ils décrivent l'état des preuves aux dates indiquées, entre le 27 et le 29 novembre 2026. Ce ne sont ni des avis juridiques ni des autorisations générales : les conditions changent, et un usage récurrent doit être revérifié sur la ressource exacte.

## Comment lire un dossier

| Rubrique | Sens |
|---|---|
| Preuves | Adresse exacte, date de consultation, et ce qui a réellement été lu, ou « non lu » avec la raison. Une page bloquée n'est jamais présentée comme lue |
| Droits sur le contenu | Ce que la licence ou le fondement permet de faire du contenu |
| Modalités d'accès | Conditions propres au service : site, API, limites, robots. Elles sont distinctes des droits sur le contenu |
| Opérations | Couvertes par une preuve lue, ou aux conditions inconnues. Opérations possibles : extraction, conservation, transmission à une IA ou à un prestataire, transformation, diffusion, usage commercial |
| Décision | **établi**, **sous conditions**, **non établi** ou **refusé**, pour la réutilisation systématique ou durable |

- Une licence de contenu établie n'est pas annulée par une condition d'accès non vérifiée. Mais cette condition reste signalée pour l'opération concernée, par exemple une collecte automatisée sur un site dont les conditions n'ont pas été lues.
- Un **fait isolé**, rapporté avec sa référence dans une réponse ponctuelle, n'a pas besoin de licence de texte (`droits-et-ethique.md`, § 3).

---

## TAXREF (MNHN-PatriNat)

| Rubrique | État |
|---|---|
| Ressource | Export officiel TAXREF, version 18 (archive `TAXREF_v18_2025.zip`) |
| Preuves | https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip, 27/11/2026 : documentation incluse (`TAXREFv18.pdf`) **lue**, elle annonce la Licence Ouverte 2.0. https://raw.githubusercontent.com/etalab/licence-ouverte/master/LO.md (texte de la licence, dépôt d'Etalab), 29/11/2026 : **lu** (réutilisation, condition de paternité, données personnelles). https://www.etalab.gouv.fr/licence-ouverte-open-licence/ (28/11) et https://www.data.gouv.fr/pages/legal/licences/etalab-2-0 (29/11) : **non lus** (connexion impossible) |
| Droits sur le contenu | Licence Ouverte 2.0 : communiquer, reproduire, copier, adapter, extraire, transformer, diffuser, transmettre, exploiter commercialement, à condition de mentionner la source et la date de dernière mise à jour, sans suggérer de caution |
| Modalités d'accès | Téléchargement direct de l'archive ; aucune condition de service lue pour assets.patrinat.fr. Le site de consultation taxref.mnhn.fr a des conditions **non lues** |
| Opérations couvertes | Toutes les opérations listées ci-dessus, pour le **contenu de l'export identifié** |
| Conditions inconnues | Collecte automatisée sur taxref.mnhn.fr |
| Décision | **Sous conditions** : mention « MNHN-PatriNat, TAXREF v18 », date de mise à jour, lien |
| Limites | Un fait lu sur le site web ne devient « TAXREF v18 » qu'après vérification dans l'export |

## Catalogue of Life

| Rubrique | État |
|---|---|
| Ressource | Jeu « Catalogue of Life » (3LR) de ChecklistBank, version 2026-11-11 |
| Preuves | https://api.checklistbank.org/dataset/3LR, 28/11/2026 : métadonnées **lues**, licence « cc by » **sans version**. https://www.catalogueoflife.org/about/licensing, 28/11/2026 : **non lu** (403) |
| Droits sur le contenu | Attribution exigée ; termes exacts inconnus faute de version |
| Modalités d'accès | API ChecklistBank ; conditions de service non lues |
| Décision | Citer un nom ou une classification avec la référence au jeu et à sa version. Réutilisation systématique ou commerciale : **non établi** tant que la version de licence n'est pas établie. Les autres jeux de ChecklistBank ne sont pas couverts |

## INPN, PatriNat, OpenObs, SINP, programmes ABC

| Rubrique | État |
|---|---|
| Ressources | Jeux distincts, de producteurs distincts : BDC Statuts, référentiel de sensibilité, rapportage Directive Habitats (archives de assets.patrinat.fr), observations du SINP diffusées par OpenObs, atlas de la biodiversité communale (ABC), fiches rédigées, médias |
| Preuves | https://assets.patrinat.fr/files/referentiel/, 27/11/2026 : liste des archives **lue**, aucune licence affichée. Non lus (403) : CRPA, section de la réutilisation, https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000031366350/LEGISCTA000031367685/ (28/11) ; CRPA L321-2, https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033218992 (29/11) ; conditions de l'INPN, https://inpn.mnhn.fr/informations/conditions-utilisation (29/11) ; OpenObs, https://openobs.mnhn.fr/ (29/11) |
| Droits sur le contenu | Non établis. Le régime de réutilisation des informations publiques (CRPA) est une piste ; il exclut notamment les documents sur lesquels des tiers détiennent des droits (L321-2, selon le complément juridique du porteur, non relu ici) |
| Modalités d'accès | Non lues |
| Décision | **Non établi** pour la réutilisation systématique, le stockage et la diffusion commerciale, jeu par jeu. La qualité publique de l'organisme ne suffit pas |
| Alternative | Pour un statut de présence : l'export TAXREF. Pour un statut de protection : le texte officiel, cité avec son article |
| Limites | Les observations ont des producteurs multiples, et parfois des règles de diffusion de la localisation. Aucune permission n'est héritée du domaine ni de TAXREF |

## OpenAlex

| Rubrique | État |
|---|---|
| Ressource | Données OpenAlex : notices de travaux, auteurs, sources ; API et instantanés |
| Preuves | https://raw.githubusercontent.com/ourresearch/openalex-docs/main/license.md (documentation officielle), 29/11/2026 : **lu**. Données sous CC0, sauf l'instantané au format MAG (ODC-BY). https://docs.openalex.org : **non joignable** le 29/11/2026 |
| Droits sur le contenu | CC0 pour les données OpenAlex : toutes opérations, attribution appréciée mais non exigée |
| Modalités d'accès | Limites et conditions d'usage de l'API **non lues** |
| Opérations couvertes | Toutes, pour les notices elles-mêmes |
| Conditions inconnues | Collecte automatisée en volume (limites de l'API) |
| Décision | **Établi** pour les notices. L'article, le PDF ou le texte de l'éditeur liés ne sont **pas** couverts : à qualifier séparément |
| Limites | Le statut des résumés d'articles présents dans les notices n'a pas été vérifié |

## HAL

| Rubrique | État |
|---|---|
| Ressource | Notices (métadonnées) et fichiers déposés, chacun dans sa version |
| Preuves | **Aucune lue.** https://about.hal.science/principles/ et https://data.hal.science/doc/schema : non joignables le 29/11/2026. La page https://hal.science/ s'est chargée, sans information de licence repérée |
| Fondement signalé | Métadonnées sous CC0 et licence du texte intégral fixée par le déposant ; restriction commerciale dans la documentation de dataHAL. Ces points viennent du complément juridique du porteur et n'ont **pas été relus** |
| Décision | Métadonnées : **non établi** jusqu'à lecture, avec une piste CC0 à confirmer canal par canal (conflit possible avec dataHAL). Fichiers : licence du **fichier et de la version** exacts |

## Plazi (TreatmentBank)

| Rubrique | État |
|---|---|
| Ressource | Traitements taxonomiques structurés, figures, articles sources, dépôts associés |
| Preuves | **Aucune lue.** Notice d'exemple https://treatment.plazi.org/GgServer/summary/FFA5FFB8FFD9D271FFF5FFA0DB59996D : non joignable le 29/11/2026. https://plazi.org/legal/ : page introuvable (404) le 29/11/2026 |
| Fondement signalé | Mention CC0 sur certaines notices (complément juridique, non relu) |
| Décision | **Non établi**, objet par objet. Pas d'autorisation globale des figures ou des publications à partir du pied de page d'une notice |
| Alternative | Lire et qualifier l'article source |

## Légifrance

| Rubrique | État |
|---|---|
| Ressource | Textes législatifs et réglementaires : fonds, texte, article, version en vigueur à une date |
| Preuves | **Aucune lue** : Légifrance refuse l'accès automatisé. Non lus (403) : https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000031366350/LEGISCTA000031367685/ (28/11/2026) ; https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033218992 et https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006279247 (29/11/2026) |
| Décision | Citer un texte et son article dans une réponse : simple référence. Extraction ou diffusion systématique du fonds : **non établi**. Ne pas confondre texte normatif, contenu éditorial tiers et conditions d'une API |

## UICN

| Rubrique | État |
|---|---|
| Ressources distinctes | Liste rouge mondiale (site, exports, API) ; Liste rouge nationale (UICN Comité français, MNHN, OFB et partenaires) ; listes régionales. Pour chacune : catégories, critères, textes, cartes, tableaux, photos |
| Preuves | https://uicn.fr/mentions-legales/, 28 et 29/11/2026 : **lu**. Photos sous droit d'auteur, reprise conditionnée à l'accord de l'auteur ; créations graphiques et illustrations : demande aux détenteurs des droits ; liens libres. Rien n'y porte sur les données d'évaluation. https://www.iucnredlist.org/terms/terms-of-use : **non lu** (403 les 28 et 29/11/2026) |
| Droits sur le contenu | Photos et graphiques d'uicn.fr : accord nécessaire. Catégories, critères, textes : non établis |
| Modalités d'accès | Site, exports et API de la liste mondiale : conditions non lues |
| Décision | Photos et graphiques : **refusé** sans accord. Catégories, critères et textes en extraction systématique ou commerciale : **non établi**, pour chaque liste et chaque canal |
| Usage ponctuel | Citer la catégorie d'une espèce avec la liste, le territoire, la date et la référence reste un fait rapporté |
| Alternative | Liste diffusée sous une licence établie, ou omission locale |

## Jeux de traits

Preuves lues le 28/11/2026 : métadonnées DataCite (`rightsList`).

| Jeu | Preuve | Décision |
|---|---|---|
| AVONET | https://api.datacite.org/dois/10.6084/m9.figshare.16586228.v7 : CC BY 4.0 (versions 1 à 7 du dépôt figshare) | **Sous conditions** (attribution), pour le fichier de la version citée ; relier le fichier téléchargé au DOI versionné |
| AmphiBIO | https://api.datacite.org/dois/10.6084/m9.figshare.4644424.v4 : CC BY 4.0 | **Sous conditions** (attribution), même réserve |
| EltonTraits 1.0 | https://api.datacite.org/dois/10.6084/m9.figshare.c.3306933.v1 : CC BY 3.0 US sur la **collection** ; l'archive de l'éditeur indique « Copyright Authors » | **Non établi** : mentions contradictoires, licence de collection non vérifiée fichier par fichier |
| PanTHERIA | https://api.datacite.org/dois/10.6084/m9.figshare.c.3301274.v1 : idem | **Non établi**, même motif |

- **Modalités d'accès** : téléchargement depuis figshare ; conditions du service non lues.
- Ces jeux sont souvent des compilations : pour un fait important, remonter à la référence d'origine.

## GBIF et iNaturalist

| Rubrique | État |
|---|---|
| Ressources | Jeux publiés sur GBIF, chacun sous sa licence ; observations et photos iNaturalist, chacune sous sa licence |
| Preuves | https://api.gbif.org/v1/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7, 28 et 29/11/2026 : **lu**. Jeu « iNaturalist Research-grade Observations » sous CC BY-NC 4.0, modifié le 26/11/2026. https://api.inaturalist.org/v1/, 28/11/2026 : **lu** (champ `license_code` par photo et par observation). Non lus (403) : https://www.gbif.org/terms/data-user (28/11), https://www.gbif.org/terms (29/11), https://www.inaturalist.org/pages/terms (28/11) |
| Droits sur le contenu | Licence de chaque jeu, observation ou photo |
| Modalités d'accès | Conditions générales de GBIF et d'iNaturalist **non lues**, y compris pour la collecte automatisée |
| Décision | Élément sous CC0 : **établi**. Sous CC BY : **sous conditions**. Sous NC : **refusé** pour un usage commercial, sous conditions sinon. Licence non lue : **non établi** |
| Limites | La licence d'une photo peut différer de celle de l'observation. Coordonnées et identifiants d'observateurs : à minimiser |

## Wikipédia, Wikidata, Wikimedia Commons

| Rubrique | État |
|---|---|
| Preuves | Lues le 28/11/2026 : https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use (§ 7) ; https://creativecommons.org/licenses/by-sa/4.0/legalcode.en (§ 1, 2(a)(4), 3, 4, 8) ; https://www.wikidata.org/wiki/Wikidata:Licensing ; https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia. Lue le 29/11/2026 : https://creativecommons.org/licenses/by-sa/4.0/legalcode.fr (articles 3 et 4) |
| Droits sur le contenu | Textes de Wikipédia repris ou adaptés : CC BY-SA 4.0. Faits : non protégés par le droit d'auteur ; les contributeurs renoncent aux droits sui generis qu'ils détiennent (§ 7a), ce qui ne couvre pas les droits de tiers. Wikidata : CC0. Commons : licence de chaque fichier |
| Modalités d'accès | Lues le 28/11/2026 : https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy et https://www.mediawiki.org/wiki/API:Etiquette. Exigences : agent utilisateur identifiable, requêtes en série, respect des limites |
| Décision | Texte de Wikipédia : **sous conditions** (attribution, modifications, partage à l'identique de l'adaptation). Wikidata : **établi**. Commons : selon le **fichier exact** |
| Limites | Wikipédia est une source secondaire : remonter à l'ouvrage cité |

## BHL (Biodiversity Heritage Library)

| Rubrique | État |
|---|---|
| Preuves | https://about.biodiversitylibrary.org/help/copyright-and-reuse/, 28/11/2026 : **lu**, statut de droits propre à chaque ouvrage. https://www.biodiversitylibrary.org/permissions : **non lu** (403 le 29/11/2026) |
| Modalités d'accès | Non lues pour la collecte automatisée |
| Décision | Selon le statut de l'**ouvrage exact** : domaine public **établi** ; licence CC **selon ses conditions** ; sinon **non établi** |
