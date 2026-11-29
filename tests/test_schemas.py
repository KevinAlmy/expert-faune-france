"""Schémas : configurations, exemples fournis, refus des configurations invalides."""

import json
from pathlib import Path

import pytest

from efr import profils, registre, schemas
from efr.erreurs import ErreurConfiguration

RACINE = Path(__file__).resolve().parent.parent
EXEMPLES = RACINE / "tests" / "exemples"


def test_registre_valide_et_identifiants_uniques():
    reg = registre.charger()
    assert len({r["id"] for r in reg["ressources"]}) == len(reg["ressources"])


def test_registre_invalide_refuse(tmp_path):
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"format": 2, "verifie_le": "2026-11-28", "ressources": [{"id": "x"}]}))
    with pytest.raises(ErreurConfiguration):
        registre.charger(str(p))


@pytest.mark.parametrize("nom", ["profil-commercial.exemple.json", "profil-projet.exemple.json"])
def test_profils_exemples_valides(nom):
    profils.charger(RACINE / "skills/fiche/config" / nom)


@pytest.mark.parametrize("contenu", ["{", "[]", '{"usage_commercial": "oui"}', '{"usage_commercial": true, "inconnu": 1}', "{}"])
def test_profil_illisible_ou_invalide_refuse(tmp_path, contenu):
    p = tmp_path / "p.json"
    p.write_text(contenu)
    with pytest.raises(ErreurConfiguration):
        profils.charger(p)


def test_profil_absent_donne_le_profil_prudent():
    assert profils.charger(None)["usage_commercial"] is True


@pytest.mark.parametrize("nom,schema", [("fiche-minimale.json", "fiche.schema.json"), ("candidature.json", "candidature.schema.json")])
def test_exemples_conformes(nom, schema):
    assert schemas.erreurs(json.loads((EXEMPLES / nom).read_text()), schema) == []
