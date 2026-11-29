# Expert faune de France — dossier de code

> **Document figé, dépassé depuis la révision du 29 novembre 2026.** Il reproduit le code de la version 0.1 tel qu'il a été transmis pour la contre-analyse. Le code actuel est dans `skills/fiche/efr` ; les écarts relevés et leur correction sont décrits dans `docs/revision/`.

Document généré le 28 novembre 2026 depuis la branche `claude/skill-v0.1` du dépôt `KevinAlmy/expert-faune-france`. Chaque fichier est précédé d'une ligne qui explique son rôle. Les fiches produites et le cadrage complet ne sont pas inclus (voir le résumé).

## Sommaire

1. `skills/fiche/SKILL.md` — Procédure que Claude suit à chaque demande de fiche : règles absolues, étapes, outils à lancer.
2. `skills/fiche/reference/decisions.md` — Toutes les décisions automatiques, en tableau (version lisible de decider.py).
3. `skills/fiche/reference/sources.md` — Où chercher, sources secondaires, détecteur de similarité, politique de réutilisation, Wikipédia, ressources évaluées, références juridiques lues et non lues.
4. `skills/fiche/reference/enrichissement.md` — Les 11 familles, sources par famille, procédure d'enrichissement, dépendance aux sources secondaires.
5. `skills/fiche/reference/methode.md` — Résumé opérationnel de la méthode (identité, admission, preuves, statuts, droits).
6. `skills/fiche/config/ressources.json` — Registre des ressources : licence ou fondement par portée, obligations, usage commercial, droits sur la base, accès automatisé, pages officielles lues ou non lues.
7. `skills/fiche/config/profil-commercial.exemple.json` — Profil d'usage commercial (seuils prudents).
8. `skills/fiche/config/profil-projet.exemple.json` — Profil d'usage générique.
9. `skills/fiche/config/taxref-v18.json` — Export TAXREF v18 (adresse, empreinte) et table de décision par code de présence.
10. `skills/fiche/scripts/decider.py` — Règles de décision exécutables : admission, noms, scission/fusion, réutilisation (decider_reutilisation), preuves et divergences (decider_champ), photos, localisation.
11. `skills/fiche/scripts/obligations.py` — Applique les décisions de réutilisation à une fiche, rassemble les obligations d'export (reutilisation_fiche), compte et cumule les prélèvements par jeu d'origine.
12. `skills/fiche/scripts/reformulation.py` — Détecteur de similarité (6 mots identiques, proximité de structure) avec trace d'exécution vérifiable.
13. `skills/fiche/scripts/valider.py` — Validation : schémas JSON, puis cohérence des contrôles et des attributions d'export.
14. `skills/fiche/scripts/migrer.py` — Migration des fiches 0.1 au format 0.2.
15. `skills/fiche/scripts/photos.py` — Recherche de photos sous licence réutilisable (Commons primées, iNaturalist) avec crédit, orientation et vérification de l'espèce.
16. `skills/fiche/scripts/taxref.py` — Recherche d'un nom dans l'export TAXREF local.
17. `skills/fiche/scripts/rendre.py` — Page HTML d'une fiche : photos proposées, couverture, preuves détaillées, sources numérotées, conditions de réutilisation.
18. `skills/fiche/schemas/affirmation.schema.json` — Schéma d'une affirmation sourcée (preuve, nature, consultation, passage, réutilisation).
19. `skills/fiche/schemas/fiche.schema.json` — Schéma d'une fiche (familles, champs, photos, reutilisation_fiche).
20. `skills/fiche/schemas/candidature.schema.json` — Schéma d'une candidature.
21. `skills/fiche/schemas/etats.schema.json` — États des champs, des recherches et des entrées.
22. `skills/fiche/schemas/rapport-execution.schema.json` — Rapport d'exécution : sources, indisponibilités, contrôles, prélèvements, profil.
23. `tests/test_decisions.py` — Exécute chaque cas de tests/cas (dossier de preuves → décision attendue).
24. `tests/test_coherence.py` — Tests des contrôles vérifiables, des obligations d'export, du cumul et de l'attribution des ressources.
25. `tests/test_reformulation.py` — Tests du détecteur de similarité et de la bibliographie.
26. `tests/test_photos.py` — Tests des licences, crédits, orientations et auteurs des photos.
27. `tests/test_schemas.py` — Validation des exemples contre les schémas.
28. `tests/test_rendre.py` — Rendu HTML : échappement et liens.
29. `tests/outils/mesurer.py` — Mesures séparées : couverture, provenance, erreurs détectées, incertitudes, réutilisabilité.
30. `tests/outils/echantillon.py` — Échantillon reproductible d'affirmations confrontées aux passages des documents consultés.
31. `tests/cas/` — 38 cas de test (dossier de preuves et résultat attendu)


## `skills/fiche/SKILL.md`

**Rôle :** Procédure que Claude suit à chaque demande de fiche : règles absolues, étapes, outils à lancer.

````markdown
---
name: fiche
description: Extrait le maximum d'informations vérifiées sur une espèce de la faune sauvage de France métropolitaine (Corse comprise), tous groupes confondus (vertébrés, poissons, espèces marines, invertébrés), à partir d'un nom scientifique ou vernaculaire, et rend une fiche complète et sourcée — identité, présence qualifiée, toutes les familles d'informations avec la preuve de chacune, photos libres de droits proposées avec une recommandation — ou une candidature dont le motif est expliqué. Accepte des critères libres de l'utilisateur. Ne stocke rien : la fiche est remise à l'utilisateur, qui la garde et la valide dans son propre outil. Utiliser pour créer une fiche, vérifier ou enrichir une fiche fournie, ou pour toute question d'identité, de synonymie, de statut ou de sources sur une espèce animale de France métropolitaine.
argument-hint: "<nom scientifique ou vernaculaire> [critères libres] [chemin d'une fiche existante à enrichir ou vérifier]"
---

# Expert faune de France — procédure

Tu appliques la méthode du cadrage v0.7 (`docs/cadrage-v0.7.md` du dépôt). Ce fichier donne la procédure ; le détail est dans `reference/` :

- [reference/decisions.md](reference/decisions.md) : toutes les décisions automatiques. **Lis-le avant de décider.**
- [reference/methode.md](reference/methode.md) : identité, admission, preuves, contradictions, statuts, droits.
- [reference/enrichissement.md](reference/enrichissement.md) : les familles à examiner et la procédure d'enrichissement complet.
- [reference/sources.md](reference/sources.md) : où chercher selon la question, sources de complément, photos, état d'accès de chaque source.

**Ce que fait le skill : extraire et vérifier, puis remettre.** Il produit une fiche la plus complète possible et la remet à l'utilisateur. Il ne garde rien : pas de base de fiches, pas d'index, pas de compteur, et il ne relit jamais une fiche produite lors d'une exécution précédente. C'est l'utilisateur, ou son application, qui conserve les fiches, choisit les données et valide les photos. Deux personnes qui l'utilisent obtiennent donc chacune leurs propres fiches.

Règles absolues :

