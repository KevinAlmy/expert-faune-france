#!/usr/bin/env python3
"""Mesures séparées sur un ensemble de fiches : couverture, provenance, erreurs détectées,
incertitudes, réutilisabilité.

Usage : python3 tests/outils/mesurer.py <dossier ou fichiers .json> [--json]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))
from decider import decider_reutilisation, nature_source, ressource_pour  # noqa: E402
from reformulation import affirmations  # noqa: E402


def fiches(chemins: list[str]) -> list[tuple[str, dict]]:
    resultat = []
    for c in chemins:
        p = Path(c)
        for f in sorted(p.glob("*.json")) if p.is_dir() else [p]:
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("etat", "").startswith("fiche"):
                resultat.append((f.stem, d))
    return resultat


def mesurer(doc: dict) -> dict:
    couverture = Counter()
    for fam in doc["familles"].values():
        for c in fam["champs"].values():
            etat = c.get("etat")
            affs = c.get("affirmations") or []
            if etat in ("documente", "corrobore"):
                secondaire = affs and all(nature_source(a) == "secondaire" for a in affs)
                couverture[f"{etat}_{'secondaire' if secondaire else 'reference'}"] += 1
            else:
                couverture[etat] += 1
    provenance, natures, decisions = Counter(), Counter(), Counter()
    limites = 0
    profil = (doc.get("reutilisation_fiche") or {}).get("profil") or {"usage_commercial": True}
    for _, a in affirmations(doc):
        r = ressource_pour(a)
        provenance[r["id"] if r else "autre"] += 1
        natures[nature_source(a)] += 1
        decisions[(a.get("reutilisation") or {}).get("decision") or decider_reutilisation(a, profil)["decision"]] += 1
        if nature_source(a) == "secondaire" and a.get("origine") != a.get("source") and not a.get("ouvrage_consulte", False):
            limites += 1
    controles = (doc.get("execution") or {}).get("controles", [])
    reprises = sum((c.get("resultat") or {}).get("reprises", 0) for c in controles if c.get("statut") == "execute")
    rf = doc.get("reutilisation_fiche") or {}
    return {
        "champs": sum(couverture.values()),
        "couverture": dict(couverture),
        "provenance": dict(provenance),
        "natures": dict(natures),
        "erreurs_detectees": {
            "reprises_textuelles_au_dernier_controle": reprises,
            "references_non_soutenues": sum(1 for _, a in affirmations(doc) if a.get("verification_originale") == "non_soutenue"),
            "divergences_conservees": sum(len(c.get("divergences", [])) for f in doc["familles"].values() for c in f["champs"].values()),
        },
        "incertitudes": {
            "champs_incertains": couverture.get("incertain", 0),
            "champs_contradictoires": couverture.get("contradictoire", 0),
            "affirmations_ouvrage_cite_non_consulte": limites,
        },
        "reutilisabilite": {
            "decisions": dict(decisions),
            "attributions": len(rf.get("attributions", [])),
            "partage_identique": len(rf.get("partage_identique", [])),
            "non_commercial": len(rf.get("non_commercial", [])),
            "references_sans_reprise": len(rf.get("references_sans_reprise", [])),
        },
        "controles": Counter(c.get("statut") for c in controles),
    }


def agreger(mesures: list[dict]) -> dict:
    total = {"champs": 0}
    for m in mesures:
        total["champs"] += m["champs"]
        for cle in ("couverture", "provenance", "natures"):
            for k, v in m[cle].items():
                total.setdefault(cle, Counter())[k] += v
        for cle in ("erreurs_detectees", "incertitudes"):
            for k, v in m[cle].items():
                total.setdefault(cle, Counter())[k] += v
        for k, v in m["reutilisabilite"]["decisions"].items():
            total.setdefault("decisions", Counter())[k] += v
        for k in ("attributions", "partage_identique", "non_commercial", "references_sans_reprise"):
            total.setdefault("reutilisabilite", Counter())[k] += m["reutilisabilite"][k]
        for k, v in m["controles"].items():
            total.setdefault("controles", Counter())[str(k)] += v
    return {k: dict(v) if isinstance(v, Counter) else v for k, v in total.items()}


def main(argv: list[str]) -> int:
    sortie_json = "--json" in argv
    chemins = [a for a in argv if a != "--json"]
    liste = fiches(chemins)
    par_fiche = {nom: mesurer(d) for nom, d in liste}
    resultat = {"fiches": {k: {**v, "controles": dict(v["controles"])} for k, v in par_fiche.items()},
                "total": agreger(list(par_fiche.values()))}
    if sortie_json:
        json.dump(resultat, sys.stdout, ensure_ascii=False, indent=1, default=dict)
    else:
        print(json.dumps(resultat["total"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
