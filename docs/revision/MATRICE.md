# Matrice de révision — 29 novembre 2026

Ce document fait l'inventaire vérifiable de la révision. Chaque ligne relie une exigence à son implémentation, à sa preuve exécutable, à l'écart constaté avant la révision et au test qui empêche le retour du défaut.

**Statuts** : *confirmé puis corrigé* (défaut reproduit avant correction) ; *déjà corrigé* ; *non reproductible* ; *contesté* (désaccord motivé) ; *écart restant* (non corrigé, voir `RAPPORT.md`, § Limites).

## 0. Précautions sur les entrées de la revue

- **Rapport de contre-analyse non reçu.** Le rapport rédigé par ChatGPT n'a pas été transmis dans la conversation. Les constats ci-dessous viennent de la demande de révision elle-même. Chacun a été reproduit sur le code d'avant la révision (`reproduction-avant.json`, 27 constats, tous confirmés).
- **Les 9 tests non exécutables du dossier transmis ne sont pas 9 défauts.** Ils dépendaient d'exemples (`tests/cas/`, fiches d'essai) absents du dossier `02-CODE-DU-SKILL.md`. Dans le dépôt, avec les exemples, tous ces tests s'exécutent.
- **Preuve exécutable.** Chaque preuve est un test de la suite (`./ci.sh`, 152 tests au 29/11/2026) ou un fichier produit par la démonstration (`docs/demonstration/`).

## 1. Défauts reproduits (D1 à D26)

| Id | Constat avant révision | Implémentation | Preuve (test) | Statut |
|---|---|---|---|---|
| D1 | Une source contraire comptait comme corroboration | `preuves._classes`, `_incompatibles` | `test_D1_une_source_contraire_ne_corrobore_pas` | confirmé puis corrigé |
| D2 | Deux formulations d'une même étude comptaient pour deux origines | `affirmations.cle_origine` (DOI, ou premier auteur et année) | `test_D2_…`, `test_D2b_meme_doi_par_deux_portails` | confirmé puis corrigé |
| D3 | Une référence non renseignée était prise pour une preuve d'indépendance | `affirmations.reference_identifiee` | `test_D3_…` | confirmé puis corrigé |
| D4 | `plus_competente` sans justification l'emportait sur une source primaire | `preuves` : +2 seulement avec `justification_competence` | `test_D4_…` | confirmé puis corrigé |
| D5 | Une preuve partielle était retenue comme établie | `valeur_soutenue` | `test_D5_…` | confirmé puis corrigé |
| D6 | Une source indisponible faisait ignorer de nouvelles preuves | `preuves._valeur_effective`, historique par contexte | `test_D6_…` | confirmé puis corrigé |
| D7 | Deux formulations textuelles étaient comptées comme une contradiction | valeurs textuelles traitées comme formulations | `test_D7_…` | confirmé puis corrigé |
| D8 | Unités non rapprochées (90 mm et 9 cm) | `contextes.mesure`, `Mesure.equivalente` | `test_D8_unites_normalisees`, `test_contextes_equivalents_normalises` | confirmé puis corrigé |
| D9 | Une source inconnue était rattachée à « literature » et autorisée | `registre.resoudre` : hôte, chemin, DOI ; sinon indéterminé | `test_D9_…` | confirmé puis corrigé |
| D10 | Le mot « revue » suffisait à faire une publication | idem, sans mot-clé | `test_D10_…` | confirmé puis corrigé |
| D11 | Un domaine usurpé était reconnu comme Wikipédia | correspondance exacte d'hôte, frontière au point | `test_D11_domaine_usurpe`, `test_securite.py` | confirmé puis corrigé |
| D12 | Une portée absente était remplacée par la première portée | portée absente → indéterminé | `test_D12_…` | confirmé puis corrigé |
| D13 | Un identifiant explicite incohérent avec l'hôte était accepté | contrôle de cohérence dans `registre.resoudre` | `test_D13_…` | confirmé puis corrigé |
| D14 | Un prélèvement sous droits réservés était autorisé sous un seuil | aucun seuil n'autorise ; `journal.alertes` signale seulement | `test_D14_…` | confirmé puis corrigé |
| D15 | Un contenu refusé restait dans l'export JSON | `publication.export_public`, `verifier_export_public` | `test_D15_…`, `test_publication.py` | confirmé puis corrigé |
| D16 | Une ancienne synthèse restait après migration d'une valeur refusée | `publication.recalculer` efface les états dérivés | `test_D16_…` | confirmé puis corrigé |
| D17 | Avec une règle incertaine, le premier grain de la liste était gardé | grain le plus protecteur ; incertain → masqué | `test_D17_…`, `test_grain_le_plus_protecteur_quel_que_soit_l_ordre` | confirmé puis corrigé |
| D18 | Sans `jsonschema`, la validation se réduisait aux champs obligatoires et réussissait | `schemas` lève `ErreurDependance` | `test_D18_…` | confirmé puis corrigé |
| D19a | TAXREF sans statut excluait malgré une preuve alternative | `admission` : preuves alternatives examinées | `test_D19_…` | confirmé puis corrigé |
| D19b | Le code P était traduit en origine indigène | `config/taxref-v18.json` : plus d'origine pour P | `test_D19b_…` | confirmé puis corrigé |
| D20 | Un contrôle sur zéro affirmation était accepté comme preuve | `controles.verifier_traces` : statut « vide » bloquant | `test_D20_…` | confirmé puis corrigé |
| D21 | Une version de licence était inventée (4.0) | `licences.Licence.url` seulement si la version est connue | `test_D21_…` | confirmé puis corrigé |
| D22 | La validation humaine des photos était réintroduite | `diffusion.decider_photo`, `SKILL.md` règle 1 | `test_D22_…` | confirmé puis corrigé |
| D23 | La licence ND était présentée comme interdisant tout redimensionnement | `sources.md` (CC 4.0 §2(a)(4)) | `test_D23_…` | confirmé puis corrigé |
| D24 | `migrer.py` écrasait la fiche fournie par défaut | `cli` : `--sortie` obligatoire et différent de l'entrée | `test_D24_…` | confirmé puis corrigé |
| D25 | Un dossier de sortie existant était remplacé | `fichiers.nouveau_dossier_sortie` | `test_D25_…` | confirmé puis corrigé |
| D26 | Téléchargements sans limite de taille ni contrôle des redirections | `reseau.obtenir` | `test_D26_…`, `test_securite.py` | confirmé puis corrigé |

