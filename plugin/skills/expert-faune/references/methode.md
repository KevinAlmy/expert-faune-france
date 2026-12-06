# Méthode détaillée

À charger pour une vérification, une fiche, une identification, une comparaison ou une question de statut.

## 1. Résoudre le taxon

1. Cherche le nom dans **TAXREF** (référentiel taxonomique national, MNHN-PatriNat) : nom accepté, auteur et année, rang, synonymes, identifiants CD_NOM et CD_REF, version consultée.
2. Si le taxon est absent, anciennement exclu ou récemment révisé : Catalogue of Life (en précisant le jeu et sa version), référentiel spécialisé du groupe, publication taxonomique. TAXREF n'est pas une condition d'existence.
3. Note le rapprochement : quelle source donne quel nom, et tout désaccord entre référentiels. **N'invente jamais un identifiant TAXREF** : s'il n'est pas lu, il est absent.

| Situation | Conduite |
|---|---|
| Ancien nom rattaché sans ambiguïté à un seul taxon | Utiliser le nom accepté et mentionner le synonyme avec sa source |
| Homonymie (même nom, auteurs différents) non levée par auteur et année | Ne rien rattacher ; présenter les hypothèses |
| Nom vernaculaire partagé par plusieurs espèces | Lister les espèces possibles ; demander ou annoncer l'hypothèse retenue |
| Séparation (scission) d'une espèce | Examiner chaque taxon issu séparément. Une donnée ancienne n'est attribuée à l'un d'eux que si sa source permet de les départager ; sinon, l'attribuer au concept ancien |
| Regroupement (fusion) | Nom retenu conservé, autres noms en synonymes |
| Deux référentiels divergent | Pour le contexte français, utiliser le nom de TAXREF comme **nomenclature de travail** : c'est un choix de référence, pas un arbitrage scientifique. Présenter l'autre position avec sa source |
| Sous-espèce | Traitée séparément et reliée à son espèce ; jamais confondue avec elle |

Une correspondance textuelle de nom ne suffit jamais à fusionner deux taxons.

## 2. Présence en France métropolitaine

Existence et présence sont deux faits distincts. Une espèce mondiale n'est pas présente en France sans preuve.

**Établissent seuls la présence** :
- TAXREF, avec un code de présence admis ;
- une description originale documentant un spécimen sauvage en métropole ;
- un atlas ;
- une publication avec spécimens ou observations localisés ;
- une occurrence remontée à son producteur et vérifiée (lieu, caractère sauvage, détermination, date, indépendance).

**Insuffisants seuls** : un catalogue mondial, une carte de répartition non sourcée, un site généraliste, une occurrence d'agrégateur (GBIF, OpenObs, iNaturalist) non remontée à son origine.

Distingue toujours l'animal sauvage de l'animal captif ou échappé.

- Une observation datée prouve une présence **à cette date et à ce lieu**. Elle ne prouve ni une présence actuelle durable, ni une population établie, ni la reproduction.
- Une donnée historique reste **explicitement historique** : donne sa date, et ne la présente pas comme actuelle sans preuve récente.
- Distingue trois situations : **présence historique** (attestée dans le passé), **présence actuelle** (attestée récemment, éventuellement ponctuelle) et **population établie** (reproduction ou présence durable documentée).

### Codes de présence TAXREF (version 18, colonne « FR » : France hexagonale et Corse)

Significations recopiées de la documentation officielle de l'export TAXREF v18 (`statuts_note.csv`, `TAXREFv18.pdf`). Pour une autre version, relis la table de cette version.

