#!/usr/bin/env python3
"""Migre une fiche produite par la version 0.1 vers le format 0.2.

Usage : python3 migrer.py fiche.json [--profil profil-projet.json] [--sortie nouvelle.json]

Ce que fait la migration (sans nouvelle recherche, sans rien inventer) :
- chaque affirmation reçoit sa nature (`nature_source`) et l'indication de consultation
  de l'ouvrage cité (`ouvrage_consulte`, `verification_originale`) : une information de
  complément citant un ouvrage est marquée « ouvrage cité non consulté » ;
- l'état de chaque champ est recalculé avec les règles actuelles (divergences conservées,
  corroboration par origines indépendantes, réutilisation selon la ressource et le profil) ;
- les décisions de réutilisation et les obligations d'export sont calculées
  (`reutilisation`, `reutilisation_fiche`, `execution.prelevements`) ;
- les contrôles de similarité qui n'ont pas laissé de trace sont déclarés « non exécutés »
  avec leur motif, jusqu'à ce qu'ils soient relancés (`reformulation.py --enregistrer`).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decider import decider_champ, nature_source  # noqa: E402
from obligations import appliquer  # noqa: E402

VERSION_FORMAT = "0.2"
SYNTHESES = ("taxref", "patrinat", "bdc", "catalogue of life", "checklistbank", "gbif", "liste rouge", "uicn", "rapportage",
             "sensibilit", "wikidata", "inaturalist")


def nature_par_defaut(a: dict) -> str:
    if a.get("niveau") == "complement":
        return "secondaire"
    texte = f"{a.get('source', '')} {a.get('url', '')}".lower()
    if any(k in texte for k in SYNTHESES):
        return "synthese"
    return "primaire" if a.get("origine") == a.get("source") else "synthese"


def migrer_affirmation(a: dict) -> None:
    a.setdefault("nature_source", nature_par_defaut(a))
    if "ouvrage_consulte" not in a:
        a["ouvrage_consulte"] = not (a["nature_source"] == "secondaire" and a.get("origine") != a.get("source"))
    if not a["ouvrage_consulte"]:
        a.setdefault("verification_originale", "non_verifiee")
    if "licence" in a and "licence" not in a.get("reutilisation", {}):
        a.setdefault("reutilisation", {})["licence"] = a.pop("licence")


def migrer(doc: dict, profil: dict | None = None) -> dict:
    profil = profil or {}
    if doc.get("version_format") == VERSION_FORMAT:
        return doc
    for famille in doc.get("familles", {}).values():
        for champ in famille.get("champs", {}).values():
            affs = champ.get("affirmations") or []
            for a in affs:
                migrer_affirmation(a)
            if not affs:
                continue
            r = decider_champ({"affirmations": affs}, profil)
            champ["etat"] = r["etat"]
            for cle in ("nature_preuve", "divergences", "references_conservees"):
                if r.get(cle):
                    champ["references_sans_reprise" if cle == "references_conservees" else cle] = [
                        {"origine": x.get("origine"), "source": x.get("source"), "motif": x.get("refus")} for x in r[cle]
                    ] if cle == "references_conservees" else r[cle]
            if r.get("niveau") == "complement":
                champ["niveau"] = "complement"
            elif champ.get("niveau") == "complement":
                champ.pop("niveau")
            limites = sorted({l for v in r.get("valeurs", []) for l in v.get("limites", [])})
            if limites:
                champ["limites"] = limites
    for p in doc.get("identite", {}).get("preuves", []) + doc.get("presence", {}).get("preuves", []):
        migrer_affirmation(p)
    appliquer(doc, profil)
    execution = doc.setdefault("execution", {})
    controles = execution.setdefault("controles", [])
    couverts = {(c.get("document") or {}).get("url") for c in controles}
    urls = sorted({a["url"] for f in doc.get("familles", {}).values() for c in f.get("champs", {}).values()
                   for a in c.get("affirmations", []) if a.get("url") and nature_source(a) == "secondaire"})
    for url in urls:
        if url not in couverts:
            controles.append({"controle": "similarite_textuelle", "statut": "non_execute", "document": {"url": url},
                              "motif": "fiche produite par la version 0.1 : contrôle non enregistré ; à relancer avec reformulation.py --enregistrer"})
    doc["version_format"] = VERSION_FORMAT
    return doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--profil", type=Path)
    parser.add_argument("--sortie", type=Path)
    args = parser.parse_args(argv)
    doc = json.loads(args.fiche.read_text(encoding="utf-8"))
    profil = json.loads(args.profil.read_text(encoding="utf-8")) if args.profil and args.profil.exists() else {}
    migrer(doc, profil)
    (args.sortie or args.fiche).write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✔ {args.sortie or args.fiche} migrée au format {VERSION_FORMAT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
