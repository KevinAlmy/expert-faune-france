"""Recalcul des états dérivés et export public.

``recalculer`` part des seules affirmations (et des photos candidates) : il efface les états
dérivés périmés (états, synthèses, décisions de réutilisation, obligations), décide à nouveau
avec le registre et le profil courants, puis reconstruit les synthèses à partir des valeurs
retenues. Il est appelé après tout changement de droits, de profil ou de format.

``export_public`` produit le seul document publiable : il exclut les valeurs, extraits,
synthèses, historiques et médias qui ne sont pas autorisés pour le profil, retire les données
de localisation précises, et ne garde des contenus refusés que la référence et le motif.
``verifier_export_public`` contrôle ces invariants ; l'exporteur l'appelle avant d'écrire.
"""

from __future__ import annotations

import copy
import datetime as dt
from typing import Any

from . import VERSION, diffusion, journal, registre, reutilisation
from .affirmations import parcourir
from .erreurs import ErreurValidation
from .preuves import decider_champ
from .texte import empreinte, json_canonique

DERIVES_CHAMP = (
    "etat",
    "valeur_synthese",
    "valeurs",
    "divergences",
    "references_sans_reprise",
    "references_conservees",
    "alertes",
    "nature_preuve",
    "niveau",
    "limites",
    "obligations",
    "origines_independantes",
    "chercher_alternative",
    "ecartes",
)
CLES_LOCALISATION = {
    "coordonnees",
    "latitude",
    "longitude",
    "lat",
    "lon",
    "lng",
    "gps",
    "exif",
    "localisation_precise",
    "adresse",
    "geometrie",
    "geometry",
    "wkt",
}
REUTILISABLE = ("autorise", "autorise_sous_conditions")


def _texte_contexte(contexte: dict) -> str:
    return ", ".join(str(v) for v in contexte.values())


def synthese(valeurs: list[dict]) -> list[str]:
    """Synthèse lisible reconstruite à partir des seules valeurs retenues."""
    lignes = []
    for v in valeurs:
        if v.get("valeur") is None:
            continue
        prefixe = _texte_contexte(v.get("contexte") or {})
        lignes.append(f"{prefixe} : {v['valeur']}" if prefixe else str(v["valeur"]))
        lignes += [f"{prefixe + ' : ' if prefixe else ''}{f}" for f in v.get("formulations", [])]
    return lignes


def recalculer(fiche: dict, profil: dict, reg: dict | None = None) -> dict:
    """Recalcule tous les états dérivés d'une fiche (en place) et la renvoie."""
    reg = reg or registre.charger()
    for famille in (fiche.get("familles") or {}).values():
        for champ in (famille.get("champs") or {}).values():
            historique = champ.get("historique_valeurs", [])
            precedente = champ.pop("valeur_precedente", None)
            for cle in DERIVES_CHAMP:
                champ.pop(cle, None)
            for a in champ.get("affirmations") or []:
                reut = a.setdefault("reutilisation", {})
                for cle in ("decision", "ressource", "jeu_origine", "obligations", "contenu_repris", "motif"):
                    reut.pop(cle, None)
                d = reutilisation.decider(a, profil, reg)
                reut.update({k: d[k] for k in ("decision", "ressource", "jeu_origine") if d.get(k) is not None})
                reut["contenu_repris"] = d["contenu_repris"]
                reut["motif"] = d["motif"]
                if d.get("obligations"):
                    reut["obligations"] = d["obligations"]
            entree = {"affirmations": champ.get("affirmations") or []}
            if precedente:
                entree["valeur_precedente"] = precedente
            r = decider_champ(entree, profil, reg)
            champ.update({k: v for k, v in r.items() if k != "historique_valeurs"})
            champ["historique_valeurs"] = historique + [{**h, "date": dt.date.today().isoformat()} for h in r.get("historique_valeurs", [])]
            champ["valeur_synthese"] = synthese(r["valeurs"])
    if "photos" in fiche:
        candidates = fiche.get("photos_candidates", fiche["photos"])
        fiche["photos_candidates"] = candidates
        choix = diffusion.choisir_photos(candidates, profil, reg)
        fiche["photos"] = choix["photos"]
        fiche["photos_ecartees"] = choix["ecartees"]
        fiche["aucune_photo_fiable"] = choix["aucune_photo_fiable"]
    fiche["reutilisation_fiche"] = obligations_fiche(fiche, profil)
    fiche.setdefault("execution", {})["usages"] = journal.usages(fiche)
    fiche.setdefault("execution", {})["profil"] = {
        "nom_projet": profil.get("nom_projet"),
        "usage_commercial": profil["usage_commercial"],
        "empreinte": empreinte(json_canonique(profil))[:16],
    }
    fiche["execution"]["registre"] = {"verifie_le": reg["verifie_le"], "empreinte": empreinte(json_canonique(reg))[:16]}
    return fiche


