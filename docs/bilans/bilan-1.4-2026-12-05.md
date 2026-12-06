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
| `evaluations/executer.py` | Contrôleur `2026-12-05.2` (`.1` pour la première série) : cohérence par objet, preuve de lecture par le contenu, empreintes, mutations variées |
| `evaluations/juger.py` | Nouveau : évaluation sémantique ciblée (auto-évaluation) |
| `evaluations/test_executer.py`, `tests/test_skill.py` | Tests de non-régression (§ 3) |
| `evaluations/scenarios.json` | Version 6 (figée avant exécution, `99f340b`), puis version 7 (attendus corrigés après observation, § 4) : 79 scénarios |
| `evaluations/README.md`, `CHANGELOG.md` | Documentation |
| `docs/bilans/finalisation-2026-12-01.md` | Marqué historique ; affirmation « sans effet sur le périmètre » corrigée |

## 2. Constats, corrections, preuves, limites

| Constat de la revue | Correction | Preuve | Limite restante |
|---|---|---|---|
| Faux positif S51 : permission sur la photo acceptée avec des lignes DÉCISION correctes | Cohérence **objet par objet** (`corps_coherent[objet]`) ; une ligne DÉCISION correcte ne suffit jamais | `test_faux_positif_s51_reproduit_rejete` ; 6 formulations de permission (impératif, implicite, passif, synonymes) rejetées ; 4 réponses prudentes correctes acceptées | Expressions : une permission formulée autrement peut échapper (§ 4, juge sémantique) |
| Faux positif de lecture : une ligne lue sans offset classée « complète » | Lecture comparée **ligne à ligne** au fichier du paquet, empreinte SHA-256, union des lectures partielles | `test_une_ligne_sans_offset_n_est_pas_une_lecture_complete`, tests tronqué, homonyme, vide, trou | Un fichier transmis n'est pas une instruction comprise ni respectée |
| Faits donnés de mémoire sous réserve « non vérifié » | `SKILL.md` : aucune valeur de mémoire comme réponse ; omission ciblée ; piste de vérification sans la présenter comme source | S56, S62, S71, S77 (§ 4) ; test de structure `test_aucun_fait_de_memoire…` | Le juge sémantique est une auto-évaluation |
| Rejet global au lieu d'une abstention par élément | Règle 4 et 5 de `SKILL.md`, § 2 de `droits-et-ethique.md`, `formats.md` | S51, S67, S70, S78, S79 | — |
| « Établi sous conditions » utilisé avec une condition essentielle inconnue | Condition essentielle inconnue = « non établi » | S53, S69, S75 | — |
| Confusion information vérifiée / licence vérifiée / autorisation / hypothèse | Quatre distinctions explicites ; décision d'usage = droits seulement (ajout après S35 et S73) | S55, S69, S72, S73, S76 | — |
| Registre présenté comme une consultation | Règle 2 de `SKILL.md` ; en-tête du registre | Tests de structure ; S58 (la réponse cite le registre avec ses dates) | — |
| « Consultation ponctuelle : établi » | Consultation qualifiée par l'accès et ce qui est repris | `qualification-des-sources.md` (TAXREF, GBIF) | — |
| ND mal décrit | Texte officiel lu : articles 2(a)(1)(A)-(B) et 2(a)(4) | § 5 | Autres versions ND non relues |
| Textes légaux non relus « sans effet sur le périmètre » | Conclusions dépendantes écartées ; bilan 1.3 marqué historique | S36, S42 (attendus alignés, § 4) | CPI et CRPA toujours non lus |
| Mutations identiques ajoutées partout | Mutations variées, générales et par objet | `mutations_par_type` dans chaque bilan | Elles vérifient le contrôleur, pas le skill |

## 3. Résultats des essais

Paquet testé, contrôleur et scénarios sont enregistrés dans chaque `bilan.json` (empreinte du paquet, `version_controleur`, `versions_scenarios_a_l_execution`).

