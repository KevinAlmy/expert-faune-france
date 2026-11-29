# Architecture

Le skill est une procédure (`skills/fiche/SKILL.md`) suivie par Claude, appuyée sur un paquet Python, `skills/fiche/efr`. Ce paquet ne dépend que de la bibliothèque standard et de `jsonschema`. Il n'y a ni service, ni base de données, ni framework : rien de tel n'est nécessaire à un skill sans état.

## Couches

| Couche | Modules | Effets de bord |
|---|---|---|
| Bases | `erreurs`, `texte`, `licences`, `affirmations`, `contextes` | aucun |
| Configuration validée | `schemas`, `registre`, `profils` | lecture de fichiers de configuration |
| Règles pures | `admission`, `preuves`, `reutilisation`, `diffusion`, `dossier` | aucun |
| Export et preuves d'exécution | `publication`, `controles`, `validation`, `journal`, `migration`, `html` | aucun, sauf `journal.ajouter` (ajout verrouillé) |
| Intégrations | `reseau` (seul module autorisé à ouvrir une connexion), `fichiers` (seul module qui écrit), `taxref`, `photos` | réseau, fichiers |
| Orchestration | `cli` (commandes), `scripts/efr.py` (point d'entrée) | composition |

Les commandes, les tests et l'exporteur appellent les mêmes fonctions. Aucune règle n'est réimplémentée dans un script, la documentation ou un schéma :
- les schémas décrivent les formats ;
- `reference/decisions.md` décrit les règles du code et renvoie aux modules.

## Flux d'une fiche

1. **Identité et admission** : `taxref.chercher`, puis `admission.decider_admission`.
2. **Affirmations** collectées par Claude, avec leur provenance complète.
3. **Contrôles de similarité** : `controles.tracer` produit une trace liée aux empreintes.
4. **Photos** : `photos.chercher` collecte les candidates, puis le contrôle visuel est fait par Claude.
5. **Publication** : `publication.recalculer` efface les états dérivés, décide à nouveau et reconstruit les synthèses.
   - `validation.valider` vérifie le schéma, les invariants et les traces.
   - `publication.export_public` exclut les contenus non autorisés et toute localisation précise.
   - `html.rendre` produit la page de l'export public.
   - Le tout est écrit dans un dossier neuf, par écritures atomiques.

## Choix structurants

- **Aucune autorisation implicite.** Une ressource est reconnue par son hôte réel, son chemin et son DOI. Sinon elle est indéterminée.
- **Recalcul systématique.** Les états dérivés (états, synthèses, décisions, obligations) ne sont jamais crus : ils sont recalculés à chaque publication, migration ou changement de profil.
- **Traces vérifiables.** Un contrôle ne vaut que si sa trace correspond aux valeurs actuelles, avec la même empreinte.
- **Sans état.** L'outil de l'utilisateur garde fiches, historique et journal des usages (voir `CONTRAT.md`).
- **Sécurité.** Contenus externes traités comme des données non fiables ; HTTPS seulement ; destinations internes refusées ; redirections revérifiées ; tailles et délais bornés ; extraction d'archive sûre ; aucun contournement de protection d'accès.

## Compatibilité des formats

- Format de fiche courant : `0.3` (`efr.FORMAT_FICHE`).
- Les fiches 0.1 et 0.2 se migrent avec `efr.py migrer`, sans nouvelle recherche et sans modifier l'entrée.
- Le registre est au format 2 ; un registre invalide est refusé.
