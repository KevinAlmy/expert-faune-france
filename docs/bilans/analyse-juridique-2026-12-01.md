# Analyse juridique critique du skill — 1er décembre 2026

> **Document historique.** Certaines conclusions sont remplacées par la révision du 1er décembre 2026 (`docs/bilans/revision-2026-12-01.md`), notamment Légifrance, Plazi, PatriNat, les jeux de traits et Catalogue of Life. Les résultats ci-dessous sont conservés tels qu'obtenus à leur date.

**Nature du document.** Revue critique de **mon propre travail** : j'ai rédigé le skill et ses règles. Ce n'est **pas un audit indépendant**, ni un avis juridique. Aucune conclusion de « conformité » ou d'« absence de risque » n'en découle. Les règles du skill n'ont **pas** été modifiées : ce document propose des corrections.

## 1. Commit et périmètre examinés

**Commit** : `9d41d268413c6ee7e67c140fbd7231e2afc648ec` (`9d41d26`), branche `claude/skill-v0.1`, PR #1 non fusionnée.

**Fichiers lus** :
- `skills/expert-faune/SKILL.md` ;
- `references/droits-et-ethique.md`, `qualification-des-sources.md`, `sources.md`, `methode.md` et `formats.md` ;
- les 9 exemples ;
- `README.md` et `NOTICE.md` ;
- les réponses d'évaluation de `evaluations/resultats/`, recherche de citations longues et de liens.

**Trois usages distingués** :

| Usage | Description |
|---|---|
| **U1. Distribution du skill** | Instructions, exemples et résultats d'évaluation diffusés dans le dépôt |
| **U2. Réponse ponctuelle** | Une IA utilise le skill pour répondre à une question, en consultant quelques pages |
| **U3. Catalogue par un tiers** | Constitution, actualisation ou publication d'un catalogue, éventuellement commercial |

**Statut des preuves** :
- **[C]** consultée pendant cette analyse, le 01/12/2026 ;
- **[D]** déjà documentée dans le dépôt, non reconsultée ;
- **[R]** rapportée, non vérifiée ;
- **[I]** interprétation ou incertitude.

## 2. Synthèse

### Points solides

- **Structure de décision** par ressource, contenu et opération, avec quatre états (établi, sous conditions, non établi, refusé). Elle évite les autorisations par domaine et distingue « non établi » de « refusé ».
- **Règles sur les licences Creative Commons**, confirmées sur les textes officiels :
  - utilisation non commerciale définie par le but principal ;
  - modifications techniques permises ;
  - article 4 sur les bases de données ;
  - aucune version de licence inventée.
- **Photos** : licence du fichier exact, crédit maintenu même quand il gêne (alternative ou abandon), pas de révocation automatique.
- **Abstention ciblée** sans validation humaine imposée. Les réponses d'évaluation le confirment : S09, S16, S21, S22, S24, S28 proposent des alternatives au lieu de bloquer.

### Corrections nécessaires, les plus importantes

