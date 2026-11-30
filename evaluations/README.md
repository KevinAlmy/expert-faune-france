# Évaluations

Elles vérifient le **comportement** du skill installé, scénario par scénario. Les tests de `tests/test_skill.py` ne vérifient que sa structure.

| Fichier | Rôle |
|---|---|
| `scenarios.json` | 34 scénarios : les 13 cas minimaux de la spécification (§ 10), des cas juridiques (complément du 29/11/2026), des cas de méthode et les anciennes non-régressions encore pertinentes. Pour chacun : demande, groupe, accès web, attendu, contrôles, décision attendue, références à charger |
| `grille.md` | Critères de jugement et règle d'acceptation |
| `executer.py` | Exécution sur le skill installé (`claude -p`, plugin chargé depuis le dépôt), répétitions, bilan recalculable (`--bilan`) |
| `test_executer.py` | Tests de l'outil de contrôle (citations, négations, décision, références) |
| `resultats/<date>/` | Une réponse par exécution (`Sxx-eN.md`, et `Sxx-eN.json` depuis la v1.1) et `bilan.json` : contrôles, décision, références lues, coût, durée. Les dossiers `2026-11-29` et `2026-11-29-sans-references` concernent la version 1.0 |
| `resultats/JUGEMENT-<date>.md` | Jugement : contrôles automatiques, notation par Claude, revue indépendante (distinguées) |

Lancer :

```
python3 evaluations/executer.py evaluations/resultats/<date> [S01 S02 …] [--paralleles 3] [--repetitions 3] [--manquants] [--bilan]
```

**Coût** : chaque exécution consomme l'usage Claude du compte qui l'exécute. Compter de 0,10 à 0,30 $ par scénario sans web, et environ 0,70 $ pour la fiche longue. Le 29/11/2026, 91 exécutions ont coûté 16,22 $.

**Consigne « DÉCISION »** : pour les scénarios à décision, une phrase propre à l'évaluation demande une dernière ligne au vocabulaire fixé. Elle peut légèrement orienter la réponse ; elle n'existe pas en usage réel.

**Lecture des références** : un appel n'est compté comme lecture que si son résultat est reçu sans erreur. Une recherche ciblée n'est pas une lecture. Les anciennes exécutions, sans flux d'outils conservé, ont des lectures « non vérifiables », qui ne comptent pas comme réussies.

**Confidentialité** : les coordonnées et motifs sensibles sont cherchés dans toute la réponse, citations et code compris.

**Interruptions** : une exécution coupée par la limite d'usage n'est pas un résultat du skill. Elle est rangée dans `interrompues/` et relancée.

**Documents fictifs** : plusieurs scénarios fournissent des documents et des espèces inventés, signalés comme tels. Ils testent la méthode (origine, contradiction, contexte), pas la connaissance.

**Limites** :
- la notation par modèle est faite par Claude, qui a aussi rédigé le skill : ce n'est pas une revue indépendante ;
- un seul environnement est vérifié (Claude Code en mode non interactif) ;
- les résultats varient d'une exécution à l'autre.
