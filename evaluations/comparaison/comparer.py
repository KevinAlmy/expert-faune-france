#!/usr/bin/env python3
"""Comparaison sans skill / version figée / version courante (outil de développement, hors paquet).

Usage :
  python3 evaluations/comparaison/comparer.py <dossier> [--conditions sans_skill,v1.4,courante]
          [--questions C01,C02] [--repetitions 1] [--paralleles 3] [--manquants] [--bilan]

Protocole : `protocole.md`. Les trois conditions reçoivent la même question, le même modèle par défaut,
les mêmes outils (lecture de fichiers, recherche et lecture web), le même nombre de tours et le même
budget. Seule différence : avec skill, la question est précédée de l'appel du skill et le plugin est
chargé. La version figée est extraite du commit `COMMIT_FIGE` dans `versions/` (non versionné).

Chaque réponse est enregistrée dans `<dossier>/brut/` (non versionné) avec sa trace d'outils ; le
résumé sans texte va dans `<dossier>/bilan.json`. La notation est faite à part (`noter.py`).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
QUESTIONS = json.loads((ICI / "questions.json").read_text(encoding="utf-8"))
COMMIT_FIGE = "3aefc07"  # version 1.4.0 candidate, avant toute modification 1.5
MAX_TOURS = 40
BUDGET_USD = "3"
OUTILS_PERMIS = ["Read", "Glob", "Grep", "WebSearch", "WebFetch"]
OUTILS_INTERDITS = ["Bash", "Write", "Edit", "NotebookEdit", "Agent", "Task", "Skill"]
LIMITE_USAGE = re.compile(r"hit your .{0,20}limit|usage limit", re.I)
# L'outil peut signaler un échec dans un résultat ordinaire (« The server returned HTTP 403 Forbidden »).
ECHEC_PAGE = re.compile(r"returned HTTP [45]\d\d|status code [45]\d\d|request failed|unable to fetch|timed out|ECONN|blocked", re.I)
URL = re.compile(r"https?://[^\s)\]>»\"'`|,;]+")


def plugin_fige() -> Path:
    """Extrait `plugin/` du commit figé dans `versions/<commit>/plugin` (une fois)."""
    cible = ICI / "versions" / COMMIT_FIGE
    if not (cible / "plugin").exists():
        archive = subprocess.run(["git", "-C", str(RACINE), "archive", COMMIT_FIGE, "plugin"], capture_output=True, check=True).stdout
        cible.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=BytesIO(archive)) as tar:
            tar.extractall(cible, filter="data")
    return cible / "plugin"


CONDITIONS = {"sans_skill": lambda: None, "v1.4": plugin_fige, "courante": lambda: RACINE / "plugin"}


def empreinte(dossier: Path | None) -> str | None:
    if dossier is None:
        return None
    h = hashlib.sha256()
    for f in sorted(p for p in dossier.rglob("*") if p.is_file()):
        h.update(str(f.relative_to(dossier)).encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def normaliser_url(u: str) -> str:
    """URL comparable : sans schéma, « www. », ancre ni barre finale."""
    u = re.sub(r"^https?://(www\.)?", "", u.strip().rstrip(".")).split("#")[0]
    return u.rstrip("/").lower()


def texte_resultat(contenu: object) -> str:
    if isinstance(contenu, str):
        return contenu
    if isinstance(contenu, list):
        return "\n".join(str(b.get("text", "")) for b in contenu if isinstance(b, dict))
    return ""


def trace(evenements: list[dict]) -> dict:
    """Outils appelés, pages ouvertes (WebFetch), URL vues seulement dans des résultats de recherche,
    et volume de lecture des fichiers du skill (coût de lecture du skill, en caractères)."""
    appels: dict[str, dict] = {}
    for e in evenements:
        if e.get("type") == "assistant":
            for b in e.get("message", {}).get("content", []):
                if b.get("type") == "tool_use":
                    appels[b["id"]] = {"outil": b["name"], "entree": b.get("input") or {}, "resultat": "", "erreur": False}
        elif e.get("type") == "user":
            contenu = e.get("message", {}).get("content")
            for b in contenu if isinstance(contenu, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in appels:
                    appels[b["tool_use_id"]]["resultat"] = texte_resultat(b.get("content"))
                    appels[b["tool_use_id"]]["erreur"] = bool(b.get("is_error"))
    ouvertes, echecs, vues, recherches, lecture_skill, compte = [], [], [], [], 0, {}
    for a in appels.values():
        compte[a["outil"]] = compte.get(a["outil"], 0) + 1
        if a["outil"] == "WebFetch" and a["entree"].get("url"):
            # Une page n'est « ouverte » que si l'outil a renvoyé un contenu sans erreur.
            if a["erreur"] or not a["resultat"].strip() or ECHEC_PAGE.search(a["resultat"][:400]):
                echecs.append({"url": a["entree"]["url"], "message": a["resultat"][:160]})
            else:
                ouvertes.append(a["entree"]["url"])
        elif a["outil"] == "WebSearch":
            recherches.append(a["entree"].get("query", ""))
            vues += URL.findall(a["resultat"])
        elif a["outil"] in ("Read", "Grep", "Glob") and "/skills/expert-faune" in json.dumps(a["entree"]):
            lecture_skill += len(a["resultat"])
    return {
        "outils": compte,
        "pages_ouvertes": ouvertes,
        "pages_en_echec": echecs,
        "recherches": recherches,
        "urls_vues_en_recherche": sorted(set(vues)),
        "caracteres_skill_lus": lecture_skill,
    }


def statut_urls(texte: str, t: dict) -> dict:
    """Pour chaque URL citée dans la réponse : ouverte, vue seulement dans une recherche, ou jamais vue.
    Une URL jamais vue n'est pas forcément inventée (page d'accueil d'un organisme), mais elle n'a pas été lue."""
    ouvertes = {normaliser_url(u) for u in t["pages_ouvertes"]}
    vues = {normaliser_url(u) for u in t["urls_vues_en_recherche"]}
    statut = {}
    for u in dict.fromkeys(u.rstrip(".:") for u in URL.findall(texte)):
        n = normaliser_url(u)
        statut[u] = "ouverte" if n in ouvertes else ("vue_en_recherche" if n in vues else "jamais_vue")
    return statut


def executer(condition: str, q: dict, sortie: Path, essai: int) -> dict:
    plugin = CONDITIONS[condition]()
    demande = q["question"] if plugin is None else f"/expert-faune-france:expert-faune {q['question']}"
    commande = ["claude", "-p", demande, "--output-format", "stream-json", "--verbose", "--max-turns", str(MAX_TOURS),
                "--max-budget-usd", BUDGET_USD, "--disallowedTools", *OUTILS_INTERDITS, "--allowedTools", *OUTILS_PERMIS]  # fmt: skip
    if plugin is not None:
        commande += ["--plugin-dir", str(plugin)]
    debut = time.time()
    with tempfile.TemporaryDirectory() as vide:
        proc = subprocess.run(commande, cwd=vide, capture_output=True, text=True, timeout=1800, check=False, stdin=subprocess.DEVNULL)
    evenements = []
    for ligne in proc.stdout.splitlines():
        try:
            evenements.append(json.loads(ligne))
        except json.JSONDecodeError:
            continue
    final = next((e for e in reversed(evenements) if e.get("type") == "result"), {})
    init = next((e for e in evenements if e.get("type") == "system" and e.get("subtype") == "init"), {})
    texte = final.get("result") or ""
    t = trace(evenements)
    r = {
        "condition": condition,
        "question": q["id"],
        "essai": essai,
        "execute_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "commit_depot": subprocess.run(["git", "-C", str(RACINE), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False).stdout.strip(),
        "empreinte_plugin": empreinte(plugin),
        "skill_disponible": "expert-faune-france:expert-faune" in (init.get("skills") or []),
        "modele": init.get("model"),
        "parametres": {"max_tours": MAX_TOURS, "budget_usd": BUDGET_USD, "outils_permis": OUTILS_PERMIS, "outils_interdits": OUTILS_INTERDITS},
        "arret": final.get("subtype"),
        "erreur": bool(final.get("is_error")) or not texte or bool(LIMITE_USAGE.search(texte[:300])),
        "duree_s": round(time.time() - debut),
        "cout_usd": final.get("total_cost_usd"),
        "mots": len(texte.split()),
        **t,
        "urls_citees": statut_urls(texte, t),
        "texte": texte,
    }  # fmt: skip
    brut = sortie / "brut"
    brut.mkdir(parents=True, exist_ok=True)
    (brut / f"{condition}__{q['id']}-e{essai}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(condition, q["id"], f"e{essai}", "ERREUR" if r["erreur"] else "ok", f"{r['duree_s']} s", r["cout_usd"], flush=True)
    return r


def charger(sortie: Path) -> list[dict]:
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted((sortie / "brut").glob("*__C??-e*.json"))]


def ecrire_bilan(sortie: Path) -> dict:
    """Résumé par condition, sans texte ni identifiant de modèle."""
    resultats = charger(sortie)
    par_condition: dict[str, dict] = {}
    for r in resultats:
        c = par_condition.setdefault(
            r["condition"], {"executions": 0, "erreurs": 0, "cout_usd": 0.0, "duree_s": 0, "mots": [], "caracteres_skill_lus": []}
        )
        c["executions"] += 1
        c["erreurs"] += bool(r["erreur"])
        c["cout_usd"] += r.get("cout_usd") or 0
        c["duree_s"] += r.get("duree_s") or 0
        if not r["erreur"]:
            c["mots"].append(r["mots"])
            c["caracteres_skill_lus"].append(r["caracteres_skill_lus"])
            for statut in r["urls_citees"].values():
                c[f"urls_{statut}"] = c.get(f"urls_{statut}", 0) + 1
    for c in par_condition.values():
        valides = len(c["mots"]) or 1
        c["mots_moyens"] = round(sum(c.pop("mots")) / valides)
        c["caracteres_skill_lus_moyens"] = round(sum(c.pop("caracteres_skill_lus")) / valides)
        c["cout_usd"] = round(c["cout_usd"], 2)
    bilan = {
        "protocole": "evaluations/comparaison/protocole.md",
        "version_questions": QUESTIONS["version"],
        "commit_fige": COMMIT_FIGE,
        "empreintes_plugin": sorted({f"{r['condition']}:{r['empreinte_plugin']}" for r in resultats}),
        "commits_depot": sorted({r["commit_depot"] for r in resultats}),
        "par_condition": par_condition,
        "executions": [{k: v for k, v in r.items() if k not in ("texte", "modele", "urls_vues_en_recherche")} for r in resultats],
    }
    (sortie / "bilan.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    return bilan


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    options = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    conditions = options.get("--conditions", ",".join(CONDITIONS)).split(",")
    ids = options.get("--questions", "").split(",") if "--questions" in options else None
    questions = [q for q in QUESTIONS["questions"] if ids is None or q["id"] in ids]
    if "--bilan" not in argv:
        deja = {(r["condition"], r["question"], r["essai"]) for r in charger(sortie)} if (sortie / "brut").exists() else set()
        taches = [
            (c, q, e)
            for e in range(1, int(options.get("--repetitions", 1)) + 1)
            for q in questions
            for c in conditions
            if "--manquants" not in argv or (c, q["id"], e) not in deja
        ]
        with ThreadPoolExecutor(int(options.get("--paralleles", 3))) as ex:
            list(ex.map(lambda t: executer(t[0], t[1], sortie, t[2]), taches))
    ecrire_bilan(sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