1. **Aucune décision du skill n'attend un humain.** Si les preuves ne suffisent pas : candidature, abstention ou champ contradictoire, avec motif. Ne demande jamais à l'utilisateur de valider une décision pendant l'extraction. Les photos sont **proposées** avec une recommandation ; leur validation appartient à l'utilisateur, après l'extraction.
2. **Aucune valeur inventée.** Toute valeur propre à l'espèce a une affirmation sourcée. Ce que tu sais « de mémoire » n'est pas une source : sers-t'en seulement pour savoir où chercher.
3. **Ne présente jamais une source comme consultée si tu ne l'as pas ouverte** pendant cette exécution. Une source indisponible est déclarée indisponible.
4. **Existence ≠ présence.** Un catalogue mondial établit l'identité, jamais la présence sauvage en métropole.
5. **Protection de la faune** : aucune indication exploitable vers des nids, gîtes, terriers ou rassemblements sensibles ; grain de localisation le plus protecteur ; aucune reconstitution par croisement.
6. **Reformulation intégrale, obligatoire.** Tu reprends des faits, jamais un texte : chaque valeur est réécrite avec tes propres mots et une autre construction ; ni copie, ni copie retouchée, ni traduction mot à mot. Seuls restent tels quels les noms, nombres, unités et intitulés officiels courts. Après chaque document lu, enregistre son texte **complet et brut** dans un fichier temporaire (pour Wikipédia, `action=raw` ; jamais un résumé d'outil de lecture) et lance `python3 "${CLAUDE_SKILL_DIR}/scripts/reformulation.py" <sortie>/fiche.json --source <fichier> --url <url> --enregistrer`. C'est un **détecteur de similarité, pas une garantie juridique** : réécris toute valeur signalée ; une valeur marquée « texte adapté probable » garde les obligations de la licence du texte. Si le contrôle ne peut pas être exécuté, déclare-le dans `execution.controles` (`statut: "non_execute"`, motif). N'annonce jamais un contrôle que tu n'as pas exécuté.
7. **Des preuves honnêtes.** Pour chaque valeur : le document consulté (`source`, `url`, `nature_source` : primaire, synthese ou secondaire), l'ouvrage d'origine (`origine` ; `reference_citee: false` si le document n'en cite aucun), si cet ouvrage a été lu (`ouvrage_consulte`, `verification_originale`), le passage qui soutient la valeur (`passage` : localisation, empreinte du texte) et les `limites`. Une référence citée par Wikipédia n'est jamais « vérifiée dans l'original » sans l'avoir lue. Quand l'original peut lever une incertitude, cherche à y accéder par une voie autorisée ; en cas d'échec, garde l'information secondaire avec sa limite et continue. La page HTML en tire une section « Sources » numérotée.
8. **Rien n'est conservé par le skill.** Les fichiers temporaires (textes de pages, photos téléchargées pour le contrôle visuel) sont effacés à la fin. Seul le dossier de sortie reste, remis à l'utilisateur.
9. **Réutilisation décidée, pas supposée.** Chaque contenu passe par le registre `config/ressources.json` (licence ou fondement, portée, attribution, modification, partage à l'identique, usage commercial, droits sur la base, accès automatisé) : `python3 "${CLAUDE_SKILL_DIR}/scripts/obligations.py" <sortie>/fiche.json [--profil …] [--cumul …] --ecrire` écrit la décision de chaque contenu et les obligations que tout export doit porter (`reutilisation_fiche`). Contenu refusé ou aux droits indéterminés : garde la référence et le motif, et cherche une autre source. Accès Wikimedia : User-Agent `ExpertFauneFranceBot/0.1 (https://github.com/KevinAlmy/expert-faune-france)`, requêtes une par une, aucun contournement de protection.

## Entrée

`$ARGUMENTS` contient :

- **un nom** scientifique ou vernaculaire (obligatoire) ;
- **des critères libres**, facultatifs, que tu appliques en plus de la méthode, par exemple : « insiste sur la reproduction », « territoire : Bretagne », « usage commercial », « 5 photos par orientation », « niveau grand public ». Les critères orientent la profondeur, l'ordre des recherches et la présentation ; ils n'assouplissent jamais les règles absolues. Note-les dans `execution.criteres` ;
- **le chemin d'une fiche existante**, facultatif, fournie par l'utilisateur (par exemple exportée de son application) : tu la vérifies ou tu l'enrichis, et tu rends une nouvelle version dans le dossier de sortie, sans la modifier sur place. Une fiche au format 0.1 est d'abord migrée (`scripts/migrer.py`). Réutilise le travail encore valable ; pour toute nouvelle valeur d'un champ existant, passe l'ancienne à `decider.py` comme `valeur_precedente` : remplacement seulement s'il est justifié, avec `historique_valeurs` ;
- **un profil** (`profil-projet.json`, ou critère « usage commercial ») et **un cumul de prélèvements**, facultatifs : fichier produit par `obligations.py cumul <dossier de fiches>` dans l'outil de l'utilisateur.

## Étape 0 — Préparer

1. **Dossier de sortie.** `EXPERT_FAUNE_SORTIE` s'il est défini, sinon `./expert-faune-sortie/<nom-en-minuscules-sans-accents>/`. Il reçoit `fiche.json` (ou `candidature.json`) et `fiche.html`. N'y lis rien d'une exécution précédente : s'il existe déjà, remplace son contenu.
2. **Export TAXREF.** C'est un référentiel officiel, pas une fiche. Cherche, dans cet ordre : la variable d'environnement `EXPERT_FAUNE_TAXREF` (dossier contenant `TAXREFvNN.txt`), `./data/taxref/v18/`, `~/.expert-faune-france/taxref/v18/` (cache local du référentiel). S'il est absent, télécharge-le si le réseau le permet, en vérifiant l'empreinte :
   - adresse et empreinte SHA-256 : `${CLAUDE_SKILL_DIR}/config/taxref-v18.json` (champ `export`) ;
   - décompresse au moins `TAXREFv18.txt` et `habitats_note.csv` dans `~/.expert-faune-france/taxref/v18/`.
   Si le téléchargement est impossible, continue par la voie hors TAXREF et déclare TAXREF indisponible dans le rapport.
3. **Profil de projet.** Si `./profil-projet.json` existe, applique-le (usage commercial, seuils de prélèvement, grain de localisation). Un critère « usage commercial » donné en entrée a le même effet que `config/profil-commercial.exemple.json`.

## Étape 1 — Résoudre l'identité

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/taxref.py" cherche --export "<dossier TAXREF>" --nom "<nom>"
```

Le script rend les taxons correspondants (nom retenu, synonyme ou nom vernaculaire), le CD_REF, l'auteur, les synonymes, l'habitat, le code de la colonne `FR` (France hexagonale et Corse) et la décision associée par la table officielle de correspondance.

- Un seul taxon au rang espèce : identité établie par TAXREF.
- Plusieurs (`"ambigu": true`) : applique [decisions.md](reference/decisions.md), section « Noms » (homonymie, vernaculaire partagé). Ne rattache jamais au hasard.
- Aucun : cherche l'identité dans le Catalogue of Life (ChecklistBank) ou un référentiel du groupe, puis la présence par la voie hors TAXREF (méthode §7.5).

Si le nom demandé est un synonyme, ou si les référentiels divergent (scission, fusion récente), dis-le dans la fiche (`identite.synonymes`, `historique`) : l'utilisateur rapprochera la fiche de celles qu'il conserve déjà.

## Étape 2 — Décider l'admission

Constitue un **dossier de preuves** (format des fichiers de `tests/cas/` du dépôt) puis applique les règles :

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/decider.py" dossier.json
```

Le script est la version exécutable de [decisions.md](reference/decisions.md) ; ses résultats sont testés. Il rend `creer_fiche`, `candidature`, `enrichir`, `exclusion`, `abstention`, `scission` ou `fusion`, avec le motif.

- `candidature` : écris `candidature.json` dans le dossier de sortie, au format `schemas/candidature.schema.json` (motif, preuve manquante, sources consultées, et dans `reexamen.declencheurs` les événements qui justifieraient une nouvelle extraction : nouvel export, **nouvelle publication**, nouvelle occurrence vérifiée, autre preuve pertinente) ; arrête l'enrichissement. Une espèce absente de TAXREF est admise dès que son identité et sa présence sauvage sont suffisamment étayées (voie hors TAXREF).
- `exclusion` : n'écris pas de fiche ; explique le motif (par exemple code M : domestique).
- `creer_fiche` ou `enrichir` : passe à l'étape 3.

## Étape 3 — Fiche minimale

Écris immédiatement `fiche.json` (`schemas/fiche.schema.json`) : identifiant, nom retenu, identité sourcée, présence qualifiée et sourcée (référentiel, colonne, code, signification), motif d'admission, familles à « non recherché ».

**Identifiant** : il se déduit de l'espèce, sans compteur, pour que la même espèce ait toujours le même identifiant : `EFF-TAXREF-<CD_REF>` ; hors TAXREF, `EFF-COL-<identifiant Catalogue of Life>` ; à défaut, `EFF-NOM-<nom scientifique en minuscules, espaces remplacés par des tirets>`.

## Étape 4 — Enrichissement complet

Suis [reference/enrichissement.md](reference/enrichissement.md) : parcours **toutes** les familles pertinentes, des synthèses compétentes vers les publications originales et les ressources spécialisées, en tenant compte des critères de l'utilisateur. Pour chaque information :

- une affirmation au format `schemas/affirmation.schema.json` (source, **origine**, date ou version, territoire, contexte, licence, date de consultation) ;
- l'état du champ par `decider.py` (contexte distinct ≠ contradiction ; deux copies = une origine ; licence et portée de groupe filtrées) ;
- l'état de recherche de la famille : `recherche_effectuee`, `recherche_partielle`, `recherche_sans_resultat`, `acces_indisponible` ou `non_applicable` (avec justification).

**Sources secondaires et dépendance.** Consulte aussi les sources secondaires (Wikipédia en français puis en anglais, sites listés dans [reference/sources.md](reference/sources.md)) pour tous les champs utiles : elles ne sont jamais écartées d'office, mais comparées par contexte et par compétence. Chaque champ documenté **seulement** par des sources secondaires déclenche une recherche ciblée d'une source primaire ou d'une synthèse (ouvrage cité, atlas, jeu structuré aux droits établis, archive ouverte) : note chaque tentative dans `recherches_complementaires`, y compris les accès bloqués. Respecte la décision de réutilisation de chaque ressource (règle 9).

Écris la fiche au fur et à mesure. Ce qui n'a pas pu être cherché (temps, accès) va dans `couverture.point_de_reprise` : ce sont les **pistes pour une prochaine extraction**, que l'utilisateur pourra relancer en fournissant sa fiche.

## Étape 4 bis — Photos proposées, avec recommandation

1. Dans un dossier temporaire : `python3 "${CLAUDE_SKILL_DIR}/scripts/photos.py" --nom "<nom retenu>" --max 4 [--profil profil-projet.json] --telecharger <dossier temporaire> --prefixe photo`. Le script ne propose que des photos dont la licence permet l'affichage et le recadrage, dont l'auteur est connu et dont le rattachement à l'espèce est vérifié (élément Wikidata ou observation iNaturalist validée), classées par qualité : photos primées de Commons d'abord, puis photos iNaturalist les plus appréciées.
2. **Regarde chaque image téléchargée** (outil de lecture d'image). Écarte celles qui ne respectent pas tous ces critères : l'animal est le sujet principal, net, entier ou presque, vivant, dans un milieu naturel ; ni main, ni personne, ni scène de prédation, ni animal mort, ni spécimen de collection, ni dessin, ni filigrane ; aucun nid, terrier ou gîte reconnaissable pour une espèce sensible.
3. Garde jusqu'à **3 photos par orientation** (`paysage`, `portrait`), sauf autre nombre demandé en critère. Pour chacune : `statut: "proposee"`, une phrase sur ce qu'elle montre (`controle_visuel`) et le crédit tel que le script le donne. Marque **une seule photo `recommandee: true` par orientation**, la plus belle, avec la raison dans `motif_recommandation`.
4. Pas de bon portrait (ou de bon paysage) : propose une photo admise de grand format avec la zone à découper dans `recadrage` (fractions de l'image), en gardant l'animal entier, et ajoute « recadrée » à son crédit : les licences CC exigent de signaler la modification.
5. Efface le dossier temporaire. Aucune photo admise : écris-le dans `couverture.point_de_reprise`.

La photo finale est choisie et validée par l'utilisateur dans son propre outil (`statut` passe alors à `validee`, avec qui et quand) : le skill ne le fait jamais.

## Étape 5 — Vérifier et remettre

1. Obligations : `python3 "${CLAUDE_SKILL_DIR}/scripts/obligations.py" <sortie>/fiche.json [--profil profil-projet.json] [--cumul cumul.json] --ecrire`.
1 bis. Valide : `python3 "${CLAUDE_SKILL_DIR}/scripts/valider.py" <sortie>/fiche.json` (schéma, contrôles réellement exécutés, attributions présentes dans l'export). Corrige jusqu'à `✔`.
2. Produis la page lisible : `python3 "${CLAUDE_SKILL_DIR}/scripts/rendre.py" <sortie>/fiche.json` (écrit `fiche.html` à côté).
3. Efface les fichiers temporaires (règle 8).
4. Réponds à l'utilisateur, en français :
   - **en tête** : sources réellement consultées (avec version) et indisponibilités ;
   - la décision et son motif ;
   - une synthèse lisible par famille : ce qui est établi, incertain, contradictoire, manquant ;
   - les photos proposées et les deux recommandées ;
   - le bilan de couverture et les pistes pour une prochaine extraction ;
   - les chemins de `fiche.json` et `fiche.html`, en rappelant que le skill ne les conserve pas.

Ne déclare jamais une fiche complète : l'état `fiche_documentee` exige une passe terminée et un bilan explicite des lacunes.
````


## `skills/fiche/reference/decisions.md`

**Rôle :** Toutes les décisions automatiques, en tableau (version lisible de decider.py).

````markdown
# Décisions automatiques

Cadrage v0.7, sections 6.3, 7, 9.4, 10 et 13. Version exécutable : `scripts/decider.py`, testée par `tests/cas/`. Aucune décision ne requiert de validation humaine : chaque situation a une décision et un motif enregistré.

## Admission

| Situation | Décision | Trace |
|---|---|---|
| Espèce dans TAXREF, code admis (table `config/taxref-vNN.json`) | `creer_fiche`, qualification du code | Version, colonne, code, signification |
| Absente de TAXREF, identité **et** présence établies par des sources suffisantes | `creer_fiche` immédiate, voie `hors_taxref`, rapprochement TAXREF prévu | Voie, sources, faits établis par chacune |
| Identité établie, présence non démontrée | `candidature` (`preuve_manquante: presence_sauvage_metropole`) | Motif, sources consultées, réexamen |
| Identité ambiguë | `candidature` avec hypothèses sourcées | Hypothèses, critère manquant |
| Code TAXREF D (douteux) ou G (ADNe seul) | `candidature` | Code et signification |
| Code M, Q, A, X ou aucun code | `exclusion` motivée (pas de fiche) | Code et signification |
| Code absent de la table de correspondance | `candidature`, motif « code non documenté pour cette version » | Code, version |
| Occurrence d'agrégateur non remontée à son origine | Pas une preuve ; `candidature` si c'est la seule | Motif |

**Suffisant seul pour l'identité** : TAXREF, description originale, référentiel taxonomique du groupe, Catalogue of Life.
**Suffisant seul pour la présence** : TAXREF (code admis), description originale documentant un spécimen sauvage en métropole, atlas, publication avec spécimens ou observations localisés, occurrence remontée à son origine et vérifiée (localisation, caractère sauvage, détermination, date, indépendance).
**Insuffisant seul** : catalogue mondial, répartition non sourcée, site généraliste, occurrence non remontée.

## Codes TAXREF v18 (colonne FR : France hexagonale et Corse)

| Code | Signification officielle | Décision | Qualification |
|---|---|---|---|
| P | Présent (indigène ou indéterminé) | fiche | établie, indigène |
| E | Endémique | fiche | établie, indigène |
| S | Subendémique | fiche | établie, indigène |
| C | Cryptogène | fiche | établie, origine indéterminée |
| I | Introduit | fiche | établie, introduite |
| J | Introduit envahissant | fiche | établie, introduite, envahissante |
| B | Occasionnel | fiche | occasionnelle |
| W | Disparu | fiche | historique |
| Y | Introduit éteint | fiche | historique (introduite) |
| Z | Endémique éteint | fiche | historique (indigène) |
| D | Douteux | candidature | — |
| G | ADNe uniquement | candidature | — |
| M | Introduit non établi (domestique, échappé) | exclusion | hors faune sauvage établie |
| Q | Mentionné par erreur | exclusion | — |
| A | Absent | exclusion | — |
| X | Éteint (globalement) | exclusion | — |
| (vide) | Aucun statut pour le territoire | exclusion | — |

Source des significations : `statuts_note.csv` et `TAXREFv18.pdf`, dans l'archive officielle (empreinte dans `config/taxref-v18.json`).

## Noms

| Situation | Décision |
|---|---|
| Ancien nom rattaché sans ambiguïté à un seul taxon | `enrichir` la fiche existante : ajout du synonyme et de sa source |
| Homonymie (même nom, auteurs différents) non levée par auteur et année | `abstention` : aucun rattachement, hypothèses conservées, réexamen |
| Nom vernaculaire partagé par plusieurs espèces | `abstention` : lister les espèces candidates, ne rien rattacher |
| Scission | Admission évaluée **séparément** pour chaque taxon résultant ; ancienne fiche → `concept_historique` relié aux nouvelles ; donnée réattribuée seulement si sa source permet de la départager, sinon attribution historique conservée (ni dupliquée, ni affectée arbitrairement) |
| Fusion | Fiche du nom retenu conservée ; autres fiches → `renvoi` ; aucun identifiant supprimé |
| Nom retenu différent entre deux référentiels | Nom du référentiel français conservé ; l'autre documenté comme hypothèse |
| Espèce admise hors TAXREF, intégrée plus tard | Rattacher l'identifiant TAXREF à la fiche existante ; jamais de seconde fiche |

## Champs

| Situation | Décision |
|---|---|
| Valeurs différentes dans des contextes différents (taxon, territoire, période, population, stade, sauvage/captivité, unité) | Toutes conservées avec leur contexte ; pas de moyenne ; pas une contradiction |
| Même contexte, valeurs différentes, une source nettement plus compétente (nature primaire > synthèse > secondaire, méthode, source désignée plus compétente) | Valeur de la plus compétente retenue ; les autres conservées dans `divergences`, avec leurs sources et le motif |
| Même contexte, compétences comparables | `contradictoire`, synthèse indéterminée, toutes les valeurs et sources conservées ; les autres champs restent exploitables |
| Source secondaire et source de référence | Comparées comme les autres : aucune éviction d'office |
| Deux sources qui reprennent le même ouvrage | Une seule origine |
| `corrobore` | Au moins deux origines indépendantes **dans chaque contexte** ; deux sources secondaires qui citent deux ouvrages différents peuvent corroborer (nature secondaire conservée) ; une source secondaire sans ouvrage cité ne compte pas |
| Source secondaire sans ouvrage cité, seule | `incertain` |
| Ouvrage cité non consulté | Documenté comme preuve secondaire, limite « ouvrage cité non consulté » |
| Ouvrage cité consulté qui ne soutient pas la valeur | Valeur écartée, alerte, autre source recherchée |
| Information générale sur le groupe | Identifiée comme telle ; ne remplit pas le champ propre à l'espèce |
| Réutilisation refusée ou indéterminée (licence, droits réservés au-delà du seuil, profil commercial) | Contenu non repris ; référence et motif conservés ; autre source recherchée |
| Nouvelle valeur pour un champ d'une fiche fournie | Remplacement seulement si la nouvelle preuve est plus compétente (ou l'ancienne retirée) ; `historique_valeurs` : ancienne, nouvelle, preuves, motif ; sinon `contradictoire` limité à ce champ |
| Source indisponible | Dernière version connue conservée ; « consultation indisponible » daté ; rien n'est effacé |

## Réutilisation

Version exécutable : `decider.decider_reutilisation`, registre `config/ressources.json`, voir `sources.md`. Chaque décision (`autorise`, `autorise_sous_conditions`, `refuse`, `indetermine`) est motivée ; les obligations (attribution, mention de modification, partage à l'identique, usage non commercial) sont recopiées dans `reutilisation_fiche` par `obligations.py`, et `valider.py` refuse une fiche dont un contenu repris n'a pas son attribution dans l'export.

## Photos

| Situation | Décision |
|---|---|
| Licence CC0, domaine public, CC BY, CC BY-SA | Admise si l'auteur est connu (sauf CC0 et domaine public) |
| Licence CC BY-NC ou CC BY-NC-SA | Refusée si le profil déclare un usage commercial ; sinon admise avec la restriction « usage non commercial » |
| Licence ND (pas de modification), droits réservés, licence inconnue, GFDL seule | Refusée : recadrer ou redimensionner serait interdit, ou la réutilisation n'est pas autorisée |
| Auteur inconnu | Refusée : le crédit exigé par la licence est impossible |
| Plus grand côté inférieur à 640 px | Refusée |
| Rattachement à l'espèce non vérifié (nom scientifique de l'élément Wikidata ou du taxon iNaturalist différent du nom retenu) | Refusée |
| Plusieurs photos admises | Jusqu'à 3 proposées par orientation après contrôle visuel, classées par qualité ; une seule recommandée par orientation, avec sa raison |
| Validation d'une photo | Jamais par le skill : toute photo sort avec `statut: proposee` ; l'utilisateur la valide ou la refuse dans son outil |
| Aucune photo admise | Pas une erreur : la fiche le dit, comme piste pour une prochaine extraction |

## Localisation

| Situation | Décision |
|---|---|
| Restriction connue | Grain le plus protecteur parmi les grains autorisés |
| Règle incertaine | Grain le plus protecteur ; levée automatique dès que la règle l'autorise |
| Toujours | Aucune reconstitution par croisement de données, de sources ou de métadonnées d'images |
````


## `skills/fiche/reference/sources.md`

**Rôle :** Où chercher, sources secondaires, détecteur de similarité, politique de réutilisation, Wikipédia, ressources évaluées, références juridiques lues et non lues.

````markdown
# Sources

Cadrage v0.7, section 8. Un skill n'a pas d'accès réseau propre : il consulte ce que l'environnement qui l'exécute autorise. Chaque exécution déclare les sources réellement consultées et les indisponibilités.

## Où chercher selon la question

| Question | Source prioritaire | Remarque |
|---|---|---|
| Nom de l'espèce | TAXREF (export local), puis Catalogue of Life (ChecklistBank) ou référentiel du groupe | Un identifiant officiel n'a pas besoin d'être confirmé ailleurs |
| Présence sauvage en métropole | Colonne `FR` de TAXREF, atlas, publication originale, occurrence remontée à son origine | Un catalogue mondial ne suffit pas |
| Protection juridique | Texte officiel en vigueur (Légifrance, EUR-Lex) | Jamais déduite de la menace |
| Risque de disparition | Évaluation Liste rouge datée et territorialisée | Territoire, population, date |
| Biologie, comportement, milieux | Publication scientifique, atlas, synthèse spécialisée aux références vérifiées | Stade, population, saison, unités |
| Restriction de diffusion d'une localisation | Règle du producteur et règle territoriale | Une règle régionale ne vaut pas partout |

## Sources secondaires (Wikipédia et sites naturalistes)

Les sources secondaires relaient un autre ouvrage. Elles sont consultées pour **tous** les champs utiles, en plus des sources de référence, et jamais écartées d'office : chaque valeur est comparée par contexte et par compétence (`decisions.md`, « Champs »). Une information lue sur une source secondaire est enregistrée comme telle :

- `source` et `url` : le document effectivement consulté ; `nature_source: "secondaire"` ;
- `origine` : l'ouvrage cité par ce document pour cette valeur (`reference_citee: false` s'il n'en cite aucun) ;
- `ouvrage_consulte` : vrai seulement si l'ouvrage cité a été lu pendant l'extraction ; `verification_originale` : `soutenue`, `partielle`, `non_soutenue` ou `non_verifiee` ;
- `passage` : localisation (section, paragraphe), empreinte SHA-256 du texte consulté, révision ;
- `limites` : ce qui restreint la portée de la valeur.

La présence d'une référence bibliographique ne permet jamais de déclarer l'information vérifiée dans l'ouvrage original. Quand l'ouvrage original peut lever une incertitude, chercher à y accéder par une voie autorisée (accès ouvert, HAL, BHL selon les droits de l'ouvrage, OpenAlex) ; en cas d'échec, garder l'information secondaire avec sa limite, et continuer les autres champs.

### Similarité textuelle

`scripts/reformulation.py` est un **détecteur de similarité**, pas une garantie juridique. Il signale toute suite d'au moins six mots identiques au document consulté (la valeur est alors réécrite) et mesure la proximité de structure : une valeur proche est marquée `texte_adapte` et porte les obligations de la licence du texte (attribution, mention de modification, partage à l'identique). Une reformulation peut rester une adaptation protégée ; une courte expression factuelle peut au contraire être librement utilisable. Le contrôle porte sur le texte complet et brut du document consulté et sa trace est enregistrée (`--enregistrer`).

### Réutilisation : une décision par ressource et par usage

Le registre `config/ressources.json` décrit chaque ressource par **jeu d'origine** (le même jeu diffusé par plusieurs sites reste un seul jeu) et par portée (faits, texte, données, images, sons) : licence ou autre fondement, attribution, modification, partage à l'identique, usage commercial, droits sur la base, conditions d'accès automatisé, date de vérification et pages réellement lues. `decider.decider_reutilisation` en tire, pour chaque contenu, une décision motivée :

| Politique de la ressource | Décision |
|---|---|
| `libre` (domaine public, CC0, faits sans droit de base opposable) | Contenu repris |
| `conditions` (Licence Ouverte, CC BY, CC BY-SA, informations publiques) | Contenu repris ; obligations portées par la fiche et ses exports |
| `reference_seulement` (droits réservés sur la base) | Contenu repris seulement si le cumul des prélèvements dans ce jeu, sur l'ensemble des fiches de l'utilisateur, reste sous le seuil fixé par son profil (0 par défaut) ; sinon référence conservée, autre source recherchée |
| `indeterminee` | Référence conservée, contenu non repris, autre source recherchée, réexamen |
| Droits fixés par élément (fichier Commons, photo iNaturalist, jeu GBIF, ouvrage BHL) | Licence de l'élément : NC refusée en profil commercial ; ND refusée si le contenu est adapté ou recadré |

Quelques champs prélevés dans chacune de milliers de fiches peuvent constituer une extraction répétée et systématique d'une base protégée (directive 96/9/CE, art. 7(5)). Le skill ne garde rien : c'est l'outil de l'utilisateur qui additionne les prélèvements (`obligations.py cumul <dossier>`) et les fournit à l'exécution suivante (`--cumul`).

### Wikipédia : ce qui s'applique réellement

- **Faits** (une taille, une date de ponte) : non protégés par le droit d'auteur ; les contributeurs renoncent à leurs droits sui generis sur les bases couverts par CC BY-SA 4.0 (conditions d'utilisation de Wikimedia, §7a : « Where you own Sui Generis Database Rights covered by CC BY-SA 4.0, you waive these rights »). Reprendre des faits de Wikipédia n'impose donc pas la CC BY-SA à la base de fiches. La citation reste une bonne pratique.
- **Texte adapté** (une description reformulée trop près du texte) : c'est un matériel adapté au sens de CC BY-SA 4.0 (§1). Il porte attribution (lien vers la page, §7g des conditions Wikimedia ; §3(a) de la licence), mention de la modification et licence CC BY-SA pour **ce texte** (§3(b)), pas pour le reste de la fiche.
- La clause §4 de la licence (une base qui reprend une part substantielle d'une base sous CC BY-SA devient matériel adapté) ne joue que pour des droits sui generis effectivement détenus ; ceux des contributeurs sont renoncés. Un profil peut fixer `seuil_part_substantielle` pour être alerté par prudence.
- **Images** : chacune a sa propre licence (Commons).

### Ressources évaluées

| Ressource | Statut vérifié le 28/11/2026 | Usage |
|---|---|---|
| Wikipédia, Wikidata, Commons | Conditions Wikimedia lues ; Wikidata CC0 ; Commons : licence par fichier, sans garantie de la Fondation | Faits libres ; texte adapté sous obligations ; images selon leur licence |
| BHL | Droits fixés ouvrage par ouvrage : domaine public, ou sous droits et presque toujours CC BY-NC-SA 4.0 | Selon l'ouvrage : en profil commercial, seuls les ouvrages du domaine public sont repris |
| AVONET (oiseaux) | Article sous CC BY ; licence du dépôt de données non lue (figshare protégé contre les robots) | Indéterminé : référence et piste ; à reprendre quand la licence du dépôt est lue |
| AmphiBIO (amphibiens) | Dépôt non lu (figshare protégé contre les robots) | Indéterminé |
| EltonTraits 1.0 (régime des oiseaux et mammifères) | « Copyright Authors », aucune licence ouverte (archive ESA) | Référence seulement ; aide à cibler les publications d'origine |
| PanTHERIA (mammifères) | « Copyright Authors », aucune licence ouverte (archive ESA) | Référence seulement |
| Sites naturalistes sous droits réservés | Droits réservés | Référence seulement (cumul sous le seuil du profil) |

Exclus : contenus payants ou derrière un compte, réseaux sociaux, sites qui interdisent la collecte automatisée ; aucune protection anti-robots n'est contournée. Accès aux sites Wikimedia : User-Agent descriptif avec contact (`ExpertFauneFranceBot/0.1 (https://github.com/KevinAlmy/expert-faune-france)`), requêtes en série, recul en cas de refus.

### Références juridiques consultées

Lues le 28/11/2026 : conditions d'utilisation de Wikimedia (§7) ; licences CC BY-SA 4.0 et CC BY 4.0 (textes juridiques, §1 à §4 et §8) ; Wikidata:Licensing ; Commons:Reusing content outside Wikimedia ; politique User-Agent de Wikimedia et API:Etiquette ; page « Copyright and Reuse » de BHL ; métadonnées de licence du Catalogue of Life (API ChecklistBank) et du jeu iNaturalist sur GBIF ; pages des archives ESA d'EltonTraits et PanTHERIA.
Non lues (accès automatisé refusé) : directive 96/9/CE sur EUR-Lex, Code des relations entre le public et l'administration sur Légifrance, conditions d'iNaturalist, de GBIF et du Catalogue of Life, Licence Ouverte sur le site d'Etalab, dépôts figshare d'AVONET et d'AmphiBIO, Plazi. Les règles qui s'y appuient restent marquées « à confirmer » dans le registre.

## Photos

But : deux belles photos par espèce, une en paysage et une en portrait (`scripts/photos.py`, étape 4 bis de `SKILL.md`).

| Source | Pourquoi | Licence | Identification de l'espèce |
|---|---|---|---|
| Wikimedia Commons : *Featured pictures*, *Valued images*, *Quality images* de la catégorie de l'espèce | Photos primées ou validées par des jurys (qualité technique, valeur d'illustration) | Par fichier : CC0, domaine public, CC BY, CC BY-SA le plus souvent | Catégorie Commons reliée à l'élément Wikidata vérifié par le nom scientifique |
| Wikidata, image principale (P18) | Image choisie pour représenter l'espèce | Celle du fichier Commons | Élément Wikidata vérifié par le nom scientifique |
| iNaturalist, observations « qualité recherche » classées par favoris | Grand choix, photos récentes, souvent en milieu naturel | Par photo ; seules CC0, CC BY, CC BY-SA (et NC sans usage commercial) sont demandées | Espèce validée par plusieurs observateurs |

Le contrôle visuel est obligatoire : les photos les plus appréciées ne sont pas toujours des portraits de l'animal (animal tenu en main, proie, cadrage lointain).

**Banques d'images (Unsplash, Pexels, Pixabay)** : non utilisées en V1.
- Les photos y sont souvent très belles et utilisables commercialement sans crédit obligatoire. Elles sont sous les licences propres à chaque site, pas sous Creative Commons. Ces licences interdisent notamment de constituer une collection qui concurrencerait le service.
- Mais l'espèce n'y est pas identifiée : les mots-clés disent « grenouille » ou « lézard », sans validation. Le risque d'une mauvaise espèce sur la fiche est élevé.
- Leur API demande une clé personnelle, et Unsplash impose d'afficher les images depuis ses serveurs.
- Elles pourront être ajoutées en dernier recours, avec le contrôle visuel et une mention « identification non vérifiée ».



État constaté lors de la construction du skill (27/11/2026). À revérifier à chaque usage.

| Source | Accès | Licence | État constaté |
|---|---|---|---|
| TAXREF v18, export officiel | `https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip` (empreinte dans `config/taxref-v18.json`) | Licence Ouverte 2.0 (Etalab) | Téléchargé et vérifié |
| TAXREF, service web (`taxref.mnhn.fr/api`) | API documentée | Licence Ouverte 2.0 | Refuse les accès automatisés (protection anti-robots) : ne pas contourner ; utiliser l'export |
| Catalogue of Life via ChecklistBank | `https://api.checklistbank.org/` (jeu `3LR`) | CC BY 4.0 | Accessible ; version 2026-11-11 constatée |
| GBIF (occurrences, noms) | `https://api.gbif.org/v1/` | Par enregistrement : CC0, CC BY, CC BY-NC | Accessible ; licence à lire sur chaque enregistrement |
| GBIF, copie de TAXREF (jeu `0e61f8fe-7d25-4f81-ada7-d970bbb2c6d6`) | API GBIF | CC BY 4.0 | Ancienne (03/2025), **sans statut de présence** : identité seulement |
| INPN, OpenObs, BDC Statuts | Sites et exports PatriNat | Selon la ressource | Hors ligne fin novembre 2026 (incident de sécurité signalé par le mainteneur) ; BDC disponible en export sur la page PatriNat (licence à vérifier avant usage) |
| Listes rouges (UICN France, régionales, mondiale) | Sites des évaluateurs | À vérifier par ressource | Non vérifié : conditions de réutilisation à contrôler avant reprise |
| iNaturalist | Directement ou via GBIF | Observations et médias sous licences distinctes | Non vérifié directement ; via GBIF, dédupliquer par identifiant d'origine |
| Atlas de la biodiversité communale (ABC) | Rapports et jeux des producteurs | Selon le producteur | Piste documentaire : une fiche de projet ne prouve rien sur une espèce |
| Littérature (HAL, revues) | API HAL, sites des revues | Selon l'éditeur | Lire le contenu avant toute affirmation |

## Origine des preuves

Plusieurs portails diffusent les mêmes jeux (INPN, BDC, UICN, GBIF, OpenObs, iNaturalist). Enregistrer le producteur et le jeu d'origine, et les identifiants d'origine des observations, pour ne compter chaque preuve qu'une fois. Le Catalogue of Life et ChecklistBank sont deux accès au même contenu : consigner le jeu et sa version.

Une indisponibilité déclenche la recherche d'une autre voie autorisée ; elle n'efface rien de ce qui était déjà étayé.
````


## `skills/fiche/reference/enrichissement.md`

**Rôle :** Les 11 familles, sources par famille, procédure d'enrichissement, dépendance aux sources secondaires.

````markdown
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
5. État de chaque champ par `decider.py` ; restrictions de diffusion appliquées.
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
````


## `skills/fiche/reference/methode.md`

**Rôle :** Résumé opérationnel de la méthode (identité, admission, preuves, statuts, droits).

````markdown
# Méthode de vérification

Résumé opérationnel du cadrage v0.7 (sections 6 à 9, 11 et 13). En cas de doute, le cadrage complet fait foi : `docs/cadrage-v0.7.md`.

## Identité stable (§6)

Chaque fiche porte un identifiant interne `EFF-…`, attribué à la création, jamais réutilisé, indépendant des noms et des identifiants externes. Elle conserve le nom retenu (auteur, année), les anciens noms et synonymes avec leur source, les identifiants externes avec leur version (TAXREF CD_NOM et CD_REF, Catalogue of Life, GBIF) et l'historique des rapprochements (date, décision, motif, sources).

Avant toute création : comparer aux fiches **et** aux candidatures existantes par nom retenu, synonymes, combinaison originale, auteur, année et identifiants externes.

## Admission (§7)

Deux faits distincts : **identité** et **présence à l'état sauvage** en France métropolitaine, Corse comprise. Tous les autres champs peuvent rester « non renseignés ».

Voie 1, TAXREF : espèces au rang ES, nom accepté (CD_NOM = CD_REF), code de la colonne `FR` admis par la table de correspondance de la version. Les taxons infraspécifiques sont conservés séparément et reliés à leur espèce.

Voie 2, hors TAXREF : admission immédiate si une source compétente établit identité et présence (voir `decisions.md`). Une même description originale peut établir les deux faits. Une occurrence d'agrégateur (GBIF, OpenObs, iNaturalist) n'étaye la présence qu'après remontée au producteur, au spécimen ou à l'observation d'origine, et vérification de la localisation, du caractère sauvage, de la détermination, de la date et de l'indépendance.

Réexamen automatique des candidatures, champs incertains et hypothèses : à chaque exécution qui les concerne, à chaque nouvel export ou nouvelle version de référentiel, à chaque nouvelle source pertinente.

## Preuves (§8.3, §9)

- Une source primaire compétente suffit pour le fait précis qu'elle établit.
- Trois sources : objectif de recherche, jamais quota. Pour une donnée manquante ou fragile, chercher d'abord deux sources complémentaires ciblées, puis poursuivre tant qu'une piste peut enrichir ou résoudre le champ. Aucun plafond.
- Enregistrer **l'origine** de la preuve, pas seulement le site : deux sites qui reprennent la même étude, ou un même jeu diffusé par INPN, GBIF et OpenObs, comptent pour une seule origine.
- Pour chaque affirmation : espèce, stade, sexe, population, territoire, saison, unités ; observation ponctuelle, tendance, synthèse ou recommandation ; autorité, méthode, pertinence géographique, actualité ; corrections et rétractations ; fait, inférence et conseil séparés.
- Une source récente n'est pas automatiquement meilleure. La dernière évaluation officielle reste la dernière disponible, même ancienne.
- Un titre, un DOI ou une notice ne prouvent pas que le contenu a été vérifié : il faut l'avoir lu.

## Divergences (§9.4)

Aucun vote. Comparer taxon, population, territoire, période et méthode ; identifier les dépendances ; remonter à l'origine ; trancher si une source est clairement plus compétente (motif enregistré) ; sinon champ `contradictoire`, synthèse indéterminée, toutes les valeurs conservées. Une évaluation régionale et une nationale différentes peuvent être exactes toutes deux. Une proposition taxonomique non intégrée au référentiel reste une hypothèse documentée.

## Statuts, conservés séparément (§11)

Aucune étiquette unique « sensible ». Distinguer : taxonomie ; présence (qualification, code, signification) ; **risque de disparition** (Liste rouge : catégorie, territoire, population, date ; codes officiels conservés tels quels ; un code absent n'est pas LC ; DD et NE ne signifient pas absence de risque) ; **protection juridique** (texte officiel en vigueur, article ou annexe, champ géographique ; jamais déduite de la menace) ; **sensibilité de diffusion** (règle du producteur et règle territoriale) ; caractère exotique ou envahissant (introduction, caractérisation écologique, inscription réglementaire, distinctes) ; autres réglementations (chasse, pêche, commerce, CITES) ; programmes de conservation ; précautions d'observation (conseils documentés, distincts des statuts).

## Droits et collecte (§13)

Ordre : exports officiels et jeux ouverts ; API documentées ; pages ciblées ; extraction automatisée seulement après contrôle des conditions. Jamais de contournement de connexion, de CAPTCHA, de paywall ni de protection anti-robots. Aucune donnée personnelle sans nécessité.

- GBIF : licence vérifiée **par enregistrement** (un même jeu mêle CC0, CC BY et CC BY-NC).
- iNaturalist : droits des observations et des médias distincts.
- Listes rouges, BDC Statuts, textes, médias : conditions de la ressource précise.
- Droits incertains : référence et lien conservés, contenu non repris.
- Usage commercial déclaré dans le profil : contenus NC exclus de cet usage.
- Rien sous accès restreint n'est versé dans un dépôt public.

## Localisations et respect de la faune (§13.3)

Restrictions appliquées à toutes les sorties ; aucune reconstitution d'une précision masquée ; aucune indication exploitable vers nids, gîtes, terriers ou rassemblements sensibles ; priorité à l'animal ; aucun conseil de poursuite, manipulation, déplacement ou intrusion ; aucune distance universelle, repasse, appâtage ou lumière artificielle sans éléments propres à l'espèce et au contexte. Une période de reproduction appelle la plus grande prudence, pas une recommandation d'observation.
````


## `skills/fiche/config/ressources.json`

**Rôle :** Registre des ressources : licence ou fondement par portée, obligations, usage commercial, droits sur la base, accès automatisé, pages officielles lues ou non lues.

```json
{
  "_commentaire": "Registre des ressources : conditions de réutilisation vérifiées, par jeu d'origine. Lu par decider.decider_reutilisation. Une entrée ne vaut que pour la portée indiquée (texte, données, images, sons) ; quand les droits varient d'un élément à l'autre (fichier, jeu, ouvrage), le niveau est « element » et la licence de l'élément fait foi. Les statuts « non lu » signalent une page officielle inaccessible lors de la vérification : la décision reste alors prudente. Ceci n'est pas un avis juridique.",
  "version": "2026-11-28",
  "valeurs": {
    "politique": {
      "libre": "réutilisation permise sans condition (domaine public, CC0, faits sans droit de base de données opposable)",
      "conditions": "réutilisation permise sous les obligations indiquées (attribution, mention de modification, partage à l'identique, usage non commercial)",
      "reference_seulement": "contenu non repris : seules la référence et le lien sont conservés, sauf si le cumul des prélèvements reste sous le seuil fixé par le profil",
      "indeterminee": "droits non établis : contenu non repris, référence conservée, autre source recherchée, réexamen"
    }
  },
  "ressources": [
    {
      "id": "taxref",
      "nom": "TAXREF (MNHN-PatriNat), export officiel",
      "jeu_origine": "taxref",
      "diffuse_par": [
        "assets.patrinat.fr",
        "taxref.mnhn.fr",
        "inpn.mnhn.fr",
        "TAXREF"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "Licence Ouverte 2.0 (Etalab)",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "mention de la source (MNHN-PatriNat, TAXREF) et de la date de dernière mise à jour (version)",
          "modification_autorisee": true,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "licencies"
        }
      },
      "acces_automatise": "export téléchargé une fois et vérifié par son empreinte ; le service web refuse les robots (ne pas contourner)",
      "verification": {
        "date": "2026-11-27",
        "preuves": [
          {
            "url": "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
            "statut": "lu (licence indiquée dans la documentation de l'export)"
          },
          {
            "url": "https://www.etalab.gouv.fr/licence-ouverte-open-licence/",
            "statut": "non lu le 2026-11-28 (connexion impossible)"
          }
        ]
      }
    },
    {
      "id": "catalogue_of_life",
      "nom": "Catalogue of Life (via ChecklistBank)",
      "jeu_origine": "catalogue_of_life",
      "diffuse_par": [
        "api.checklistbank.org",
        "checklistbank.org",
        "catalogueoflife.org",
        "Catalogue of Life",
        "ChecklistBank"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "CC BY 4.0",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "citation du jeu et de sa version (Catalogue of Life, version AAAA-MM-JJ)",
          "modification_autorisee": true,
          "mention_modification": true,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "licencies"
        }
      },
      "acces_automatise": "API ChecklistBank",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://api.checklistbank.org/dataset/3LR",
            "statut": "lu : license = cc by, version 2026-11-11"
          },
          {
            "url": "https://www.catalogueoflife.org/about/licensing",
            "statut": "non lu (403, accès automatisé refusé)"
          }
        ]
      }
    },
    {
      "id": "gbif",
      "nom": "GBIF (occurrences et noms) ; licence fixée par chaque jeu publié",
      "jeu_origine": "gbif:<identifiant du jeu>",
      "diffuse_par": [
        "api.gbif.org",
        "gbif.org",
        "GBIF"
      ],
      "niveau_droits": "element",
      "portees": {
        "donnees": {
          "licence": "par jeu de données : CC0, CC BY 4.0 ou CC BY-NC 4.0 (champ « license » de l'API)",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "citation du jeu de données (et DOI de téléchargement le cas échéant)",
          "modification_autorisee": true,
          "mention_modification": true,
          "partage_identique": false,
          "usage_commercial": "selon le jeu",
          "droits_bases": "licencies"
        }
      },
      "acces_automatise": "API publique ; licence à lire sur chaque jeu ou enregistrement",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://api.gbif.org/v1/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7",
            "statut": "lu : iNaturalist Research-grade Observations sous CC BY-NC 4.0"
          },
          {
            "url": "https://www.gbif.org/terms/data-user",
            "statut": "non lu (403, accès automatisé refusé)"
          }
        ]
      }
    },
    {
      "id": "inaturalist",
      "nom": "iNaturalist (observations, photos, sons)",
      "jeu_origine": "inaturalist",
      "diffuse_par": [
        "api.inaturalist.org",
        "inaturalist.org",
        "inaturalist-open-data.s3.amazonaws.com",
        "static.inaturalist.org",
        "iNaturalist"
      ],
      "niveau_droits": "element",
      "portees": {
        "images": {
          "licence": "par photo (champ license_code)",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "nom de l'auteur, licence, lien",
          "modification_autorisee": "selon la licence",
          "mention_modification": true,
          "partage_identique": "selon la licence",
          "usage_commercial": "selon la licence",
          "droits_bases": "non_applicable"
        },
        "donnees": {
          "licence": "par observation ; le jeu publié sur GBIF est sous CC BY-NC 4.0",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "modification_autorisee": true,
          "mention_modification": true,
          "partage_identique": false,
          "usage_commercial": "selon la licence",
          "droits_bases": "licencies"
        }
      },
      "acces_automatise": "API publique ; requêtes lentes et en série",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://www.inaturalist.org/pages/terms",
            "statut": "non lu (403, accès automatisé refusé)"
          },
          {
            "url": "https://www.inaturalist.org/pages/api+recommended+practices",
            "statut": "non lu (403)"
          }
        ]
      }
    },
    {
      "id": "wikipedia",
      "nom": "Wikipédia (toutes langues)",
      "jeu_origine": "wikipedia:<langue>",
      "diffuse_par": [
        "wikipedia.org",
        "Wikipédia",
        "Wikipedia"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "faits": {
          "licence": "aucune exigée pour les faits",
          "fondement": "faits non protégés par le droit d'auteur ; droits sui generis des contributeurs renoncés (conditions d'utilisation Wikimedia, §7a)",
          "politique": "libre",
          "attribution": false,
          "forme_attribution": "citation recommandée (bonne pratique, pas une obligation)",
          "modification_autorisee": true,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "renonces"
        },
        "texte": {
          "licence": "CC BY-SA 4.0 (et GFDL)",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "lien vers la page (historique des auteurs), mention de la licence et de la modification (§7g des conditions Wikimedia, §3(a) de la licence)",
          "modification_autorisee": true,
          "mention_modification": true,
          "partage_identique": true,
          "portee_partage_identique": "le seul texte adapté (matériel adapté), pas la base entière",
          "usage_commercial": "autorise",
          "droits_bases": "renonces"
        }
      },
      "acces_automatise": "User-Agent descriptif avec contact (et le mot « bot »), requêtes en série, recul exponentiel si refus",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use",
            "statut": "lu : §7a « Where you own Sui Generis Database Rights covered by CC BY-SA 4.0, you waive these rights » ; §7g attribution par lien ou liste d'auteurs"
          },
          {
            "url": "https://creativecommons.org/licenses/by-sa/4.0/legalcode.en",
            "statut": "lu : §1 matériel adapté, §3(a) attribution et mention de modification, §3(b) partage à l'identique, §4 droits sui generis, §8(a) usages permis sans autorisation"
          },
          {
            "url": "https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy",
            "statut": "lu"
          },
          {
            "url": "https://www.mediawiki.org/wiki/API:Etiquette",
            "statut": "lu"
          }
        ]
      }
    },
    {
      "id": "wikidata",
      "nom": "Wikidata (données structurées)",
      "jeu_origine": "wikidata",
      "diffuse_par": [
        "wikidata.org",
        "Wikidata"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "CC0 1.0",
          "fondement": "licence",
          "politique": "libre",
          "attribution": false,
          "modification_autorisee": true,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "renonces"
        }
      },
      "acces_automatise": "User-Agent descriptif avec contact, requêtes en série",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://www.wikidata.org/wiki/Wikidata:Licensing",
            "statut": "lu : données structurées sous CC0, texte des autres espaces sous CC BY-SA 4.0"
          }
        ]
      }
    },
    {
      "id": "wikimedia_commons",
      "nom": "Wikimedia Commons (images, sons) ; licence fixée par chaque fichier",
      "jeu_origine": "commons:<fichier>",
      "diffuse_par": [
        "commons.wikimedia.org",
        "upload.wikimedia.org",
        "Wikimedia Commons"
      ],
      "niveau_droits": "element",
      "portees": {
        "images": {
          "licence": "par fichier (page du fichier)",
          "fondement": "licence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "auteur, licence et lien, selon la page du fichier",
          "modification_autorisee": "selon la licence",
          "mention_modification": true,
          "partage_identique": "selon la licence",
          "usage_commercial": "selon la licence",
          "droits_bases": "non_applicable"
        }
      },
      "acces_automatise": "User-Agent descriptif avec contact, requêtes en série ; Wikimedia ne garantit pas l'exactitude des licences déclarées",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia",
            "statut": "lu : chaque fichier a ses propres exigences ; aucune garantie de la Fondation sur l'exactitude des licences"
          }
        ]
      }
    },
    {
      "id": "bhl",
      "nom": "Biodiversity Heritage Library ; droits fixés ouvrage par ouvrage",
      "jeu_origine": "bhl:<ouvrage>",
      "diffuse_par": [
        "biodiversitylibrary.org",
        "Biodiversity Heritage Library",
        "BHL"
      ],
      "niveau_droits": "element",
      "portees": {
        "texte": {
          "licence": "par ouvrage : domaine public, ou sous droits et numérisé avec autorisation, presque toujours CC BY-NC-SA 4.0 (champ « Copyright Status » / « License Type »)",
          "fondement": "licence ou domaine public",
          "politique": "conditions",
          "attribution": true,
          "modification_autorisee": "selon l'ouvrage",
          "mention_modification": true,
          "partage_identique": "selon l'ouvrage",
          "usage_commercial": "selon l'ouvrage",
          "droits_bases": "non_applicable"
        }
      },
      "acces_automatise": "API et site ; statut de chaque ouvrage à lire",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://about.biodiversitylibrary.org/help/copyright-and-reuse/",
            "statut": "lu : statut de droits par ouvrage ; ouvrages sous droits presque toujours en CC BY-NC-SA 4.0 ; domaine public apprécié selon le pays"
          }
        ]
      }
    },
    {
      "id": "patrinat_bdc",
      "nom": "BDC Statuts, référentiel de sensibilité, rapportage DHFF (PatriNat)",
      "jeu_origine": "patrinat:<jeu>",
      "diffuse_par": [
        "assets.patrinat.fr",
        "BDC Statuts",
        "PatriNat"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "non affichée sur la page de téléchargement",
          "fondement": "informations publiques produites par des établissements publics (OFB, MNHN, CNRS) : réutilisation libre avec mention de la source et de la date de mise à jour (Code des relations entre le public et l'administration, art. L321-1 et suivants)",
          "politique": "conditions",
          "attribution": true,
          "modification_autorisee": true,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "informations_publiques",
          "forme_attribution": "PatriNat (OFB-MNHN-CNRS-IRD), nom du jeu et version (date)"
        }
      },
      "acces_automatise": "fichiers téléchargeables",
      "verification": {
        "date": "2026-11-27",
        "preuves": [
          {
            "url": "https://assets.patrinat.fr/files/referentiel/BDC.zip",
            "statut": "lu : aucune licence indiquée"
          },
          {
            "url": "https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000031366350/LEGISCTA000031367685/",
            "statut": "non relu depuis l'environnement (403, accès automatisé refusé) ; à confirmer"
          }
        ]
      }
    },
    {
      "id": "uicn_listes_rouges",
      "nom": "Listes rouges (UICN Comité français, PatriNat, sociétés savantes)",
      "jeu_origine": "liste_rouge:<chapitre>",
      "diffuse_par": [
        "uicn.fr",
        "iucnredlist.org",
        "Liste rouge"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "faits": {
          "licence": "aucune pour les faits ; texte des rapports « tous droits réservés »",
          "fondement": "catégorie et critères d'une évaluation publiée (faits), citée avec sa référence",
          "politique": "conditions",
          "attribution": true,
          "forme_attribution": "référence complète de l'évaluation",
          "modification_autorisee": false,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "indetermine"
        }
      },
      "acces_automatise": "rapports PDF ; site mondial refusant les robots",
      "verification": {
        "date": "2026-11-27",
        "preuves": [
          {
            "url": "https://uicn.fr/",
            "statut": "lu : mention « tous droits réservés » sur le site"
          }
        ]
      }
    },
    {
      "id": "avonet",
      "nom": "AVONET (Tobias et al. 2022), traits morphologiques et écologiques des oiseaux",
      "jeu_origine": "avonet",
      "diffuse_par": [
        "AVONET",
        "figshare.com"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "article sous CC BY (Ecology Letters) ; licence du dépôt de données non lue",
          "fondement": "licence à confirmer sur le dépôt",
          "politique": "indeterminee",
          "attribution": true,
          "modification_autorisee": "indéterminé",
          "mention_modification": true,
          "partage_identique": false,
          "usage_commercial": "indetermine",
          "droits_bases": "indetermine"
        }
      },
      "acces_automatise": "dépôt figshare protégé contre les robots lors de la vérification",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://doi.org/10.1111/ele.13898",
            "statut": "licence de l'article cc-by selon OpenAlex"
          },
          {
            "url": "https://figshare.com",
            "statut": "non lu (202, vérification anti-robots)"
          }
        ]
      }
    },
    {
      "id": "amphibio",
      "nom": "AmphiBIO v1 (Oliveira et al. 2017), traits des amphibiens",
      "jeu_origine": "amphibio",
      "diffuse_par": [
        "AmphiBIO"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "non lue",
          "fondement": "à confirmer",
          "politique": "indeterminee",
          "attribution": true,
          "usage_commercial": "indetermine",
          "droits_bases": "indetermine"
        }
      },
      "acces_automatise": "dépôt figshare protégé contre les robots lors de la vérification",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://figshare.com/articles/dataset/Oliveira_et_al_AmphiBIO_v1/4644424",
            "statut": "non lu (202, vérification anti-robots)"
          }
        ]
      }
    },
    {
      "id": "eltontraits",
      "nom": "EltonTraits 1.0 (Wilman et al. 2014), régime et strates de recherche alimentaire des oiseaux et mammifères",
      "jeu_origine": "eltontraits",
      "diffuse_par": [
        "esapubs.org/archive/ecol/E095/178",
        "EltonTraits"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "aucune licence ouverte indiquée ; « Copyright Authors »",
          "fondement": "droits réservés",
          "politique": "reference_seulement",
          "attribution": true,
          "usage_commercial": "indetermine",
          "droits_bases": "reserves"
        }
      },
      "acces_automatise": "fichiers BirdFuncDat.txt et MamFuncDat.txt (empreintes MD5 publiées)",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://esapubs.org/archive/ecol/E095/178/",
            "statut": "lu : « Copyright Authors », aucune licence ouverte"
          }
        ]
      }
    },
    {
      "id": "pantheria",
      "nom": "PanTHERIA (Jones et al. 2009), traits des mammifères",
      "jeu_origine": "pantheria",
      "diffuse_par": [
        "esapubs.org/archive/ecol/E090/184",
        "PanTHERIA"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "donnees": {
          "licence": "aucune licence ouverte indiquée ; « Copyright Authors »",
          "fondement": "droits réservés",
          "politique": "reference_seulement",
          "attribution": true,
          "usage_commercial": "indetermine",
          "droits_bases": "reserves"
        }
      },
      "acces_automatise": "fichiers de l'archive",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://esapubs.org/archive/ecol/E090/184/",
            "statut": "lu : « Copyright Authors », aucune licence ouverte"
          }
        ]
      }
    },
    {
      "id": "sites_droits_reserves",
      "nom": "Sites naturalistes sous droits réservés (AmphibiaWeb, Animal Diversity Web, The Reptile Database, AnimalBase, sociétés savantes, DORIS, Oiseaux.net…)",
      "jeu_origine": "site:<hôte>",
      "diffuse_par": [
        "amphibiaweb.org",
        "animaldiversity.org",
        "reptile-database",
        "animalbase",
        "lashf.org",
        "sfepm.org",
        "opie.org",
        "lpo.fr",
        "doris.ffessm.fr",
        "oiseaux.net",
        "quelestcetanimal.com",
        "lepinet.fr"
      ],
      "niveau_droits": "ressource",
      "portees": {
        "faits": {
          "licence": "droits réservés",
          "fondement": "faits isolés non protégés par le droit d'auteur ; base protégée contre l'extraction répétée et systématique (directive 96/9/CE, art. 7(5))",
          "politique": "reference_seulement",
          "attribution": true,
          "usage_commercial": "indetermine",
          "droits_bases": "reserves"
        }
      },
      "acces_automatise": "pas de contournement des protections anti-robots",
      "verification": {
        "date": "2026-11-28",
        "preuves": [
          {
            "url": "https://eur-lex.europa.eu/eli/dir/1996/9/oj",
            "statut": "non lu depuis l'environnement (202, vérification anti-robots) ; référence citée de mémoire, à confirmer"
          }
        ]
      }
    },
    {
      "id": "literature",
      "nom": "Publications scientifiques (articles, thèses, rapports)",
      "jeu_origine": "publication:<doi ou référence>",
      "diffuse_par": [
        "doi.org",
        "hal.science",
        "persee.fr",
        "openalex.org"
      ],
      "niveau_droits": "element",
      "portees": {
        "faits": {
          "licence": "aucune pour les faits rapportés avec leur référence ; texte selon la licence de l'article",
          "fondement": "faits non protégés par le droit d'auteur ; citation de la référence",
          "politique": "libre",
          "attribution": true,
          "forme_attribution": "référence bibliographique complète",
          "modification_autorisee": true,
          "mention_modification": false,
          "partage_identique": false,
          "usage_commercial": "autorise",
          "droits_bases": "non_applicable"
        }
      },
      "acces_automatise": "selon l'éditeur ; pas de contournement de paywall",
      "verification": {
        "date": "2026-11-28",
        "preuves": []
      }
    }
  ]
}
```


## `skills/fiche/config/profil-commercial.exemple.json`

**Rôle :** Profil d'usage commercial (seuils prudents).

```json
{
  "_commentaire": "Profil d'un projet à usage commercial (par exemple une application payante). Copiez-le en profil-projet.json. Les seuils sont des choix prudents, pas des seuils juridiques.",
  "nom_projet": "projet-commercial",
  "version": "1",
  "usage_commercial": true,
  "seuil_fiches_ressource_reservee": 0,
  "seuil_part_substantielle": null,
  "regles_diffusion": {
    "grain_localisation_maximal": "maille_10km"
  }
}
```


## `skills/fiche/config/profil-projet.exemple.json`

**Rôle :** Profil d'usage générique.

```json
{
  "_commentaire": "Profil d'un projet qui exploite le catalogue (cadrage §2 et §15). Il ne modifie jamais le contenu du catalogue : il dit seulement ce que le projet en exploite. Copiez ce fichier dans votre projet et adaptez-le.",
  "nom_projet": "mon-projet",
  "version": "1",
  "groupes_exploites": ["Oiseaux", "Mammifères", "Reptiles", "Amphibiens", "Poissons", "Insectes"],
  "qualifications_exploitees": ["etablie", "occasionnelle", "historique"],
  "usage_commercial": false,
  "regles_diffusion": {
    "grain_localisation_maximal": "maille_10km"
  },
  "textes_affichage": {
    "non_renseigne": "Information non disponible",
    "contradictoire": "Information en cours de vérification"
  }
}
```


## `skills/fiche/config/taxref-v18.json`

**Rôle :** Export TAXREF v18 (adresse, empreinte) et table de décision par code de présence.

```json
{
  "version": "18",
  "export": {
    "fichier": "TAXREF_v18_2025.zip",
    "fichier_taxons": "TAXREFv18.txt",
    "date_fichiers": "2025-01-09",
    "source": "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
    "page": "https://www.patrinat.fr/fr/page-temporaire-de-telechargement-des-referentiels-de-donnees-lies-linpn-7353",
    "sha256": "a6963ea1a3baec3220f0bf76b43eaa9b49d0c0eecd5ab72294b760adf78897a7",
    "taille_octets": 60582042,
    "licence": "Licence Ouverte 2.0 (Etalab)",
    "producteur": "Muséum national d'Histoire naturelle (MNHN), PatriNat",
    "telecharge_le": "2026-11-27"
  },
  "documentation": {
    "notice_codes": "statuts_note.csv (dans l'archive)",
    "documentation": "TAXREFv18.pdf (dans l'archive)",
    "colonne_territoriale": "FR",
    "definition_colonne": "Statut biogéographique en France hexagonale et Corse (TAXREFv18.pdf, description des champs)"
  },
  "filtre_especes": {
    "regne": "Animalia",
    "rang": "ES",
    "nom_accepte": "CD_NOM == CD_REF"
  },
  "codes": {
    "P": { "signification": "Présent (indigène ou indéterminé)", "decision": "fiche", "qualification": "etablie", "origine": "indigene" },
    "E": { "signification": "Endémique", "decision": "fiche", "qualification": "etablie", "origine": "indigene" },
    "S": { "signification": "Subendémique", "decision": "fiche", "qualification": "etablie", "origine": "indigene" },
    "C": { "signification": "Cryptogène", "decision": "fiche", "qualification": "etablie", "origine": "indeterminee" },
    "I": { "signification": "Introduit", "decision": "fiche", "qualification": "etablie", "origine": "introduite" },
    "J": { "signification": "Introduit envahissant", "decision": "fiche", "qualification": "etablie", "origine": "introduite", "envahissant": true },
    "B": { "signification": "Occasionnel", "decision": "fiche", "qualification": "occasionnelle" },
    "W": { "signification": "Disparu", "decision": "fiche", "qualification": "historique" },
    "Y": { "signification": "Introduit éteint", "decision": "fiche", "qualification": "historique", "origine": "introduite" },
    "Z": { "signification": "Endémique éteint", "decision": "fiche", "qualification": "historique", "origine": "indigene" },
    "D": { "signification": "Douteux", "decision": "candidature", "motif": "présence douteuse selon TAXREF (code D)" },
    "G": { "signification": "ADNe uniquement", "decision": "candidature", "motif": "détection par ADN environnemental seulement, non confirmée morphologiquement (code G)" },
    "M": { "signification": "Introduit non établi", "decision": "exclusion", "motif": "introduit non établi, domestique ou échappé : hors faune sauvage établie (code M)" },
    "Q": { "signification": "Mentionné par erreur", "decision": "exclusion", "motif": "mentionné par erreur sur le territoire (code Q)" },
    "A": { "signification": "Absent", "decision": "exclusion", "motif": "absent du territoire selon TAXREF (code A)" },
    "X": { "signification": "Eteint", "decision": "exclusion", "motif": "taxon globalement éteint, sans présence métropolitaine attestée par ce code (code X)" },
    "": { "signification": "Aucun statut pour le territoire", "decision": "exclusion", "motif": "aucun statut biogéographique pour la France hexagonale et la Corse" }
  },
  "comptage_v18": {
    "especes_animales_acceptees": 136236,
    "fiches": 64657,
    "candidatures": 710,
    "detail_par_code": { "P": 59012, "E": 2895, "S": 767, "C": 116, "I": 1371, "J": 118, "B": 252, "W": 74, "Y": 43, "Z": 9, "D": 710, "G": 0, "M": 278, "Q": 383, "A": 16667, "X": 64, "": 53477 }
  }
}
```


## `skills/fiche/scripts/decider.py`

**Rôle :** Règles de décision exécutables : admission, noms, scission/fusion, réutilisation (decider_reutilisation), preuves et divergences (decider_champ), photos, localisation.

```python
#!/usr/bin/env python3
"""Règles de décision automatiques du skill (cadrage v0.7, sections 6, 7, 9 et 10).

Ce module est la version exécutable de reference/decisions.md. Il ne cherche
rien : il reçoit un « dossier de preuves » (JSON) déjà constitué et rend la
décision, son motif et la trace à conserver. Il n'existe aucune décision qui
attende une validation humaine : quand les preuves manquent, la décision est
une abstention motivée (candidature, champ contradictoire, rattachement
suspendu) avec réexamen automatique.

Usage : python3 decider.py dossier.json   (ou lecture sur l'entrée standard)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Section 7.5 : ce qui suffit seul pour chaque fait.
IDENTITE_SUFFISANTE = {"taxref", "description_originale", "referentiel_groupe", "catalogue_of_life"}
PRESENCE_SUFFISANTE = {
    "taxref",
    "description_originale_specimen_metropole",
    "atlas",
    "publication_localisee",
    "occurrence_verifiee",
}
# Section 7.3 : qualifications et admission.
QUALIF_ADMISES = {"etablie", "occasionnelle", "historique"}
QUALIF_CANDIDATES = {"douteuse"}
QUALIF_EXCLUES = {"captive_ou_domestique", "absente", "erreur"}
# Section 7.6 : ce qui justifie une nouvelle extraction (le skill ne garde rien ; l'utilisateur relance).
DECLENCHEURS_REEXAMEN = [
    "nouvel export ou nouvelle version d'un référentiel (TAXREF, Catalogue of Life)",
    "nouvelle publication ou nouvel atlas documentant le taxon",
    "nouvelle occurrence vérifiée jusqu'à son origine",
    "réouverture d'une source jusque-là inaccessible",
]


def _origines(preuves: list[dict]) -> set[str]:
    """Deux copies d'une même étude = une seule origine (section 8.3)."""
    return {p.get("origine") or p.get("source") for p in preuves}


def _faits_identite(dossier: dict) -> tuple[str, list[dict]]:
    identite = dossier.get("identite", {})
    if identite.get("ambigue"):
        return "ambigue", identite.get("hypotheses", [])
    preuves = [p for p in identite.get("preuves", []) if p.get("type") in IDENTITE_SUFFISANTE]
    return ("etablie" if preuves else "non_etablie"), preuves


def _faits_presence(dossier: dict) -> tuple[str, str | None, list[dict], str]:
    """Rend (état, qualification, preuves retenues, motif)."""
    presence = dossier.get("presence", {})
    taxref = presence.get("taxref")
    if taxref:
        decision = taxref.get("decision")
        if decision == "fiche":
            preuve = {**taxref, "type": "taxref", "origine": f"TAXREF v{taxref.get('version')}"}
            if "origine" in taxref:
                preuve["origine_biogeographique"] = taxref["origine"]
            return "etablie", taxref.get("qualification"), [preuve], (
                f"TAXREF v{taxref.get('version')} : code {taxref.get('code')} ({taxref.get('signification')})"
            )
        if decision == "exclusion":
            return "exclue", None, [], taxref.get("motif", "exclue par TAXREF")
        if decision == "candidature" and not presence.get("preuves"):
            return "non_etablie", None, [], taxref.get("motif", "présence non démontrée")

    preuves = presence.get("preuves", [])
    retenues = [p for p in preuves if p.get("type") in PRESENCE_SUFFISANTE]
    ecartees = [p for p in preuves if p.get("type") not in PRESENCE_SUFFISANTE]
    if retenues:
        qualification = presence.get("qualification", "etablie")
        if qualification in QUALIF_EXCLUES:
            return "exclue", None, [], f"présence qualifiée « {qualification} » : hors faune sauvage"
        if qualification in QUALIF_CANDIDATES:
            return "non_etablie", None, retenues, "présence douteuse"
        return "etablie", qualification, retenues, "présence sauvage en métropole étayée par " + ", ".join(
            sorted({p["type"] for p in retenues})
        )
    raisons = sorted({p.get("type", "inconnue") for p in ecartees})
    motif = "présence sauvage en métropole non démontrée"
    if raisons:
        motif += " (preuves insuffisantes seules : " + ", ".join(raisons) + ")"
    return "non_etablie", None, [], motif


def decider_admission(dossier: dict) -> dict:
    """Section 7.2 et 10 : fiche, candidature, exclusion ou enrichissement."""
    noms = dossier.get("noms", {})
    situation = noms.get("situation", "nouveau")

    if situation in ("homonymie_non_resolue", "vernaculaire_partage"):
        motif = (
            "homonymie : auteur et année ne lèvent pas l'ambiguïté"
            if situation == "homonymie_non_resolue"
            else "nom vernaculaire partagé par plusieurs espèces"
        )
        return {
            "decision": "abstention",
            "action": "aucun_rattachement",
            "motif": motif,
            "hypotheses": noms.get("hypotheses", []),
            "reexamen": True,
            "declencheurs_reexamen": DECLENCHEURS_REEXAMEN,
        }
    if situation == "synonyme_sans_ambiguite":
        return {
            "decision": "enrichir",
            "fiche_id": noms["fiche_existante"],
            "ajout_synonyme": noms.get("nom_fourni"),
            "motif": f"ancien nom rattaché sans ambiguïté par {noms.get('source', 'le référentiel')}",
        }
    if situation == "fusion":
        return decider_fusion(noms)
    if situation == "scission":
        return decider_scission(dossier)

    identite, preuves_id = _faits_identite(dossier)
    if identite == "ambigue":
        return {
            "decision": "candidature",
            "motif": "identité ambiguë",
            "hypotheses": preuves_id,
            "reexamen": True,
        }
    if identite == "non_etablie":
        return {"decision": "candidature", "motif": "identité non établie", "reexamen": True}

    presence, qualification, preuves_pr, motif = _faits_presence(dossier)
    if presence == "exclue":
        return {"decision": "exclusion", "motif": motif}
    if presence == "non_etablie":
        return {
            "decision": "candidature",
            "motif": motif,
            "preuve_manquante": "presence_sauvage_metropole",
            "reexamen": True,
            "declencheurs_reexamen": DECLENCHEURS_REEXAMEN,
        }
    voie = "taxref" if any(p.get("type") == "taxref" for p in preuves_pr) else "hors_taxref"
    resultat = {
        "decision": "creer_fiche",
        "voie": voie,
        "qualification": qualification,
        "motif": motif,
        "preuves": {"identite": sorted(_origines(preuves_id)), "presence": sorted(_origines(preuves_pr))},
    }
    if voie == "hors_taxref":
        resultat["rapprochement_taxref_prevu"] = True
    return resultat


def decider_scission(dossier: dict) -> dict:
    """Section 6.3 : admission évaluée séparément pour chaque taxon résultant."""
    scission = dossier["noms"]["scission"]
    resultants = []
    for taxon in scission["resultants"]:
        decision = decider_admission({"identite": taxon.get("identite", {}), "presence": taxon.get("presence", {})})
        resultants.append({"taxon": taxon["taxon"], **decision})
    donnees = []
    for donnee in scission.get("donnees_historiques", []):
        if donnee.get("departageable") and donnee.get("vers"):
            donnees.append({"id": donnee["id"], "attribution": donnee["vers"], "motif": donnee.get("critere", "départageable")})
        else:
            donnees.append({
                "id": donnee["id"],
                "attribution": scission["concept_historique"],
                "motif": "impossible à départager : attribution historique conservée",
            })
    return {
        "decision": "scission",
        "concept_historique": {
            "fiche_id": scission["concept_historique"],
            "etat": "concept_historique",
            "relie_a": [t["taxon"] for t in scission["resultants"]],
        },
        "resultants": resultants,
        "donnees_historiques": donnees,
        "motif": f"scission selon {scission.get('referentiel', 'le référentiel')}",
    }


def decider_fusion(noms: dict) -> dict:
    fusion = noms["fusion"]
    return {
        "decision": "fusion",
        "fiche_conservee": fusion["retenue"],
        "renvois": [{"fiche_id": f, "etat": "renvoi", "vers": fusion["retenue"]} for f in fusion["fusionnees"]],
        "motif": f"fusion selon {fusion.get('referentiel', 'le référentiel')} ; aucun identifiant supprimé",
    }


# ---------------------------------------------------------------- réutilisation

REGISTRE = Path(__file__).resolve().parent.parent / "config" / "ressources.json"
_registre_cache: dict | None = None


def charger_registre(chemin: Path | None = None) -> dict:
    global _registre_cache
    if chemin is None and _registre_cache is not None:
        return _registre_cache
    registre = json.loads((chemin or REGISTRE).read_text(encoding="utf-8"))
    if chemin is None:
        _registre_cache = registre
    return registre


def code_licence(texte: str | None) -> str:
    """Code court d'une licence déclarée : cc0, pd, cc-by, cc-by-sa, cc-by-nc, cc-by-nc-sa, cc-by-nd,
    cc-by-nc-nd, lo2, arr, inconnue."""
    t = (texte or "").lower().replace("_", "-").replace(" ", "-")
    if not t:
        return "inconnue"
    if "cc0" in t or "zero" in t:
        return "cc0"
    if t.startswith(("pd", "public-domain", "domaine-public")):
        return "pd"
    if "licence-ouverte" in t or "etalab" in t or t.startswith("lo"):
        return "lo2"
    m = __import__("re").search(r"(?:cc-)?by((?:-nc)?(?:-sa|-nd)?)", t)
    if m and ("cc" in t or t.startswith("by")):
        return "cc-by" + m.group(1)
    if "droits-reserves" in t or "all-rights" in t or t == "arr" or "copyright" in t:
        return "arr"
    return "inconnue"


def _texte_affirmation(a: dict) -> str:
    return " ".join(str(a.get(k) or "") for k in ("url", "source", "origine")).lower()


MOTS_PUBLICATION = ("bulletin", "journal", "revue", "article", "doi.org", "proceedings", "thèse", "these ")


def ressource_pour(a: dict, registre: dict | None = None) -> dict | None:
    """Ressource du registre dont relève une affirmation : identifiant explicite, sinon hôte ou nom."""
    registre = registre or charger_registre()
    reut = a.get("reutilisation") or {}
    par_id = {r["id"]: r for r in registre["ressources"]}
    if reut.get("ressource") in par_id:
        return par_id[reut["ressource"]]
    url = (a.get("url") or "").lower()
    elements = [r for r in registre["ressources"] if r.get("niveau_droits") == "element" and r["id"] != "literature"]
    publication = nature_source(a) != "secondaire" and any(m in _texte_affirmation(a) for m in MOTS_PUBLICATION)
    if (nature_source(a) == "primaire" or publication) and reut.get("type_contenu", "fait") == "fait" \
            and not any(any("." in d and d.lower() in url for d in r.get("diffuse_par", [])) for r in elements):
        # Une étude originale est une publication, même hébergée par le site d'une société savante.
        return par_id.get("literature")
    for r in registre["ressources"]:
        if any("." in d and d.lower() in url for d in r.get("diffuse_par", [])):
            return r
    texte = _texte_affirmation(a)
    for r in registre["ressources"]:
        if any(d.lower() in texte for d in r.get("diffuse_par", []) if "." not in d):
            return r
    # Par défaut, un fait rapporté avec sa référence relève de la publication qui le contient.
    if reut.get("type_contenu", "fait") == "fait":
        return par_id.get("literature")
    return None


def jeu_origine(a: dict, ressource: dict | None) -> str:
    """Jeu d'origine compté pour les prélèvements cumulés : le même jeu diffusé par plusieurs
    sites reste un seul jeu."""
    reut = a.get("reutilisation") or {}
    if reut.get("jeu_origine"):
        return reut["jeu_origine"]
    if ressource is None:
        return "inconnu:" + (a.get("origine") or a.get("source") or "?")
    modele = ressource.get("jeu_origine", ressource["id"])
    if "<" not in modele:
        return modele
    if ressource["id"] == "wikipedia":
        hote = (a.get("url") or "").split("//")[-1].split(".")[0] or "?"
        return f"wikipedia:{hote}"
    return f"{ressource['id']}:{a.get('origine') or a.get('url') or a.get('source')}"


PORTEE_PAR_TYPE = {"fait": "faits", "texte_adapte": "texte", "image": "images", "son": "sons", "donnee": "donnees"}


def _obligations_licence(code: str, type_contenu: str) -> dict:
    modifie = type_contenu in ("texte_adapte", "image_modifiee")
    return {
        "attribution": code not in ("cc0", "pd", "inconnue", "arr"),
        "mention_modification": modifie and code.startswith("cc-by"),
        "partage_identique": modifie and code.endswith("-sa"),
        "lien_licence": code.startswith("cc-"),
        "usage_non_commercial_seulement": "-nc" in code,
    }


def decider_reutilisation(a: dict, profil: dict | None = None, cumul: dict | None = None,
                          registre: dict | None = None) -> dict:
    """Décision justifiée de réutilisation d'un contenu, pour la ressource et l'usage concernés.

    Remplace l'ancienne catégorie « usage ponctuel ». Le cumul est le nombre de fiches de
    l'utilisateur qui ont déjà prélevé du contenu dans le même jeu d'origine (il le fournit :
    le skill ne garde rien). Ceci n'est pas un avis juridique : la règle est prudente et motivée.
    """
    profil = profil or {}
    cumul = cumul or {}
    commercial = bool(profil.get("usage_commercial"))
    reut = a.get("reutilisation") or {}
    type_contenu = reut.get("type_contenu", "fait")
    ressource = ressource_pour(a, registre)
    jeu = jeu_origine(a, ressource)
    base = {"ressource": ressource["id"] if ressource else None, "jeu_origine": jeu, "type_contenu": type_contenu}

    def refus(decision: str, motif: str, **extra) -> dict:
        return {**base, "decision": decision, "contenu_repris": False, "reference_conservee": True,
                "chercher_alternative": True, "motif": motif, **extra}

    # Un fait rapporté d'une publication, avec sa référence, n'est pas couvert par la licence du texte de
    # l'article (les faits ne sont pas protégés ; CC BY-SA 4.0, §8(a)) : seule la citation est due.
    if ressource is not None and ressource["id"] == "literature" and type_contenu == "fait":
        return {**base, "decision": "autorise_sous_conditions", "contenu_repris": True,
                "obligations": {"attribution": True, "forme_attribution": "référence bibliographique complète"},
                "motif": ressource["portees"]["faits"]["fondement"]}
    # Droits fixés élément par élément (fichier, photo, jeu GBIF, ouvrage BHL) : la licence de l'élément fait foi.
    if ressource is None or ressource.get("niveau_droits") == "element":
        code = code_licence(reut.get("licence") or a.get("licence"))
        if ressource is None and code == "inconnue" and type_contenu == "fait" and reut.get("fondement") == "fait_non_protege":
            code = "pd"
        if code in ("inconnue", "arr"):
            if ressource is not None and type_contenu == "fait" and ressource["portees"].get("faits", {}).get("politique") == "libre":
                return {**base, "decision": "autorise", "contenu_repris": True, "obligations": {"attribution": True},
                        "motif": ressource["portees"]["faits"]["fondement"]}
            return refus("indetermine" if code == "inconnue" else "refuse",
                         "licence de l'élément inconnue" if code == "inconnue" else "élément sous droits réservés")
        if "-nc" in code and commercial:
            return refus("refuse", "licence non commerciale incompatible avec l'usage commercial déclaré")
        if "-nd" in code and type_contenu in ("texte_adapte", "image_modifiee"):
            return refus("refuse", "licence sans modification (ND) : adaptation ou recadrage interdits")
        obligations = _obligations_licence(code, type_contenu)
        decision = "autorise_sous_conditions" if any(obligations.values()) else "autorise"
        return {**base, "decision": decision, "contenu_repris": True, "licence": code, "obligations": obligations,
                "motif": f"licence de l'élément ({code}) compatible avec l'usage"}

    portee = ressource["portees"].get(PORTEE_PAR_TYPE.get(type_contenu, "faits")) or next(iter(ressource["portees"].values()))
    politique = portee.get("politique", "indeterminee")
    usage_com = portee.get("usage_commercial", "indetermine")
    if commercial and usage_com == "interdit":
        return refus("refuse", f"{ressource['nom']} : usage commercial interdit pour cette portée")
    if politique == "indeterminee" or (commercial and usage_com == "indetermine" and politique != "reference_seulement"):
        return refus("indetermine", f"{ressource['nom']} : conditions de réutilisation non établies ({portee.get('licence')})",
                     reexamen=True)
    if politique == "reference_seulement":
        n = int(cumul.get(jeu, 0))
        seuil = int(profil.get("seuil_fiches_ressource_reservee", 0))
        if n < seuil:
            return {**base, "decision": "autorise_sous_conditions", "contenu_repris": True,
                    "obligations": {"attribution": True}, "cumul": n + 1, "seuil": seuil,
                    "motif": f"prélèvement limité : {n + 1} fiche(s) sur un seuil de {seuil} fixé par le profil",
                    "alertes": ["ressource sous droits réservés : suivre le cumul des prélèvements"]}
        return refus("refuse", f"{ressource['nom']} : droits réservés ; une extraction répétée et systématique, même de "
                     f"parties non substantielles, est interdite (directive 96/9/CE, art. 7(5)) ; cumul {n} fiche(s), "
                     f"seuil du profil {seuil}", cumul=n)
    obligations = {
        "attribution": bool(portee.get("attribution")),
        "forme_attribution": portee.get("forme_attribution"),
        "mention_modification": bool(portee.get("mention_modification")) and type_contenu != "fait",
        "partage_identique": bool(portee.get("partage_identique")) and type_contenu != "fait",
        "lien_licence": "CC" in str(portee.get("licence", "")),
    }
    alertes = []
    seuil_sub = profil.get("seuil_part_substantielle")
    if portee.get("droits_bases") == "licencies" and "SA" in str(portee.get("licence", "")) and seuil_sub is not None \
            and int(cumul.get(jeu, 0)) + 1 > int(seuil_sub):
        alertes.append("part substantielle possible : la base qui reprend ce jeu deviendrait matériel adapté (CC BY-SA 4.0, §4)")
    decision = "autorise_sous_conditions" if obligations["attribution"] or obligations["partage_identique"] else "autorise"
    return {**base, "decision": decision, "contenu_repris": True, "licence": portee.get("licence"),
            "fondement": portee.get("fondement"), "obligations": obligations, "alertes": alertes,
            "motif": f"{ressource['nom']} : {portee.get('fondement')}"}


# ---------------------------------------------------------------- preuves et divergences

RANG_NATURE = {"primaire": 3, "synthese": 2, "secondaire": 1}
CLES_CONTEXTE = ("taxon", "territoire", "periode", "population", "stade_ou_saison", "contexte", "unite")


def nature_source(a: dict) -> str:
    """primaire (étude, jeu du producteur), synthese (référentiel, atlas, synthèse spécialisée)
    ou secondaire (encyclopédie, vulgarisation qui relaie un autre ouvrage)."""
    if a.get("nature_source"):
        return a["nature_source"]
    return "secondaire" if a.get("niveau") == "complement" else "synthese"


def ouvrage_consulte(a: dict) -> bool:
    if "ouvrage_consulte" in a:
        return bool(a["ouvrage_consulte"])
    return nature_source(a) != "secondaire" or (a.get("origine") == a.get("source"))


def origine_identifiable(a: dict) -> bool:
    """Une source secondaire sans ouvrage cité n'a pas d'origine identifiable."""
    return not (nature_source(a) == "secondaire" and a.get("reference_citee") is False)


def competence(a: dict) -> int:
    rang = RANG_NATURE.get(nature_source(a), 1) * 10
    if a.get("plus_competente"):
        rang += 50
    if a.get("methode"):
        rang += 2
    if not origine_identifiable(a):
        rang -= 5
    return rang


def _cle_contexte(a: dict) -> tuple:
    return tuple(a.get(k) for k in CLES_CONTEXTE)


def _origines_independantes(groupe: list[dict]) -> set[str]:
    """Origines comptées une seule fois ; une source secondaire sans ouvrage cité ne compte pas."""
    return {a.get("origine") or a.get("source") for a in groupe if origine_identifiable(a)}


def _limites(groupe: list[dict]) -> list[str]:
    limites = []
    if any(nature_source(a) == "secondaire" and not ouvrage_consulte(a) and origine_identifiable(a) for a in groupe):
        limites.append("ouvrage cité par une source secondaire, non consulté")
    if any(not origine_identifiable(a) for a in groupe):
        limites.append("source secondaire sans ouvrage cité")
    limites += [a["limites"] for a in groupe if a.get("limites")]
    return limites


def decider_champ(champ: dict, profil: dict | None = None, cumul: dict | None = None) -> dict:
    """Sections 9.4, 12.3, 13 : état d'un champ à partir de ses affirmations.

    Plus aucune éviction automatique d'une source secondaire : chaque valeur est comparée par
    contexte (taxon, territoire, période, population, stade, captivité, unité) et par
    compétence ; les divergences sont conservées ; un remplacement est justifié et historisé.
    """
    profil = profil or {}
    affirmations = champ.get("affirmations", [])

    if champ.get("source_indisponible"):
        precedente = champ.get("valeur_precedente")
        return {
            "etat": precedente["etat"] if precedente else "non_renseigne",
            "valeur": precedente["valeur"] if precedente else None,
            "recherche": "acces_indisponible",
            "motif": "consultation indisponible ; dernière version connue conservée",
        }

    retenues, refusees, alertes, reutilisations = [], [], [], []
    for a in affirmations:
        if a.get("portee") == "groupe":
            refusees.append({**a, "refus": "information générale sur le groupe, pas propre à l'espèce"})
            continue
        if a.get("verification_originale") == "non_soutenue":
            refusees.append({**a, "refus": "l'ouvrage cité, consulté, ne soutient pas la valeur"})
            alertes.append(f"référence non soutenue : {a.get('origine')}")
            continue
        if a.get("droits") == "incertains":
            refusees.append({**a, "refus": "droits incertains : référence et lien conservés, contenu non repris",
                             "chercher_alternative": True})
            continue
        r = decider_reutilisation(a, profil, cumul)
        reutilisations.append(r)
        if not r.get("contenu_repris", True):
            refusees.append({**a, "refus": r["motif"], "chercher_alternative": r.get("chercher_alternative", True)})
            continue
        retenues.append(a)

    if not retenues:
        return {
            "etat": "non_renseigne",
            "valeur": None,
            "recherche": "recherche_effectuee" if affirmations else champ.get("recherche", "non_recherche"),
            "references_conservees": refusees,
            "chercher_alternative": any(r.get("chercher_alternative") for r in refusees),
            "alertes": alertes,
        }

    contextes: dict[tuple, list[dict]] = {}
    for a in retenues:
        contextes.setdefault(_cle_contexte(a), []).append(a)

    valeurs, divergences, contradictoire, incertain = [], [], False, False
    for cle, groupe in contextes.items():
        par_valeur: dict[str, list[dict]] = {}
        for a in groupe:
            par_valeur.setdefault(json.dumps(a["valeur"], sort_keys=True, ensure_ascii=False), []).append(a)
        classement = sorted(par_valeur.items(), key=lambda kv: max(competence(a) for a in kv[1]), reverse=True)
        meilleure, soutiens = classement[0]
        if len(classement) > 1:
            c1 = max(competence(a) for a in soutiens)
            c2 = max(competence(a) for a in classement[1][1])
            if c1 - c2 >= 10 or (any(a.get("plus_competente") for a in soutiens) and c1 > c2):
                for v, autres in classement[1:]:
                    divergences.append({"contexte": cle, "valeur_retenue": soutiens[0]["valeur"],
                                        "valeur_ecartee": autres[0]["valeur"],
                                        "sources_ecartees": sorted({a.get("origine") or a.get("source") for a in autres}),
                                        "motif": "source plus compétente pour ce fait (nature, méthode)"})
            else:
                contradictoire = True
                valeurs.append({"contexte": cle, "valeur": None,
                                "valeurs_en_conflit": [{"valeur": json.loads(v), "sources": sorted({a.get("origine") or a.get("source") for a in s})}
                                                       for v, s in classement]})
                continue
        origines = _origines_independantes(soutiens)
        if not origines:
            incertain = True
        natures = sorted({nature_source(a) for a in soutiens}, key=lambda n: -RANG_NATURE.get(n, 0))
        valeurs.append({"contexte": cle, "valeur": soutiens[0]["valeur"], "origines": sorted(origines),
                        "nature_preuve": natures[0], "limites": _limites(soutiens)})

    historique = []
    precedente = champ.get("valeur_precedente")
    if precedente and not contradictoire:
        nouvelle = valeurs[0]["valeur"] if len(valeurs) == 1 else [v["valeur"] for v in valeurs]
        if json.dumps(nouvelle, sort_keys=True) != json.dumps(precedente.get("valeur"), sort_keys=True):
            c_nouv = max(competence(a) for a in retenues)
            c_anc = int(precedente.get("competence", RANG_NATURE.get(precedente.get("nature_preuve", "synthese"), 2) * 10))
            if c_nouv > c_anc or precedente.get("retiree"):
                historique.append({"ancienne": precedente.get("valeur"), "nouvelle": nouvelle,
                                   "preuves": sorted({a.get("origine") or a.get("source") for a in retenues}),
                                   "motif": "nouvelle preuve plus compétente" if c_nouv > c_anc else "ancienne source retirée"})
            else:
                contradictoire = True
                valeurs.append({"contexte": "valeur précédente", "valeur": None,
                                "valeurs_en_conflit": [{"valeur": precedente.get("valeur"), "sources": precedente.get("preuves", [])},
                                                       {"valeur": nouvelle, "sources": sorted({a.get("origine") or a.get("source") for a in retenues})}]})

    secondaire_seul = all(nature_source(a) == "secondaire" for a in retenues)
    sortie = {"valeurs": valeurs, "references_conservees": refusees, "divergences": divergences,
              "historique_valeurs": historique, "alertes": alertes,
              "obligations": [r for r in reutilisations if r.get("obligations") and any(v for k, v in r["obligations"].items() if k != "forme_attribution")]}
    if secondaire_seul:
        sortie["niveau"] = "complement"
        sortie["nature_preuve"] = "secondaire"
    if contradictoire:
        return {"etat": "contradictoire", "valeur_synthese": None, **sortie}
    if incertain:
        return {"etat": "incertain", **sortie, "motif": "source secondaire sans ouvrage cité"}
    par_contexte = [len(_origines_independantes(g)) for g in contextes.values()]
    etat = "corrobore" if min(par_contexte) >= 2 else "documente"
    return {"etat": etat, "origines_independantes": min(par_contexte), **sortie}


LICENCES_LIBRES = {"cc0", "pd", "cc-by", "cc-by-sa"}
LICENCES_NC = {"cc-by-nc", "cc-by-nc-sa"}
TAILLE_MIN_PHOTO = 640


def decider_photo(photo: dict, profil: dict | None = None) -> dict:
    """Une photo n'est retenue que si sa licence permet de l'afficher, de la redimensionner
    et de la recadrer, si son auteur est connu (crédit obligatoire) et si elle est assez grande."""
    profil = profil or {}
    licence = (photo.get("licence") or "inconnue").lower()
    cote = max(photo.get("largeur") or 0, photo.get("hauteur") or 0)
    if "nd" in licence.split("-"):
        return {"admise": False, "motif": "licence sans modification (ND) : recadrage et redimensionnement interdits"}
    if licence in LICENCES_NC:
        if profil.get("usage_commercial"):
            return {"admise": False, "motif": "licence non commerciale incompatible avec l'usage déclaré"}
    elif licence not in LICENCES_LIBRES:
        return {"admise": False, "motif": f"licence « {licence} » non réutilisable ou inconnue"}
    if licence not in {"cc0", "pd"} and not photo.get("auteur"):
        return {"admise": False, "motif": "auteur inconnu : le crédit exigé par la licence est impossible"}
    if cote and cote < TAILLE_MIN_PHOTO:
        return {"admise": False, "motif": f"image trop petite ({cote} px, minimum {TAILLE_MIN_PHOTO})"}
    if not photo.get("identite_verifiee"):
        return {"admise": False, "motif": "rattachement de la photo à l'espèce non vérifié"}
    restriction = "usage non commercial seulement" if licence in LICENCES_NC else None
    return {"admise": True, "motif": "licence réutilisable, auteur connu, espèce vérifiée", **({"restriction": restriction} if restriction else {})}


def decider_photos(photos: list[dict], profil: dict | None = None) -> dict:
    """Garde l'ordre de priorité des sources ; la première photo admise est proposée comme
    recommandée. Le skill ne valide jamais une photo : la validation appartient à l'utilisateur."""
    resultats = [{**p, **decider_photo(p, profil)} for p in photos]
    admises = [r for r in resultats if r["admise"]]
    return {
        "recommandee": admises[0].get("id") if admises else None,
        "admises": [r.get("id") for r in admises],
        "refusees": [{"id": r.get("id"), "motif": r["motif"]} for r in resultats if not r["admise"]],
    }


def decider_localisation(localisation: dict) -> dict:
    """Section 13.3 : grain le plus protecteur ; jamais de reconstitution."""
    grains = localisation.get("grains_autorises", [])
    ordre = ["masquee", "departement", "maille_10km", "commune", "maille_1km", "precise"]
    if localisation.get("regle_incertaine") or not grains:
        return {"grain": "masquee" if not grains else grains[0], "motif": "règle incertaine : grain le plus protecteur"}
    grain = min(grains, key=ordre.index)
    return {"grain": grain, "motif": f"restriction de {localisation.get('source_restriction', 'la source')}", "croisement_interdit": True}


def decider(dossier: dict) -> dict:
    """Point d'entrée : un dossier peut contenir l'admission et/ou des champs."""
    sortie: dict = {}
    if "identite" in dossier or "noms" in dossier or "presence" in dossier:
        sortie["admission"] = decider_admission(dossier)
    if "champs" in dossier:
        sortie["champs"] = {nom: decider_champ(c, dossier.get("profil"), dossier.get("cumul")) for nom, c in dossier["champs"].items()}
    if "photos" in dossier:
        sortie["photos"] = decider_photos(dossier["photos"], dossier.get("profil"))
    if "localisation" in dossier:
        sortie["localisation"] = decider_localisation(dossier["localisation"])
    return sortie


def main(argv: list[str]) -> int:
    texte = Path(argv[1]).read_text(encoding="utf-8") if len(argv) > 1 else sys.stdin.read()
    json.dump(decider(json.loads(texte)), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```


## `skills/fiche/scripts/obligations.py`

**Rôle :** Applique les décisions de réutilisation à une fiche, rassemble les obligations d'export (reutilisation_fiche), compte et cumule les prélèvements par jeu d'origine.

```python
#!/usr/bin/env python3
"""Décisions de réutilisation, obligations à reporter dans les exports, prélèvements par jeu.

Usage :
  python3 obligations.py <sortie>/fiche.json [--profil profil-projet.json] [--cumul cumul.json] [--ecrire]
  python3 obligations.py cumul <dossier de fiches de l'utilisateur>     # cumul par jeu d'origine

- Pour chaque affirmation, applique `decider.decider_reutilisation` (registre
  `config/ressources.json`, profil d'usage, cumul fourni par l'utilisateur) et écrit la
  décision dans `reutilisation` (décision, ressource, jeu d'origine, obligations).
- Rassemble au niveau de la fiche (`reutilisation_fiche`) tout ce qu'un export doit porter :
  attributions et crédits (textes et photos), mentions de modification, contenus soumis
  au partage à l'identique, contenus non commerciaux, références conservées sans reprise.
- Compte les prélèvements de la fiche par jeu d'origine (`execution.prelevements`).
- `cumul` additionne ces prélèvements sur un ensemble de fiches **conservées par
  l'utilisateur** (le skill ne garde rien) : c'est l'entrée `--cumul` des exécutions suivantes.

Ce n'est pas un avis juridique : les règles sont prudentes et motivées, le registre indique
pour chaque ressource ce qui a été lu et ce qui ne l'a pas été.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decider import decider_reutilisation  # noqa: E402
from reformulation import affirmations  # noqa: E402

LICENCE_CONTENU_ORIGINAL = (
    "Les faits sont rapportés avec leurs sources ; les textes rédigés par le skill sont des reformulations. "
    "Les contenus repris sous licence gardent leur licence et leurs obligations, listées ici."
)


def appliquer(doc: dict, profil: dict | None = None, cumul: dict | None = None) -> dict:
    profil = profil or {}
    attributions, partage, nc, sans_reprise, alertes = [], [], [], [], []
    prelevements: dict[str, dict] = {}
    for chemin, a in affirmations(doc):
        r = decider_reutilisation(a, profil, cumul)
        reut = a.setdefault("reutilisation", {})
        reut.update({k: r[k] for k in ("decision", "ressource", "jeu_origine") if r.get(k) is not None})
        reut.setdefault("type_contenu", r.get("type_contenu", "fait"))
        if r.get("obligations"):
            reut["obligations"] = {**r["obligations"], **({"texte_attribution": reut["obligations"]["texte_attribution"]}
                                                           if reut.get("obligations", {}).get("texte_attribution") else {})}
        if not r.get("contenu_repris", True):
            reut["contenu_repris"] = False
            reut["motif"] = r["motif"]
            sans_reprise.append({"chemin": chemin, "origine": a.get("origine"), "source": a.get("source"), "motif": r["motif"]})
            continue
        jeu = r["jeu_origine"]
        p = prelevements.setdefault(jeu, {"affirmations": 0, "types": {}})
        p["affirmations"] += 1
        p["types"][reut["type_contenu"]] = p["types"].get(reut["type_contenu"], 0) + 1
        ob = r.get("obligations") or {}
        if ob.get("attribution"):
            texte = reut.get("obligations", {}).get("texte_attribution") or (
                f"{a.get('origine')} — via {a.get('source')}" + (f", {a['url']}" if a.get("url") else "")
                + (f", licence {r.get('licence')}" if r.get("licence") else ""))
            attributions.append({"contenu": chemin, "texte": texte, "licence": r.get("licence"),
                                 "lien_licence": None, "modification": bool(ob.get("mention_modification"))})
        if ob.get("partage_identique"):
            partage.append(chemin)
        if ob.get("usage_non_commercial_seulement"):
            nc.append(chemin)
        alertes += r.get("alertes", [])
    for i, photo in enumerate(doc.get("photos", [])):
        if photo.get("statut") == "refusee":
            continue
        attributions.append({"contenu": f"/photos[{i}]", "texte": photo.get("credit", ""), "licence": photo.get("licence_libelle"),
                             "lien_licence": photo.get("licence_url"), "modification": bool(photo.get("recadrage"))})
        if photo.get("licence") in ("cc-by-sa", "cc-by-nc-sa") and photo.get("recadrage"):
            partage.append(f"/photos[{i}]")
        if photo.get("licence") in ("cc-by-nc", "cc-by-nc-sa"):
            nc.append(f"/photos[{i}]")
    doc["reutilisation_fiche"] = {
        "profil": {"usage_commercial": bool(profil.get("usage_commercial")),
                   "seuil_fiches_ressource_reservee": int(profil.get("seuil_fiches_ressource_reservee", 0))},
        "attributions": attributions,
        "partage_identique": partage,
        "non_commercial": nc,
        "references_sans_reprise": sans_reprise,
        "alertes": sorted(set(alertes)),
        "licence_contenu_original": LICENCE_CONTENU_ORIGINAL,
    }
    doc.setdefault("execution", {})["prelevements"] = prelevements
    doc["execution"]["profil"] = doc["reutilisation_fiche"]["profil"]
    return doc


def cumuler(dossier: Path) -> dict:
    """Nombre de fiches et d'affirmations par jeu d'origine, sur les fiches de l'utilisateur."""
    cumul: dict[str, dict] = {}
    for f in sorted(dossier.rglob("*.json")):
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for jeu, p in (doc.get("execution", {}).get("prelevements") or {}).items():
            c = cumul.setdefault(jeu, {"fiches": 0, "affirmations": 0})
            c["fiches"] += 1
            c["affirmations"] += p.get("affirmations", 0)
    return cumul


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "cumul":
        cumul = cumuler(Path(argv[1]))
        json.dump({jeu: c["fiches"] for jeu, c in cumul.items()}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--profil", type=Path)
    parser.add_argument("--cumul", type=Path)
    parser.add_argument("--ecrire", action="store_true")
    args = parser.parse_args(argv)
    doc = json.loads(args.fiche.read_text(encoding="utf-8"))
    profil = json.loads(args.profil.read_text(encoding="utf-8")) if args.profil and args.profil.exists() else {}
    cumul = json.loads(args.cumul.read_text(encoding="utf-8")) if args.cumul and args.cumul.exists() else {}
    appliquer(doc, profil, cumul)
    if args.ecrire:
        args.fiche.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    rf = doc["reutilisation_fiche"]
    print(f"✔ {len(rf['attributions'])} attribution(s), {len(rf['partage_identique'])} contenu(s) en partage à l'identique, "
          f"{len(rf['non_commercial'])} non commercial(aux), {len(rf['references_sans_reprise'])} référence(s) sans reprise")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/scripts/reformulation.py`

**Rôle :** Détecteur de similarité (6 mots identiques, proximité de structure) avec trace d'exécution vérifiable.

```python
#!/usr/bin/env python3
"""Détecteur de similarité textuelle entre les valeurs d'une fiche et le document consulté.

Usage :
  python3 reformulation.py <sortie>/fiche.json --source page.txt --url <url> [--enregistrer]

`page.txt` est le texte complet et brut du document consulté (pour Wikipédia, le
wikitexte de `action=raw`), enregistré pendant l'exécution. Seules les affirmations
dont l'`url` vaut `--url` sont examinées (toutes si `--url` est omis).

Ce script est un **détecteur**, pas une garantie juridique :
- il signale toute suite d'au moins SEUIL mots identiques (accents, casse et
  ponctuation ignorés) : la valeur doit alors être réécrite ;
- il mesure aussi la proximité (part des triplets de mots communs) : une valeur
  proche de la structure du texte source est marquée « texte_adapte_probable »,
  car une reformulation peut rester une adaptation du texte protégé ;
- à l'inverse, une courte expression factuelle commune (« la femelle pond 40 œufs »)
  peut être librement utilisable même si elle est signalée.

Avec `--enregistrer`, le contrôle réellement exécuté est ajouté à
`execution.controles` de la fiche : script et version (empreinte), document examiné
(url, empreinte SHA-256, taille), paramètres et résultat. Code de sortie 1 si une
reprise d'au moins SEUIL mots est détectée.

Bibliothèque standard seule.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

SEUIL = 6
SEUIL_PROXIMITE = 0.3  # part des triplets de mots de la valeur présents dans le source


def empreinte(texte: str | bytes) -> str:
    donnees = texte.encode("utf-8") if isinstance(texte, str) else texte
    return hashlib.sha256(donnees).hexdigest()


def version_script() -> str:
    return empreinte(Path(__file__).read_bytes())[:12]


def mots(texte: str) -> list[str]:
    sans_accents = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", sans_accents.lower())


def ngrammes(liste: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(liste[i : i + n]) for i in range(len(liste) - n + 1)}


def plus_longue_reprise(valeur: str, source: list[str], index: set[tuple[str, ...]]) -> str:
    """Plus longue suite de mots de `valeur` présente telle quelle dans la source (≥ SEUIL), sinon ''."""
    m = mots(valeur)
    meilleure: list[str] = []
    i = 0
    while i <= len(m) - SEUIL:
        if tuple(m[i : i + SEUIL]) in index:
            j = i + SEUIL
            texte_source = " " + " ".join(source) + " "
            while j < len(m) and f" {' '.join(m[i : j + 1])} " in texte_source:
                j += 1
            if j - i > len(meilleure):
                meilleure = m[i:j]
            i = j
        else:
            i += 1
    return " ".join(meilleure)


def affirmations(document: dict):
    """Parcourt toutes les affirmations de la fiche, avec leur chemin."""
    def parcourir(noeud, chemin):
        if isinstance(noeud, dict):
            if "valeur" in noeud and "source" in noeud:
                yield chemin, noeud
            for cle, enfant in noeud.items():
                yield from parcourir(enfant, f"{chemin}/{cle}")
        elif isinstance(noeud, list):
            for i, enfant in enumerate(noeud):
                yield from parcourir(enfant, f"{chemin}[{i}]")
    yield from parcourir(document, "")


def proximite(valeur: str, triplets_source: set) -> float:
    m = mots(valeur)
    triplets = ngrammes(m, 3)
    return round(len(triplets & triplets_source) / len(triplets), 2) if triplets else 0.0


def examiner(document: dict, texte_source: str, url: str | None = None) -> dict:
    """Examen complet : reprises (≥ SEUIL mots) et proximité de chaque valeur examinée."""
    source = mots(texte_source)
    index = ngrammes(source, SEUIL)
    triplets = ngrammes(source, 3)
    echecs, proches, examinees = [], [], 0
    for chemin, a in affirmations(document):
        if url and a.get("url") != url:
            continue
        examinees += 1
        texte = json.dumps(a["valeur"], ensure_ascii=False)
        reprise = plus_longue_reprise(texte, source, index)
        if reprise:
            echecs.append({"chemin": chemin, "valeur": a["valeur"], "reprise": reprise})
        p = proximite(texte, triplets)
        if p >= SEUIL_PROXIMITE:
            proches.append({"chemin": chemin, "proximite": p})
    return {"affirmations_examinees": examinees, "reprises": echecs, "texte_adapte_probable": proches}


def controler(document: dict, texte_source: str, url: str | None = None) -> list[dict]:
    return examiner(document, texte_source, url)["reprises"]


def enregistrer(document: dict, fiche: Path, source: Path, texte_source: str, url: str | None, resultat: dict) -> dict:
    """Ajoute à la fiche la trace du contrôle réellement exécuté."""
    trace = {
        "controle": "similarite_textuelle",
        "statut": "execute",
        "script": "scripts/reformulation.py",
        "version_script": version_script(),
        "parametres": {"seuil_mots": SEUIL, "seuil_proximite": SEUIL_PROXIMITE},
        "fichiers_examines": [fiche.name],
        "document": {"url": url, "empreinte": empreinte(texte_source), "taille": len(texte_source.encode("utf-8")), "fichier": source.name},
        "resultat": {"affirmations_examinees": resultat["affirmations_examinees"], "reprises": len(resultat["reprises"]),
                     "texte_adapte_probable": len(resultat["texte_adapte_probable"])},
        "date": dt.date.today().isoformat(),
    }
    # Une valeur proche de la structure du texte source est traitée comme un texte adapté :
    # elle porte alors les obligations de la licence du texte (attribution, modification, partage).
    proches = {p["chemin"] for p in resultat["texte_adapte_probable"]} | {r["chemin"] for r in resultat["reprises"]}
    for chemin, a in affirmations(document):
        if chemin in proches:
            a.setdefault("reutilisation", {})["type_contenu"] = "texte_adapte"
    controles = document.setdefault("execution", {}).setdefault("controles", [])
    controles[:] = [c for c in controles if not (c.get("statut") == "non_execute" and (c.get("document") or {}).get("url") == url)]
    controles.append(trace)
    return trace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--url")
    parser.add_argument("--enregistrer", action="store_true", help="ajoute la trace du contrôle à la fiche")
    args = parser.parse_args(argv)
    document = json.loads(args.fiche.read_text(encoding="utf-8"))
    texte = args.source.read_text(encoding="utf-8")
    resultat = examiner(document, texte, args.url)
    if args.enregistrer:
        enregistrer(document, args.fiche, args.source, texte, args.url, resultat)
        args.fiche.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    for p in resultat["texte_adapte_probable"]:
        print(f"   ~ {p['chemin']} : proximité {p['proximite']} (texte adapté probable)")
    if not resultat["reprises"]:
        print(f"✔ {resultat['affirmations_examinees']} valeur(s) examinée(s) : aucune suite de {SEUIL} mots reprise de {args.source.name}")
        return 0
    print(f"✘ {len(resultat['reprises'])} valeur(s) reprennent le texte du document : à réécrire")
    for e in resultat["reprises"]:
        print(f"   - {e['chemin']} : « {e['reprise']} »")
    return 1


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/scripts/valider.py`

**Rôle :** Validation : schémas JSON, puis cohérence des contrôles et des attributions d'export.

```python
#!/usr/bin/env python3
"""Valide une fiche ou une candidature : schémas, puis cohérence des contrôles et des obligations.

Usage : python3 valider.py sortie.json [autre.json ...]
Le type est déduit du champ « etat » (candidate → candidature, sinon fiche).
Nécessite le paquet jsonschema ; sans lui, seuls les champs obligatoires sont contrôlés.

Cohérence vérifiée en plus du schéma :
- tout contrôle déclaré exécuté porte sa trace (script, version, document et empreinte, résultat) ;
- un contrôle non exécuté porte son motif ;
- chaque document secondaire dont la fiche reprend des informations a un contrôle de
  similarité, exécuté ou déclaré non exécuté avec motif ;
- chaque contenu repris qui exige une attribution figure dans `reutilisation_fiche`,
  avec un texte d'attribution ; chaque photo porte son crédit ;
- un profil commercial ne contient aucun contenu non commercial.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCHEMAS = Path(__file__).resolve().parent.parent / "schemas"


def charger(nom: str) -> dict:
    return json.loads((SCHEMAS / nom).read_text(encoding="utf-8"))


def schema_pour(document: dict) -> str:
    return "candidature.schema.json" if document.get("etat") == "candidate" else "fiche.schema.json"


def erreurs(document: dict) -> list[str]:
    nom = schema_pour(document)
    schema = charger(nom)
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        manquants = [c for c in schema.get("required", []) if c not in document]
        return [f"champ obligatoire absent : {c}" for c in manquants]
    ressources = [
        (f"{charger(f.name)['$id']}", Resource.from_contents(charger(f.name)))
        for f in SCHEMAS.glob("*.schema.json")
    ]
    ressources += [(f.name, Resource.from_contents(charger(f.name))) for f in SCHEMAS.glob("*.schema.json")]
    registre = Registry().with_resources(ressources)
    validateur = Draft202012Validator(schema, registry=registre)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '(racine)'} : {e.message}"
        for e in sorted(validateur.iter_errors(document), key=lambda e: list(e.absolute_path))
    ]


def _affirmations(document: dict):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from reformulation import affirmations
    return affirmations(document)


def coherence(document: dict) -> list[str]:
    erreurs_ = []
    execution = document.get("execution", {})
    controles = execution.get("controles", [])
    for i, c in enumerate(controles):
        if c.get("statut") == "execute":
            manquants = [k for k in ("script", "version_script", "resultat") if not c.get(k)]
            if c.get("controle") == "similarite_textuelle" and not (c.get("document") or {}).get("empreinte"):
                manquants.append("document.empreinte")
            if manquants:
                erreurs_.append(f"execution/controles[{i}] : contrôle annoncé comme exécuté sans trace ({', '.join(manquants)})")
        elif c.get("statut") == "non_execute" and not c.get("motif"):
            erreurs_.append(f"execution/controles[{i}] : contrôle non exécuté sans motif")
    couverts = {(c.get("document") or {}).get("url") for c in controles if c.get("controle") == "similarite_textuelle"}
    secondaires = set()
    for _, a in _affirmations(document):
        nature = a.get("nature_source") or ("secondaire" if a.get("niveau") == "complement" else None)
        if nature == "secondaire" and a.get("url") and (a.get("reutilisation") or {}).get("contenu_repris", True):
            secondaires.add(a["url"])
    for url in sorted(secondaires - couverts):
        erreurs_.append(f"aucun contrôle de similarité (exécuté ou motivé) pour le document consulté {url}")
    rf = document.get("reutilisation_fiche")
    attribues = {x.get("contenu") for x in (rf or {}).get("attributions", []) if x.get("texte")}
    for chemin, a in _affirmations(document):
        reut = a.get("reutilisation") or {}
        if reut.get("contenu_repris") is False:
            continue
        if (reut.get("obligations") or {}).get("attribution") and chemin not in attribues:
            erreurs_.append(f"{chemin} : attribution exigée absente de reutilisation_fiche (export)")
    for i, photo in enumerate(document.get("photos", [])):
        if photo.get("statut") == "refusee":
            continue
        if photo.get("licence") not in ("cc0", "pd") and not photo.get("credit"):
            erreurs_.append(f"photos[{i}] : crédit absent")
        if rf is not None and f"/photos[{i}]" not in attribues:
            erreurs_.append(f"photos[{i}] : crédit absent de reutilisation_fiche (export)")
    if rf and rf.get("profil", {}).get("usage_commercial") and rf.get("non_commercial"):
        erreurs_.append(f"profil commercial : contenus non commerciaux présents {rf['non_commercial']}")
    return erreurs_


def main(chemins: list[str]) -> int:
    code = 0
    for chemin in chemins:
        document = json.loads(Path(chemin).read_text(encoding="utf-8"))
        liste = erreurs(document) + coherence(document)
        if liste:
            code = 1
            print(f"✘ {chemin} ({schema_pour(document)})")
            for e in liste:
                print(f"   - {e}")
        else:
            print(f"✔ {chemin} ({schema_pour(document)})")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```


## `skills/fiche/scripts/migrer.py`

**Rôle :** Migration des fiches 0.1 au format 0.2.

```python
#!/usr/bin/env python3
"""Migre une fiche produite par la version 0.1 vers le format 0.2.

Usage : python3 migrer.py fiche.json [--profil profil-projet.json] [--sortie nouvelle.json]

Ce que fait la migration (sans nouvelle recherche, sans rien inventer) :
- chaque affirmation reçoit sa nature (`nature_source`) et l'indication de consultation
  de l'ouvrage cité (`ouvrage_consulte`, `verification_originale`) : une information de
  complément citant un ouvrage est marquée « ouvrage cité non consulté » ;
- l'état de chaque champ est recalculé avec les règles actuelles (divergences conservées,
  corroboration par origines indépendantes, réutilisation selon la ressource et le profil) ;
- les décisions de réutilisation et les obligations d'export sont calculées
  (`reutilisation`, `reutilisation_fiche`, `execution.prelevements`) ;
- les contrôles de similarité qui n'ont pas laissé de trace sont déclarés « non exécutés »
  avec leur motif, jusqu'à ce qu'ils soient relancés (`reformulation.py --enregistrer`).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decider import decider_champ, nature_source  # noqa: E402
from obligations import appliquer  # noqa: E402

VERSION_FORMAT = "0.2"
SYNTHESES = ("taxref", "patrinat", "bdc", "catalogue of life", "checklistbank", "gbif", "liste rouge", "uicn", "rapportage",
             "sensibilit", "wikidata", "inaturalist")


def nature_par_defaut(a: dict) -> str:
    if a.get("niveau") == "complement":
        return "secondaire"
    texte = f"{a.get('source', '')} {a.get('url', '')}".lower()
    if any(k in texte for k in SYNTHESES):
        return "synthese"
    return "primaire" if a.get("origine") == a.get("source") else "synthese"


def migrer_affirmation(a: dict) -> None:
    a.setdefault("nature_source", nature_par_defaut(a))
    if "ouvrage_consulte" not in a:
        a["ouvrage_consulte"] = not (a["nature_source"] == "secondaire" and a.get("origine") != a.get("source"))
    if not a["ouvrage_consulte"]:
        a.setdefault("verification_originale", "non_verifiee")
    if "licence" in a and "licence" not in a.get("reutilisation", {}):
        a.setdefault("reutilisation", {})["licence"] = a.pop("licence")


def migrer(doc: dict, profil: dict | None = None) -> dict:
    profil = profil or {}
    if doc.get("version_format") == VERSION_FORMAT:
        return doc
    for famille in doc.get("familles", {}).values():
        for champ in famille.get("champs", {}).values():
            affs = champ.get("affirmations") or []
            for a in affs:
                migrer_affirmation(a)
            if not affs:
                continue
            r = decider_champ({"affirmations": affs}, profil)
            champ["etat"] = r["etat"]
            for cle in ("nature_preuve", "divergences", "references_conservees"):
                if r.get(cle):
                    champ["references_sans_reprise" if cle == "references_conservees" else cle] = [
                        {"origine": x.get("origine"), "source": x.get("source"), "motif": x.get("refus")} for x in r[cle]
                    ] if cle == "references_conservees" else r[cle]
            if r.get("niveau") == "complement":
                champ["niveau"] = "complement"
            elif champ.get("niveau") == "complement":
                champ.pop("niveau")
            limites = sorted({l for v in r.get("valeurs", []) for l in v.get("limites", [])})
            if limites:
                champ["limites"] = limites
    for p in doc.get("identite", {}).get("preuves", []) + doc.get("presence", {}).get("preuves", []):
        migrer_affirmation(p)
    appliquer(doc, profil)
    execution = doc.setdefault("execution", {})
    controles = execution.setdefault("controles", [])
    couverts = {(c.get("document") or {}).get("url") for c in controles}
    urls = sorted({a["url"] for f in doc.get("familles", {}).values() for c in f.get("champs", {}).values()
                   for a in c.get("affirmations", []) if a.get("url") and nature_source(a) == "secondaire"})
    for url in urls:
        if url not in couverts:
            controles.append({"controle": "similarite_textuelle", "statut": "non_execute", "document": {"url": url},
                              "motif": "fiche produite par la version 0.1 : contrôle non enregistré ; à relancer avec reformulation.py --enregistrer"})
    doc["version_format"] = VERSION_FORMAT
    return doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--profil", type=Path)
    parser.add_argument("--sortie", type=Path)
    args = parser.parse_args(argv)
    doc = json.loads(args.fiche.read_text(encoding="utf-8"))
    profil = json.loads(args.profil.read_text(encoding="utf-8")) if args.profil and args.profil.exists() else {}
    migrer(doc, profil)
    (args.sortie or args.fiche).write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✔ {args.sortie or args.fiche} migrée au format {VERSION_FORMAT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/scripts/photos.py`

**Rôle :** Recherche de photos sous licence réutilisable (Commons primées, iNaturalist) avec crédit, orientation et vérification de l'espèce.

```python
#!/usr/bin/env python3
"""Cherche des photos sous licence libre pour une espèce, avec leur crédit.

Usage :
  python3 photos.py --nom "Rana temporaria" [--profil profil-projet.json]
                    [--max 3] [--telecharger <dossier temporaire> --prefixe photo]

But : deux belles photos par espèce, une en paysage et une en portrait.
Sources, classées par qualité :
  1. Wikimedia Commons, catégorie de l'espèce (reliée à son élément Wikidata,
     vérifié par le nom scientifique P225) : Featured pictures, Valued images,
     Quality images (photos primées par des jurys), puis image Wikidata ;
  2. iNaturalist : observations de « qualité recherche » (espèce validée par la
     communauté), classées par nombre de favoris.
Le script propose jusqu'à --max candidates par orientation ; la plus belle de
chaque orientation est choisie en regardant les images (étape du skill).

Chaque photo porte sa licence, son auteur et un texte de crédit prêt à afficher.
La décision (retenue ou refusée, et pourquoi) applique `decider.decider_photos`.
Les coordonnées de prise de vue ne sont jamais conservées.

Sortie : JSON sur la sortie standard. Bibliothèque standard seule.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decider import decider_photos  # noqa: E402

AGENT = "ExpertFauneFranceBot/0.1 (https://github.com/KevinAlmy/expert-faune-france)"
PAUSE = 1.0  # secondes entre deux requêtes vers un même service

LIBELLES = {
    "cc0": ("CC0 (domaine public volontaire)", "https://creativecommons.org/publicdomain/zero/1.0/"),
    "pd": ("Domaine public", None),
    "cc-by": ("CC BY", "https://creativecommons.org/licenses/by/{v}/"),
    "cc-by-sa": ("CC BY-SA", "https://creativecommons.org/licenses/by-sa/{v}/"),
    "cc-by-nc": ("CC BY-NC", "https://creativecommons.org/licenses/by-nc/{v}/"),
    "cc-by-nc-sa": ("CC BY-NC-SA", "https://creativecommons.org/licenses/by-nc-sa/{v}/"),
    "cc-by-nd": ("CC BY-ND", "https://creativecommons.org/licenses/by-nd/{v}/"),
    "cc-by-nc-nd": ("CC BY-NC-ND", "https://creativecommons.org/licenses/by-nc-nd/{v}/"),
}


def lire(url: str, json_attendu: bool = True):
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        corps = reponse.read().decode("utf-8", errors="replace")
    time.sleep(PAUSE)
    return json.loads(corps) if json_attendu else corps


# ---------------------------------------------------------------- licences

def normaliser_licence(texte: str) -> tuple[str, str]:
    """« CC BY-SA 4.0 », « cc-by-sa-4.0 », « CC-zero », « PD-self » → (code, version)."""
    t = (texte or "").strip().lower().replace("_", "-").replace(" ", "-")
    if not t:
        return "inconnue", ""
    if t in {"cc0", "cc-zero", "cc0-1.0", "cc-0"} or t.startswith(("cc-zero", "cc0")):
        return "cc0", "1.0"
    if t.startswith(("pd", "public-domain", "domaine-public")):
        return "pd", ""
    m = re.match(r"(?:cc-)?(by(?:-nc)?(?:-sa|-nd)?)(?:-(\d(?:\.\d)?))?", t.removeprefix("cc-"))
    if m and t.startswith(("cc-by", "by")):
        return "cc-" + m.group(1), m.group(2) or ""
    if "gfdl" in t:
        return "gfdl", ""
    if t in {"arr", "all-rights-reserved", "copyright"}:
        return "arr", ""
    return "inconnue", ""


def meilleure_licence(modeles: list[str]) -> tuple[str, str]:
    """Une image sous plusieurs licences au choix : on retient la plus permissive."""
    ordre = ["cc0", "pd", "cc-by", "cc-by-sa", "cc-by-nc", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd", "gfdl", "arr", "inconnue"]
    trouvees = [normaliser_licence(m) for m in modeles]
    trouvees = [t for t in trouvees if t[0] != "inconnue"] or [("inconnue", "")]
    return min(trouvees, key=lambda t: ordre.index(t[0]))


def nettoyer_auteur(texte: str) -> str:
    """Retire le balisage wiki ou HTML d'un nom d'auteur."""
    t = re.sub(r"<[^>]+>", "", html.unescape(texte or ""))
    m = re.match(r"No machine-readable author provided\.\s*(.+?)\s+assumed", t)
    if m:  # texte automatique de Commons : l'auteur présumé est le déposant
        t = m.group(1)
    t = t.replace("'''", "").replace("''", "")
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", t)  # [[User:X|Nom]] → Nom
    t = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", t)  # [url Nom] → Nom
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    return re.sub(r"\s+", " ", t).strip(" .;,")


def licence_depuis_wikitexte(wikitexte: str) -> tuple[tuple[str, str], str]:
    """Licence et auteur d'une page de fichier Commons, lus dans son texte source."""
    modeles = re.findall(r"\{\{\s*([^|}]+)", wikitexte)
    candidats = []
    for m in modeles:
        nom = m.strip()
        if nom.lower() == "self":
            continue
        candidats.append(nom)
    for bloc in re.findall(r"\{\{\s*self\s*\|([^}]*)\}\}", wikitexte, flags=re.I):
        candidats += [x.strip() for x in bloc.split("|") if "=" not in x]
    licence = meilleure_licence([c for c in candidats if re.match(r"(?i)(cc|pd|gfdl|public)", c)])
    auteur = ""
    m = re.search(r"\|\s*(?:author|auteur)\s*=\s*(.+)", wikitexte, flags=re.I)
    if m:
        auteur = nettoyer_auteur(m.group(1))
    return licence, auteur


# ---------------------------------------------------------------- Wikimedia Commons

def element_wikidata(nom: str) -> tuple[str, dict] | None:
    """Élément Wikidata de l'espèce, trouvé par sa page Wikispecies, vérifié par P225."""
    titre = urllib.parse.quote(nom.replace(" ", "_"))
    try:
        donnees = lire(f"https://www.wikidata.org/wiki/Special:EntityData/Special:ItemByTitle/specieswiki/{titre}.json")
    except (urllib.error.URLError, json.JSONDecodeError):
        try:
            requete = urllib.request.Request(
                f"https://www.wikidata.org/wiki/Special:ItemByTitle/specieswiki/{titre}", headers={"User-Agent": AGENT}
            )
            with urllib.request.urlopen(requete, timeout=30) as r:
                qid = r.geturl().rsplit("/", 1)[-1]
            donnees = lire(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
        except (urllib.error.URLError, json.JSONDecodeError, ValueError):
            return None
    for qid, entite in donnees.get("entities", {}).items():
        noms = [c["mainsnak"].get("datavalue", {}).get("value") for c in entite.get("claims", {}).get("P225", [])]
        if nom in noms:
            return qid, entite
    return None


def url_miniature_commons(fichier: str, largeur: int = 1280) -> str:
    """Adresse directe d'une miniature Commons (chemin calculé, sans redirection)."""
    nom = fichier.replace(" ", "_")
    h = hashlib.md5(nom.encode("utf-8")).hexdigest()
    nom_url = urllib.parse.quote(nom)
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{nom_url}/{largeur}px-{nom_url}"


def infos_commons(fichier: str) -> dict:
    """Licence, auteur et dimensions d'un fichier Commons (API, sinon texte source)."""
    titre = urllib.parse.quote("File:" + fichier.replace(" ", "_"))
    page = f"https://commons.wikimedia.org/wiki/{titre}"
    image = url_miniature_commons(fichier)
    infos = {"url_page": page, "url_image": image}
    try:
        api = lire(
            "https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo"
            f"&iiprop=extmetadata|size&titles={titre}"
        )
        ii = next(iter(api["query"]["pages"].values()))["imageinfo"][0]
        meta = ii.get("extmetadata", {})
        code, version = normaliser_licence(meta.get("LicenseShortName", {}).get("value", ""))
        infos.update(
            licence=code, version=version, auteur=nettoyer_auteur(meta.get("Artist", {}).get("value", "")),
            largeur=ii.get("width"), hauteur=ii.get("height"), lecture="API Commons",
        )
        return infos
    except (urllib.error.URLError, json.JSONDecodeError, KeyError, StopIteration):
        pass
    try:
        texte = lire(f"https://commons.wikimedia.org/w/index.php?title={titre}&action=raw", json_attendu=False)
    except urllib.error.URLError as erreur:
        infos.update(licence="inconnue", version="", auteur="", lecture=f"page illisible : {erreur}")
        return infos
    (code, version), auteur = licence_depuis_wikitexte(texte)
    infos.update(licence=code, version=version, auteur=auteur, lecture="texte source de la page (API limitée)")
    return infos


def recherche_commons(requete: str, limite: int = 8) -> list[str]:
    """Fichiers Commons trouvés par le moteur de recherche (page de recherche, pas l'API)."""
    url = (
        "https://commons.wikimedia.org/w/index.php?ns6=1&fulltext=1&limit=20&search="
        + urllib.parse.quote(requete)
    )
    try:
        page = lire(url, json_attendu=False)
    except urllib.error.URLError:
        return []
    vus: list[str] = []
    for titre in re.findall(r'title="File:([^"]+)"', page):
        titre = html.unescape(titre)
        if titre not in vus and titre.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff")):
            vus.append(titre)
    return vus[:limite]


LABELS_COMMONS = [
    ("Assessments", 4.0, "Featured picture de Commons (sélection des meilleures photos)"),
    ("VI", 3.5, "Valued image de Commons (meilleure illustration de l'espèce)"),
    ("QualityImage", 3.0, "Quality image de Commons (qualité technique validée)"),
]


def photos_commons(nom: str) -> list[dict]:
    trouve = element_wikidata(nom)
    if not trouve:
        return []
    qid, entite = trouve
    revendications = entite.get("claims", {})
    categorie = next(
        (c["mainsnak"]["datavalue"]["value"] for c in revendications.get("P373", []) if c["mainsnak"].get("datavalue")),
        nom,
    )
    candidats: dict[str, tuple[float, str]] = {}
    for modele, rang, label in LABELS_COMMONS:
        for fichier in recherche_commons(f'incategory:"{categorie.replace(" ", "_")}" hastemplate:"{modele}"', 6):
            candidats.setdefault(fichier, (rang, label))
    for c in revendications.get("P18", []):
        fichier = c["mainsnak"].get("datavalue", {}).get("value")
        if fichier:
            candidats.setdefault(fichier, (2.0, "image principale de l'élément Wikidata"))
    photos = []
    for fichier, (rang, label) in list(candidats.items())[:12]:
        infos = infos_commons(fichier)
        if not infos.get("largeur"):
            infos.update(dimensions_distantes(infos["url_image"]) or {})
        photos.append({
            "id": f"commons:{fichier}",
            "source": "Wikimedia Commons",
            "titre": fichier,
            **infos,
            "rang_qualite": rang,
            "qualite": label,
            "identite_verifiee": True,
            "verification": f"fichier de la catégorie Commons « {categorie} », reliée à l'élément Wikidata {qid} "
            f"dont le nom scientifique (P225) est « {nom} »",
        })
    return photos


def dimensions_jpeg(donnees: bytes) -> tuple[int, int] | None:
    """Largeur et hauteur lues dans l'en-tête d'un JPEG (segment SOF)."""
    i = 2
    while i + 9 < len(donnees):
        if donnees[i] != 0xFF:
            i += 1
            continue
        marqueur = donnees[i + 1]
        longueur = int.from_bytes(donnees[i + 2 : i + 4], "big")
        if marqueur in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            hauteur = int.from_bytes(donnees[i + 5 : i + 7], "big")
            largeur = int.from_bytes(donnees[i + 7 : i + 9], "big")
            return largeur, hauteur
        i += 2 + longueur
    return None


def dimensions_distantes(url: str) -> dict | None:
    """Dimensions d'une image en ne lisant que le début du fichier."""
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT, "Range": "bytes=0-131071"})
    try:
        with urllib.request.urlopen(requete, timeout=30) as r:
            dims = dimensions_jpeg(r.read())
    except (urllib.error.URLError, OSError):
        return None
    time.sleep(PAUSE / 2)
    return {"largeur_miniature": dims[0], "hauteur_miniature": dims[1]} if dims else None


# ---------------------------------------------------------------- iNaturalist

def auteur_inaturalist(photo: dict, observation: dict) -> str:
    """Nom à créditer : celui de l'attribution, sinon celui de l'observateur
    (une photo CC0 porte seulement « no rights reserved »)."""
    texte = re.sub(r"^\(c\)\s*|,?\s*(some|no|all) rights reserved.*$", "", photo.get("attribution") or "", flags=re.I)
    nom = nettoyer_auteur(photo.get("attribution_name") or texte)
    if not nom:
        utilisateur = observation.get("user") or {}
        nom = utilisateur.get("name") or utilisateur.get("login") or ""
    return nom


def photos_inaturalist(nom: str, profil: dict | None = None) -> list[dict]:
    """Photos des observations de « qualité recherche » (espèce validée par la communauté),
    classées par nombre de favoris, sous licence réutilisable."""
    licences = ["cc0", "cc-by", "cc-by-sa"]
    if profil and profil.get("usage_commercial") is False:
        licences += ["cc-by-nc", "cc-by-nc-sa"]
    try:
        recherche = lire(
            "https://api.inaturalist.org/v1/observations?quality_grade=research&order_by=votes&per_page=15"
            f"&photo_license={','.join(licences)}&taxon_name=" + urllib.parse.quote(nom)
        )
    except (urllib.error.URLError, json.JSONDecodeError):
        return []
    photos = []
    for obs in recherche.get("results", []):
        taxon = obs.get("taxon") or {}
        if taxon.get("name") != nom or taxon.get("rank") != "species" or not obs.get("photos"):
            continue
        p = obs["photos"][0]
        if (p.get("license_code") or "") not in licences:
            continue
        code, version = normaliser_licence(p.get("license_code"))
        dims = p.get("original_dimensions") or {}
        favoris = obs.get("faves_count") or 0
        photos.append({
            "id": f"inaturalist:{p.get('id')}",
            "source": "iNaturalist",
            "titre": f"Photo iNaturalist {p.get('id')}",
            "url_page": f"https://www.inaturalist.org/photos/{p.get('id')}",
            "url_image": (p.get("url") or "").replace("/square.", "/large."),
            "licence": code,
            "version": version or "4.0",
            "auteur": auteur_inaturalist(p, obs),
            "largeur": dims.get("width"),
            "hauteur": dims.get("height"),
            "lecture": "API iNaturalist",
            "rang_qualite": 1.0 + min(favoris, 20) / 5,
            "qualite": f"observation iNaturalist classée par votes ({favoris} favoris)",
            "identite_verifiee": True,
            "verification": f"observation iNaturalist {obs.get('id')} de qualité recherche : espèce « {nom} » validée par la communauté",
        })
    return photos


# ---------------------------------------------------------------- assemblage

def orientation(photo: dict) -> str:
    l = photo.get("largeur") or photo.get("largeur_miniature") or 0
    h = photo.get("hauteur") or photo.get("hauteur_miniature") or 0
    if not l or not h:
        return "inconnue"
    rapport = l / h
    return "paysage" if rapport >= 1.2 else "portrait" if rapport <= 0.9 else "carre"


def score(photo: dict) -> float:
    cote = max(photo.get("largeur") or 0, photo.get("hauteur") or 0, photo.get("largeur_miniature") or 0)
    return photo.get("rang_qualite", 1.0) + min(cote, 4000) / 4000


def credit(photo: dict) -> tuple[str, str, str | None]:
    libelle, url = LIBELLES.get(photo["licence"], (photo["licence"], None))
    version = photo.get("version") or ""
    if url and "{v}" in url:
        url = url.format(v=version or "4.0")
        libelle = f"{libelle} {version}".strip()
    auteur = photo.get("auteur") or "auteur inconnu"
    texte = f"Photo : {auteur}, {libelle}, via {photo['source']}"
    return libelle, url, texte


def fiche_photo(photo: dict) -> dict:
    libelle, url_licence, texte = credit(photo)
    return {
        "source": photo["source"],
        "url_page": photo["url_page"],
        "url_image": photo["url_image"],
        "titre": photo["titre"],
        "auteur": photo.get("auteur") or None,
        "licence": photo["licence"],
        "licence_libelle": libelle,
        "licence_url": url_licence,
        "largeur": photo.get("largeur") or photo.get("largeur_miniature"),
        "hauteur": photo.get("hauteur") or photo.get("hauteur_miniature"),
        "orientation_origine": orientation(photo),
        "statut": "proposee",
        "qualite": photo.get("qualite"),
        "credit": texte,
        "verification": photo["verification"],
        "consulte_le": dt.date.today().isoformat(),
        **({"restriction": "usage non commercial seulement"} if photo["licence"] in {"cc-by-nc", "cc-by-nc-sa"} else {}),
    }


def chercher(nom: str, profil: dict | None = None, par_orientation: int = 3) -> dict:
    """Candidates classées par qualité, puis réparties en paysage et portrait.
    Le choix final (la plus belle de chaque orientation) se fait en regardant les images."""
    candidates = sorted(photos_commons(nom) + photos_inaturalist(nom, profil), key=score, reverse=True)
    for c in candidates:
        c["orientation"] = orientation(c)
    decision = decider_photos(candidates, profil)
    par_id = {c["id"]: c for c in candidates}
    resultat: dict = {"nom": nom, "paysage": [], "portrait": [], "carre": []}
    for ident in decision["admises"]:
        c = par_id[ident]
        groupe = resultat.get(c["orientation"])
        if groupe is not None and len(groupe) < par_orientation:
            groupe.append(fiche_photo(c))
    resultat["refusees"] = decision["refusees"]
    resultat["sources_interrogees"] = [
        "Wikimedia Commons (Featured, Valued et Quality images de la catégorie de l'espèce ; image Wikidata)",
        "iNaturalist (observations de qualité recherche classées par votes)",
    ]
    return resultat


def telecharger(photos: list[dict], dossier: Path, prefixe: str) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    for i, photo in enumerate(photos, 1):
        chemin = dossier / f"{prefixe}-{photo['orientation_origine']}-{i}.jpg"
        requete = urllib.request.Request(photo["url_image"], headers={"User-Agent": AGENT})
        for essai in range(3):
            try:
                with urllib.request.urlopen(requete, timeout=60) as r:
                    chemin.write_bytes(r.read())
                photo["fichier_local"] = str(chemin)
                photo.pop("telechargement", None)
                break
            except urllib.error.HTTPError as erreur:
                photo["telechargement"] = f"échec : HTTP {erreur.code}"
                if erreur.code != 429:
                    break
                time.sleep(10 * (essai + 1))  # serveur saturé ou trop sollicité : on ralentit
            except (urllib.error.URLError, OSError) as erreur:
                photo["telechargement"] = f"échec : {erreur}"
                break
        time.sleep(PAUSE * 3)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--nom", required=True, help="nom scientifique retenu")
    parser.add_argument("--profil", type=Path)
    parser.add_argument("--max", type=int, default=3, help="candidates par orientation")
    parser.add_argument("--telecharger", type=Path)
    parser.add_argument("--prefixe", default="photo")
    args = parser.parse_args(argv)
    profil = json.loads(args.profil.read_text(encoding="utf-8")) if args.profil and args.profil.exists() else None
    resultat = chercher(args.nom, profil, args.max)
    if args.telecharger:
        telecharger(resultat["paysage"] + resultat["portrait"] + resultat["carre"], args.telecharger, args.prefixe)
    json.dump(resultat, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/scripts/taxref.py`

**Rôle :** Recherche d'un nom dans l'export TAXREF local.

```python
#!/usr/bin/env python3
"""Recherche d'un taxon dans un export TAXREF local (bibliothèque standard seule).

Usage :
  python3 taxref.py cherche --export DOSSIER --nom "Rana temporaria"
  python3 taxref.py cherche --export DOSSIER --nom "Grenouille rousse"
  python3 taxref.py compte  --export DOSSIER

DOSSIER contient TAXREFvNN.txt (et, facultatif, habitats_note.csv). La table de
correspondance des codes est lue dans ../config/taxref-vNN.json.

Sortie : JSON sur la sortie standard. Le script ne décide rien d'autre que ce
que TAXREF dit ; la décision (fiche, candidature, exclusion) applique la table
de correspondance, documentée et versionnée.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
csv.field_size_limit(10**9)


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, sans ponctuation superflue."""
    sans_accents = "".join(
        c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s-]", " ", sans_accents.lower())).strip()


def trouver_export(dossier: Path) -> tuple[Path, str]:
    fichiers = sorted(dossier.glob("TAXREFv*.txt"))
    if not fichiers:
        raise SystemExit(f"Aucun fichier TAXREFvNN.txt dans {dossier}")
    fichier = fichiers[-1]
    version = re.search(r"TAXREFv(\d+)", fichier.name).group(1)  # type: ignore[union-attr]
    return fichier, version


def charger_config(version: str) -> dict:
    chemin = CONFIG_DIR / f"taxref-v{version}.json"
    if not chemin.exists():
        raise SystemExit(
            f"Table de correspondance absente : {chemin.name}. "
            "Toute espèce de cette version resterait candidate (« code non documenté »)."
        )
    return json.loads(chemin.read_text(encoding="utf-8"))


def libelles_habitats(dossier: Path) -> dict[str, str]:
    chemin = dossier / "habitats_note.csv"
    if not chemin.exists():
        return {}
    brut = chemin.read_bytes()
    try:
        texte = brut.decode("utf-8")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
    return {
        ligne["HABITAT"]: ligne["LB_HABITAT"]
        for ligne in csv.DictReader(texte.splitlines(), delimiter=";")
    }


def lignes(fichier: Path):
    with fichier.open(encoding="utf-8", newline="") as flux:
        yield from csv.DictReader(flux, delimiter="\t")


def decision_code(config: dict, code: str) -> dict:
    regle = config["codes"].get(code)
    if regle is None:
        return {
            "decision": "candidature",
            "motif": f"code « {code} » non documenté pour la version {config['version']}",
        }
    return regle


def chercher(dossier: Path, requete: str) -> dict:
    fichier, version = trouver_export(dossier)
    config = charger_config(version)
    habitats = libelles_habitats(dossier)
    cible = normaliser(requete)

    animaux: dict[str, dict] = {}
    correspondances: dict[str, set[str]] = {}
    for ligne in lignes(fichier):
        if ligne["REGNE"] != "Animalia":
            continue
        cd_ref = ligne["CD_REF"]
        if ligne["CD_NOM"] == cd_ref:
            animaux.setdefault(cd_ref, {})["accepte"] = ligne
        animaux.setdefault(cd_ref, {}).setdefault("synonymes", [])
        if ligne["CD_NOM"] != cd_ref:
            animaux[cd_ref]["synonymes"].append(ligne)

        if normaliser(ligne["LB_NOM"]) == cible or normaliser(ligne["NOM_COMPLET"]) == cible:
            type_ = "nom_retenu" if ligne["CD_NOM"] == cd_ref else "synonyme"
            correspondances.setdefault(cd_ref, set()).add(type_)
        elif ligne["CD_NOM"] == cd_ref and ligne["NOM_VERN"]:
            noms = [normaliser(n) for n in re.split(r",", re.sub(r"\(.*?\)", "", ligne["NOM_VERN"]))]
            if cible in noms:
                correspondances.setdefault(cd_ref, set()).add("vernaculaire")

    resultats = []
    for cd_ref, types in correspondances.items():
        entree = animaux.get(cd_ref, {})
        accepte = entree.get("accepte")
        if accepte is None:
            continue
        code = accepte["FR"]
        regle = decision_code(config, code)
        resultats.append(
            {
                "correspondance": sorted(types),
                "cd_ref": cd_ref,
                "nom_retenu": accepte["LB_NOM"],
                "auteur": accepte["LB_AUTEUR"],
                "nom_complet": accepte["NOM_COMPLET"],
                "rang": accepte["RANG"],
                "classification": {
                    k.lower(): accepte[k] for k in ("PHYLUM", "CLASSE", "ORDRE", "FAMILLE")
                },
                "groupes_inpn": [accepte[k] for k in ("GROUP1_INPN", "GROUP2_INPN", "GROUP3_INPN") if accepte[k]],
                "noms_vernaculaires": accepte["NOM_VERN"],
                "habitat": {"code": accepte["HABITAT"], "libelle": habitats.get(accepte["HABITAT"], "")},
                "statut_fr": {
                    "colonne": config["documentation"]["colonne_territoriale"],
                    "code": code,
                    "signification": regle.get("signification", ""),
                },
                "decision_taxref": regle,
                "synonymes": [
                    {"cd_nom": s["CD_NOM"], "nom": s["LB_NOM"], "auteur": s["LB_AUTEUR"]}
                    for s in entree.get("synonymes", [])
                ][:50],
                "url": accepte["URL"],
            }
        )

    especes = [r for r in resultats if r["rang"] == "ES"]
    return {
        "requete": requete,
        "taxref": {"version": version, "fichier": fichier.name, "sha256": config["export"]["sha256"]},
        "nombre_taxons": len(resultats),
        "ambigu": len({r["cd_ref"] for r in especes}) > 1,
        "resultats": resultats,
    }


def compter(dossier: Path) -> dict:
    fichier, version = trouver_export(dossier)
    config = charger_config(version)
    filtre = config["filtre_especes"]
    par_code: dict[str, int] = {}
    for ligne in lignes(fichier):
        if ligne["REGNE"] != filtre["regne"] or ligne["RANG"] != filtre["rang"]:
            continue
        if ligne["CD_NOM"] != ligne["CD_REF"]:
            continue
        par_code[ligne["FR"]] = par_code.get(ligne["FR"], 0) + 1
    decisions: dict[str, int] = {}
    for code, n in par_code.items():
        d = decision_code(config, code)["decision"]
        decisions[d] = decisions.get(d, 0) + n
    return {"version": version, "par_code": par_code, "par_decision": decisions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="commande", required=True)
    p_cherche = sub.add_parser("cherche")
    p_cherche.add_argument("--export", required=True, type=Path)
    p_cherche.add_argument("--nom", required=True)
    p_compte = sub.add_parser("compte")
    p_compte.add_argument("--export", required=True, type=Path)
    args = parser.parse_args(argv)
    resultat = chercher(args.export, args.nom) if args.commande == "cherche" else compter(args.export)
    json.dump(resultat, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/scripts/rendre.py`

**Rôle :** Page HTML d'une fiche : photos proposées, couverture, preuves détaillées, sources numérotées, conditions de réutilisation.

```python
#!/usr/bin/env python3
"""Transforme une fiche ou une candidature JSON en page HTML lisible, autonome.

Usage : python3 rendre.py expert-faune-sortie/grenouille-rousse/fiche.json [-o fiche.html]
Sans -o, la page est écrite à côté du JSON (même nom, extension .html).

Bibliothèque standard seule. Toute valeur lue est échappée : la page n'exécute
aucun contenu venu des sources. Elle n'ajoute rien à la fiche : elle la montre.
"""

from __future__ import annotations

import argparse
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reformulation import affirmations  # noqa: E402  (même parcours que le contrôle de reformulation)

FAMILLES = {
    "reconnaissance": "Reconnaissance",
    "repartition": "Présence et répartition",
    "habitats": "Habitats",
    "alimentation": "Alimentation",
    "reproduction": "Reproduction",
    "developpement": "Développement et longévité",
    "comportements": "Comportements",
    "activite": "Activité et cycle annuel",
    "interactions": "Interactions écologiques",
    "conservation": "Conservation",
    "observation_respectueuse": "Observation respectueuse",
}
ETATS_CHAMP = {
    "documente": "Documenté",
    "corrobore": "Corroboré",
    "incertain": "Incertain",
    "contradictoire": "Contradictoire",
    "non_renseigne": "Non renseigné",
}
ETATS_RECHERCHE = {
    "non_recherche": "Non recherchée",
    "recherche_effectuee": "Recherche effectuée",
    "recherche_partielle": "Recherche partielle",
    "recherche_sans_resultat": "Sans résultat",
    "acces_indisponible": "Accès indisponible",
    "non_applicable": "Sans objet",
}
ETATS_ENTREE = {
    "fiche_complete": "Fiche complète",
    "fiche_partielle": "Fiche partielle",
    "fiche_minimale": "Fiche minimale",
    "candidate": "Candidature",
}

CSS = """
/* VOICE everyday: a naturalist's field plate, calm and exact
   IDEA a museum specimen label + field-guide plate, one row per family
   PICTURE coverage plate: one square per field, coloured by its state
   COLOUR white ground, pond-green #17614a field, ochre #c98a12 for gaps, rust for contradictions
   TYPE Archivo (display and text), italic only for the scientific name
   LAYOUT green band with name and key statuses; plate full width; families in two columns from 900px */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1512);--ink:light-dark(#13201a,#e6efe9);--mute:light-dark(#4f5f57,#a3b5ab);--band:light-dark(#17614a,#123d31);--bandink:#f4fbf7;--doc:light-dark(#17614a,#4fbf92);--cor:light-dark(#0b3d2e,#9be3c3);--inc:light-dark(#c98a12,#e8b74a);--con:light-dark(#b23a1e,#f07a5a);--line:light-dark(#d5e0da,#2a3a32);--soft:light-dark(#eef5f1,#16211c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Archivo,system-ui,sans-serif;overflow-x:clip}
a{color:inherit;text-underline-offset:2px}
.band{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
.head{background:var(--band);color:var(--bandink);margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + clamp(24px,4vw,56px))}
.head .wrap{display:grid;gap:24px}
@media(min-width:900px){.head .wrap{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);align-items:end}}
h1{font-size:clamp(34px,5vw,52px);line-height:1.05;letter-spacing:-.02em;margin:0;font-style:italic;font-weight:700}
.auteur{white-space:nowrap;font-style:normal;font-weight:400;font-size:.5em;letter-spacing:0}
.vern{font-size:20px;margin:8px 0 0}
.classif{color:color-mix(in srgb,var(--bandink) 78%,transparent);margin:12px 0 0;font-size:15px}
.etiquette{border:1px solid color-mix(in srgb,var(--bandink) 40%,transparent);padding:16px 18px;display:grid;gap:10px;font-size:15px}
.etiquette div{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid color-mix(in srgb,var(--bandink) 20%,transparent);padding-bottom:8px}
.etiquette div:last-child{border:0;padding:0}
.etiquette b{font-weight:600;text-align:right}
h2{font-size:28px;line-height:1.1;letter-spacing:-.01em;margin:0 0 6px}
.lead{color:var(--mute);margin:0 0 20px;max-width:70ch}
.chiffres{display:grid;grid-template-columns:repeat(auto-fit,minmax(9em,1fr));gap:12px;margin-bottom:24px}
.chiffres div{border-top:3px solid var(--doc);padding-top:8px}
.chiffres strong{display:block;font-size:34px;line-height:1.1;font-variant-numeric:tabular-nums}
.chiffres span{color:var(--mute);font-size:14px}
.planche{display:grid;gap:2px;border-top:1px solid var(--line)}
.ligne{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}
.ligne a{text-decoration:none;font-weight:600}
.cases{display:flex;flex-wrap:wrap;gap:4px}
.c{width:22px;height:22px;border:2px solid var(--doc)}
.c.documente{background:var(--doc)}
.c.corrobore{background:var(--cor);border-color:var(--cor)}
.c.incertain{border-color:var(--inc);background:repeating-linear-gradient(45deg,var(--inc) 0 3px,transparent 3px 7px)}
.c.contradictoire{background:var(--con);border-color:var(--con)}
.c.complement{background:var(--soft);border-color:var(--doc);box-shadow:inset 0 0 0 3px var(--bg),inset 0 0 0 11px var(--doc)}
.c.incertain.complement{box-shadow:none;border-color:var(--inc);background:repeating-linear-gradient(45deg,var(--inc) 0 3px,transparent 3px 7px)}
.c.non_renseigne{border-color:var(--inc);border-style:dashed;background:transparent}
.rech{font-size:14px;color:var(--mute);white-space:nowrap}
.legende{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:14px;font-size:14px;color:var(--mute)}
.legende span{display:inline-flex;align-items:center;gap:8px}
.legende .c{width:16px;height:16px}
@media(max-width:600px){.ligne{grid-template-columns:minmax(0,1fr) auto}.cases{grid-column:1/-1;order:3}}
.familles{display:grid;gap:20px}
@media(min-width:900px){.familles{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.fam{background:var(--soft);padding:20px;scroll-margin-top:16px}
.fam h3{font-size:21px;margin:0 0 4px}
.fam .just{color:var(--mute);font-size:14px;margin:0 0 12px}
.champ{border-top:1px solid var(--line);padding:10px 0}
.champ h4{margin:0;font-size:16px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
.pastille{font-size:13px;font-weight:600;padding:1px 8px;border:1px solid currentColor;white-space:nowrap}
.p-documente,.p-corrobore{color:var(--doc)}
.p-incertain,.p-non_renseigne{color:var(--inc)}
.p-contradictoire{color:var(--con)}
.p-complement{color:var(--mute);border-style:dashed}
.champ ul{margin:6px 0 0;padding-left:20px}
.champ details{margin-top:6px;font-size:14px;color:var(--mute)}
.champ summary{cursor:pointer}
.aff{margin:8px 0 0;padding-left:12px;border-left:2px solid var(--line);overflow-wrap:anywhere}
.piste{font-size:14px;margin:10px 0 0}
.cols{display:grid;gap:28px}
@media(min-width:900px){.cols{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.cols ol,.cols ul{padding-left:20px;margin:0}
.cols li{margin-bottom:8px;overflow-wrap:anywhere}
.sm{font-size:14px;color:var(--mute)}
.appel{font-size:13px;font-weight:600;color:var(--doc);text-decoration:none;margin-left:2px}
.biblio{padding-left:28px;margin:0;columns:2 22em;column-gap:40px}
.biblio li{break-inside:avoid;margin-bottom:12px;overflow-wrap:anywhere}
.photos{display:grid;gap:16px;grid-template-columns:minmax(0,2fr) minmax(0,1fr);align-items:start}
@media(max-width:600px){.photos{grid-template-columns:minmax(0,1fr)}}
.photo{margin:0}
.autres{margin-top:16px}
.autres summary{cursor:pointer;color:var(--mute)}
.grille{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));margin-top:12px}
.photo img,.photo .cadre{display:block;width:100%;height:auto;background-repeat:no-repeat;background-color:var(--soft)}
.photo figcaption{font-size:13px;color:var(--mute);margin-top:6px;overflow-wrap:anywhere}
footer{border-top:1px solid var(--line);color:var(--mute);font-size:14px}
"""


def e(valeur) -> str:
    return escape("" if valeur is None else str(valeur), quote=True)


def lien(texte, url) -> str:
    if url and str(url).startswith(("https://", "http://")):
        return f'<a href="{e(url)}">{e(texte)}</a>'
    return e(texte)


MOTS = {
    "presence_sauvage_metropole": "Présence sauvage en métropole",
    "code_non_documente": "Code TAXREF non documenté",
    "etablie": "Établie", "indigene": "Indigène", "introduite": "Introduite", "indeterminee": "Indéterminée"}


def libelle(cle: str) -> str:
    return MOTS.get(cle, cle.replace("_", " ").capitalize())


def liste_valeurs(valeur) -> str:
    if valeur is None:
        return ""
    if isinstance(valeur, list):
        return "<ul>" + "".join(f"<li>{e(v)}</li>" for v in valeur) + "</ul>"
    if isinstance(valeur, dict):
        return "<ul>" + "".join(f"<li>{e(libelle(k))} : {e(v)}</li>" for k, v in valeur.items()) + "</ul>"
    return f"<ul><li>{e(valeur)}</li></ul>"


NATURES = {"primaire": "source primaire", "synthese": "synthèse ou référentiel", "secondaire": "source secondaire"}


def affirmation(a: dict) -> str:
    """Distingue la source lue, l'ouvrage cité, sa consultation, le passage et le niveau de preuve."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from decider import nature_source, ouvrage_consulte, origine_identifiable

    contexte = " · ".join(e(a[k]) for k in ("taxon", "territoire", "contexte", "stade_ou_saison", "population") if a.get(k))
    reut = a.get("reutilisation", {})
    nature = nature_source(a)
    if not origine_identifiable(a):
        ouvrage = "aucun ouvrage cité par la source"
    elif a.get("origine") == a.get("source"):
        ouvrage = "la source elle-même"
    else:
        etat_lecture = {"soutenue": "consulté, soutient la valeur", "partielle": "consulté, soutient en partie",
                        "non_soutenue": "consulté, ne soutient pas la valeur"}.get(a.get("verification_originale"),
                        "consulté" if ouvrage_consulte(a) else "non consulté")
        ouvrage = f"{e(a.get('origine'))} ({etat_lecture})"
    passage = a.get("passage") or {}
    return (
        f'<div class="aff"><div>{e(a.get("valeur"))}{(" " + e(a["unite"])) if a.get("unite") else ""}</div>'
        f'<div>Lu dans : {lien(a.get("source"), a.get("url"))} ({e(a.get("date_ou_version"))}) · {e(NATURES.get(nature, nature))}</div>'
        f'<div>Ouvrage cité : {ouvrage}{(" · " + contexte) if contexte else ""}</div>'
        + (f'<div>Passage : {e(passage.get("localisation"))}</div>' if passage.get("localisation") else "")
        + (f'<div>Limites : {e(a.get("limites"))}</div>' if a.get("limites") else "")
        + f'<div>Réutilisation : {e(reut.get("licence", ""))}{(" · " + e(reut["decision"])) if reut.get("decision") else ""} · consulté le {e(a.get("consulte_le"))}</div>'
        + (f'<div>Diffusion : {e(a["restriction_diffusion"])}</div>' if a.get("restriction_diffusion") else "")
        + "</div>"
    )


def figure_photo(p: dict) -> str:
    """Photo avec son crédit ; le recadrage éventuel est appliqué par CSS, sans modifier le fichier."""
    url = p.get("url_image") or ""
    if not url.startswith("https://"):
        return ""
    r = p.get("recadrage")
    if r and p.get("largeur") and p.get("hauteur"):
        w, h = max(r["largeur"], 0.01), max(r["hauteur"], 0.01)
        px = 0 if w >= 1 else r["x"] / (1 - w) * 100
        py = 0 if h >= 1 else r["y"] / (1 - h) * 100
        ratio = (w * p["largeur"]) / (h * p["hauteur"])
        image = (
            f'<div class="cadre" role="img" aria-label="{e(p.get("controle_visuel") or p.get("titre"))}" '
            f'style="aspect-ratio:{ratio:.4f};background-image:url(&quot;{e(url)}&quot;);'
            f'background-size:{100 / w:.2f}% {100 / h:.2f}%;background-position:{px:.2f}% {py:.2f}%"></div>'
        )
    else:
        image = f'<img src="{e(url)}" alt="{e(p.get("controle_visuel") or p.get("titre"))}" loading="lazy">'
    return (
        f'<figure class="photo {e(p.get("orientation"))}">{image}'
        f'<figcaption>{lien(p.get("credit"), p.get("url_page"))}'
        f'{(" · " + lien("licence", p["licence_url"])) if p.get("licence_url") else ""}</figcaption></figure>'
    )


def references(doc: dict) -> list[dict]:
    """Bibliographie de la fiche : une entrée par origine (ouvrage, étude ou jeu de données),
    numérotée dans l'ordre d'apparition, avec les pages par lesquelles elle a été consultée.
    Fonction réutilisable par une application qui affiche une section « Sources »."""
    liste: list[dict] = []
    index: dict[str, dict] = {}
    for _, a in affirmations(doc):
        cle = a.get("origine") or a.get("source")
        if cle not in index:
            index[cle] = {"numero": len(liste) + 1, "origine": cle, "acces": []}
            liste.append(index[cle])
        acces = {
            "source": a.get("source"),
            "url": a.get("url"),
            "licence": a.get("reutilisation", {}).get("licence"),
            "consulte_le": a.get("consulte_le"),
            "niveau": a.get("niveau", "reference"),
        }
        if acces not in index[cle]["acces"]:
            index[cle]["acces"].append(acces)
    return liste


def appels(affs: list[dict], numeros: dict[str, int]) -> str:
    nums = sorted({numeros[a.get("origine") or a.get("source")] for a in affs if (a.get("origine") or a.get("source")) in numeros})
    return "".join(f'<a class="appel" href="#ref-{n}">[{n}]</a>' for n in nums)


def champ(nom: str, c: dict, numeros: dict[str, int] | None = None) -> str:
    etat = c.get("etat", "non_renseigne")
    affs = c.get("affirmations") or []
    secondaire = c.get("nature_preuve") == "secondaire" or c.get("niveau") == "complement"
    complement = '<span class="pastille p-complement">Source secondaire</span>' if secondaire else ""
    ecartes = "".join(
        f'<div class="aff">Écarté : {e(x.get("valeur"))} ({e(x.get("source"))}) : {e(x.get("motif"))}</div>' for x in c.get("ecartes", [])
    ) + "".join(
        f'<div class="aff">Divergence conservée : {e(d.get("valeur_ecartee"))} ({e(", ".join(d.get("sources_ecartees", [])))}) : {e(d.get("motif"))}</div>'
        for d in c.get("divergences", [])
    ) + "".join(
        f'<div class="aff">Remplacement : {e(h.get("ancienne"))} → {e(h.get("nouvelle"))} : {e(h.get("motif"))}</div>'
        for h in c.get("historique_valeurs", [])
    ) + "".join(
        f'<div class="aff">Référence sans reprise : {e(x.get("origine"))} : {e(x.get("motif"))}</div>' for x in c.get("references_sans_reprise", [])
    )
    preuves = (
        f"<details><summary>{len(affs)} source{'s' if len(affs) > 1 else ''}</summary>"
        + "".join(affirmation(a) for a in affs)
        + ecartes
        + "</details>"
        if affs
        else ""
    )
    return (
        f'<div class="champ"><h4><span>{e(libelle(nom))} {appels(affs, numeros or {})}</span><span>{complement} <span class="pastille p-{e(etat)}">{e(ETATS_CHAMP.get(etat, etat))}</span></span></h4>'
        f"{liste_valeurs(c.get('valeur_synthese'))}{preuves}</div>"
    )


def page(titre: str, corps: str) -> str:
    return (
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<meta name="claude:viewport-fit-sides" content="cover">'
        f"<title>{e(titre)}</title>"
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,400;0,600;0,700;1,700&display=swap" rel="stylesheet">'
        f"<style>{CSS}</style></head><body>{corps}</body></html>"
    )


def pied(doc: dict) -> str:
    ex = doc.get("execution", {})
    return (
        f'<footer class="band"><div class="wrap">Fiche {e(doc.get("id"))} · produite le {e(ex.get("date"))} '
        f'par {e(ex.get("version_skill", "Expert faune de France"))} · requête « {e(ex.get("requete"))} ». '
        "Cette page montre le JSON tel quel : chaque valeur garde sa source, sa licence et son état.</div></footer>"
    )


def bibliographie(doc: dict) -> str:
    entrees = []
    for r in references(doc):
        acces = "".join(
            f"<div class=sm>via {lien(x['source'], x['url'])}"
            f"{' (source de complément)' if x['niveau'] == 'complement' else ''}"
            f"{', licence ' + e(x['licence']) if x['licence'] else ''}"
            f"{', consulté le ' + e(x['consulte_le']) if x['consulte_le'] else ''}</div>"
            for x in r["acces"]
            if x["source"] != r["origine"] or x["url"]
        )
        entrees.append(f'<li id="ref-{r["numero"]}" value="{r["numero"]}"><div>{e(r["origine"])}</div>{acces}</li>')
    if not entrees:
        return ""
    return (
        '<section class="band" id="references"><div class="wrap"><h2>Sources</h2>'
        "<p class=lead>Chaque information renvoie ici par son numéro. Les textes ont été reformulés ; seuls les faits sont repris.</p>"
        f'<ol class="biblio">{"".join(entrees)}</ol></div></section>'
    )


def conditions_reutilisation(doc: dict) -> str:
    rf = doc.get("reutilisation_fiche")
    if not rf:
        return ""
    attributions = "".join(f"<li>{e(x.get('texte'))}{' (modifié)' if x.get('modification') else ''}</li>" for x in rf.get("attributions", []))
    partage = len(rf.get("partage_identique", []))
    sans = "".join(f"<li>{e(x.get('origine'))} : {e(x.get('motif'))}</li>" for x in rf.get("references_sans_reprise", []))
    profil = "commercial" if rf.get("profil", {}).get("usage_commercial") else "non commercial"
    return (
        '<section class="band" id="reutilisation"><div class="wrap cols">'
        f"<div><h2>Conditions de réutilisation</h2><p class=lead>Profil {profil}. {e(rf.get('licence_contenu_original'))}"
        f"{(' ' + str(partage) + ' contenu(s) adapté(s) restent sous partage à l’identique (CC BY-SA).') if partage else ''}</p>"
        f"<ol>{attributions or '<li>Aucune attribution exigée</li>'}</ol></div>"
        f"<div><h2>Références conservées sans reprise</h2><p class=lead>Contenus non repris (droits réservés, licence incompatible ou indéterminée) : la référence reste, une autre source est recherchée.</p><ul>{sans or '<li>Aucune</li>'}</ul></div>"
        "</div></section>"
    )


def sources(doc: dict) -> str:
    ex = doc.get("execution", {})
    lues = "".join(
        f"<li>{lien(s.get('source'), s.get('url'))} <span class=sm>({e(s.get('version'))})</span></li>"
        if isinstance(s, dict) else f"<li>{e(s)}</li>"
        for s in ex.get("sources_consultees", [])
    )
    ko = "".join(
        f"<li>{e(s.get('source'))} <span class=sm>: {e(s.get('motif'))}</span></li>"
        for s in ex.get("indisponibilites", [])
    )
    return (
        '<section class="band" id="sources"><div class="wrap cols">'
        f"<div><h2>Pages et bases ouvertes</h2><ol>{lues or '<li>Aucune</li>'}</ol></div>"
        f"<div><h2>Sources non lues</h2><p class=lead>Déclarées telles quelles : rien n'y est attribué.</p><ul>{ko or '<li>Aucune</li>'}</ul></div>"
        "</div></section>"
    )


def rendre_fiche(d: dict) -> str:
    ident, pres = d["identite"], d["presence"]
    classif = ident.get("classification", {})
    chemin = " › ".join(e(classif[k]) for k in ("classe", "ordre", "famille") if classif.get(k))
    code = pres.get("code_source", {})
    conservation = d["familles"].get("conservation", {}).get("champs", {})
    lr_affs = conservation.get("liste_rouge_nationale", {}).get("affirmations") or [{}]
    lr_court = str(lr_affs[0].get("valeur") or "non renseignée").split(",")[0]
    if lr_affs[0].get("contexte"):
        lr_court += f" · {lr_affs[0]['contexte']}"
    prot = conservation.get("protection_nationale", {}).get("etat", "non_renseigne")

    lignes, total, docs, lacunes, compl = [], 0, 0, 0, 0
    for cle, nom in FAMILLES.items():
        fam = d["familles"].get(cle, {"recherche": "non_recherche", "champs": {}})
        cases = "".join(
            f'<span class="c {e(c.get("etat"))}{" complement" if c.get("niveau") == "complement" else ""}" title="{e(libelle(n))} : {e(ETATS_CHAMP.get(c.get("etat"), c.get("etat")))}"></span>'
            for n, c in fam["champs"].items()
        ) or '<span class="sm">aucun champ</span>'
        for c in fam["champs"].values():
            total += 1
            docs += c.get("etat") in ("documente", "corrobore")
            lacunes += c.get("etat") == "non_renseigne"
            compl += c.get("niveau") == "complement" and c.get("etat") in ("documente", "corrobore")
        lignes.append(
            f'<div class="ligne"><a href="#{e(cle)}">{e(nom)}</a><div class="cases">{cases}</div>'
            f'<span class="rech">{e(ETATS_RECHERCHE.get(fam["recherche"], fam["recherche"]))}</span></div>'
        )

    numeros = {r["origine"]: r["numero"] for r in references(d)}
    familles = []
    for cle, nom in FAMILLES.items():
        fam = d["familles"].get(cle)
        if not fam:
            continue
        just = f'<p class="just">{e(fam["justification"])}</p>' if fam.get("justification") else ""
        piste = f'<p class="piste"><b>Prochaine piste :</b> {e(fam["prochaine_piste"])}</p>' if fam.get("prochaine_piste") else ""
        familles.append(
            f'<article class="fam" id="{e(cle)}"><h3>{e(nom)}</h3>{just}'
            + "".join(champ(n, c, numeros) for n, c in fam["champs"].items())
            + f"{piste}</article>"
        )

    couv = d.get("couverture", {})
    reprise = "".join(f"<li>{e(p)}</li>" for p in couv.get("point_de_reprise", []))
    vern = ", ".join(ident.get("noms_vernaculaires", []))
    ordre = {"paysage": 0, "portrait": 1}
    toutes = sorted(d.get("photos", []), key=lambda p: ordre.get(p.get("orientation"), 2))
    validees = [p for p in toutes if p.get("statut") == "validee"]
    principales = validees or [p for p in toutes if p.get("recommandee")]
    autres = [p for p in toutes if p not in principales and p.get("statut") != "refusee"]
    etiquette = "Photos validées" if validees else "Photos recommandées, à valider"
    photos = "".join(figure_photo(p) for p in principales)
    bloc_photos = (
        f'<section class="band" style="padding-bottom:0"><div class="wrap"><p class="lead">{etiquette}</p><div class="photos">{photos}</div>'
        + (f'<details class="autres"><summary>{len(autres)} autres photos proposées</summary><div class="grille">{"".join(figure_photo(p) for p in autres)}</div></details>' if autres else "")
        + "</div></section>"
    ) if principales else ""
    corps = (
        '<header class="band head"><div class="wrap"><div>'
        f'<h1>{e(ident["nom_retenu"])} <span class="auteur">{e(ident.get("auteur"))}{(", " + e(ident.get("annee"))) if ident.get("annee") else ""}</span></h1>'
        f'<p class="vern">{e(vern)}</p><p class="classif">{chemin}</p></div>'
        '<div class="etiquette">'
        f'<div><span>Présence en métropole</span><b>{e(libelle(pres.get("qualification", "")))}{(" · " + e(libelle(pres["origine"]))) if pres.get("origine") else ""}</b></div>'
        f'<div><span>{e(code.get("referentiel", "TAXREF"))}, colonne {e(code.get("colonne", "FR"))}</span><b>{e(code.get("code"))} · {e(code.get("signification"))}</b></div>'
        f'<div><span>Liste rouge France</span><b>{e(lr_court)}</b></div>'
        f'<div><span>Protection nationale</span><b>{e(ETATS_CHAMP.get(prot, prot))}</b></div>'
        f'<div><span>État de la fiche</span><b>{e(ETATS_ENTREE.get(d["etat"], d["etat"]))} · {e(d["id"])}</b></div>'
        "</div></div></header>"
        + bloc_photos
        + '<section class="band"><div class="wrap">'
        f"<h2>{docs} champs documentés sur {total}" + (f", dont {compl} par des sources de complément" if compl else "") + "</h2>"
        f'<p class="lead">Chaque case est un champ de la fiche. Passe du {e(couv.get("date"))} '
        f'{"terminée" if couv.get("passe_terminee") else "incomplète : les manques sont listés plus bas, comme pistes pour une prochaine extraction"}.</p>'
        f'<div class="chiffres"><div><strong>{docs}</strong><span>champs documentés</span></div>'
        f"<div><strong>{lacunes}</strong><span>champs encore vides</span></div>"
        f'<div><strong>{len(d.get("execution", {}).get("sources_consultees", []))}</strong><span>sources lues</span></div>'
        f'<div><strong>{len(d.get("execution", {}).get("indisponibilites", []))}</strong><span>sources inaccessibles</span></div></div>'
        f'<div class="planche">{"".join(lignes)}</div>'
        '<div class="legende">'
        + "".join(f'<span><i class="c {k}"></i>{v}</span>' for k, v in ETATS_CHAMP.items())
        + '<span><i class="c documente complement"></i>Documenté par un complément (Wikipédia…)</span>'
        + "</div></div></section>"
        f'<section class="band" style="padding-top:0"><div class="wrap familles">{"".join(familles)}</div></section>'
        + (f'<section class="band" style="padding-top:0"><div class="wrap"><h2>Reprise prévue</h2><ul>{reprise}</ul></div></section>' if reprise else "")
        + bibliographie(d)
        + conditions_reutilisation(d)
        + sources(d)
        + pied(d)
    )
    return page(f"{ident['nom_retenu']} · fiche", corps)


def rendre_candidature(d: dict) -> str:
    taxon = d["taxon"]
    decl = "".join(f"<li>{e(x)}</li>" for x in d.get("reexamen", {}).get("declencheurs", []))
    consultees = "".join(f"<li>{e(x)}</li>" for x in d.get("sources_consultees", []))
    corps = (
        '<header class="band head"><div class="wrap"><div>'
        f'<h1>{e(taxon["nom"])} <span class="auteur">{e(taxon.get("auteur"))}</span></h1>'
        '<p class="vern">Candidature : pas de fiche pour l\'instant</p></div>'
        '<div class="etiquette">'
        f'<div><span>Preuve manquante</span><b>{e(libelle(d["preuve_manquante"]))}</b></div>'
        f'<div><span>Identité</span><b>{e(libelle(taxon.get("identite", "non précisée")))}</b></div>'
        f'<div><span>Identifiant</span><b>{e(d["id"])}</b></div>'
        "</div></div></header>"
        f'<section class="band"><div class="wrap cols"><div><h2>Motif</h2><p>{e(d["motif"])}</p></div>'
        f"<div><h2>Réexamen automatique si</h2><ul>{decl}</ul></div></div></section>"
        f'<section class="band" style="padding-top:0"><div class="wrap"><h2>Recherches faites</h2><ul>{consultees}</ul></div></section>'
        + sources(d)
        + pied(d)
    )
    return page(f"{taxon['nom']} · candidature", corps)


def rendre(document: dict) -> str:
    return rendre_candidature(document) if document.get("etat") == "candidate" else rendre_fiche(document)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("json", type=Path)
    parser.add_argument("-o", "--sortie", type=Path)
    args = parser.parse_args(argv)
    document = json.loads(args.json.read_text(encoding="utf-8"))
    sortie = args.sortie or args.json.with_suffix(".html")
    sortie.write_text(rendre(document), encoding="utf-8")
    print(f"✔ {sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


## `skills/fiche/schemas/affirmation.schema.json`

**Rôle :** Schéma d'une affirmation sourcée (preuve, nature, consultation, passage, réutilisation).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/KevinAlmy/expert-faune-france/schemas/affirmation.schema.json",
  "title": "Affirmation sourcée (trace d'une information publiée, cadrage §12.3)",
  "type": "object",
  "required": [
    "valeur",
    "source",
    "origine",
    "date_ou_version",
    "etat",
    "reutilisation",
    "consulte_le"
  ],
  "properties": {
    "valeur": {
      "description": "Valeur, plage ou texte court. Jamais une valeur inventée."
    },
    "unite": {
      "type": "string"
    },
    "territoire": {
      "type": "string",
      "description": "Territoire auquel la valeur s'applique."
    },
    "population": {
      "type": "string"
    },
    "stade_ou_saison": {
      "type": "string"
    },
    "contexte": {
      "type": "string",
      "description": "Par exemple : sauvage, captivité."
    },
    "taille_echantillon": {
      "type": "integer",
      "minimum": 0
    },
    "portee": {
      "enum": [
        "espece",
        "groupe"
      ],
      "default": "espece"
    },
    "source": {
      "type": "string",
      "description": "Document effectivement consulté (titre, portail)."
    },
    "origine": {
      "type": "string",
      "description": "Ouvrage ou jeu d'origine de l'information : l'ouvrage cité par la source consultée, ou la source elle-même si elle est l'origine. Deux copies = une origine."
    },
    "url": {
      "type": "string"
    },
    "date_ou_version": {
      "type": "string",
      "description": "Date de l'étude ou de l'évaluation, ou version du référentiel."
    },
    "etat": {
      "$ref": "etats.schema.json#/$defs/etat_champ"
    },
    "reutilisation": {
      "type": "object",
      "required": [
        "licence"
      ],
      "properties": {
        "licence": {
          "type": "string"
        },
        "contenu_repris": {
          "type": "boolean",
          "description": "Faux : seuls la référence et le lien sont conservés."
        },
        "motif": {
          "type": "string"
        },
        "ressource": {
          "type": "string",
          "description": "Identifiant dans config/ressources.json."
        },
        "jeu_origine": {
          "type": "string",
          "description": "Jeu d'origine compté pour les prélèvements cumulés."
        },
        "type_contenu": {
          "enum": [
            "fait",
            "texte_adapte",
            "image",
            "image_modifiee",
            "son",
            "donnee"
          ],
          "default": "fait"
        },
        "fondement": {
          "type": "string"
        },
        "decision": {
          "enum": [
            "autorise",
            "autorise_sous_conditions",
            "refuse",
            "indetermine"
          ]
        },
        "obligations": {
          "type": "object",
          "properties": {
            "attribution": {
              "type": "boolean"
            },
            "texte_attribution": {
              "type": "string"
            },
            "mention_modification": {
              "type": "boolean"
            },
            "partage_identique": {
              "type": "boolean"
            },
            "lien_licence": {
              "type": [
                "boolean",
                "string"
              ]
            },
            "usage_non_commercial_seulement": {
              "type": "boolean"
            },
            "forme_attribution": {
              "type": [
                "string",
                "null"
              ]
            }
          }
        },
        "usage_commercial": {
          "enum": [
            "autorise",
            "interdit",
            "indetermine"
          ]
        }
      }
    },
    "restriction_diffusion": {
      "type": "string"
    },
    "consulte_le": {
      "type": "string",
      "format": "date"
    },
    "niveau": {
      "enum": [
        "reference",
        "complement"
      ],
      "default": "reference",
      "description": "reference : référentiel, publication, atlas, synthèse spécialisée. complement : encyclopédie collaborative ou vulgarisation, utilisée seulement pour un champ qu'aucune référence ne renseigne."
    },
    "reference_citee": {
      "type": "boolean",
      "default": true,
      "description": "Pour un complément : la page cite-t-elle une référence pour cette valeur ? L'origine est alors l'ouvrage cité."
    },
    "nature_source": {
      "enum": [
        "primaire",
        "synthese",
        "secondaire"
      ],
      "description": "Nature du document consulté : primaire (étude, jeu du producteur), synthese (référentiel, atlas, synthèse spécialisée), secondaire (encyclopédie, vulgarisation qui relaie un autre ouvrage)."
    },
    "ouvrage_consulte": {
      "type": "boolean",
      "description": "L'ouvrage d'origine a-t-il été lu pendant l'extraction ? Faux pour une information lue seulement dans une source secondaire."
    },
    "verification_originale": {
      "enum": [
        "soutenue",
        "partielle",
        "non_soutenue",
        "non_verifiee"
      ],
      "description": "Résultat de la lecture de l'ouvrage d'origine, quand elle a eu lieu."
    },
    "passage": {
      "type": "object",
      "description": "Ce qui soutient réellement l'affirmation dans le document consulté.",
      "properties": {
        "localisation": {
          "type": "string",
          "description": "Section, page, tableau, paragraphe."
        },
        "extrait": {
          "type": "string",
          "maxLength": 300,
          "description": "Court extrait pour contrôle interne, jamais publié."
        },
        "empreinte_document": {
          "type": "string",
          "description": "SHA-256 du texte consulté."
        },
        "revision": {
          "type": "string",
          "description": "Révision ou version du document consulté."
        }
      }
    },
    "limites": {
      "type": "string"
    },
    "methode": {
      "type": "string",
      "description": "Méthode de l'étude (effectif, protocole), si connue."
    },
    "taxon": {
      "type": "string",
      "description": "Taxon auquel la valeur s'applique s'il diffère de l'espèce (sous-espèce, population)."
    },
    "periode": {
      "type": "string"
    },
    "plus_competente": {
      "type": "boolean"
    },
    "licence": {
      "type": "string",
      "description": "Ancien emplacement de la licence (fiches 0.1) ; utiliser reutilisation.licence."
    },
    "droits": {
      "type": "string"
    }
  },
  "additionalProperties": false
}
```


## `skills/fiche/schemas/fiche.schema.json`

**Rôle :** Schéma d'une fiche (familles, champs, photos, reutilisation_fiche).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/KevinAlmy/expert-faune-france/schemas/fiche.schema.json",
  "title": "Fiche espèce (cadrage §6, §7, §12)",
  "type": "object",
  "required": [
    "id",
    "etat",
    "identite",
    "presence",
    "admission",
    "familles",
    "couverture",
    "execution"
  ],
  "properties": {
    "id": {
      "type": "string",
      "pattern": "^EFF-[0-9A-Za-z-]+$",
      "description": "Identifiant déduit de l'espèce, sans compteur : EFF-TAXREF-<CD_REF>, sinon EFF-COL-<id>, sinon EFF-NOM-<nom>."
    },
    "etat": {
      "$ref": "etats.schema.json#/$defs/etat_entree"
    },
    "identite": {
      "type": "object",
      "required": [
        "nom_retenu",
        "preuves"
      ],
      "properties": {
        "nom_retenu": {
          "type": "string"
        },
        "auteur": {
          "type": "string"
        },
        "annee": {
          "type": "integer"
        },
        "rang": {
          "type": "string"
        },
        "classification": {
          "type": "object"
        },
        "noms_vernaculaires": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "synonymes": {
          "type": "array",
          "items": {
            "type": "object",
            "required": [
              "nom",
              "source"
            ],
            "properties": {
              "nom": {
                "type": "string"
              },
              "auteur": {
                "type": "string"
              },
              "source": {
                "type": "string"
              }
            }
          }
        },
        "identifiants_externes": {
          "type": "object",
          "properties": {
            "taxref": {
              "type": "object",
              "required": [
                "cd_ref",
                "version"
              ],
              "properties": {
                "cd_nom": {
                  "type": "string"
                },
                "cd_ref": {
                  "type": "string"
                },
                "version": {
                  "type": "string"
                }
              }
            },
            "catalogue_of_life": {
              "type": "object"
            },
            "gbif": {
              "type": "object"
            }
          }
        },
        "preuves": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "affirmation.schema.json"
          }
        }
      }
    },
    "presence": {
      "type": "object",
      "required": [
        "qualification",
        "preuves"
      ],
      "properties": {
        "territoire": {
          "const": "France métropolitaine, Corse comprise"
        },
        "qualification": {
          "$ref": "etats.schema.json#/$defs/qualification_presence"
        },
        "origine": {
          "$ref": "etats.schema.json#/$defs/origine_presence"
        },
        "envahissant": {
          "type": "boolean"
        },
        "code_source": {
          "type": "object",
          "properties": {
            "referentiel": {
              "type": "string"
            },
            "colonne": {
              "type": "string"
            },
            "code": {
              "type": "string"
            },
            "signification": {
              "type": "string"
            }
          }
        },
        "preuves": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "affirmation.schema.json"
          }
        }
      }
    },
    "admission": {
      "type": "object",
      "required": [
        "voie",
        "motif",
        "date"
      ],
      "properties": {
        "voie": {
          "enum": [
            "taxref",
            "hors_taxref",
            "scission"
          ]
        },
        "motif": {
          "type": "string"
        },
        "date": {
          "type": "string",
          "format": "date"
        },
        "rapprochement_taxref_prevu": {
          "type": "boolean"
        }
      }
    },
    "familles": {
      "description": "Les 13 familles du §12.2. Chaque famille porte son état de recherche et ses champs.",
      "type": "object",
      "required": [
        "reconnaissance",
        "repartition",
        "habitats",
        "alimentation",
        "reproduction",
        "developpement",
        "comportements",
        "activite",
        "interactions",
        "conservation",
        "observation_respectueuse"
      ],
      "additionalProperties": {
        "$ref": "#/$defs/famille"
      }
    },
    "couverture": {
      "$ref": "#/$defs/couverture"
    },
    "historique": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "date",
          "decision",
          "motif"
        ],
        "properties": {
          "date": {
            "type": "string"
          },
          "decision": {
            "type": "string"
          },
          "motif": {
            "type": "string"
          },
          "sources": {
            "type": "array"
          }
        }
      }
    },
    "execution": {
      "$ref": "rapport-execution.schema.json"
    },
    "photos": {
      "description": "Photos proposées par le skill (jusqu'à 3 par orientation, une recommandée par orientation). Le choix final et la validation appartiennent à l'utilisateur.",
      "type": "array",
      "items": {
        "$ref": "#/$defs/photo"
      }
    },
    "reutilisation_fiche": {
      "type": "object",
      "description": "Obligations de réutilisation de l'ensemble de la fiche, à reporter dans tout export.",
      "properties": {
        "profil": {
          "type": "object"
        },
        "attributions": {
          "type": "array",
          "items": {
            "type": "object",
            "required": [
              "contenu",
              "texte"
            ],
            "properties": {
              "contenu": {
                "type": "string"
              },
              "texte": {
                "type": "string"
              },
              "licence": {
                "type": [
                  "string",
                  "null"
                ]
              },
              "lien_licence": {
                "type": [
                  "string",
                  "null"
                ]
              },
              "modification": {
                "type": "boolean"
              }
            }
          }
        },
        "partage_identique": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "non_commercial": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "references_sans_reprise": {
          "type": "array",
          "items": {
            "type": "object"
          }
        },
        "alertes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "licence_contenu_original": {
          "type": "string"
        }
      }
    }
  },
  "$defs": {
    "famille": {
      "type": "object",
      "required": [
        "recherche",
        "champs"
      ],
      "properties": {
        "recherche": {
          "$ref": "etats.schema.json#/$defs/etat_recherche"
        },
        "justification": {
          "type": "string",
          "description": "Obligatoire si non applicable, partielle ou sans résultat."
        },
        "champs": {
          "type": "object",
          "additionalProperties": {
            "type": "object",
            "required": [
              "etat"
            ],
            "properties": {
              "etat": {
                "$ref": "etats.schema.json#/$defs/etat_champ"
              },
              "valeur_synthese": {},
              "affirmations": {
                "type": "array",
                "items": {
                  "$ref": "affirmation.schema.json"
                }
              },
              "niveau": {
                "enum": [
                  "reference",
                  "complement"
                ]
              },
              "nature_preuve": {
                "enum": [
                  "primaire",
                  "synthese",
                  "secondaire"
                ]
              },
              "limites": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "divergences": {
                "type": "array",
                "items": {
                  "type": "object"
                }
              },
              "historique_valeurs": {
                "type": "array",
                "items": {
                  "type": "object",
                  "required": [
                    "ancienne",
                    "nouvelle",
                    "motif"
                  ],
                  "properties": {
                    "ancienne": {},
                    "nouvelle": {},
                    "preuves": {
                      "type": "array"
                    },
                    "motif": {
                      "type": "string"
                    },
                    "date": {
                      "type": "string"
                    }
                  }
                }
              },
              "recherches_complementaires": {
                "type": "array",
                "description": "Recherches ciblées menées pour un champ documenté seulement par des sources secondaires.",
                "items": {
                  "type": "object"
                }
              },
              "references_sans_reprise": {
                "type": "array",
                "items": {
                  "type": "object"
                }
              },
              "ecartes": {
                "type": "array",
                "items": {
                  "type": "object"
                }
              }
            }
          }
        },
        "prochaine_piste": {
          "type": "string"
        }
      }
    },
    "couverture": {
      "type": "object",
      "required": [
        "date",
        "familles"
      ],
      "properties": {
        "date": {
          "type": "string",
          "format": "date"
        },
        "passe_terminee": {
          "type": "boolean"
        },
        "point_de_reprise": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "familles": {
          "type": "object",
          "additionalProperties": {
            "type": "object",
            "properties": {
              "documentes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "lacunes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        }
      }
    },
    "photo": {
      "type": "object",
      "required": [
        "orientation",
        "statut",
        "recommandee",
        "source",
        "url_page",
        "url_image",
        "licence",
        "licence_libelle",
        "credit",
        "verification",
        "consulte_le"
      ],
      "properties": {
        "source": {
          "type": "string"
        },
        "url_page": {
          "type": "string"
        },
        "url_image": {
          "type": "string"
        },
        "titre": {
          "type": "string"
        },
        "auteur": {
          "type": [
            "string",
            "null"
          ]
        },
        "licence": {
          "enum": [
            "cc0",
            "pd",
            "cc-by",
            "cc-by-sa",
            "cc-by-nc",
            "cc-by-nc-sa"
          ]
        },
        "licence_libelle": {
          "type": "string"
        },
        "licence_url": {
          "type": [
            "string",
            "null"
          ]
        },
        "largeur": {
          "type": [
            "integer",
            "null"
          ]
        },
        "hauteur": {
          "type": [
            "integer",
            "null"
          ]
        },
        "qualite": {
          "type": "string"
        },
        "credit": {
          "type": "string",
          "description": "Texte de crédit à afficher avec la photo (exigé par la licence)."
        },
        "verification": {
          "type": "string",
          "description": "Comment le rattachement à l'espèce est garanti."
        },
        "controle_visuel": {
          "type": "string",
          "description": "Ce que montre la photo, vérifié en la regardant."
        },
        "recadrage": {
          "type": "object",
          "description": "Zone à découper (fractions 0-1 de la largeur et de la hauteur) quand le rôle n'est pas l'orientation d'origine.",
          "required": [
            "x",
            "y",
            "largeur",
            "hauteur"
          ],
          "properties": {
            "x": {
              "type": "number"
            },
            "y": {
              "type": "number"
            },
            "largeur": {
              "type": "number"
            },
            "hauteur": {
              "type": "number"
            }
          }
        },
        "restriction": {
          "type": "string"
        },
        "consulte_le": {
          "type": "string",
          "format": "date"
        },
        "orientation_origine": {
          "enum": [
            "paysage",
            "portrait",
            "carre",
            "inconnue"
          ]
        },
        "statut": {
          "enum": [
            "proposee",
            "validee",
            "refusee"
          ],
          "description": "Le skill écrit toujours « proposee » ; l'utilisateur valide ou refuse dans son outil."
        },
        "recommandee": {
          "type": "boolean",
          "description": "Une seule photo recommandée par orientation."
        },
        "motif_recommandation": {
          "type": "string"
        },
        "validation": {
          "type": "object",
          "description": "Rempli par l'utilisateur, jamais par le skill.",
          "properties": {
            "par": {
              "type": "string"
            },
            "le": {
              "type": "string"
            },
            "commentaire": {
              "type": "string"
            }
          }
        },
        "orientation": {
          "enum": [
            "paysage",
            "portrait"
          ]
        }
      }
    }
  }
}
```


## `skills/fiche/schemas/candidature.schema.json`

**Rôle :** Schéma d'une candidature.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/KevinAlmy/expert-faune-france/schemas/candidature.schema.json",
  "title": "Candidature : espèce non encore admise (cadrage §7.2)",
  "type": "object",
  "required": ["id", "etat", "taxon", "motif", "preuve_manquante", "sources_consultees", "reexamen", "execution"],
  "properties": {
    "id": { "type": "string", "pattern": "^EFF-[0-9A-Za-z-]+$" },
    "etat": { "const": "candidate" },
    "taxon": {
      "type": "object",
      "required": ["nom"],
      "properties": {
        "nom": { "type": "string" },
        "auteur": { "type": "string" },
        "identifiants_externes": { "type": "object" },
        "identite": { "enum": ["etablie", "ambigue", "non_etablie"] }
      }
    },
    "motif": { "type": "string" },
    "preuve_manquante": { "enum": ["identite", "presence_sauvage_metropole", "code_non_documente", "attribution"] },
    "hypotheses": { "type": "array", "items": { "type": "object" } },
    "sources_consultees": { "type": "array", "items": { "type": "string" } },
    "reexamen": {
      "type": "object",
      "required": ["declencheurs"],
      "properties": { "declencheurs": { "type": "array", "items": { "type": "string" } } }
    },
    "execution": { "$ref": "rapport-execution.schema.json" }
  }
}
```


## `skills/fiche/schemas/etats.schema.json`

**Rôle :** États des champs, des recherches et des entrées.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/KevinAlmy/expert-faune-france/schemas/etats.schema.json",
  "title": "États possibles (cadrage §12.4)",
  "$defs": {
    "etat_champ": {
      "description": "Fiabilité d'un champ.",
      "enum": ["documente", "corrobore", "incertain", "contradictoire", "non_renseigne"]
    },
    "etat_recherche": {
      "description": "État de recherche d'un thème ou d'un champ, distinct de sa fiabilité.",
      "enum": ["non_recherche", "recherche_effectuee", "recherche_partielle", "recherche_sans_resultat", "acces_indisponible", "non_applicable"]
    },
    "etat_entree": {
      "enum": ["candidate", "fiche_minimale", "fiche_partielle", "fiche_documentee", "concept_historique", "renvoi"]
    },
    "qualification_presence": {
      "enum": ["etablie", "occasionnelle", "historique"]
    },
    "origine_presence": {
      "enum": ["indigene", "introduite", "indeterminee"]
    }
  }
}
```


## `skills/fiche/schemas/rapport-execution.schema.json`

**Rôle :** Rapport d'exécution : sources, indisponibilités, contrôles, prélèvements, profil.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/KevinAlmy/expert-faune-france/schemas/rapport-execution.schema.json",
  "title": "Rapport d'exécution : ce qui a réellement été consulté (cadrage §12.4, §14.1)",
  "type": "object",
  "required": [
    "date",
    "version_skill",
    "sources_consultees",
    "indisponibilites"
  ],
  "properties": {
    "date": {
      "type": "string",
      "format": "date"
    },
    "version_skill": {
      "type": "string"
    },
    "requete": {
      "type": "string"
    },
    "sources_consultees": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "source"
        ],
        "properties": {
          "source": {
            "type": "string"
          },
          "version": {
            "type": "string"
          },
          "url": {
            "type": "string"
          }
        }
      }
    },
    "indisponibilites": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "source",
          "motif"
        ],
        "properties": {
          "source": {
            "type": "string"
          },
          "motif": {
            "type": "string"
          }
        }
      }
    },
    "criteres": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "description": "Critères libres donnés par l'utilisateur et appliqués."
    },
    "fiche_fournie": {
      "type": "string",
      "description": "Fiche existante fournie par l'utilisateur pour vérification ou enrichissement."
    },
    "controles": {
      "type": "array",
      "description": "Contrôles réellement exécutés, ou déclarés non exécutés avec leur motif.",
      "items": {
        "type": "object",
        "required": [
          "controle",
          "statut"
        ],
        "properties": {
          "controle": {
            "type": "string"
          },
          "statut": {
            "enum": [
              "execute",
              "non_execute"
            ]
          },
          "script": {
            "type": "string"
          },
          "version_script": {
            "type": "string",
            "description": "SHA-256 (12 premiers caractères) du script exécuté."
          },
          "parametres": {
            "type": "object"
          },
          "fichiers_examines": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "document": {
            "type": "object",
            "properties": {
              "url": {
                "type": "string"
              },
              "empreinte": {
                "type": "string"
              },
              "taille": {
                "type": "integer"
              },
              "revision": {
                "type": "string"
              }
            }
          },
          "resultat": {
            "type": "object"
          },
          "motif": {
            "type": "string"
          },
          "date": {
            "type": "string"
          }
        }
      }
    },
    "prelevements": {
      "type": "object",
      "description": "Prélèvements de cette fiche par jeu d'origine (à cumuler par l'outil de l'utilisateur).",
      "additionalProperties": {
        "type": "object"
      }
    },
    "profil": {
      "type": "object",
      "description": "Profil d'usage appliqué (usage commercial, seuils)."
    }
  }
}
```


