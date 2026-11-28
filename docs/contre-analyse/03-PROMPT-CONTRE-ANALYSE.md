# Prompt de contre-analyse

Joindre `01-RESUME-DU-PROJET.md` et `02-CODE-DU-SKILL.md`, puis coller le texte ci-dessous.

---

Tu interviens comme **double relecteur indépendant** :
- **juriste** spécialisé en propriété intellectuelle (droit français et européen : droit d'auteur, droit sui generis des bases de données, licences Creative Commons, Licence Ouverte, réutilisation des informations publiques, droit à l'image) ;
- **ingénieur logiciel** habitué aux pipelines de données scientifiques (biodiversité, traçabilité, tests).

Je te joins deux documents sur un skill Claude Code, « Expert faune de France ». Il extrait et vérifie des informations sur les espèces animales de France, puis remet des fiches à l'utilisateur, sans rien stocker. Ces fiches serviront notamment dans une application mobile susceptible de devenir commerciale. Le skill a déjà été révisé une fois à la suite d'une première relecture. Tu fais la **contre-analyse** de cette révision.

Lis les deux documents en entier. Vérifie toi-même dans le code ce que le résumé affirme : ne te fie pas au résumé seul.

## Partie A — Analyse juridique

1. **Réutilisation des sources.** Pour chaque ressource du registre (`config/ressources.json`) : la licence, le fondement retenu et la politique (libre, conditions, référence seulement, indéterminée) sont-ils corrects pour un usage commercial ? Signale toute erreur et toute affirmation non étayée.
2. **Wikipédia.** L'analyse retenue est-elle exacte ?
   - faits libres ;
   - renonciation des contributeurs aux droits sui generis (§7a des conditions Wikimedia) ;
   - texte adapté sous CC BY-SA pour ce seul texte ;
   - portée de la §4 de la licence.

   Qu'est-ce qui manque ou qui est faux ?
3. **Droit des bases de données.**
   - La règle de cumul des prélèvements par jeu d'origine, avec un seuil de 0 par défaut pour les bases sous droits réservés, est-elle pertinente et suffisante ?
   - Comment mieux traiter la notion de partie substantielle et l'article 7(5) de la directive 96/9/CE ?
   - Que penser du traitement des faits tirés de publications scientifiques, repris avec leur seule référence ?
4. **Informations publiques.** Le traitement des statuts PatriNat (BDC) comme informations publiques réutilisables (Code des relations entre le public et l'administration, art. L321-1 et suivants) est-il fondé ? Quelles conditions s'appliquent ?
5. **Photos.**
   - Les règles (CC0, domaine public, CC BY, CC BY-SA ; NC refusée en commercial ; ND refusée si recadrage ; crédit obligatoire ; validation humaine) suffisent-elles ?
   - Quels risques subsistent : licence déclarée à tort, droit à l'image, CC BY-SA sur une image recadrée ?
6. **Obligations d'export.** Le bloc `reutilisation_fiche` permet-il à une application de respecter toutes les licences ? Que faudrait-il ajouter ?
7. **Licences du projet.** La séparation entre le code (MIT) et les contenus produits est-elle claire et juste ?
8. **Points à faire confirmer par un avocat**, classés par risque.

## Partie B — Analyse technique

1. **Règles de décision** (`decider.py`).
   - Les règles de compétence, de contexte, de corroboration, de divergence et de remplacement sont-elles correctes et cohérentes ?
   - Trouve des cas limites qui donnent un résultat faux, et propose les cas de test correspondants.
2. **Décision de réutilisation.**
   - `ressource_pour` et `decider_reutilisation` attribuent-ils correctement les ressources ?
   - Repère les heuristiques fragiles (mots-clés, hôtes) et propose plus robuste.
3. **Preuves.** Le modèle des affirmations (document consulté, ouvrage cité, consultation, passage, nature, limites) suffit-il pour une traçabilité honnête ? Que manque-t-il ?
4. **Contrôles vérifiables.**
   - `reformulation.py`, `valider.py` et `execution.controles` rendent-ils réellement vérifiables les contrôles annoncés ?
   - Comment un contrôle pourrait-il encore être « annoncé sans être fait » ?
   - Le seuil de proximité (0,3) est-il défendable ?
5. **Tests.** La couverture (68 tests) est-elle adaptée ? Quels tests importants manquent ?
6. **Mesures.**
   - La méthode de l'échantillon d'exactitude (33 affirmations, graine fixe) est-elle valable ?
   - Comment l'améliorer : taille, stratification, double relecture, sources non Wikipédia ?
   - Comment interpréter le passage de 1 à 26 champs contradictoires ?
7. **Architecture.**
   - Le choix « le skill ne stocke rien, l'outil de l'utilisateur cumule et valide » est-il tenable ?
   - Quels risques pour la qualité des données à l'échelle d'environ 65 000 espèces ?
8. **Qualité du code** : lisibilité, robustesse, gestion des erreurs réseau, respect des conditions d'accès des sites.

## Forme de la réponse

- Pour chaque point : constat, gravité (bloquant, important, mineur), preuve (fichier et fonction, ou texte juridique), correction proposée.
- Distingue ce qui est établi (texte de loi, licence, code observé) de ce qui est ton opinion.
- Signale tout ce qui te paraît faux ou risqué, même hors des questions posées.
- Termine par :
  - une liste de corrections classées par priorité ;
  - un verdict en 5 lignes : peut-on utiliser ce skill pour alimenter une application commerciale, et à quelles conditions ?

Sois direct : une critique franche vaut mieux qu'une validation polie.
