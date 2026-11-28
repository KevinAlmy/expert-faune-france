"""Contrôles vérifiables et obligations d'export (valider.coherence, obligations.appliquer)."""

import copy
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "fiche" / "scripts"))

from obligations import appliquer, cumuler  # noqa: E402
from reformulation import empreinte, enregistrer, examiner  # noqa: E402
from valider import coherence  # noqa: E402

URL = "https://fr.wikipedia.org/w/index.php?title=X&action=raw"
SOURCE = "La femelle pond de 700 à 4500 œufs en amas gélatineux, déposés sur le fond."


def fiche():
    return {
        "familles": {"reproduction": {"champs": {"ponte": {"affirmations": [
            {"valeur": "700 à 4 500 œufs par ponte", "source": "Wikipédia FR", "url": URL, "origine": "Guide A 2010",
             "nature_source": "secondaire", "niveau": "complement", "reutilisation": {"licence": "CC BY-SA 4.0", "type_contenu": "texte_adapte"}},
            {"valeur": "avril", "source": "GBIF", "url": "https://api.gbif.org/v1/occurrence/1", "origine": "Jeu X",
             "reutilisation": {"licence": "CC BY 4.0", "type_contenu": "donnee"}},
        ]}}}},
        "photos": [{"credit": "Photo : A, CC BY 4.0, via Commons", "licence": "cc-by", "licence_libelle": "CC BY 4.0",
                    "licence_url": "https://creativecommons.org/licenses/by/4.0/", "statut": "proposee"}],
        "execution": {},
    }


def controle_reel(doc):
    enregistrer(doc, Path("fiche.json"), Path("page.txt"), SOURCE, URL, examiner(doc, SOURCE, URL))


def test_fiche_complete_et_coherente():
    doc = fiche()
    controle_reel(doc)
    appliquer(doc, {"usage_commercial": True})
    assert coherence(doc) == []
    trace = doc["execution"]["controles"][0]
    assert trace["document"]["empreinte"] == empreinte(SOURCE) and trace["version_script"]


def test_controle_annonce_mais_non_execute():
    doc = fiche()
    appliquer(doc)
    doc["execution"]["controles"] = [{"controle": "similarite_textuelle", "statut": "execute", "resultat": {"reprises": 0},
                                      "document": {"url": URL}}]
    erreurs = coherence(doc)
    assert any("sans trace" in e for e in erreurs)


def test_document_secondaire_sans_controle():
    doc = fiche()
    appliquer(doc)
    assert any("aucun contrôle de similarité" in e for e in coherence(doc))
    doc["execution"]["controles"] = [{"controle": "similarite_textuelle", "statut": "non_execute", "document": {"url": URL},
                                      "motif": "page devenue inaccessible"}]
    assert not any("contrôle de similarité" in e for e in coherence(doc))


def test_attribution_absente_de_l_export():
    doc = fiche()
    controle_reel(doc)
    appliquer(doc)
    casse = copy.deepcopy(doc)
    casse["reutilisation_fiche"]["attributions"] = [x for x in casse["reutilisation_fiche"]["attributions"] if "ponte/affirmations[0]" not in x["contenu"]]
    assert any("attribution exigée absente" in e for e in coherence(casse))
    sans_credit = copy.deepcopy(doc)
    sans_credit["photos"][0]["credit"] = ""
    sans_credit["reutilisation_fiche"]["attributions"] = [x for x in sans_credit["reutilisation_fiche"]["attributions"] if x["contenu"] != "/photos[0]"]
    assert any("crédit absent" in e for e in coherence(sans_credit))


def test_texte_adapte_wikipedia_porte_partage_identique_et_modification():
    doc = fiche()
    appliquer(doc, {"usage_commercial": True})
    ob = doc["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["reutilisation"]["obligations"]
    assert ob["attribution"] and ob["mention_modification"] and ob["partage_identique"]
    assert any("ponte/affirmations[0]" in c for c in doc["reutilisation_fiche"]["partage_identique"])


def test_profil_commercial_sans_contenu_nc():
    doc = fiche()
    doc["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][1]["reutilisation"]["licence"] = "CC BY-NC 4.0"
    controle_reel(doc)
    appliquer(doc, {"usage_commercial": True})
    assert doc["reutilisation_fiche"]["non_commercial"] == []
    assert any(r["origine"] == "Jeu X" for r in doc["reutilisation_fiche"]["references_sans_reprise"])
    assert coherence(doc) == []


def test_cumul_des_prelevements_par_jeu(tmp_path):
    for i in range(3):
        doc = fiche()
        appliquer(doc)
        (tmp_path / f"f{i}.json").write_text(json.dumps(doc), encoding="utf-8")
    cumul = cumuler(tmp_path)
    assert cumul["wikipedia:fr"]["fiches"] == 3


def test_page_wikipedia_jamais_prise_pour_une_publication():
    from decider import ressource_pour
    a = {"source": "Wikipédia en français, article « Grenouille rousse »", "url": "https://fr.wikipedia.org/wiki/Grenouille_rousse",
         "origine": "Duguet & Melki 2003", "niveau": "complement"}
    assert ressource_pour(a)["id"] == "wikipedia"
    b = {"source": "Bulletin de la Société herpétologique de France n° 188, article", "url": "https://lashf.org/ressources/x",
         "origine": "Gippner et al. 2026"}
    assert ressource_pour(b)["id"] == "literature"
