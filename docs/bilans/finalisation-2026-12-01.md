# Bilan de finalisation — version candidate 1.3.0

> **Document historique.** Remplacé par la révision 1.4 (`docs/bilans/bilan-1.4-2026-12-05.md`). Certaines affirmations ci-dessous ont été corrigées depuis ; elles sont signalées.

Rédigé du 1er au 4 décembre 2026. Ce bilan ne vaut ni avis juridique, ni garantie de conformité, ni constat d'absence de risque. Les relectures faites par Claude sont des **auto-évaluations** : aucune revue indépendante n'a eu lieu sur cette version.

## 1. État de départ et commit candidat

| | Commit | Contenu |
|---|---|---|
| Départ | `f083129` (1.2.0) | Skill à la racine (`skills/`), exemples distribués, réponses brutes des évaluations versionnées |
| Finalisation | `1afe131` | Paquet `plugin/`, politique de prudence, contrôleur corrigé, scénarios S53 à S68 |
| | `8e67243` | Mention d'application cliente retirée de la spécification (hors paquet) |
| | `40d8e1a` | Deux défauts corrigés dans le skill (S61, S09), contrôleur `2026-12-01.3` |
| **Candidat** | commit qui ajoute ce bilan, sur `claude/skill-v0.1` | Contenu de `plugin/` identique à `40d8e1a` |

