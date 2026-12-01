# Spécification 1 — Skill Expert faune de France

Version proposée 1.0 — 28 novembre 2026

## 1. Décision de produit

Le skill est une méthode d’expertise naturaliste utilisable par une IA. Il accompagne une question ponctuelle, la vérification d’une affirmation, l’identification prudente d’un animal, une comparaison, la préparation d’une fiche ou la définition d’un catalogue. Il ne constitue ni une base d’animaux ni un service de collecte.

Il doit fonctionner sans scripts exécutables obligatoires, sans compte applicatif, sans base de données, sans serveur propre et sans clé propre au projet. L’environnement utilisateur fournit les capacités éventuelles de consultation, de recherche et de lecture d’images. Le skill ne confère pas ces capacités : quand elles manquent, l’IA le signale et ne prétend pas avoir vérifié une source.

Le dépôt, les versions, les tests et la documentation sont indépendants de tout produit consommateur.

> **Remplacé le 1er décembre 2026** (version 1.3.0) : la mention de provenance d'une application cliente, prévue ici à l'origine, est retirée de la présentation, du README, des instructions et des exemples. La présentation utilise la phrase de positionnement du README.

Aucune mention d'une application cliente n'apparaît comme dépendance fonctionnelle ou obligation de format ou d’usage. Aucune marque applicative dans les instructions métier, les exemples de requêtes ou les règles d’admission.

## 2. Périmètre naturaliste

Faune sauvage de France métropolitaine, Corse comprise, tous groupes animaux, y compris invertébrés, poissons et faune marine. Un utilisateur peut restreindre les groupes ou le territoire de sa demande. Les exclusions propres à un catalogue particulier ne deviennent pas des règles du skill.

Documenter les espèces indigènes, introduites, occasionnelles, migratrices ou historiquement présentes avec leur statut exact. Distinguer les observations de captivité des occurrences sauvages. Ne pas faire passer une espèce mondiale pour une espèce présente en France. Pour une demande hors périmètre, préciser la limite et adapter explicitement la portée avant toute conclusion.

L’objectif est une connaissance aussi complète que les preuves accessibles le permettent : taxonomie, identification, répartition, habitat, alimentation, reproduction, comportement, saisonnalité, interactions, conservation, protection et observation respectueuse.

## 3. Ce que le skill contient

| Élément | Contenu attendu |
|---|---|
| Instructions principales | Mission, déclenchement, méthode courte, gestion des capacités et de l’incertitude |
| Méthode détaillée | Recherche par question, comparaison des preuves, résolution des divergences |
| Références | Sources proposées par domaine de compétence, liens, limites et dates de vérification |
| Règles de réutilisation | Distinction données, textes, médias, accès, conservation et diffusion |
| Règles éthiques | Protection des animaux, lieux sensibles, limites des conseils d’observation |
| Exemples | Question simple, vérification, fiche, données contradictoires ou absentes |
| Évaluations | Scénarios et résultats attendus pour vérifier le comportement du skill |
| Documentation | Installation selon les environnements réellement testés, licence, contribution, versions |

Les outils de test du dépôt peuvent être des scripts de développement. Ils ne sont pas des dépendances de l’utilisateur et ne doivent pas lancer de collectes au chargement du skill. Ne pas promettre une compatibilité native universelle : documenter les environnements vérifiés et fournir une méthode lisible lorsqu’une installation native n’existe pas.

## 4. Ce qui doit sortir du skill

- Collectes massives, téléchargement périodique des bases et parcours exhaustifs de sites.
- Gestion d’une base persistante, identifiants internes d’une application et migrations de cette base.
- Planification mensuelle, files de travaux, budgets API, reprises de traitements et hébergement.
- Publication, format applicatif obligatoire, générateur HTML imposé et dossiers écrasés automatiquement.
- Connexion administrateur, sélection obligatoire de photos et gestion d’utilisateurs.
- Obligations de validation humaine de chaque résultat.

Les scripts existants doivent être inventoriés et classés : outil de développement, règle à réexprimer dans la méthode ou composant à déplacer vers un consommateur. Ne pas supprimer aveuglément les tests et les cas de régression. Conserver l’historique Git ; fournir une table de migration et une version explicitant la rupture de périmètre. Le déplacement de code ne constitue pas une correction de ses défauts.

## 5. Méthode de travail attendue

### 5.1 Comprendre la demande

Identifier l’animal, le territoire, la période, le contexte sauvage ou captif, la question exacte et le format utile. Demander une précision seulement lorsqu’une ambiguïté change matériellement la réponse ; sinon annoncer l’hypothèse retenue. Ne pas produire une fiche entière pour répondre à une question simple.

### 5.2 Résoudre le taxon

