"""Un test par défaut confirmé lors de l'état des lieux (docs/historique-0.x/revision/reproduction-avant.json).

Chaque test échouait avec le code précédent (reproduction enregistrée) et passe désormais.
"""

import builtins
import json
from pathlib import Path

import pytest

from efr import admission, controles, diffusion, licences, migration, photos, profils, publication, registre, reutilisation, schemas
from efr.erreurs import ErreurDependance
from efr.preuves import decider_champ

COMMERCIAL = {"usage_commercial": True}
RACINE = Path(__file__).resolve().parent.parent


def pub(valeur, origine, **k):
    slug = "".join(c for c in origine.lower() if c.isalnum())[:20]
    return {
        "valeur": valeur,
        "source": origine,
        "origine": origine,
        "url": f"https://doi.org/10.9999/{slug}",
        "nature_source": "primaire",
        **k,
    }


def wiki(valeur, origine, **k):
    return {
        "valeur": valeur,
        "source": "Wikipédia",
        "url": "https://fr.wikipedia.org/wiki/X",
        "origine": origine,
        "nature_source": "secondaire",
        "reference_citee": True,
        **k,
    }


def test_D1_une_source_contraire_ne_corrobore_pas():
    r = decider_champ({"affirmations": [pub("12 à 15 ans", "Étude A 2010"), wiki("6 à 8 ans", "Guide B 2005")]}, COMMERCIAL)
    assert r["etat"] == "documente" and r["origines_independantes"] == 1
    assert r["divergences"][0]["valeur_ecartee"] == "6 à 8 ans"


def test_D2_deux_formulations_d_une_meme_etude_font_une_origine():
    r = decider_champ(
        {"affirmations": [wiki("3 ans", "Laugen et al. 2003"), wiki("3 ans", "Laugen A. T., Laurila A. (2003). J. Evol. Biol. 16")]},
        COMMERCIAL,
    )
    assert r["etat"] == "documente" and r["origines_independantes"] == 1


def test_D2b_meme_doi_par_deux_portails():
    a = pub("9 cm", "Article", doi="10.1000/abc")
    b = {**pub("9 cm", "Autre portail"), "doi": "10.1000/ABC"}
    assert decider_champ({"affirmations": [a, b]}, COMMERCIAL)["origines_independantes"] == 1


def test_D3_reference_non_renseignee_ne_prouve_pas_l_independance():
    a = wiki("x", "Ouvrage A")
    a.pop("reference_citee")
    b = {**wiki("x", "Ouvrage B"), "url": "https://en.wikipedia.org/wiki/X"}
    b.pop("reference_citee")
    assert decider_champ({"affirmations": [a, b]}, COMMERCIAL)["etat"] == "incertain"


def test_D4_plus_competente_sans_justification_ignoree():
    r = decider_champ({"affirmations": [wiki("5 cm", "Guide A 2000", plus_competente=True), pub("9 cm", "Étude B 2010")]}, COMMERCIAL)
    assert r["valeurs"][0]["valeur"] == "9 cm"
    r = decider_champ(
        {
            "affirmations": [
                pub("5 cm", "Étude A 2001", plus_competente=True, justification_competence="mesures sur 300 individus en France"),
                pub("9 cm", "Étude B 2010"),
            ]
        },
        COMMERCIAL,
    )
    assert r["valeurs"][0]["valeur"] == "5 cm"


def test_D5_preuve_partielle_seule_la_partie_soutenue():
    r = decider_champ({"affirmations": [pub("40 à 65 œufs, en juin", "Étude A 2001", verification_originale="partielle")]}, COMMERCIAL)
    assert r["etat"] == "incertain"
    r = decider_champ(
        {
            "affirmations": [
                pub("40 à 65 œufs, en juin", "Étude A 2001", verification_originale="partielle", valeur_soutenue="40 à 65 œufs")
            ]
        },
        COMMERCIAL,
    )
    assert r["valeurs"][0]["valeur"] == "40 à 65 œufs" and r["valeurs"][0]["partielle"] and r["etat"] == "incertain"


def test_D6_source_indisponible_n_ignore_pas_les_nouvelles_preuves():
    r = decider_champ(
        {"source_indisponible": True, "valeur_precedente": {"valeur": "10 à 12 cm"}, "affirmations": [pub("20 à 25 cm", "Étude B 2022")]},
        COMMERCIAL,
    )
    valeurs = [v.get("valeur") for v in r["valeurs"]] + [x["valeur"] for v in r["valeurs"] for x in v.get("valeurs_en_conflit", [])]
    assert "20 à 25 cm" in valeurs