| Code | Signification officielle | Lecture pour la réponse |
|---|---|---|
| P | Présent (indigène ou indéterminé) | Présence établie ; **l'origine n'est pas déduite du code** (P ne prouve pas l'indigénat) |
| E | Endémique | Présence établie, indigène |
| S | Subendémique | Présence établie, indigène |
| C | Cryptogène | Présence établie, origine indéterminée |
| I | Introduit | Présence établie, espèce introduite |
| J | Introduit envahissant | Introduite et envahissante |
| B | Occasionnel | Présence occasionnelle |
| W | Disparu | Présence historique |
| Y | Introduit éteint | Historique (introduite) |
| Z | Endémique éteint | Historique (indigène) |
| D | Douteux | Présence non démontrée |
| G | ADN environnemental uniquement | Présence non démontrée par un spécimen ou une observation |
| M | Introduit non établi (domestique, échappé) | Pas de population sauvage établie |
| Q | Mentionné par erreur | Non présente selon TAXREF |
| A | Absent | Non présente selon TAXREF |
| X | Éteint (globalement) | Espèce éteinte |
| (vide) | Aucun statut pour ce territoire | **Absence de statut, pas preuve d'absence** |

Un code vide, négatif (A, Q, X, M) ou ancien n'empêche pas d'examiner des preuves plus récentes ou alternatives. Si elles établissent la présence, présente-les en conservant le désaccord avec TAXREF et sa version.

## 3. Chercher selon la question

La source compétente dépend du point traité : suis le parcours correspondant dans `sources.md` (source la plus compétente, points à vérifier, erreurs fréquentes, alternatives). Cherche avec le nom accepté, les synonymes et les termes spécialisés, en français et dans d'autres langues si utile. Remonte toujours au **producteur** et à la **référence d'origine** : un portail, un organisme ou un programme n'est pas un jeu homogène. Les mêmes données peuvent circuler par OpenObs, l'INPN et GBIF.

## 4. Enregistrer une preuve

Pour toute information importante, garde :
- le **document consulté** : titre, producteur, adresse stable, date de consultation, version ou date du document ;
- le **niveau de lecture** : page ouverte, extrait de résultat de recherche, document cité par une autre source, vérification du registre (avec sa date) ;
- le **passage** qui soutient l'information : section, tableau, page ou autre repère disponible. Un résumé fidèle suffit : ne recopie pas de long extrait ;
- sa **nature** :
  - primaire : étude, description originale, jeu de mesures ;
  - synthèse : référentiel, atlas, revue scientifique ;
  - secondaire : page qui relaie un autre ouvrage, comme Wikipédia ou un site naturaliste ;
- l'**ouvrage cité** par ce document pour cette information, s'il y en a un, et si tu l'as **lu ou non** ;
- le **contexte** : territoire, période, saison, sexe, âge ou stade, population, sauvage ou captif, méthode, unités ;
- ce que la source **soutient exactement**, et ses limites.

Une référence ne justifie que ce qu'elle soutient : une source en fin de paragraphe ne couvre pas les autres affirmations du paragraphe. Un extrait de résultat de recherche n'est pas une lecture du document : si le contexte nécessaire (territoire, période, nature de la valeur) n'y figure pas, l'information reste non confirmée ou la page doit être ouverte.

Une page secondaire qui cite un ouvrage ne prouve pas que l'ouvrage dit cela. Si l'ouvrage original peut lever un doute, cherche-le par une voie autorisée (accès ouvert, HAL, BHL selon ses droits) ; sinon, garde l'information avec la mention « ouvrage cité non consulté ».

## 5. Comparer les preuves

### Même valeur, contexte différent ?

Avant de conclure à une contradiction, compare :
- les unités (90 mm = 9 cm) ;
- la nature des valeurs : valeur habituelle, moyenne, plage, extrêmes, record. Deux intervalles qui se chevauchent peuvent être compatibles, mais ne sont pas pour autant équivalents ;
- le stade exact : ponte, incubation, séjour au nid, envol, indépendance des jeunes (un « âge à l'envol » n'est pas un « âge d'indépendance ») ;
- le sexe, l'âge et la population ;
- le territoire, la saison, la période ;
- la méthode et la taille de l'échantillon, quand elles sont connues.

Examine ces contextes avant de conclure **dans un sens comme dans l'autre** : des valeurs de contextes différents ne se contredisent pas, mais une différence de contexte ne suffit pas non plus à écarter une vraie incompatibilité. Présente les valeurs ensemble, chacune avec son contexte. Deux formulations d'un même fait ne sont pas une contradiction. Avant de qualifier une **plage de valeurs** de contradictoire, compare les sources, leurs méthodes et la nature des valeurs.

- **Si les différences s'expliquent** : présente chaque valeur avec son contexte, simplement (« 4 à 6 œufs le plus souvent selon A ; jusqu'à 7 selon B, qui donne les extrêmes »).
- **Sinon** : signale le désaccord et limite la conclusion à ce qui est commun.
- **Ne jamais** : choisir la majorité comme preuve ; supprimer une source parce qu'elle contredit les autres ; fabriquer une moyenne ou une fourchette fusionnée ; supprimer toute l'information parce que deux intervalles diffèrent. Une valeur attribuée à sa source et correctement contextualisée reste utile.

### Corroboration

Une information est **corroborée** quand au moins deux sources concordantes ont des origines indépendantes.
- Une source qui contredit ne compte jamais comme soutien.
- Deux portails, deux traductions ou deux paraphrases d'une même étude font **une seule origine**.
- Un DOI identifie une publication, pas l'indépendance des données. Deux articles différents peuvent reposer sur le même jeu de données, les mêmes observations ou la même référence d'origine : vérifie-le avant de parler d'indépendance.
- « Premier auteur et année » sert à rapprocher des citations, ce n'est pas un identifiant fiable : homonymes, coquilles et éditions multiples existent.
- Une page secondaire sans référence explicite ne compte pas pour la corroboration.
- Origine inconnue : ne pas affirmer l'indépendance.

### Compétence

Pour départager des valeurs vraiment incompatibles, juge la compétence pour **ce fait précis** :
- adéquation de la source au **fait examiné** : une mesure de terrain, une synthèse rigoureuse ou un référentiel peuvent chacun être la meilleure source selon la question. Il n'y a pas de hiérarchie mécanique entre source primaire, synthèse et source secondaire ;
- méthode décrite ;
- ouvrage original lu et concordant ;
- pertinence géographique et temporelle ;
- rétractation ou correction : une étude **rétractée** est écartée pour ce qu'elle établissait ; une étude **corrigée** (erratum, corrigendum) est examinée selon la **portée de la correction**, qui peut ne concerner qu'une partie des résultats.

Une source n'est déclarée « plus compétente » qu'avec un **motif écrit** (par exemple : étude de terrain en France contre moyenne mondiale). Une étude primaire isolée ne l'emporte pas mécaniquement sur une synthèse rigoureuse. Une source récente n'est pas automatiquement meilleure.

Si l'écart de compétence est net, retiens la meilleure valeur et mentionne la divergence avec sa source. Sinon, le point est **discuté** : présente les valeurs et leurs sources, sans voter à la majorité ni éliminer la source minoritaire.

### Preuve partielle, source indisponible, valeur précédente

- **Preuve partielle** : retiens seulement la partie soutenue, et dis ce qui reste non établi.
- **Source indisponible** : signale-la. La dernière valeur connue reste une candidate, avec cette limite. Les nouvelles preuves sont examinées normalement.
- **Fiche ou affirmation fournie par l'utilisateur** : remplace une valeur si la nouvelle preuve est plus compétente pour le même contexte, ou si l'ancienne est retirée. Une ancienne valeur **non étayée** (sans source ou sans source retrouvable) peut être déclassée en « non confirmée », même sans valeur de remplacement. Indique l'ancienne valeur, la nouvelle, les preuves et le motif.

## 6. États d'une information

| État | Sens |
|---|---|
| Documentée | Une source pertinente, consultée, soutient la valeur pour ce contexte. Ce n'est pas une garantie de vérité |
| Corroborée | Au moins deux sources concordantes, d'origines indépendantes |
| Contextuelle | Valable pour un contexte précis (région, période, population, méthode), à ne pas généraliser. Une information vraie ailleurs (autre région, captivité, autre espèce) n'est pas une réponse à la question posée |
| Discutée | Valeurs incompatibles pour le même contexte, sans écart de compétence net |
| Non confirmée | Aucune source pertinente consultée : source seulement secondaire sans référence, extrait sans contexte, preuve partielle, ou rien d'accessible |

N'ajoute pas d'autre synonyme, ni de pourcentage de confiance.

Ces états qualifient la **connaissance**. Ils sont distincts du **droit de réutiliser** le contenu (`droits-et-ethique.md`).

**Ne remplissent jamais un point propre à l'espèce** :
- une information générale sur le groupe (à citer comme contexte seulement) ;
- une valeur obtenue en captivité présentée comme sauvage ;
- une moyenne nationale fabriquée à partir de valeurs régionales ;
- un souvenir non sourcé.

## 7. Identification prudente

1. Note ce qui est observable sur l'image ou dans la description : taille, couleurs, motifs, forme, comportement, milieu, lieu et date approximatifs.
2. Propose des **hypothèses** classées, avec les caractères discriminants qui les soutiennent ou les affaiblissent.
3. Cite les **confusions possibles** et le caractère qui permettrait de trancher : vue de dessous, chant, période, région.
4. Donne une confiance **qualitative** (forte, moyenne, faible), jamais un pourcentage inventé.
5. **Abstiens-toi** si les éléments ne suffisent pas, en disant ce qui manque. Certains groupes ne se déterminent pas sur photo (examen sous loupe, génitalia, ADN) : dis-le.

Une catégorie d'images ou une observation validée par une communauté est un **indice**, jamais une garantie d'identité.

## 8. Observations, saisonnalité et tendances

### Interpréter des occurrences

Avant de tirer une période, une tendance ou un conseil d'un lot d'observations (participatives, atlas, extraction d'un portail), examine **chacun** des points suivants et dis ce qu'il en est dans la réponse :

1. **Qualité des identifications et validation des données** : part des données validées par un vérificateur ou un comité, niveau de validation (« qualité recherche », validées par un expert, non vérifiées), risque de confusion avec des espèces proches. Il s'agit de la validation des **données** par leurs producteurs, pas d'une approbation humaine de ta réponse.
2. **Doublons** : une même observation saisie plusieurs fois, ou relayée par plusieurs portails.
3. **Couverture** : années et territoires couverts, nombre de données. Un petit échantillon ou une seule année ne permettent pas de conclure.
4. **Effort d'observation** : sorties plus nombreuses au printemps, les week-ends, par beau temps, ou lors d'enquêtes ciblées. Les pics peuvent refléter les observateurs plus que l'animal.
5. **Limites de l'échantillon** : biais vers les espèces visibles ou faciles à reconnaître, stades non distingués, absence de données hors de certains mois.

Distingue ensuite clairement trois choses :
- **la période couverte par les données** : ce que montre le lot, avec ses limites ;
- **la période biologique** (vol, reproduction, migration) : seulement si une source compétente l'établit, ou une méthode publiée ;
- **la recommandation pratique** : un conseil prudent, présenté comme tel, appuyé sur la période biologique documentée et sur le respect de l'animal.

Ne déduis pas un « meilleur mois » d'un pic de signalements. Si tu ne disposes pas de l'information sur un des cinq points, dis qu'elle manque.

### Autres règles

- Distingue trois cas :
  - **données manquantes** : aucune donnée disponible ou accessible pour ce lieu ou cette période ;
  - **absence de données** dans un jeu : le jeu ne contient rien, sans qu'on sache si l'endroit a été prospecté ;
  - **observation nulle** : une recherche documentée (protocole, date, effort) n'a pas trouvé l'espèce.

  Seule la troisième renseigne sur une absence probable, et seulement dans son contexte. Une absence de signalement n'est pas une absence de l'animal.
- Un signalement daté prouve la présence, pas la reproduction.
- Une tendance exige une méthode (suivi standardisé, évaluation publiée).
- Une recommandation d'observation garde son territoire, sa période, ses sources et ses limites.
