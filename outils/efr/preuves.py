"""État d'un champ à partir de ses affirmations : contextes, compétence, corroboration, divergences.

Principes :
- une valeur n'est soutenue que par les affirmations qui la portent (ou une valeur équivalente) :
  une source qui la contredit ne compte jamais comme soutien ;
- l'indépendance se mesure par la clé d'origine (DOI, premier auteur et année) : deux portails ou
  deux formulations d'une même étude font une seule origine ; une origine non identifiable ne
  compte pas ;
- la compétence s'évalue pour le fait : nature du document, méthode, consultation de l'original,
  portée taxonomique ; une priorité forte n'est accordée qu'avec une justification écrite ;
- une preuve partielle n'établit que la partie soutenue (``valeur_soutenue``) ;
- deux formulations textuelles ne sont pas une contradiction ; seules des mesures incompatibles
  dans un même contexte le sont ;
- une source indisponible garde la dernière valeur connue comme candidate, sans ignorer les
  nouvelles preuves ;
- un remplacement est décidé par contexte et historisé.
"""

from __future__ import annotations

from typing import Any

from . import reutilisation
from .affirmations import cle_origine, nature, ouvrage_lu, reference_identifiee
from .contextes import cle_contexte, decrire_contexte, mesure
from .texte import json_canonique

RANG = {"primaire": 3, "synthese": 2, "secondaire": 1, "inconnue": 0}
ECART_DECISIF = 2


def competence(a: dict) -> tuple[int, list[str]]:
    """Score de compétence pour le fait et ses justifications lisibles."""
    raisons = [f"document {nature(a)}"]
    score = RANG[nature(a)] * 2
    if a.get("methode"):
        score += 1
        raisons.append("méthode décrite")
    if nature(a) == "secondaire" and ouvrage_lu(a) and a.get("verification_originale") == "soutenue":
        score += 2
        raisons.append("ouvrage original lu et concordant")
    if a.get("plus_competente"):
        justification = str(a.get("justification_competence") or "").strip()
        if justification:
            score += 2
            raisons.append(f"compétence particulière : {justification}")
        else:
            raisons.append("« plus_competente » sans justification : ignoré")
    if a.get("retractee"):
        score -= 10
        raisons.append("source rétractée ou retirée")
    return score, raisons


def _limites(groupe: list[dict]) -> list[str]:
    limites = set()
    for a in groupe:
        if nature(a) == "secondaire" and reference_identifiee(a) and not ouvrage_lu(a):
            limites.add("ouvrage cité par une source secondaire, non consulté")
        if nature(a) == "secondaire" and not reference_identifiee(a):
            limites.add("source secondaire sans ouvrage cité identifiable")
        if nature(a) == "inconnue":
            limites.add("nature du document non renseignée")
        if a.get("limites"):
            limites.add(str(a["limites"]))
    return sorted(limites)


def _classes(groupe: list[dict]) -> list[list[dict]]:
    """Regroupe les affirmations dont les valeurs sont équivalentes (mesures converties,
    ou texte identique après normalisation)."""
    classes: list[list[dict]] = []
    for a in groupe:
        m = mesure(a["valeur"], a.get("unite"))
        for c in classes:
            m0 = mesure(c[0]["valeur"], c[0].get("unite"))
            if (m and m0 and m.equivalente(m0)) or (not m and not m0 and json_canonique(a["valeur"]) == json_canonique(c[0]["valeur"])):
                c.append(a)
                break
        else:
            classes.append([a])
    return classes


def _incompatibles(c1: list[dict], c2: list[dict]) -> bool:
    """Contradiction réelle : deux mesures de même dimension sans chevauchement."""
    m1, m2 = mesure(c1[0]["valeur"], c1[0].get("unite")), mesure(c2[0]["valeur"], c2[0].get("unite"))
    return bool(m1 and m2 and m1.dimension == m2.dimension and not m1.chevauche(m2))


def _valeur_effective(a: dict) -> dict | None:
    """Une preuve partielle n'établit que sa partie soutenue."""
    if a.get("verification_originale") == "partielle":
        if a.get("valeur_soutenue") is None:
            return None
        return {**a, "valeur": a["valeur_soutenue"], "partielle": True}
    return a


