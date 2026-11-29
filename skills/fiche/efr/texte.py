"""Normalisation de textes : accents, casse, mots ; empreintes canoniques."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any


def sans_accents(texte: str) -> str:
    """Retire les accents (forme NFD, marques combinantes supprimées)."""
    return "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, ponctuation réduite à des espaces."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s-]", " ", sans_accents(texte).lower())).strip()


def mots(texte: str) -> list[str]:
    """Mots alphanumériques normalisés."""
    return re.findall(r"[a-z0-9]+", sans_accents(texte).lower())


def json_canonique(valeur: Any) -> str:
    """Sérialisation stable (clés triées, sans espace superflu)."""
    return json.dumps(valeur, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def empreinte(donnees: str | bytes) -> str:
    """SHA-256 hexadécimal."""
    brut = donnees.encode("utf-8") if isinstance(donnees, str) else donnees
    return hashlib.sha256(brut).hexdigest()
