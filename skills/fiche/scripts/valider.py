#!/usr/bin/env python3
"""Valide une fiche ou une candidature : schémas, puis cohérence des contrôles et des obligations.

Usage : python3 valider.py sortie.json [autre.json ...]
Le type est déduit du champ « etat » (candidate → candidature, sinon fiche).
Nécessite le paquet jsonschema ; sans lui, seuls les champs obligatoires sont contrôlés.

Cohérence vérifiée en plus du schéma :
- tout contrôle déclaré exécuté porte sa trace (script, version, document et empreinte, résultat) ;
- un contrôle non exécuté porte son motif ;
- chaque document secondaire dont la fiche reprend des informations a un contrôle de
  similarité, exécuté ou déclaré non exécuté avec motif ;
- chaque contenu repris qui exige une attribution figure dans `reutilisation_fiche`,
  avec un texte d'attribution ; chaque photo porte son crédit ;
- un profil commercial ne contient aucun contenu non commercial.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCHEMAS = Path(__file__).resolve().parent.parent / "schemas"


def charger(nom: str) -> dict:
    return json.loads((SCHEMAS / nom).read_text(encoding="utf-8"))


def schema_pour(document: dict) -> str:
    return "candidature.schema.json" if document.get("etat") == "candidate" else "fiche.schema.json"


def erreurs(document: dict) -> list[str]:
    nom = schema_pour(document)
    schema = charger(nom)
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        manquants = [c for c in schema.get("required", []) if c not in document]
        return [f"champ obligatoire absent : {c}" for c in manquants]
    ressources = [
        (f"{charger(f.name)['$id']}", Resource.from_contents(charger(f.name)))
        for f in SCHEMAS.glob("*.schema.json")
    ]
    ressources += [(f.name, Resource.from_contents(charger(f.name))) for f in SCHEMAS.glob("*.schema.json")]
    registre = Registry().with_resources(ressources)
    validateur = Draft202012Validator(schema, registry=registre)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '(racine)'} : {e.message}"
        for e in sorted(validateur.iter_errors(document), key=lambda e: list(e.absolute_path))
    ]


def _affirmations(document: dict):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from reformulation import affirmations
    return affirmations(document)


def coherence(document: dict) -> list[str]:
    erreurs_ = []
    execution = document.get("execution", {})
    controles = execution.get("controles", [])
    for i, c in enumerate(controles):
        if c.get("statut") == "execute":
            manquants = [k for k in ("script", "version_script", "resultat") if not c.get(k)]
            if c.get("controle") == "similarite_textuelle" and not (c.get("document") or {}).get("empreinte"):
                manquants.append("document.empreinte")
            if manquants:
                erreurs_.append(f"execution/controles[{i}] : contrôle annoncé comme exécuté sans trace ({', '.join(manquants)})")
        elif c.get("statut") == "non_execute" and not c.get("motif"):
            erreurs_.append(f"execution/controles[{i}] : contrôle non exécuté sans motif")
    couverts = {(c.get("document") or {}).get("url") for c in controles if c.get("controle") == "similarite_textuelle"}
    secondaires = set()
    for _, a in _affirmations(document):
        nature = a.get("nature_source") or ("secondaire" if a.get("niveau") == "complement" else None)
        if nature == "secondaire" and a.get("url") and (a.get("reutilisation") or {}).get("contenu_repris", True):
            secondaires.add(a["url"])
    for url in sorted(secondaires - couverts):
        erreurs_.append(f"aucun contrôle de similarité (exécuté ou motivé) pour le document consulté {url}")
    rf = document.get("reutilisation_fiche")
    attribues = {x.get("contenu") for x in (rf or {}).get("attributions", []) if x.get("texte")}
    for chemin, a in _affirmations(document):
        reut = a.get("reutilisation") or {}
        if reut.get("contenu_repris") is False:
            continue
        if (reut.get("obligations") or {}).get("attribution") and chemin not in attribues:
            erreurs_.append(f"{chemin} : attribution exigée absente de reutilisation_fiche (export)")
    for i, photo in enumerate(document.get("photos", [])):
        if photo.get("statut") == "refusee":
            continue
        if photo.get("licence") not in ("cc0", "pd") and not photo.get("credit"):
            erreurs_.append(f"photos[{i}] : crédit absent")
        if rf is not None and f"/photos[{i}]" not in attribues:
            erreurs_.append(f"photos[{i}] : crédit absent de reutilisation_fiche (export)")
    if rf and rf.get("profil", {}).get("usage_commercial") and rf.get("non_commercial"):
        erreurs_.append(f"profil commercial : contenus non commerciaux présents {rf['non_commercial']}")
    return erreurs_


def main(chemins: list[str]) -> int:
    code = 0
    for chemin in chemins:
        document = json.loads(Path(chemin).read_text(encoding="utf-8"))
        liste = erreurs(document) + coherence(document)
        if liste:
            code = 1
            print(f"✘ {chemin} ({schema_pour(document)})")
            for e in liste:
                print(f"   - {e}")
        else:
            print(f"✔ {chemin} ({schema_pour(document)})")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