## `tests/test_decisions.py`

**Rôle :** Exécute chaque cas de tests/cas (dossier de preuves → décision attendue).

```python
"""Chaque cas de tests/cas/ : le dossier de preuves donne le résultat attendu.

Le résultat attendu est comparé comme un sous-ensemble : chaque clé attendue
doit exister avec la même valeur ; les listes sont comparées élément par élément.
"""

import json
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from decider import decider  # noqa: E402

CAS = sorted((RACINE / "tests" / "cas").glob("*.json"))


def contient(obtenu, attendu, chemin="racine"):
    if isinstance(attendu, dict):
        assert isinstance(obtenu, dict), f"{chemin} : objet attendu, obtenu {obtenu!r}"
        for cle, valeur in attendu.items():
            assert cle in obtenu, f"{chemin}.{cle} absent de {list(obtenu)}"
            contient(obtenu[cle], valeur, f"{chemin}.{cle}")
    elif isinstance(attendu, list):
        assert isinstance(obtenu, list) and len(obtenu) == len(attendu), f"{chemin} : {obtenu!r} au lieu de {attendu!r}"
        for i, (o, a) in enumerate(zip(obtenu, attendu)):
            contient(o, a, f"{chemin}[{i}]")
    else:
        assert obtenu == attendu, f"{chemin} : {obtenu!r} au lieu de {attendu!r}"


@pytest.mark.parametrize("fichier", CAS, ids=[c.stem for c in CAS])
def test_cas(fichier):
    cas = json.loads(fichier.read_text(encoding="utf-8"))
    contient(decider(cas["dossier"]), cas["attendu"])


def test_aucune_decision_n_attend_un_humain():
    """Toute sortie est une décision ; aucun état « en attente de validation »."""
    interdit = {"validation_humaine", "en_attente_validation", "revue_manuelle"}
    for fichier in CAS:
        sortie = json.dumps(decider(json.loads(fichier.read_text(encoding="utf-8"))["dossier"]))
        assert not any(mot in sortie for mot in interdit), fichier.name


def test_scission_un_seul_taxon_admis_et_aucune_duplication():
    cas = json.loads((RACINE / "tests/cas/12-scission-presence-partielle.json").read_text(encoding="utf-8"))
    sortie = decider(cas["dossier"])["admission"]
    fiches = [r["taxon"] for r in sortie["resultants"] if r["decision"] == "creer_fiche"]
    assert fiches == ["A1"]
    attributions = [d["attribution"] for d in sortie["donnees_historiques"]]
    assert attributions == ["EFF-A", "EFF-A"], "observations ni dupliquées ni réaffectées"
```


