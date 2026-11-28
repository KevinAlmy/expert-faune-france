#!/usr/bin/env python3
"""Règles de décision automatiques du skill (cadrage v0.7, sections 6, 7, 9 et 10).

Ce module est la version exécutable de reference/decisions.md. Il ne cherche
rien : il reçoit un « dossier de preuves » (JSON) déjà constitué et rend la
décision, son motif et la trace à conserver. Il n'existe aucune décision qui
attende une validation humaine : quand les preuves manquent, la décision est
une abstention motivée (candidature, champ contradictoire, rattachement
suspendu) avec réexamen automatique.

Usage : python3 decider.py dossier.json   (ou lecture sur l'entrée standard)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Section 7.5 : ce qui suffit seul pour chaque fait.
IDENTITE_SUFFISANTE = {"taxref", "description_originale", "referentiel_groupe", "catalogue_of_life"}
PRESENCE_SUFFISANTE = {
    "taxref",
    "description_originale_specimen_metropole",
    "atlas",
    "publication_localisee",
    "occurrence_verifiee",
}
# Section 7.3 : qualifications et admission.
QUALIF_ADMISES = {"etablie", "occasionnelle", "historique"}
QUALIF_CANDIDATES = {"douteuse"}
QUALIF_EXCLUES = {"captive_ou_domestique", "absente", "erreur"}
# Section 7.6 : ce qui justifie une nouvelle extraction (le skill ne garde rien ; l'utilisateur relance).
DECLENCHEURS_REEXAMEN = [
    "nouvel export ou nouvelle version d'un référentiel (TAXREF, Catalogue of Life)",
    "nouvelle publication ou nouvel atlas documentant le taxon",
    "nouvelle occurrence vérifiée jusqu'à son origine",
    "réouverture d'une source jusque-là inaccessible",
]


def _origines(preuves: list[dict]) -> set[str]:
    """Deux copies d'une même étude = une seule origine (section 8.3)."""
    return {p.get("origine") or p.get("source") for p in preuves}


def _faits_identite(dossier: dict) -> tuple[str, list[dict]]:
    identite = dossier.get("identite", {})
    if identite.get("ambigue"):
        return "ambigue", identite.get("hypotheses", [])
    preuves = [p for p in identite.get("preuves", []) if p.get("type") in IDENTITE_SUFFISANTE]
    return ("etablie" if preuves else "non_etablie"), preuves


def _faits_presence(dossier: dict) -> tuple[str, str | None, list[dict], str]:
    """Rend (état, qualification, preuves retenues, motif)."""
    presence = dossier.get("presence", {})
    taxref = presence.get("taxref")
    if taxref:
        decision = taxref.get("decision")
        if decision == "fiche":
            preuve = {**taxref, "type": "taxref", "origine": f"TAXREF v{taxref.get('version')}"}
            if "origine" in taxref:
                preuve["origine_biogeographique"] = taxref["origine"]
            return "etablie", taxref.get("qualification"), [preuve], (
                f"TAXREF v{taxref.get('version')} : code {taxref.get('code')} ({taxref.get('signification')})"
            )
        if decision == "exclusion":
            return "exclue", None, [], taxref.get("motif", "exclue par TAXREF")
        if decision == "candidature" and not presence.get("preuves"):
            return "non_etablie", None, [], taxref.get("motif", "présence non démontrée")

    preuves = presence.get("preuves", [])
    retenues = [p for p in preuves if p.get("type") in PRESENCE_SUFFISANTE]
    ecartees = [p for p in preuves if p.get("type") not in PRESENCE_SUFFISANTE]
    if retenues:
        qualification = presence.get("qualification", "etablie")
        if qualification in QUALIF_EXCLUES:
            return "exclue", None, [], f"présence qualifiée « {qualification} » : hors faune sauvage"
        if qualification in QUALIF_CANDIDATES:
            return "non_etablie", None, retenues, "présence douteuse"
        return "etablie", qualification, retenues, "présence sauvage en métropole étayée par " + ", ".join(
            sorted({p["type"] for p in retenues})
        )
    raisons = sorted({p.get("type", "inconnue") for p in ecartees})
    motif = "présence sauvage en métropole non démontrée"
    if raisons:
        motif += " (preuves insuffisantes seules : " + ", ".join(raisons) + ")"
    return "non_etablie", None, [], motif


