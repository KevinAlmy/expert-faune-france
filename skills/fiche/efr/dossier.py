"""Point d'entrée des décisions sur un dossier de preuves (format des cas de ``tests/cas``)."""

from __future__ import annotations

from . import admission, diffusion, preuves, profils, registre


def decider(dossier: dict) -> dict:
    """Admission, champs, photos et localisation d'un dossier ; profil validé (prudent s'il manque)."""
    profil = profils.depuis_dossier(dossier.get("profil"))
    reg = registre.charger()
    sortie: dict = {}
    if "identite" in dossier or "noms" in dossier or "presence" in dossier:
        sortie["admission"] = admission.decider_admission(dossier)
    if "champs" in dossier:
        sortie["champs"] = {nom: preuves.decider_champ(c, profil, reg) for nom, c in dossier["champs"].items()}
    if "photos" in dossier:
        sortie["photos"] = diffusion.choisir_photos(dossier["photos"], profil, reg)
    if "localisation" in dossier:
        sortie["localisation"] = diffusion.decider_localisation(dossier["localisation"], profil)
    return sortie
