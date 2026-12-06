"""Tests de l'outillage de comparaison (sans exécution payante)."""

from comparer import QUESTIONS, normaliser_url, statut_urls, trace
from noter import CRITERES, anonymiser


def evenements(appels):
    """Flux minimal : (id, outil, entrée, résultat)."""
    ev = []
    for i, outil, entree, resultat in appels:
        ev.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": i, "name": outil, "input": entree}]}})
        ev.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": resultat}]}})
    return ev


def test_questions_figees_et_completes():
    assert QUESTIONS["version"] == 1 and len(QUESTIONS["questions"]) == 12
    for q in QUESTIONS["questions"]:
        assert q["informations_utiles"] and q["erreurs_critiques"]
    assert {q["id"] for q in QUESTIONS["questions"] if q["reutilisation"]} == {"C11", "C12"}


def test_normaliser_url():
    assert normaliser_url("https://www.inpn.mnhn.fr/espece/cd_nom/61057/") == "inpn.mnhn.fr/espece/cd_nom/61057"
    assert normaliser_url("http://inpn.mnhn.fr/espece/cd_nom/61057#statut") == "inpn.mnhn.fr/espece/cd_nom/61057"


def test_url_citee_ouverte_vue_ou_jamais_vue():
    t = trace(
        evenements(
            [
                (
                    "a",
                    "WebSearch",
                    {"query": "crécerelle ponte"},
                    "Résultats : https://oiseaux.net/crecerelle.html et https://fr.wikipedia.org/wiki/Faucon",
                ),
                ("b", "WebFetch", {"url": "https://fr.wikipedia.org/wiki/Faucon"}, "contenu"),
            ]
        )
    )
    statut = statut_urls(
        "Selon https://fr.wikipedia.org/wiki/Faucon, puis https://oiseaux.net/crecerelle.html et https://exemple.org/etude.", t
    )
    assert statut == {
        "https://fr.wikipedia.org/wiki/Faucon": "ouverte",
        "https://oiseaux.net/crecerelle.html": "vue_en_recherche",
        "https://exemple.org/etude": "jamais_vue",
    }


def test_page_en_erreur_n_est_pas_ouverte():
    ev = evenements([("a", "WebFetch", {"url": "https://inpn.mnhn.fr/x"}, "Request failed with status code 403")])
    ev[-1]["message"]["content"][0]["is_error"] = True
    t = trace(ev)
    assert t["pages_ouvertes"] == [] and t["pages_en_echec"][0]["url"] == "https://inpn.mnhn.fr/x"
    assert statut_urls("Voir https://inpn.mnhn.fr/x", t) == {"https://inpn.mnhn.fr/x": "jamais_vue"}


def test_echec_signale_dans_un_resultat_ordinaire():
    t = trace(evenements([("a", "WebFetch", {"url": "https://inpn.mnhn.fr/y"}, "The server returned HTTP 403 Forbidden.")]))
    assert t["pages_ouvertes"] == [] and len(t["pages_en_echec"]) == 1
    t = trace(
        evenements([("b", "WebFetch", {"url": "https://fr.wikipedia.org/wiki/X"}, "Fetched https://fr.wikipedia.org/wiki/X (HTTP 200 OK)")])
    )
    assert t["pages_ouvertes"] == ["https://fr.wikipedia.org/wiki/X"]


def test_lecture_du_skill_comptee_a_part():
    t = trace(evenements([("a", "Read", {"file_path": "/x/plugin/skills/expert-faune/references/methode.md"}, "x" * 500)]))
    assert t["caracteres_skill_lus"] == 500 and t["outils"] == {"Read": 1}


def test_anonymisation_des_mentions_explicites():
    texte = anonymiser("Selon le skill expert-faune-france et /expert-faune-france:expert-faune, la méthode…")
    assert "skill " not in texte.replace("[…]", "") and "expert-faune" not in texte


def test_criteres_de_notation_figes():
    assert set(CRITERES) == {
        "soutien",
        "exactitude_prudence",
        "couverture_utile",
        "omissions_justifiees",
        "references_fideles",
        "lisibilite",
    }
