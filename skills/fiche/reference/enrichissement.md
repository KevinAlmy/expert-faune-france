# Enrichissement complet

Cadrage v0.7, sections 8.5, 9.6 et 12. Toute création de fiche déclenche une passe complète sur toutes les familles pertinentes.

## Les familles à examiner

Clés JSON entre parenthèses (`familles` de `schemas/fiche.schema.json`).

| Famille | Informations recherchées, selon leur pertinence pour le taxon |
|---|---|
| Reconnaissance (`reconnaissance`) | Morphologie, dimensions et masse, variations selon sexe, âge et saison, stades, espèces proches, critères distinctifs, limites de détermination |
| Présence et répartition (`repartition`) | Aire documentée, présence métropolitaine et locale, indigénat ou introduction, statut historique ou occasionnel, résidente, migratrice ou hivernante |
| Habitats (`habitats`) | Milieux, microhabitats, substrats, végétation associée, altitudes, profondeurs, conditions écologiques, usage saisonnier |
| Alimentation (`alimentation`) | Régime, proies ou ressources, méthodes, variations selon âge, saison et milieu |
| Reproduction (`reproduction`) | Maturité, calendrier territorialisé, parade, accouplement, lieux et supports décrits à un niveau compatible avec leur protection, ponte ou portée, incubation ou gestation, fréquence, soins parentaux |
| Développement et longévité (`developpement`) | Œuf, larve, métamorphose, croissance, émancipation, dispersion, durée de vie, données sauvages et captives distinguées |
| Comportements (`comportements`) | Sociabilité, territorialité, communication, vocalisations décrites, déplacements |
| Activité et cycle annuel (`activite`) | Activité journalière, présence saisonnière, migration, mue, hibernation, diapause |
| Interactions écologiques (`interactions`) | Prédateurs, proies, compétiteurs, parasites, mutualismes, rôle écologique |
| Conservation (`conservation`) | Tendances étayées, menaces, évaluations territorialisées, protections, programmes, sensibilité de diffusion |
| Observation respectueuse (`observation_respectueuse`) | Indices de présence, traces, sons décrits, conditions de détection documentées, confusions, limites, risques de dérangement, précautions contextualisées |

L'identité, la traçabilité et la couverture sont portées par `identite`, chaque affirmation et `couverture`.

## Sources par famille

| Famille | Sources à privilégier (selon les droits du registre) | Sources secondaires utiles |
|---|---|---|
| Reconnaissance | Guides de détermination et synthèses spécialisées cités avec leur référence ; descriptions originales (BHL, ouvrages du domaine public) ; Plazi | Wikipédia (descriptions, critères) |
| Répartition | TAXREF (colonne FR), atlas nationaux et régionaux, rapportage Directive Habitats, GBIF et OpenObs (occurrences remontées à leur origine) | Wikipédia (aire générale) |
| Habitats | Atlas, synthèses (Cahiers d'habitats Natura 2000), publications écologiques | Wikipédia |
| Alimentation | Études de régime (contenus stomacaux, pelotes), synthèses ; jeux de traits ouverts quand leur licence est établie | Wikipédia |
| Reproduction | Atlas régionaux (phénologie), suivis publiés, études de terrain ; données d'occurrence avec stade de reproduction | Wikipédia |
| Développement et longévité | Études démographiques (capture-recapture), bases de longévité aux droits établis | Wikipédia |
| Comportements, activité | Publications, suivis acoustiques ou télémétriques, synthèses | Wikipédia |
| Interactions | Études de prédation et de parasitisme, synthèses | Wikipédia |
| Conservation | Listes rouges datées et territorialisées, BDC Statuts, textes officiels, rapportage | Wikipédia (pour situer seulement) |
| Observation respectueuse | Protocoles nationaux (Vigie-Nature, POP, STOC…), référentiel de sensibilité, recommandations des sociétés savantes (référence) | — |

Les jeux de traits (AVONET, AmphiBIO, EltonTraits, PanTHERIA) sont évalués dans `sources.md` : tant que leur licence de données n'est pas établie pour l'usage, ils servent de pistes vers les publications d'origine qu'ils citent.

## Procédure (§9.6)

1. Identité résolue, admission vérifiée, fiche minimale écrite.
2. Pour chaque famille : déterminer les champs pertinents pour le groupe (une famille sans objet porte `non_applicable` et une justification) ; chercher avec le nom retenu, les synonymes et les termes spécialisés, en français et dans d'autres langues si utile.
3. Pour chaque famille, les sources adaptées (tableau ci-dessous) : synthèses compétentes, jeux structurés, publications originales et ressources spécialisées, puis sources secondaires (Wikipédia et sites naturalistes, `sources.md`). Toutes les valeurs utiles sont gardées et comparées ; aucune source n'est écartée d'office.
4. Une affirmation distincte par valeur : source, origine, unité, plage, contexte (territoire, période, population, stade, sauvage ou captivité). Les variations géographiques et biologiques sont conservées.
5. État de chaque champ par les règles du paquet `efr` (commande `efr.py decider`, puis `efr.py publier` qui recalcule tout) ; restrictions de diffusion appliquées.
5 bis. **Dépendance aux sources secondaires.** Chaque champ documenté seulement par des sources secondaires déclenche une recherche ciblée d'une source primaire ou d'une synthèse pour ce champ (publication citée par la page, atlas, jeu structuré, archive ouverte), sans quota : chaque tentative est notée dans `recherches_complementaires` (requête, source, résultat, accès bloqué). Si l'ouvrage cité est accessible par une voie autorisée, le lire et renseigner `ouvrage_consulte`, `verification_originale` et `passage`.
6. Rendre : synthèse lisible, données structurées, références par champ, bilan de couverture ; pour chaque lacune, les recherches faites, leur résultat et la prochaine piste.
7. Passe terminée quand chaque famille pertinente a été examinée et les pistes prioritaires accessibles traitées. Si une limite réelle (temps, accès) interrompt le travail : thèmes restants dans `couverture.point_de_reprise` : ce sont les pistes pour une prochaine extraction, que l'utilisateur lancera en fournissant sa fiche (le skill ne garde rien).

## Observations, saisonnalité et recommandations (§8.5)

Avant toute synthèse d'occurrences : contrôler identité, doublons (identifiants d'origine ; à défaut, indicateur de doublon probable sans fusion arbitraire), dates, coordonnées et précision, caractère sauvage, producteur, protocole. Documenter l'emprise, les années, le nombre d'observations exploitables et l'effort de prospection s'il est connu.

Un pic de signalements décrit d'abord les données collectées : aucune période d'activité, fréquence, tendance ou chance d'observation n'en est déduite sans méthode, confrontée aux connaissances biologiques. L'absence de signalement reste qualifiée comme telle. Un signalement daté prouve la présence, pas la reproduction : les indices de reproduction viennent de comportements ou de stades documentés.

Une recommandation d'observation associe activité documentée, accessibilité autorisée et risque de dérangement, et conserve son territoire, sa période, ses preuves et ses limites.

## Ce qui ne remplit jamais un champ

- une information générale sur le groupe ou la famille (à citer comme contexte) ;
- une valeur captive présentée comme sauvage ;
- une moyenne nationale fabriquée à partir de valeurs régionales ;
- une connaissance non sourcée.

Aucune complétude absolue n'est déclarée.
