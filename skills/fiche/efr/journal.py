"""Journal des usages : quels jeux d'origine (et versions), quels éléments, quelles opérations.

Le skill ne garde rien entre deux exécutions, mais il n'efface pas pour autant les actes
d'extraction : chaque fiche porte ses usages (``execution.usages``), et l'outil de
l'utilisateur les ajoute à un journal durable (fichier JSON Lines en ajout seul, verrouillé)
qui permet de suivre les prélèvements cumulés par jeu. Les seuils du profil ne produisent que
des alertes de gestion ; ils n'autorisent jamais une reprise.
"""

from __future__ import annotations

import datetime as dt
import json
import os
from contextlib import contextmanager
from collections.abc import Iterator
from pathlib import Path

from .affirmations import parcourir
from .erreurs import ErreurFichier

OPERATIONS = {"fait": "reprise_de_fait", "texte_adapte": "adaptation_de_texte", "texte": "reprise_de_texte",
              "donnee": "extraction_de_donnees", "image": "reproduction_d_image", "image_modifiee": "adaptation_d_image",
              "son": "reproduction_de_son"}


def usages(fiche: dict) -> list[dict]:
    """Usages effectifs d'une fiche (contenus repris uniquement)."""
    resultat: dict[tuple, dict] = {}
    for chemin, a in parcourir(fiche.get("familles") or {}, "/familles"):
        reut = a.get("reutilisation") or {}
        if not reut.get("contenu_repris"):
            continue
        op = OPERATIONS.get(reut.get("type_contenu", "fait"), "reprise_de_fait")
        cle = (reut.get("jeu_origine"), reut.get("ressource"), op, a.get("date_ou_version"))
        u = resultat.setdefault(cle, {"jeu_origine": cle[0], "ressource": cle[1], "operation": op, "version": cle[3],
                                      "elements": []})
        u["elements"].append(chemin)
    for i, p in enumerate(fiche.get("photos") or []):
        cle = (p.get("url_page"), p.get("source"), "adaptation_d_image" if p.get("recadrage") else "reproduction_d_image", None)
        resultat.setdefault(cle, {"jeu_origine": p.get("url_page"), "ressource": p.get("source"), "operation": cle[2],
                                  "version": None, "elements": []})["elements"].append(f"/photos[{i}]")
    return list(resultat.values())


@contextmanager
def _verrou(chemin: Path) -> Iterator[None]:
    import fcntl

    with open(chemin.with_suffix(chemin.suffix + ".verrou"), "a") as v:
        fcntl.flock(v, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(v, fcntl.LOCK_UN)


def ajouter(journal: Path, fiche: dict) -> int:
    """Ajoute les usages d'une fiche au journal (ajout seul, verrouillé, idempotent par fiche et date)."""
    journal = Path(journal)
    if journal.is_symlink():
        raise ErreurFichier("journal refusé : lien symbolique")
    journal.parent.mkdir(parents=True, exist_ok=True)
    entrees = [{"fiche": fiche.get("id"), "date": dt.date.today().isoformat(), **u} for u in usages(fiche)]
    with _verrou(journal):
        deja = set()
        if journal.exists():
            for ligne in journal.read_text(encoding="utf-8").splitlines():
                if ligne.strip():
                    e = json.loads(ligne)
                    deja.add((e.get("fiche"), e.get("date"), e.get("jeu_origine"), e.get("operation")))
        nouvelles = [e for e in entrees if (e["fiche"], e["date"], e["jeu_origine"], e["operation"]) not in deja]
        with open(journal, "a", encoding="utf-8") as f:
            for e in nouvelles:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    return len(nouvelles)


def cumul(journal: Path) -> dict[str, dict]:
    """Par jeu d'origine : fiches distinctes, éléments et opérations."""
    resultat: dict[str, dict] = {}
    if not Path(journal).exists():
        return resultat
    for ligne in Path(journal).read_text(encoding="utf-8").splitlines():
        if not ligne.strip():
            continue
        e = json.loads(ligne)
        c = resultat.setdefault(e["jeu_origine"] or "?", {"fiches": set(), "elements": 0, "operations": set()})
        c["fiches"].add(e.get("fiche"))
        c["elements"] += len(e.get("elements", []))
        c["operations"].add(e.get("operation"))
    return {k: {"fiches": len(v["fiches"]), "elements": v["elements"], "operations": sorted(v["operations"])} for k, v in resultat.items()}


def alertes(cumuls: dict[str, dict], profil: dict) -> list[str]:
    """Alertes de gestion ; jamais une autorisation."""
    seuil = profil.get("seuil_alerte_prelevements")
    if seuil is None:
        return []
    return [f"{jeu} : {c['fiches']} fiches utilisent ce jeu (seuil d'alerte {seuil}) — indicateur de gestion, pas un seuil légal"
            for jeu, c in cumuls.items() if c["fiches"] > seuil]
