"""TAXREF (mini-export fictif) et photos (réseau simulé) : aucune requête réelle."""

import hashlib
import io
import json
import zipfile

import pytest

from efr import licences, photos, reseau, taxref
from efr.erreurs import ErreurValidation, Refus

EN_TETE = [
    "REGNE",
    "PHYLUM",
    "CLASSE",
    "ORDRE",
    "FAMILLE",
    "GROUP1_INPN",
    "GROUP2_INPN",
    "GROUP3_INPN",
    "CD_NOM",
    "CD_REF",
    "RANG",
    "LB_NOM",
    "LB_AUTEUR",
    "NOM_COMPLET",
    "NOM_VERN",
    "HABITAT",
    "FR",
    "URL",
]


def ligne(cd_nom, cd_ref, nom, fr="P", vern="", rang="ES"):
    return [
        "Animalia",
        "Chordata",
        "Amphibia",
        "Anura",
        "Ranidae",
        "Chordés",
        "Amphibiens",
        "",
        cd_nom,
        cd_ref,
        rang,
        nom,
        "Linnaeus, 1758",
        f"{nom} Linnaeus, 1758",
        vern,
        "2",
        fr,
        f"https://inpn.mnhn.fr/espece/cd_nom/{cd_nom}",
    ]


@pytest.fixture
def export(tmp_path):
    lignes = [
        EN_TETE,
        ligne("351", "351", "Rana temporaria", vern="Grenouille rousse"),
        ligne("353", "351", "Rana rufa"),
        ligne("1", "1", "Rana sansstatut", fr=""),
        ligne("2", "2", "Bufo absent", fr="A"),
        ligne("3", "3", "Hyla x", fr="Z9"),
    ]
    (tmp_path / "TAXREFv18.txt").write_text("\n".join("\t".join(x) for x in lignes), encoding="utf-8")
    (tmp_path / "habitats_note.csv").write_text("HABITAT;LB_HABITAT\n2;Eau douce\n", encoding="utf-8")
    return tmp_path


def test_taxref_nom_retenu_synonyme_vernaculaire(export):
    for nom, type_ in (("Rana temporaria", "nom_retenu"), ("Rana rufa", "synonyme"), ("grenouille ROUSSE", "vernaculaire")):
        r = taxref.chercher(export, nom)
        assert r["resultats"][0]["cd_ref"] == "351" and type_ in r["resultats"][0]["correspondance"]
        assert r["resultats"][0]["decision_taxref"]["decision"] == "fiche"
        assert "origine" not in r["resultats"][0]["decision_taxref"], "le code P ne vaut pas indigénat"


def test_taxref_absence_de_statut_et_code_inconnu(export):
    assert taxref.chercher(export, "Rana sansstatut")["resultats"][0]["decision_taxref"]["decision"] == "sans_statut"
    assert taxref.chercher(export, "Hyla x")["resultats"][0]["decision_taxref"]["decision"] == "candidature"
    compte = taxref.compter(export)
    assert compte["par_decision"]["sans_statut"] == 1 and compte["par_decision"]["fiche"] == 1


def test_taxref_telechargement_refuse_une_empreinte_differente(monkeypatch, tmp_path):
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("TAXREFv18.txt", "x")
    monkeypatch.setattr(reseau, "obtenir", lambda url, **k: reseau.Reponse(url, 200, None, tampon.getvalue()))
    with pytest.raises(ErreurValidation):
        taxref.telecharger(tmp_path / "t")
    assert not (tmp_path / "t" / "TAXREFv18.txt").exists()


def test_taxref_telechargement_verifie_puis_extrait(monkeypatch, tmp_path):
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("TAXREFv18.txt", "ok")
        z.writestr("inutile.pdf", "x")
    contenu = tampon.getvalue()
    config = taxref.charger_config("18")
    monkeypatch.setattr(
        taxref,
        "charger_config",
        lambda v: {**config, "export": {**config["export"], "sha256": hashlib.sha256(contenu).hexdigest(), "taille_octets": len(contenu)}},
    )
    monkeypatch.setattr(reseau, "obtenir", lambda url, **k: reseau.Reponse(url, 200, None, contenu))
    taxref.telecharger(tmp_path / "t")
    assert sorted(p.name for p in (tmp_path / "t").iterdir()) == ["TAXREFv18.txt"]


WIKITEXTE = """{{Information
| Author = [https://www.flickr.com/people/x Frank Vassen] from Brussels
}}
{{self|cc-by-sa-4.0|GFDL}}"""


def test_photos_lecture_wikitexte_et_auteurs():
    lic, auteur = photos.licence_et_auteur_wikitexte(WIKITEXTE)
    assert (lic.code, lic.version) == ("cc-by-sa", "4.0") and auteur.startswith("Frank Vassen")
    assert photos.nettoyer_auteur("'''Dark'''one") == "Darkone"
    assert photos.nettoyer_auteur("No machine-readable author provided. Esv assumed (based on copyright claims).") == "Esv"
    assert photos.auteur_inaturalist({"attribution": "no rights reserved"}, {"user": {"login": "jdupont"}}) == "jdupont"
    assert (
        photos.orientation(3000, 2000) == "paysage"
        and photos.orientation(1000, 2000) == "portrait"
        and photos.orientation(None, 1) == "inconnue"
    )


