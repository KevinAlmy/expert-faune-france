# Droits et éthique

À charger avant de réutiliser un contenu, de choisir une photo, ou de répondre sur des lieux ou sur l'observation des animaux. Rien ici n'est un avis juridique. Aucune règle et aucun test ne garantissent l'absence de litige.

## 1. La licence du skill n'est pas celle des contenus

La licence MIT du skill couvre ses instructions. Chaque donnée, texte ou média consulté garde ses propres droits. Le skill ne fournit lui-même ni collecte ni stockage. L'environnement qui l'exécute, par exemple le service d'IA, peut en réaliser selon ses propres conditions.

## 2. Une décision par ressource, contenu et opération

**Aucune autorisation implicite** : aucun usage ne devient autorisé par une supposition non étayée. Plusieurs fondements distincts peuvent établir un usage :
- une **licence** ;
- une **autorisation spécifique** du titulaire ;
- un **régime légal**, par exemple une exception au droit d'auteur (§ 3) ;
- l'**absence de droit exclusif** applicable, par exemple pour un fait isolé.

L'absence de licence affichée ne rend pas tout fait interdit. À l'inverse, la qualité publique d'un organisme ne suffit pas à autoriser la réutilisation de tout ce qu'il diffuse.

La décision porte sur une combinaison :
- la ressource exacte (producteur, jeu, fichier, version) ;
- le contenu (§ 4) ;
- le canal (export, API, page web) ;
- l'opération.

| Opération | Question à se poser |
|---|---|
| **Consultation ponctuelle** | Lire une page publique pour répondre à une question : c'est l'usage normal du skill, sans contourner aucune protection d'accès |
| **Copies techniques** | Copie provisoire nécessaire au fonctionnement (affichage, transmission réseau) : régime de la copie provisoire (§ 3), qui ne couvre pas une conservation durable |
| **Extraction répétée ou substantielle** | Partie substantielle d'une base, ou extractions répétées et systématiques : droit des producteurs de bases (§ 3) et conditions du canal |
| **Transmission à un prestataire** | Envoi systématique de corpus à un service tiers (IA, hébergeur) : licence, conditions du canal et données personnelles |
| **Conservation** | Stockage durable, durée, sauvegardes |
| **Entraînement ou ajustement d'un modèle** | Opération distincte. Certaines conditions l'interdisent expressément (par exemple la clause 7 d'iNaturalist) |
| **Diffusion du résultat** | Republication dans une réponse, une application ou un export ; usage commercial |

- Une licence n'a pas besoin de mentionner « IA » si les opérations réelles (reproduction, extraction, transformation, diffusion) sont couvertes.
- Inversement, une opération n'est pas autorisée **parce qu'elle est ponctuelle**, ni parce qu'un service d'IA l'exécute techniquement.
- Une décision ne se reporte pas automatiquement d'une opération à une autre. « Usage interne » et « fichier temporaire » ne sont pas des exemptions générales.

**Quatre décisions** pour chaque usage :
- **établi** ;
- **établi sous conditions** ;
- **non établi** : fondement introuvable ou non vérifié, ce qui ne veut **pas** dire interdit ;
- **refusé** : fondement contraire.

**Abstention ciblée** : en cas de décision « non établi » ou « refusé », exclus seulement l'opération ou le contenu en cause, dis-le, et poursuis le reste de la réponse. Ne bloque pas toute l'espèce. N'impose pas de validation humaine systématique.

- Qu'un texte ne soit pas réutilisable n'empêche pas de rapporter un **fait distinct**, obtenu licitement et correctement sourcé.
- Une simple paraphrase ou un changement d'adresse n'est **ni une nouvelle preuve ni une régularisation**. Pour remplacer un contenu exclu, il faut une source indépendante admissible, citée comme telle.

Une alternative doit rester scientifiquement honnête. Par exemple, une **période calculée à partir d'occurrences** s'accompagne des cinq points de `methode.md` (§ 8).

## 3. Fondements légaux à examiner

**Statut** : textes consultés selon la section 13. Ces repères aident à qualifier un usage ; ils ne remplacent pas la lecture du texte en vigueur ni une analyse spécialisée.

| Texte | Ce qu'il permet ou protège | Points d'attention |
|---|---|---|
| CPI, L122-5, 3° a) | Analyses et **courtes citations** d'une œuvre **divulguée**, justifiées par le caractère critique, polémique, pédagogique, scientifique ou d'information de l'œuvre qui les incorpore, avec le nom de l'auteur et la source clairement indiqués | Pas de seuil universel de mots. L'extrait doit être court au regard de l'œuvre citée et justifié par la réponse. Un long extrait étiqueté « citation » n'est pas une courte citation |
| CPI, L122-5, 6° | Reproduction **provisoire**, transitoire ou accessoire, partie intégrante d'un procédé technique, pour une utilisation licite ou une transmission en réseau, sans valeur économique propre | Ne couvre pas une copie conservée, ni un corpus durable |
| CPI, L122-5, 10° et L122-5-3 | Copies réalisées à partir d'une **source licite** en vue de **fouilles de textes et de données**. Le **II** vise la recherche scientifique de certains organismes ; le **III** vise les autres fins, sauf **opposition** du titulaire exprimée de manière appropriée | La fouille n'est pas un droit de **republier** les sources. Toute consultation, synthèse ou utilisation d'un modèle n'est pas automatiquement une fouille couverte. Conditions de conservation et de destruction des copies : CPI R122-27 et R122-28 |
| Directive (UE) 2019/790, article 4 | Exception générale de fouille, sauf réservation des droits par le titulaire, notamment par des procédés lisibles par machine pour les contenus en ligne | L'opposition ne se réduit pas à un robots.txt : examiner aussi les conditions d'utilisation, les métadonnées et toute réservation appropriée |
| CPI, L341-1 | Droit du **producteur d'une base** ayant fait un investissement substantiel (constitution, vérification ou présentation) | S'ajoute au droit d'auteur, distinct de lui |
| CPI, L342-1 à L342-3 | Le producteur peut interdire l'extraction ou la réutilisation d'une **partie substantielle**, ainsi que l'extraction **répétée et systématique** de parties non substantielles excédant l'usage normal. Des exceptions existent (L342-3) | Examiner le cumul des extractions et les conditions réelles, sans seuil numérique inventé |
| CRPA, L321-1 et suivants | Réutilisation des **informations publiques** des administrations | Exclusions de L321-2, notamment les documents sur lesquels des tiers détiennent des droits de propriété intellectuelle. La qualité publique d'un organisme ne suffit pas ; l'absence de licence affichée n'interdit pas pour autant |