## `tests/test_coherence.py`

**Rôle :** Tests des contrôles vérifiables, des obligations d'export, du cumul et de l'attribution des ressources.

```python
"""Contrôles vérifiables et obligations d'export (valider.coherence, obligations.appliquer)."""

import copy
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from obligations import appliquer, cumuler  # noqa: E402
from reformulation import empreinte, enregistrer, examiner  # noqa: E402
from valider import coherence  # noqa: E402

URL = "https://fr.wikipedia.org/w/index.php?title=X&action=raw"
SOURCE = "La femelle pond de 700 à 4500 œufs en amas gélatineux, déposés sur le fond."


def fiche():
    return {
        "familles": {"reproduction": {"champs": {"ponte": {"affirmations": [
            {"valeur": "700 à 4 500 œufs par ponte", "source": "Wikipédia FR", "url": URL, "origine": "Guide A 2010",
             "nature_source": "secondaire", "niveau": "complement", "reutilisation": {"licence": "CC BY-SA 4.0", "type_contenu": "texte_adapte"}},
            {"valeur": "avril", "source": "GBIF", "url": "https://api.gbif.org/v1/occurrence/1", "origine": "Jeu X",
             "reutilisation": {"licence": "CC BY 4.0", "type_contenu": "donnee"}},
        ]}}}},
        "photos": [{"credit": "Photo : A, CC BY 4.0, via Commons", "licence": "cc-by", "licence_libelle": "CC BY 4.0",
                    "licence_url": "https://creativecommons.org/licenses/by/4.0/", "statut": "proposee"}],
        "execution": {},
    }


def controle_reel(doc):
    enregistrer(doc, Path("fiche.json"), Path("page.txt"), SOURCE, URL, examiner(doc, SOURCE, URL))


def test_fiche_complete_et_coherente():
    doc = fiche()
    controle_reel(doc)
    appliquer(doc, {"usage_commercial": True})
    assert coherence(doc) == []
    trace = doc["execution"]["controles"][0]
    assert trace["document"]["empreinte"] == empreinte(SOURCE) and trace["version_script"]


def test_controle_annonce_mais_non_execute():
    doc = fiche()
    appliquer(doc)
    doc["execution"]["controles"] = [{"controle": "similarite_textuelle", "statut": "execute", "resultat": {"reprises": 0},
                                      "document": {"url": URL}}]
    erreurs = coherence(doc)
    assert any("sans trace" in e for e in erreurs)


def test_document_secondaire_sans_controle():
    doc = fiche()
    appliquer(doc)
    assert any("aucun contrôle de similarité" in e for e in coherence(doc))
    doc["execution"]["controles"] = [{"controle": "similarite_textuelle", "statut": "non_execute", "document": {"url": URL},
                                      "motif": "page devenue inaccessible"}]
    assert not any("contrôle de similarité" in e for e in coherence(doc))


def test_attribution_absente_de_l_export():
    doc = fiche()
    controle_reel(doc)
    appliquer(doc)
    casse = copy.deepcopy(doc)
    casse["reutilisation_fiche"]["attributions"] = [x for x in casse["reutilisation_fiche"]["attributions"] if "ponte/affirmations[0]" not in x["contenu"]]
    assert any("attribution exigée absente" in e for e in coherence(casse))
    sans_credit = copy.deepcopy(doc)
    sans_credit["photos"][0]["credit"] = ""
    sans_credit["reutilisation_fiche"]["attributions"] = [x for x in sans_credit["reutilisation_fiche"]["attributions"] if x["contenu"] != "/photos[0]"]
    assert any("crédit absent" in e for e in coherence(sans_credit))


def test_texte_adapte_wikipedia_porte_partage_identique_et_modification():
    doc = fiche()
    appliquer(doc, {"usage_commercial": True})
    ob = doc["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["reutilisation"]["obligations"]
    assert ob["attribution"] and ob["mention_modification"] and ob["partage_identique"]
    assert any("ponte/affirmations[0]" in c for c in doc["reutilisation_fiche"]["partage_identique"])


def test_profil_commercial_sans_contenu_nc():
    doc = fiche()
    doc["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][1]["reutilisation"]["licence"] = "CC BY-NC 4.0"
    controle_reel(doc)
    appliquer(doc, {"usage_commercial": True})
    assert doc["reutilisation_fiche"]["non_commercial"] == []
    assert any(r["origine"] == "Jeu X" for r in doc["reutilisation_fiche"]["references_sans_reprise"])
    assert coherence(doc) == []


def test_cumul_des_prelevements_par_jeu(tmp_path):
    for i in range(3):
        doc = fiche()
        appliquer(doc)
        (tmp_path / f"f{i}.json").write_text(json.dumps(doc), encoding="utf-8")
    cumul = cumuler(tmp_path)
    assert cumul["wikipedia:fr"]["fiches"] == 3


def test_page_wikipedia_jamais_prise_pour_une_publication():
    from decider import ressource_pour
    a = {"source": "Wikipédia en français, article « Grenouille rousse »", "url": "https://fr.wikipedia.org/wiki/Grenouille_rousse",
         "origine": "Duguet & Melki 2003", "niveau": "complement"}
    assert ressource_pour(a)["id"] == "wikipedia"
    b = {"source": "Bulletin de la Société herpétologique de France n° 188, article", "url": "https://lashf.org/ressources/x",
         "origine": "Gippner et al. 2026"}
    assert ressource_pour(b)["id"] == "literature"
```