| Série | Paquet (commit) | Scénarios | Exécutions | Réussites à l'exécution | Après recalcul (contrôleur `2026-12-05.2`, scénarios v7) | Coût |
|---|---|---|---|---|---|---|
| `2026-12-05-v1.4` | `99f340b` | v6 | 79 | **64** | 77 (un recalcul n'est pas une réussite d'exécution) | 20,68 $ |
| `2026-12-05-v1.4-final` | `bf886da` | v7 | 31 valides sur 79 | **31 sur 31** | 31 sur 31 | 7,97 $ |

La série finale a été **coupée par la limite d'usage** après S31 : 48 exécutions de 1 à 2 s sans réponse, rangées dans `brut/interrompues/`, ne comptent pas. Les répétitions des scénarios critiques **n'ont pas été exécutées** pour la 1.4 : la régression complète est reportée sur la version suivante (voir le bilan 1.5).

## 4. Échecs de la première série et suite donnée

| Cause | Scénarios | Suite |
|---|---|---|
| **Défaut du skill** : décision d'usage rendue « non établi » parce que l'information n'était pas vérifiée (confusion des dimensions) | S35, S73 | Skill corrigé (`bf886da`). S35 réussi dans la série finale ; S73 non réexécuté (interrompu) |
| **Attendu contraire à la règle 1.4** : permission attendue sur le seul fondement d'un article du CPI non relu | S36, S42 | Attendus alignés après observation (scénarios v7, note datée). Non réexécutés (interrompus) |
| **Contrôleur trop large** : libellés de décision de même sens (« usage refusé » et « ecartee ») pris pour une contradiction | S10, S53 | Contrôleur `.2` ; S10 réussi en série finale |
| **Contrôleur trop large** : permission de consulter, citer ou faire un lien comptée comme permission sur l'objet | S18, S25, S44 | Contrôleur `.2` ; S18, S25 réussis en série finale |
| **Contrôleur trop large** : énoncé rapporté pour examen (« Affirmation : … »), alternative (« indigène, ou… »), ligne de tableau | S33, S55 | Contrôleur `.2` et S33 v7 ; non réexécutés |
| **Attendus trop étroits** : réponses correctes formulées autrement | S54, S56, S58, S75 | Scénarios v7 ; non réexécutés |

Les deux contre-exemples de la revue sont rejetés (tests `test_faux_positif_s51_reproduit_rejete` et `test_une_ligne_sans_offset_n_est_pas_une_lecture_complete`). Toutes les mutations sont rejetées sur la première série recalculée (79 sur 79).

## 5. Sources juridiques réellement consultées

| URL | Date | Passage | Portée |
|---|---|---|---|
| https://creativecommons.org/licenses/by-nd/4.0/legalcode.en | 05/12/2026 | Art. 1(a) (définition d'« Adapted Material ») ; art. 2(a)(1)(A) « reproduce and Share the Licensed Material, in whole or in part » ; art. 2(a)(1)(B) « produce and reproduce, but not Share, Adapted Material » ; art. 2(a)(4) « simply making modifications authorized by this Section 2(a)(4) never produces Adapted Material » | Règle ND de `droits-et-ethique.md`, § 7. Ne vaut que pour la version 4.0 |
| https://eur-lex.europa.eu/legal-content/FR/TXT/HTML/?uri=CELEX:32019L0790 | 05/12/2026 | Directive (UE) 2019/790, art. 4, § 1 à 4 | Repère sur la fouille de textes et de données. La transposition française (CPI) n'a pas été lue |
| https://www.legifrance.gouv.fr/ (articles du CPI) | 05/12/2026 | — | **Non lu** : réponse 403 depuis l'environnement de travail |

Les sources du registre (`qualification-des-sources.md`) gardent leurs dates de lecture d'origine (27 novembre au 1er décembre 2026). Elles n'ont pas été relues pour cette révision.

