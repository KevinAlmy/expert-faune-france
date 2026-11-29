"""Photos et localisation : décisions automatiques documentées, protection de la faune.

Photos : aucune validation humaine obligatoire. Chaque photo candidate est ``retenue`` ou
``ecartee`` avec son motif ; une fiche sans photo fiable reste exploitable. Le rattachement à
l'espèce est un indice (catégorie Commons, observation « qualité recherche »), jamais une
garantie : il est qualifié, et un critère non vérifié n'est pas présenté comme vérifié.

Localisation : le grain retenu est toujours le plus protecteur parmi les grains connus, quel
que soit l'ordre de la liste ; une règle incertaine donne « masquee ».
"""

from __future__ import annotations

from . import reutilisation

ORDRE_GRAINS = ["masquee", "departement", "maille_10km", "commune", "maille_1km", "precise"]
TAILLE_MIN_PHOTO = 640
CRITERES_VISUELS = ("animal_sujet_principal", "net", "vivant", "milieu_naturel", "sans_personne", "sans_filigrane", "sans_site_sensible")


def decider_localisation(localisation: dict, profil: dict | None = None) -> dict:
    """Grain de diffusion : le plus protecteur des grains autorisés connus, plafonné par le profil."""
    connus = [g for g in localisation.get("grains_autorises", []) if g in ORDRE_GRAINS]
    from .profils import PROFIL_PRUDENT

    plafond = ((profil or PROFIL_PRUDENT).get("regles_diffusion") or {}).get("grain_localisation_maximal", "masquee")
    if localisation.get("regle_incertaine") or not connus:
        return {"grain": "masquee", "motif": "règle de diffusion incertaine ou absente : localisation masquée", "croisement_interdit": True}
    grain = min([*connus, plafond], key=ORDRE_GRAINS.index)
    return {
        "grain": grain,
        "motif": f"restriction de {localisation.get('source_restriction', 'la source')} et du profil",
        "croisement_interdit": True,
    }


def decider_photo(photo: dict, profil: dict, reg: dict | None = None) -> dict:
    """Décision automatique pour une photo candidate : ``retenue`` ou ``ecartee`` avec motif."""
    type_contenu = "image_modifiee" if photo.get("recadrage") else "image"
    d = reutilisation.decider(
        {
            **photo,
            "valeur": "image",
            "source": photo.get("source"),
            "url": photo.get("url_page") or photo.get("url_image"),
            "reutilisation": {"licence": photo.get("licence_libelle") or photo.get("licence"), "type_contenu": type_contenu},
        },
        profil,
        reg,
    )
    if not d["contenu_repris"]:
        return {"statut": "ecartee", "motif": d["motif"], "reutilisation": d}
    licence_code = str(photo.get("licence") or "")
    if licence_code not in ("cc0", "pd") and not photo.get("auteur"):
        return {"statut": "ecartee", "motif": "auteur inconnu : le crédit exigé par la licence est impossible"}
    cote = max(photo.get("largeur") or 0, photo.get("hauteur") or 0)
    if not cote:
        return {"statut": "ecartee", "motif": "dimensions inconnues"}
    if cote < TAILLE_MIN_PHOTO:
        return {"statut": "ecartee", "motif": f"image trop petite ({cote} px, minimum {TAILLE_MIN_PHOTO})"}
    if photo.get("identite") not in ("indice_fort", "indice"):
        return {"statut": "ecartee", "motif": "aucun indice vérifiable de rattachement à l'espèce"}
    controle = photo.get("controle_visuel") or {}
    if not isinstance(controle, dict) or not controle.get("effectue"):
        return {"statut": "ecartee", "motif": "contrôle visuel non effectué : critère inconnu, non présenté comme vérifié"}
    echecs = [c for c in CRITERES_VISUELS if controle.get(c) is False]
    inconnus = [c for c in CRITERES_VISUELS if controle.get(c) is None]
    if echecs:
        return {"statut": "ecartee", "motif": "contrôle visuel : " + ", ".join(echecs)}
    if inconnus:
        return {"statut": "ecartee", "motif": "contrôle visuel incomplet : " + ", ".join(inconnus)}
    return {
        "statut": "retenue",
        "motif": "licence compatible, auteur crédité, dimensions suffisantes, indice d'identité "
        f"« {photo['identite']} », contrôle visuel complet",
        "reutilisation": d,
    }


def choisir_photos(candidates: list[dict], profil: dict, reg: dict | None = None, par_orientation: int = 3) -> dict:
    """Décide chaque candidate ; recommande la mieux classée retenue de chaque orientation (ordre reçu)."""
    decidees = []
    for p in candidates:
        decidees.append({**p, **{k: v for k, v in decider_photo(p, profil, reg).items() if k != "reutilisation"}})
    resultat: dict = {"photos": [], "ecartees": []}
    for orientation in ("paysage", "portrait"):
        retenues = [p for p in decidees if p["statut"] == "retenue" and p.get("orientation") == orientation][:par_orientation]
        for i, p in enumerate(retenues):
            p["recommandee"] = i == 0
        resultat["photos"] += retenues
    resultat["ecartees"] = [{"id": p.get("url_page"), "motif": p["motif"]} for p in decidees if p["statut"] == "ecartee"]
    resultat["aucune_photo_fiable"] = not resultat["photos"]
    return resultat