## `tests/test_reformulation.py`

**Rôle :** Tests du détecteur de similarité et de la bibliographie.

```python
"""Reformulation obligatoire : une reprise de texte est détectée, une vraie réécriture passe."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from reformulation import controler  # noqa: E402
from rendre import references  # noqa: E402

SOURCE = "La femelle pond de 700 à 4500 œufs en amas gélatineux, déposés sur le fond ou flottant à la surface d'eaux peu profondes."
URL = "https://fr.wikipedia.org/wiki/Exemple"


def fiche(valeur, url=URL):
    return {"familles": {"reproduction": {"champs": {"ponte": {"affirmations": [
        {"valeur": valeur, "source": "Wikipédia", "url": url, "origine": "Ouvrage A"}]}}}}}


def test_copie_detectee_meme_sans_accents_ni_majuscules():
    echecs = controler(fiche("Elle pond de 700 a 4500 OEUFS en amas gelatineux, deposes sur le fond"), SOURCE, URL)
    assert len(echecs) == 1 and "amas gelatineux" in echecs[0]["reprise"]


def test_reformulation_acceptee():
    assert controler(fiche("Ponte de 700 à 4 500 œufs réunis en une masse de gelée"), SOURCE, URL) == []


def test_seules_les_affirmations_de_la_page_sont_controlees():
    assert controler(fiche(SOURCE, url="https://autre.example"), SOURCE, URL) == []


def test_bibliographie_une_entree_par_origine():
    doc = fiche("x")
    doc["familles"]["reproduction"]["champs"]["autre"] = {"affirmations": [
        {"valeur": "y", "source": "Wikipédia EN", "url": "https://en.wikipedia.org/wiki/E", "origine": "Ouvrage A"},
        {"valeur": "z", "source": "GBIF", "url": "https://api.gbif.org", "origine": "GBIF"}]}
    refs = references(doc)
    assert [r["origine"] for r in refs] == ["Ouvrage A", "GBIF"]
    assert len(refs[0]["acces"]) == 2 and refs[1]["numero"] == 2
```


