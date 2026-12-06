# Bilan de la révision 1.5 — 6 décembre 2026

Version candidate 1.5.0, **non publiée**. La pull request #1 n'est pas fusionnée. Aucune release n'est publiée, la visibilité du dépôt n'a pas été modifiée et l'historique n'est pas réécrit. Ce bilan ne déclare ni que le skill est meilleur, ni une conformité juridique, ni une absence de risque : il rapporte ce qui a été mesuré.

## 1. Diagnostic

Point de départ : commit `6ca5d62` (version 1.4.0). Les deux essais comparatifs rapportés (agents ChatGPT, commit `8034de3`) sont **exploratoires** : une réponse par condition, recherches différentes, relecture non aveugle. Ils n'ont pas été reproduits tels quels ; leurs constats ont servi à construire les questions C03, C11 et C12 du protocole.

| Constat | Déjà présent en 1.4 ? | Nature | Suite donnée |
|---|---|---|---|
| Meilleure présentation du contexte et des limites | Oui | — | Conservé |
| Fourchettes différentes omises au lieu d'être expliquées | **Partiellement** : `methode.md` § 5 demandait de comparer les contextes, mais la règle 1.4 « omettre ce qui n'est pas vérifié » poussait à supprimer une valeur pourtant attribuée à une source consultée | **Instruction** (tension entre deux règles) | Règle 5 de `SKILL.md` et § 5 de `methode.md` : expliquer les différences ; ne jamais fusionner, voter à la majorité ni tout supprimer ; une valeur attribuée et contextualisée reste utile ; stades de reproduction distingués |
| Restriction de l'OEC repérée | Oui (lecture des mentions de chaque source) | — | Conservé |
| Usages « établis » malgré des conditions de canal non récupérées | **Oui** : « condition essentielle inconnue = non établi » existait | **Application** par le modèle ; instruction peu précise sur ce qui est « déterminant » | Une inconnue n'est « non déterminante » qu'avec une explication et un fondement vérifié ; une condition inconnue n'est pas une obligation « à satisfaire plus tard » |
| Adaptation CC BY-SA de Wikipédia identifiée mais non exploitée | **Partiellement** : l'abstention ciblée demandait une alternative, sans exiger de la proposer concrètement | **Instruction** | « Alternative avant l'omission » : proposer concrètement le contenu réutilisable, avec ses obligations ; règle 6 de `SKILL.md` |
| Aucun essai n'établit les droits d'une alimentation répétée | Oui (cumul, conditions de canal) | **Limite** de l'environnement et des sources (conditions non lues) | Fiche de décision par contenu ; profondeur « catalogue » dans `formats.md` |
| Lien affirmation–preuve insuffisant | **Partiellement** (`methode.md` § 4) : pas de passage, pas de niveau de lecture | **Instruction** | Règles 2 et 4 de `SKILL.md` ; passage, niveau de lecture, « une référence ne couvre que ce qu'elle dit » |
| Extrait de recherche traité comme une lecture | Non distingué | **Instruction** | Niveau « extrait de résultat de recherche » ; sans contexte, l'élément reste non confirmé |
| Recherche peu guidée selon la question | Tableau par domaine, sans erreurs fréquentes ni alternatives | **Instruction** | Huit parcours dans `sources.md`, avec règle d'arrêt |
| Étiquettes scientifiques nombreuses (« établie » laissait penser « vraie ») | Six états | **Instruction** | Cinq états : documentée, corroborée, contextuelle, discutée, non confirmée ; « documentée » n'est pas « vraie » |
| Pas de contrôle final concret | Non | **Instruction** | « Contrôle avant de répondre » : corriger la réponse, pas seulement ajouter une réserve |
| Réponse longue pour une question simple | Partiellement (`formats.md`) | **Instruction** | Profondeur selon la demande ; réponse d'abord |

**Environnement** : beaucoup de sites renvoient 403 aux outils de lecture web de cet environnement (INPN, Légifrance notamment). Les réponses doivent alors chercher une autre voie : c'est une limite de l'environnement, pas une règle du skill.

**Tension non résolue** : la règle 1.4 « aucune valeur de mémoire comme réponse » a été maintenue (demande explicite antérieure). Sans accès au web, elle conduit à ne pas donner même un nom scientifique très stable. Elle n'est pas assouplie silencieusement ; elle est signalée ici pour décision.