### Défauts trouvés pendant la révision

| Constat | Correction | Test |
|---|---|---|
| Après filtrage des affirmations refusées, les chemins des attributions de l'export ne correspondaient plus | `export_public` reconstruit les obligations après filtrage | `test_publication.py` (attributions après filtrage) |
| `mesurer.py` comptait comme une seule fiche des exports portant tous le même nom de fichier | indexation par identifiant de fiche | `test_mesurer_ne_confond_pas_deux_fichiers_de_meme_nom` |
| Fiche Lucane : 3 reprises textuelles de Wikipédia (ponte, nymphose, défense) | valeurs réécrites dans `docs/essais-10/lucane.json` ; la publication était refusée par le contrôle | démonstration : 14/14 publiées après correction |

## 2. Alignement avec les exigences de Daffût

Référentiel : `CLAUDE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/QUALITE-ET-TESTS.md` et `docs/CI-CD.md` du dépôt `KevinAlmy/Aplication-photo`. Les exigences propres à une application (Tamagui, RLS, EAS, OTA, TalkBack) sont signalées « sans objet » pour un skill sans état.

| Exigence Daffût | Implémentation dans le skill | Preuve | Écart | Correction ou suite |
|---|---|---|---|---|
| Lisible, factorisé, séparation des responsabilités | Couches du paquet `efr` : bases, configuration, règles pures, export, intégrations, orchestration (`docs/ARCHITECTURE.md`) | `mypy` sur 25 fichiers ; aucun accès réseau ni écriture hors `reseau` et `fichiers` | — | — |
| Pas de duplication | Un seul parcours des affirmations (`affirmations.py`), une seule commande (`scripts/efr.py`) | 8 scripts remplacés | — | — |
| Typage strict | `mypy` dans `./ci.sh` | « no issues found in 25 source files » | Mode `strict` non activé | piste d'optimisation |
| Erreurs et cas limites explicites | Hiérarchie `erreurs.py` (Panne, Limitation, Refus, Absence, Interdit…) ; état « indéterminé » partout | `test_securite.py`, `test_integrations.py` | — | — |
| Aucune dépendance nouvelle sans justification | `jsonschema` et `referencing` seulement (validation obligatoire) ; outils de dev séparés | `requirements.txt`, `pip-audit` | — | — |
| Décisions consignées | `reference/decisions.md`, `docs/cadrage-v0.7.md` § 0 items 8 et 9, `CHANGELOG.md` | — | — | — |
| TDD, un test par défaut | 152 tests, dont D1 à D26 et les défauts trouvés pendant la révision | `./ci.sh` | — | — |
| Couverture mesurée, seuils bloquants qui ne font que monter | `tests/outils/seuils_couverture.py` : seuils par module, total 85 % | total 86,2 % ; tous les seuils respectés | `cli.py` (67 %) sans seuil par module | ajouter un seuil quand des tests de commandes s'ajoutent |
| Une commande avant toute PR | `./ci.sh` (format, lint, typage, registre, tests, couverture, bandit, pip-audit, plugin) | sortie du 29/11/2026 : « contrôle complet réussi » | — | — |
| CI reproductible | Workflow sur Python 3.10 et 3.12, actions épinglées par SHA, `permissions: contents: read`, `persist-credentials: false` | `.github/workflows/tests.yml` | Non encore exécuté sur GitHub pour ce commit | à vérifier sur la PR |
| Dépendances surveillées | `dependabot.yml` (pip hebdomadaire, actions mensuelle) ; `pip-audit` dans la CI | « No known vulnerabilities found » | — | — |
| Aucun secret | Aucun secret requis ; aucun dans le dépôt | revue des fichiers | — | — |
| Entrées validées | Schémas obligatoires pour fiche, profil, registre ; URL vérifiées | `test_schemas.py`, `test_securite.py` | — | — |
| Transport HTTPS obligatoire | `reseau.verifier_url` : HTTPS seulement, IP internes refusées, redirections revérifiées | `test_securite.py` | — | — |
| Aucune donnée sensible (coordonnées, EXIF) | Export sans clés de localisation ; plafond de grain ; photos sans métadonnées de lieu | `test_publication.py`, D17 | Le nettoyage EXIF du fichier image n'est pas fait : le skill ne copie pas l'image, il remet un lien | à la charge de l'outil qui télécharge l'image (`docs/CONTRAT.md`) |
| Impact RGPD évalué | Aucune donnée personnelle collectée ; auteurs de photos cités comme exigé par la licence | `SKILL.md`, `sources.md` | Pas de document RGPD dédié | court paragraphe à ajouter si le skill est publié |
| Moindre privilège | Le skill n'écrit que dans un dossier neuf ; workflow en lecture seule | D24, D25 | — | — |
| Écritures atomiques | `fichiers.ecrire_atomique` (fichier temporaire puis `os.replace`) ; liens symboliques refusés | `test_securite.py` | — | — |
| Performance mesurée | Temps par étape mesurés (démonstration) ; tests en 1,1 s | `docs/demonstration/bilan.json` | Mesures sur un seul environnement | voir `RAPPORT.md` § 5 |
| Sobriété | Pas de service ni de base ; TAXREF téléchargé une fois et vérifié par empreinte | `taxref.telecharger` | Export public volumineux (≈ 0,5 Mo indenté pour le hérisson) | piste : export compact |
| Distinguer livré, prévu, vérifié, non vérifié | `RAPPORT.md` | — | — | — |
| Style Tamagui, `strings.ts`, accessibilité mobile, RLS, EAS, OTA | Sans objet (skill Python sans interface mobile) | — | — | — |
| Accessibilité de la page HTML | HTML sémantique, valeurs échappées | `test_publication.py` | Contraste et lecteur d'écran non testés | piste d'optimisation |