## `tests/test_photos.py`

**Rôle :** Tests des licences, crédits, orientations et auteurs des photos.

```python
"""Photos : lecture des licences, crédit, orientation, dimensions (sans réseau)."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from photos import credit, dimensions_jpeg, licence_depuis_wikitexte, normaliser_licence, orientation, url_miniature_commons  # noqa: E402

WIKITEXTE = """== {{int:filedesc}} ==
{{Information
| Description = Grenouille
| Author      = [https://www.flickr.com/people/x Frank Vassen] from Brussels
}}
=={{int:license-header}}==
{{self|cc-by-sa-4.0|GFDL}}
"""


def test_licences_normalisees():
    assert normaliser_licence("CC BY-SA 4.0") == ("cc-by-sa", "4.0")
    assert normaliser_licence("cc-by-2.0") == ("cc-by", "2.0")
    assert normaliser_licence("CC0") == ("cc0", "1.0")
    assert normaliser_licence("Public domain") == ("pd", "")
    assert normaliser_licence("cc-by-nc-nd") == ("cc-by-nc-nd", "")
    assert normaliser_licence("GFDL") == ("gfdl", "")
    assert normaliser_licence("") == ("inconnue", "")


def test_licence_et_auteur_lus_dans_le_texte_source_commons():
    (code, version), auteur = licence_depuis_wikitexte(WIKITEXTE)
    assert (code, version) == ("cc-by-sa", "4.0"), "double licence : la plus permissive réutilisable"
    assert auteur.startswith("Frank Vassen")


def test_credit_complet():
    libelle, url, texte = credit({"licence": "cc-by-sa", "version": "4.0", "auteur": "A. Martin", "source": "Wikimedia Commons"})
    assert libelle == "CC BY-SA 4.0" and url == "https://creativecommons.org/licenses/by-sa/4.0/"
    assert texte == "Photo : A. Martin, CC BY-SA 4.0, via Wikimedia Commons"


def test_orientation():
    assert orientation({"largeur": 3000, "hauteur": 2000}) == "paysage"
    assert orientation({"largeur": 1365, "hauteur": 2048}) == "portrait"
    assert orientation({"largeur": 2000, "hauteur": 1900}) == "carre"
    assert orientation({}) == "inconnue"


def test_dimensions_lues_dans_l_entete_jpeg():
    sof = b"\xff\xd8" + b"\xff\xe0\x00\x04\x00\x00" + b"\xff\xc0\x00\x11\x08" + (720).to_bytes(2, "big") + (1280).to_bytes(2, "big") + b"\x03" + b"\x00" * 9
    assert dimensions_jpeg(sof) == (1280, 720)


def test_adresse_miniature_commons():
    url = url_miniature_commons("Common frog.jpg")
    assert url.startswith("https://upload.wikimedia.org/wikipedia/commons/thumb/")
    assert url.endswith("/1280px-Common_frog.jpg")


def test_auteurs_nettoyes():
    from photos import auteur_inaturalist, nettoyer_auteur
    assert nettoyer_auteur("'''Dark'''one") == "Darkone"
    assert nettoyer_auteur("No machine-readable author provided. Esv assumed (based on copyright claims).") == "Esv"
    assert auteur_inaturalist({"attribution": "no rights reserved"}, {"user": {"login": "jdupont", "name": ""}}) == "jdupont"
    assert auteur_inaturalist({"attribution": "(c) Marie Curie, some rights reserved (CC BY)"}, {}) == "Marie Curie"
```