def test_photos_inaturalist_simule(monkeypatch):
    obs = {
        "results": [
            {
                "id": 9,
                "faves_count": 4,
                "taxon": {"name": "Rana temporaria", "rank": "species"},
                "photos": [
                    {
                        "id": 5,
                        "license_code": "cc-by",
                        "attribution": "(c) Marie, some rights reserved (CC BY)",
                        "url": "https://inaturalist-open-data.s3.amazonaws.com/photos/5/square.jpg",
                        "original_dimensions": {"width": 2000, "height": 1500},
                    }
                ],
            },
            {"id": 10, "taxon": {"name": "Rana arvalis", "rank": "species"}, "photos": [{"id": 6, "license_code": "cc0"}]},
        ]
    }
    monkeypatch.setattr(photos, "_json", lambda url: obs)
    c = photos.candidates_inaturalist("Rana temporaria", commercial=True)
    assert len(c) == 1 and c[0]["auteur"] == "Marie" and c[0]["identite"] == "indice" and c[0]["url_image"].endswith("large.jpg")
    fiche = photos.fiche_candidate(c[0])
    assert fiche["licence"] == "cc-by" and fiche["licence_url"] is None and "4.0" not in fiche["credit"]


def test_photos_commons_simule(monkeypatch):
    entite = {
        "entities": {
            "Q1": {
                "claims": {
                    "P225": [{"mainsnak": {"datavalue": {"value": "Rana temporaria"}}}],
                    "P18": [{"mainsnak": {"datavalue": {"value": "A.jpg"}}}],
                }
            }
        }
    }
    monkeypatch.setattr(photos.reseau, "obtenir", lambda url, **k: reseau.Reponse("https://www.wikidata.org/wiki/Q1", 200, None, b""))
    monkeypatch.setattr(
        photos,
        "_json",
        lambda url: (
            entite
            if "EntityData" in url
            else {
                "query": {
                    "pages": {
                        "1": {
                            "imageinfo": [
                                {
                                    "width": 2000,
                                    "height": 1500,
                                    "extmetadata": {"LicenseShortName": {"value": "CC BY-SA 4.0"}, "Artist": {"value": "<a>Jean</a>"}},
                                }
                            ]
                        }
                    }
                }
            }
        ),
    )
    monkeypatch.setattr(photos, "recherche_commons", lambda q, limite=6: [])
    c = photos.candidates_commons("Rana temporaria")
    assert c and c[0]["licence"] == licences.Licence("cc-by-sa", "4.0") and c[0]["auteur"] == "Jean" and c[0]["identite"] == "indice_fort"


def test_photos_element_wikidata_nom_different(monkeypatch):
    monkeypatch.setattr(photos.reseau, "obtenir", lambda url, **k: reseau.Reponse("https://www.wikidata.org/wiki/Q1", 200, None, b""))
    monkeypatch.setattr(
        photos, "_json", lambda url: {"entities": {"Q1": {"claims": {"P225": [{"mainsnak": {"datavalue": {"value": "Autre"}}}]}}}}
    )
    assert photos.element_wikidata("Rana temporaria") is None


def test_photos_refus_reseau_sans_contournement(monkeypatch):
    def refuse(url, **k):
        raise Refus("403", url)

    monkeypatch.setattr(photos.reseau, "obtenir", refuse)
    assert photos.candidates_commons("Rana temporaria") == [] and photos.candidates_inaturalist("Rana temporaria", True) == []


def test_photos_telechargement_echec_note(monkeypatch, tmp_path):
    def refuse(url, **k):
        raise Refus("403", url)

    monkeypatch.setattr(photos.reseau, "obtenir", refuse)
    c = [{"url_image": "https://upload.wikimedia.org/a.jpg"}]
    photos.telecharger(c, tmp_path)
    assert "échec" in c[0]["telechargement"]
    json.dumps(c)


def test_mesurer_ne_confond_pas_deux_fichiers_de_meme_nom(tmp_path, capsys):
    """Non-régression : des exports tous nommés fiche.json étaient comptés comme une seule fiche."""
    import importlib.util
    import json
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mesurer", Path(__file__).parent / "mesures" / "mesurer.py")
    assert spec and spec.loader
    mesurer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mesurer)
    chemins = []
    for i in (1, 2):
        d = tmp_path / str(i)
        d.mkdir()
        f = d / "fiche.json"
        f.write_text(json.dumps({"id": f"EFF-{i}", "etat": "fiche_partielle", "familles": {}}), encoding="utf-8")
        chemins.append(str(f))
    mesurer.main([*chemins, "--json"])
    assert len(json.loads(capsys.readouterr().out)["fiches"]) == 2
