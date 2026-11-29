# Décisions automatiques

Cadrage v0.7. Version exécutable : paquet `efr` (`admission.py`, `preuves.py`, `reutilisation.py`, `diffusion.py`), commande `scripts/efr.py decider`, testée par `tests/cas/` et `tests/test_non_regression.py`. Aucune décision ne requiert de validation humaine ; chaque décision a un motif. Une décision automatique n'est pas une garantie d'infaillibilité.

## Admission

| Situation | Décision | Trace |
|---|---|---|
| Espèce dans TAXREF, code admis (table `config/taxref-vNN.json`) | `creer_fiche`, qualification du code | Version, colonne, code, signification |
| Absente de TAXREF, identité **et** présence établies par des sources suffisantes | `creer_fiche` immédiate, voie `hors_taxref`, rapprochement TAXREF prévu | Voie, sources, faits établis par chacune |
| Identité établie, présence non démontrée | `candidature` (`preuve_manquante: presence_sauvage_metropole`) | Motif, sources consultées, réexamen |
| Identité ambiguë | `candidature` avec hypothèses sourcées | Hypothèses, critère manquant |
| Code TAXREF D (douteux) ou G (ADNe seul) | `candidature` | Code et signification |
| Aucun statut (code vide) | `candidature` : absence de statut, pas preuve d'absence ; admission `hors_taxref` si des preuves alternatives suffisent, désaccord conservé | Code, version, preuves alternatives |
| Code M, Q, A ou X | `exclusion` motivée, sauf preuves alternatives suffisantes : admission `hors_taxref` avec désaccord conservé | Code et signification, désaccord |
| Code absent de la table de correspondance | `candidature`, motif « code non documenté pour cette version » | Code, version |
| Occurrence d'agrégateur non remontée à son origine | Pas une preuve ; `candidature` si c'est la seule | Motif |

**Suffisant seul pour l'identité** : TAXREF, description originale, référentiel taxonomique du groupe, Catalogue of Life.
**Suffisant seul pour la présence** : TAXREF (code admis), description originale documentant un spécimen sauvage en métropole, atlas, publication avec spécimens ou observations localisés, occurrence remontée à son origine et vérifiée (localisation, caractère sauvage, détermination, date, indépendance).
**Insuffisant seul** : catalogue mondial, répartition non sourcée, site généraliste, occurrence non remontée.

## Codes TAXREF v18 (colonne FR : France hexagonale et Corse)

| Code | Signification officielle | Décision | Qualification |
|---|---|---|---|
| P | Présent (indigène ou indéterminé) | fiche | établie ; origine **non déduite** du code |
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
| (vide) | Aucun statut pour le territoire | sans_statut → candidature (ou admission alternative) | — |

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

