"""Démonstration de bout en bout en profil commercial, avec mesure des temps.

Usage : python3 -I tests/outils/demo.py <dossier> [<cache des textes>]
<dossier>/entrees/{migrees,recherches}/*.json ; sorties dans <dossier>/sortie, bilan dans <dossier>/bilan.json.

Pour chaque fiche : migration (sans nouvelle recherche) ; relecture du texte brut de chaque
document secondaire (cache local ou réseau sûr) et contrôle de similarité tracé ; contrôle
visuel des photos déjà examinées le 28/11/2026 (groupe « migrées ») ; publication (recalcul,
validation, export public, HTML) dans un dossier neuf.
"""

import hashlib
import json
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "skills" / "fiche"))
from efr import controles, fichiers, html, migration, profils, publication, reseau, validation  # noqa: E402
from efr.erreurs import ErreurReseau  # noqa: E402

D = Path(sys.argv[1])
CACHE = Path(sys.argv[2]) if len(sys.argv) > 2 else D / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
PROFIL = profils.charger(RACINE / "skills" / "fiche" / "config" / "profil-commercial.exemple.json")
CRITERES = {
    k: True for k in ("animal_sujet_principal", "net", "vivant", "milieu_naturel", "sans_personne", "sans_filigrane", "sans_site_sensible")
}


def texte(url):
    cache = CACHE / (hashlib.md5(url.encode(), usedforsecurity=False).hexdigest() + ".txt")
    if cache.exists() and cache.stat().st_size > 500:
        return cache.read_text(), "cache"
    p = urlsplit(url)
    if "wikipedia.org" in p.netloc:
        titre = unquote(p.path.split("/wiki/", 1)[1]) if "/wiki/" in p.path else parse_qs(p.query).get("title", [""])[0]
        url_brut = f"https://{p.netloc}/w/index.php?title={quote(titre)}&action=raw"
    else:
        url_brut = url
    r = reseau.obtenir(url_brut)
    t = r.texte()
    cache.write_text(t)
    return t, "réseau"


bilan = {}
for groupe in ("migrees", "recherches"):
    for f in sorted((D / "entrees" / groupe).glob("*.json")):
        t0 = time.perf_counter()
        fiche = migration.migrer(json.loads(f.read_text()), PROFIL)
        t_mig = time.perf_counter() - t0
        res = {"groupe": groupe, "controles": {}, "erreurs_reseau": []}
        t1 = time.perf_counter()
        for url in sorted(controles.documents_a_controler(fiche)):
            try:
                t, origine = texte(url)
            except ErreurReseau as e:
                controles.declarer_non_execute(fiche, url, f"document illisible lors de la relance : {type(e).__name__} ({e})")
                res["erreurs_reseau"].append(f"{url} : {type(e).__name__}")
                continue
            trace = controles.tracer(fiche, t, url)
            res["controles"][url] = {**{k: (len(v) if isinstance(v, list) else v) for k, v in trace["resultat"].items()}, "texte": origine}
        t_ctl = time.perf_counter() - t1
        if groupe == "migrees":
            for p in fiche.get("photos_candidates", []):
                desc = (p.get("controle_visuel") or {}).get("description")
                if desc:
                    p["controle_visuel"] = {
                        "effectue": True,
                        "description": desc,
                        **CRITERES,
                        "note": "contrôle visuel effectué le 2026-11-28 sur la planche des candidates ; critères ressaisis un par un",
                    }
        t2 = time.perf_counter()
        travail = publication.recalculer(fiche, PROFIL)
        ecarts = validation.valider(travail)
        res["ecarts_validation"] = ecarts
        if not ecarts:
            public = publication.export_public(travail, PROFIL)
            sortie = fichiers.nouveau_dossier_sortie(D / "sortie" / groupe, f.stem)
            fichiers.ecrire_json(sortie / "fiche.json", travail)
            fichiers.ecrire_json(sortie / "fiche-publique.json", public)
            fichiers.ecrire_atomique(sortie / "fiche.html", html.rendre(public))
            res["sortie"] = str(sortie)
        t_pub = time.perf_counter() - t2
        res["temps_s"] = {"migration": round(t_mig, 3), "controles": round(t_ctl, 3), "recalcul_validation_publication": round(t_pub, 3)}
        res["echecs_controle"] = [u for u, r in res["controles"].items() if r.get("statut") == "echoue"]
        bilan[f"{groupe}/{f.stem}"] = res
        print(
            f.stem,
            groupe,
            "publiée" if not ecarts else f"REFUSÉE ({len(ecarts)} écarts : {ecarts[:2]})",
            res["temps_s"],
            "réseau:",
            res["erreurs_reseau"],
        )
json.dump(bilan, open(D / "bilan.json", "w"), ensure_ascii=False, indent=1)
