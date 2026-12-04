# Expert faune de France

Expert faune de France a été conçu pour rendre accessible dans Claude une méthode d'expertise en biologie et en naturalisme, afin de poser des questions sur les animaux sauvages de France métropolitaine, Corse comprise, et d'obtenir des réponses sourcées, contextualisées et prudentes.

Le nom désigne une **méthode pour une IA**. Ce n'est ni un expert humain, ni un biologiste certifié, ni un substitut garanti à une expertise humaine.

À lire avant toute utilisation : [avertissement et responsabilité](plugin/NOTICE.md).

## À qui il s'adresse et ce qu'il couvre

À toute personne qui pose des questions sur la faune sauvage : curieux, naturalistes, enseignants, personnes qui préparent un contenu.

Il couvre tous les groupes animaux : mammifères, oiseaux, reptiles, amphibiens, poissons, insectes et autres invertébrés, faune marine. Il peut produire :
- une réponse courte ;
- la vérification d'une affirmation ;
- une comparaison entre espèces ;
- une identification prudente ;
- une fiche, si on la demande.

## Ce qu'il n'est pas

- **Pas une base de données** : il ne contient aucune donnée sur les espèces.
- **Pas un accès au web** : il utilise les outils de l'environnement où il tourne. Sans accès aux sources, il le dit et ses réponses restent non vérifiées.
- **Pas une garantie** : une réponse peut être partielle, comporter des erreurs, ou laisser des informations manquantes. Une information incertaine ne doit pas devenir certaine lorsqu'elle est réutilisée.

## Comment fonctionne le skill ?

Voici le fonctionnement que la méthode prescrit à l'IA. Ce n'est pas une garantie d'exécution parfaite.

1. **Il comprend la question** : animal, territoire, période et type de réponse attendu.
2. **Il identifie l'espèce** : nom, synonymes et confusions possibles. TAXREF est prioritaire pour la France, sans être exclusif.
3. **Il recherche les sources pertinentes** selon la question : présence, reproduction, comportement, conservation, protection ou autre sujet.
4. **Il compare les informations** : origine, contexte, date et contradictions. Plusieurs sites qui reprennent une même étude ne constituent pas plusieurs preuves indépendantes.
5. **Il vérifie ce qu'il peut utiliser** : il distingue consultation, reprise, export et publication, puis examine les permissions nécessaires. Il exclut les contenus dont l'usage demandé reste insuffisamment établi.
6. **Il construit une réponse proportionnée** : les informations manquantes restent manquantes. La complétude ne prime pas sur la fiabilité.
7. **Il indique ses sources et ses limites** : ce qui a été réellement consulté, ce qui reste incertain et les restrictions éventuelles.

## Règles d'utilisation

**Obligations issues du droit ou des licences** :
- respecter les licences et les mentions de crédit des contenus tiers ;
- ne pas contourner un contrôle d'accès ou une restriction ;
- respecter les règles applicables aux données personnelles.

**Recommandations** :
- préciser le territoire et le contexte quand ils changent la réponse ;
- signaler quand un résultat est destiné à être publié, exporté ou utilisé commercialement ;
- conserver les sources, les dates et les réserves utiles ;
- ne pas présenter une information incertaine comme vérifiée ;
- ne pas déduire une autorisation de réutilisation de la seule présence d'une information dans une réponse ;
- ne pas utiliser le skill pour localiser des sites sensibles ou organiser le dérangement d'animaux ;
- éviter de transmettre des données personnelles ou des documents confidentiels inutiles ;
- ne pas présenter les réponses comme validées par un organisme sans preuve.

**Limites du skill** : des erreurs restent possibles. Les noms d'organismes cités servent à identifier des sources ; ils n'indiquent aucun soutien de leur part.

Ces règles ne s'ajoutent pas à la licence MIT. Lire ce fichier ne constitue pas l'acceptation d'un contrat.

## Pour les intégrateurs

Si vous intégrez le skill dans un outil ou une application, ce qui suit reste à votre charge. La méthode ne valide pas à l'avance vos traitements.
- les sources et versions réellement utilisées ;
- les opérations effectuées et la collecte cumulée ;
- les permissions et obligations de chaque source ;
- les conditions des API et leurs quotas ;
- la conservation et les transmissions à des prestataires (le skill ne garantit pas qu'un prestataire ne conserve rien) ;
- les crédits affichés ;
- les données personnelles ;
- le traitement des contenus contestés, avec mesure conservatoire, correction ou retrait, et trace des décisions (un retrait n'efface pas les effets d'une diffusion antérieure) ;
- les contrôles avant publication.

Utiliser un modèle existant n'est pas l'entraîner : ces deux opérations relèvent de conditions différentes.

## Installer

**Environnement vérifié** : Claude Code (versions 2.1.332 et 2.1.336), avec le plugin chargé depuis une copie locale du dépôt :

```
claude --plugin-dir <dossier du dépôt>/plugin
```

Si Claude Code demande l'autorisation de lire les fichiers du plugin, acceptez-la : le skill lit ses fichiers de référence à la demande.

**Non vérifié** : l'installation par une place de marché de plugins et l'utilisation sur claude.ai.

## Contenu du dépôt

| Chemin | Rôle | Distribué |
|---|---|---|
| `plugin/` | Le skill (instructions et références), sa licence et sa notice | Oui |
| `tests/`, `evaluations/` | Contrôles de structure et évaluations du comportement | Non |
| `docs/` | Spécification, bilans de révision | Non |

## Licence

Instructions sous licence MIT ([LICENSE](LICENSE)), © 2026 Kévin ALMY. La licence n'accorde aucun droit sur les contenus tiers consultés ni sur ce qui en est tiré ([NOTICE](plugin/NOTICE.md)).
