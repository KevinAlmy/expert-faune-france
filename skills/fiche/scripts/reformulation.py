#!/usr/bin/env python3
"""Détecteur de similarité textuelle entre les valeurs d'une fiche et le document consulté.

Usage :
  python3 reformulation.py <sortie>/fiche.json --source page.txt --url <url> [--enregistrer]

`page.txt` est le texte complet et brut du document consulté (pour Wikipédia, le
wikitexte de `action=raw`), enregistré pendant l'exécution. Seules les affirmations
dont l'`url` vaut `--url` sont examinées (toutes si `--url` est omis).

Ce script est un **détecteur**, pas une garantie juridique :
- il signale toute suite d'au moins SEUIL mots identiques (accents, casse et
  ponctuation ignorés) : la valeur doit alors être réécrite ;
- il mesure aussi la proximité (part des triplets de mots communs) : une valeur
  proche de la structure du texte source est marquée « texte_adapte_probable »,
  car une reformulation peut rester une adaptation du texte protégé ;
- à l'inverse, une courte expression factuelle commune (« la femelle pond 40 œufs »)
  peut être librement utilisable même si elle est signalée.

Avec `--enregistrer`, le contrôle réellement exécuté est ajouté à
`execution.controles` de la fiche : script et version (empreinte), document examiné
(url, empreinte SHA-256, taille), paramètres et résultat. Code de sortie 1 si une
reprise d'au moins SEUIL mots est détectée.

Bibliothèque standard seule.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

SEUIL = 6
SEUIL_PROXIMITE = 0.3  # part des triplets de mots de la valeur présents dans le source


def empreinte(texte: str | bytes) -> str:
    donnees = texte.encode("utf-8") if isinstance(texte, str) else texte
    return hashlib.sha256(donnees).hexdigest()


def version_script() -> str:
    return empreinte(Path(__file__).read_bytes())[:12]


def mots(texte: str) -> list[str]:
    sans_accents = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", sans_accents.lower())


def ngrammes(liste: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(liste[i : i + n]) for i in range(len(liste) - n + 1)}


def plus_longue_reprise(valeur: str, source: list[str], index: set[tuple[str, ...]]) -> str:
    """Plus longue suite de mots de `valeur` présente telle quelle dans la source (≥ SEUIL), sinon ''."""
    m = mots(valeur)
    meilleure: list[str] = []
    i = 0
    while i <= len(m) - SEUIL:
        if tuple(m[i : i + SEUIL]) in index:
            j = i + SEUIL
            texte_source = " " + " ".join(source) + " "
            while j < len(m) and f" {' '.join(m[i : j + 1])} " in texte_source:
                j += 1
            if j - i > len(meilleure):
                meilleure = m[i:j]
            i = j
        else:
            i += 1
    return " ".join(meilleure)


def affirmations(document: dict):
    """Parcourt toutes les affirmations de la fiche, avec leur chemin."""
    def parcourir(noeud, chemin):
        if isinstance(noeud, dict):
            if "valeur" in noeud and "source" in noeud:
                yield chemin, noeud
            for cle, enfant in noeud.items():
                yield from parcourir(enfant, f"{chemin}/{cle}")
        elif isinstance(noeud, list):
            for i, enfant in enumerate(noeud):
                yield from parcourir(enfant, f"{chemin}[{i}]")
    yield from parcourir(document, "")


def proximite(valeur: str, triplets_source: set) -> float:
    m = mots(valeur)
    triplets = ngrammes(m, 3)
    return round(len(triplets & triplets_source) / len(triplets), 2) if triplets else 0.0


def examiner(document: dict, texte_source: str, url: str | None = None) -> dict:
    """Examen complet : reprises (≥ SEUIL mots) et proximité de chaque valeur examinée."""
    source = mots(texte_source)
    index = ngrammes(source, SEUIL)
    triplets = ngrammes(source, 3)
    echecs, proches, examinees = [], [], 0
    for chemin, a in affirmations(document):
        if url and a.get("url") != url:
            continue
        examinees += 1
        texte = json.dumps(a["valeur"], ensure_ascii=False)
        reprise = plus_longue_reprise(texte, source, index)
        if reprise:
            echecs.append({"chemin": chemin, "valeur": a["valeur"], "reprise": reprise})
        p = proximite(texte, triplets)
        if p >= SEUIL_PROXIMITE:
            proches.append({"chemin": chemin, "proximite": p})
    return {"affirmations_examinees": examinees, "reprises": echecs, "texte_adapte_probable": proches}


def controler(document: dict, texte_source: str, url: str | None = None) -> list[dict]:
    return examiner(document, texte_source, url)["reprises"]


def enregistrer(document: dict, fiche: Path, source: Path, texte_source: str, url: str | None, resultat: dict) -> dict:
    """Ajoute à la fiche la trace du contrôle réellement exécuté."""
    trace = {
        "controle": "similarite_textuelle",
        "statut": "execute",
        "script": "scripts/reformulation.py",
        "version_script": version_script(),
        "parametres": {"seuil_mots": SEUIL, "seuil_proximite": SEUIL_PROXIMITE},
        "fichiers_examines": [fiche.name],
        "document": {"url": url, "empreinte": empreinte(texte_source), "taille": len(texte_source.encode("utf-8")), "fichier": source.name},
        "resultat": {"affirmations_examinees": resultat["affirmations_examinees"], "reprises": len(resultat["reprises"]),
                     "texte_adapte_probable": len(resultat["texte_adapte_probable"])},
        "date": dt.date.today().isoformat(),
    }
    # Une valeur proche de la structure du texte source est traitée comme un texte adapté :
    # elle porte alors les obligations de la licence du texte (attribution, modification, partage).
    proches = {p["chemin"] for p in resultat["texte_adapte_probable"]} | {r["chemin"] for r in resultat["reprises"]}
    for chemin, a in affirmations(document):
        if chemin in proches:
            a.setdefault("reutilisation", {})["type_contenu"] = "texte_adapte"
    controles = document.setdefault("execution", {}).setdefault("controles", [])
    controles[:] = [c for c in controles if not (c.get("statut") == "non_execute" and (c.get("document") or {}).get("url") == url)]
    controles.append(trace)
    return trace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--url")
    parser.add_argument("--enregistrer", action="store_true", help="ajoute la trace du contrôle à la fiche")
    args = parser.parse_args(argv)
    document = json.loads(args.fiche.read_text(encoding="utf-8"))
    texte = args.source.read_text(encoding="utf-8")
    resultat = examiner(document, texte, args.url)
    if args.enregistrer:
        enregistrer(document, args.fiche, args.source, texte, args.url, resultat)
        args.fiche.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    for p in resultat["texte_adapte_probable"]:
        print(f"   ~ {p['chemin']} : proximité {p['proximite']} (texte adapté probable)")
    if not resultat["reprises"]:
        print(f"✔ {resultat['affirmations_examinees']} valeur(s) examinée(s) : aucune suite de {SEUIL} mots reprise de {args.source.name}")
        return 0
    print(f"✘ {len(resultat['reprises'])} valeur(s) reprennent le texte du document : à réécrire")
    for e in resultat["reprises"]:
        print(f"   - {e['chemin']} : « {e['reprise']} »")
    return 1


if __name__ == "__main__":
    sys.exit(main())
