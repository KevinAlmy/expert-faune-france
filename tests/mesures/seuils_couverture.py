#!/usr/bin/env python3
"""Seuils de couverture bloquants, posés au niveau atteint (ils ne font que monter).

Usage : python3 tests/mesures/seuils_couverture.py coverage.json
Priorité aux modules critiques (règles de preuve, de réutilisation, de diffusion et d'export).
"""

import json
import sys

# module : (lignes %, branches %) — mesure du 29/11/2026 arrondie à l'inférieur.
SEUILS = {
    "preuves.py": (93, 90),
    "reutilisation.py": (85, 75),
    "registre.py": (90, 85),
    "publication.py": (85, 80),
    "controles.py": (90, 80),
    "diffusion.py": (95, 95),
    "licences.py": (90, 85),
    "affirmations.py": (95, 90),
    "admission.py": (85, 75),
    "contextes.py": (85, 70),
    "validation.py": (80, 70),
    "migration.py": (95, 90),
    "profils.py": (100, 100),
    "fichiers.py": (80, 70),
    "reseau.py": (75, 65),
    "journal.py": (85, 70),
    "taxref.py": (80, 80),
    "photos.py": (80, 75),
    "html.py": (80, 65),
}
TOTAL = 85


def main(chemin: str) -> int:
    donnees = json.load(open(chemin, encoding="utf-8"))
    echecs = []
    for fichier, v in donnees["files"].items():
        nom = fichier.rsplit("/", 1)[-1]
        if nom not in SEUILS:
            continue
        s = v["summary"]
        lignes = s["percent_covered"]
        branches = 100 * s["covered_branches"] / s["num_branches"] if s["num_branches"] else 100
        seuil_l, seuil_b = SEUILS[nom]
        if lignes < seuil_l or branches < seuil_b:
            echecs.append(f"{nom} : {lignes:.1f} % / {branches:.1f} % (seuils {seuil_l} / {seuil_b})")
    total = donnees["totals"]["percent_covered"]
    if total < TOTAL:
        echecs.append(f"total : {total:.1f} % (seuil {TOTAL})")
    for e in echecs:
        print("✘ couverture", e)
    if not echecs:
        print(f"✔ couverture : total {total:.1f} %, seuils par module respectés")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
