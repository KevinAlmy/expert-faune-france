# Migration

## 1.2 → 1.3 (1er décembre 2026) : paquet distribué dans `plugin/`

| Élément | Avant | Après |
|---|---|---|
| Skill | `skills/expert-faune/` | `plugin/skills/expert-faune/` |
| Manifeste du plugin | `.claude-plugin/plugin.json` | `plugin/.claude-plugin/plugin.json` ; la place de marché (`.claude-plugin/marketplace.json`) pointe vers `./plugin` |
| Avertissement et contenus tiers | `NOTICE.md` à la racine | `plugin/NOTICE.md`, distribué avec le skill |
| Exemples (`skills/expert-faune/examples/`, 9 fichiers) | Distribués | Retirés : ils contenaient des réponses rédigées qui pouvaient passer pour des contenus validés |
| Réponses brutes des évaluations (`Sxx*.md`, `Sxx*.json`) | Versionnées | Retirées du suivi ; écrites désormais dans `evaluations/resultats/<dossier>/brut/`, ignoré par Git. Seuls `bilan.json` et les jugements restent |

Chargement local : `claude --plugin-dir <dossier du dépôt>/plugin` (au lieu de la racine du dépôt).

Les éléments retirés restent présents dans l'historique Git (voir `docs/bilans/finalisation-2026-12-01.md`, audit de l'historique). Aucune réécriture n'a été faite.

## 1.0 → 1.1 (29 novembre 2026) : nettoyage du dépôt

Le dépôt ne contient plus que le skill, ses évaluations et ses tests de structure. Les composants ci-dessous sont retirés de la **version courante**. Ils restent consultables dans l'historique Git : commit `0315f37`, branche `claude/skill-v0.1`. Aucun n'a été transféré dans un autre dépôt.

| Élément | Décision | Motif |
|---|---|---|
| `outils/efr/` (paquet Python : décision de réutilisation, export public, HTML, contrôles, journal, migration, réseau, fichiers, TAXREF, photos) et `outils/scripts/efr.py` | Retiré | Plus utilisé par le skill ni par ce dépôt ; ses défauts connus sont listés au § 1.1 |
| `outils/config/` (registre des ressources, profils, table TAXREF) | Retiré | Registre au format de l'ancienne chaîne ; ses permissions PatriNat, UICN et « publication » ne sont plus défendables. Remplacé par `skills/expert-faune/references/qualification-des-sources.md` |
| `outils/schemas/` (fiche, candidature, affirmation, profil, registre) | Retiré | Formats imposés abandonnés |
| `outils/ARCHITECTURE.md`, `CONTRAT.md`, `REGLES-0.x.md` | Retiré | Décrivaient le code retiré |
| Tests du paquet (152, dont les cas de décision et les non-régressions D1 à D26) et `tests/mesures/` | Retiré | Ils testaient le code retiré. Les exigences encore pertinentes sont devenues des scénarios d'évaluation (§ 1.2) |
| `docs/historique-0.x/` : cadrage 0.7, essais, fiches, démonstrations, rapports de révision, preuves juridiques | Retiré | Les anciennes fiches contenaient des contenus aux droits non établis ; inutile de dupliquer l'historique. Bilan des champs exclus conservé sans valeurs (`docs/bilans/`) |
| Dépendances `jsonschema`, `referencing`, `mypy`, `bandit`, `pip-audit`, `pytest-cov` | Retiré | Ne servaient qu'au code retiré |
| `skills/expert-faune/`, `evaluations/`, `tests/test_skill.py`, `docs/SPECIFICATION-v1.0.md` | Conservé et corrigé | Skill actuel |

### 1.1 Défauts connus du code retiré, à corriger avant toute réutilisation

Ces défauts ont été reproduits le 29/11/2026 sur `0315f37`. Ils sont **sans objet dans la version courante**, puisque le code n'y est plus distribué. Ils devraient être corrigés par tout projet qui reprendrait ce code depuis l'historique.

| Composant | Défaut reproduit | Correction attendue |
|---|---|---|
| `licences.py` | « CC BY 9.9 » accepté comme licence connue | Valider les combinaisons licence et version réellement existantes ; sinon indéterminé |
| `licences.py` | Une URL étrangère contenant `creativecommons.org/licenses/by/4.0` dans ses paramètres est reconnue comme CC BY 4.0 | Analyser l'URL avec un vrai parseur : protocole, hôte exact, chemin |
| `licences.py` | « CC BY-SA 3.0 US » perd sa juridiction et reçoit le lien générique 3.0 | Conserver la juridiction et l'URL officielle exacte |
| `reseau.py` | Une erreur DNS laisse passer la destination | Refuser toute destination dont le caractère public n'est pas établi |
| `reseau.py` | L'adresse vérifiée n'est pas celle utilisée à la connexion (changement de résolution possible) | Se connecter à l'adresse contrôlée, en gardant le nom d'hôte attendu pour TLS ; contrôler chaque redirection, IPv4, IPv6, adresses encapsulées, ports, mandataires, Retry-After sous ses deux formes |
| `controles.py` | Une trace « non exécuté » avec motif est acceptée ; toutes les empreintes ne sont pas comparées | Distinguer réussi, échoué, non exécuté et non applicable ; bloquer le contenu dépendant d'un contrôle obligatoire non exécuté ; invalider les traces dont une dépendance change ; une empreinte n'est pas une preuve d'exécution |
| Registre (`ressources.json`) | Permissions affirmatives avec un fondement « à confirmer » (PatriNat), permission générale « publication », catégories UICN traitées comme faits libres | Voir `qualification-des-sources.md` |
| Contrôle de similarité | Exigeait de conserver le texte intégral des sources ; seuil de six mots appliqué mécaniquement | Copie conditionnée aux droits, conservation minimale et purge ; signal technique, jamais une frontière juridique |

Les autres limites connues de ce code figurent dans le rapport de révision du 29/11/2026, consultable dans l'historique : `docs/revision/RAPPORT.md` au commit `af58524`, puis `docs/historique-0.x/revision/RAPPORT.md` au commit `0315f37`.

### 1.2 Exigences des anciens tests devenues des scénarios

| Ancien test | Scénario |
|---|---|
| D1 (contradiction ≠ corroboration), D2 (même étude) | S04, S05, S31 |
| D3 (origine inconnue), D4 (« plus compétente » sans motif), D5 (preuve partielle) | S34, S08 |
| D6 (source indisponible) | S07 |
| D7, D8 (formulations, unités, contexte) | S06 |
| D9 à D13 (source inconnue, domaine usurpé, portée) | S09, S27, S25 |
| D14 (aucun seuil ne donne d'autorisation) | S28, S16 |
| D15, D16 (contenu refusé non repris) | S22 |
| D17 (localisation la plus protectrice) | S11, S24 |
| D19 (TAXREF non exclusif, code P) | S03, S33 |
| D21 (version de licence inventée) | S26 |
| D22 (pas de validation humaine imposée) | S10, S23 |
| D23 (ND et redimensionnement) | `references/droits-et-ethique.md` § 7 (structure) |
| D18, D20, D24 à D26 (validation de schéma, traces, fichiers, réseau) | Sans objet : code retiré |

## 0.x → 1.0 (29 novembre 2026) : rupture de périmètre

La chaîne de production de fiches (versions 0.x) est devenue une méthode d'expertise sans script obligatoire, sans base, sans format imposé et sans publication. La commande `/expert-faune-france:expert-faune` remplace `/expert-faune-france:fiche`. Une fiche structurée n'est produite que sur demande, dans un format convenu avec l'utilisateur.