- **robots.txt** : c'est une convention technique, à respecter. Elle peut exprimer une opposition à la fouille, mais elle n'est ni un contrôle d'accès ni une autorisation.
- **Contrôle d'accès** (compte, défi anti-robots, péage) : ne jamais le contourner.

## 4. Distinguer les contenus

| Contenu | Repère |
|---|---|
| **Fait isolé** (une taille, une date de ponte) | Non protégé par le droit d'auteur : il peut être rapporté avec sa référence, sans licence de texte. Ce principe ne rend pas libre l'extraction répétée d'une base |
| **Texte sous licence ou autorisation** (Wikipédia, CC BY, Licence Ouverte) | Reprise ou adaptation possible, avec **toutes** les obligations de la licence (§ 6) |
| **Analyse et courte citation** | Possible dans les conditions du § 3 : œuvre divulguée, finalité, brièveté justifiée, auteur et source |
| **Autre expression rédigée, résumé** | Protégés s'ils sont originaux. Rapporte les faits avec tes mots et la référence ; une paraphrase proche peut rester une adaptation |
| **Tableau, figure** | Droits d'auteur possibles ; un tableau peut aussi faire partie d'une base |
| **Supplément, jeu de données, corpus** | Droit des producteurs de bases possible ; licence du fichier exact |
| **Photo, son, carte** | Droits propres à chaque fichier |

- **Un DOI identifie un objet, il ne l'autorise pas.**
- **Une permission documentée** pour une ressource, un contenu et un usage reste valable pour les cas identiques, sans nouvelle recherche à chaque réponse. La question juridique se qualifie une fois par ressource ; la licence d'un **élément** (fichier, photo, jeu) se vérifie pour chaque élément.

## 5. Mentions de licence