def decider_champ(champ: dict, profil: dict, reg: dict | None = None) -> dict:
    affirmations = list(champ.get("affirmations") or [])
    precedente = champ.get("valeur_precedente")
    alertes: list[str] = []
    sans_reprise: list[dict] = []
    retenues: list[dict] = []
    obligations: list[dict] = []
    partielles_non_isolees = 0

    if champ.get("source_indisponible") and precedente:
        alertes.append("source habituelle indisponible : dernière valeur connue gardée comme candidate")
        affirmations.append(
            {
                "valeur": precedente.get("valeur"),
                "source": "valeur précédente",
                "origine": "valeur précédente",
                "cle_origine": "valeur-precedente",
                "nature_source": precedente.get("nature_preuve", "synthese"),
                "_precedente": True,
                "reutilisation": {"decision_connue": True},
            }
        )
    for a in affirmations:
        if a.get("portee") == "groupe":
            sans_reprise.append({"origine": a.get("origine"), "source": a.get("source"), "motif": "information générale sur le groupe"})
            continue
        if a.get("verification_originale") == "non_soutenue":
            sans_reprise.append(
                {"origine": a.get("origine"), "source": a.get("source"), "motif": "l'ouvrage cité, lu, ne soutient pas la valeur"}
            )
            alertes.append(f"référence non soutenue : {a.get('origine')}")
            continue
        if not a.get("_precedente"):
            d = reutilisation.decider(a, profil, reg)
            if not d["contenu_repris"]:
                sans_reprise.append(
                    {
                        "origine": a.get("origine"),
                        "source": a.get("source"),
                        "url": a.get("url"),
                        "decision": d["decision"],
                        "motif": d["motif"],
                    }
                )
                continue
            ob = d.get("obligations") or {}
            if ob.get("attribution") or ob.get("partage_identique") or ob.get("mention_modification"):
                obligations.append({"origine": a.get("origine"), **d["obligations"], "ressource": d["ressource"]})
        effective = _valeur_effective(a)
        if effective is None:
            partielles_non_isolees += 1
            alertes.append(f"preuve partielle sans partie soutenue isolée : {a.get('origine')}")
            continue
        retenues.append(effective)

    sortie: dict[str, Any] = {
        "references_sans_reprise": sans_reprise,
        "alertes": alertes,
        "obligations": obligations,
        "chercher_alternative": bool(sans_reprise) and not retenues,
    }
    if not retenues:
        etat = "incertain" if partielles_non_isolees else "non_renseigne"
        return {"etat": etat, "valeurs": [], "divergences": [], "historique_valeurs": [], **sortie}

    contextes: dict[tuple, list[dict]] = {}
    for a in retenues:
        contextes.setdefault(cle_contexte(a), []).append(a)

    valeurs: list[dict[str, Any]] = []
    divergences: list[dict[str, Any]] = []
    historique: list[dict[str, Any]] = []
    contradictoire = incertain = False
    origines_min: int | None = None
    for cle, groupe in contextes.items():
        classes = sorted(_classes(groupe), key=lambda c: -max(competence(a)[0] for a in c))
        retenue = classes[0]
        conflits = [c for c in classes[1:] if _incompatibles(retenue, c)]
        compatibles = [c for c in classes[1:] if c not in conflits]
        if conflits:
            c_ret = max(competence(a)[0] for a in retenue)
            c_aut = max(competence(a)[0] for c in conflits for a in c)
            if c_ret - c_aut >= ECART_DECISIF:
                for c in conflits:
                    divergences.append(
                        {
                            "contexte": decrire_contexte(cle),
                            "valeur_retenue": retenue[0]["valeur"],
                            "valeur_ecartee": c[0]["valeur"],
                            "sources_ecartees": sorted({str(a.get("origine") or a.get("source")) for a in c}),
                            "motif": "source plus compétente pour ce fait : "
                            + ", ".join(competence(max(retenue, key=lambda a: competence(a)[0]))[1]),
                        }
                    )
            else:
                contradictoire = True
                valeurs.append(
                    {
                        "contexte": decrire_contexte(cle),
                        "valeur": None,
                        "valeurs_en_conflit": [
                            {"valeur": c[0]["valeur"], "sources": sorted({str(a.get("origine") or a.get("source")) for a in c})}
                            for c in [retenue, *conflits]
                        ],
                    }
                )
                continue
        origines = {k for k in (cle_origine(a) for a in retenue) if k}
        if not origines or all(a.get("partielle") for a in retenue):
            incertain = True
        origines_min = len(origines) if origines_min is None else min(origines_min, len(origines))
        natures = sorted({nature(a) for a in retenue}, key=lambda n: -RANG[n])
        valeurs.append(
            {
                "contexte": decrire_contexte(cle),
                "valeur": retenue[0]["valeur"],
                "formulations": [c[0]["valeur"] for c in compatibles],
                "origines": sorted(origines),
                "nature_preuve": natures[0],
                "limites": _limites(retenue),
                "partielle": any(a.get("partielle") for a in retenue),
            }
        )
        if (precedente and not precedente.get("contexte")) or (precedente and precedente.get("contexte") == decrire_contexte(cle)):
            ancienne = precedente.get("valeur")
            m_a, m_n = mesure(ancienne, precedente.get("unite")), mesure(retenue[0]["valeur"], retenue[0].get("unite"))
            identique = (m_a and m_n and m_a.equivalente(m_n)) or json_canonique(ancienne) == json_canonique(retenue[0]["valeur"])
            if not identique and not any(a.get("_precedente") for a in retenue):
                c_nouv = max(competence(a)[0] for a in retenue)
                c_anc = int(precedente.get("competence", RANG.get(precedente.get("nature_preuve", "synthese"), 2) * 2))
                if c_nouv > c_anc or precedente.get("retiree"):
                    historique.append(
                        {
                            "contexte": decrire_contexte(cle),
                            "ancienne": ancienne,
                            "nouvelle": retenue[0]["valeur"],
                            "preuves": sorted(origines),
                            "motif": "preuve plus compétente" if c_nouv > c_anc else "ancienne source retirée",
                        }
                    )
                elif m_a and m_n and not m_a.chevauche(m_n):
                    contradictoire = True
                    valeurs[-1] = {
                        "contexte": decrire_contexte(cle),
                        "valeur": None,
                        "valeurs_en_conflit": [
                            {"valeur": ancienne, "sources": precedente.get("preuves", [])},
                            {"valeur": retenue[0]["valeur"], "sources": sorted(origines)},
                        ],
                    }

    secondaire_seul = all(nature(a) == "secondaire" for a in retenues)
    sortie.update({"valeurs": valeurs, "divergences": divergences, "historique_valeurs": historique})
    if secondaire_seul:
        sortie["nature_preuve"] = "secondaire"
    if contradictoire:
        return {"etat": "contradictoire", **sortie}
    if incertain:
        return {"etat": "incertain", **sortie}
    return {"etat": "corrobore" if (origines_min or 0) >= 2 else "documente", "origines_independantes": origines_min or 0, **sortie}
