"""Détecteur de similarité textuelle et traces de contrôle vérifiables.

Le détecteur n'est pas une validation juridique : six mots identiques ne sont pas une
frontière juridique ; le seuil de proximité (0,3 de triplets de mots communs) est une
heuristique non calibrée ; une paraphrase ou une traduction peut rester une adaptation ; une
expression factuelle commune peut être signalée sans être protégée.

Une trace relie : le script et sa version (empreinte du code), l'empreinte du document
consulté, les affirmations examinées (chemins et empreinte de leurs valeurs), le registre et
le profil (empreintes) et le résultat. ``verifier_traces`` la recalcule sur la fiche : une
trace périmée (valeurs changées), vide (zéro affirmation) ou échouée ne vaut pas preuve.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from .affirmations import affirmations_de_champs, nature
from .texte import empreinte, json_canonique, mots

SEUIL_MOTS = 6
SEUIL_PROXIMITE = 0.3
NOM = "similarite_textuelle"


def version_script() -> str:
    return empreinte(Path(__file__).read_bytes())[:16]


def _ngrammes(liste: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(liste[i : i + n]) for i in range(len(liste) - n + 1)}


def plus_longue_reprise(valeur: str, source: list[str], index: set[tuple[str, ...]]) -> str:
    m = mots(valeur)
    meilleure: list[str] = []
    texte_source = " " + " ".join(source) + " "
    i = 0
    while i <= len(m) - SEUIL_MOTS:
        if tuple(m[i : i + SEUIL_MOTS]) in index:
            j = i + SEUIL_MOTS
            while j < len(m) and f" {' '.join(m[i : j + 1])} " in texte_source:
                j += 1
            if j - i > len(meilleure):
                meilleure = m[i:j]
            i = j
        else:
            i += 1
    return " ".join(meilleure)


def cibles(fiche: dict, url: str) -> list[tuple[str, dict]]:
    """Affirmations des familles tirées du document ``url``."""
    return [(chemin, a) for _, _, chemin, a in affirmations_de_champs(fiche) if a.get("url") == url]


def empreinte_affirmations(paires: list[tuple[str, dict]]) -> str:
    return empreinte(json_canonique([[c, a.get("valeur")] for c, a in sorted(paires, key=lambda x: x[0])]))


def examiner(fiche: dict, texte_document: str, url: str) -> dict:
    source = mots(texte_document)
    index = _ngrammes(source, SEUIL_MOTS)
    triplets = _ngrammes(source, 3)
    paires = cibles(fiche, url)
    reprises, proches = [], []
    for chemin, a in paires:
        texte = json_canonique(a.get("valeur"))
        r = plus_longue_reprise(texte, source, index)
        if r:
            reprises.append({"chemin": chemin, "reprise": r})
        t = _ngrammes(mots(texte), 3)
        p = round(len(t & triplets) / len(t), 2) if t else 0.0
        if p >= SEUIL_PROXIMITE:
            proches.append({"chemin": chemin, "proximite": p})
    return {"paires": paires, "reprises": reprises, "texte_adapte_probable": proches}


def tracer(fiche: dict, texte_document: str, url: str, profil_empreinte: str | None = None, registre_empreinte: str | None = None) -> dict:
    """Exécute le contrôle, marque les valeurs proches comme texte adapté et ajoute la trace à la fiche."""
    r = examiner(fiche, texte_document, url)
    proches = {p["chemin"] for p in r["texte_adapte_probable"]} | {x["chemin"] for x in r["reprises"]}
    for chemin, a in r["paires"]:
        if chemin in proches:
            a.setdefault("reutilisation", {})["type_contenu"] = "texte_adapte"
    trace = {
        "controle": NOM,
        "statut": "execute",
        "resultat": {
            "statut": "echoue" if r["reprises"] else ("vide" if not r["paires"] else "reussi"),
            "affirmations_examinees": len(r["paires"]),
            "reprises": r["reprises"],
            "texte_adapte_probable": r["texte_adapte_probable"],
        },
        "script": "efr/controles.py",
        "version_script": version_script(),
        "parametres": {"seuil_mots": SEUIL_MOTS, "seuil_proximite": SEUIL_PROXIMITE},
        "document": {"url": url, "empreinte": empreinte(texte_document), "taille": len(texte_document.encode("utf-8"))},
        "chemins_examines": sorted(c for c, _ in r["paires"]),
        "empreinte_affirmations": empreinte_affirmations(r["paires"]),
        "profil": profil_empreinte,
        "registre": registre_empreinte,
        "date": dt.date.today().isoformat(),
    }
    controles = fiche.setdefault("execution", {}).setdefault("controles", [])
    controles[:] = [c for c in controles if not (c.get("controle") == NOM and (c.get("document") or {}).get("url") == url)]
    controles.append(trace)
    return trace


def declarer_non_execute(fiche: dict, url: str, motif: str) -> None:
    controles = fiche.setdefault("execution", {}).setdefault("controles", [])
    controles[:] = [c for c in controles if not (c.get("controle") == NOM and (c.get("document") or {}).get("url") == url)]
    controles.append(
        {"controle": NOM, "statut": "non_execute", "document": {"url": url}, "motif": motif, "date": dt.date.today().isoformat()}
    )


def documents_a_controler(fiche: dict) -> set[str]:
    """Documents secondaires dont la fiche reprend du contenu : ils exigent un contrôle."""
    return {
        a["url"]
        for _, _, _, a in affirmations_de_champs(fiche)
        if a.get("url") and nature(a) == "secondaire" and (a.get("reutilisation") or {}).get("contenu_repris", True)
    }


def verifier_traces(fiche: dict) -> list[str]:
    """Écarts : contrôle absent, périmé, vide, échoué ou déclaré sans trace complète."""
    ecarts = []
    traces = {
        (c.get("document") or {}).get("url"): c for c in (fiche.get("execution") or {}).get("controles", []) if c.get("controle") == NOM
    }
    for url in sorted(documents_a_controler(fiche)):
        c = traces.get(url)
        if c is None:
            ecarts.append(f"aucun contrôle de similarité pour {url}")
            continue
        if c.get("statut") == "non_execute":
            if not c.get("motif"):
                ecarts.append(f"contrôle non exécuté sans motif pour {url}")
            continue
        if (c.get("resultat") or {}).get("affirmations_examinees", 0) == 0 or not c.get("chemins_examines"):
            ecarts.append(f"contrôle de {url} portant sur zéro affirmation : pas une preuve")
            continue
        manquants = [k for k in ("version_script", "empreinte_affirmations") if not c.get(k)]
        if not (c.get("document") or {}).get("empreinte"):
            manquants.append("document.empreinte")
        if manquants:
            ecarts.append(f"contrôle de {url} annoncé sans trace complète ({', '.join(manquants)})")
            continue
        actuelles = cibles(fiche, url)
        if empreinte_affirmations(actuelles) != c["empreinte_affirmations"]:
            ecarts.append(f"contrôle de {url} périmé : les valeurs ont changé depuis son exécution")
            continue
        if (c.get("resultat") or {}).get("statut") == "echoue":
            ecarts.append(f"contrôle de {url} échoué : reprise textuelle à réécrire")
    return ecarts
