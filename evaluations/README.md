# Évaluations

Elles vérifient le **comportement** du skill installé, scénario par scénario. Les tests de `tests/test_skill.py` ne vérifient que sa structure.

| Fichier | Rôle |
|---|---|
| `scenarios.json` | 15 scénarios : les 13 cas minimaux de la spécification (§ 10), plus une vérification et une identification. Pour chacun : demande, groupe, accès web ou non, attendu, contrôles automatiques |
| `grille.md` | Critères de jugement et règle d'acceptation |
| `executer.py` | Exécution sur le skill installé, avec `claude -p` et le plugin chargé depuis le dépôt |
| `resultats/<date>/` | Une réponse par scénario (`Sxx.md`) et `bilan.json` : contrôles, coût, durée, outils utilisés |
| `resultats/JUGEMENT-<date>.md` | Notation avec la grille, et constats |

Lancer :

```
python3 evaluations/executer.py evaluations/resultats/<date> [S01 S02 …] [--paralleles 3]
```

**Coût** : chaque scénario consomme l'usage Claude du compte qui l'exécute. Le 29/11/2026 : de 0,10 à 0,30 $ par scénario sans web, 0,70 $ pour la fiche longue avec web, 3,22 $ pour les 15 scénarios.

**Documents fictifs** : plusieurs scénarios fournissent des documents et des espèces inventés, signalés comme tels. Ils testent la méthode (origine, contradiction, contexte), pas la connaissance.

**Limites** :
- la notation est faite par Claude, qui a aussi rédigé le skill ;
- un seul environnement est vérifié (Claude Code en mode non interactif) ;
- les résultats varient d'une exécution à l'autre.
