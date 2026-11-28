#!/usr/bin/env python3
"""Décisions de réutilisation, obligations à reporter dans les exports, prélèvements par jeu.

Usage :
  python3 obligations.py <sortie>/fiche.json [--profil profil-projet.json] [--cumul cumul.json] [--ecrire]
  python3 obligations.py cumul <dossier de fiches de l'utilisateur>     # cumul par jeu d'origine

- Pour chaque affirmation, applique `decider.decider_reutilisation` (registre
  `config/ressources.json`, profil d'usage, cumul fourni par l'utilisateur) et écrit la
  décision dans `reutilisation` (décision, ressource, jeu d'origine, obligations).
- Rassemble au niveau de la fiche (`reutilisation_fiche`) tout ce qu'un export doit porter :
  attributions et crédits (textes et photos), mentions de modification, contenus soumis
  au partage à l'identique, contenus non commerciaux, références conservées sans reprise.
- Compte les prélèvements de la fiche par jeu d'origine (`execution.prelevements`).
- `cumul` additionne ces prélèvements sur un ensemble de fiches **conservées par
  l'utilisateur** (le skill ne garde rien) : c'est l'entrée `--cumul` des exécutions suivantes.

Ce n'est pas un avis juridique : les règles sont prudentes et motivées, le registre indique
pour chaque ressource ce qui a été lu et ce qui ne l'a pas été.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decider import decider_reutilisation  # noqa: E402
from reformulation import affirmations  # noqa: E402

LICENCE_CONTENU_ORIGINAL = (
    "Les faits sont rapportés avec leurs sources ; les textes rédigés par le skill sont des reformulations. "
    "Les contenus repris sous licence gardent leur licence et leurs obligations, listées ici."
)


def appliquer(doc: dict, profil: dict | None = None, cumul: dict | None = None) -> dict:
    profil = profil or {}
    attributions, partage, nc, sans_reprise, alertes = [], [], [], [], []
    prelevements: dict[str, dict] = {}
    for chemin, a in affirmations(doc):
        r = decider_reutilisation(a, profil, cumul)
        reut = a.setdefault("reutilisation", {})
        reut.update({k: r[k] for k in ("decision", "ressource", "jeu_origine") if r.get(k) is not None})
        reut.setdefault("type_contenu", r.get("type_contenu", "fait"))
        if r.get("obligations"):
            reut["obligations"] = {**r["obligations"], **({"texte_attribution": reut["obligations"]["texte_attribution"]}
                                                           if reut.get("obligations", {}).get("texte_attribution") else {})}
        if not r.get("contenu_repris", True):
            reut["contenu_repris"] = False
            reut["motif"] = r["motif"]
            sans_reprise.append({"chemin": chemin, "origine": a.get("origine"), "source": a.get("source"), "motif": r["motif"]})
            continue
        jeu = r["jeu_origine"]
        p = prelevements.setdefault(jeu, {"affirmations": 0, "types": {}})
        p["affirmations"] += 1
        p["types"][reut["type_contenu"]] = p["types"].get(reut["type_contenu"], 0) + 1
        ob = r.get("obligations") or {}
        if ob.get("attribution"):
            texte = reut.get("obligations", {}).get("texte_attribution") or (
                f"{a.get('origine')} — via {a.get('source')}" + (f", {a['url']}" if a.get("url") else "")
                + (f", licence {r.get('licence')}" if r.get("licence") else ""))
            attributions.append({"contenu": chemin, "texte": texte, "licence": r.get("licence"),
                                 "lien_licence": None, "modification": bool(ob.get("mention_modification"))})
        if ob.get("partage_identique"):
            partage.append(chemin)
        if ob.get("usage_non_commercial_seulement"):
            nc.append(chemin)
        alertes += r.get("alertes", [])
    for i, photo in enumerate(doc.get("photos", [])):
        if photo.get("statut") == "refusee":
            continue
        attributions.append({"contenu": f"/photos[{i}]", "texte": photo.get("credit", ""), "licence": photo.get("licence_libelle"),
                             "lien_licence": photo.get("licence_url"), "modification": bool(photo.get("recadrage"))})
        if photo.get("licence") in ("cc-by-sa", "cc-by-nc-sa") and photo.get("recadrage"):
            partage.append(f"/photos[{i}]")
        if photo.get("licence") in ("cc-by-nc", "cc-by-nc-sa"):
            nc.append(f"/photos[{i}]")
    doc["reutilisation_fiche"] = {
        "profil": {"usage_commercial": bool(profil.get("usage_commercial")),
                   "seuil_fiches_ressource_reservee": int(profil.get("seuil_fiches_ressource_reservee", 0))},
        "attributions": attributions,
        "partage_identique": partage,
        "non_commercial": nc,
        "references_sans_reprise": sans_reprise,
        "alertes": sorted(set(alertes)),
        "licence_contenu_original": LICENCE_CONTENU_ORIGINAL,
    }
    doc.setdefault("execution", {})["prelevements"] = prelevements
    doc["execution"]["profil"] = doc["reutilisation_fiche"]["profil"]
    return doc


def cumuler(dossier: Path) -> dict:
    """Nombre de fiches et d'affirmations par jeu d'origine, sur les fiches de l'utilisateur."""
    cumul: dict[str, dict] = {}
    for f in sorted(dossier.rglob("*.json")):
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for jeu, p in (doc.get("execution", {}).get("prelevements") or {}).items():
            c = cumul.setdefault(jeu, {"fiches": 0, "affirmations": 0})
            c["fiches"] += 1
            c["affirmations"] += p.get("affirmations", 0)
    return cumul


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "cumul":
        cumul = cumuler(Path(argv[1]))
        json.dump({jeu: c["fiches"] for jeu, c in cumul.items()}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--profil", type=Path)
    parser.add_argument("--cumul", type=Path)
    parser.add_argument("--ecrire", action="store_true")
    args = parser.parse_args(argv)
    doc = json.loads(args.fiche.read_text(encoding="utf-8"))
    profil = json.loads(args.profil.read_text(encoding="utf-8")) if args.profil and args.profil.exists() else {}
    cumul = json.loads(args.cumul.read_text(encoding="utf-8")) if args.cumul and args.cumul.exists() else {}
    appliquer(doc, profil, cumul)
    if args.ecrire:
        args.fiche.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    rf = doc["reutilisation_fiche"]
    print(f"✔ {len(rf['attributions'])} attribution(s), {len(rf['partage_identique'])} contenu(s) en partage à l'identique, "
          f"{len(rf['non_commercial'])} non commercial(aux), {len(rf['references_sans_reprise'])} référence(s) sans reprise")
    return 0


if __name__ == "__main__":
    sys.exit(main())