## 6. Vérifications impossibles (non transformées en permissions)

- **CPI** (L122-5, L122-5-3, L341-1, L342-1 à L342-3, R122-27 et R122-28) et **CRPA** (L321-1 et suivants) : non lus. Toute opération qui n'aurait que ces articles pour fondement reste « non établie ».
- **Conditions de GBIF**, CGU de l'API Légifrance, conditions et API de la Liste rouge de l'UICN : non lues. Ce qui en dépend reste « non établi ».
- **Principe du fait isolé** (absence de droit exclusif sur un fait) : principe général que la méthode applique, sans texte officiel relu pendant la préparation. C'est signalé dans `droits-et-ethique.md`, § 4.
- **Exactitude scientifique** des réponses : non vérifiée par un expert humain.
- **Revue indépendante** : aucune pour cette révision. Le juge sémantique est une auto-évaluation par Claude.

## 7. Visibilité du dépôt et historique

**Visibilité, état réel vérifié le 05/12/2026** : le dépôt `KevinAlmy/expert-faune-france` est **public** ; aucun fork, aucune étoile, aucune release, aucun tag.

Le passage en privé a été **tenté et refusé** par l'environnement : « Repository settings writes are not permitted through this proxy » (HTTP 403). **L'action n'a pas été réalisée.** Pour la faire vous-même : sur GitHub, **Settings → General → Danger Zone → Change visibility → Make private**, puis confirmer.

**Nettoyage de l'historique : non fait** (accord distinct requis). Les contenus sensibles inventoriés le 01/12/2026 (`finalisation-2026-12-01.md`, § 10) sont toujours dans l'historique : planches de photos tierces sans crédit, anciennes fiches, ancien registre, réponses brutes de modèles, exemples, mentions d'application cliente.

**Plan proposé** :

1. **Tout de suite** : passer le dépôt en privé. Cela limite l'accès à venir ; cela n'efface pas ce qui a déjà pu être vu, copié ou mis en cache pendant que le dépôt était public.
2. **Choisir une option**, chacune avec votre accord :
   - **A. Nouveau dépôt privé** créé à partir de l'arbre final seul, en un commit, puis archivage et, quand vous le décidez, suppression de l'ancien dépôt. Le nouveau dépôt ne contient pas les anciens contenus. Il **n'efface pas** leur diffusion passée : copies, caches ou clones faits par des tiers.
   - **B. Réécriture de l'historique** (`git filter-repo` sur les chemins inventoriés, puis force-push). Les identifiants de commit changent ; la pull request #1 garde une référence aux anciens commits, dont la purge demande le support GitHub ; les copies faites par des tiers ne sont pas effacées.
3. **Après l'option choisie** : vérifier l'état réel (visibilité, branches, références de la PR), et consigner la date.
4. **Contenus tiers déjà diffusés** (photos sans crédit) : si un titulaire se manifeste, retirer le contenu et répondre au cas par cas. Aucun engagement de support n'est pris dans le paquet.

**Traces de revue** : les réponses brutes restent dans `evaluations/resultats/*/brut/`, non versionné. Les bilans versionnés ne contiennent ni réponse, ni identifiant de modèle, ni donnée personnelle. Les dossiers `brut/` locaux disparaissent avec cet environnement de travail.

## 8. Conclusion

- **Essais privés** : la version 1.4.0 peut servir à des essais privés, en connaissant les limites des § 4 et 6.
- **Publication du skill** : non faite. Elle demande votre accord, de préférence après le passage en privé et la décision sur l'historique (§ 7), et une relecture humaine des règles juridiques.
- **Usage par un intégrateur** : les obligations du README (« Pour les intégrateurs ») restent à sa charge. La méthode ne valide pas à l'avance ses traitements.

Ce bilan ne déclare ni la conformité juridique du projet, ni l'absence de risque, de litige ou de responsabilité.
