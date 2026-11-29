"""Chargement et validation par schéma JSON. ``jsonschema`` est obligatoire : son absence
est une erreur, jamais une validation réussie."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .erreurs import ErreurDependance

DOSSIER = Path(__file__).resolve().parent.parent / "schemas"


@lru_cache(maxsize=None)
def charger(nom: str) -> dict:
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def _validateur(nom: str) -> Any:
    try:
        from jsonschema import Draft202012Validator, FormatChecker
        from referencing import Registry, Resource
    except ImportError as e:  # pragma: no cover - testé par simulation
        raise ErreurDependance(
            "Le paquet « jsonschema » est obligatoire pour valider (pip install -r requirements.txt) : "
            "aucune validation partielle n'est rendue."
        ) from e
    ressources = []
    for f in DOSSIER.glob("*.schema.json"):
        contenu = charger(f.name)
        ressources += [(contenu["$id"], Resource.from_contents(contenu)), (f.name, Resource.from_contents(contenu))]
    return Draft202012Validator(charger(nom), registry=Registry().with_resources(ressources), format_checker=FormatChecker())


def erreurs(document: Any, nom_schema: str) -> list[str]:
    """Liste des écarts au schéma (vide si conforme). Lève ``ErreurDependance`` sans jsonschema."""
    v = _validateur(nom_schema)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '(racine)'} : {e.message}"
        for e in sorted(v.iter_errors(document), key=lambda e: [str(p) for p in e.absolute_path])
    ]
