"""Validation complète : schéma (``jsonschema`` obligatoire) puis invariants métier.

Invariants :
- un état documenté ou corroboré repose sur au moins une affirmation reprise ;
- la synthèse est reconstruite depuis les valeurs retenues ;
- chaque contenu repris qui exige une attribution figure dans ``reutilisation_fiche`` ;
- un profil commercial ne contient aucun contenu non commercial repris ;
- les dates sont ISO et ne sont pas dans le futur ;
- un recadrage est une zone valide de l'image ;
- les contrôles de similarité exigés sont exécutés, à jour, non vides et réussis (ou déclarés
  non exécutés avec motif).
"""

from __future__ import annotations

import datetime as dt
import re

from . import schemas
from .affirmations import parcourir
from .controles import verifier_traces
from .publication import synthese

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def nom_schema(document: dict) -> str:
    return "candidature.schema.json" if document.get("etat") == "candidate" else "fiche.schema.json"


def invariants(document: dict) -> list[str]:
    ecarts: list[str] = []
    aujourd_hui = dt.date.today().isoformat()
    for chemin, a in parcourir(document):
        date = a.get("consulte_le")
        if date and (not _DATE.match(str(date)) or str(date) > aujourd_hui):
            ecarts.append(f"{chemin} : date de consultation invalide ou future ({date})")
    if document.get("etat") == "candidate":
        return ecarts
    rf = document.get("reutilisation_fiche") or {}
    attribues = {x.get("contenu") for x in rf.get("attributions", []) if x.get("texte")}
    commercial = bool((rf.get("profil") or {}).get("usage_commercial"))
    for nom_f, famille in (document.get("familles") or {}).items():
        for nom_c, champ in (famille.get("champs") or {}).items():
            base = f"/familles/{nom_f}/champs/{nom_c}"
            reprises = [a for a in champ.get("affirmations") or [] if (a.get("reutilisation") or {}).get("contenu_repris")]
            if champ.get("etat") in ("documente", "corrobore") and not reprises:
                ecarts.append(f"{base} : état « {champ['etat']} » sans affirmation reprise")
            if "valeurs" in champ and champ.get("valeur_synthese", []) != synthese(champ.get("valeurs") or []):
                ecarts.append(f"{base} : synthèse périmée (non reconstruite depuis les valeurs retenues)")
            for i, a in enumerate(champ.get("affirmations") or []):
                reut = a.get("reutilisation") or {}
                if not reut.get("contenu_repris"):
                    continue
                ob = reut.get("obligations") or {}
                if ob.get("attribution") and f"{base}/affirmations[{i}]" not in attribues:
                    ecarts.append(f"{base}/affirmations[{i}] : attribution exigée absente de reutilisation_fiche")
                if commercial and ob.get("usage_non_commercial_seulement"):
                    ecarts.append(f"{base}/affirmations[{i}] : contenu non commercial dans un profil commercial")
    for i, p in enumerate(document.get("photos") or []):
        r = p.get("recadrage")
        if r and not (
            0 <= r["x"] < 1 and 0 <= r["y"] < 1 and 0 < r["largeur"] <= 1 - r["x"] + 1e-9 and 0 < r["hauteur"] <= 1 - r["y"] + 1e-9
        ):
            ecarts.append(f"/photos[{i}] : recadrage hors de l'image")
        if p.get("licence") not in ("cc0", "pd") and not p.get("credit"):
            ecarts.append(f"/photos[{i}] : crédit absent")
        if rf and f"/photos[{i}]" not in attribues:
            ecarts.append(f"/photos[{i}] : crédit absent de reutilisation_fiche")
    ecarts += verifier_traces(document)
    return ecarts


def valider(document: dict) -> list[str]:
    """Schéma puis invariants ; lève ``ErreurDependance`` si jsonschema manque."""
    return schemas.erreurs(document, nom_schema(document)) + invariants(document)