def decider_admission(dossier: dict) -> dict:
    """Section 7.2 et 10 : fiche, candidature, exclusion ou enrichissement."""
    noms = dossier.get("noms", {})
    situation = noms.get("situation", "nouveau")

    if situation in ("homonymie_non_resolue", "vernaculaire_partage"):
        motif = (
            "homonymie : auteur et année ne lèvent pas l'ambiguïté"
            if situation == "homonymie_non_resolue"
            else "nom vernaculaire partagé par plusieurs espèces"
        )
        return {
            "decision": "abstention",
            "action": "aucun_rattachement",
            "motif": motif,
            "hypotheses": noms.get("hypotheses", []),
            "reexamen": True,
            "declencheurs_reexamen": DECLENCHEURS_REEXAMEN,
        }
    if situation == "synonyme_sans_ambiguite":
        return {
            "decision": "enrichir",
            "fiche_id": noms["fiche_existante"],
            "ajout_synonyme": noms.get("nom_fourni"),
            "motif": f"ancien nom rattaché sans ambiguïté par {noms.get('source', 'le référentiel')}",
        }
    if situation == "fusion":
        return decider_fusion(noms)
    if situation == "scission":
        return decider_scission(dossier)

    identite, preuves_id = _faits_identite(dossier)
    if identite == "ambigue":
        return {
            "decision": "candidature",
            "motif": "identité ambiguë",
            "hypotheses": preuves_id,
            "reexamen": True,
        }
    if identite == "non_etablie":
        return {"decision": "candidature", "motif": "identité non établie", "reexamen": True}

    presence, qualification, preuves_pr, motif = _faits_presence(dossier)
    if presence == "exclue":
        return {"decision": "exclusion", "motif": motif}
    if presence == "non_etablie":
        return {
            "decision": "candidature",
            "motif": motif,
            "preuve_manquante": "presence_sauvage_metropole",
            "reexamen": True,
            "declencheurs_reexamen": DECLENCHEURS_REEXAMEN,
        }
    voie = "taxref" if any(p.get("type") == "taxref" for p in preuves_pr) else "hors_taxref"
    resultat = {
        "decision": "creer_fiche",
        "voie": voie,
        "qualification": qualification,
        "motif": motif,
        "preuves": {"identite": sorted(_origines(preuves_id)), "presence": sorted(_origines(preuves_pr))},
    }
    if voie == "hors_taxref":
        resultat["rapprochement_taxref_prevu"] = True
    return resultat


def decider_scission(dossier: dict) -> dict:
    """Section 6.3 : admission évaluée séparément pour chaque taxon résultant."""
    scission = dossier["noms"]["scission"]
    resultants = []
    for taxon in scission["resultants"]:
        decision = decider_admission({"identite": taxon.get("identite", {}), "presence": taxon.get("presence", {})})
        resultants.append({"taxon": taxon["taxon"], **decision})
    donnees = []
    for donnee in scission.get("donnees_historiques", []):
        if donnee.get("departageable") and donnee.get("vers"):
            donnees.append({"id": donnee["id"], "attribution": donnee["vers"], "motif": donnee.get("critere", "départageable")})
        else:
            donnees.append({
                "id": donnee["id"],
                "attribution": scission["concept_historique"],
                "motif": "impossible à départager : attribution historique conservée",
            })
    return {
        "decision": "scission",
        "concept_historique": {
            "fiche_id": scission["concept_historique"],
            "etat": "concept_historique",
            "relie_a": [t["taxon"] for t in scission["resultants"]],
        },
        "resultants": resultants,
        "donnees_historiques": donnees,
        "motif": f"scission selon {scission.get('referentiel', 'le référentiel')}",
    }


