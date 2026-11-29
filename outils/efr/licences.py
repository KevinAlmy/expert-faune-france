"""Lecture et normalisation des licences : un seul endroit pour tout le skill.

Règle : on ne déduit jamais une version absente. Une licence sans version reste
« CC BY » sans lien versionné ; le lien vers le texte de la licence n'est produit que
si la version est connue.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

CODES = ("cc0", "pd", "cc-by", "cc-by-sa", "cc-by-nc", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd", "lo", "gfdl", "arr", "inconnue")
LIBELLES = {
    "cc0": "CC0",
    "pd": "Domaine public",
    "cc-by": "CC BY",
    "cc-by-sa": "CC BY-SA",
    "cc-by-nc": "CC BY-NC",
    "cc-by-nc-sa": "CC BY-NC-SA",
    "cc-by-nd": "CC BY-ND",
    "cc-by-nc-nd": "CC BY-NC-ND",
    "lo": "Licence Ouverte",
    "gfdl": "GFDL",
    "arr": "Droits réservés",
    "inconnue": "Licence inconnue",
}


@dataclass(frozen=True)
class Licence:
    """Licence normalisée. ``version`` vaut ``None`` quand la source ne l'indique pas."""

    code: str
    version: str | None = None

    @property
    def libelle(self) -> str:
        base = LIBELLES[self.code]
        return f"{base} {self.version}" if self.version and self.code not in ("pd", "arr", "inconnue") else base

    @property
    def url(self) -> str | None:
        """Lien vers le texte de la licence, seulement si la version est connue."""
        if self.code == "cc0" and self.version:
            return f"https://creativecommons.org/publicdomain/zero/{self.version}/"
        if self.code.startswith("cc-by") and self.version:
            return f"https://creativecommons.org/licenses/{self.code[3:]}/{self.version}/"
        if self.code == "lo" and self.version == "2.0":
            return "https://www.etalab.gouv.fr/licence-ouverte-open-licence/"
        return None

    @property
    def connue(self) -> bool:
        return self.code not in ("inconnue",)

    @property
    def attribution(self) -> bool:
        return self.code.startswith("cc-by") or self.code in ("lo", "gfdl")

    @property
    def non_commerciale(self) -> bool:
        return "-nc" in self.code

    @property
    def sans_modification(self) -> bool:
        return self.code.endswith("-nd")

    @property
    def partage_identique(self) -> bool:
        return self.code.endswith("-sa") or self.code == "gfdl"

    @property
    def libre_sans_condition(self) -> bool:
        return self.code in ("cc0", "pd")


def lire(texte: str | None) -> Licence:
    """Normalise une mention de licence : « CC BY-SA 4.0 », « cc-by-nc », « CC0 », URL Creative Commons…"""
    if not texte:
        return Licence("inconnue")
    t = texte.strip().lower()
    m_url = re.search(r"creativecommons\.org/(?:licenses|publicdomain)/([a-z-]+)/(\d(?:\.\d)?)", t)
    if m_url:
        nom, version = m_url.group(1), m_url.group(2)
        if nom in ("zero",):
            return Licence("cc0", version)
        if nom == "mark":
            return Licence("pd")
        code = "cc-" + nom
        return Licence(code, version) if code in CODES else Licence("inconnue")
    t = t.replace("_", "-").replace(" ", "-")
    if t.startswith(("cc0", "cc-zero", "cc-0")) or t in ("zero", "public-domain-dedication"):
        m = re.search(r"(\d\.\d)", t)
        return Licence("cc0", m.group(1) if m else None)
    if t.startswith(("pd", "public-domain", "domaine-public", "pdm")):
        return Licence("pd")
    if "licence-ouverte" in t or "etalab" in t or t in ("lo", "lo-2.0", "open-licence"):
        m = re.search(r"(\d\.\d)", t)
        return Licence("lo", m.group(1) if m else None)
    m = re.match(r"(?:cc-)?by((?:-nc)?(?:-sa|-nd)?)(?:-(\d(?:\.\d)?))?(?:-|$)", t.removeprefix("cc-"))
    if m and (t.startswith("cc-by") or t.startswith("by")):
        return Licence("cc-by" + m.group(1), m.group(2))
    if "gfdl" in t or "gnu-free-documentation" in t:
        return Licence("gfdl")
    if t in ("arr", "all-rights-reserved", "droits-reserves", "tous-droits-reserves") or "copyright" in t:
        return Licence("arr")
    return Licence("inconnue")


def plus_permissive(mentions: list[str]) -> Licence:
    """Fichier proposé sous plusieurs licences au choix : la plus permissive réutilisable."""
    ordre = ["cc0", "pd", "cc-by", "lo", "cc-by-sa", "cc-by-nc", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd", "gfdl", "arr", "inconnue"]
    lues = [lire(m) for m in mentions]
    lues = [x for x in lues if x.connue] or [Licence("inconnue")]
    return min(lues, key=lambda x: ordre.index(x.code))
