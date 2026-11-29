"""Décision de réutilisation d'un contenu, pour la ressource et l'usage concernés.

Règles (aucune autorisation implicite) :
- ressource inconnue, portée non décrite, licence inconnue → ``indetermine`` (contenu non repris,
  référence conservée, autre source recherchée) ;
- ``reference_seulement`` → contenu jamais repris automatiquement, quel que soit le nombre
  d'usages : les seuils du journal sont des alertes de gestion, pas des autorisations ;
- licence non commerciale et profil commercial → ``refuse`` ;
- ND : refusé si le contenu est adapté ou recadré ; refusé aussi sans modification, par
  politique de simplicité, sauf si le profil l'accepte (un redimensionnement purement
  technique reste permis par les licences CC 4.0, §2(a)(4), mais un recadrage est une
  adaptation).
Ce module ne fait aucun accès réseau ni aucune écriture.
"""

from __future__ import annotations

from typing import Any

from . import licences, registre

PORTEE_PAR_TYPE = {
    "fait": "faits",
    "texte_adapte": "texte",
    "texte": "texte",
    "donnee": "donnees",
    "image": "images",
    "image_modifiee": "images",
    "son": "sons",
}
MODIFIE = {"texte_adapte", "image_modifiee"}


def _decision(base: dict, decision: str, motif: str, **extra: Any) -> dict:
    repris = decision in ("autorise", "autorise_sous_conditions")
    return {**base, "decision": decision, "contenu_repris": repris, "motif": motif, "chercher_alternative": not repris, **extra}


def _obligations(portee: dict, lic: licences.Licence | None, type_contenu: str, a: dict, r: dict | None) -> dict:
    modifie = type_contenu in MODIFIE
    attribution = bool(portee.get("attribution")) or bool(lic and lic.attribution)
    return {
        "attribution": attribution,
        "forme_attribution": portee.get("forme_attribution"),
        "producteur": (r or {}).get("producteur"),
        "titre": a.get("origine") or a.get("titre"),
        "source_stable": a.get("url"),
        "jeu_version": (r or {}).get("version"),
        "date_consultation": a.get("consulte_le"),
        "licence": lic.libelle if lic else portee.get("licence"),
        "lien_licence": lic.url if lic else None,
        "mention_modification": modifie and (bool(portee.get("mention_modification")) or bool(lic and lic.attribution)),
        "partage_identique": modifie and (bool(portee.get("partage_identique")) or bool(lic and lic.partage_identique)),
        "perimetre": "contenu adapté uniquement" if modifie else "contenu repris",
        "usage_non_commercial_seulement": bool(lic and lic.non_commerciale),
    }


def decider(a: dict, profil: dict, reg: dict | None = None) -> dict:
    """Décision motivée : ``autorise``, ``autorise_sous_conditions``, ``refuse`` ou ``indetermine``."""
    reg = reg or registre.charger()
    reut = a.get("reutilisation") or {}
    type_contenu = reut.get("type_contenu", "fait")
    res = registre.resoudre(a, reg)
    base = {
        "ressource": res.ressource["id"] if res.ressource else None,
        "jeu_origine": res.jeu_origine,
        "type_contenu": type_contenu,
        "resolution": res.motif,
    }
    if res.ressource is None:
        return _decision(base, "indetermine", res.motif)
    r = res.ressource
    cle_portee = PORTEE_PAR_TYPE.get(type_contenu)
    portee = r["portees"].get(cle_portee) if cle_portee else None
    if portee is None:
        return _decision(base, "indetermine", f"{r['nom']} : portée « {cle_portee or type_contenu} » non décrite dans le registre")
    commercial = bool(profil.get("usage_commercial"))
    politique = portee["politique"]

    lic: licences.Licence | None = None
    if r["niveau_droits"] == "element" and politique != "libre":
        lic = licences.lire(reut.get("licence") or a.get("licence"))
        if not lic.connue:
            return _decision(base, "indetermine", f"{r['nom']} : licence de l'élément non indiquée")
        if lic.code == "arr":
            return _decision(base, "refuse", f"{r['nom']} : élément sous droits réservés")
        if lic.code == "gfdl":
            return _decision(base, "refuse", "GFDL seule : conditions d'attribution impraticables pour cet usage")
        if lic.non_commerciale and commercial:
            return _decision(base, "refuse", f"licence {lic.libelle} : usage non commercial seulement")
        if lic.sans_modification and (type_contenu in MODIFIE or not profil.get("accepter_nd_sans_modification")):
            return _decision(
                base,
                "refuse",
                f"licence {lic.libelle} : "
                + (
                    "adaptation ou recadrage interdits"
                    if type_contenu in MODIFIE
                    else "contenu sans modification exclu par politique de simplicité du profil"
                ),
            )
        obligations = _obligations(portee, lic, type_contenu, a, r)
        return _decision(
            base,
            "autorise_sous_conditions" if obligations["attribution"] or obligations["partage_identique"] else "autorise",
            f"licence de l'élément ({lic.libelle}) compatible avec l'usage",
            licence=lic.libelle,
            obligations=obligations,
        )

    if politique == "indeterminee":
        return _decision(base, "indetermine", f"{r['nom']} : {portee['fondement']}")
    if politique == "reference_seulement":
        return _decision(base, "refuse", f"{r['nom']} : {portee['fondement']} ; référence conservée, contenu non repris")
    usage = portee["usage_commercial"]
    if commercial and usage == "interdit":
        return _decision(base, "refuse", f"{r['nom']} : usage commercial non autorisé pour cette portée")
    if commercial and usage == "indetermine":
        return _decision(base, "indetermine", f"{r['nom']} : usage commercial non établi pour cette portée")
    lic = licences.lire(portee["licence"]) if politique == "conditions" else None
    obligations = _obligations(portee, lic if lic and lic.connue else None, type_contenu, a, r)
    decision = "autorise_sous_conditions" if obligations["attribution"] or obligations["partage_identique"] else "autorise"
    return _decision(base, decision, f"{r['nom']} : {portee['fondement']}", licence=portee["licence"], obligations=obligations)