| Situation | Décision (`efr/preuves.py`) |
|---|---|
| Contexte | Taxon, territoire, période, population, stade, condition (sauvage/captivité) normalisés (« France métropolitaine » = « France ») ; l'unité n'est pas un contexte : les mesures sont converties (90 mm = 9 cm) |
| Valeurs de contextes différents | Toutes conservées ; pas une contradiction |
| Mesures équivalentes ou qui se chevauchent | Même valeur ou variation compatible ; pas une contradiction |
| Textes différents | Formulations conservées (`formulations`) ; jamais une contradiction par défaut |
| Mesures incompatibles (sans chevauchement) | La plus compétente est retenue si l'écart de compétence est net (≥ 2 points) ; les autres vont dans `divergences` avec leurs sources ; sinon `contradictoire`, limité au champ |
| Compétence | Nature du document (primaire 6, synthèse 4, secondaire 2, inconnue 0), +1 méthode décrite, +2 ouvrage original lu et concordant, +2 `plus_competente` **seulement** avec `justification_competence`, −10 source retirée |
| Corroboration | Origines indépendantes **parmi les soutiens de la valeur retenue** : une source contraire ne compte jamais ; clé d'origine = DOI, sinon premier auteur + année (deux portails ou deux formulations d'une étude = une origine) ; une source secondaire sans ouvrage cité explicitement (`reference_citee: true`) ne compte pas |
| Source secondaire seule sans ouvrage cité | `incertain` |
| Ouvrage cité non lu | Documenté comme preuve secondaire, limite « ouvrage cité … non consulté » |
| Ouvrage lu qui ne soutient pas la valeur | Écarté, alerte, autre source recherchée |
| Preuve partielle | Seule `valeur_soutenue` est retenue, et le champ reste `incertain` ; sans `valeur_soutenue`, rien n'est établi |
| Source indisponible | Dernière valeur connue gardée comme candidate ; les nouvelles preuves sont examinées |
| Fiche fournie (`valeur_precedente`) | Remplacement par contexte seulement si la nouvelle preuve est plus compétente (ou l'ancienne retirée) ; `historique_valeurs` (ancienne, nouvelle, preuves, motif, date) ; sinon contradiction si les mesures sont incompatibles |
| Réutilisation refusée ou indéterminée | Contenu non repris ; référence et motif dans `references_sans_reprise` ; `chercher_alternative` |
| Information générale sur le groupe | Ne remplit pas le champ propre à l'espèce |

## Réutilisation

`efr/reutilisation.py`, registre `config/ressources.json` (format 2, validé par `schemas/ressources.schema.json`) :

| Situation | Décision |
|---|---|
| Ressource non reconnue (hôte réel, chemin, DOI) ou identifiant fourni incohérent avec l'URL | `indetermine` |
| Portée du contenu (faits, texte, données, images, sons) non décrite | `indetermine` (jamais de repli sur une autre portée) |
| Politique `libre` | `autorise` |
| Politique `conditions` | `autorise_sous_conditions`, obligations complètes (auteur ou producteur, titre, source stable, jeu et version, date, licence exacte et lien seulement si la version est connue, modification, périmètre) |
| Politique `reference_seulement` (droits réservés) | `refuse` : jamais de reprise automatique, quel que soit le nombre d'usages |
| Politique `indeterminee`, ou usage commercial non établi en profil commercial | `indetermine` |
| Droits par élément (fichier Commons, photo iNaturalist, jeu GBIF, ouvrage BHL, article) | Licence de l'élément : inconnue → `indetermine` ; droits réservés ou GFDL seule → `refuse` ; NC en profil commercial → `refuse` ; ND : refusée si adaptée ou recadrée, et exclue sans modification par politique de simplicité (sauf profil `accepter_nd_sans_modification`) |

Les seuils du profil (`seuil_alerte_prelevements`) ne produisent que des alertes de gestion dans le journal des usages.

## Photos

`efr/diffusion.py` : décision automatique, sans validation humaine.

| Situation | Décision |
|---|---|
| Réutilisation refusée ou indéterminée (licence, profil) | `ecartee`, motif |
| Auteur inconnu (hors CC0 et domaine public) | `ecartee` |
| Dimensions inconnues ou plus grand côté < 640 px | `ecartee` |
| Aucun indice d'identité (`indice_fort` : catégorie Commons reliée à l'élément Wikidata vérifié ; `indice` : observation « qualité recherche ») | `ecartee` ; un indice n'est jamais une garantie |
| Contrôle visuel non effectué, incomplet ou en échec sur un critère | `ecartee` ; un critère inconnu n'est jamais présenté comme vérifié |
| Sinon | `retenue` ; la première retenue de chaque orientation est `recommandee` |
| Aucune photo retenue | `aucune_photo_fiable: true` ; la fiche reste exploitable |

## Localisation

Grain le plus protecteur parmi les grains autorisés connus et le plafond du profil, quel que soit l'ordre de la liste ; règle incertaine ou absente : `masquee`. L'export public retire toute coordonnée, adresse, géométrie et métadonnée EXIF, et le lien vers une observation iNaturalist pour une espèce sensible.