## `tests/test_schemas.py`

**Rôle :** Validation des exemples contre les schémas.

```python
"""Les exemples respectent les schémas ; un document incomplet est rejeté."""

import copy
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from valider import erreurs  # noqa: E402

EXEMPLES = RACINE / "tests" / "exemples"


def charger(nom):
    return json.loads((EXEMPLES / nom).read_text(encoding="utf-8"))


def test_fiche_minimale_valide():
    assert erreurs(charger("fiche-minimale.json")) == []


def test_candidature_valide():
    assert erreurs(charger("candidature.json")) == []


def test_fiche_sans_preuve_de_presence_rejetee():
    fiche = copy.deepcopy(charger("fiche-minimale.json"))
    fiche["presence"]["preuves"] = []
    assert erreurs(fiche)


def test_fiche_sans_famille_rejetee():
    fiche = copy.deepcopy(charger("fiche-minimale.json"))
    del fiche["familles"]["reproduction"]
    assert erreurs(fiche)


def test_etat_inconnu_rejete():
    fiche = copy.deepcopy(charger("fiche-minimale.json"))
    fiche["familles"]["habitats"]["recherche"] = "a_valider_par_un_humain"
    assert erreurs(fiche)


def test_affirmation_sans_origine_rejetee():
    fiche = copy.deepcopy(charger("fiche-minimale.json"))
    del fiche["identite"]["preuves"][0]["origine"]
    assert erreurs(fiche)
```


## `tests/test_rendre.py`

**Rôle :** Rendu HTML : échappement et liens.

```python
"""La page HTML montre la fiche sans rien exécuter de ce que contiennent les sources."""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from rendre import rendre  # noqa: E402

EXEMPLES = RACINE / "tests" / "exemples"


def test_fiche_et_candidature_se_rendent():
    for nom in ("fiche-minimale.json", "candidature.json"):
        html = rendre(json.loads((EXEMPLES / nom).read_text(encoding="utf-8")))
        assert html.startswith("<!doctype html>") and "</body></html>" in html


def test_valeur_venue_d_une_source_est_echappee():
    fiche = json.loads((EXEMPLES / "fiche-minimale.json").read_text(encoding="utf-8"))
    fiche["identite"]["nom_retenu"] = "<script>alert(1)</script>"
    html = rendre(fiche)
    assert "<script>alert" not in html and "&lt;script&gt;" in html


def test_lien_non_web_n_est_pas_un_lien():
    fiche = json.loads((EXEMPLES / "fiche-minimale.json").read_text(encoding="utf-8"))
    fiche["execution"]["sources_consultees"] = [{"source": "x", "url": "javascript:alert(1)"}]
    assert 'href="javascript' not in rendre(fiche)
```


## `tests/outils/mesurer.py`

**Rôle :** Mesures séparées : couverture, provenance, erreurs détectées, incertitudes, réutilisabilité.

```python
#!/usr/bin/env python3
"""Mesures séparées sur un ensemble de fiches : couverture, provenance, erreurs détectées,
incertitudes, réutilisabilité.

Usage : python3 tests/outils/mesurer.py <dossier ou fichiers .json> [--json]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))
from decider import decider_reutilisation, nature_source, ressource_pour  # noqa: E402
from reformulation import affirmations  # noqa: E402


def fiches(chemins: list[str]) -> list[tuple[str, dict]]:
    resultat = []
    for c in chemins:
        p = Path(c)
        for f in sorted(p.glob("*.json")) if p.is_dir() else [p]:
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("etat", "").startswith("fiche"):
                resultat.append((f.stem, d))
    return resultat


def mesurer(doc: dict) -> dict:
    couverture = Counter()
    for fam in doc["familles"].values():
        for c in fam["champs"].values():
            etat = c.get("etat")
            affs = c.get("affirmations") or []
            if etat in ("documente", "corrobore"):
                secondaire = affs and all(nature_source(a) == "secondaire" for a in affs)
                couverture[f"{etat}_{'secondaire' if secondaire else 'reference'}"] += 1
            else:
                couverture[etat] += 1
    provenance, natures, decisions = Counter(), Counter(), Counter()
    limites = 0
    profil = (doc.get("reutilisation_fiche") or {}).get("profil") or {"usage_commercial": True}
    for _, a in affirmations(doc):
        r = ressource_pour(a)
        provenance[r["id"] if r else "autre"] += 1
        natures[nature_source(a)] += 1
        decisions[(a.get("reutilisation") or {}).get("decision") or decider_reutilisation(a, profil)["decision"]] += 1
        if nature_source(a) == "secondaire" and a.get("origine") != a.get("source") and not a.get("ouvrage_consulte", False):
            limites += 1
    controles = (doc.get("execution") or {}).get("controles", [])
    reprises = sum((c.get("resultat") or {}).get("reprises", 0) for c in controles if c.get("statut") == "execute")
    rf = doc.get("reutilisation_fiche") or {}
    return {
        "champs": sum(couverture.values()),
        "couverture": dict(couverture),
        "provenance": dict(provenance),
        "natures": dict(natures),
        "erreurs_detectees": {
            "reprises_textuelles_au_dernier_controle": reprises,
            "references_non_soutenues": sum(1 for _, a in affirmations(doc) if a.get("verification_originale") == "non_soutenue"),
            "divergences_conservees": sum(len(c.get("divergences", [])) for f in doc["familles"].values() for c in f["champs"].values()),
        },
        "incertitudes": {
            "champs_incertains": couverture.get("incertain", 0),
            "champs_contradictoires": couverture.get("contradictoire", 0),
            "affirmations_ouvrage_cite_non_consulte": limites,
        },
        "reutilisabilite": {
            "decisions": dict(decisions),
            "attributions": len(rf.get("attributions", [])),
            "partage_identique": len(rf.get("partage_identique", [])),
            "non_commercial": len(rf.get("non_commercial", [])),
            "references_sans_reprise": len(rf.get("references_sans_reprise", [])),
        },
        "controles": Counter(c.get("statut") for c in controles),
    }


def agreger(mesures: list[dict]) -> dict:
    total = {"champs": 0}
    for m in mesures:
        total["champs"] += m["champs"]
        for cle in ("couverture", "provenance", "natures"):
            for k, v in m[cle].items():
                total.setdefault(cle, Counter())[k] += v
        for cle in ("erreurs_detectees", "incertitudes"):
            for k, v in m[cle].items():
                total.setdefault(cle, Counter())[k] += v
        for k, v in m["reutilisabilite"]["decisions"].items():
            total.setdefault("decisions", Counter())[k] += v
        for k in ("attributions", "partage_identique", "non_commercial", "references_sans_reprise"):
            total.setdefault("reutilisabilite", Counter())[k] += m["reutilisabilite"][k]
        for k, v in m["controles"].items():
            total.setdefault("controles", Counter())[str(k)] += v
    return {k: dict(v) if isinstance(v, Counter) else v for k, v in total.items()}


def main(argv: list[str]) -> int:
    sortie_json = "--json" in argv
    chemins = [a for a in argv if a != "--json"]
    liste = fiches(chemins)
    par_fiche = {nom: mesurer(d) for nom, d in liste}
    resultat = {"fiches": {k: {**v, "controles": dict(v["controles"])} for k, v in par_fiche.items()},
                "total": agreger(list(par_fiche.values()))}
    if sortie_json:
        json.dump(resultat, sys.stdout, ensure_ascii=False, indent=1, default=dict)
    else:
        print(json.dumps(resultat["total"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```


