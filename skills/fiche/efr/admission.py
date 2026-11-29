"""Admission : identité, présence sauvage en métropole, noms, scission et fusion (règles pures).

TAXREF est prioritaire, jamais exclusif : un statut vide, négatif ou ancien n'empêche pas
l'examen de preuves alternatives pertinentes, et l'absence de statut n'est pas une preuve
d'absence. Les désaccords entre référentiels sont conservés.
"""

from __future__ import annotations

from typing import Any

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
    return {str(p.get("origine") or p.get("source")) for p in preuves}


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
            if taxref.get("origine"):
                preuve["origine_biogeographique"] = taxref["origine"]
            return (
                "etablie",
                taxref.get("qualification"),
                [preuve],
                (f"TAXREF v{taxref.get('version')} : code {taxref.get('code')} ({taxref.get('signification')})"),
            )
        alternatives = [p for p in presence.get("preuves", []) if p.get("type") in PRESENCE_SUFFISANTE and p.get("type") != "taxref"]
        if decision in ("exclusion", "candidature", "sans_statut") and alternatives:
            # Preuves alternatives pertinentes : examinées malgré le statut TAXREF, désaccord conservé.
            qualification = presence.get("qualification", "etablie")
            if qualification not in QUALIF_EXCLUES and qualification not in QUALIF_CANDIDATES:
                return (
                    "etablie",
                    qualification,
                    alternatives,
                    (
                        f"présence étayée par {', '.join(sorted({p['type'] for p in alternatives}))} malgré TAXREF "
                        f"v{taxref.get('version')} (code « {taxref.get('code')} ») : désaccord entre référentiels conservé"
                    ),
                )
        if decision == "sans_statut":
            return "non_etablie", None, [], taxref.get("motif", "aucun statut TAXREF : absence de statut, pas preuve d'absence")
        if decision == "exclusion":
            return "exclue", None, [], taxref.get("motif", "exclue par TAXREF")
        if decision == "candidature":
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
        return (
            "etablie",
            qualification,
            retenues,
            "présence sauvage en métropole étayée par " + ", ".join(sorted({p["type"] for p in retenues})),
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
    resultat: dict[str, Any] = {
        "decision": "creer_fiche",
        "voie": voie,
        "qualification": qualification,
        "motif": motif,
        "preuves": {"identite": sorted(_origines(preuves_id)), "presence": sorted(_origines(preuves_pr))},
    }
    if voie == "hors_taxref":
        resultat["rapprochement_taxref_prevu"] = True
        taxref = (dossier.get("presence") or {}).get("taxref")
        if taxref:
            resultat["desaccord_referentiels"] = {
                "referentiel": f"TAXREF v{taxref.get('version')}",
                "code": taxref.get("code"),
                "decision_referentiel": taxref.get("decision"),
            }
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
            donnees.append(
                {
                    "id": donnee["id"],
                    "attribution": scission["concept_historique"],
                    "motif": "impossible à départager : attribution historique conservée",
                }
            )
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