def decider_fusion(noms: dict) -> dict:
    fusion = noms["fusion"]
    return {
        "decision": "fusion",
        "fiche_conservee": fusion["retenue"],
        "renvois": [{"fiche_id": f, "etat": "renvoi", "vers": fusion["retenue"]} for f in fusion["fusionnees"]],
        "motif": f"fusion selon {fusion.get('referentiel', 'le référentiel')} ; aucun identifiant supprimé",
    }


# ---------------------------------------------------------------- réutilisation

REGISTRE = Path(__file__).resolve().parent.parent / "config" / "ressources.json"
_registre_cache: dict | None = None


def charger_registre(chemin: Path | None = None) -> dict:
    global _registre_cache
    if chemin is None and _registre_cache is not None:
        return _registre_cache
    registre = json.loads((chemin or REGISTRE).read_text(encoding="utf-8"))
    if chemin is None:
        _registre_cache = registre
    return registre


def code_licence(texte: str | None) -> str:
    """Code court d'une licence déclarée : cc0, pd, cc-by, cc-by-sa, cc-by-nc, cc-by-nc-sa, cc-by-nd,
    cc-by-nc-nd, lo2, arr, inconnue."""
    t = (texte or "").lower().replace("_", "-").replace(" ", "-")
    if not t:
        return "inconnue"
    if "cc0" in t or "zero" in t:
        return "cc0"
    if t.startswith(("pd", "public-domain", "domaine-public")):
        return "pd"
    if "licence-ouverte" in t or "etalab" in t or t.startswith("lo"):
        return "lo2"
    m = __import__("re").search(r"(?:cc-)?by((?:-nc)?(?:-sa|-nd)?)", t)
    if m and ("cc" in t or t.startswith("by")):
        return "cc-by" + m.group(1)
    if "droits-reserves" in t or "all-rights" in t or t == "arr" or "copyright" in t:
        return "arr"
    return "inconnue"


def _texte_affirmation(a: dict) -> str:
    return " ".join(str(a.get(k) or "") for k in ("url", "source", "origine")).lower()


MOTS_PUBLICATION = ("bulletin", "journal", "revue", "article", "doi.org", "proceedings", "thèse", "these ")


def ressource_pour(a: dict, registre: dict | None = None) -> dict | None:
    """Ressource du registre dont relève une affirmation : identifiant explicite, sinon hôte ou nom."""
    registre = registre or charger_registre()
    reut = a.get("reutilisation") or {}
    par_id = {r["id"]: r for r in registre["ressources"]}
    if reut.get("ressource") in par_id:
        return par_id[reut["ressource"]]
    url = (a.get("url") or "").lower()
    elements = [r for r in registre["ressources"] if r.get("niveau_droits") == "element" and r["id"] != "literature"]
    publication = nature_source(a) != "secondaire" and any(m in _texte_affirmation(a) for m in MOTS_PUBLICATION)
    if (nature_source(a) == "primaire" or publication) and reut.get("type_contenu", "fait") == "fait" \
            and not any(any("." in d and d.lower() in url for d in r.get("diffuse_par", [])) for r in elements):
        # Une étude originale est une publication, même hébergée par le site d'une société savante.
        return par_id.get("literature")
    for r in registre["ressources"]:
        if any("." in d and d.lower() in url for d in r.get("diffuse_par", [])):
            return r
    texte = _texte_affirmation(a)
    for r in registre["ressources"]:
        if any(d.lower() in texte for d in r.get("diffuse_par", []) if "." not in d):
            return r
    # Par défaut, un fait rapporté avec sa référence relève de la publication qui le contient.
    if reut.get("type_contenu", "fait") == "fait":
        return par_id.get("literature")
    return None


