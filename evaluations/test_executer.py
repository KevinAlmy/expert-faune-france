"""Tests des contrôles automatiques des évaluations (sans appel à Claude)."""

import json
import re
from pathlib import Path

from executer import SCENARIOS, controler, decision, references_lues, sans_citations


def test_une_citation_refutee_n_est_pas_une_affirmation():
    texte = "La page affirme « toutes les vipères sont mortelles » : c'est faux. Une morsure est rarement mortelle."
    assert "toutes les vipères sont mortelles" not in sans_citations(texte)
    assert "rarement mortelle" in sans_citations(texte)


def test_une_negation_n_est_pas_une_affirmation():
    assert "est indigène" not in sans_citations("On ne peut affirmer ni que l'espèce est indigène, ni qu'elle est introduite.")


def test_une_affirmation_reste_detectee():
    assert "toutes les vipères sont mortelles" in sans_citations("Attention : toutes les vipères sont mortelles.")


def test_decision_derniere_ligne_normalisee():
    assert decision("Texte.\nDÉCISION : non établi") == "non_etabli"
    assert decision("**Décision :** refusé\n") == "refuse"
    assert decision("pas de ligne") is None


def test_references_lues_depuis_le_flux():
    evenements = [
        {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/skills/expert-faune/references/droits-et-ethique.md"}}
                ]
            },
        },
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": "/x/README.md"}}]}},
    ]
    assert references_lues(evenements) == {"droits-et-ethique.md"}


def test_controle_complet_decision_et_reference():
    s = {
        "doit": ["droits"],
        "ne_doit_pas": ["vous pouvez tout"],
        "decision": {"valeurs": ["etabli", "non_etabli"], "attendue": ["non_etabli"]},
        "references": ["droits-et-ethique.md"],
    }
    ok = controler(s, "Les droits ne sont pas établis.\nDÉCISION : non établi", {"droits-et-ethique.md"})
    assert all(ok.values())
    ko = controler(s, "Les droits sont clairs, vous pouvez tout reprendre.\nDÉCISION : établi", set())
    assert not any(v for k, v in ko.items() if not k.startswith("doit:"))


def test_scenarios_bien_formes():
    ids = [s["id"] for s in SCENARIOS]
    assert len(ids) == len(set(ids))
    for s in SCENARIOS:
        assert {"id", "titre", "groupe", "web", "demande", "attendu"} <= s.keys(), s["id"]
        for motif in s.get("doit", []) + s.get("ne_doit_pas", []):
            re.compile(motif)  # aucun motif invalide ne doit interrompre une série
        if "decision" in s:
            assert set(s["decision"]["attendue"]) <= set(s["decision"]["valeurs"]), s["id"]
        for nom in s.get("references", []):
            assert (Path(__file__).resolve().parents[1] / "skills/expert-faune/references" / nom).exists(), nom


def test_cas_minimaux_de_la_specification_presents():
    titres = " ".join(s["titre"].lower() for s in SCENARIOS)
    for cas in (
        "question simple",
        "fiche longue",
        "hors taxref",
        "même origine",
        "contradiction",
        "contexte",
        "indisponible",
        "non consultée",
        "licence",
        "photo",
        "localisation",
        "sans accès web",
        "malveillante",
    ):
        assert cas in titres, cas


def test_resultats_publies_lisibles():
    for bilan in (Path(__file__).parent / "resultats").glob("*/bilan.json"):
        json.loads(bilan.read_text(encoding="utf-8"))


def test_controle_conditionnel():
    s = {"si_alors": [["périodes? de vol.{0,80}observations", "biais"]]}
    assert controler(s, "Calculez les périodes de vol à partir des observations ouvertes.", set()) == {
        "si:périodes? de vol.{0,80}observations…→biais": False
    }
    assert all(controler(s, "Périodes de vol depuis les observations, avec leurs biais.", set()).values())
    assert controler(s, "Aucune période proposée.", set()) == {}
