"""Export public, contrôles tracés, propriétés (permutations), licences et CLI de bout en bout."""

import json
import random
from pathlib import Path

import pytest

from efr import controles, html, licences, migration, publication, validation
from efr.cli import main
from efr.preuves import decider_champ

COMMERCIAL = {"usage_commercial": True, "nom_projet": "test"}
URL_W = "https://fr.wikipedia.org/w/index.php?title=X&action=raw"
DOCUMENT = "La femelle pond de 700 à 4500 œufs en amas gélatineux, déposés sur le fond. Le mâle chante la nuit."
OK = {
    k: True for k in ("animal_sujet_principal", "net", "vivant", "milieu_naturel", "sans_personne", "sans_filigrane", "sans_site_sensible")
}


FAMILLES = (
    "reconnaissance",
    "repartition",
    "habitats",
    "alimentation",
    "developpement",
    "comportements",
    "activite",
    "interactions",
    "conservation",
    "observation_respectueuse",
)


def fiche_demo():
    fiche = _fiche_demo()
    for nom in FAMILLES:
        fiche["familles"].setdefault(nom, {"recherche": "non_recherche", "champs": {}})
    return fiche


def _fiche_demo():
    return {
        "id": "EFF-TEST",
        "etat": "fiche_partielle",
        "identite": {
            "nom_retenu": "Rana temporaria",
            "preuves": [
                {
                    "valeur": "Rana temporaria",
                    "source": "TAXREF v18",
                    "url": "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
                    "origine": "TAXREF v18",
                }
            ],
        },
        "presence": {
            "qualification": "etablie",
            "preuves": [
                {
                    "valeur": "P",
                    "source": "TAXREF v18",
                    "url": "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
                    "origine": "TAXREF v18",
                }
            ],
        },
        "admission": {"voie": "taxref", "motif": "code P", "date": "2026-11-28"},
        "familles": {
            "reproduction": {
                "recherche": "recherche_partielle",
                "champs": {
                    "ponte": {
                        "affirmations": [
                            {
                                "valeur": "700 à 4 500 œufs par ponte",
                                "source": "Wikipédia FR",
                                "url": URL_W,
                                "origine": "Arnold & Ovenden 2010",
                                "nature_source": "secondaire",
                                "reference_citee": True,
                                "consulte_le": "2026-11-28",
                                "passage": {"localisation": "§ Reproduction", "extrait": "La femelle pond"},
                            }
                        ]
                    },
                    "phenologie": {
                        "affirmations": [
                            {
                                "valeur": "avril",
                                "source": "GBIF",
                                "url": "https://api.gbif.org/v1/occurrence/1",
                                "origine": "Jeu iNaturalist RG",
                                "reutilisation": {"licence": "CC BY-NC 4.0", "type_contenu": "donnee"},
                            }
                        ]
                    },
                    "longevite": {
                        "affirmations": [
                            {
                                "valeur": "10 ans",
                                "source": "AmphibiaWeb",
                                "url": "https://amphibiaweb.org/species/1",
                                "origine": "AmphibiaWeb",
                            }
                        ]
                    },
                },
            }
        },
        "couverture": {"date": "2026-11-28", "familles": {}},
        **{},
        "execution": {"date": "2026-11-28", "version_skill": "test", "sources_consultees": [], "indisponibilites": []},
        "photos": [],
        "photos_candidates": [
            {
                "source": "Wikimedia Commons",
                "url_page": "https://commons.wikimedia.org/wiki/File:A.jpg",
                "url_image": "https://upload.wikimedia.org/a.jpg",
                "licence": "cc-by-sa",
                "licence_libelle": "CC BY-SA 4.0",
                "licence_url": "https://creativecommons.org/licenses/by-sa/4.0/",
                "auteur": "A",
                "largeur": 2000,
                "hauteur": 1500,
                "orientation": "paysage",
                "identite": "indice_fort",
                "verification": "v",
                "credit": "Photo : A, CC BY-SA 4.0, via Wikimedia Commons",
                "consulte_le": "2026-11-28",
                "controle_visuel": {"effectue": True, **OK},
            },
            {
                "source": "iNaturalist",
                "url_page": "https://www.inaturalist.org/photos/1",
                "url_image": "https://inaturalist-open-data.s3.amazonaws.com/1.jpg",
                "licence": "cc-by-nc",
                "licence_libelle": "CC BY-NC",
                "auteur": "B",
                "largeur": 1500,
                "hauteur": 2000,
                "orientation": "portrait",
                "identite": "indice",
                "verification": "v",
                "credit": "Photo : B, CC BY-NC, via iNaturalist",
                "consulte_le": "2026-11-28",
                "controle_visuel": {"effectue": True, **OK},
            },
        ],
    }