def jeu_origine(a: dict, ressource: dict | None) -> str:
    """Jeu d'origine compté pour les prélèvements cumulés : le même jeu diffusé par plusieurs
    sites reste un seul jeu."""
    reut = a.get("reutilisation") or {}
    if reut.get("jeu_origine"):
        return reut["jeu_origine"]
    if ressource is None:
        return "inconnu:" + (a.get("origine") or a.get("source") or "?")
    modele = ressource.get("jeu_origine", ressource["id"])
    if "<" not in modele:
        return modele
    if ressource["id"] == "wikipedia":
        hote = (a.get("url") or "").split("//")[-1].split(".")[0] or "?"
        return f"wikipedia:{hote}"
    return f"{ressource['id']}:{a.get('origine') or a.get('url') or a.get('source')}"


PORTEE_PAR_TYPE = {"fait": "faits", "texte_adapte": "texte", "image": "images", "son": "sons", "donnee": "donnees"}


def _obligations_licence(code: str, type_contenu: str) -> dict:
    modifie = type_contenu in ("texte_adapte", "image_modifiee")
    return {
        "attribution": code not in ("cc0", "pd", "inconnue", "arr"),
        "mention_modification": modifie and code.startswith("cc-by"),
        "partage_identique": modifie and code.endswith("-sa"),
        "lien_licence": code.startswith("cc-"),
        "usage_non_commercial_seulement": "-nc" in code,
    }


