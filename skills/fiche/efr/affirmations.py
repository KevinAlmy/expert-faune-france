"""Parcours des affirmations et propriétés des preuves (un seul endroit pour tout le skill)."""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from .texte import normaliser

NATURES = ("primaire", "synthese", "secondaire")


def parcourir(document: Any, chemin: str = "") -> Iterator[tuple[str, dict]]:
    """Toutes les affirmations d'un document (objets portant ``valeur`` et ``source``), avec leur chemin JSON."""
    if isinstance(document, dict):
        if "valeur" in document and "source" in document:
            yield chemin, document
        for cle, enfant in document.items():
            yield from parcourir(enfant, f"{chemin}/{cle}")
    elif isinstance(document, list):
        for i, enfant in enumerate(document):
            yield from parcourir(enfant, f"{chemin}[{i}]")


def affirmations_de_champs(fiche: dict) -> Iterator[tuple[str, str, str, dict]]:
    """(famille, champ, chemin, affirmation) pour les affirmations des familles."""
    for nom_famille, famille in (fiche.get("familles") or {}).items():
        for nom_champ, champ in (famille.get("champs") or {}).items():
            for i, a in enumerate(champ.get("affirmations") or []):
                yield nom_famille, nom_champ, f"/familles/{nom_famille}/champs/{nom_champ}/affirmations[{i}]", a


def nature(a: dict) -> str:
    """Nature du document consulté. Une nature absente est inconnue : elle n'est pas devinée,
    sauf pour l'ancien marqueur ``niveau: complement`` (fiches 0.1), qui désignait une source secondaire."""
    n = a.get("nature_source")
    if n in NATURES:
        return n
    return "secondaire" if a.get("niveau") == "complement" else "inconnue"


def ouvrage_lu(a: dict) -> bool:
    """L'ouvrage d'origine a-t-il été lu ? Faux tant que ce n'est pas affirmé explicitement,
    sauf si la source consultée est elle-même l'origine."""
    if "ouvrage_consulte" in a:
        return bool(a["ouvrage_consulte"])
    return bool(a.get("origine")) and a.get("origine") == a.get("source")


def reference_identifiee(a: dict) -> bool:
    """La source secondaire cite-t-elle un ouvrage pour cette valeur ? L'absence de renseignement
    ne vaut pas citation (et ne prouve pas l'indépendance)."""
    if nature(a) != "secondaire":
        return bool(a.get("origine"))
    return a.get("reference_citee") is True and bool(a.get("origine")) and a.get("origine") != a.get("source")


_DOI = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)


def cle_origine(a: dict) -> str | None:
    """Clé d'indépendance d'une origine : DOI si présent, sinon premier auteur + année.
    Deux portails ou deux formulations d'une même étude donnent la même clé. ``None`` si
    l'origine n'est pas identifiable (elle ne peut alors pas compter comme preuve indépendante)."""
    if nature(a) == "secondaire" and not reference_identifiee(a):
        return None
    if a.get("cle_origine"):
        return str(a["cle_origine"])
    texte = " ".join(str(a.get(k) or "") for k in ("doi", "origine"))
    m = _DOI.search(texte)
    if m:
        return "doi:" + m.group(0).lower().rstrip(".,;)")
    origine = normaliser(str(a.get("origine") or ""))
    if not origine:
        return None
    annee = re.search(r"\b(1[6-9]\d\d|20\d\d)\b", origine)
    premier = re.match(r"[a-z][a-z'-]+", origine)
    if annee and premier:
        return f"{premier.group(0)}:{annee.group(1)}"
    return origine
