"""Migration des fiches 0.1 et 0.2 vers le format courant, sans nouvelle recherche.

- les affirmations sont conservées ; l'ancien marqueur ``niveau: complement`` devient
  ``nature_source: secondaire`` ; aucune nature, consultation ou référence n'est inventée ;
- les états dérivés (états, synthèses, décisions, obligations) sont effacés puis recalculés
  avec le registre et le profil courants (``publication.recalculer``) ;
- les anciennes photos deviennent des candidates ; un contrôle visuel non détaillé critère par
  critère n'est pas présenté comme complet : la photo est écartée tant qu'il n'est pas refait ;
- les anciennes traces de contrôle sans empreintes sont déclarées non exécutées, avec motif ;
- la fiche d'entrée n'est jamais modifiée : une copie migrée est rendue.
"""

from __future__ import annotations

import copy

from . import FORMAT_FICHE, controles, publication, registre

STATUTS_ANCIENS = {"proposee", "validee", "refusee"}


def _photo(p: dict) -> dict:
    nouvelle = {
        k: v for k, v in p.items() if k not in ("role", "statut", "recommandee", "motif_recommandation", "validation", "orientation")
    }
    nouvelle["orientation"] = p.get("orientation") if p.get("orientation") in ("paysage", "portrait") else p.get("role")
    verif = str(p.get("verification") or "")
    nouvelle["identite"] = "indice_fort" if "Wikidata" in verif else "indice" if "iNaturalist" in verif else "inconnue"
    ancien = p.get("controle_visuel")
    nouvelle["controle_visuel"] = (
        ancien
        if isinstance(ancien, dict)
        else {"effectue": False, "description": ancien, "note": "contrôle antérieur non détaillé critère par critère : à refaire"}
    )
    return nouvelle


def migrer(fiche: dict, profil: dict, reg: dict | None = None) -> dict:
    reg = reg or registre.charger()
    doc = copy.deepcopy(fiche)
    for chemin_famille in (doc.get("familles") or {}).values():
        for champ in (chemin_famille.get("champs") or {}).values():
            for a in champ.get("affirmations") or []:
                if a.get("niveau") == "complement" and "nature_source" not in a:
                    a["nature_source"] = "secondaire"
                if "licence" in a:
                    a.setdefault("reutilisation", {}).setdefault("licence", a.pop("licence"))
    if doc.get("photos") and any(("role" in p or p.get("statut") in STATUTS_ANCIENS) for p in doc["photos"]):
        doc["photos_candidates"] = [_photo(p) for p in doc["photos"]]
        doc["photos"] = []
    anciennes = (doc.get("execution") or {}).get("controles", [])
    doc.setdefault("execution", {})["controles"] = [
        c for c in anciennes if c.get("empreinte_affirmations") or c.get("statut") == "non_execute"
    ]
    publication.recalculer(doc, profil, reg)
    couverts = {(c.get("document") or {}).get("url") for c in doc["execution"]["controles"]}
    for url in sorted(controles.documents_a_controler(doc) - couverts):
        controles.declarer_non_execute(doc, url, "fiche antérieure : contrôle sans trace vérifiable ; à relancer sur le document")
    doc["version_format"] = FORMAT_FICHE
    return doc