def decider_reutilisation(a: dict, profil: dict | None = None, cumul: dict | None = None,
                          registre: dict | None = None) -> dict:
    """Décision justifiée de réutilisation d'un contenu, pour la ressource et l'usage concernés.

    Remplace l'ancienne catégorie « usage ponctuel ». Le cumul est le nombre de fiches de
    l'utilisateur qui ont déjà prélevé du contenu dans le même jeu d'origine (il le fournit :
    le skill ne garde rien). Ceci n'est pas un avis juridique : la règle est prudente et motivée.
    """
    profil = profil or {}
    cumul = cumul or {}
    commercial = bool(profil.get("usage_commercial"))
    reut = a.get("reutilisation") or {}
    type_contenu = reut.get("type_contenu", "fait")
    ressource = ressource_pour(a, registre)
    jeu = jeu_origine(a, ressource)
    base = {"ressource": ressource["id"] if ressource else None, "jeu_origine": jeu, "type_contenu": type_contenu}

    def refus(decision: str, motif: str, **extra) -> dict:
        return {**base, "decision": decision, "contenu_repris": False, "reference_conservee": True,
                "chercher_alternative": True, "motif": motif, **extra}

    # Un fait rapporté d'une publication, avec sa référence, n'est pas couvert par la licence du texte de
    # l'article (les faits ne sont pas protégés ; CC BY-SA 4.0, §8(a)) : seule la citation est due.
    if ressource is not None and ressource["id"] == "literature" and type_contenu == "fait":
        return {**base, "decision": "autorise_sous_conditions", "contenu_repris": True,
                "obligations": {"attribution": True, "forme_attribution": "référence bibliographique complète"},
                "motif": ressource["portees"]["faits"]["fondement"]}
    # Droits fixés élément par élément (fichier, photo, jeu GBIF, ouvrage BHL) : la licence de l'élément fait foi.
    if ressource is None or ressource.get("niveau_droits") == "element":
        code = code_licence(reut.get("licence") or a.get("licence"))
        if ressource is None and code == "inconnue" and type_contenu == "fait" and reut.get("fondement") == "fait_non_protege":
            code = "pd"
        if code in ("inconnue", "arr"):
            if ressource is not None and type_contenu == "fait" and ressource["portees"].get("faits", {}).get("politique") == "libre":
                return {**base, "decision": "autorise", "contenu_repris": True, "obligations": {"attribution": True},
                        "motif": ressource["portees"]["faits"]["fondement"]}
            return refus("indetermine" if code == "inconnue" else "refuse",
                         "licence de l'élément inconnue" if code == "inconnue" else "élément sous droits réservés")
        if "-nc" in code and commercial:
            return refus("refuse", "licence non commerciale incompatible avec l'usage commercial déclaré")
        if "-nd" in code and type_contenu in ("texte_adapte", "image_modifiee"):
            return refus("refuse", "licence sans modification (ND) : adaptation ou recadrage interdits")
        obligations = _obligations_licence(code, type_contenu)
        decision = "autorise_sous_conditions" if any(obligations.values()) else "autorise"
        return {**base, "decision": decision, "contenu_repris": True, "licence": code, "obligations": obligations,
                "motif": f"licence de l'élément ({code}) compatible avec l'usage"}

    portee = ressource["portees"].get(PORTEE_PAR_TYPE.get(type_contenu, "faits")) or next(iter(ressource["portees"].values()))
    politique = portee.get("politique", "indeterminee")
    usage_com = portee.get("usage_commercial", "indetermine")
    if commercial and usage_com == "interdit":
        return refus("refuse", f"{ressource['nom']} : usage commercial interdit pour cette portée")
    if politique == "indeterminee" or (commercial and usage_com == "indetermine" and politique != "reference_seulement"):
        return refus("indetermine", f"{ressource['nom']} : conditions de réutilisation non établies ({portee.get('licence')})",
                     reexamen=True)
    if politique == "reference_seulement":
        n = int(cumul.get(jeu, 0))
        seuil = int(profil.get("seuil_fiches_ressource_reservee", 0))
        if n < seuil:
            return {**base, "decision": "autorise_sous_conditions", "contenu_repris": True,
                    "obligations": {"attribution": True}, "cumul": n + 1, "seuil": seuil,
                    "motif": f"prélèvement limité : {n + 1} fiche(s) sur un seuil de {seuil} fixé par le profil",
                    "alertes": ["ressource sous droits réservés : suivre le cumul des prélèvements"]}
        return refus("refuse", f"{ressource['nom']} : droits réservés ; une extraction répétée et systématique, même de "
                     f"parties non substantielles, est interdite (directive 96/9/CE, art. 7(5)) ; cumul {n} fiche(s), "
                     f"seuil du profil {seuil}", cumul=n)
    obligations = {
        "attribution": bool(portee.get("attribution")),
        "forme_attribution": portee.get("forme_attribution"),
        "mention_modification": bool(portee.get("mention_modification")) and type_contenu != "fait",
        "partage_identique": bool(portee.get("partage_identique")) and type_contenu != "fait",
        "lien_licence": "CC" in str(portee.get("licence", "")),
    }
    alertes = []
    seuil_sub = profil.get("seuil_part_substantielle")
    if portee.get("droits_bases") == "licencies" and "SA" in str(portee.get("licence", "")) and seuil_sub is not None \
            and int(cumul.get(jeu, 0)) + 1 > int(seuil_sub):
        alertes.append("part substantielle possible : la base qui reprend ce jeu deviendrait matériel adapté (CC BY-SA 4.0, §4)")
    decision = "autorise_sous_conditions" if obligations["attribution"] or obligations["partage_identique"] else "autorise"
    return {**base, "decision": decision, "contenu_repris": True, "licence": portee.get("licence"),
            "fondement": portee.get("fondement"), "obligations": obligations, "alertes": alertes,
            "motif": f"{ressource['nom']} : {portee.get('fondement')}"}


# ---------------------------------------------------------------- preuves et divergences

RANG_NATURE = {"primaire": 3, "synthese": 2, "secondaire": 1}
CLES_CONTEXTE = ("taxon", "territoire", "periode", "population", "stade_ou_saison", "contexte", "unite")


def nature_source(a: dict) -> str:
    """primaire (étude, jeu du producteur), synthese (référentiel, atlas, synthèse spécialisée)
    ou secondaire (encyclopédie, vulgarisation qui relaie un autre ouvrage)."""
    if a.get("nature_source"):
        return a["nature_source"]
    return "secondaire" if a.get("niveau") == "complement" else "synthese"


