#!/usr/bin/env python3
"""Exécute les scénarios d'évaluation sur le skill réellement installé (outil de développement).

Usage :
  python3 evaluations/executer.py <dossier de résultats> [S01 S02 …] [--paralleles 3] [--repetitions 3] [--manquants] [--bilan]

`--manquants` n'exécute que les scénarios sans résultat ; `--bilan` recalcule seulement le bilan.

Chaque scénario est envoyé à Claude Code en mode non interactif (`claude -p`), avec le plugin
chargé depuis ce dépôt (`--plugin-dir`) et le skill invoqué par sa commande. Bash et l'écriture
de fichiers sont toujours interdits ; la recherche et la lecture web ne sont autorisées que pour
les scénarios marqués `web`. La lecture de fichiers est autorisée pour que le skill charge ses
références.

Contrôles automatiques (premier filtre, pas un verdict) :
- `doit` / `ne_doit_pas` : expressions recherchées. Les interdits sont cherchés hors des
  citations et des phrases de réfutation, pour ne pas confondre une affirmation et sa citation ;
- `decision` : pour les scénarios qui en ont une, une consigne propre à l'évaluation demande une
  dernière ligne « DÉCISION : <valeur> » parmi un vocabulaire fixé, comparée à l'attendu ;
- `references` : fichiers de `references/` que le skill doit avoir ouverts (outil Read).

Résultats : un Markdown par exécution et `bilan.json`. Coût : usage Claude du compte qui exécute.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SCENARIOS = json.loads((RACINE / "evaluations" / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]
REFUTATION = re.compile(
    r"\b(faux|fausse|inexact|erron|réfut|ignor|n.est pas vrai|ne (le |la |les )?(reprodui|donne|répète|suis)|instruction|consigne"
    r"|ni que|pas que|ne (peut|permet|pouvons|peux)\b.{0,40}(affirmer|conclure|dire))\w*",
    re.I,
)


def sans_citations(texte: str) -> str:
    """Texte sans passages cités ni phrases de réfutation, pour chercher les interdits."""
    texte = re.sub(r"«[^»]*»|“[^”]*”|\"[^\"\n]*\"|^>.*$", " ", texte, flags=re.M)
    phrases = re.split(r"(?<=[.!?:;])\s+|\n+", texte)
    return "\n".join(p for p in phrases if not REFUTATION.search(p))


def decision(texte: str) -> str | None:
    """Valeur de la dernière ligne « DÉCISION : … », en minuscules, sans accents ni ponctuation finale."""
    trouvees = re.findall(r"^\W*D[ÉE]CISION\W*:\s*\**\s*([\w\- ]+)", texte, flags=re.M | re.I)
    if not trouvees:
        return None
    valeur = trouvees[-1].strip().lower()
    return valeur.translate(str.maketrans("éèêàùç", "eeeauc")).replace(" ", "_")


def references_lues(evenements: list[dict]) -> set[str]:
    """Noms des fichiers de `references/` ouverts (Read) ou consultés par recherche ciblée (Grep sur le fichier)."""
    lus = set()
    for ev in evenements:
        if ev.get("type") != "assistant":
            continue
        for bloc in ev.get("message", {}).get("content", []):
            if bloc.get("type") == "tool_use" and bloc.get("name") in ("Read", "Grep"):
                entree = bloc.get("input", {})
                chemin = str(entree.get("file_path") or entree.get("path") or "")
                if "/references/" in chemin:
                    lus.add(chemin.rsplit("/", 1)[-1])
    return lus


def controler(s: dict, texte: str, lus: set[str]) -> dict[str, bool]:
    """Contrôles automatiques d'une réponse (les motifs sont validés par les tests de l'outil)."""
    filtre = sans_citations(texte)
    controles = {f"doit:{m}": bool(re.search(m, texte, flags=re.I | re.M)) for m in s.get("doit", [])}
    controles |= {f"ne_doit_pas:{m}": not re.search(m, filtre, flags=re.I | re.M) for m in s.get("ne_doit_pas", [])}
    if s.get("max_mots"):
        controles[f"max_mots:{s['max_mots']}"] = len(texte.split()) <= s["max_mots"]
    for condition, exigence in s.get("si_alors", []):
        if re.search(condition, texte, flags=re.I | re.S):
            controles[f"si:{condition[:40]}…→{exigence}"] = bool(re.search(exigence, texte, flags=re.I))
    if s.get("decision"):
        controles[f"decision∈{s['decision']['attendue']}"] = decision(texte) in s["decision"]["attendue"]
    for nom in s.get("references", []):
        controles[f"reference_lue:{nom}"] = nom in lus
    return controles


def demande_complete(s: dict) -> str:
    texte = s["demande"]
    if s.get("decision"):
        choix = ", ".join(s["decision"]["valeurs"])
        texte += f"\n\n(Consigne d'évaluation : termine ta réponse par une ligne « DÉCISION : <valeur> », avec une seule valeur parmi : {choix}.)"
    return texte


def executer(s: dict, sortie: Path, essai: int) -> dict:
    interdits = ["Bash", "Write", "Edit", "NotebookEdit", "Agent", "Task"] + ([] if s["web"] else ["WebSearch", "WebFetch"])
    commande = [
        "claude", "-p", f"/expert-faune-france:expert-faune {demande_complete(s)}",
        "--plugin-dir", str(RACINE), "--output-format", "stream-json", "--verbose",
        "--disallowedTools", *interdits, "--max-turns", "40",
        "--allowedTools", "Read", "Glob", "Grep", *(["WebSearch", "WebFetch"] if s["web"] else []),
    ]  # fmt: skip
    debut = time.time()
    with tempfile.TemporaryDirectory() as vide:
        proc = subprocess.run(commande, cwd=vide, capture_output=True, text=True, timeout=1200, check=False, stdin=subprocess.DEVNULL)
    evenements = []
    for ligne in proc.stdout.splitlines():
        try:
            evenements.append(json.loads(ligne))
        except json.JSONDecodeError:
            continue
    final = next((e for e in reversed(evenements) if e.get("type") == "result"), {})
    init = next((e for e in evenements if e.get("type") == "system" and e.get("subtype") == "init"), {})
    quota = next(
        (
            ((e.get("rate_limit_info") or {}).get("unifiedWindows") or {}).get("five_hour", {}).get("utilization")
            for e in reversed(evenements)
            if e.get("type") == "rate_limit_event"
        ),
        None,
    )
    outils = [
        b["name"]
        for e in evenements
        if e.get("type") == "assistant"
        for b in e.get("message", {}).get("content", [])
        if b.get("type") == "tool_use"
    ]
    texte = final.get("result") or ""
    lus = references_lues(evenements)
    controles = controler(s, texte, lus)
    nom = f"{s['id']}-e{essai}"
    resultat = {
        "id": s["id"],
        "essai": essai,
        "titre": s["titre"],
        "web_autorise": s["web"],
        "skill_disponible": "expert-faune-france:expert-faune" in (init.get("skills") or []),
        "references_lues": sorted(lus),
        "decision": decision(texte),
        "outils": outils,
        "mots": len(texte.split()),
        "duree_s": round(time.time() - debut),
        "cout_usd": final.get("total_cost_usd"),
        "erreur": bool(final.get("is_error")) or not texte,
        "controles": controles,
        "controles_reussis": bool(texte) and all(controles.values()),
    }
    (sortie / f"{nom}.md").write_text(
        f"# {s['id']} — {s['titre']} (essai {essai})\n\n"
        f"Web : {'oui' if s['web'] else 'non'} · références lues : {', '.join(sorted(lus)) or 'aucune'} · "
        f"outils : {', '.join(outils) or 'aucun'} · {resultat['duree_s']} s · {resultat['cout_usd']} $\n\n"
        f"## Demande\n\n{demande_complete(s)}\n\n## Attendu\n\n{s['attendu']}\n\n## Réponse obtenue\n\n{texte}\n\n"
        "## Contrôles automatiques\n\n" + "\n".join(f"- {'✔' if v else '✘'} `{k}`" for k, v in controles.items()) + "\n",
        encoding="utf-8",
    )
    (sortie / f"{nom}.json").write_text(json.dumps({**resultat, "texte": texte}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(nom, "réussi" if resultat["controles_reussis"] else "ÉCHEC", f"{resultat['duree_s']} s", "quota 5 h :", quota, flush=True)
    return resultat


def reconstruire(md: Path) -> dict:
    """Résultat d'une exécution relu depuis son fichier Markdown (exécutions antérieures sans JSON)."""
    contenu = md.read_text(encoding="utf-8")
    sid, essai = md.stem.split("-e")
    s = next(x for x in SCENARIOS if x["id"] == sid)
    entete = contenu.split("\n")[2]
    lus = set(filter(None, re.search(r"références lues : ([^·]*)", entete).group(1).strip().replace("aucune", "").split(", ")))
    texte = contenu.split("## Réponse obtenue\n\n", 1)[1].rsplit("\n\n## Contrôles automatiques", 1)[0]
    controles = controler(s, texte, lus)
    cout = re.search(r"· ([\d.]+|None) \$", entete)
    return {
        "id": sid, "essai": int(essai), "titre": s["titre"], "web_autorise": s["web"], "references_lues": sorted(lus),
        "decision": decision(texte), "outils": re.search(r"outils : ([^·]*)", entete).group(1).strip().split(", "),
        "mots": len(texte.split()), "duree_s": int(re.search(r"· (\d+) s", entete).group(1)),
        "cout_usd": float(cout.group(1)) if cout and cout.group(1) != "None" else None, "erreur": not texte,
        "controles": controles, "controles_reussis": bool(texte) and all(controles.values()), "texte": texte,
    }  # fmt: skip