def test_D7_formulations_textuelles_pas_une_contradiction():
    r = decider_champ(
        {"affirmations": [pub("Forêts de feuillus et haies", "A 2001"), pub("Haies et bois de feuillus", "B 2002")]}, COMMERCIAL
    )
    assert r["etat"] == "documente" and r["valeurs"][0]["formulations"]


def test_D8_unites_normalisees():
    r = decider_champ({"affirmations": [pub("90", "Étude A 2001", unite="mm"), pub("9 cm", "Étude B 2002")]}, COMMERCIAL)
    assert r["etat"] == "corrobore"


def test_contextes_equivalents_normalises():
    r = decider_champ(
        {
            "affirmations": [
                pub("9 cm", "Étude A 2001", territoire="France métropolitaine"),
                pub("90 mm", "Étude B 2002", territoire="france"),
            ]
        },
        COMMERCIAL,
    )
    assert r["etat"] == "corrobore" and len(r["valeurs"]) == 1


@pytest.mark.parametrize("url", ["https://blog.example/x", None])
def test_D9_source_inconnue_jamais_autorisee(url):
    a = {"valeur": "x", "source": "Blog", "url": url, "origine": "Blog"}
    assert reutilisation.decider(a, COMMERCIAL)["decision"] == "indetermine"


def test_D10_mot_cle_ne_fait_pas_une_publication():
    a = {
        "valeur": "x",
        "source": "Revue de jardinage, article",
        "url": "https://jardin.example/revue/bulletin",
        "origine": "Revue",
        "nature_source": "synthese",
    }
    assert registre.resoudre(a).ressource is None


@pytest.mark.parametrize(
    "url",
    [
        "https://wikipedia.org.evil.example/wiki/X",
        "https://evilwikipedia.org/wiki/X",
        "https://user@fr.wikipedia.org.evil.example/wiki/X",
        "ftp://fr.wikipedia.org/wiki/X",
    ],
)
def test_D11_domaine_usurpe(url):
    assert registre.resoudre({"url": url}).ressource is None


def test_D12_portee_absente_indeterminee():
    a = wiki("x", "W")
    a["reutilisation"] = {"type_contenu": "son"}
    assert reutilisation.decider(a, COMMERCIAL)["decision"] == "indetermine"


def test_D13_identifiant_explicite_incoherent():
    a = {
        "valeur": "x",
        "source": "AmphibiaWeb",
        "url": "https://amphibiaweb.org/species/1",
        "origine": "AW",
        "reutilisation": {"ressource": "wikidata"},
    }
    d = reutilisation.decider(a, COMMERCIAL)
    assert d["decision"] == "indetermine" and "incohérent" in d["motif"]


def test_D14_aucune_autorisation_sous_un_seuil():
    a = {"valeur": "x", "source": "AmphibiaWeb", "url": "https://amphibiaweb.org/species/1", "origine": "AW"}
    profil = profils.valider({"usage_commercial": False, "seuil_alerte_prelevements": 1000})
    assert reutilisation.decider(a, profil)["contenu_repris"] is False


def _fiche_nc():
    return {
        "id": "EFF-1",
        "familles": {
            "f": {
                "champs": {
                    "c": {
                        "etat": "documente",
                        "valeur_synthese": ["valeur NC"],
                        "affirmations": [
                            {
                                "valeur": "valeur NC",
                                "source": "GBIF",
                                "url": "https://api.gbif.org/v1/occurrence/1",
                                "origine": "J",
                                "reutilisation": {"licence": "CC BY-NC 4.0", "type_contenu": "donnee"},
                            }
                        ],
                    }
                }
            }
        },
        "execution": {},
    }


def test_D15_contenu_refuse_absent_de_l_export_public():
    public = publication.export_public(_fiche_nc(), COMMERCIAL)
    texte = json.dumps(public, ensure_ascii=False)
    assert "valeur NC" not in texte.replace('"references_sans_reprise"', "")
    assert public["familles"]["f"]["champs"]["c"]["references_sans_reprise"][0]["motif"]


def test_D16_synthese_reconstruite_apres_migration():
    doc = migration.migrer(_fiche_nc(), COMMERCIAL)
    champ = doc["familles"]["f"]["champs"]["c"]
    assert champ["etat"] == "non_renseigne" and champ["valeur_synthese"] == []


@pytest.mark.parametrize("grains", [["precise", "departement"], ["departement", "precise"], ["maille_1km"], []])
def test_D17_grain_incertain_toujours_masque(grains):
    assert diffusion.decider_localisation({"grains_autorises": grains, "regle_incertaine": True})["grain"] == "masquee"