def obligations_fiche(fiche: dict, profil: dict) -> dict:
    attributions, partage, nc, sans = [], [], [], []
    for chemin, a in parcourir(fiche.get("familles") or {}, "/familles"):
        reut = a.get("reutilisation") or {}
        if not reut.get("contenu_repris"):
            sans.append(
                {
                    "chemin": chemin,
                    "origine": a.get("origine"),
                    "source": a.get("source"),
                    "url": a.get("url"),
                    "decision": reut.get("decision"),
                    "motif": reut.get("motif"),
                }
            )
            continue
        ob = reut.get("obligations") or {}
        if ob.get("attribution"):
            attributions.append(
                {
                    "contenu": chemin,
                    "texte": texte_attribution(a, ob),
                    "licence": ob.get("licence"),
                    "lien_licence": ob.get("lien_licence"),
                    "modification": bool(ob.get("mention_modification")),
                    "perimetre": ob.get("perimetre"),
                }
            )
        if ob.get("partage_identique"):
            partage.append(chemin)
        if ob.get("usage_non_commercial_seulement"):
            nc.append(chemin)
    for i, p in enumerate(fiche.get("photos") or []):
        attributions.append(
            {
                "contenu": f"/photos[{i}]",
                "texte": p.get("credit", ""),
                "licence": p.get("licence_libelle"),
                "lien_licence": p.get("licence_url"),
                "modification": bool(p.get("recadrage")),
                "perimetre": "image recadrée" if p.get("recadrage") else "image",
            }
        )
        if p.get("recadrage") and str(p.get("licence", "")).endswith("-sa"):
            partage.append(f"/photos[{i}]")
    return {
        "profil": {"nom_projet": profil.get("nom_projet"), "usage_commercial": profil["usage_commercial"]},
        "attributions": attributions,
        "partage_identique": partage,
        "non_commercial": nc,
        "references_sans_reprise": sans,
        "licences": {
            "code_et_instructions": "MIT (dépôt expert-faune-france)",
            "faits": "les faits ne sont pas appropriables par le droit d'auteur ; ils sont rapportés avec leurs sources",
            "contenus_originaux": "textes rédigés par le skill : droits éventuels de l'utilisateur qui les produit",
            "contenus_tiers": "chaque contenu repris garde sa licence et ses obligations, listées ici",
        },
    }


def texte_attribution(a: dict, ob: dict) -> str:
    parties = [
        p
        for p in (
            ob.get("titre") or a.get("origine"),
            ob.get("producteur"),
            ob.get("jeu_version") and f"version {ob['jeu_version']}",
            a.get("source"),
            ob.get("source_stable"),
            ob.get("date_consultation") and f"consulté le {ob['date_consultation']}",
            ob.get("licence") and f"licence {ob['licence']}",
            ob.get("mention_modification") and "modifié",
        )
        if p
    ]
    return " — ".join(str(p) for p in parties)


def _nettoyer_localisation(objet: Any) -> Any:
    if isinstance(objet, dict):
        return {k: _nettoyer_localisation(v) for k, v in objet.items() if k.lower() not in CLES_LOCALISATION}
    if isinstance(objet, list):
        return [_nettoyer_localisation(v) for v in objet]
    return objet


def _nettoyer_photos(travail: dict) -> dict:
    """Retire des photos publiées le fichier local et, par prudence, la référence à l'observation.

    Une observation iNaturalist peut mener à un lieu précis : son lien et son numéro ne sont
    publiés que si l'espèce est explicitement déclarée non sensible (``diffusion.espece_sensible``).
    """
    non_sensible = (travail.get("diffusion") or {}).get("espece_sensible") is False
    for p in travail.get("photos") or []:
        p.pop("fichier_local", None)
        if not non_sensible and "inaturalist" in str(p.get("url_page", "")):
            p["url_page"] = None
            p["verification"] = "observation iNaturalist « qualité recherche » : indice, pas une garantie"
            p["note"] = "lien vers l'observation retiré : sensibilité de l'espèce non établie comme nulle"
    if not non_sensible:
        # Le journal des usages se tient avec la fiche de travail ; l'export public n'en garde que le jeu.
        for u in (travail.get("execution") or {}).get("usages") or []:
            if "inaturalist.org/photos" in str(u.get("jeu_origine", "")):
                u["jeu_origine"] = "inaturalist:photos"
    return travail


