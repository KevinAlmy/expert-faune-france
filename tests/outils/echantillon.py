#!/usr/bin/env python3
"""Échantillon reproductible d'affirmations, confrontées aux passages des documents consultés.

Usage :
  python3 tests/outils/echantillon.py tirer <dossier de fiches> --par-fiche 3 --graine 20261128 --textes <cache> > echantillon.json
  python3 tests/outils/echantillon.py bilan echantillon-juge.json

`tirer` choisit, avec une graine fixe, des affirmations dont le document consulté peut
être relu (texte brut mis en cache par la relance des contrôles), et propose pour chacune
les trois phrases du document qui partagent le plus de mots et de nombres avec la valeur.
Le jugement (soutenue, partielle, non_soutenue, introuvable) est ensuite porté à la main
dans le fichier, avec le passage retenu ; `bilan` en fait le décompte.

Limites : le document relu est la version actuelle de la page, pas forcément celle
consultée lors de l'extraction ; seules les sources relisibles automatiquement entrent
dans l'échantillon (surtout Wikipédia) ; le jugement est celui d'un relecteur, pas d'un
expert du groupe ; l'échantillon mesure la fidélité à la source consultée, pas la vérité
biologique.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "skills" / "fiche"))
from efr.affirmations import parcourir as affirmations  # noqa: E402


def normaliser(t: str) -> list[str]:
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z]{4,}|\d+", t)


def phrases(texte: str) -> list[str]:
    texte = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^/]*/>|\{\{[^{}]*\}\}|\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", texte, flags=re.S)
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+|\n+", texte) if len(p.strip()) > 30]


def candidats(valeur: str, texte: str, n: int = 3) -> list[str]:
    cles = set(normaliser(valeur))
    nombres = {c for c in cles if c.isdigit()}
    notees = []
    for p in phrases(texte):
        mots = set(normaliser(p))
        score = len(cles & mots) + 2 * len(nombres & mots)
        if score:
            notees.append((score, p[:400]))
    return [p for _, p in sorted(notees, key=lambda x: -x[0])[:n]]


def tirer(dossier: Path, par_fiche: int, graine: int, cache: Path) -> list[dict]:
    rnd = random.Random(graine)
    tirage = []
    for f in sorted(dossier.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        eligibles = []
        for chemin, a in affirmations(doc):
            url = a.get("url") or ""
            texte_f = cache / (hashlib.md5(url.encode(), usedforsecurity=False).hexdigest() + ".txt")
            if url and texte_f.exists() and texte_f.stat().st_size > 500 and "/familles/" in chemin:
                eligibles.append((chemin, a, texte_f))
        for chemin, a, texte_f in rnd.sample(eligibles, min(par_fiche, len(eligibles))):
            texte = texte_f.read_text(encoding="utf-8")
            tirage.append(
                {
                    "fiche": f.stem,
                    "chemin": chemin,
                    "valeur": a["valeur"],
                    "url": a["url"],
                    "origine": a.get("origine"),
                    "empreinte_document": hashlib.sha256(texte.encode()).hexdigest(),
                    "passages_candidats": candidats(json.dumps(a["valeur"], ensure_ascii=False), texte),
                    "jugement": None,
                    "passage_retenu": None,
                    "commentaire": None,
                }
            )
    return tirage


def bilan(fichier: Path) -> dict:
    items = json.loads(fichier.read_text(encoding="utf-8"))
    compte: dict[str, int] = {}
    for it in items:
        compte[it["jugement"] or "non_juge"] = compte.get(it["jugement"] or "non_juge", 0) + 1
    return {
        "total": len(items),
        "jugements": compte,
        "soutenues_ou_partielles": round(100 * (compte.get("soutenue", 0) + compte.get("partielle", 0)) / max(len(items), 1), 1),
    }


def main(argv: list[str]) -> int:
    if argv[0] == "tirer":
        dossier = Path(argv[1])
        par_fiche = int(argv[argv.index("--par-fiche") + 1]) if "--par-fiche" in argv else 3
        graine = int(argv[argv.index("--graine") + 1]) if "--graine" in argv else 20261128
        cache = Path(argv[argv.index("--textes") + 1])
        json.dump(tirer(dossier, par_fiche, graine, cache), sys.stdout, ensure_ascii=False, indent=1)
    else:
        json.dump(bilan(Path(argv[1])), sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
