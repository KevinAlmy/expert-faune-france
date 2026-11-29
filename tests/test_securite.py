"""Sécurité : réseau simulé (erreurs classées, redirections, tailles), fichiers, archives, concurrence."""

import io
import json
import threading
import urllib.error
import zipfile
from email.message import Message

import pytest

from efr import fichiers, journal, reseau
from efr.erreurs import Absence, ErreurFichier, Interdit, Limitation, Panne, Refus


class FausseReponse(io.BytesIO):
    def __init__(self, contenu: bytes, type_contenu: str = "application/json", statut: int = 200):
        super().__init__(contenu)
        self.status = statut
        self.headers = Message()
        self.headers["Content-Type"] = type_contenu
        self.headers["Content-Length"] = str(len(contenu))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def erreur_http(url, code, entetes=None):
    m = Message()
    for k, v in (entetes or {}).items():
        m[k] = v
    return urllib.error.HTTPError(url, code, "x", m, None)


@pytest.fixture(autouse=True)
def sans_attente(monkeypatch):
    monkeypatch.setattr(reseau, "INTERVALLE_MIN", 0)
    monkeypatch.setattr(reseau.time, "sleep", lambda s: None)
    monkeypatch.setattr(reseau, "_adresse_publique", lambda h: True)


def simuler(monkeypatch, reponses):
    appels = []

    def ouvrir(requete, timeout=None):
        appels.append(requete.full_url)
        r = reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    monkeypatch.setattr(reseau._ouvreur, "open", ouvrir)
    return appels


@pytest.mark.parametrize("code,classe", [(403, Refus), (401, Refus), (404, Absence), (410, Absence), (500, Panne), (502, Panne)])
def test_erreurs_classees(monkeypatch, code, classe):
    simuler(monkeypatch, [erreur_http("https://a.example/x", code)])
    with pytest.raises(classe):
        reseau.obtenir("https://a.example/x")


def test_limitation_et_retry_after(monkeypatch):
    appels = simuler(monkeypatch, [erreur_http("https://a.example/x", 429, {"Retry-After": "2"}), FausseReponse(b"{}")])
    assert reseau.obtenir("https://a.example/x").contenu == b"{}" and len(appels) == 2
    simuler(monkeypatch, [erreur_http("https://a.example/x", 429, {"Retry-After": "3600"})])
    with pytest.raises(Limitation) as e:
        reseau.obtenir("https://a.example/x")
    assert e.value.retry_after == 3600


def test_panne_de_connexion(monkeypatch):
    simuler(monkeypatch, [urllib.error.URLError("timeout")])
    with pytest.raises(Panne):
        reseau.obtenir("https://a.example/x")


def test_redirection_vers_destination_interne_refusee(monkeypatch):
    simuler(monkeypatch, [erreur_http("https://a.example/x", 302, {"Location": "https://127.0.0.1/admin"})])
    with pytest.raises(Interdit):
        reseau.obtenir("https://a.example/x")
    simuler(monkeypatch, [erreur_http("https://a.example/x", 302, {"Location": "http://a.example/y"})])
    with pytest.raises(Interdit):
        reseau.obtenir("https://a.example/x")


def test_redirection_valide_suivie(monkeypatch):
    appels = simuler(monkeypatch, [erreur_http("https://a.example/x", 301, {"Location": "/y"}), FausseReponse(b"ok", "text/plain")])
    assert reseau.obtenir("https://a.example/x").url == "https://a.example/y" and appels[-1] == "https://a.example/y"


def test_taille_et_type_bornes(monkeypatch):
    simuler(monkeypatch, [FausseReponse(b"x" * 100, "text/plain")])
    with pytest.raises(Interdit):
        reseau.obtenir("https://a.example/x", taille_max=10)
    simuler(monkeypatch, [FausseReponse(b"<html>", "text/html")])
    with pytest.raises(Interdit):
        reseau.obtenir("https://a.example/x", types=("image/",))


def test_ecriture_atomique_refuse_lien_et_entree(tmp_path):
    cible = tmp_path / "cible.json"
    lien = tmp_path / "lien.json"
    cible.write_text("original")
    lien.symlink_to(cible)
    with pytest.raises(ErreurFichier):
        fichiers.ecrire_atomique(lien, "x")
    with pytest.raises(ErreurFichier):
        fichiers.ecrire_atomique(cible, "x", interdits=(cible,))
    assert cible.read_text() == "original"
    fichiers.ecrire_atomique(tmp_path / "neuf.json", "ok")
    assert not [p for p in tmp_path.iterdir() if p.name.startswith(".")]


@pytest.mark.parametrize("nom", ["../evasion.txt", "/absolu.txt", "a/../../evasion.txt"])
def test_archive_traversee_refusee(tmp_path, nom):
    archive = tmp_path / "a.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr(nom, "x")
    with pytest.raises(ErreurFichier):
        fichiers.extraire_zip(archive, tmp_path / "dest")
    assert not (tmp_path / "evasion.txt").exists()


def test_archive_extraction_selective(tmp_path):
    archive = tmp_path / "a.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("dossier/TAXREFv18.txt", "données")
        z.writestr("autre.bin", "x")
    extraits = fichiers.extraire_zip(archive, tmp_path / "dest", {"TAXREFv18.txt"})
    assert [p.name for p in extraits] == ["TAXREFv18.txt"]


def test_dossier_execution_supprime(tmp_path):
    with fichiers.dossier_execution() as d:
        (d / "tmp.txt").write_text("x")
        chemin = d
    assert not chemin.exists()


def test_journal_ecritures_concurrentes(tmp_path):
    j = tmp_path / "usages.jsonl"
    fiches = [
        {
            "id": f"EFF-{i}",
            "familles": {
                "f": {
                    "champs": {
                        "c": {
                            "affirmations": [
                                {
                                    "valeur": "x",
                                    "source": "W",
                                    "url": "https://fr.wikipedia.org/wiki/X",
                                    "origine": "A",
                                    "reutilisation": {
                                        "contenu_repris": True,
                                        "jeu_origine": "wikipedia:fr",
                                        "ressource": "wikipedia",
                                        "type_contenu": "fait",
                                    },
                                }
                            ]
                        }
                    }
                }
            },
        }
        for i in range(20)
    ]
    threads = [threading.Thread(target=journal.ajouter, args=(j, f)) for f in fiches]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    lignes = [json.loads(x) for x in j.read_text().splitlines()]
    assert len(lignes) == 20 and journal.cumul(j)["wikipedia:fr"]["fiches"] == 20
    assert journal.ajouter(j, fiches[0]) == 0, "reprise après interruption : pas de doublon"


def test_journal_alertes_sans_autorisation():
    alertes = journal.alertes(
        {"site:x": {"fiches": 12, "elements": 30, "operations": []}}, {"usage_commercial": True, "seuil_alerte_prelevements": 10}
    )
    assert alertes and "pas un seuil légal" in alertes[0]
