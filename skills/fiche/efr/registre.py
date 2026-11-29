"""Registre des ressources : chargement validé et résolution stricte d'une ressource.

Une ressource n'est reconnue que par des éléments vérifiables : hôte réel de l'URL (exact,
ou sous-domaine si le registre l'autorise, avec frontière de point), chemin, DOI. Aucun
mot-clé du titre, aucune ressource par défaut : une source inconnue reste inconnue.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

from . import schemas
from .erreurs import ErreurConfiguration

CHEMIN_DEFAUT = Path(__file__).resolve().parent.parent / "config" / "ressources.json"
_DOI = re.compile(r"10\.\d{4,9}/[^\s\"<>?#]+", re.I)


@lru_cache(maxsize=8)
def charger(chemin: str | None = None) -> dict:
    """Charge et valide le registre ; une configuration invalide est refusée."""
    p = Path(chemin) if chemin else CHEMIN_DEFAUT
    try:
        registre = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ErreurConfiguration(f"registre illisible : {p} ({e})") from e
    ecarts = schemas.erreurs(registre, "ressources.schema.json")
    if ecarts:
        raise ErreurConfiguration(f"registre invalide ({p}) : " + " ; ".join(ecarts[:5]))
    ids = [r["id"] for r in registre["ressources"]]
    if len(ids) != len(set(ids)):
        raise ErreurConfiguration("registre invalide : identifiants en double")
    return registre


def hote(url: str | None) -> str | None:
    """Hôte réel d'une URL http(s), en minuscules, sans point final ; ``None`` sinon."""
    if not url:
        return None
    try:
        p = urlsplit(url.strip())
    except ValueError:
        return None
    if p.scheme not in ("http", "https") or not p.hostname:
        return None
    return p.hostname.rstrip(".").lower()


def doi(texte: str | None) -> str | None:
    if not texte:
        return None
    m = _DOI.search(unquote(texte))
    return m.group(0).lower().rstrip(".,;)") if m else None


def _hote_correspond(h: str, attendu: str, sous_domaines: bool) -> bool:
    return h == attendu or (sous_domaines and h.endswith("." + attendu))


def _correspond(r: dict, url: str | None, doi_affirmation: str | None) -> bool:
    c = r["correspondance"]
    d = doi(url) or doi_affirmation
    if d and c.get("doi") and any(d == x or d.startswith(x + ".") for x in (x.lower() for x in c["doi"])):
        return True
    h = hote(url)
    if h is None or not any(_hote_correspond(h, x, c["sous_domaines"]) for x in c["hotes"]):
        return False
    if c.get("doi_quelconque"):
        return d is not None
    chemins = c.get("chemins") or []
    if chemins:
        chemin = urlsplit(url or "").path
        return any(chemin.startswith(x) for x in chemins)
    return True


@dataclass(frozen=True)
class Resolution:
    """Résultat de la résolution : ressource (ou ``None``), jeu d'origine et motif."""

    ressource: dict | None
    jeu_origine: str
    motif: str


def jeu_origine(r: dict, a: dict) -> str:
    """Jeu d'origine compté dans le journal : le même jeu diffusé par plusieurs sites reste un seul jeu."""
    reut = a.get("reutilisation") or {}
    if reut.get("jeu_origine"):
        return str(reut["jeu_origine"])
    modele = r["jeu_origine"]
    if "<" not in modele:
        return modele
    prefixe = modele.split(":")[0]
    if r["id"] == "wikipedia":
        return f"wikipedia:{(hote(a.get('url')) or '?').split('.')[0]}"
    if r["id"] == "publication":
        return f"publication:{doi(a.get('url')) or doi(a.get('doi')) or '?'}"
    if r["id"] == "sites_droits_reserves":
        return f"site:{hote(a.get('url'))}"
    ident = reut.get("identifiant_element") or a.get("url") or a.get("origine")
    return f"{prefixe}:{ident}"


def resoudre(a: dict, registre: dict | None = None) -> Resolution:
    """Ressource d'une affirmation ou d'un média. Contrôle la cohérence d'un identifiant
    explicitement fourni avec l'URL : en cas de désaccord, la ressource est indéterminée."""
    registre = registre or charger()
    reut = a.get("reutilisation") or {}
    url = a.get("url")
    d = doi(a.get("doi"))
    par_url = [r for r in registre["ressources"] if _correspond(r, url, d)]
    # Une correspondance par chemin ou DOI est plus précise qu'une correspondance par hôte seul.
    par_url.sort(key=lambda r: -(len(r["correspondance"].get("chemins") or []) + 2 * len(r["correspondance"].get("doi") or [])))
    explicite = reut.get("ressource")
    par_id = {r["id"]: r for r in registre["ressources"]}
    if explicite is not None:
        if explicite not in par_id:
            return Resolution(None, f"inconnu:{explicite}", f"ressource « {explicite} » absente du registre")
        if url and par_url and par_url[0]["id"] != explicite:
            return Resolution(
                None,
                f"incoherent:{explicite}",
                f"identifiant « {explicite} » incohérent avec l'URL (reconnue comme « {par_url[0]['id']} »)",
            )
        if url and not par_url:
            return Resolution(None, f"incoherent:{explicite}", f"identifiant « {explicite} » non confirmé par l'URL {hote(url)}")
        r = par_id[explicite]
        return Resolution(r, jeu_origine(r, a), "identifiant fourni" + (" et confirmé par l'URL" if url else " sans URL"))
    if par_url:
        r = par_url[0]
        return Resolution(r, jeu_origine(r, a), f"reconnue par {'le DOI' if d or doi(url) else 'l’hôte'} {hote(url) or d}")
    return Resolution(
        None, f"inconnu:{hote(url) or a.get('origine') or a.get('source') or '?'}", "source absente du registre : droits non établis"
    )