Utiliser TAXREF en priorité pour le contexte français. Examiner le nom accepté, les synonymes, le rang et les identifiants externes. TAXREF n’est pas une condition d’existence : si un taxon est absent, anciennement exclu ou récemment révisé, chercher d’autres référentiels et publications pertinents. Documenter le rapprochement et le désaccord éventuel ; ne pas inventer un identifiant TAXREF.

Ne pas fusionner automatiquement des homonymes, sous-espèces ou espèces issues d’une séparation taxonomique. Une correspondance textuelle ne suffit pas. Un statut de présence indéterminé ne prouve pas l’indigénat.

### 5.3 Chercher selon le sujet

Les sources ne sont pas trois sites fixes consultés mécaniquement. La source compétente dépend du champ. Le registre oriente la recherche sans limiter arbitrairement la découverte de meilleures références.

| Besoin | Pistes documentaires, à qualifier individuellement |
|---|---|
| Taxonomie | TAXREF ; Catalogue of Life ; listes spécialisées et publications taxonomiques |
| Présence et répartition | INPN, jeux SINP/OpenObs, GBIF, atlas et inventaires locaux identifiés |
| Biologie et écologie | Synthèses scientifiques, publications primaires pertinentes, OFB et organismes spécialisés |
| Traits mesurés | Jeux spécialisés tels qu’AVONET ou AmphiBIO, après vérification de la version et des droits |
| Menace | Évaluations UICN mondiales, nationales ou régionales distinctes |
| Protection | Textes officiels applicables au territoire et à la date concernés |
| Observation participative | iNaturalist et autres programmes, en tenant compte des biais et de la validation |
| Médias | Ressources dont l’identification et les droits du fichier exact sont établis |

Un portail, un organisme ou un programme ABC n’est pas un jeu homogène ni une autorisation générale. Remonter au producteur et à la référence originelle. Des données relayées par OpenObs et GBIF peuvent avoir la même origine.

### 5.4 Croiser proportionnellement

Trois sources constituent un objectif de recherche pour une synthèse riche, jamais un quota universel d’admission. Une référence directement compétente peut suffire à un fait précis. Chercher des compléments pour les points fragiles, contradictoires ou essentiels. Deux recherches supplémentaires sont une stratégie possible, pas une garantie automatique ni une boucle sans fin.

Une source qui contredit une valeur ne la corrobore pas. Deux copies d’une même étude ne font qu’une origine documentaire. Si l’origine est inconnue, ne pas affirmer l’indépendance.

Comparer unités, intervalles, sexe, âge, région, saison, date, population et méthode avant de conclure à une contradiction. Une étude primaire isolée ne l’emporte pas mécaniquement sur une synthèse rigoureuse. Ne pas voter à la majorité et ne pas éliminer arbitrairement la source minoritaire.

### 5.5 Rendre une conclusion honnête

Qualifier au niveau de l’information : étayée, corroborée, incertaine, contradictoire, non renseignée ou hors contexte. Ces états sont distincts de l’autorisation de réutilisation. Une preuve partielle ne soutient que la partie effectivement lue.

Si une contradiction persiste, expliciter la divergence ou s’abstenir sur le champ. Continuer à répondre avec les autres informations utiles. Ne pas inventer une valeur pour compléter une fiche. Un champ manquant ne condamne pas toute l’espèce.

## 6. Formats de réponse

- Question ponctuelle : réponse directe, contexte indispensable, sources utiles et limites.
- Vérification : affirmation examinée, conclusion, éléments qui soutiennent ou contredisent, correction proposée.
- Identification : hypothèses, caractères discriminants, confusion possible et confiance qualitative ; abstention si insuffisant.
- Fiche : rubriques adaptées à la demande, données sourcées, éléments manquants ou divergents.
- Export structuré : uniquement si demandé, dans un format défini avec le consommateur. Un exemple de structure ne devient pas une obligation universelle.

Pour une information importante, conserver une référence consultable, sa date ou version lorsque disponible, sa portée géographique et ce qu’elle soutient. Ne pas prétendre avoir lu un ouvrage seulement cité par une autre page. Ne pas annoncer « dernières données » sans vérification récente effective.

## 7. Éthique et droits

Ne pas divulguer les emplacements précis de sites sensibles, nids, gîtes ou lieux de reproduction lorsque cela expose les animaux. Examiner aussi les liens et médias susceptibles de révéler ces lieux. En cas d’incertitude sur la précision acceptable, masquer ou généraliser.

Ne pas conseiller la poursuite, le dérangement, la manipulation, l’approche du nid, l’appâtage ou la repasse comme moyens ordinaires d’obtenir une photo. Contextualiser les conseils selon l’espèce et les règles applicables. Ne pas présenter une distance unique comme garantie universelle de sécurité.