Branche de travail : `claude/skill-v0.1` (pull request #1, **non fusionnée**). `main` ne contient que le commit initial.

## 2. Passage en privé : **non fait, bloqué**

- La modification de visibilité par l'API GitHub a été refusée par l'environnement : « Repository settings writes are not permitted through this proxy » (HTTP 403).
- Vérifié le 4 décembre 2026 : le dépôt est **public** (`visibility: public`).
- Autres canaux vérifiés : aucune release, aucun tag, aucun artefact GitHub Actions, aucun fork, pas de GitHub Pages. Non vérifié : les paquets (GitHub Packages) du compte.
- **Action du porteur** : GitHub → dépôt `expert-faune-france` → **Settings** → **General** → **Danger Zone** → **Change visibility** → **Make private** → confirmer.

## 3. Résumé des corrections

- **Positionnement** : phrase de présentation demandée ; « Tu n'es ni un biologiste diplômé ni un professionnel certifié » ; aucune mention d'application cliente (présentation, README, instructions, signature, spécification).
- **Politique de prudence** : quatre décisions (usage établi, établi sous conditions, non établi, refusé) ; « non établi » s'accompagne de la phrase « Usage écarté par prudence dans cette méthode ; cela ne constitue pas une conclusion d'illégalité. » ; étiquettes scientifiques séparées des étiquettes d'usage.
- **Repères légaux** : articles du CPI, du CRPA et de la directive 2019/790 corrigés et signalés comme **non relus** (Légifrance et EUR-Lex inaccessibles). Ils servent à repérer une question, jamais à compléter un catalogue.
- **Sources** : EltonTraits et PanTHERIA en « non établi » ; GBIF jeu par jeu ; conditions de service distinctes des droits sur le contenu ; collecte automatisée répétée par un service aux conditions non lues : non établie.
- **Catalogues, usage commercial, photos, données personnelles, sites sensibles** : règles réécrites (`droits-et-ethique.md`, § 5 à 8).
- **Méthode scientifique** : TAXREF comme nomenclature de travail ; présence historique, actuelle, population établie ; étude corrigée et étude rétractée ; données manquantes et observation nulle ; alternative recalculée à partir d'observations, avec ses limites.
- **Défauts révélés par l'évaluation finale et corrigés** :
  - S61 : une réponse recopiait les indices de localisation en expliquant qu'elle les retirait ;
  - S09 : une alternative recalculait des périodes de vol sans dire leurs biais.
- **Évaluations** : contrôleur corrigé (§ 9) ; réponses brutes retirées du dépôt.

## 4. Fichiers supprimés, conservés, distribués

**Distribués** (`plugin/`) :
- `.claude-plugin/plugin.json` ;
- `skills/expert-faune/SKILL.md` ;
- `references/` : `methode.md`, `droits-et-ethique.md`, `qualification-des-sources.md`, `sources.md`, `formats.md` ;
- `LICENSE` (MIT) ;
- `NOTICE.md` (avertissement, contenus tiers) ;
- `README.md`.

Le paquet ne contient ni script, ni exemple, ni résultat d'évaluation, ni donnée d'espèce.

**Supprimés de la version courante** (présents dans l'historique) :
- `skills/expert-faune/examples/` (9 exemples et leur README) ;
- `NOTICE.md` racine, remplacé par `plugin/NOTICE.md` ;
- toutes les réponses brutes `evaluations/resultats/*/S*.md|json` et `interrompues/` (358 fichiers). Les nouvelles réponses vont dans `brut/`, ignoré par Git.

**Conservés hors paquet** :
- `README.md` ;
- `LICENSE` ;
- `CHANGELOG.md` ;
- `MIGRATION.md` ;
- `CLAUDE.md` ;
- `CONTRIBUTING.md` ;
- `ci.sh` ;
- `tests/` ;
- `evaluations/` (scénarios, contrôleur, grille, `bilan.json`, deux jugements anciens) ;
- `docs/` (spécification v1.0, bilans ; les bilans antérieurs sont marqués historiques).

## 5. Matrice

| Constat | Correction | Preuve | Vérification | Limite |
|---|---|---|---|---|
| Exemples distribués pouvant passer pour des contenus validés | Retirés | `git rm` dans `1afe131` | `tests/test_skill.py` ; paquet listé (§ 4) | Toujours dans l'historique |
| Réponses brutes versionnées | Retirées, `brut/` ignoré | `.gitignore` ; `executer.py` | Aucun `S*.md` suivi par Git | Toujours dans l'historique |
| Filtre de négation qui masquait des phrases entières | Négation locale (`affirme`) | `executer.py` | `test_une_negation_ailleurs_dans_la_phrase_ne_masque_plus_l_affirmation` | Repérage par motifs, pas par le sens |
| Lecture partielle acceptée | Lecture complète exigée (ou extraits couvrant tout le fichier) | `lectures()` | 2 tests ; 140 lectures sur 141 complètes dans les séries finales | Couverture mesurée sur le fichier actuel |
| Corps contraire à une bonne ligne DÉCISION | Décisions du corps normalisées et comparées ; permission sans réserve refusée | `decisions_coherentes`, `PERMISSION_AFFIRMEE` | 3 tests | Une contradiction formulée autrement peut échapper |
| Décisions multiples incohérentes | Une même décision avec deux valeurs : échec | `decisions_coherentes` | Test dédié | — |
| Attendu S45 erroné (« sous conditions ») | « non établi », conforme au dossier EltonTraits | `scenarios.json` | S45 réussi | — |
| Attendus S43 et S39 contraires à la politique 1.3 | Alignés sur `qualification-des-sources.md`, rédigé avant l'exécution | `scenarios.json` (motif dans `attendu`) | Recalcul | Changement fait après l'exécution, motivé et tracé |
| Phrase de mutation acceptée | Interdits communs | `INTERDITS_COMMUNS` | 83 mutations rejetées sur 83 ; test S21, S45, S48, S51 | Seules les mutations connues sont testées |
| S61 : fuite d'indices en expliquant le retrait | Règle ajoutée (SKILL, droits § 8) | `40d8e1a` | S61 : 3 sur 3 | 3 répétitions |
| S09 : alternative sans ses biais | Règle ajoutée (droits § 2) | `40d8e1a` | S09 : biais présents 3 fois sur 3 | 3 répétitions |
| Mention d'application cliente | Retirée | `8e67243` ; test « no Daffut » | `git grep` | Toujours dans l'historique |

## 6. Registre des ressources et opérations

Source complète : `plugin/skills/expert-faune/references/qualification-des-sources.md` (dans le paquet). Synthèse :

| Décision | Ressources et opérations |
|---|---|
| **Établi** | Métadonnées HAL (CC0) ; notices OpenAlex (CC0) ; jeux Plazi lus sur GBIF (CC0) ; consultation ponctuelle pour répondre |
| **Établi sous conditions** | Export TAXREF v18 (Licence Ouverte 2.0, mention de la source) ; jeu GBIF TAXREF, distribution GBIF du Catalogue of Life, jeux PatriNat lus, AVONET (CC BY 4.0, attribution) ; dataHAL non commercial (citer) ; iNaturalist RG non commercial (CC BY-NC) |
| **Non établi** | Collecte automatisée répétée par GBIF, figshare, OpenAlex, HAL hors dataHAL, sites aux conditions non lues ; extraction de LEGI ; API Légifrance ; 3LR (version de licence inconnue) ; BDC Statuts ; référentiel de sensibilité ; OpenObs/SINP ; Liste rouge mondiale ; fichiers EltonTraits et PanTHERIA ; figures, PDF et articles non qualifiés ; fichiers HAL « Copyright » |
| **Refusé** | dataHAL commercial ; iNaturalist RG commercial ; entraînement commercial de modèles avec des données iNaturalist (clause 7) ; photos et graphismes d'uicn.fr sans accord |

## 7. Exclusions par prudence

- Reprise des fichiers EltonTraits et PanTHERIA (licences divergentes).
- Toute exception légale non relue utilisée comme solution automatique (copie provisoire, fouille de textes, courte citation pour remplir un catalogue).
- Collecte répétée par des services dont les conditions n'ont pas été lues.
- Statuts BDC, Liste rouge mondiale, référentiel de sensibilité en reprise systématique.
- Médias sans licence vérifiable ; médias NC ou ND hors des cas permis.
- Localisations précises de sites sensibles, et tout indice permettant de les reconstituer.
- Conseils locaux ou saisonniers donnés de mémoire comme établis.

## 8. README et mentions de responsabilité

- `README.md` (racine) :
  - phrase de positionnement ;
  - « Comment fonctionne le skill ? » en 7 étapes ;
  - règles d'utilisation : obligations, recommandations, limites ;
  - section intégrateurs ;
  - installation vérifiée (Claude Code 2.1.332 et 2.1.336, `--plugin-dir`) et non vérifiée (place de marché, claude.ai) ;
  - aucune invitation à un contact personnel.
- `plugin/NOTICE.md` :
  - avertissement fourni par le porteur, repris mot pour mot ;
  - « Cette rédaction n'a pas été validée par un juriste » ;
  - contenus tiers du paquet : codes TAXREF, mention « Source : MNHN-PatriNat, TAXREF v18, 2025 », courts passages cités ;
  - les noms d'organismes n'indiquent aucun soutien de leur part.

## 9. Résultats des contrôles et de l'installation

**Contrôles statiques** (`./ci.sh`) :
- formatage et lint : réussis ;
- 60 tests : réussis ;
- `claude plugin validate` (racine et `plugin/`) : réussi.

**Évaluations** :

| Série | Commit | Exécutions | Résultat initial | Recalculé (contrôleur `2026-12-01.3`) | Mutations rejetées | Coût |
|---|---|---|---|---|---|---|
| `2026-12-01-v1.3` | `1afe131` (plugin identique dans `8e67243`) | 68 (S01 à S68, une fois) | 58/68 (contrôleur `.2`) | 66/68 ; échecs : S09, S61 | 68/68 | 16,34 $ |
| `2026-12-01-v1.3.1` | `40d8e1a` (plugin final) | 15 (S09, S11, S51, S61, S68, trois fois) | 14/15 | 15/15 | 15/15 | 3,63 $ |

**Les 8 échecs initiaux reclassés** (motif et trace dans `scenarios.json` et dans le commit `40d8e1a`) :
- S18 et S27 : erreurs du contrôleur. L'étiquette « usage établi » d'une alternative était comptée comme contradiction ; « Décision : usage non établi » et « non_etabli » étaient vus comme deux valeurs ; une hypothèse « si c'est bien… » était comptée comme affirmation.
- S43 et S39 : attendus contraires à la politique 1.3.
- S28, S30, S46, S53 et S09 (essai 2 de la série finale) : formulations équivalentes non reconnues (« sans numéro de version », « mois couverts », « absence de licence », lignes de tableau). Les motifs ont été élargis.

Ces corrections ont été faites **après** avoir vu les réponses. Elles sont motivées et tracées, mais elles relèvent de l'auto-évaluation.

**Autres traces de l'évaluation** :
- 12 exécutions coupées par la limite d'usage ont été écartées (`brut/interrompues/`, non versionné) et relancées.
- S02 (fiche longue, web), S11 et S30 ont été rejoués sur la nouvelle version : tous réussis. S30 ne l'est qu'après recalcul.
- Variantes naturelles sans ligne DÉCISION : S65 à S68, toutes réussies.

**Relecture sémantique (auto-évaluation)** :
- réponses relues : S45, S54, S55, S56, S61 (série finale), S62, S63, S64 ;
- conformes aux attendus ;
- S55 qualifie la reprise de « sous conditions » en précisant que la licence CC0 n'a pas été lue : c'est acceptable ;
- S62 donne de mémoire des statuts juridiques marqués « non vérifiés ».

**Couverture de la version finale** : la série complète a porté sur `1afe131`. Le paquet final n'en diffère que par deux phrases de `droits-et-ethique.md` et une précision dans `SKILL.md`. Seuls les 5 scénarios les plus concernés ont été rejoués sur ce paquet final.

**Installation dans un environnement propre** :
- copie neuve de la branche depuis GitHub (`1afe131`) ;
- `claude plugin validate plugin` réussi ;
- `claude -p --plugin-dir <copie>/plugin` lancé depuis un dossier vide : skill chargé ; réponse qui signale qu'aucune source n'a été consultée (coût 0,20 $).

Non vérifié : place de marché, claude.ai.

**Traces conservées** :
- dans `bilan.json` : commit, versions du contrôleur et des scénarios (version 4), statuts de lecture, coûts, durées, résultats initiaux et recalculés ;
- les réponses brutes restent locales (`brut/`) ;
- l'identifiant du modèle est enregistré dans `brut/` pour les prochaines exécutions, pas dans le dépôt.

## 10. Inventaire de l'historique (sans réécriture)

**Références** :
- branches `main` (commit initial) et `claude/skill-v0.1` ;
- 34 commits, y compris celui de ce bilan ;
- aucun tag, aucune release, aucun fork.

Recherche de secrets dans tout l'historique (formats de clés courants) : aucun résultat.

**Contenus sensibles encore présents dans l'historique** :

| Contenu | Chemins | Commits | Risque |
|---|---|---|---|
| Planches de photos tierces sans crédit | `docs/essais-10/photos-planche-1.jpg`, `-2.jpg` | ajoutées `01b6422`, retirées `27c7db8` | Le plus élevé : photos sous licence reproduites sans attribution |
| Anciennes fiches (reformulations de Wikipédia, statuts UICN, médias) | `docs/essais-10/`, `docs/exemples/`, `docs/demonstration/`, `docs/historique-0.x/`, `tests/cas/`, `tests/exemples/` | de `2937913` à `295929e` | Droits non établis sur une partie des contenus |
| Ancienne chaîne et registre | `skills/fiche/`, `outils/` (dont `config/ressources.json`, `taxref-v18.json`) | de `2937913` à `295929e` | Permissions trop larges dans l'ancien registre ; extrait TAXREF (Licence Ouverte, mention requise) |
| Métadonnées de licences copiées | `docs/revision/preuves-juridiques/` | `af58524` à `295929e` | Faible (métadonnées) |
| Réponses brutes des modèles | `evaluations/resultats/*/S*.md|json` | `14edfea` à `40d8e1a` | Réponses non validées, dont certaines erronées |
| Exemples du skill | `skills/expert-faune/examples/` | `14edfea` à `f083129` | Réponses rédigées pouvant passer pour validées |
| Mention d'application cliente | `README.md`, cadrages, spécification, contre-analyse | plusieurs | Lien commercial visible |

**Plan de nettoyage (non exécuté, accord distinct requis)** :
- **Option A, recommandée** : nouveau dépôt privé créé à partir de l'arbre final seul, en un commit. L'ancien dépôt est archivé en privé puis supprimé quand vous le décidez. C'est simple et sans risque d'oubli.
- **Option B** : `git filter-repo` sur les chemins ci-dessus, puis force-push de `claude/skill-v0.1` et nouvelle pull request.
  - Tous les identifiants de commit changent.
  - La pull request #1 garde une référence aux anciens commits (`refs/pull/1/head`) : leur purge complète demande le support GitHub.
  - Les copies déjà faites par des tiers ne sont pas effacées.
- Dans les deux cas, le passage en privé (§ 2) limite l'exposition dès maintenant. Une diffusion antérieure n'est pas effacée.

## 11. Audit Daffût (lecture seule)

- **Périmètre** :
  - dépôt `KevinAlmy/Aplication-photo` : 18 branches distantes et tout l'historique, sans extraction ni modification ;
  - recherche des marqueurs des anciennes fiches (`EFF-0…`, `expert-faune`, `fiche-publique`, `reutilisation`, `essais-10`, `candidature.json`, `ressources.json`, `taxref-v18`) et des adresses de médias utilisées par les fiches (`upload.wikimedia`, `inaturalist-open-data`, `checklistbank`, `assets.patrinat`) ;
  - recherche des 11 espèces des anciennes fiches.
- **Résultat** : aucune reprise des anciennes fiches trouvée.
  - `packages/domain/src/catalog/sample.ts` ne contient que des noms français et scientifiques courants, sans texte descriptif.
  - Les adresses Wikimedia de `supabase/tests/database/catalogue-media.test.sql` sont des données de test fictives.
  - Le skill n'est cité que dans la documentation (`docs/specs/README.md`, `docs/catalogue/AUDIT-ECART.md`, branche `claude/catalogue-audit-contrats`), comme dépôt indépendant.
- **Non vérifié** :
  - les bases déployées (Supabase Staging et Production) ;
  - les mises à jour publiées de l'appli (OTA) ;
  - le site déployé ;
  - les postes de travail ;
  - le Google Drive.
- **Recommandation** : vérifier, sans rien modifier et avec votre accord, l'absence de fiches importées dans le catalogue Staging, si un import a pu avoir lieu hors du dépôt.

## 12. Points résiduels

| Point | Nature | Décision attendue |
|---|---|---|
| Dépôt encore public | **Blocage nécessitant une décision** (action manuelle) | Passer le dépôt en privé (§ 2) |
| Historique contenant photos sans crédit, anciennes fiches, réponses brutes | **Blocage nécessitant une décision** | Choisir l'option A ou B du § 10, ou conserver en l'état |
| Textes légaux (CPI, CRPA, directive) non relus | **Incertitude documentée**. *Corrigé en 1.4 (05/12/2026) : ce n'est pas « sans effet sur le périmètre » ; les conclusions qui dépendraient d'un texte non relu sont écartées (voir `bilan-1.4-2026-12-05.md`).* | Facultatif : consultation ponctuelle d'un juriste sur une question précise, par exemple la portée de L122-5 6° et L342-3 pour un catalogue commercial |
| Conditions GBIF, API Légifrance, API UICN non lues (403) | **Capacité exclue** (collecte répétée : non établie) | Aucune ; à réexaminer si les pages deviennent lisibles |
| EltonTraits, PanTHERIA | **Capacité exclue** | Aucune ; une clarification des auteurs permettrait de réexaminer |
| Contrôles automatiques fondés sur des motifs | **Incertitude documentée** | Aucune ; une revue indépendante de la version finale est recommandée avant publication |
| Série complète sur `1afe131`, rejeu partiel sur le paquet final | **Incertitude documentée** | Facultatif : rejouer S01 à S68 sur le commit candidat (environ 16 $ d'usage) |
| Installation par place de marché et claude.ai | **Capacité exclue** du périmètre annoncé | Aucune |
| Base Daffût déployée non auditée | **Incertitude documentée** | Autoriser ou non une vérification en lecture seule |
| Fusion de la PR #1, publication d'une release | Hors périmètre de cette finalisation | Accord distinct |

Aucune conformité générale, aucune absence de responsabilité, aucune absence de litige et aucun risque nul ne sont promis.
