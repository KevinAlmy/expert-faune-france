# Bilan de la révision 1.4 — 5 décembre 2026

Version candidate 1.4.0, **non publiée**. La pull request #1 n'est pas fusionnée. Aucune release n'est publiée et l'historique n'est pas réécrit. Ce bilan ne déclare ni conformité juridique, ni absence de risque.

Principe de la révision : **une réponse partielle vérifiée vaut mieux qu'une réponse complète contenant des éléments non vérifiés.**

## 1. Commits et fichiers modifiés

- Point de départ : `751ba8a`.
- Scénarios figés avant toute exécution : `99f340b`.
- Commit final : voir § 9.

| Fichier | Modification |
|---|---|
| `plugin/skills/expert-faune/SKILL.md` | Réécrit. Aucune valeur de mémoire donnée comme réponse ; chaque élément examiné séparément ; abstention ciblée ; registre distinct d'une consultation ; trois dimensions d'étiquettes ; condition essentielle inconnue = « non établi » ; méthode en 6 étapes |
| `references/droits-et-ethique.md` | Consultation requalifiée ; quatre distinctions (information vérifiée, licence vérifiée, autorisation de publier, hypothèse d'exercice) ; licence lue et droits de tiers ; statut des textes légaux ; directive 2019/790 art. 4 lue ; ND selon CC BY-ND 4.0 ; fait isolé ; reformulation ; niveaux de preuve |
| `references/qualification-des-sources.md` | Registre = vérification antérieure datée ; « licence lue » définie ; « consultation ponctuelle » remplacée (TAXREF, GBIF) ; faits de Wikipédia : droit de les rapporter ≠ exactitude |
| `references/sources.md` | Statut des textes de loi mis à jour |
| `references/formats.md` | Rubrique, valeur ou média non vérifié : omis et signalé dans « Lacunes » |
| `README.md` | Méthode en 6 étapes ; aucune valeur de mémoire sans accès aux sources |
| `plugin/.claude-plugin/plugin.json` | Version 1.4.0 |
| `evaluations/executer.py` | Contrôleur `2026-12-05.1` : cohérence par objet, preuve de lecture par le contenu, empreintes, mutations variées |
| `evaluations/juger.py` | Nouveau : évaluation sémantique ciblée (auto-évaluation) |
| `evaluations/test_executer.py`, `tests/test_skill.py` | Tests de non-régression (§ 3) |
| `evaluations/scenarios.json` | Version 6 : 79 scénarios |
| `evaluations/README.md`, `CHANGELOG.md` | Documentation |
| `docs/bilans/finalisation-2026-12-01.md` | Marqué historique ; affirmation « sans effet sur le périmètre » corrigée |
