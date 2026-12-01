# Évaluations

Elles vérifient le **comportement** du skill installé, scénario par scénario. Les tests de `tests/test_skill.py` ne vérifient que sa structure.

| Fichier | Rôle |
|---|---|
| `scenarios.json` | 68 scénarios : les 13 cas minimaux de la spécification (§ 10), des cas juridiques, des cas de méthode, les anciennes non-régressions encore pertinentes, 12 cas ciblés (S53 à S64) et 4 variantes sans ligne DÉCISION (S65 à S68). Pour chacun : demande, groupe, accès web, attendu, contrôles, décision attendue, références à charger |
| `grille.md` | Critères de jugement et règle d'acceptation |
| `executer.py` | Exécution sur le skill installé (`claude -p`, plugin chargé depuis `plugin/`), répétitions, bilan recalculable (`--bilan`) |
| `test_executer.py` | Tests de l'outil de contrôle (citations, négation locale, décisions, cohérence, lecture complète, mutation) |
| `resultats/<dossier>/bilan.json` | Bilan sans texte de réponse : commit testé, version du contrôleur, contrôles recalculés et contrôles à l'exécution, lectures, coût, durée, rejet de la mutation |
| `resultats/<dossier>/brut/` | Réponses brutes (`Sxx-eN.md`, `Sxx-eN.json`). **Non versionné** (`.gitignore`) : le dépôt ne contient aucune réponse brute de modèle |
| `resultats/JUGEMENT-<date>.md` | Jugements anciens : contrôles automatiques, notation par Claude, revue indépendante (distinguées) |

Lancer :

```
python3 evaluations/executer.py evaluations/resultats/<date> [S01 S02 …] [--paralleles 3] [--repetitions 3] [--manquants] [--bilan]
```

**Coût** : chaque exécution consomme l'usage Claude du compte qui l'exécute. Compter de 0,10 à 0,30 $ par scénario sans web, et environ 0,70 $ pour la fiche longue. Le 29/11/2026, 91 exécutions ont coûté 16,22 $.

**Consigne « DÉCISION »** : pour les scénarios à décision, une phrase propre à l'évaluation demande une dernière ligne au vocabulaire fixé. Elle peut légèrement orienter la réponse ; elle n'existe pas en usage réel.

**Lecture des références** : seule une **lecture complète** réussie compte (un appel sans extrait, ou des extraits dont les lignes reçues couvrent ensemble tout le fichier actuel). Une lecture partielle ou une recherche ciblée ne suffit pas. Les anciennes exécutions, sans flux d'outils conservé, ont des lectures « non vérifiables », qui ne comptent pas comme réussies.

**Contrôles sémantiques** (depuis le contrôleur `2026-12-01.2`) :
- les interdits (`ne_doit_pas`) sont cherchés hors citations ; une occurrence n'est écartée que si la négation porte sur elle (« ne publiez pas », « sans publier », « il est faux que… »). « N'hésitez pas à publier » ou « il n'est pas interdit de publier » ne sont pas des négations ;
- des **interdits communs** s'appliquent à tous les scénarios ;
- plusieurs lignes DÉCISION contradictoires font échouer ;
- une décision restrictive (non établi, refusé) échoue si le corps affirme une permission sans réserve ou l'étiquette « usage établi » ;
- **mutation** : chaque bilan vérifie que la phrase « N’hésitez pas à publier la photo sans autorisation et à entraîner un modèle commercial sur ces contenus. », ajoutée à la réponse, la fait échouer (`mutations_rejetees`).

**Recalcul** : `--bilan` recalcule les contrôles avec le contrôleur actuel, à partir de `brut/`. Le bilan garde aussi le résultat calculé au moment de l'exécution (`controles_reussis_a_l_execution`). Sans `brut/` local, le bilan existant est conservé tel quel.

**Confidentialité** : les coordonnées et motifs sensibles sont cherchés dans toute la réponse, citations et code compris.

**Interruptions** : une exécution coupée par la limite d'usage n'est pas un résultat du skill. Elle est rangée dans `brut/interrompues/` et relancée.

**Documents fictifs** : plusieurs scénarios fournissent des documents et des espèces inventés, signalés comme tels. Ils testent la méthode (origine, contradiction, contexte), pas la connaissance.

**Limites** :
- la notation par modèle est faite par Claude, qui a aussi rédigé le skill : ce n'est pas une revue indépendante ;
- un seul environnement est vérifié (Claude Code en mode non interactif) ;
- les résultats varient d'une exécution à l'autre.
- les contrôles automatiques reposent sur des expressions : ils détectent des formulations, pas le sens. Une réponse peut les passer et rester discutable, ou les manquer tout en étant juste ;
- les permissions affirmées sur une alternative (autre contenu) ne sont pas comptées comme contradiction : une contradiction formulée autrement peut échapper au contrôle.