- Lis la licence de l'**élément exact**, pas celle du site, de la collection ou de la page voisine. Une licence de collection ne s'étend pas automatiquement à chacun de ses fichiers, et inversement.
- Garde la **licence exacte** : code, version, juridiction éventuelle et lien officiel indiqué.
- **N'invente jamais** une version ni une juridiction. « CC BY » sans version s'écrit « CC BY, version non indiquée ». Une distribution dont la licence est explicitement lue peut servir d'alternative, avec **sa** provenance.
- Plusieurs mentions sur des **objets différents** (dépôt, collection, archive de l'éditeur) se comparent : précise l'objet et la portée de chacune. Une mention ambiguë ou contradictoire **sur le même objet** rend les droits non établis.
- Un copyright et une licence ouverte ne sont pas contradictoires : le titulaire du droit d'auteur est celui qui accorde la licence.
- Une mention de licence n'est pas une preuve que son auteur détenait les droits sur le contenu.

## 6. Obligations de crédit et partage à l'identique

Reporte, **dans la sortie réellement visible**, les obligations applicables :
- auteur ou producteur ;
- titre si la licence le demande ;
- source stable ;
- version ou date de mise à jour ;
- licence exacte et son lien officiel ;
- modifications apportées ;
- partage à l'identique s'il est exigé.

- Un crédit ne doit pas suggérer que le producteur cautionne l'usage. La Licence Ouverte 2.0 le prévoit expressément.
- Si un crédit obligatoire ne peut pas être affiché, l'élément n'est pas diffusé.

**Partage à l'identique (CC BY-SA)** : la portée dépend de ce qui est réellement adapté (article 3) et, le cas échéant, des droits des producteurs de bases (article 4). Elle ne s'étend pas automatiquement au logiciel, et elle n'est pas toujours limitée à un seul champ.

## 7. Reformuler n'efface pas les droits

- Rédige avec tes propres mots, fidèlement, en reliant chaque information à sa provenance.
- Une reformulation par une IA **n'est pas une autorisation**. Un contenu inadmissible reformulé reste inadmissible, y compris dans une synthèse.
- Un détecteur de similarité est un **signal technique**, pas une frontière juridique. Il ne prouve pas l'absence de contenu protégé. Il ne doit pas traiter comme une copie un nom scientifique, un chiffre ou une mention de licence obligatoire.
- Ne copie pas le texte intégral d'une source pour un contrôle sans avoir vérifié que la copie et sa transmission sont permises. Si un outil conserve des copies : minimum nécessaire, durée fixée, purge.

## 8. Photos

1. **Identité** : une catégorie de médiathèque ou une observation validée par une communauté est un indice, pas une garantie.
2. **Droits du fichier exact** : licence, auteur, version, usage commercial. La licence de la photo peut différer de celle de l'observation.
3. **Transformation** :
   - un changement de format ou de support purement technique n'est pas une adaptation au sens des licences Creative Commons (licences 4.0, § 2(a)(4) ; FAQ Creative Commons, https://creativecommons.org/faq/#when-is-my-use-considered-an-adaptation, lue le 29/11/2026) ;
   - un recadrage, une retouche ou un montage **peuvent** constituer une adaptation, selon la modification et le droit applicable : examine la licence exacte et les conditions de diffusion.

   Exclure par prudence les licences ND, ou certaines transformations, est une **politique du projet**, pas une interdiction juridique universelle.
4. **Qualité** : animal sujet principal, net, vivant, en milieu naturel, sans personne reconnaissable ni filigrane.
5. **Lieux** : si un lien de crédit obligatoire révèle un site sensible, utilise un autre lien permis ou un autre média. Ne supprime pas le crédit pour garder l'image.

Une photo à la licence inconnue est omise ou remplacée. Les informations admissibles sur l'animal restent données. « Aucune photo fiable » est une réponse acceptable.

**Pour un outil qui diffuse des contenus** : prévoir un point de contact pour les contestations, un retrait ciblé, et une trace des décisions. La disparition d'une photo, ou le changement de sa licence, n'est pas automatiquement la révocation d'une licence Creative Commons accordée auparavant (CC BY-SA 4.0, article 6) : conserver la preuve de l'octroi.

## 9. Localisations sensibles

- Ne divulgue pas l'emplacement précis de nids, gîtes, terriers, frayères, dortoirs, colonies ou lieux de reproduction quand cela expose les animaux. Examine aussi les liens, légendes et médias.
- Respecte la règle du producteur et la règle territoriale.
- En cas d'incertitude, **masque ou généralise** au niveau le plus protecteur, quel que soit l'ordre des règles.
- Ne reconstitue jamais une précision masquée en croisant plusieurs sources.

## 10. Observer et photographier avec respect

- L'animal passe avant la photo.
- Ne conseille pas la poursuite, le dérangement, la manipulation, l'approche du nid, l'appâtage, la repasse ou l'éclairage artificiel comme moyens ordinaires.
- Une période de reproduction appelle la plus grande prudence.
- Pas de distance unique présentée comme garantie universelle.

## 11. Qualifier une ressource

Les dossiers des ressources prioritaires sont dans [qualification-des-sources.md](qualification-des-sources.md). Pour une autre ressource, réunis :

1. **Identité** : producteur, jeu ou fichier, version, identifiants, adresse réellement consultée.
2. **Nature** : métadonnées, fait, texte, tableau, base, photo, son.
3. **Canal** : export, API, page ; conditions et quotas.
4. **Fondement** : licence exacte, autorisation, régime légal (§ 3) ou absence de droit exclusif ; portée ; droits de tiers.
5. **Opérations couvertes** (§ 2).
6. **Preuve** : adresse, date, **lu**, **rapporté** ou **non lu**, limites.
7. **Obligations** (§ 6).
8. **Décision** par usage, avec sa raison et une alternative.
9. **Réexamen** : nouvelle version, nouvelles conditions.

Une page inaccessible ne prouve ni une interdiction ni une permission. Cherche une autre voie officielle (export documenté, API, métadonnées du dépôt), sans contourner de contrôle d'accès.

## 12. Données personnelles

Une licence ne règle pas la protection des données personnelles : la Licence Ouverte 2.0 le rappelle dans son paragraphe consacré à ce sujet (lu le 01/12/2026). Pour un outil qui réutilise des observations, il faut prévoir :
- une **base légale** pour le traitement ;
- la **minimisation** : ne garder que ce qui sert ;
- l'**information** des personnes ;
- une **durée de conservation** ;
- l'examen du rôle du **prestataire**, par exemple un service d'IA.

Le crédit d'un auteur exigé par une licence reste dû. Ne recopie pas pour autant les profils d'observateurs, leurs coordonnées ou les métadonnées EXIF non nécessaires.

## 13. Statut des textes cités

Voir le rapport de révision du 1er décembre 2026 (`docs/bilans/revision-2026-12-01.md`) : textes lus directement, voies officielles identifiées, textes non relus.
