#!/usr/bin/env python3
"""Mesures séparées sur un lot de fiches : couverture des champs, provenance des preuves,
erreurs détectées, incertitudes et réutilisabilité (profil fourni).

Usage : python3 tests/outils/mesurer.py <dossier ou fichiers .json> [--json]
Les fiches doivent être au format courant (les recalculer ou migrer d'abord).
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "fiche"))
from efr.affirmations import affirmations_de_champs, nature


def mesurer(doc: dict) -> dict:
    couverture: Counter = Counter()
    for fam in doc["familles"].values():
        for c in fam["champs"].values():
            etat = c.get("etat")
            if etat in ("documente", "corrobore"):
                couverture[f"{etat}_{'secondaire' if c.get('nature_preuve') == 'secondaire' else 'reference'}"] += 1
            else:
                couverture[etat or "inconnu"] += 1
    provenance: Counter = Counter()
    natures: Counter = Counter()
    decisions: Counter = Counter()
    non_lu = 0
    for _, _, _, a in affirmations_de_champs(doc):
        reut = a.get("reutilisation") or {}
        provenance[reut.get("ressource") or "inconnue"] += 1
        natures[nature(a)] += 1
        decisions[reut.get("decision") or "non_decide"] += 1
        if nature(a) == "secondaire" and a.get("reference_citee") and not a.get("ouvrage_consulte"):
            non_lu += 1
    controles = (doc.get("execution") or {}).get("controles", [])
    rf = doc.get("reutilisation_fiche") or {}
    champs = [c for f in doc["familles"].values() for c in f["champs"].values()]
    return {
        "champs": sum(couverture.values()),
        "couverture": dict(couverture),
        "provenance": dict(provenance),
        "natures": dict(natures),
        "erreurs_detectees": {
            "reprises_textuelles": sum(
                len((c.get("resultat") or {}).get("reprises", [])) for c in controles if c.get("statut") == "execute"
            ),
            "references_non_soutenues": sum(
                1 for _, _, _, a in affirmations_de_champs(doc) if a.get("verification_originale") == "non_soutenue"
            ),
        },
        "incertitudes": {
            "incertains": couverture.get("incertain", 0),
            "contradictoires": couverture.get("contradictoire", 0),
            "divergences_conservees": sum(len(c.get("divergences", [])) for c in champs),
            "affirmations_ouvrage_cite_non_lu": non_lu,
        },
        "reutilisabilite": {
            "decisions": dict(decisions),
            "attributions": len(rf.get("attributions", [])),
            "partage_identique": len(rf.get("partage_identique", [])),
            "references_sans_reprise": len(rf.get("references_sans_reprise", [])),
        },
        "controles": dict(Counter(f"{c.get('statut')}:{(c.get('resultat') or {}).get('statut', '-')}" for c in controles)),
        "photos": {"retenues": len(doc.get("photos") or []), "ecartees": len(doc.get("photos_ecartees") or [])},
    }


def agreger(mesures: list[dict]) -> dict:
    total: dict = {"champs": sum(m["champs"] for m in mesures)}
    for cle in ("couverture", "provenance", "natures", "erreurs_detectees", "incertitudes", "controles", "photos"):
        c: Counter = Counter()
        for m in mesures:
            c.update(m[cle])
        total[cle] = dict(c)
    d: Counter = Counter()
    r: Counter = Counter()
    for m in mesures:
        d.update(m["reutilisabilite"]["decisions"])
        r.update({k: v for k, v in m["reutilisabilite"].items() if k != "decisions"})
    total["decisions"], total["reutilisabilite"] = dict(d), dict(r)
    return total


def main(argv: list[str]) -> int:
    chemins = [a for a in argv if a != "--json"]
    fichiers = [f for c in chemins for f in (sorted(Path(c).glob("*.json")) if Path(c).is_dir() else [Path(c)])]
    docs: dict[str, dict] = {}
    for f in fichiers:
        doc = json.loads(f.read_text(encoding="utf-8"))
        cle = str(doc.get("id") or f.stem)
        if cle in docs:  # deux fichiers pour la même fiche : on garde les deux, sans écraser
            cle = f"{cle} ({f})"
        docs[cle] = doc
    par_fiche = {k: mesurer(d) for k, d in docs.items() if str(d.get("etat", "")).startswith("fiche")}
    resultat = {"fiches": par_fiche, "total": agreger(list(par_fiche.values()))}
    json.dump(resultat if "--json" in argv else resultat["total"], sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
