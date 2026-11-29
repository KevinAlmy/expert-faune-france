"""Recherche de photos candidates sous licence réutilisable (Wikimedia Commons, iNaturalist).

Ce module collecte ; il ne décide pas. La décision (retenue ou écartée) est prise par
``diffusion.choisir_photos`` après le contrôle visuel. Le rattachement à l'espèce est qualifié :
``indice_fort`` (fichier d'une catégorie Commons reliée à l'élément Wikidata dont le nom
scientifique est vérifié, ou image principale de cet élément), ``indice`` (observation
iNaturalist « qualité recherche ») ; ni l'un ni l'autre n'est une garantie d'identification.
Aucune version de licence n'est inventée ; aucune coordonnée n'est conservée.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import urllib.parse
from pathlib import Path

from . import licences, reseau
from .erreurs import ErreurReseau

LABELS_COMMONS = [
    ("Assessments", 4.0, "Featured picture de Commons"),
    ("VI", 3.5, "Valued image de Commons"),
    ("QualityImage", 3.0, "Quality image de Commons"),
]


def _json(url: str) -> dict:
    return json.loads(reseau.obtenir(url, types=("application/json", "application/vnd")).texte())


def nettoyer_auteur(texte: str) -> str:
    t = re.sub(r"<[^>]+>", "", html.unescape(texte or ""))
    m = re.match(r"No machine-readable author provided\.\s*(.+?)\s+assumed", t)
    if m:
        t = m.group(1)
    t = t.replace("'''", "").replace("''", "")
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", t)
    t = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", t)
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    return re.sub(r"\s+", " ", t).strip(" .;,")


def licence_et_auteur_wikitexte(wikitexte: str) -> tuple[licences.Licence, str]:
    modeles = [m.strip() for m in re.findall(r"\{\{\s*([^|}]+)", wikitexte) if m.strip().lower() != "self"]
    for bloc in re.findall(r"\{\{\s*self\s*\|([^}]*)\}\}", wikitexte, flags=re.I):
        modeles += [x.strip() for x in bloc.split("|") if "=" not in x]
    lic = licences.plus_permissive([m for m in modeles if re.match(r"(?i)(cc|pd|gfdl|public)", m)])
    m = re.search(r"\|\s*(?:author|auteur)\s*=\s*(.+)", wikitexte, flags=re.I)
    return lic, nettoyer_auteur(m.group(1)) if m else ""


def url_miniature_commons(fichier: str, largeur: int = 1280) -> str:
    nom = fichier.replace(" ", "_")
    h = hashlib.md5(nom.encode("utf-8"), usedforsecurity=False).hexdigest()  # chemin Commons, pas un usage de sécurité
    q = urllib.parse.quote(nom)
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{largeur}px-{q}"


def element_wikidata(nom: str) -> tuple[str, dict] | None:
    titre = urllib.parse.quote(nom.replace(" ", "_"))
    try:
        r = reseau.obtenir(f"https://www.wikidata.org/wiki/Special:ItemByTitle/specieswiki/{titre}")
        qid = r.url.rstrip("/").rsplit("/", 1)[-1]
        if not re.fullmatch(r"Q\d+", qid):
            return None
        donnees = _json(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
    except ErreurReseau:
        return None
    for q, entite in donnees.get("entities", {}).items():
        noms = [c["mainsnak"].get("datavalue", {}).get("value") for c in entite.get("claims", {}).get("P225", [])]
        if nom in noms:
            return q, entite
    return None


def infos_commons(fichier: str) -> dict:
    titre = urllib.parse.quote("File:" + fichier.replace(" ", "_"))
    infos: dict = {"url_page": f"https://commons.wikimedia.org/wiki/{titre}", "url_image": url_miniature_commons(fichier)}
    try:
        api = _json(
            f"https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata|size&titles={titre}"
        )
        ii = next(iter(api["query"]["pages"].values()))["imageinfo"][0]
        meta = ii.get("extmetadata", {})
        lic = licences.lire(meta.get("LicenseShortName", {}).get("value", ""))
        infos.update(
            licence=lic,
            auteur=nettoyer_auteur(meta.get("Artist", {}).get("value", "")),
            largeur=ii.get("width"),
            hauteur=ii.get("height"),
            lecture="API Commons",
        )
        return infos
    except (ErreurReseau, KeyError, StopIteration, json.JSONDecodeError):
        pass
    try:
        texte = reseau.obtenir(f"https://commons.wikimedia.org/w/index.php?title={titre}&action=raw").texte()
        lic, auteur = licence_et_auteur_wikitexte(texte)
        infos.update(licence=lic, auteur=auteur, lecture="texte source de la page")
    except ErreurReseau as e:
        infos.update(licence=licences.Licence("inconnue"), auteur="", lecture=f"page illisible : {e}")
    return infos


def recherche_commons(requete: str, limite: int = 6) -> list[str]:
    try:
        page = reseau.obtenir(
            "https://commons.wikimedia.org/w/index.php?ns6=1&fulltext=1&limit=20&search=" + urllib.parse.quote(requete)
        ).texte()
    except ErreurReseau:
        return []
    vus: list[str] = []
    for t in re.findall(r'title="File:([^"]+)"', page):
        t = html.unescape(t)
        if t not in vus and t.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            vus.append(t)
    return vus[:limite]


def candidates_commons(nom: str) -> list[dict]:
    trouve = element_wikidata(nom)
    if not trouve:
        return []
    qid, entite = trouve
    rev = entite.get("claims", {})
    categorie = next((c["mainsnak"]["datavalue"]["value"] for c in rev.get("P373", []) if c["mainsnak"].get("datavalue")), nom)
    candidats: dict[str, tuple[float, str]] = {}
    for modele, rang, label in LABELS_COMMONS:
        for f in recherche_commons(f'incategory:"{categorie.replace(" ", "_")}" hastemplate:"{modele}"'):
            candidats.setdefault(f, (rang, label))
    for c in rev.get("P18", []):
        f = c["mainsnak"].get("datavalue", {}).get("value")
        if f:
            candidats.setdefault(f, (2.0, "image principale de l'élément Wikidata"))
    sortie = []
    for f, (rang, label) in list(candidats.items())[:12]:
        infos = infos_commons(f)
        sortie.append(
            {
                "source": "Wikimedia Commons",
                "titre": f,
                **infos,
                "rang_qualite": rang,
                "qualite": label,
                "identite": "indice_fort",
                "verification": f"fichier de la catégorie Commons « {categorie} » reliée à l'élément Wikidata {qid} "
                f"(nom scientifique P225 « {nom} ») : indice fort, pas une garantie",
            }
        )
    return sortie


def auteur_inaturalist(photo: dict, observation: dict) -> str:
    texte = re.sub(r"^\(c\)\s*|,?\s*(some|no|all) rights reserved.*$", "", photo.get("attribution") or "", flags=re.I)
    nom = nettoyer_auteur(photo.get("attribution_name") or texte)
    if not nom:
        u = observation.get("user") or {}
        nom = u.get("name") or u.get("login") or ""
    return nom


def candidates_inaturalist(nom: str, commercial: bool) -> list[dict]:
    codes = ["cc0", "cc-by", "cc-by-sa"] + ([] if commercial else ["cc-by-nc", "cc-by-nc-sa"])
    try:
        r = _json(
            "https://api.inaturalist.org/v1/observations?quality_grade=research&order_by=votes&per_page=15"
            f"&photo_license={','.join(codes)}&taxon_name=" + urllib.parse.quote(nom)
        )
    except ErreurReseau:
        return []
    sortie = []
    for obs in r.get("results", []):
        taxon = obs.get("taxon") or {}
        if taxon.get("name") != nom or taxon.get("rank") != "species" or not obs.get("photos"):
            continue
        p = obs["photos"][0]
        lic = licences.lire(p.get("license_code"))
        if lic.code not in codes:
            continue
        dims = p.get("original_dimensions") or {}
        fav = obs.get("faves_count") or 0
        sortie.append(
            {
                "source": "iNaturalist",
                "titre": f"Photo iNaturalist {p.get('id')}",
                "url_page": f"https://www.inaturalist.org/photos/{p.get('id')}",
                "url_image": (p.get("url") or "").replace("/square.", "/large."),
                "licence": lic,
                "auteur": auteur_inaturalist(p, obs),
                "largeur": dims.get("width"),
                "hauteur": dims.get("height"),
                "rang_qualite": 1.0 + min(fav, 20) / 5,
                "qualite": f"observation classée par votes ({fav} favoris)",
                "identite": "indice",
                "verification": f"observation iNaturalist {obs.get('id')} « qualité recherche » : indice, pas une garantie",
            }
        )
    return sortie


def orientation(largeur: int | None, hauteur: int | None) -> str:
    if not largeur or not hauteur:
        return "inconnue"
    r = largeur / hauteur
    return "paysage" if r >= 1.2 else "portrait" if r <= 0.9 else "carre"


def fiche_candidate(c: dict) -> dict:
    lic: licences.Licence = c["licence"]
    auteur = c.get("auteur") or None
    credit = f"Photo : {auteur or 'auteur non indiqué'}, {lic.libelle}" + (f" ({lic.url})" if lic.url else "") + f", via {c['source']}"
    return {
        "source": c["source"],
        "url_page": c["url_page"],
        "url_image": c["url_image"],
        "titre": c["titre"],
        "auteur": auteur,
        "licence": lic.code,
        "licence_libelle": lic.libelle,
        "licence_url": lic.url,
        "largeur": c.get("largeur"),
        "hauteur": c.get("hauteur"),
        "orientation_origine": orientation(c.get("largeur"), c.get("hauteur")),
        "qualite": c.get("qualite"),
        "identite": c["identite"],
        "verification": c["verification"],
        "credit": credit,
        "consulte_le": dt.date.today().isoformat(),
        "rang_qualite": c.get("rang_qualite", 1.0),
    }


def chercher(nom: str, commercial: bool = True) -> list[dict]:
    """Candidates classées par qualité (sans décision)."""
    brutes = candidates_commons(nom) + candidates_inaturalist(nom, commercial)
    fiches = [fiche_candidate(c) for c in brutes]
    return sorted(fiches, key=lambda c: -(c["rang_qualite"] + min(max(c.get("largeur") or 0, c.get("hauteur") or 0), 4000) / 4000))


def telecharger(candidates: list[dict], dossier: Path) -> None:
    """Télécharge les images pour le contrôle visuel (dossier d'exécution temporaire, tailles bornées)."""
    from . import fichiers

    for i, c in enumerate(candidates, 1):
        try:
            r = reseau.obtenir(c["url_image"], types=("image/",), taille_max=15 * 1024 * 1024)
            c["fichier_local"] = str(fichiers.ecrire_atomique(Path(dossier) / f"candidate-{i}.jpg", r.contenu))
        except ErreurReseau as e:
            c["telechargement"] = f"échec : {e}"