def ouvrage_consulte(a: dict) -> bool:
    if "ouvrage_consulte" in a:
        return bool(a["ouvrage_consulte"])
    return nature_source(a) != "secondaire" or (a.get("origine") == a.get("source"))


def origine_identifiable(a: dict) -> bool:
    """Une source secondaire sans ouvrage cité n'a pas d'origine identifiable."""
    return not (nature_source(a) == "secondaire" and a.get("reference_citee") is False)


def competence(a: dict) -> int:
    rang = RANG_NATURE.get(nature_source(a), 1) * 10
    if a.get("plus_competente"):
        rang += 50
    if a.get("methode"):
        rang += 2
    if not origine_identifiable(a):
        rang -= 5
    return rang


def _cle_contexte(a: dict) -> tuple:
    return tuple(a.get(k) for k in CLES_CONTEXTE)


def _origines_independantes(groupe: list[dict]) -> set[str]:
    """Origines comptées une seule fois ; une source secondaire sans ouvrage cité ne compte pas."""
    return {a.get("origine") or a.get("source") for a in groupe if origine_identifiable(a)}


def _limites(groupe: list[dict]) -> list[str]:
    limites = []
    if any(nature_source(a) == "secondaire" and not ouvrage_consulte(a) and origine_identifiable(a) for a in groupe):
        limites.append("ouvrage cité par une source secondaire, non consulté")
    if any(not origine_identifiable(a) for a in groupe):
        limites.append("source secondaire sans ouvrage cité")
    limites += [a["limites"] for a in groupe if a.get("limites")]
    return limites


