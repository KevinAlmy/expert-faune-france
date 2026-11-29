# Outils hors du skill

Ce dossier ne fait **pas** partie du skill : celui-ci ne l'appelle jamais, et rien ici ne s'exécute à son chargement. Il regroupe le paquet Python `efr` des versions 0.x et ses données de configuration, conservés avec tous leurs tests (`tests/`) pour deux usages :

1. **Référence pour un consommateur.** Un outil qui produit des fiches en série peut reprendre des composants : décision de réutilisation, export public filtré, réseau sûr, lecture de TAXREF… Il en reprend alors aussi les tests et les limites connues.
2. **Outils de développement.** Mesures et démonstrations (`tests/mesures/`).

Le classement de chaque module est dans [`../MIGRATION.md`](../MIGRATION.md). L'architecture et le contrat d'origine sont dans [`ARCHITECTURE.md`](ARCHITECTURE.md) et [`CONTRAT.md`](CONTRAT.md). Les règles telles que le code les applique sont dans [`REGLES-0.x.md`](REGLES-0.x.md).

**Déplacer ce code ne corrige pas ses défauts.** Ses limites connues sont listées dans `docs/historique-0.x/revision/RAPPORT.md`, § 6.

Usage : `python3 outils/scripts/efr.py --help`. Il faut Python 3.10 ou ultérieur et `requirements.txt`.