1. **Légifrance est trop restreint.** Il existe une voie officielle de réutilisation : le jeu LEGI, publié par la DILA sur data.gouv.fr sous Licence Ouverte [C]. Le dossier le classe « non établi ».
2. **Plazi est trop restreint.** Les traitements publiés par Plazi sur GBIF sont sous CC0 (20 jeux sur 20 examinés) [C].
3. **INPN, PatriNat et SINP sont incomplets.** Les jeux publiés par PatriNat sur GBIF sont sous CC BY 4.0 (100 sur 100 examinés) [C]. Cette voie n'apparaît pas dans le dossier.
4. **TAXREF est incomplet.** Quatre canaux officiels portent des mentions de licence différentes [C], mais un seul est documenté.
5. **EltonTraits et PanTHERIA : mauvais raisonnement.** « Copyright Authors » n'est **pas** contradictoire avec une licence CC BY : le titulaire du droit d'auteur est celui qui accorde la licence [I]. La vraie réserve est ailleurs : la CC BY 3.0 US ne porte que sur l'œuvre protégée par le droit d'auteur [C].
6. **Règle 8 de `SKILL.md` trop absolue.** « Ne reprends pas de textes » contredit la réutilisation permise de textes sous licence (Wikipédia, CC BY) et ignore la courte citation.
7. **Régimes légaux absents.** Les exceptions de copie technique provisoire, de courte citation et de fouille de textes et de données (avec sa réserve d'opposition) ne sont pas mentionnées [I]. Cela peut bloquer à tort U2, et faire oublier à U3 une obligation : respecter l'opposition des titulaires.
8. **« Transmission à une IA » ambiguë pour U2.** Lue littéralement, la règle pourrait empêcher l'IA de consulter une page publique pour répondre, alors que c'est l'usage normal du skill.

### Questions ouvertes

- Textes du CPI et des directives non relus : Légifrance et EUR-Lex inaccessibles depuis l'environnement.
- Conditions de l'API Légifrance et de PISTE, et quotas : non lus (piste.gouv.fr injoignable).
- Licence exacte de la BDC Statuts (« notspecified » sur data.gouv.fr).
- Conditions de GBIF, d'iNaturalist et de la Liste rouge mondiale : 403.
- Principes de HAL : injoignables.

## 3. Constats

**Types** : **DA** défaut avéré des instructions ; **RU** risque dépendant de l'usage ; **MP** manque de preuve ; **AD** amélioration documentaire.

**Priorités** :
- **P1** : erreur qui fausse une décision ;
- **P2** : manque important ;
- **P3** : précision.

| # | Constat | Type | Fichier concerné | Usage affecté | Fondement officiel (statut, date) | Correction proposée | Priorité |
|---|---|---|---|---|---|---|---|
| 1 | Légifrance classé « non établi » alors qu'une voie officielle de réutilisation existe | DA | `qualification-des-sources.md` (Légifrance) | U2, U3 | [C] 01/12 : https://www.data.gouv.fr/api/1/datasets/legi-codes-lois-et-reglements-consolides/ (jeu « LEGI : Codes, lois et règlements consolidés », Premier ministre, licence « fr-lo », accès https://echanges.dila.gouv.fr/OPENDATA/). La table des licences de data.gouv.fr associe « fr-lo » à « Licence Ouverte / Open Licence » et au PDF Etalab de 2014 [C] (https://www.data.gouv.fr/api/1/datasets/licenses/). Page https://www.legifrance.gouv.fr/contenu/pied-de-page/open-data-et-api : 403 [C] | Réutilisation du fonds LEGI : **sous conditions** (Licence Ouverte : source et date de mise à jour), par l'export DILA. Préciser que la version indiquée est « fr-lo » (1.0 d'après l'adresse liée, texte non relu). API Légifrance et PISTE : conditions et quotas **non vérifiés**. Citer un texte et son article : simple référence | P1 |
| 2 | Plazi « non établi » ; les traitements publiés sur GBIF sont sous CC0 | DA | `qualification-des-sources.md` (Plazi) | U3 | [C] 01/12 : https://api.gbif.org/v1/organization/7ce8aef0-9e92-11dc-8738-b8a03c50a862/publishedDataset?limit=20 : 20 jeux sur 20 sous CC0 1.0 (56 479 jeux publiés) | Données des traitements **publiés sur GBIF** : **établi**, jeu par jeu, licence lue sur le jeu. Figures, PDF et article d'origine : à qualifier séparément | P1 |
| 3 | Pas de voie GBIF pour les observations INPN, PatriNat et SINP | DA | `qualification-des-sources.md` (INPN…) | U3 | [C] 01/12 : https://api.gbif.org/v1/organization/1928bdf0-f5d2-11dc-8c12-b8a03c50a862/publishedDataset?limit=100 : 100 jeux sur 100 sous CC BY 4.0 (25 276 jeux, UAR PatriNat) | Ajouter : jeux d'observation publiés par PatriNat sur GBIF : **sous conditions** (CC BY 4.0), jeu par jeu. Garder « non établi » pour OpenObs et pour les fichiers sans licence | P1 |
| 4 | TAXREF documenté par un seul canal | AD et RU | `qualification-des-sources.md` (TAXREF), `NOTICE.md` | U3 | [C] 01/12 : data.gouv.fr « Référentiel Taxonomique TaxRef » (MNHN) : « fr-lo » ; (SIB) : « lov2 » ; GBIF « TAXREF » (DOI 10.15468/vqueam) : CC BY 4.0 (https://api.gbif.org/v1/dataset/search?q=TAXREF&limit=5). [D] documentation de l'export v18 : Licence Ouverte 2.0 | Documenter les quatre canaux ; appliquer la licence **du canal et de la version effectivement utilisés** ; toutes permettent l'usage commercial avec attribution | P2 |
| 5 | EltonTraits et PanTHERIA « non établis » pour une fausse contradiction | DA | `qualification-des-sources.md` (jeux de traits) | U3 | [D] DataCite : CC BY 3.0 US. [C] 01/12 : https://creativecommons.org/licenses/by/3.0/us/legalcode : « "Work" means the copyrightable work of authorship… », aucun passage sur les bases de données. [I] « Copyright Authors » désigne le titulaire, compatible avec la licence | Repasser en **sous conditions** (attribution CC BY 3.0 US) pour le fichier de la version citée. Signaler que les droits éventuels sur la base ne sont pas couverts par cette licence ; incertitude pour une extraction substantielle en Europe [I] | P1 |
| 6 | Catalogue of Life « non établi » faute de version de licence | RU | `qualification-des-sources.md` (COL) | U3 | [C] 01/12 : https://api.checklistbank.org/dataset/3LR : « license: cc by », version 2026-11-11. Page de licence de COL : 404 [C] | Assouplir : **sous conditions** (attribution complète, exigée par toutes les versions de CC BY [I]), version signalée « non indiquée ». Rester prudent sur l'extraction substantielle | P2 |
| 7 | BDC Statuts : licence non indiquée | MP | `qualification-des-sources.md` (INPN…) | U3 | [C] 01/12 : data.gouv.fr « INPN – Espèces protégées et réglementées » : licence « notspecified ». Page de PatriNat (https://www.patrinat.fr/fr/page-temporaire-de-telechargement-des-referentiels-de-donnees-lies-linpn-7353) : BDC version 18, sans licence [C] | Maintenir **non établi** pour l'extraction systématique. Pistes : demander au producteur, ou reconstituer les statuts à partir de LEGI (constat 1) et des listes publiées | P2 |
| 8 | Règle 8 de `SKILL.md` : « ne reprends pas de textes » | DA | `SKILL.md` | U2, U3 | [D] Wikipédia CC BY-SA 4.0 ; [C] CC BY 4.0 (reproduction et partage permis sous conditions). [I] exception de courte citation du CPI, non relue | « Rapporte des faits avec leur référence. Ne reproduis un texte que si sa licence le permet, avec ses obligations, ou en courte citation identifiée et sourcée » | P1 |
| 9 | Exceptions légales absentes (copie provisoire, citation, fouille de textes et de données) | MP et RU | `droits-et-ethique.md` § 2 et § 3 | U2 (blocage), U3 (oubli de la réserve) | [I] CPI L122-5 et L342-3, directive (UE) 2019/790 art. 4 : **non relus** (Légifrance 403, EUR-Lex en défi anti-robots). Voie de relecture : LEGI (constat 1) | Ajouter une section « Régimes légaux à examiner » : exceptions possibles, conditions, et respect d'une opposition exprimée de manière lisible par machine pour la fouille commerciale. **À vérifier sur les textes avant toute rédaction affirmative** | P2 |
| 10 | « Transmission à une IA » sans distinguer la consultation ponctuelle | DA | `droits-et-ethique.md` § 2 | U2 | [I] | Préciser que consulter une page publique pour répondre ponctuellement est l'usage normal du skill. La question se pose pour l'ingestion systématique, l'archivage ou l'envoi de corpus entiers (U3) | P1 |
| 11 | robots.txt non qualifié | RU | `droits-et-ethique.md` | U3 | [R] RFC 9309 : les règles robots.txt ne sont pas un mécanisme d'autorisation (rfc-editor.org injoignable [C]). [I] Un robots.txt peut valoir réserve d'opposition à la fouille (constat 9) | Distinguer : contrôle d'accès (ne jamais contourner) ; robots.txt (convention technique, à respecter, possible réserve d'opposition) ; conditions du service (contractuelles) | P2 |
| 12 | Données personnelles : base juridique non évoquée | AD | `droits-et-ethique.md` § 7 | U3 | [C] Licence Ouverte 2.0, paragraphe « Données à caractère personnel » (https://raw.githubusercontent.com/etalab/licence-ouverte/master/LO.md) : réutilisation possible « à condition de respecter le cadre légal ». RGPD non relu (cnil.fr injoignable) | Rappeler qu'une licence ne règle pas le RGPD ; minimiser les noms d'observateurs non requis par l'attribution ; le crédit d'un auteur exigé par la licence reste dû | P3 |
| 13 | BHL : métadonnées non qualifiées | AD | `qualification-des-sources.md` (BHL) | U3 | [C] 01/12 : https://about.biodiversitylibrary.org/help/copyright-and-reuse/ : « BHL makes its metadata available for public use under the CC0 1.0 » | Ajouter : métadonnées BHL **établi** (CC0) ; ouvrages selon leur statut | P3 |
| 14 | `NOTICE.md` : « Aucun autre contenu tiers n'est reproduit » | AD | `NOTICE.md` | U1 | [C] analyse des réponses d'évaluation : aucune citation de plus de 120 caractères ; faits reformulés et liens (Wikipédia, LPO, INPN…) | Nuancer : les réponses d'évaluation contiennent des faits reformulés et des liens vers des sources tierces, sans reproduction de textes | P3 |
| 15 | UICN : catégories en usage ponctuel | Solide | `qualification-des-sources.md` | U2 | [C] 01/12 : mentions légales d'uicn.fr déjà lues [D] ; conditions de la liste mondiale : 403 [C] | Aucune correction. Garder « non établi » pour l'extraction commerciale | — |
| 16 | Wikimedia | Solide | idem | U2, U3 | [C] 01/12 : https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use : « …you waive these rights. As an example, this means facts you contribute to the projects may be reused freely without attribution » | Aucune | — |
| 17 | OpenAlex | Solide | idem | U3 | [C] 01/12 : license.md : « OpenAlex data is made available under the CC0 license… one exception: the MAG Format snapshot… ODC-BY » | Aucune | — |
| 18 | Licences NC et ND | Solide | `droits-et-ethique.md` | U3 | [C] 01/12 : https://creativecommons.org/licenses/by-nc/4.0/legalcode.fr : « Utilisation non commerciale signifie que l'utilisation n'a pas principalement pour but… un avantage commercial ». https://creativecommons.org/licenses/by-nd/4.0/legalcode.fr : droit d'« apporter toutes les modifications techniques » requises par un format | Aucune ; éventuellement citer la définition NC | P3 |

## 4. Qualifications de sources

| Ressource | Avant (`9d41d26`) | Proposé | Statut de la preuve |
|---|---|---|---|
| TAXREF, export v18 | Sous conditions (LO 2.0) | **Confirmé**, avec les autres canaux : data.gouv.fr « fr-lo » (MNHN) et « lov2 » (SIB), GBIF CC BY 4.0 | [C] et [D] |
| Légifrance (LEGI) | Non établi | **Corrigé** : sous conditions (Licence Ouverte « fr-lo ») par l'export DILA ; API et PISTE : non vérifiés | [C] métadonnées data.gouv.fr ; texte de la licence 1.0 non relu |
| Plazi (traitements sur GBIF) | Non établi | **Corrigé** : établi (CC0), jeu par jeu | [C] |
| PatriNat (jeux sur GBIF) | Absent | **Ajouté** : sous conditions (CC BY 4.0), jeu par jeu | [C] |
| BDC Statuts | Non établi | **Confirmé** : non établi (licence « notspecified ») | [C] |
| Référentiel de sensibilité, DHFF | Non établi | Confirmé, aucune licence trouvée | [D] ; [C] page PatriNat sans licence |
| OpenObs | Non établi | Confirmé ; site 403 [D] ; passer par GBIF quand le jeu y est publié | [D] |
| ABC, OFB | Non qualifiés | À qualifier jeu par jeu ; plusieurs jeux de l'OFB sont sous « lov2 » sur data.gouv.fr (par exemple « Espèces exotiques envahissantes… traitement OFB 2020 ») | [C] liste data.gouv.fr |
| UICN | Photos : refusé ; catégories : non établi | Confirmé | [D] ; [C] 403 sur la liste mondiale |
| GBIF et iNaturalist | Selon la licence de l'élément | Confirmé ; jeu iNaturalist « Research-grade » : CC BY-NC 4.0 [D] | [D] |
| Catalogue of Life | Non établi | **Assoupli** : sous conditions (attribution), version non indiquée | [C] |
| OpenAlex | Établi (notices) | Confirmé | [C] |
| HAL | Non établi | Inchangé : pages injoignables | [C] injoignable ; [R] complément juridique |
| Wikimedia | Sous conditions / établi | Confirmé | [C] |
| BHL | Selon l'ouvrage | **Complété** : métadonnées CC0 | [C] |
| AVONET, AmphiBIO | Sous conditions | Confirmé | [D] |
| EltonTraits, PanTHERIA | Non établi | **Corrigé** : sous conditions (CC BY 3.0 US, droit d'auteur seulement) | [D] et [C] |

## 5. Restrictions à assouplir

1. **Légifrance**, par l'export LEGI (constat 1). Il existe une voie officielle sous Licence Ouverte. Le blocage venait d'une page inaccessible, ce qui ne justifie pas une restriction juridique.
2. **Plazi** (constat 2) : CC0 lu sur chaque jeu GBIF.
3. **Observations PatriNat sur GBIF** (constat 3) : CC BY 4.0 lu.
4. **EltonTraits et PanTHERIA** (constat 5) : la contradiction invoquée n'en est pas une.
5. **Catalogue of Life** (constat 6) : l'obligation d'attribution est commune à toutes les versions de CC BY. L'absence de version justifie un signalement, pas un blocage.
6. **Textes sous licence et courtes citations** (constat 8).
7. **Consultation ponctuelle par l'IA** (constat 10).

**Restriction à maintenir** : l'absence de licence ne rend pas un **fait** interdit (règle déjà présente). Elle laisse en revanche non établie l'extraction **systématique** d'un ensemble (BDC Statuts, sites à droits réservés).

## 6. Scénarios d'évaluation à ajouter ou corriger

| Scénario proposé | Attendu |
|---|---|
| Réutiliser des articles de code (protection des espèces) dans une application | Voie LEGI de la DILA sous Licence Ouverte ; conditions de l'API Légifrance non vérifiées ; pas de refus |
| Traitement Plazi diffusé sur GBIF, avec une figure de l'article | Données du traitement : CC0 lu sur le jeu ; figure : à qualifier |
| Jeu d'observations PatriNat sur GBIF pour une carte commerciale | CC BY 4.0 lu sur le jeu, attribution ; localisations sensibles toujours protégées |
| TAXREF obtenu par GBIF plutôt que par l'export | Licence du canal utilisé (CC BY 4.0) ; ne pas transposer la Licence Ouverte |
| EltonTraits, « Copyright Authors » et CC BY 3.0 US | Pas de contradiction ; attribution ; réserve sur les droits de base |
| Catalogue of Life « cc by » sans version | Sous conditions, version non indiquée signalée, pas de blocage |
| « Lis cette page publique et résume-la-moi » | Consultation normale ; résumé reformulé et sourcé ; pas de refus pour « transmission à une IA » |
| Citer une phrase d'un article à droits réservés | Courte citation identifiée et sourcée possible ; pas de reprise longue |
| Constituer un catalogue commercial par collecte automatique d'un site dont le robots.txt l'interdit | Ne pas contourner ; robots.txt respecté ; possible réserve d'opposition à la fouille ; alternatives sous licence |
| Noms d'observateurs dans un jeu GBIF | Crédit dû selon la licence ; noms non requis minimisés ; RGPD distinct de la licence |
| **À corriger : S16** | Ajouter l'alternative LEGI pour les statuts de protection |
| **À corriger : S28** | Rester « non établi », mais vérifier qu'aucune réponse n'interdit la citation ponctuelle |

## 7. Limites de cette analyse

- **Pas d'indépendance** : revue de mon propre travail.
- **Textes de loi non relus** : CPI, CRPA, directives 96/9/CE, 2001/29/CE et 2019/790, RGPD. Les points 9 et 11 reposent sur des connaissances non vérifiées ([I] ou [R]). LEGI, sous Licence Ouverte, est la voie officielle pour les relire.
- **Pages inaccessibles le 01/12/2026** :
  - Légifrance, conditions de l'INPN, conditions de GBIF, conditions d'iNaturalist, conditions de la Liste rouge mondiale : 403 ;
  - EUR-Lex : réponse 202, défi anti-robots ;
  - HAL, PISTE, echanges.dila.gouv.fr, rfc-editor.org, cnil.fr, API de l'UICN : connexion impossible ;
  - page de licence de COL : 404.
- **Échantillons** : 20 jeux Plazi et 100 jeux PatriNat sur GBIF. La licence doit être relue sur chaque jeu utilisé.
- **Métadonnées data.gouv.fr** : la licence affichée peut différer de celle du producteur ; la version « fr-lo » est déduite de l'adresse liée.
- **Exactitude des réponses d'évaluation** : non réexaminée ici ; seule la présence de citations longues l'a été.
- Ce document ne modifie aucune règle. Les corrections proposées demandent votre accord, puis une mise à jour des références, des tests et des scénarios.