@pytest.mark.parametrize(
    "ordre", [["precise", "commune", "maille_10km"], ["maille_10km", "precise", "commune"], ["commune", "maille_10km", "precise"]]
)
def test_grain_le_plus_protecteur_quel_que_soit_l_ordre(ordre):
    assert diffusion.decider_localisation({"grains_autorises": ordre})["grain"] == "maille_10km"


def test_D18_jsonschema_absent_est_une_erreur(monkeypatch):
    vrai = builtins.__import__

    def faux(nom, *a, **k):
        if nom.startswith(("jsonschema", "referencing")):
            raise ImportError(nom)
        return vrai(nom, *a, **k)

    monkeypatch.setattr(builtins, "__import__", faux)
    with pytest.raises(ErreurDependance):
        schemas.erreurs({}, "fiche.schema.json")


def test_D19_admission_alternative_malgre_taxref():
    r = admission.decider_admission(
        {
            "identite": {"preuves": [{"type": "taxref"}]},
            "presence": {
                "taxref": {"decision": "sans_statut", "code": "", "version": "18"},
                "preuves": [{"type": "atlas", "origine": "Atlas régional 2024"}],
            },
        }
    )
    assert r["decision"] == "creer_fiche" and r["voie"] == "hors_taxref" and r["desaccord_referentiels"]["code"] == ""
    r = admission.decider_admission(
        {"identite": {"preuves": [{"type": "taxref"}]}, "presence": {"taxref": {"decision": "sans_statut", "code": "", "version": "18"}}}
    )
    assert r["decision"] == "candidature"


def test_D19b_code_p_ne_deduit_pas_l_indigenat():
    codes = json.loads((RACINE / "outils/config/taxref-v18.json").read_text())["codes"]
    assert "origine" not in codes["P"]


def test_D20_controle_sur_zero_affirmation_pas_une_preuve():
    fiche = {"familles": {"f": {"champs": {"c": {"affirmations": [wiki("x", "A 2001", reutilisation={"contenu_repris": True})]}}}}}
    controles.tracer({"familles": {}}, "texte", "https://fr.wikipedia.org/wiki/X")
    fiche["execution"] = {"controles": [{**controles.tracer({"familles": {}}, "texte", "https://fr.wikipedia.org/wiki/X")}]}
    assert any("zéro affirmation" in e or "périmé" in e for e in controles.verifier_traces(fiche))


def test_D21_aucune_version_de_licence_inventee():
    lic = licences.lire("cc-by")
    assert lic.version is None and lic.url is None and lic.libelle == "CC BY"
    c = photos.fiche_candidate(
        {
            "source": "iNaturalist",
            "url_page": "u",
            "url_image": "i",
            "titre": "t",
            "auteur": "A",
            "licence": lic,
            "identite": "indice",
            "verification": "v",
        }
    )
    assert "4.0" not in c["credit"] and c["licence_url"] is None


def test_D22_aucune_validation_humaine_des_photos():
    texte = (RACINE / "skills/expert-faune/SKILL.md").read_text()
    assert "validation appartient" not in texte and 'statut: "proposee"' not in texte


def test_D23_nd_redimensionnement_non_presente_comme_interdit():
    sources = "".join(p.read_text() for p in (RACINE / "outils").rglob("*.py"))
    assert "recadrage et redimensionnement interdits" not in sources


def test_D24_migration_n_ecrase_pas_l_entree(tmp_path):
    from efr.cli import main

    entree = tmp_path / "f.json"
    entree.write_text(json.dumps(_fiche_nc()))
    avant = entree.read_bytes()
    assert main(["migrer", str(entree), "--sortie", str(entree)]) == 2
    assert main(["migrer", str(entree)]) == 2
    assert entree.read_bytes() == avant


def test_D25_dossier_de_sortie_jamais_reutilise(tmp_path):
    from efr import fichiers

    a = fichiers.nouveau_dossier_sortie(tmp_path, "x")
    (a / "garde.txt").write_text("ne pas effacer")
    b = fichiers.nouveau_dossier_sortie(tmp_path, "x")
    assert a != b and (a / "garde.txt").read_text() == "ne pas effacer"


def test_D26_telechargement_borne_et_https():
    from efr import reseau
    from efr.erreurs import Interdit

    for url in ("http://exemple.org/x", "https://127.0.0.1/x", "https://localhost/x", "https://10.0.0.1/x", "file:///etc/passwd"):
        with pytest.raises(Interdit):
            reseau.verifier_url(url)
    assert reseau.TAILLE_MAX > 0