def export_public(fiche: dict, profil: dict, reg: dict | None = None) -> dict:
    """Document publiable pour le profil : contenus non autorisés exclus, références et motifs gardés."""
    reg = reg or registre.charger()
    travail = recalculer(copy.deepcopy(fiche), profil, reg)
    for famille in (travail.get("familles") or {}).values():
        for champ in (famille.get("champs") or {}).values():
            gardees = []
            for a in champ.get("affirmations") or []:
                if (a.get("reutilisation") or {}).get("decision") in REUTILISABLE and a.get("restriction_diffusion") != "masquer":
                    a.pop("valeur_soutenue", None)
                    if isinstance(a.get("passage"), dict):
                        a["passage"].pop("extrait", None)
                    gardees.append(a)
            champ["affirmations"] = gardees
            champ["historique_valeurs"] = [{k: v for k, v in h.items() if k != "ancienne"} for h in champ.get("historique_valeurs", [])]
    for cle in ("identite", "presence"):
        for p in (travail.get(cle) or {}).get("preuves", []):
            if isinstance(p.get("passage"), dict):
                p["passage"].pop("extrait", None)
    # Les chemins ont changé après filtrage : obligations recalculées sur le contenu publié,
    # références sans reprise conservées depuis le document de travail.
    sans_reprise = (travail.get("reutilisation_fiche") or {}).get("references_sans_reprise", [])
    travail["reutilisation_fiche"] = {**obligations_fiche(travail, profil), "references_sans_reprise": sans_reprise}
    travail.pop("photos_candidates", None)
    travail.pop("photos_ecartees", None)
    _nettoyer_photos(travail)
    public = _nettoyer_localisation(travail)
    public["export"] = {
        "type": "public",
        "genere_par": f"expert-faune-france {VERSION}",
        "genere_le": dt.date.today().isoformat(),
        "empreinte_fiche_source": empreinte(json_canonique(fiche)),
        "profil": travail["execution"]["profil"],
        "registre": travail["execution"]["registre"],
    }
    ecarts = verifier_export_public(public)
    if ecarts:
        raise ErreurValidation("export public non conforme : " + " ; ".join(ecarts[:5]))
    return public


def verifier_export_public(public: dict) -> list[str]:
    """Invariants d'un export public ; liste vide si conforme."""
    ecarts = []
    for chemin, a in parcourir(public.get("familles") or {}, "/familles"):
        reut = a.get("reutilisation") or {}
        if reut.get("decision") not in REUTILISABLE:
            ecarts.append(f"{chemin} : contenu non autorisé présent ({reut.get('decision')})")
        if isinstance(a.get("passage"), dict) and "extrait" in a["passage"]:
            ecarts.append(f"{chemin} : extrait de document présent")
        ob = reut.get("obligations") or {}
        if ob.get("attribution") and not any(
            x["contenu"] == chemin for x in (public.get("reutilisation_fiche") or {}).get("attributions", [])
        ):
            ecarts.append(f"{chemin} : attribution exigée absente de l'export")
    for nom_f, famille in (public.get("familles") or {}).items():
        for nom_c, champ in (famille.get("champs") or {}).items():
            attendu = synthese(champ.get("valeurs") or [])
            if champ.get("valeur_synthese", []) != attendu:
                ecarts.append(f"/familles/{nom_f}/champs/{nom_c} : synthèse non reconstruite depuis les valeurs retenues")
            if champ.get("etat") in ("documente", "corrobore") and not champ.get("affirmations"):
                ecarts.append(f"/familles/{nom_f}/champs/{nom_c} : état documenté sans preuve publiable")
    for i, p in enumerate(public.get("photos") or []):
        if p.get("statut") != "retenue":
            ecarts.append(f"/photos[{i}] : photo non retenue présente")
        if str(p.get("licence")) not in ("cc0", "pd") and not p.get("credit"):
            ecarts.append(f"/photos[{i}] : crédit absent")
    texte = json_canonique(public)
    if (public.get("diffusion") or {}).get("espece_sensible") is not False and "inaturalist.org/photos/" in texte:
        ecarts.append("référence à une observation iNaturalist présente alors que l'espèce n'est pas déclarée non sensible")
    for cle in CLES_LOCALISATION:
        if f'"{cle}":' in texte:
            ecarts.append(f"clé de localisation « {cle} » présente")
    return ecarts