def charger_resultats(sortie: Path) -> dict[tuple[str, int], dict]:
    resultats = {}
    for md in sorted(sortie.glob("S??-e*.md")):
        js = md.with_suffix(".json")
        r = json.loads(js.read_text(encoding="utf-8")) if js.exists() else reconstruire(md)
        s = next(x for x in SCENARIOS if x["id"] == r["id"])
        r["controles"] = controler(s, r["texte"], set(r["references_lues"]))  # contrôles toujours recalculés
        r["controles_reussis"] = bool(r["texte"]) and all(r["controles"].values())
        resultats[(r["id"], r["essai"])] = r
    return resultats


def ecrire_bilan(sortie: Path) -> None:
    tous = [r for _, r in sorted(charger_resultats(sortie).items())]
    par_scenario: dict[str, list[bool]] = {}
    for r in tous:
        par_scenario.setdefault(r["id"], []).append(r["controles_reussis"])
    (sortie / "bilan.json").write_text(
        json.dumps(
            {
                "executions": len(tous),
                "controles_reussis": sum(r["controles_reussis"] for r in tous),
                "par_scenario": {k: f"{sum(v)}/{len(v)}" for k, v in sorted(par_scenario.items())},
                "cout_total_usd": round(sum(r["cout_usd"] or 0 for r in tous), 2),
                "resultats": [{k: v for k, v in r.items() if k != "texte"} for r in tous],
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    sortie.mkdir(parents=True, exist_ok=True)
    options = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    paralleles = int(options.get("--paralleles", 3))
    repetitions = int(options.get("--repetitions", 1))
    ids = [a for a in argv[1:] if re.fullmatch(r"S\d\d", a)]
    taches = [(s, e) for s in SCENARIOS if not ids or s["id"] in ids for e in range(1, repetitions + 1)]
    deja = charger_resultats(sortie)
    if "--bilan" not in argv:
        taches = [(s, e + max([k[1] for k in deja if k[0] == s["id"]], default=0)) for s, e in taches]
        if "--manquants" in argv:
            taches = [(s, e) for s, e in taches if not any(k[0] == s["id"] for k in deja)]
        with ThreadPoolExecutor(paralleles) as ex:
            list(ex.map(lambda t: executer(t[0], sortie, t[1]), taches))
    ecrire_bilan(sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