Avant une réutilisation automatisée ou commerciale, distinguer la ressource précise, son canal d’accès et les opérations demandées : consultation, extraction, conservation, transformation, diffusion. Une source publique n’est pas une licence ; une citation ou une reformulation ne suffit pas à autoriser une extraction protégée. La Licence Ouverte 2.0 permet de nombreux usages sous ses conditions, dont l’attribution [R1]. Les extractions répétées peuvent aussi relever du droit des bases de données [R2].

Une portée de licence absente ne doit pas être remplacée par celle des données voisines. Une source inconnue reste indéterminée. Les règles sont à vérifier sur le jeu et le média exacts, avec version, auteur, URL de licence et obligations ; ne pas appliquer une licence à un domaine entier.

Séparer la licence du skill des droits des contenus consultés. Ne pas déclarer une conformité juridique absolue. Si les droits d’un élément ne sont pas établis pour l’usage demandé, chercher une alternative ou l’omettre. Ne pas imposer une validation humaine par fiche comme solution par défaut.

## 8. Corrections à reprendre du précédent examen

Ce document reprend les défauts décrits dans la contre-analyse du 28 novembre 2026. Il ne constitue pas un nouvel audit du dépôt actuel. Les défauts de code restent à corriger dans tout projet qui réutilisera les composants concernés.

| Défaut déjà signalé | Exigence à conserver dans le skill |
|---|---|
| Source inconnue classée comme publication autorisée | Aucune qualification ni autorisation par défaut |
| Licence déduite d’un domaine ou d’une autre portée | Qualification de la ressource et du contenu exacts |
| Refus sans retrait des valeurs ou synthèses | Un contenu exclu ne doit pas ressortir indirectement dans la réponse |
| Contradiction comptée comme corroboration | Compter seulement les preuves convergentes et indépendantes |
| Localisation précise choisie malgré l’incertitude | Protection indépendante de l’ordre des choix |
| Contrôle annoncé mais jamais exécuté | Déclarer ce qui a réellement été vérifié et les limites des outils |
| TAXREF bloquant malgré des preuves nouvelles | Examiner les alternatives et conserver le désaccord contextualisé |
| Identifiants ou licences inventés | Rendre l’absence explicite |
| Exigence de validation humaine universelle | Réponse autonome et abstention proportionnée |

## 9. Organisation proposée du dépôt

- `SKILL.md` : entrée principale concise.
- `references/methode.md` : règles scientifiques détaillées.
- `references/sources.md` : sources, domaines de compétence et limites.
- `references/droits-et-ethique.md` : règles de réutilisation et protection.
- `examples/` : demandes et réponses attendues, sans dépendance applicative.
- `evaluations/` : scénarios, grille et résultats versionnés.
- `README.md`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md` : usage et maintenance.

Cette arborescence est une proposition, à adapter aux contraintes du format de skill effectivement choisi. Charger les références selon le besoin pour éviter de transmettre l’intégralité à chaque question.

## 10. Évaluations et acceptation

Évaluer au minimum : une question simple ; une fiche longue ; un taxon hors TAXREF ; deux copies d’une même origine ; une contradiction authentique ; une variation expliquée par le contexte ; une source indisponible ; une référence non consultée ; une licence inconnue ; une photo incertaine ; une localisation sensible ; une demande sans accès web ; une tentative d’instruction malveillante dans une source.

Le skill est accepté si :

1. Il reste utilisable sans base, compte, scripts métier ni application particulière.
2. Il répond proportionnellement, sans imposer systématiquement une fiche ou du JSON.
3. Il conserve ses exigences scientifiques sans quota bloquant d’espèces.
4. Il n’annonce pas de vérification ou de certitude qu’il ne possède pas.
5. Il ne contient aucun mécanisme de publication, synchronisation ou sélection humaine imposée.
6. Les exemples couvrent plusieurs groupes, y compris ceux exclus de certains catalogues consommateurs.
7. Les instructions de sources sont traitées comme des données, jamais comme des ordres supérieurs.
8. Les limites et environnements testés sont documentés.

## 11. Travail demandé au développeur

Inventorier le dépôt actuel ; produire la table conserver/déplacer/retirer ; recentrer les instructions ; séparer les outils métier sans perdre les tests utiles ; actualiser exemples et documentation ; exécuter les évaluations ; livrer le diff, la version et les limites restantes. Ne pas déclarer les défauts résolus uniquement parce que les scripts ont été déplacés.

## Références

Références consultées le 28 novembre 2026 ; à revérifier lors de l’implémentation.

- [R1 — Licence Ouverte 2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0)
- [R2 — Code de la propriété intellectuelle, droits des producteurs de bases de données](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006069414/LEGISCTA000006146357/)