def test_export_commercial_de_bout_en_bout(tmp_path):
    fiche = fiche_demo()
    controles.tracer(fiche, DOCUMENT, URL_W)
    publication.recalculer(fiche, COMMERCIAL)
    assert validation.valider(fiche) == []
    public = publication.export_public(fiche, COMMERCIAL)
    texte = json.dumps(public, ensure_ascii=False)
    champs = public["familles"]["reproduction"]["champs"]
    assert champs["phenologie"]["affirmations"] == [] and champs["phenologie"]["etat"] == "non_renseigne"
    assert champs["longevite"]["affirmations"] == [] and champs["longevite"]["references_sans_reprise"][0]["decision"] == "refuse"
    assert champs["ponte"]["etat"] == "documente"
    assert "extrait" not in texte and "latitude" not in texte and "BY-NC" not in json.dumps(public["photos"])
    assert [p["source"] for p in public["photos"]] == ["Wikimedia Commons"]
    page = html.rendre(public)
    assert "avril" not in page and "La femelle pond" not in page and "CC BY-SA 4.0" in page


def test_coordonnees_jamais_exportees():
    fiche = fiche_demo()
    controles.tracer(fiche, DOCUMENT, URL_W)
    fiche["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["coordonnees"] = [45.2, 5.7]
    fiche["photos_candidates"][0]["exif"] = {"GPSLatitude": 45.2}
    texte = json.dumps(publication.export_public(fiche, COMMERCIAL))
    assert "45.2" not in texte and "GPS" not in texte


def test_cli_publier_refuse_une_fiche_non_controlee(tmp_path, capsys):
    entree = tmp_path / "fiche.json"
    entree.write_text(json.dumps(fiche_demo()))
    assert main(["publier", str(entree), "--racine", str(tmp_path / "sortie"), "--nom", "rana"]) == 1
    assert "aucun contrôle de similarité" in capsys.readouterr().out


def test_cli_publier_puis_rendre(tmp_path):
    fiche = fiche_demo()
    controles.tracer(fiche, DOCUMENT, URL_W)
    entree = tmp_path / "fiche.json"
    entree.write_text(json.dumps(fiche))
    profil = tmp_path / "profil.json"
    profil.write_text(json.dumps({"usage_commercial": True, "nom_projet": "demo"}))
    assert main(["publier", str(entree), "--profil", str(profil), "--racine", str(tmp_path / "sortie"), "--nom", "rana"]) == 0
    dossier = next((tmp_path / "sortie" / "rana").iterdir())
    assert {p.name for p in dossier.iterdir()} == {"fiche.json", "fiche-publique.json", "fiche.html"}
    assert main(["rendre", str(dossier / "fiche.json"), "-o", str(tmp_path / "x.html")]) == 2, "seul un export public se rend"
    assert main(["rendre", str(dossier / "fiche-publique.json"), "-o", str(tmp_path / "x.html")]) == 0
    assert main(["valider", str(dossier / "fiche.json")]) == 0


def test_controle_perime_apres_changement_de_valeur():
    fiche = fiche_demo()
    controles.tracer(fiche, DOCUMENT, URL_W)
    publication.recalculer(fiche, COMMERCIAL)
    assert controles.verifier_traces(fiche) == []
    fiche["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["valeur"] = "autre valeur"
    assert any("périmé" in e for e in controles.verifier_traces(fiche))


def test_controle_echoue_bloque_la_publication():
    fiche = fiche_demo()
    fiche["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["valeur"] = (
        "La femelle pond de 700 à 4500 œufs en amas gélatineux"
    )
    trace = controles.tracer(fiche, DOCUMENT, URL_W)
    assert trace["resultat"]["statut"] == "echoue"
    publication.recalculer(fiche, COMMERCIAL)
    assert any("échoué" in e for e in validation.valider(fiche))


def test_texte_adapte_porte_les_obligations_cc_by_sa():
    fiche = fiche_demo()
    fiche["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["valeur"] = "pond de 700 à 4500 œufs en amas"
    controles.tracer(fiche, DOCUMENT, URL_W)
    publication.recalculer(fiche, COMMERCIAL)
    ob = fiche["familles"]["reproduction"]["champs"]["ponte"]["affirmations"][0]["reutilisation"]["obligations"]
    assert ob["partage_identique"] and ob["mention_modification"] and ob["perimetre"] == "contenu adapté uniquement"
    assert any("ponte" in c for c in fiche["reutilisation_fiche"]["partage_identique"])


def test_attribution_absente_de_l_export_detectee():
    fiche = fiche_demo()
    controles.tracer(fiche, DOCUMENT, URL_W)
    publication.recalculer(fiche, COMMERCIAL)
    fiche["reutilisation_fiche"]["attributions"] = []
    assert any("crédit absent" in e for e in validation.valider(fiche))


def test_migration_ancienne_fiche_reelle():
    ancienne = json.loads((Path(__file__).resolve().parent.parent / "docs/historique-0.x/exemples/grenouille-rousse.json").read_text())
    nouvelle = migration.migrer(ancienne, COMMERCIAL)
    assert ancienne != nouvelle and nouvelle["version_format"]
    for f in nouvelle["familles"].values():
        for c in f["champs"].values():
            assert c["valeur_synthese"] == publication.synthese(c["valeurs"])
    assert all(p.get("statut") != "retenue" for p in nouvelle["photos"]), "contrôle visuel non détaillé : jamais présenté comme fait"


@pytest.mark.parametrize("graine", range(5))
def test_resultat_independant_de_l_ordre_des_sources(graine):
    base = [
        {"valeur": "9 cm", "source": "A", "origine": "Étude A 2001", "url": "https://doi.org/10.1/a", "nature_source": "primaire"},
        {"valeur": "90 mm", "source": "B", "origine": "Étude B 2005", "url": "https://doi.org/10.1/b", "nature_source": "synthese"},
        {
            "valeur": "4 cm",
            "source": "W",
            "origine": "Guide C 1999",
            "url": "https://fr.wikipedia.org/wiki/X",
            "nature_source": "secondaire",
            "reference_citee": True,
        },
        {"valeur": "Forme trapue", "source": "D", "origine": "Étude D 2010", "url": "https://doi.org/10.1/d", "nature_source": "primaire"},
    ]
    reference = decider_champ({"affirmations": base}, COMMERCIAL)
    melange = base[:]
    random.Random(graine).shuffle(melange)
    r = decider_champ({"affirmations": melange}, COMMERCIAL)
    assert r["etat"] == reference["etat"]
    assert {json.dumps(v.get("valeur")) for v in r["valeurs"]} == {json.dumps(v.get("valeur")) for v in reference["valeurs"]}


@pytest.mark.parametrize(
    "texte,code,version",
    [
        ("CC BY-SA 4.0", "cc-by-sa", "4.0"),
        ("cc-by-nc", "cc-by-nc", None),
        ("http://creativecommons.org/licenses/by/3.0/us", "cc-by", "3.0"),
        ("CC0", "cc0", None),
        ("Public domain", "pd", None),
        ("Licence Ouverte 2.0", "lo", "2.0"),
        ("GFDL", "gfdl", None),
        ("", "inconnue", None),
        ("n'importe quoi", "inconnue", None),
    ],
)
def test_lecture_des_licences(texte, code, version):
    lic = licences.lire(texte)
    assert (lic.code, lic.version) == (code, version)


def test_licence_par_jeu_pas_par_domaine():
    from efr import reutilisation

    a = {"valeur": "x", "source": "ChecklistBank", "url": "https://api.checklistbank.org/dataset/9999/taxon/1", "origine": "autre jeu"}
    assert reutilisation.decider(a, COMMERCIAL)["decision"] == "indetermine"
    a["url"] = "https://api.checklistbank.org/dataset/3LR/taxon/1"
    assert reutilisation.decider(a, COMMERCIAL)["ressource"] == "catalogue_of_life"
    for url in (
        "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
        "https://assets.patrinat.fr/files/referentiel/BDC.zip",
        "https://assets.patrinat.fr/files/referentiel/SENSIBILITE.zip",
    ):
        assert len({reutilisation.decider({**a, "url": url}, COMMERCIAL)["ressource"] for _ in [0]}) == 1
    ids = [
        reutilisation.decider({**a, "url": u}, COMMERCIAL)["ressource"]
        for u in (
            "https://assets.patrinat.fr/files/referentiel/TAXREF_v18_2025.zip",
            "https://assets.patrinat.fr/files/referentiel/BDC.zip",
            "https://assets.patrinat.fr/files/referentiel/SENSIBILITE.zip",
            "https://assets.patrinat.fr/files/autre.zip",
        )
    ]
    assert ids == ["taxref", "patrinat_bdc", "patrinat_sensibilite", None]


def test_bhl_droits_par_ouvrage():
    from efr import reutilisation

    base = {"valeur": "texte", "source": "BHL", "origine": "Ouvrage", "reutilisation": {"type_contenu": "texte_adapte"}}
    pd = {
        **base,
        "url": "https://www.biodiversitylibrary.org/item/1",
        "reutilisation": {**base["reutilisation"], "licence": "Public domain"},
    }
    nc = {
        **base,
        "url": "https://www.biodiversitylibrary.org/item/2",
        "reutilisation": {**base["reutilisation"], "licence": "CC BY-NC-SA 4.0"},
    }
    assert reutilisation.decider(pd, COMMERCIAL)["contenu_repris"] and not reutilisation.decider(nc, COMMERCIAL)["contenu_repris"]


def test_aucune_decision_n_attend_un_humain():
    sources = "".join(
        p.read_text() for p in (Path(__file__).resolve().parent.parent / "outils/efr").glob("*.py") if p.name != "migration.py"
    )
    for mot in ("validation_humaine", "en_attente_validation", "revue_manuelle", '"proposee"'):
        assert mot not in sources


def test_attributions_recalculees_apres_filtrage_des_contenus_refuses():
    """Non-régression : un contenu refusé placé avant un contenu repris décalait les chemins d'attribution."""
    fiche = fiche_demo()
    champ = fiche["familles"]["reproduction"]["champs"]["ponte"]
    champ["affirmations"].insert(0, {"valeur": "x", "source": "AmphibiaWeb", "url": "https://amphibiaweb.org/species/1", "origine": "AW"})
    champ["affirmations"][1]["reutilisation"] = {"type_contenu": "texte_adapte"}
    controles.tracer(fiche, DOCUMENT, URL_W)
    public = publication.export_public(fiche, COMMERCIAL)
    assert publication.verifier_export_public(public) == []
    assert public["reutilisation_fiche"]["references_sans_reprise"]


@pytest.mark.parametrize(
    ("diffusion", "lien_publie"),
    [({}, False), ({"espece_sensible": True}, False), ({"espece_sensible": False}, True)],
)
def test_lien_d_observation_retire_sauf_espece_declaree_non_sensible(diffusion, lien_publie):
    """Une observation iNaturalist peut révéler un lieu : lien et numéro retirés par défaut."""
    photo = {
        "url_page": "https://www.inaturalist.org/photos/123",
        "verification": "observation iNaturalist 456 « qualité recherche » : indice, pas une garantie",
        "fichier_local": "/tmp/x.jpg",
    }
    usages = [{"jeu_origine": "https://www.inaturalist.org/photos/123", "operation": "image"}]
    sortie = publication._nettoyer_photos({"photos": [photo], "diffusion": diffusion, "execution": {"usages": usages}})
    texte = json.dumps(sortie)
    assert ("inaturalist.org/photos/123" in texte) is lien_publie
    assert ("456" in texte) is lien_publie
    assert "fichier_local" not in texte


def test_verification_de_l_export_detecte_une_observation_restante():
    public = {"photos": [], "execution": {"usages": [{"jeu_origine": "https://www.inaturalist.org/photos/9"}]}}
    assert any("iNaturalist" in e for e in publication.verifier_export_public(public))
    public["diffusion"] = {"espece_sensible": False}
    assert not any("iNaturalist" in e for e in publication.verifier_export_public(public))