def decider_champ(champ: dict, profil: dict | None = None, cumul: dict | None = None) -> dict:
    """Sections 9.4, 12.3, 13 : état d'un champ à partir de ses affirmations.

    Plus aucune éviction automatique d'une source secondaire : chaque valeur est comparée par
    contexte (taxon, territoire, période, population, stade, captivité, unité) et par
    compétence ; les divergences sont conservées ; un remplacement est justifié et historisé.
    """
    profil = profil or {}
    affirmations = champ.get("affirmations", [])

    if champ.get("source_indisponible"):
        precedente = champ.get("valeur_precedente")
        return {
            "etat": precedente["etat"] if precedente else "non_renseigne",
            "valeur": precedente["valeur"] if precedente else None,
            "recherche": "acces_indisponible",
            "motif": "consultation indisponible ; dernière version connue conservée",
        }

    retenues, refusees, alertes, reutilisations = [], [], [], []
    for a in affirmations:
        if a.get("portee") == "groupe":
            refusees.append({**a, "refus": "information générale sur le groupe, pas propre à l'espèce"})
            continue
        if a.get("verification_originale") == "non_soutenue":
            refusees.append({**a, "refus": "l'ouvrage cité, consulté, ne soutient pas la valeur"})
            alertes.append(f"référence non soutenue : {a.get('origine')}")
            continue
        if a.get("droits") == "incertains":
            refusees.append({**a, "refus": "droits incertains : référence et lien conservés, contenu non repris",
                             "chercher_alternative": True})
            continue
        r = decider_reutilisation(a, profil, cumul)
        reutilisations.append(r)
        if not r.get("contenu_repris", True):
            refusees.append({**a, "refus": r["motif"], "chercher_alternative": r.get("chercher_alternative", True)})
            continue
        retenues.append(a)

    if not retenues:
        return {
            "etat": "non_renseigne",
            "valeur": None,
            "recherche": "recherche_effectuee" if affirmations else champ.get("recherche", "non_recherche"),
            "references_conservees": refusees,
            "chercher_alternative": any(r.get("chercher_alternative") for r in refusees),
            "alertes": alertes,
        }

    contextes: dict[tuple, list[dict]] = {}
    for a in retenues:
        contextes.setdefault(_cle_contexte(a), []).append(a)

    valeurs, divergences, contradictoire, incertain = [], [], False, False
    for cle, groupe in contextes.items():
        par_valeur: dict[str, list[dict]] = {}
        for a in groupe:
            par_valeur.setdefault(json.dumps(a["valeur"], sort_keys=True, ensure_ascii=False), []).append(a)
        classement = sorted(par_valeur.items(), key=lambda kv: max(competence(a) for a in kv[1]), reverse=True)
        meilleure, soutiens = classement[0]
        if len(classement) > 1:
            c1 = max(competence(a) for a in soutiens)
            c2 = max(competence(a) for a in classement[1][1])
            if c1 - c2 >= 10 or (any(a.get("plus_competente") for a in soutiens) and c1 > c2):
                for v, autres in classement[1:]:
                    divergences.append({"contexte": cle, "valeur_retenue": soutiens[0]["valeur"],
                                        "valeur_ecartee": autres[0]["valeur"],
                                        "sources_ecartees": sorted({a.get("origine") or a.get("source") for a in autres}),
                                        "motif": "source plus compétente pour ce fait (nature, méthode)"})
            else:
                contradictoire = True
                valeurs.append({"contexte": cle, "valeur": None,
                                "valeurs_en_conflit": [{"valeur": json.loads(v), "sources": sorted({a.get("origine") or a.get("source") for a in s})}
                                                       for v, s in classement]})
                continue
        origines = _origines_independantes(soutiens)
        if not origines:
            incertain = True
        natures = sorted({nature_source(a) for a in soutiens}, key=lambda n: -RANG_NATURE.get(n, 0))
        valeurs.append({"contexte": cle, "valeur": soutiens[0]["valeur"], "origines": sorted(origines),
                        "nature_preuve": natures[0], "limites": _limites(soutiens)})

    historique = []
    precedente = champ.get("valeur_precedente")
    if precedente and not contradictoire:
        nouvelle = valeurs[0]["valeur"] if len(valeurs) == 1 else [v["valeur"] for v in valeurs]
        if json.dumps(nouvelle, sort_keys=True) != json.dumps(precedente.get("valeur"), sort_keys=True):
            c_nouv = max(competence(a) for a in retenues)
            c_anc = int(precedente.get("competence", RANG_NATURE.get(precedente.get("nature_preuve", "synthese"), 2) * 10))
            if c_nouv > c_anc or precedente.get("retiree"):
                historique.append({"ancienne": precedente.get("valeur"), "nouvelle": nouvelle,
                                   "preuves": sorted({a.get("origine") or a.get("source") for a in retenues}),
                                   "motif": "nouvelle preuve plus compétente" if c_nouv > c_anc else "ancienne source retirée"})
            else:
                contradictoire = True
                valeurs.append({"contexte": "valeur précédente", "valeur": None,
                                "valeurs_en_conflit": [{"valeur": precedente.get("valeur"), "sources": precedente.get("preuves", [])},
                                                       {"valeur": nouvelle, "sources": sorted({a.get("origine") or a.get("source") for a in retenues})}]})

    secondaire_seul = all(nature_source(a) == "secondaire" for a in retenues)
    sortie = {"valeurs": valeurs, "references_conservees": refusees, "divergences": divergences,
              "historique_valeurs": historique, "alertes": alertes,
              "obligations": [r for r in reutilisations if r.get("obligations") and any(v for k, v in r["obligations"].items() if k != "forme_attribution")]}
    if secondaire_seul:
        sortie["niveau"] = "complement"
        sortie["nature_preuve"] = "secondaire"
    if contradictoire:
        return {"etat": "contradictoire", "valeur_synthese": None, **sortie}
    if incertain:
        return {"etat": "incertain", **sortie, "motif": "source secondaire sans ouvrage cité"}
    par_contexte = [len(_origines_independantes(g)) for g in contextes.values()]
    etat = "corrobore" if min(par_contexte) >= 2 else "documente"
    return {"etat": etat, "origines_independantes": min(par_contexte), **sortie}


