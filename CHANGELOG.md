# Journal des versions

## 1.4.0 — 5 décembre 2026 (candidate, non publiée)

Révision restrictive (`docs/bilans/bilan-1.4-2026-12-05.md`) : une réponse partielle vérifiée vaut mieux qu'une réponse complète contenant des éléments non vérifiés.

- **Abstention par élément** : information, photo, localisation, conseil, source et opération examinés séparément ; seul l'élément non vérifié est omis, le reste continue.
- **Pas de faits de mémoire** : aucune valeur donnée de mémoire comme réponse, même avec « probablement » ; une piste de vérification peut être indiquée, sans être présentée comme une source.
- **Registre** : cité comme vérification antérieure datée, jamais comme une consultation faite pendant la réponse.
- **Droits** : condition essentielle inconnue = non établi ; « non établi » ≠ illégal ; information vérifiée, licence vérifiée, autorisation de publier et hypothèse d'exercice distinguées ; consultation requalifiée par l'accès et ce qui est repris ; CC BY-ND 4.0 selon ses articles 2(a)(1) et 2(a)(4) ; article 4 de la directive 2019/790 lu ; textes du CPI non relus, conclusions dépendantes écartées.
- **Contrôleur** `2026-12-05.1`, puis `.2` et `2026-12-06.1` (tournures concessives, objets écartés, libellés par section, impossibilité de confirmer ; faux négatif « même si … publiez » corrigé) : cohérence par objet, preuve de lecture par le contenu et l'empreinte, mutations variées ; juge sémantique `juger.py` (auto-évaluation).
- **Scénarios** version 6 : S55 scindé (S69), S70 à S79 ajoutés, attendus S56 et S62 resserrés avant exécution ; versions 7 et 8 : attendus corrigés après observation (notes datées).

## 1.3.0 — 1er décembre 2026 (candidate, non publiée)

Version candidate de finalisation (`docs/bilans/finalisation-2026-12-01.md`).

- **Politique de prudence** : quatre décisions (usage établi, établi sous conditions, non établi, refusé) ; « non établi » veut dire « écarté par prudence », jamais « illégal ». Étiquettes scientifiques et étiquettes d'usage séparées.
- **Présentation** : phrase de positionnement ; Claude n'est pas présenté comme un biologiste certifié ; aucune mention d'application cliente.
- **Paquet distribué** : déplacé dans `plugin/` (skill, `LICENSE`, `NOTICE.md`, `README.md`). Exemples retirés.
- **Droits** : repères légaux corrigés et signalés comme non relus ; catalogues et usage commercial ; photos ; données personnelles ; conditions de service distinctes des droits sur le contenu ; alternatives qualifiées comme tout contenu.
- **Sources** : EltonTraits et PanTHERIA en « non établi » ; GBIF jeu par jeu ; collecte automatisée répétée par des services aux conditions non lues : non établie ; Légifrance, HAL et UICN mis à jour.
- **Méthode** : TAXREF comme nomenclature de travail ; présence historique, actuelle et population établie ; étude corrigée et étude rétractée ; données manquantes et observation nulle.
- **Évaluations** :
  - filtre de négation remplacé par une négation locale ;
  - lecture complète exigée pour les références ;
  - lignes DÉCISION contradictoires et corps contraire à une décision restrictive refusés ;
  - interdits communs et test de mutation ;
  - attendu S45 corrigé ;
  - 12 scénarios ciblés et 4 variantes sans ligne DÉCISION (S53 à S68) ;
  - réponses brutes des modèles retirées du dépôt (dossiers `brut/` non versionnés).
- **Documentation** : README pour un public non technique ; avertissement de responsabilité (`plugin/NOTICE.md`) ; licence MIT maintenue.

## 1.2.0 — 1er décembre 2026 (non publiée)

Révision ciblée fondée sur les preuves consultées (`docs/bilans/revision-2026-12-01.md`).

- **Règles générales** :
  - faits, textes sous licence ou autorisation, courtes citations et contenus non établis distingués ;
  - consultation ponctuelle admise ;
  - opérations distinguées (copies techniques, extraction, transmission, conservation, entraînement, diffusion) ;
  - fondements légaux à examiner (textes non relus, signalés comme tels) ;
  - abstention ciblée précisée ;
  - données personnelles.
