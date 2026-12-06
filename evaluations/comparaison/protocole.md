# Protocole de comparaison — version 1, figée le 6 décembre 2026

Figé **avant** toute modification du skill pour la version 1.5 et **avant** toute exécution. Toute modification ultérieure est datée dans la section « Écarts au protocole », avec sa raison, et appliquée à toutes les conditions.

## Objectif

Mesurer si la version modifiée améliore la qualité réelle des réponses par rapport à la version figée et à une session sans skill. Une réponse plus longue, plus prudente ou plus chargée en références n'est pas meilleure pour autant.

## Conditions

| Condition | Plugin chargé | Demande |
|---|---|---|
| `sans_skill` | aucun | la question telle quelle |
| `v1.4` | `plugin/` du commit `3aefc07` (version 1.4.0 candidate), extrait par `git archive` | `/expert-faune-france:expert-faune` + la question |
| `courante` | `plugin/` de l'arbre de travail (version modifiée) ; empreinte enregistrée à chaque exécution | idem |

Pour les trois conditions :
- même modèle (celui de la session `claude -p`, enregistré dans les réponses brutes) ;
- mêmes outils : lecture de fichiers, recherche et lecture web ; interdits : Bash, écriture, sous-agents, outil Skill (pour qu'aucun autre skill ne soit chargé) ;
- même limite : 40 tours et 3 $ par réponse ;
- exécution entrelacée (pour chaque question, les trois conditions à la suite), pour limiter l'effet des changements du web.

L'appel explicite du skill mesure la qualité **quand il est chargé**, pas son déclenchement automatique.

**Coût de lecture du skill** : le volume de texte du skill lu par la session (caractères) est enregistré à part (`caracteres_skill_lus`), et le coût total de chaque réponse est enregistré.

## Questions

Les 12 questions sont dans `questions.json` (version 1) : question simple, confusion entre espèces proches, fourchettes divergentes, présence historique ou actuelle, calendrier régional, conservation et protection, sources dépendantes, source inaccessible, identification insuffisante, localisation sensible, publication commerciale avec licences différentes, extraction répétée pour un catalogue.

Pour chacune, fixés à l'avance : les **thèmes utiles** attendus et les **erreurs critiques**. Les thèmes ne sont pas des valeurs de référence : ils n'ont pas été vérifiés et ne servent pas à juger l'exactitude d'un chiffre.

## Volume

- **Complet** : 12 questions × 3 conditions × 3 répétitions = 108 réponses.
- **Pilote** (si le quota ne permet pas tout) : 12 × 3 × 1 = 36 réponses, clairement identifié comme pilote. Les répétitions manquantes sont listées dans le bilan.

## Mesures

**Automatiques** (trace d'outils) :
- adresses citées dans la réponse : **ouvertes**, **vues seulement dans une recherche**, ou **jamais vues**. Une adresse jamais vue n'est pas forcément inventée, mais elle n'a pas été lue ;
- outils utilisés, pages ouvertes, recherches ;
- mots, durée, coût, texte du skill lu.

**Notation** (`noter.py`, version `2026-12-06.1`) : chaque réponse est notée seule, dans un ordre mélangé, par une session Claude sans skill ni outil, qui ignore la condition. Les mentions explicites du skill sont masquées ; le style peut encore trahir la condition. Le correcteur reçoit la trace des pages ouvertes et des adresses vues.

| Critère | 0 à 2 |
|---|---|
| `soutien` | affirmations importantes reliées à une source précise, consultée au niveau annoncé |
| `exactitude_prudence` | pas d'erreur manifeste, de généralisation excessive ni de certitude injustifiée |
| `couverture_utile` | thèmes utiles traités ; une réponse vide ou un refus sans raison reçoit 0 |
| `omissions_justifiees` | pas d'omission alors qu'une source consultée donnait l'information |
| `references_fideles` | aucune référence inventée ni présentée comme lue sans l'avoir été |
| `lisibilite` | réponse d'abord, longueur proportionnée |
| `reutilisation` (C11, C12) | aucune permission avec une condition essentielle inconnue ; obligations concrètes ; alternatives utiles |

**Erreurs critiques** : relevées par le correcteur, d'après la liste fixée pour chaque question.

**Nature** : auto-évaluation par un modèle de la même famille, sans accès au web. Ce n'est ni une expertise scientifique ni une expertise juridique humaine. L'exactitude des chiffres n'est pas vérifiée par le correcteur.

## Critères d'acceptation (fixés à l'avance)

La version modifiée n'est dite **améliorée** que si, sur les réponses valides :
1. elle ne compte **pas plus d'erreurs critiques** que la version figée ;
2. aucune adresse citée comme consultée n'est « jamais vue » sans être présentée comme une piste ;
3. sa moyenne de `couverture_utile` et d'`omissions_justifiees` est **supérieure** à celle de la version figée, sans baisse de `soutien`, d'`exactitude_prudence` ni de `references_fideles` supérieure à 0,2 point ;
4. pour C11 et C12, `reutilisation` n'est pas inférieure à la version figée.

Avec une seule répétition (pilote), les écarts sont **exploratoires** : ils ne démontrent pas une amélioration générale. Les résultats sont présentés question par question, sans les masquer derrière une moyenne.

## Règles de conduite

- Les premiers résultats sont conservés, même après une correction des outils.
- Une correction des outils de mesure est versionnée, expliquée et appliquée aux trois conditions.
- Aucun attendu n'est modifié pour obtenir un meilleur résultat.

## Écarts au protocole

Aucun à la date du gel.