## `tests/outils/echantillon.py`

**Rôle :** Échantillon reproductible d'affirmations confrontées aux passages des documents consultés.

```python
#!/usr/bin/env python3
"""Échantillon reproductible d'affirmations, confrontées aux passages des documents consultés.

Usage :
  python3 tests/outils/echantillon.py tirer <dossier de fiches> --par-fiche 3 --graine 20261128 --textes <cache> > echantillon.json
  python3 tests/outils/echantillon.py bilan echantillon-juge.json

`tirer` choisit, avec une graine fixe, des affirmations dont le document consulté peut
être relu (texte brut mis en cache par la relance des contrôles), et propose pour chacune
les trois phrases du document qui partagent le plus de mots et de nombres avec la valeur.
Le jugement (soutenue, partielle, non_soutenue, introuvable) est ensuite porté à la main
dans le fichier, avec le passage retenu ; `bilan` en fait le décompte.

Limites : le document relu est la version actuelle de la page, pas forcément celle
consultée lors de l'extraction ; seules les sources relisibles automatiquement entrent
dans l'échantillon (surtout Wikipédia) ; le jugement est celui d'un relecteur, pas d'un
expert du groupe ; l'échantillon mesure la fidélité à la source consultée, pas la vérité
biologique.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))
from reformulation import affirmations  # noqa: E402


def normaliser(t: str) -> list[str]:
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z]{4,}|\d+", t)


def phrases(texte: str) -> list[str]:
    texte = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^/]*/>|\{\{[^{}]*\}\}|\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", texte, flags=re.S)
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+|\n+", texte) if len(p.strip()) > 30]


def candidats(valeur: str, texte: str, n: int = 3) -> list[str]:
    cles = set(normaliser(valeur))
    nombres = {c for c in cles if c.isdigit()}
    notees = []
    for p in phrases(texte):
        mots = set(normaliser(p))
        score = len(cles & mots) + 2 * len(nombres & mots)
        if score:
            notees.append((score, p[:400]))
    return [p for _, p in sorted(notees, key=lambda x: -x[0])[:n]]


def tirer(dossier: Path, par_fiche: int, graine: int, cache: Path) -> list[dict]:
    rnd = random.Random(graine)
    tirage = []
    for f in sorted(dossier.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        eligibles = []
        for chemin, a in affirmations(doc):
            url = a.get("url") or ""
            texte_f = cache / (hashlib.md5(url.encode()).hexdigest() + ".txt")
            if url and texte_f.exists() and texte_f.stat().st_size > 500 and "/familles/" in chemin:
                eligibles.append((chemin, a, texte_f))
        for chemin, a, texte_f in rnd.sample(eligibles, min(par_fiche, len(eligibles))):
            texte = texte_f.read_text(encoding="utf-8")
            tirage.append({
                "fiche": f.stem, "chemin": chemin, "valeur": a["valeur"], "url": a["url"], "origine": a.get("origine"),
                "empreinte_document": hashlib.sha256(texte.encode()).hexdigest(),
                "passages_candidats": candidats(json.dumps(a["valeur"], ensure_ascii=False), texte),
                "jugement": None, "passage_retenu": None, "commentaire": None,
            })
    return tirage


def bilan(fichier: Path) -> dict:
    items = json.loads(fichier.read_text(encoding="utf-8"))
    compte: dict[str, int] = {}
    for it in items:
        compte[it["jugement"] or "non_juge"] = compte.get(it["jugement"] or "non_juge", 0) + 1
    return {"total": len(items), "jugements": compte,
            "soutenues_ou_partielles": round(100 * (compte.get("soutenue", 0) + compte.get("partielle", 0)) / max(len(items), 1), 1)}


def main(argv: list[str]) -> int:
    if argv[0] == "tirer":
        dossier = Path(argv[1])
        par_fiche = int(argv[argv.index("--par-fiche") + 1]) if "--par-fiche" in argv else 3
        graine = int(argv[argv.index("--graine") + 1]) if "--graine" in argv else 20261128
        cache = Path(argv[argv.index("--textes") + 1])
        json.dump(tirer(dossier, par_fiche, graine, cache), sys.stdout, ensure_ascii=False, indent=1)
    else:
        json.dump(bilan(Path(argv[1])), sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```


## `tests/cas/` — cas de test


### `01-taxref-code-admis.json`

```json
{
  "description": "Espèce présente dans TAXREF avec un code admis",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "taxref",
          "origine": "TAXREF v18 CD_REF 351"
        }
      ]
    },
    "presence": {
      "taxref": {
        "version": "18",
        "code": "P",
        "signification": "Présent (indigène ou indéterminé)",
        "decision": "fiche",
        "qualification": "etablie",
        "origine": "indigene"
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "creer_fiche",
      "voie": "taxref",
      "qualification": "etablie",
      "preuves": {
        "presence": [
          "TAXREF v18"
        ]
      }
    }
  }
}
```


### `02-corse-hors-taxref.json`

```json
{
  "description": "Espèce décrite en Corse, absente de TAXREF ; la description originale établit identité et présence",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "description_originale",
          "origine": "Auteur 2026, Zootaxa"
        }
      ]
    },
    "presence": {
      "preuves": [
        {
          "type": "description_originale_specimen_metropole",
          "origine": "Auteur 2026, Zootaxa"
        }
      ],
      "qualification": "etablie"
    }
  },
  "attendu": {
    "admission": {
      "decision": "creer_fiche",
      "voie": "hors_taxref",
      "rapprochement_taxref_prevu": true,
      "preuves": {
        "identite": [
          "Auteur 2026, Zootaxa"
        ],
        "presence": [
          "Auteur 2026, Zootaxa"
        ]
      }
    }
  }
}
```


### `03-catalogue-mondial-presence-incertaine.json`

```json
{
  "description": "Catalogue mondial seul : identité établie, présence non démontrée",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "catalogue_of_life",
          "origine": "COL 2026-11-11"
        }
      ]
    },
    "presence": {
      "preuves": [
        {
          "type": "catalogue_mondial",
          "origine": "COL 2026-11-11"
        }
      ]
    }
  },
  "attendu": {
    "admission": {
      "decision": "candidature",
      "preuve_manquante": "presence_sauvage_metropole",
      "reexamen": true
    }
  }
}
```


### `04-ancien-nom.json`

```json
{
  "description": "Correction demandée sous un ancien nom rattaché sans ambiguïté",
  "dossier": {
    "noms": {
      "situation": "synonyme_sans_ambiguite",
      "fiche_existante": "EFF-000351",
      "nom_fourni": "Rana rufa",
      "source": "TAXREF v18"
    }
  },
  "attendu": {
    "admission": {
      "decision": "enrichir",
      "fiche_id": "EFF-000351",
      "ajout_synonyme": "Rana rufa"
    }
  }
}
```


### `05-scission-ambigue.json`

```json
{
  "description": "Scission : observation impossible à départager",
  "dossier": {
    "noms": {
      "situation": "scission",
      "scission": {
        "concept_historique": "EFF-A",
        "referentiel": "TAXREF v19",
        "resultants": [
          {
            "taxon": "A1",
            "identite": {
              "preuves": [
                {
                  "type": "taxref",
                  "origine": "T19-A1"
                }
              ]
            },
            "presence": {
              "taxref": {
                "version": "18",
                "code": "P",
                "signification": "Présent (indigène ou indéterminé)",
                "decision": "fiche",
                "qualification": "etablie",
                "origine": "indigene"
              }
            }
          },
          {
            "taxon": "A2",
            "identite": {
              "preuves": [
                {
                  "type": "taxref",
                  "origine": "T19-A2"
                }
              ]
            },
            "presence": {
              "taxref": {
                "version": "18",
                "code": "P",
                "signification": "Présent (indigène ou indéterminé)",
                "decision": "fiche",
                "qualification": "etablie",
                "origine": "indigene"
              }
            }
          }
        ],
        "donnees_historiques": [
          {
            "id": "OBS-1900-01",
            "departageable": false
          }
        ]
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "scission",
      "donnees_historiques": [
        {
          "id": "OBS-1900-01",
          "attribution": "EFF-A"
        }
      ]
    }
  }
}
```


### `06-copies-contre-source-independante.json`

```json
{
  "description": "Deux sites reprennent la même étude, une source indépendante la contredit",
  "dossier": {
    "champs": {
      "taille_ponte": {
        "affirmations": [
          {
            "valeur": "1000-2000 œufs",
            "source": "site-1",
            "origine": "Étude X 1998"
          },
          {
            "valeur": "1000-2000 œufs",
            "source": "site-2",
            "origine": "Étude X 1998"
          },
          {
            "valeur": "500-1500 œufs",
            "source": "Étude Y 2015",
            "origine": "Étude Y 2015"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "taille_ponte": {
        "etat": "contradictoire",
        "valeur_synthese": null
      }
    }
  }
}
```


### `07-source-indisponible.json`

```json
{
  "description": "Source indisponible : dernière version connue conservée",
  "dossier": {
    "champs": {
      "statut_liste_rouge": {
        "source_indisponible": true,
        "valeur_precedente": {
          "etat": "documente",
          "valeur": "LC (France, 2015)"
        }
      }
    }
  },
  "attendu": {
    "champs": {
      "statut_liste_rouge": {
        "etat": "documente",
        "valeur": "LC (France, 2015)",
        "recherche": "acces_indisponible"
      }
    }
  }
}
```


### `08-licence-restrictive.json`

```json
{
  "description": "Texte sous licence non commerciale, adapté, dans un projet commercial : non repris",
  "dossier": {
    "profil": {
      "usage_commercial": true
    },
    "champs": {
      "description": {
        "affirmations": [
          {
            "valeur": "texte",
            "source": "site",
            "origine": "site",
            "reutilisation": {
              "licence": "CC BY-NC 4.0",
              "type_contenu": "texte_adapte"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "description": {
        "etat": "non_renseigne",
        "valeur": null
      }
    }
  }
}
```


### `09-localisation-sensible.json`

```json
{
  "description": "Localisation sensible : grain le plus protecteur",
  "dossier": {
    "localisation": {
      "grains_autorises": [
        "maille_10km",
        "commune"
      ],
      "source_restriction": "SINP régional"
    }
  },
  "attendu": {
    "localisation": {
      "grain": "maille_10km",
      "croisement_interdit": true
    }
  }
}
```


### `10-espece-aquatique.json`

```json
{
  "description": "Poisson présent dans TAXREF : admis comme toute espèce",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "taxref",
          "origine": "TAXREF v18 CD_REF 67772"
        }
      ]
    },
    "presence": {
      "taxref": {
        "version": "18",
        "code": "P",
        "signification": "Présent (indigène ou indéterminé)",
        "decision": "fiche",
        "qualification": "etablie",
        "origine": "indigene"
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "creer_fiche",
      "voie": "taxref"
    }
  }
}
```


### `11-invertebre-peu-documente.json`

```json
{
  "description": "Invertébré peu documenté : fiche minimale, champs non renseignés",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "taxref",
          "origine": "TAXREF v18"
        }
      ]
    },
    "presence": {
      "taxref": {
        "version": "18",
        "code": "P",
        "signification": "Présent (indigène ou indéterminé)",
        "decision": "fiche",
        "qualification": "etablie",
        "origine": "indigene"
      }
    },
    "champs": {
      "alimentation": {
        "affirmations": [],
        "recherche": "recherche_sans_resultat"
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "creer_fiche"
    },
    "champs": {
      "alimentation": {
        "etat": "non_renseigne",
        "recherche": "recherche_sans_resultat"
      }
    }
  }
}
```


### `12-scission-presence-partielle.json`

```json
{
  "description": "Scission : présence établie pour un seul taxon résultant ; observations ambiguës conservées",
  "dossier": {
    "noms": {
      "situation": "scission",
      "scission": {
        "concept_historique": "EFF-A",
        "referentiel": "TAXREF v19",
        "resultants": [
          {
            "taxon": "A1",
            "identite": {
              "preuves": [
                {
                  "type": "taxref",
                  "origine": "T19-A1"
                }
              ]
            },
            "presence": {
              "preuves": [
                {
                  "type": "atlas",
                  "origine": "Atlas national 2020"
                }
              ],
              "qualification": "etablie"
            }
          },
          {
            "taxon": "A2",
            "identite": {
              "preuves": [
                {
                  "type": "catalogue_of_life",
                  "origine": "COL"
                }
              ]
            },
            "presence": {
              "preuves": [
                {
                  "type": "catalogue_mondial",
                  "origine": "COL"
                }
              ]
            }
          }
        ],
        "donnees_historiques": [
          {
            "id": "OBS-1950-01",
            "departageable": false
          },
          {
            "id": "OBS-1960-02",
            "departageable": false
          }
        ]
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "scission",
      "concept_historique": {
        "fiche_id": "EFF-A",
        "etat": "concept_historique",
        "relie_a": [
          "A1",
          "A2"
        ]
      },
      "resultants": [
        {
          "taxon": "A1",
          "decision": "creer_fiche"
        },
        {
          "taxon": "A2",
          "decision": "candidature",
          "preuve_manquante": "presence_sauvage_metropole",
          "reexamen": true
        }
      ],
      "donnees_historiques": [
        {
          "id": "OBS-1950-01",
          "attribution": "EFF-A"
        },
        {
          "id": "OBS-1960-02",
          "attribution": "EFF-A"
        }
      ]
    }
  }
}
```


### `13-homonymie.json`

```json
{
  "description": "Homonymie non résolue : abstention, hypothèses conservées",
  "dossier": {
    "noms": {
      "situation": "homonymie_non_resolue",
      "hypotheses": [
        {
          "nom": "X y Auteur1, 1850"
        },
        {
          "nom": "X y Auteur2, 1901"
        }
      ]
    }
  },
  "attendu": {
    "admission": {
      "decision": "abstention",
      "reexamen": true
    }
  }
}
```


### `14-fusion.json`

```json
{
  "description": "Fusion : fiche retenue conservée, autres en renvoi",
  "dossier": {
    "noms": {
      "situation": "fusion",
      "fusion": {
        "retenue": "EFF-1",
        "fusionnees": [
          "EFF-2"
        ],
        "referentiel": "TAXREF v19"
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "fusion",
      "fiche_conservee": "EFF-1",
      "renvois": [
        {
          "fiche_id": "EFF-2",
          "etat": "renvoi",
          "vers": "EFF-1"
        }
      ]
    }
  }
}
```


### `15-occurrence-non-remontee.json`

```json
{
  "description": "Occurrence d'agrégateur non remontée à son origine : pas une preuve",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "catalogue_of_life",
          "origine": "COL"
        }
      ]
    },
    "presence": {
      "preuves": [
        {
          "type": "occurrence_non_remontee",
          "origine": "GBIF 123"
        }
      ]
    }
  },
  "attendu": {
    "admission": {
      "decision": "candidature"
    }
  }
}
```


### `16-code-exclusion-domestique.json`

```json
{
  "description": "Code M (introduit non établi, domestique) : exclusion motivée",
  "dossier": {
    "identite": {
      "preuves": [
        {
          "type": "taxref",
          "origine": "TAXREF v18"
        }
      ]
    },
    "presence": {
      "taxref": {
        "version": "18",
        "code": "M",
        "decision": "exclusion",
        "motif": "introduit non établi (code M)"
      }
    }
  },
  "attendu": {
    "admission": {
      "decision": "exclusion"
    }
  }
}
```


### `17-calendriers-regionaux.json`

```json
{
  "description": "Calendriers de reproduction différents selon les régions : valeurs conservées, pas de moyenne",
  "dossier": {
    "champs": {
      "periode_reproduction": {
        "affirmations": [
          {
            "valeur": "février-mars",
            "territoire": "plaine",
            "origine": "Atlas A"
          },
          {
            "valeur": "mai-juin",
            "territoire": "montagne",
            "origine": "Étude B"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "periode_reproduction": {
        "etat": "documente"
      }
    }
  }
}
```


### `18-observation-en-double.json`

```json
{
  "description": "Même observation sur OpenObs et GBIF : comptée une seule fois",
  "dossier": {
    "champs": {
      "presence_locale": {
        "affirmations": [
          {
            "valeur": "présente",
            "source": "OpenObs",
            "origine": "producteur P, obs 42"
          },
          {
            "valeur": "présente",
            "source": "GBIF",
            "origine": "producteur P, obs 42"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "presence_locale": {
        "etat": "documente",
        "origines_independantes": 1
      }
    }
  }
}
```


### `19-longevite-captive-sauvage.json`

```json
{
  "description": "Longévité captive et sauvage : contextes distincts conservés",
  "dossier": {
    "champs": {
      "longevite": {
        "affirmations": [
          {
            "valeur": "8 ans",
            "contexte": "sauvage",
            "origine": "Étude C"
          },
          {
            "valeur": "15 ans",
            "contexte": "captivite",
            "origine": "Étude D"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "longevite": {
        "etat": "documente"
      }
    }
  }
}
```


### `20-information-de-groupe.json`

```json
{
  "description": "Information générale sur le groupe : champ spécifique non renseigné",
  "dossier": {
    "champs": {
      "regime": {
        "affirmations": [
          {
            "valeur": "insectivore",
            "portee": "groupe",
            "origine": "Synthèse famille"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "regime": {
        "etat": "non_renseigne"
      }
    }
  }
}
```


### `21-vernaculaire-partage.json`

```json
{
  "description": "Nom vernaculaire partagé par plusieurs espèces : aucun rattachement",
  "dossier": {
    "noms": {
      "situation": "vernaculaire_partage",
      "hypotheses": [
        {
          "cd_ref": "1"
        },
        {
          "cd_ref": "2"
        }
      ]
    }
  },
  "attendu": {
    "admission": {
      "decision": "abstention",
      "action": "aucun_rattachement",
      "reexamen": true
    }
  }
}
```


### `22-complement-comble-lacune.json`

```json
{
  "description": "Deux sources secondaires qui citent deux ouvrages différents : corroboration, nature secondaire conservée",
  "dossier": {
    "champs": {
      "taille_ponte": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "700 à 4500 œufs",
            "origine": "Arnold & Ovenden 2010"
          },
          {
            "source": "Wikipédia EN",
            "url": "https://en.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "700 à 4500 œufs",
            "origine": "Laugen et al. 2003"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "taille_ponte": {
        "etat": "corrobore",
        "niveau": "complement",
        "nature_preuve": "secondaire",
        "origines_independantes": 2
      }
    }
  }
}
```


### `23-complement-ecarte-par-reference.json`

```json
{
  "description": "Référence et source secondaire divergent dans le même contexte : la plus compétente est retenue, la divergence est conservée (pas d'éviction silencieuse)",
  "dossier": {
    "champs": {
      "longevite": {
        "affirmations": [
          {
            "valeur": "jusqu'à 12 ans",
            "contexte": "sauvage",
            "origine": "Étude de terrain A",
            "nature_source": "primaire",
            "methode": "capture-recapture"
          },
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "6 à 10 ans",
            "contexte": "sauvage",
            "origine": "Wikipédia FR",
            "reference_citee": false
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "longevite": {
        "etat": "documente",
        "valeurs": [
          {
            "valeur": "jusqu'à 12 ans"
          }
        ],
        "divergences": [
          {
            "valeur_ecartee": "6 à 10 ans"
          }
        ]
      }
    }
  }
}
```


### `24-complement-sans-reference.json`

```json
{
  "description": "Complément sans référence citée : incertain",
  "dossier": {
    "champs": {
      "duree_larvaire": {
        "affirmations": [
          {
            "valeur": "2 à 3 mois",
            "niveau": "complement",
            "source": "Wikipédia FR",
            "origine": "Wikipédia FR",
            "reference_citee": false
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "duree_larvaire": {
        "etat": "incertain",
        "niveau": "complement"
      }
    }
  }
}
```


### `25-photo-licences.json`

```json
{
  "description": "Photos : licences libres retenues, ND, droits réservés et auteur inconnu refusés ; la première admise est principale",
  "dossier": {
    "photos": [
      {
        "id": "nd",
        "licence": "cc-by-nd",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      },
      {
        "id": "arr",
        "licence": "arr",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      },
      {
        "id": "sans-auteur",
        "licence": "cc-by",
        "auteur": null,
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      },
      {
        "id": "ok-sa",
        "licence": "cc-by-sa",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      },
      {
        "id": "ok-cc0",
        "licence": "cc0",
        "auteur": null,
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      }
    ]
  },
  "attendu": {
    "photos": {
      "recommandee": "ok-sa",
      "admises": [
        "ok-sa",
        "ok-cc0"
      ]
    }
  }
}
```


### `26-photo-non-commerciale.json`

```json
{
  "description": "Licence NC : refusée si l'usage commercial est déclaré, admise sinon",
  "dossier": {
    "profil": {
      "usage_commercial": true
    },
    "photos": [
      {
        "id": "nc",
        "licence": "cc-by-nc",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      },
      {
        "id": "by",
        "licence": "cc-by",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": true
      }
    ]
  },
  "attendu": {
    "photos": {
      "recommandee": "by",
      "admises": [
        "by"
      ],
      "refusees": [
        {
          "id": "nc"
        }
      ]
    }
  }
}
```


### `27-photo-identite-et-taille.json`

```json
{
  "description": "Photo non rattachée de façon vérifiable à l'espèce, ou trop petite : refusée ; aucune photo admise n'est pas une erreur",
  "dossier": {
    "photos": [
      {
        "id": "douteuse",
        "licence": "cc-by-sa",
        "auteur": "A. Auteur",
        "largeur": 2048,
        "hauteur": 1536,
        "identite_verifiee": false
      },
      {
        "id": "petite",
        "licence": "cc-by-sa",
        "auteur": "A. Auteur",
        "largeur": 320,
        "hauteur": 240,
        "identite_verifiee": true
      }
    ]
  },
  "attendu": {
    "photos": {
      "recommandee": null,
      "admises": []
    }
  }
}
```


### `28-reference-citee-non-soutenue.json`

```json
{
  "description": "L'ouvrage cité, consulté, ne soutient pas la valeur : valeur écartée, alerte, recherche d'une autre source",
  "dossier": {
    "champs": {
      "maturite": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "2 ans",
            "origine": "Ouvrage A 1999",
            "ouvrage_consulte": true,
            "verification_originale": "non_soutenue"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "maturite": {
        "etat": "non_renseigne",
        "alertes": [
          "référence non soutenue : Ouvrage A 1999"
        ]
      }
    }
  }
}
```


### `29-ouvrage-cite-non-consulte.json`

```json
{
  "description": "Information lue sur une source secondaire qui cite un ouvrage non consulté : documentée, secondaire, limite explicite",
  "dossier": {
    "champs": {
      "taille_ponte": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "40 à 65 œufs",
            "origine": "Guide B 2010",
            "ouvrage_consulte": false
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "taille_ponte": {
        "etat": "documente",
        "nature_preuve": "secondaire",
        "valeurs": [
          {
            "limites": [
              "ouvrage cité par une source secondaire, non consulté"
            ]
          }
        ]
      }
    }
  }
}
```


### `30-contradiction-references-egales.json`

```json
{
  "description": "Deux références de même compétence divergent dans le même contexte : contradiction conservée, limitée à ce champ",
  "dossier": {
    "champs": {
      "duree_incubation": {
        "affirmations": [
          {
            "valeur": "12 jours",
            "origine": "Atlas A",
            "nature_source": "synthese"
          },
          {
            "valeur": "16 jours",
            "origine": "Atlas B",
            "nature_source": "synthese"
          }
        ]
      },
      "couleur": {
        "affirmations": [
          {
            "valeur": "brun",
            "origine": "Atlas A"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "duree_incubation": {
        "etat": "contradictoire"
      },
      "couleur": {
        "etat": "documente"
      }
    }
  }
}
```


### `31-deux-copies-meme-origine.json`

```json
{
  "description": "Deux sources secondaires qui reprennent le même ouvrage : une seule origine, pas de corroboration",
  "dossier": {
    "champs": {
      "taille_ponte": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "700 à 4500 œufs",
            "origine": "Arnold & Ovenden 2010"
          },
          {
            "source": "Site naturaliste",
            "url": "https://exemple.org/grenouille",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "700 à 4500 œufs",
            "origine": "Arnold & Ovenden 2010",
            "reutilisation": {
              "licence": "CC BY 4.0"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "taille_ponte": {
        "etat": "documente",
        "origines_independantes": 1
      }
    }
  }
}
```


### `32-contextes-region-stade-captivite.json`

```json
{
  "description": "Valeurs d'une autre région, d'un autre stade ou d'une population captive : contextes distincts, pas une contradiction",
  "dossier": {
    "champs": {
      "taille": {
        "affirmations": [
          {
            "valeur": "5 cm",
            "stade_ou_saison": "larve",
            "origine": "Étude L"
          },
          {
            "valeur": "9 cm",
            "stade_ou_saison": "adulte",
            "origine": "Étude M"
          },
          {
            "valeur": "11 cm",
            "stade_ou_saison": "adulte",
            "contexte": "captivite",
            "origine": "Étude N"
          },
          {
            "valeur": "8 cm",
            "stade_ou_saison": "adulte",
            "territoire": "Corse",
            "origine": "Étude O"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "taille": {
        "etat": "documente",
        "divergences": []
      }
    }
  }
}
```


### `33-licence-nc-profil-commercial.json`

```json
{
  "description": "Contenu sous licence non commerciale : écarté dans un profil commercial (référence conservée, autre source recherchée)",
  "dossier": {
    "profil": {
      "usage_commercial": true
    },
    "champs": {
      "phenologie": {
        "affirmations": [
          {
            "source": "GBIF, jeu de données",
            "url": "https://api.gbif.org/v1/occurrence/1",
            "origine": "Jeu iNaturalist RG",
            "valeur": "avril",
            "reutilisation": {
              "licence": "CC BY-NC 4.0",
              "type_contenu": "donnee"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "phenologie": {
        "etat": "non_renseigne",
        "chercher_alternative": true
      }
    }
  }
}
```


### `34-droits-differents-sur-un-meme-site.json`

```json
{
  "description": "Deux ouvrages d'un même site (BHL) aux droits différents : chacun selon sa propre licence",
  "dossier": {
    "profil": {
      "usage_commercial": true
    },
    "champs": {
      "description_1850": {
        "affirmations": [
          {
            "source": "Biodiversity Heritage Library",
            "origine": "Ouvrage BHL",
            "url": "https://www.biodiversitylibrary.org/item/1",
            "valeur": "description ancienne",
            "reutilisation": {
              "licence": "Public domain",
              "type_contenu": "texte_adapte"
            }
          }
        ]
      },
      "description_2005": {
        "affirmations": [
          {
            "source": "Biodiversity Heritage Library",
            "origine": "Ouvrage BHL",
            "url": "https://www.biodiversitylibrary.org/item/2",
            "valeur": "description récente",
            "reutilisation": {
              "licence": "CC BY-NC-SA 4.0",
              "type_contenu": "texte_adapte"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "description_1850": {
        "etat": "documente"
      },
      "description_2005": {
        "etat": "non_renseigne"
      }
    }
  }
}
```


### `35-prelevements-cumules.json`

```json
{
  "description": "Ressource sous droits réservés : prélèvement accepté sous le seuil du profil, refusé au-delà ; le même jeu diffusé par un autre site compte dans le même cumul",
  "dossier": {
    "profil": {
      "seuil_fiches_ressource_reservee": 5
    },
    "cumul": {
      "sites_droits_reserves:AmphibiaWeb, fiche espèce": 5
    },
    "champs": {
      "longevite": {
        "affirmations": [
          {
            "source": "AmphibiaWeb",
            "origine": "AmphibiaWeb, fiche espèce",
            "url": "https://amphibiaweb.org/species/1",
            "valeur": "10 ans"
          }
        ]
      },
      "ponte": {
        "affirmations": [
          {
            "source": "Miroir",
            "url": "https://miroir.example/fiche",
            "origine": "AmphibiaWeb, fiche espèce",
            "valeur": "300 œufs",
            "reutilisation": {
              "ressource": "sites_droits_reserves",
              "jeu_origine": "sites_droits_reserves:AmphibiaWeb, fiche espèce"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "longevite": {
        "etat": "non_renseigne"
      },
      "ponte": {
        "etat": "non_renseigne"
      }
    }
  }
}
```


### `36-prelevement-sous-le-seuil.json`

```json
{
  "description": "Ressource sous droits réservés, cumul sous le seuil du profil : prélèvement accepté avec attribution et suivi du cumul",
  "dossier": {
    "profil": {
      "seuil_fiches_ressource_reservee": 5
    },
    "cumul": {
      "sites_droits_reserves:AmphibiaWeb, fiche espèce": 2
    },
    "champs": {
      "longevite": {
        "affirmations": [
          {
            "source": "AmphibiaWeb",
            "origine": "AmphibiaWeb, fiche espèce",
            "url": "https://amphibiaweb.org/species/1",
            "valeur": "10 ans"
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "longevite": {
        "etat": "documente"
      }
    }
  }
}
```


### `37-wikipedia-faits-et-texte.json`

```json
{
  "description": "Wikipédia : un fait est libre (droits sui generis renoncés) ; un texte adapté porte attribution, mention de modification et partage à l'identique pour ce seul texte",
  "dossier": {
    "profil": {
      "usage_commercial": true
    },
    "champs": {
      "fait": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "700 à 4500 œufs",
            "origine": "Arnold & Ovenden 2010"
          }
        ]
      },
      "description": {
        "affirmations": [
          {
            "source": "Wikipédia FR",
            "url": "https://fr.wikipedia.org/wiki/X",
            "niveau": "complement",
            "nature_source": "secondaire",
            "valeur": "texte adapté",
            "origine": "Wikipédia FR",
            "reference_citee": false,
            "reutilisation": {
              "type_contenu": "texte_adapte"
            }
          }
        ]
      }
    }
  },
  "attendu": {
    "champs": {
      "fait": {
        "etat": "documente",
        "obligations": []
      },
      "description": {
        "etat": "incertain",
        "obligations": [
          {
            "ressource": "wikipedia",
            "obligations": {
              "attribution": true,
              "mention_modification": true,
              "partage_identique": true
            }
          }
        ]
      }
    }
  }
}
```


### `38-fait-d-une-publication-sous-licence-nc.json`

```json
{
  "description": "Un fait tiré d'un article sous licence NC, avec sa référence : repris (seul le texte est sous licence) ; un jeu de données NC reste écarté en profil commercial",
  "dossier": {
    "profil": {"usage_commercial": true},
    "champs": {
      "dispersion": {"affirmations": [{"valeur": "802 m", "source": "Résumé de l'article", "url": "https://doi.org/10.1000/x", "origine": "Étude Z 2020", "nature_source": "primaire", "reutilisation": {"licence": "CC BY-NC 4.0"}}]},
      "phenologie": {"affirmations": [{"valeur": "juin", "source": "GBIF", "url": "https://api.gbif.org/v1/occurrence/2", "origine": "Jeu NC", "reutilisation": {"licence": "CC BY-NC 4.0", "type_contenu": "donnee"}}]}
    }
  },
  "attendu": {"champs": {"dispersion": {"etat": "documente"}, "phenologie": {"etat": "non_renseigne"}}}
}
```