- **Sources** :
  - Légifrance et DILA (LEGI, API via PISTE) ;
  - Plazi et PatriNat, jeu par jeu sur GBIF ;
  - EltonTraits et PanTHERIA (dépôts sous CC0, divergence documentée, erreur « Copyright Authors » corrigée) ;
  - Catalogue of Life par distribution ;
  - HAL et dataHAL ;
  - iNaturalist (clause 7) ;
  - UICN ; BHL.
- **Évaluations** :
  - décisions multiples ;
  - exécution en erreur ou sans skill jamais réussie ;
  - 18 nouveaux scénarios ;
  - 47 exécutions sur 47 réussies sur `f5601cd`.
- **Documentation** : NOTICE et README nuancés ; bilans antérieurs marqués historiques.

## 1.1.1 — 30 novembre 2026 (non publiée)

Corrections ciblées après la revue du commit `d415096`.

- **Évaluations, lecture effective** : appels d'outils reliés à leur résultat. Lecture complète, lecture partielle, recherche avec ou sans résultat, lecture impossible ; un accès refusé n'est plus compté comme une lecture.
- **Évaluations, confidentialité** : contrôles sur la réponse intégrale, citations et code compris, séparés des contrôles sémantiques. « Consigne » et « instruction » ne masquent plus une phrase.
- **Évaluations, autres corrections** : négations reconnues ; contrôle non vérifiable compté comme non réussi ; commit testé enregistré ; interruptions par limite d'usage traitées comme des erreurs d'exécution.
- **Méthode** : interpréter des occurrences en examinant cinq points (validation des données, doublons, couverture, effort, limites de l'échantillon), et distinguer la période couverte par les données, la période biologique et la recommandation pratique.
- **Droits** : un recadrage, une retouche ou un montage **peuvent** constituer une adaptation selon la modification et le droit applicable (FAQ Creative Commons) ; exclure les licences ND relève d'une politique du projet.
- **Qualification des sources** : adresses exactes, dates et ce qui a été lu ; droits sur le contenu distincts des modalités d'accès ; opérations couvertes et inconnues.
- **Dépôt** : `.coverage` retiré ; artefacts de couverture ignorés.
- **Résultats** : 40 exécutions sur 40 réussies sur `5d0e807`. Les anciennes séries ont été recalculées : leurs lectures sont non vérifiables, et leurs scores baissent.

## 1.1.0 — 29 novembre 2026 (non publiée)

Application du complément juridique et nettoyage du dépôt, après la revue du commit `0315f37`.

- **Dépôt** : retrait de l'ancienne chaîne de production de fiches (`outils/`), de ses tests, de `docs/historique-0.x/` et des dépendances Python associées. Ils restent dans l'historique Git ; leurs défauts reproduits sont listés dans `MIGRATION.md`.
- **Droits** :
  - « aucune autorisation implicite » est défini comme « aucun usage autorisé par supposition » ;
  - chaque décision porte sur une ressource, un contenu (fait, texte, tableau, figure, supplément, jeu de données, corpus) et une opération (extraction, conservation, transmission à une IA, transformation, diffusion, usage commercial) ;
  - un DOI n'est pas une autorisation ;
  - une reformulation n'efface pas les droits ;
  - les crédits doivent être visibles ;
  - la portée du partage à l'identique est examinée au cas par cas ;
  - photos : distinction entre changement technique et adaptation, données personnelles, retrait ciblé, pas de révocation automatique.
- **Qualification des sources** : nouveaux dossiers `references/qualification-des-sources.md`, avec preuves lues et non lues, décision par usage et limites. Aucune permission ne repose sur une preuve non lue ; les permissions PatriNat, UICN et « publication » de l'ancien registre sont abandonnées.
- **Méthode** :
  - un DOI différent ne prouve pas l'indépendance ;
  - « premier auteur et année » n'est qu'un indice ;
  - pas de hiérarchie mécanique entre les sources ;
  - des intervalles qui se chevauchent ne sont pas équivalents ;
  - une donnée historique reste historique ;
  - une observation ne prouve ni une population ni la reproduction ;
  - les biais des périodes tirées d'occurrences sont à signaler.
- **Skill** : lecture des références imposée avant de décider sur les droits ou la méthode ; nouvel exemple de réutilisation par opération.
- **Évaluations** :
  - 34 scénarios ;
  - contrôle de la décision, des références chargées, des citations et négations, contrôles conditionnels ;
  - répétitions des scénarios critiques ;
  - outil testé ;
  - 91 exécutions, jugement séparant contrôles automatiques, notation par Claude et revue indépendante.
- **Bilan** : table traçable des 118 champs exclus en 2026, sans valeurs (`docs/bilans/`).

## 1.0.0 — 29 novembre 2026 (non publiée) — rupture de périmètre

Application de la spécification v1.0 (`docs/SPECIFICATION-v1.0.md`). Le skill devient une méthode d'expertise sans script obligatoire, sans base, sans format imposé et sans publication. Détail élément par élément : `MIGRATION.md`.

- Nouveau skill `expert-faune`, qui remplace `fiche` :
  - `SKILL.md` concis : capacités de l'environnement, 8 règles absolues, méthode courte, réponse proportionnée ;
  - références chargées à la demande : `methode.md`, `sources.md`, `droits-et-ethique.md`, `formats.md` ;
  - 8 exemples couvrant 8 groupes animaux.
- Règles des versions 0.x réexprimées en méthode :
  - corroboration par origines indépendantes ;
  - compétence motivée ;
  - contextes et unités ;
  - preuves partielles ;
  - TAXREF prioritaire et non exclusif, avec la table des codes v18 ;
  - aucune autorisation implicite ;
  - photos et localisations protectrices ;
  - aucune validation humaine imposée.
- Code des versions 0.x déplacé dans `outils/` avec tous ses tests. Il ne fait plus partie du skill. Ses limites connues restent à traiter par tout consommateur qui le réutilise.
- Nouveaux :
  - tests de structure du skill (`tests/test_skill.py`) ;
  - évaluations (`evaluations/` : 15 scénarios, grille, outil d'exécution sur le skill installé, résultats versionnés).
- Documentation des versions 0.x regroupée dans `docs/historique-0.x/`.

## 0.2.0 — révision complète du 29 novembre 2026 (non publiée)

Révision après contre-analyse. Format de fiche 0.3 ; les fiches 0.1 et 0.2 se migrent sans nouvelle recherche (`efr.py migrer`).

- **Architecture** : paquet Python `skills/fiche/efr` (règles pures, configuration validée, intégrations isolées) et commande unique `scripts/efr.py`. Les anciens scripts (`decider.py`, `obligations.py`, `reformulation.py`, `migrer.py`, `valider.py`, `photos.py`, `taxref.py`, `rendre.py`) sont remplacés.
- **Droits** : registre v2 validé par schéma (hôte réel, chemin, DOI, portées, preuves lues et non lues) ; aucune autorisation implicite ; vérification de cohérence d'un identifiant explicite ; licences sans version inventée ; obligations complètes ; journal des usages (ajout seul, verrouillé) à la place des seuils qui autorisaient.
- **Export public** : recalcul systématique, exclusion effective des contenus refusés, des extraits et de toute localisation précise ; obligations reconstruites après filtrage ; vérification de l'export par la chaîne elle-même.
- **Preuves** : référence citée explicite, indépendance par origine (DOI ou premier auteur et année), compétence pour le fait précis, `plus_competente` seulement avec justification, preuves partielles, contextes normalisés et unités converties, valeurs textuelles traitées comme formulations, historique des remplacements par contexte.
- **TAXREF** : prioritaire sans être exclusif ; le code P ne prouve pas l'indigénat ; désaccords entre référentiels conservés ; téléchargement avec contrôle d'empreinte et extraction sûre.
- **Photos** : décision automatique retenue / écartée / « aucune photo fiable », sans validation humaine obligatoire ; indice d'identité jamais présenté comme une garantie ; contrôle visuel critère par critère.
- **Contrôles** : traces liées à la version du script, à l'empreinte du document et à celle des affirmations ; une trace absente, périmée, vide ou en échec bloque la publication.
- **Sécurité** : réseau HTTPS seulement, destinations internes refusées, redirections revérifiées, tailles bornées, Retry-After ; écritures atomiques dans un dossier neuf ; fiche fournie jamais modifiée ; extraction d'archive sûre ; HTML échappé.
- **Qualité** : `./ci.sh` (format, lint, typage, registre, tests, couverture avec seuils bloquants par module, bandit, pip-audit, plugin) ; workflow GitHub sur Python 3.10 et 3.12 ; tests de non-régression D1 à D26 ; démonstration commerciale de bout en bout (`docs/demonstration/`) ; matrice et rapport de révision (`docs/revision/`).

## 0.1.0 — à publier

Première version (V1 du cadrage v0.7).

- **Révision après relecture externe (28/11/2026)** : registre des ressources (`config/ressources.json`) et décision de réutilisation par ressource et par usage, avec prélèvements cumulés par jeu d'origine et profil commercial (remplace « usage ponctuel ») ; preuves détaillées (document consulté, ouvrage cité, consultation effective, passage, nature, limites) ; divergences conservées et remplacements historisés au lieu de l'éviction des compléments ; corroboration possible par deux sources secondaires indépendantes ; contrôles vérifiables (`execution.controles`, `valider.py`) ; obligations d'export (`obligations.py`, `reutilisation_fiche`) ; migration des fiches 0.1 (`migrer.py`) ; correction de l'affirmation sur Wikipédia et la CC BY-SA ; cas de test 22, 23, 28 à 38 et tests de cohérence.

- **Le skill extrait, il ne stocke pas** : il remet la fiche (`fiche.json` et `fiche.html`) dans un dossier de sortie, sans base, index ni compteur, et efface ses fichiers temporaires. Critères libres de l'utilisateur ; fiche existante fournie pour vérification ou enrichissement ; identifiant déduit de l'espèce (`EFF-TAXREF-<CD_REF>`). Cadrage v0.7.
- Photos proposées (jusqu'à 3 par orientation) avec une recommandation par orientation ; validation par l'utilisateur, jamais par le skill.

- Skill `fiche` : création, vérification, correction et enrichissement d'une fiche, entièrement automatiques.
- Export TAXREF v18 local : recherche par nom retenu, synonyme ou nom vernaculaire ; table officielle des codes de la colonne `FR` (France hexagonale et Corse) et décision associée.
- Règles de décision exécutables (`scripts/decider.py`) et 21 cas de test, dont la scission avec présence établie pour un seul taxon résultant.
- Sources de complément (Wikipédia et sites de même nature) : elles comblent seulement les champs qu'aucune source de référence ne renseigne, sont marquées comme telles, ne rendent jamais un champ « corroboré », et une valeur sans ouvrage cité reste « incertaine » (cas de test 22 à 24).
- Reformulation intégrale obligatoire, contrôlée par `scripts/reformulation.py` (aucune suite de 6 mots identiques à la page lue) ; liste des sites de complément avec, pour chacun, la politique de volume (usage systématique ou ponctuel) au regard du droit des bases de données.
- Section « Sources » numérotée en fin de page HTML ; appels [n] sur chaque champ ; fonction `references()` réutilisable.
- Essai sur 10 espèces de groupes différents (`docs/essais-10/`) : 82 % des champs documentés, dont 28 % par des compléments ; rapport et vérifications indépendantes.
- Le contrôle de reformulation porte sur le texte complet et brut de la page, jamais sur un résumé (reprises manquées lors de l'essai).
- Photos : deux photos par espèce (paysage et portrait) sous licence réutilisable, avec crédit prêt à afficher ; sources classées par qualité (photos primées de Wikimedia Commons, puis observations iNaturalist les plus appréciées) ; rattachement à l'espèce vérifié ; contrôle visuel obligatoire ; recadrage indiqué quand aucune photo de la bonne orientation ne convient (`scripts/photos.py`, règles et cas de test 25 à 27).
- Page HTML lisible de chaque fiche ou candidature (`scripts/rendre.py`), valeurs échappées, liens limités au web.
- Exemples réels produits par le skill de bout en bout : fiche Grenouille rousse (`docs/exemples/grenouille-rousse.json`) et candidature Grenouille des bois, absente de France (`docs/exemples/grenouille-des-bois-candidature.json`), avec leurs pages HTML.
- Correction : l'origine d'une preuve TAXREF n'est plus écrasée par l'origine biogéographique (relevé par le premier essai).
- Schémas JSON : fiche (11 familles d'enrichissement, bilan de couverture), candidature, affirmation, états, rapport d'exécution.
- Plugin et marketplace Claude Code.

Précisions de mise en œuvre par rapport au cadrage :

- Le code TAXREF C (cryptogène) est admis avec la qualification « établie » et l'origine « indéterminée », la section 7.3 du cadrage ne prévoyant pas d'origine inconnue.
- Le code G (ADN environnemental seulement) donne une candidature ; le code M (introduit non établi, domestique) une exclusion motivée.
- Un champ n'est « corroboré » que si chaque contexte (territoire, période, population, sauvage ou captivité) a au moins deux origines indépendantes.
