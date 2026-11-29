"""Profils d'usage : validés, jamais devinés.

Sans profil fourni, le profil prudent s'applique (usage commercial supposé) et la sortie
l'indique. Un profil illisible ou invalide est une erreur.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import schemas
from .erreurs import ErreurConfiguration

PROFIL_PRUDENT: dict = {"nom_projet": "profil prudent (aucun profil fourni)", "version": "2", "usage_commercial": True,
                        "accepter_nd_sans_modification": False, "seuil_alerte_prelevements": None,
                        "regles_diffusion": {"grain_localisation_maximal": "maille_10km"}}


def valider(profil: dict) -> dict:
    ecarts = schemas.erreurs(profil, "profil.schema.json")
    if ecarts:
        raise ErreurConfiguration("profil invalide : " + " ; ".join(ecarts[:5]))
    return profil


def charger(chemin: str | Path | None) -> dict:
    """Profil validé ; ``None`` donne le profil prudent."""
    if chemin is None:
        return dict(PROFIL_PRUDENT)
    p = Path(chemin)
    try:
        profil = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ErreurConfiguration(f"profil illisible : {p} ({e})") from e
    if not isinstance(profil, dict):
        raise ErreurConfiguration(f"profil invalide : {p} n'est pas un objet JSON")
    return valider(profil)


def depuis_dossier(profil: dict | None) -> dict:
    """Profil fourni dans un dossier de preuves : validé, ou prudent s'il est absent."""
    return dict(PROFIL_PRUDENT) if profil is None else valider({**{"usage_commercial": True}, **profil})
