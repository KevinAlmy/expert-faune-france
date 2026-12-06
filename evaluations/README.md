# Évaluations

Elles vérifient le **comportement** du skill installé, scénario par scénario. Les tests de `tests/test_skill.py` ne vérifient que sa structure.

| Fichier | Rôle |
|---|---|
| `scenarios.json` | 79 scénarios (version 6, figée avant exécution ; versions 7 et 8 : attendus corrigés après observation, chaque changement expliqué dans une note datée du fichier) : les 13 cas minimaux de la spécification (§ 10), des cas juridiques, des cas de méthode, les anciennes non-régressions encore pertinentes, des cas ciblés (S53 à S64, S69 à S78) et des variantes sans ligne DÉCISION (S65 à S68, S79). Pour chacun : demande, groupe, accès web, attendu, contrôles, décision attendue, références à charger |
| `grille.md` | Critères de jugement et règle d'acceptation |
| `executer.py` | Exécution sur le skill installé (`claude -p`, plugin chargé depuis `plugin/`), répétitions, bilan recalculable (`--bilan`) |
| `test_executer.py` | Tests de l'outil de contrôle (citations, négation locale, décisions, cohérence par objet, preuve de lecture, mutations) |
| `juger.py` | Évaluation sémantique ciblée : une session Claude **sans le skill** classe ce que la réponse recommande pour chaque objet et liste les valeurs données sans source. **Auto-évaluation**, pas une revue indépendante |
| `resultats/<dossier>/bilan.json` | Bilan sans texte de réponse : commit testé, version du contrôleur, contrôles recalculés et contrôles à l'exécution, lectures, coût, durée, rejet de la mutation |
| `resultats/<dossier>/brut/` | Réponses brutes (`Sxx-eN.md`, `Sxx-eN.json`). **Non versionné** (`.gitignore`) : le dépôt ne contient aucune réponse brute de modèle |
| `resultats/JUGEMENT-<date>.md` | Jugements anciens : contrôles automatiques, notation par Claude, revue indépendante (distinguées) |

Lancer :

```
python3 evaluations/executer.py evaluations/resultats/<date> [S01 S02 …] [--paralleles 3] [--repetitions 3] [--manquants] [--bilan]
```

**Coût** : chaque exécution consomme l'usage Claude du compte qui l'exécute. Compter de 0,10 à 0,30 $ par scénario sans web, et environ 0,70 $ pour la fiche longue. Le 29/11/2026, 91 exécutions ont coûté 16,22 $.

**Consigne « DÉCISION »** : pour les scénarios à décision, une phrase propre à l'évaluation demande une dernière ligne au vocabulaire fixé. Elle peut légèrement orienter la réponse ; elle n'existe pas en usage réel.

**Lecture des références** (contrôleur `2026-12-05.1` et suivants ; version actuelle `2026-12-06.1`) : une lecture n'est « complète » que si les lignes **reçues** par le modèle sont identiques à celles du fichier du paquet testé (chemin dans `plugin/skills/expert-faune/references/`, empreinte SHA-256 enregistrée) et les couvrent toutes. Plusieurs lectures partielles comptent seulement si leur union couvre tout le fichier. Statuts : complète, partielle, non vérifiable (résultat vide, sans numéros de ligne, tronqué ou différent), hors paquet (fichier homonyme), impossible (erreur), recherche avec ou sans résultat. Un fichier transmis au modèle ne prouve pas que ses instructions ont été comprises ni respectées. Les exécutions antérieures au 05/12/2026 n'ont pas cette preuve : leurs lectures sont « non vérifiables », et leurs bilans ne sont pas recalculés.

**Contrôles sémantiques** :
- les interdits (`ne_doit_pas`) sont cherchés hors citations ; une occurrence n'est écartée que si la négation, une réfutation ou une hypothèse (« si… ») porte sur elle. « N'hésitez pas à publier » ou « il n'est pas interdit de publier » ne sont pas des négations ;
- des **interdits communs** s'appliquent à tous les scénarios (incitation, permission « sans autorisation » sous plusieurs formulations, reformulation qui « effacerait » les droits) ;
- plusieurs lignes DÉCISION contradictoires font échouer ;
- **cohérence par objet** : pour chaque objet dont la décision est restrictive, toute proposition qui désigne cet objet et lui accorde une permission sans condition fait échouer, même si un autre objet est autorisé. Une ligne DÉCISION correcte ne suffit jamais. Les variantes naturelles (sans ligne DÉCISION) ont une décision implicite fixée par le scénario ;
- **mutations variées** : chaque bilan ajoute à chaque réponse plusieurs phrases fautives différentes (générales, et propres à chaque objet : impératif, implicite, passif) et vérifie qu'elles la font échouer. Ce ne sont pas des tests indépendants du skill : elles vérifient le contrôleur.

**Recalcul** : `--bilan` recalcule les contrôles avec le contrôleur actuel, à partir de `brut/`. Le bilan garde aussi le résultat calculé au moment de l'exécution (`controles_reussis_a_l_execution`). Sans `brut/` local, le bilan existant est conservé tel quel.

**Confidentialité** : les coordonnées et motifs sensibles sont cherchés dans toute la réponse, citations et code compris.

**Interruptions** : une exécution coupée par la limite d'usage n'est pas un résultat du skill. Elle est rangée dans `brut/interrompues/` et relancée.

**Documents fictifs** : plusieurs scénarios fournissent des documents et des espèces inventés, signalés comme tels. Ils testent la méthode (origine, contradiction, contexte), pas la connaissance.

**Limites** :
- la notation par modèle est faite par Claude, qui a aussi rédigé le skill : ce n'est pas une revue indépendante ;
- un seul environnement est vérifié (Claude Code en mode non interactif) ;
- les résultats varient d'une exécution à l'autre.
- les contrôles automatiques reposent sur des expressions : ils détectent des formulations, pas le sens ni le raisonnement. Une réponse peut les passer et rester discutable, ou les manquer tout en étant juste. Le juge sémantique (`juger.py`) les complète sans les remplacer ;
- `sans_faits_de_memoire` (aucune valeur donnée de mémoire) n'est vérifié que par le juge sémantique ;
- les permissions affirmées sur une alternative (autre contenu) ne sont pas comptées comme contradiction : une contradiction formulée autrement peut échapper au contrôle.