LICENCES_LIBRES = {"cc0", "pd", "cc-by", "cc-by-sa"}
LICENCES_NC = {"cc-by-nc", "cc-by-nc-sa"}
TAILLE_MIN_PHOTO = 640


def decider_photo(photo: dict, profil: dict | None = None) -> dict:
    """Une photo n'est retenue que si sa licence permet de l'afficher, de la redimensionner
    et de la recadrer, si son auteur est connu (crédit obligatoire) et si elle est assez grande."""
    profil = profil or {}
    licence = (photo.get("licence") or "inconnue").lower()
    cote = max(photo.get("largeur") or 0, photo.get("hauteur") or 0)
    if "nd" in licence.split("-"):
        return {"admise": False, "motif": "licence sans modification (ND) : recadrage et redimensionnement interdits"}
    if licence in LICENCES_NC:
        if profil.get("usage_commercial"):
            return {"admise": False, "motif": "licence non commerciale incompatible avec l'usage déclaré"}
    elif licence not in LICENCES_LIBRES:
        return {"admise": False, "motif": f"licence « {licence} » non réutilisable ou inconnue"}
    if licence not in {"cc0", "pd"} and not photo.get("auteur"):
        return {"admise": False, "motif": "auteur inconnu : le crédit exigé par la licence est impossible"}
    if cote and cote < TAILLE_MIN_PHOTO:
        return {"admise": False, "motif": f"image trop petite ({cote} px, minimum {TAILLE_MIN_PHOTO})"}
    if not photo.get("identite_verifiee"):
        return {"admise": False, "motif": "rattachement de la photo à l'espèce non vérifié"}
    restriction = "usage non commercial seulement" if licence in LICENCES_NC else None
    return {"admise": True, "motif": "licence réutilisable, auteur connu, espèce vérifiée", **({"restriction": restriction} if restriction else {})}


def decider_photos(photos: list[dict], profil: dict | None = None) -> dict:
    """Garde l'ordre de priorité des sources ; la première photo admise est proposée comme
    recommandée. Le skill ne valide jamais une photo : la validation appartient à l'utilisateur."""
    resultats = [{**p, **decider_photo(p, profil)} for p in photos]
    admises = [r for r in resultats if r["admise"]]
    return {
        "recommandee": admises[0].get("id") if admises else None,
        "admises": [r.get("id") for r in admises],
        "refusees": [{"id": r.get("id"), "motif": r["motif"]} for r in resultats if not r["admise"]],
    }


def decider_localisation(localisation: dict) -> dict:
    """Section 13.3 : grain le plus protecteur ; jamais de reconstitution."""
    grains = localisation.get("grains_autorises", [])
    ordre = ["masquee", "departement", "maille_10km", "commune", "maille_1km", "precise"]
    if localisation.get("regle_incertaine") or not grains:
        return {"grain": "masquee" if not grains else grains[0], "motif": "règle incertaine : grain le plus protecteur"}
    grain = min(grains, key=ordre.index)
    return {"grain": grain, "motif": f"restriction de {localisation.get('source_restriction', 'la source')}", "croisement_interdit": True}


def decider(dossier: dict) -> dict:
    """Point d'entrée : un dossier peut contenir l'admission et/ou des champs."""
    sortie: dict = {}
    if "identite" in dossier or "noms" in dossier or "presence" in dossier:
        sortie["admission"] = decider_admission(dossier)
    if "champs" in dossier:
        sortie["champs"] = {nom: decider_champ(c, dossier.get("profil"), dossier.get("cumul")) for nom, c in dossier["champs"].items()}
    if "photos" in dossier:
        sortie["photos"] = decider_photos(dossier["photos"], dossier.get("profil"))
    if "localisation" in dossier:
        sortie["localisation"] = decider_localisation(dossier["localisation"])
    return sortie


def main(argv: list[str]) -> int:
    texte = Path(argv[1]).read_text(encoding="utf-8") if len(argv) > 1 else sys.stdin.read()
    json.dump(decider(json.loads(texte)), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
