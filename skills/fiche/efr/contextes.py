"""Contextes et valeurs comparables.

Un contexte réunit ce qui fait qu'une valeur s'applique : taxon, territoire, période,
population, stade, condition sauvage ou captive. Les valeurs numériques sont converties
dans une unité de base pour être comparées ; deux formulations textuelles ne sont jamais
traitées comme une contradiction par défaut.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .texte import normaliser

UNITES: dict[str, tuple[str, float]] = {
    "mm": ("longueur", 1.0),
    "cm": ("longueur", 10.0),
    "m": ("longueur", 1000.0),
    "km": ("longueur", 1e6),
    "mg": ("masse", 0.001),
    "g": ("masse", 1.0),
    "kg": ("masse", 1000.0),
    "h": ("duree", 1 / 24),
    "heure": ("duree", 1 / 24),
    "heures": ("duree", 1 / 24),
    "j": ("duree", 1.0),
    "jour": ("duree", 1.0),
    "jours": ("duree", 1.0),
    "semaine": ("duree", 7.0),
    "semaines": ("duree", 7.0),
    "mois": ("duree", 30.44),
    "an": ("duree", 365.25),
    "ans": ("duree", 365.25),
    "annee": ("duree", 365.25),
    "annees": ("duree", 365.25),
    "°c": ("temperature", 1.0),
    "c": ("temperature", 1.0),
    "m2": ("surface", 1.0),
    "m²": ("surface", 1.0),
    "ha": ("surface", 1e4),
    "km2": ("surface", 1e6),
    "km²": ("surface", 1e6),
}
TERRITOIRES = {
    "france": "france",
    "france metropolitaine": "france",
    "france hexagonale": "france hexagonale",
    "france hexagonale et corse": "france",
    "metropole": "france",
    "hexagone": "france hexagonale",
    "corse": "corse",
}
CAPTIVITE = {
    "captivite": "captivite",
    "captif": "captivite",
    "en captivite": "captivite",
    "elevage": "captivite",
    "sauvage": "sauvage",
    "nature": "sauvage",
    "milieu naturel": "sauvage",
}


def normaliser_territoire(t: str | None) -> str | None:
    if not t:
        return None
    n = normaliser(t)
    return TERRITOIRES.get(n, n)


def normaliser_condition(t: str | None) -> str | None:
    if not t:
        return None
    n = normaliser(t)
    return CAPTIVITE.get(n, n)


def cle_contexte(a: dict) -> tuple:
    """Clé de contexte normalisée (l'unité n'en fait pas partie : elle est convertie)."""
    return (
        normaliser(a["taxon"]) if a.get("taxon") else None,
        normaliser_territoire(a.get("territoire")),
        normaliser(a["periode"]) if a.get("periode") else None,
        normaliser(a["population"]) if a.get("population") else None,
        normaliser(a["stade_ou_saison"]) if a.get("stade_ou_saison") else None,
        normaliser_condition(a.get("contexte")),
    )


def decrire_contexte(cle: tuple) -> dict:
    noms = ("taxon", "territoire", "periode", "population", "stade_ou_saison", "condition")
    return {n: v for n, v in zip(noms, cle, strict=False) if v}


@dataclass(frozen=True)
class Mesure:
    """Intervalle dans l'unité de base d'une dimension (bornes égales pour une valeur unique)."""

    dimension: str
    bas: float
    haut: float

    def equivalente(self, autre: Mesure, tolerance: float = 0.02) -> bool:
        if self.dimension != autre.dimension:
            return False
        echelle = max(abs(self.haut), abs(autre.haut), 1e-9)
        return abs(self.bas - autre.bas) <= tolerance * echelle and abs(self.haut - autre.haut) <= tolerance * echelle

    def chevauche(self, autre: Mesure) -> bool:
        return self.dimension == autre.dimension and self.bas <= autre.haut and autre.bas <= self.haut


_NOMBRE = r"(\d+(?:[  ]\d{3})*(?:[.,]\d+)?)"
_MESURE = re.compile(
    rf"^\s*(?:environ|env\.|~|de|entre)?\s*{_NOMBRE}\s*(°?[^\W\d_]+²?)?\s*(?:(?:à|a|-|–|et)\s*{_NOMBRE})?\s*(°?[^\W\d_]+²?)?\s*$"
)


def _nombre(t: str) -> float:
    return float(t.replace(" ", "").replace(" ", "").replace(",", "."))


def mesure(valeur: object, unite: str | None = None) -> Mesure | None:
    """Mesure d'une valeur courte (« 9 cm », « 50 à 65 mm », « 700-4500 » avec unité « œufs »),
    ou ``None`` si la valeur est un texte. N'invente pas d'unité : un nombre sans unité ni
    unité déclarée est une dimension « nombre »."""
    if isinstance(valeur, (int, float)):
        texte = str(valeur)
    elif isinstance(valeur, str):
        texte = valeur
    else:
        return None
    m = _MESURE.match(texte.lower().strip())
    if not m:
        return None
    bas = _nombre(m.group(1))
    haut = _nombre(m.group(3)) if m.group(3) else bas
    u = (m.group(4) or m.group(2) or unite or "").strip().lower()
    if u in UNITES:
        dimension, facteur = UNITES[u]
    elif u in ("", "x"):
        dimension, facteur = "nombre", 1.0
    else:
        dimension, facteur = f"nombre:{normaliser(u)}", 1.0
    if haut < bas:
        bas, haut = haut, bas
    return Mesure(dimension, bas * facteur, haut * facteur)
