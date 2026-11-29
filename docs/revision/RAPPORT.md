# Rapport de révision — 29 novembre 2026

Version du skill : 0.2.0. Format de fiche : 0.3. Branche `claude/skill-v0.1`, pull request #1, **non fusionnée**.

Ce rapport distingue ce qui est **livré**, **vérifié** (par un test ou une mesure reproductible), **non vérifié** et **prévu**. Il ne permet pas d'affirmer que le skill est « sécurisé », « juridiquement conforme » ou « aussi robuste que Daffût » : des tests verts et une documentation ne suffisent pas à le prouver.

La matrice détaillée (défauts D1 à D26, exigences de Daffût) est dans [`MATRICE.md`](MATRICE.md).

## 1. Entrées de la revue

- Le rapport de contre-analyse rédigé par ChatGPT **n'a pas été reçu**. La révision s'appuie sur la demande de révision, qui en reprend les points.
- Les 9 tests non exécutables dans le dossier transmis venaient d'exemples absents de ce dossier. Ce ne sont pas des défauts du dépôt.
- Les 27 constats de la demande ont été **reproduits sur le code d'avant la révision** et tous confirmés (`reproduction-avant.json`).

## 2. Modifications livrées

| Domaine | Modification |
|---|---|
| Architecture | Paquet `skills/fiche/efr` en couches (`docs/ARCHITECTURE.md`) ; une seule commande, `scripts/efr.py` ; 8 anciens scripts remplacés. |
| Méthode scientifique | Corroboration seulement par des sources concordantes et d'origines indépendantes (DOI, ou premier auteur et année) ; référence citée explicite ; compétence pour le fait précis ; `plus_competente` seulement avec justification ; preuves partielles (`valeur_soutenue`) ; contextes normalisés ; unités converties ; valeurs textuelles traitées comme formulations ; source indisponible sans effet sur les nouvelles preuves ; remplacements historisés par contexte. |
| TAXREF | Prioritaire sans être exclusif ; l'absence de statut ne prouve pas l'absence ; le code P ne prouve pas l'indigénat ; désaccords entre référentiels conservés ; téléchargement avec contrôle d'empreinte. |
| Droits | Registre v2 validé (19 ressources, preuves lues et non lues) ; reconnaissance par hôte réel, chemin, DOI et version, avec contrôle de cohérence d'un identifiant explicite ; aucune autorisation implicite ; aucun seuil qui autorise ; journal des usages ; aucune version de licence inventée. |
| Exports | Recalcul complet avant chaque publication ; contenus refusés, extraits et localisations exclus ; obligations reconstruites après filtrage ; export vérifié par la chaîne avant écriture. |
| Photos | Décision automatique retenue / écartée / « aucune photo fiable » ; indice d'identité, jamais garantie ; formulation ND corrigée ; lien et numéro d'observation iNaturalist retirés par défaut. |
| Sécurité | HTTPS seulement, destinations internes refusées, redirections revérifiées, tailles bornées, Retry-After ; écritures atomiques dans un dossier neuf ; fiche fournie jamais modifiée ; archives et HTML sûrs. |
| Validation | `jsonschema` obligatoire ; invariants ; traces de contrôle liées aux empreintes (absente, périmée, vide ou en échec = publication bloquée). |
| Outillage | `./ci.sh` ; seuils de couverture par module ; workflow GitHub (Python 3.10 et 3.12, actions épinglées, lecture seule) ; Dependabot. |
| Documentation | `SKILL.md`, `decisions.md`, `sources.md`, `methode.md`, `enrichissement.md`, cadrage § 0 item 9, `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `ARCHITECTURE.md`, `CONTRAT.md`, `CHANGELOG.md`. |

## 3. Tests exécutés et résultats

Commande : `./ci.sh`, dans un environnement Python neuf (`requirements-dev.txt`), le 29/11/2026.

| Étape | Résultat |
|---|---|
| Format et lint (ruff) | réussi |
| Typage (mypy, 25 fichiers) | réussi, aucune erreur |
| Registre (schéma) | réussi |
| Tests (pytest) | **152 réussis, 0 échec** |
| Couverture | total ≈ 86 % (seuil 85 %), seuils par module respectés |
| Analyse de sécurité (bandit) | aucun problème signalé |
| Audit des dépendances (pip-audit) | aucune vulnérabilité connue |
| Plugin (`claude plugin validate`) | réussi avec 2 avertissements : `CLAUDE.md` non chargé par le plugin (voulu : il sert aux contributeurs) ; pas d'icône |

Répartition des tests : décisions sur 40 cas (`tests/cas/`) ; non-régression D1 à D26 ; schémas ; sécurité (URL, redirections, tailles, archives, fichiers) ; publication (export commercial de bout en bout, contrôles périmés ou en échec, permutations de l'ordre des sources, licences, BHL, attributions après filtrage, liens d'observation) ; intégrations simulées (mini-export TAXREF, photos, outil de mesure).

**Non vérifié** : la CI GitHub n'a pas encore tourné sur ce commit ; aucun test n'appelle les services réels (TAXREF, Commons, iNaturalist) : ils sont simulés.

## 4. Avant et après, sur les mêmes fiches

Mesures : `tests/outils/mesurer.py`, sur les fiches avant migration (règles de la version 0.1) et sur les fiches publiées par la démonstration (`mesures-migrees.json`, `mesures-recherches.json`). Aucune nouvelle recherche n'a été faite pour ces mesures.

### 11 fiches migrées (632 champs)

| État du champ | Avant | Après |
|---|---|---|
| Documenté | 514 | 400 (222 par une source de référence, 178 par une source secondaire) |
| Corroboré | 6 | 4 |
| Incertain | 82 | 80 |
| Contradictoire | 1 | 0 |
| Non renseigné | 29 | 148 |

**Pourquoi 117 champs documentés deviennent non renseignés.** La valeur reste dans la fiche de travail avec sa référence. Elle n'est simplement plus reprise dans l'export :
- **103 champs** : source absente du registre, donc droits non établis. Les principales sont Plazi (treatment.plazi.org), OpenAlex, HAL, Légifrance, le site web de TAXREF (taxref.mnhn.fr) et l'INPN. Avant, elles étaient autorisées par défaut.
- **14 champs** : reprise refusée, pour un site sous droits réservés ou un jeu GBIF sous licence CC BY-NC dans le profil commercial.

C'est l'effet voulu de la règle « aucune autorisation implicite », pas une perte d'information. Ces champs redeviendront publiables si leur source est rattachée à une ressource dont les conditions ont été lues (voir § 6).

**Contradictions.** Aucun champ n'est contradictoire après la révision. Deux formulations textuelles d'un même fait ne sont plus une contradiction (D7) et les unités sont converties (D8). Les deux valeurs restent conservées et sourcées.

### 3 fiches recherchées à nouveau (207 champs)

| État du champ | Avant | Après |
|---|---|---|
| Documenté | 195 | 134 |
| Corroboré | 4 | 2 |
| Incertain | 4 | 9 |
| Contradictoire | 1 | 0 |
| Non renseigné | 3 | 62 |

Même cause : 116 affirmations ont une décision « indéterminée », surtout des publications lues sur HAL, OpenAlex et Plazi.

### Exactitude

L'échantillon du 28/11/2026 (`tests/outils/echantillon.py`, graine fixe) donne **30 affirmations soutenues, 2 partiellement, 1 non soutenue sur 33**. Il mesure la fidélité à la source consultée, pas la vérité biologique. Il n'a pas été refait après la révision : les valeurs n'ont pas changé, seule leur reprise a changé. L'outil est porté sur le nouveau paquet.

Les mesures restent séparées :
- complétude : états des champs ;
- fidélité : échantillon ;
- provenance : ressources et natures de source ;
- réutilisabilité : décisions et obligations.

Elles ne sont pas agrégées en une note unique.

## 5. Performances mesurées

Mesures dans le conteneur de la session (Linux, Python 3.12). Il ne s'agit pas d'un poste de référence.

| Étape, par fiche | Minimum | Médiane | Maximum |
|---|---|---|---|
| Migration | 0,006 s | 0,015 s | 0,043 s |
| Contrôles de similarité (texte en cache) | 0,005 s | 0,018 s | 0,149 s |
| Recalcul, validation, export, HTML | 0,031 s | 0,067 s | 0,105 s |
| Suite de tests complète | 152 tests en ≈ 0,4 à 1,1 s | | |

La durée d'une fiche est dominée par la recherche faite par Claude et par le réseau : 5 à 17 minutes par fiche lors des essais (journaux du 27 et du 28/11/2026), contre moins d'une seconde pour tout le code du paquet.

Volume : l'export public du hérisson pèse environ 0,5 Mo (JSON indenté), dont environ 64 ko d'obligations.

## 6. Limites résiduelles

1. **Sources sans conditions lues.** Plazi, OpenAlex, HAL, Légifrance, le site web de TAXREF et l'INPN ne sont pas au registre : leurs pages de conditions n'ont pas pu être lues (403 ou anti-robots) ou n'ont pas été cherchées. Leur contenu n'est pas repris. Piste : rattacher chaque publication à son DOI (OpenAlex et HAL le donnent), et citer l'export TAXREF plutôt que son site web.
2. **Pages juridiques non lues** (voir § 7). Les décisions qui en dépendent restent prudentes, mais elles ne sont pas confirmées par la source officielle.
3. **Détecteur de similarité.** Les 6 mots consécutifs et la proximité de 0,3 sont un détecteur, pas une garantie juridique. Une paraphrase trop proche peut passer.
4. **Sensibilité d'espèce.** Elle n'est pas déduite automatiquement : seul `diffusion.espece_sensible` la porte. Par défaut, l'export retire les liens d'observation, et la localisation est plafonnée par le profil.
5. **EXIF.** Le skill remet des liens vers les images, pas les fichiers. Le nettoyage des métadonnées d'un fichier téléchargé revient à l'outil qui le conserve (`docs/CONTRAT.md`).
6. **Contrôle visuel des photos.** Il est fait par Claude, critère par critère, et n'est pas infaillible.
7. **Services réels non testés en CI.** Les intégrations TAXREF, Commons et iNaturalist sont simulées.
8. **Couverture.** `cli.py` est couvert à 67 %, sans seuil par module. `mypy` n'est pas en mode strict.
9. **Taille des exports.** Un format compact (sans indentation, obligations regroupées) réduirait le volume.
10. **Réexamens interrompus.** 7 espèces n'ont pas été recherchées à nouveau avec la méthode actuelle, faute de quota d'utilisation.
11. **Plugin sans icône.** Une icône carrée sera nécessaire pour une publication dans l'annuaire.

## 7. Références juridiques officielles

**Lues** (extraits conservés dans `preuves-juridiques/` quand c'est un enregistrement de métadonnées) :
- Conditions d'utilisation de Wikimedia, §7a (renonciation des contributeurs à leurs droits sui generis) et §7g (attribution) ;
- licence CC BY-SA 4.0, §1, §2(a)(4) (modifications techniques), §3, §4 et §8(a) ;
- Wikidata : CC0 ;
- Wikimedia Commons : licence propre à chaque fichier, sans garantie ;
- BHL : droits propres à chaque ouvrage ;
- Catalogue of Life (3LR) : « cc by », version 2026-11-11 ;
- jeu iNaturalist « qualité recherche » sur GBIF : CC BY-NC 4.0 ;
- DataCite : AVONET (CC BY 4.0), AmphiBIO (CC BY 4.0), EltonTraits et PanTHERIA (CC BY 3.0 US) ;
- mentions légales de uicn.fr : photos et créations graphiques protégées ;
- documentation de l'export TAXREF v18 : Licence Ouverte 2.0.

**Non lues** (403, anti-robots ou connexion impossible) :
- directive 96/9/CE sur EUR-Lex ;
- Code des relations entre le public et l'administration sur Légifrance ;
- conditions d'iNaturalist, de GBIF et de Catalogue of Life ;
- conditions de la Liste rouge mondiale de l'UICN ;
- page de la Licence Ouverte sur etalab.gouv.fr ;
- figshare ;
- Plazi.

## 8. Installer et utiliser

**Dans Claude Code :**
1. Tapez `/plugin marketplace add KevinAlmy/expert-faune-france`.
2. Tapez `/plugin install expert-faune-france@faune-france`.
3. Demandez par exemple : `/expert-faune-france:fiche Hérisson d'Europe, usage commercial`.

Le skill a besoin de Python 3.10 ou ultérieur et du paquet `jsonschema` (`requirements.txt`).

**Pour un contributeur :**
1. Lancez `python3 -m pip install -r requirements-dev.txt`.
2. Lancez `./ci.sh`.

**Pour l'outil qui utilise le skill (par exemple Daffût) :** il fournit un `profil-projet.json`, conserve les fiches et le journal des usages, et n'affiche que `fiche-publique.json` avec ses attributions (`docs/CONTRAT.md`).

Le skill n'est **ni fusionné ni publié**. La publication dans l'annuaire Anthropic attend votre accord.
