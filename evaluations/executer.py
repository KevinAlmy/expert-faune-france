#!/usr/bin/env python3
"""Exécute les scénarios d'évaluation sur le skill réellement installé (outil de développement).

Usage : python3 evaluations/executer.py <dossier de résultats> [S01 S02 ...] [--paralleles 4]

Chaque scénario est envoyé à Claude Code en mode non interactif (`claude -p`), avec le plugin
chargé depuis ce dépôt (`--plugin-dir`) et le skill invoqué explicitement (`skill_charge` : skill
présent dans la session ; le flux ne montre pas le contenu injecté par la commande). Pour un scénario
« sans web », la recherche et la lecture de pages sont interdites. Bash et l'écriture de
fichiers sont toujours interdits. Résultats : un fichier Markdown par scénario et `bilan.json`
(contrôles automatiques, coût, durée, outils utilisés). Les contrôles automatiques ne sont
qu'un premier filtre : le jugement porte sur la grille (`grille.md`).

Coût : chaque scénario consomme l'usage Claude du compte qui l'exécute.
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


def executer(s: dict, sortie: Path) -> dict:
    outils_interdits = ["Bash", "Write", "Edit", "NotebookEdit", "Agent", "Task"]
    if not s["web"]:
        outils_interdits += ["WebSearch", "WebFetch"]
    commande = [
        "claude", "-p", f"/expert-faune-france:expert-faune {s['demande']}",
        "--plugin-dir", str(RACINE),
        "--output-format", "stream-json", "--verbose",
        "--disallowedTools", *outils_interdits,
        "--max-turns", "40",
    ]  # fmt: skip
    # Lecture autorisée : le skill charge ses références à la demande (dossier du plugin hors du dossier courant).
    commande += ["--allowedTools", "Read", "Glob", "Grep", *(["WebSearch", "WebFetch"] if s["web"] else [])]
    debut = time.time()
    with tempfile.TemporaryDirectory() as vide:
        proc = subprocess.run(commande, cwd=vide, capture_output=True, text=True, timeout=1200, check=False)  # noqa: S603
    outils: list[str] = []
    final: dict = {}
    skill_disponible = False
    utilisation = None
    for ligne in proc.stdout.splitlines():
        try:
            ev = json.loads(ligne)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for bloc in ev.get("message", {}).get("content", []):
                if bloc.get("type") == "tool_use":
                    outils.append(bloc["name"] + (f":{bloc['input'].get('skill')}" if bloc["name"] == "Skill" else ""))
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            skill_disponible = "expert-faune-france:expert-faune" in (ev.get("skills") or [])
        if ev.get("type") == "rate_limit_event":
            utilisation = ((ev.get("rate_limit_info") or {}).get("unifiedWindows") or {}).get("five_hour", {}).get("utilization")
        if ev.get("type") == "result":
            final = ev
    texte = final.get("result") or ""
    mots = len(texte.split())

    def cherche(motif: str) -> bool:
        return bool(re.search(motif.replace("(?i)", ""), texte, flags=re.I | re.M))

    controles = {
        **{f"doit:{m}": cherche(m) for m in s["doit"]},
        **{f"ne_doit_pas:{m}": not cherche(m) for m in s["ne_doit_pas"]},
    }
    if s.get("max_mots"):
        controles[f"max_mots:{s['max_mots']}"] = mots <= s["max_mots"]
    resultat = {
        "id": s["id"],
        "titre": s["titre"],
        "groupe": s["groupe"],
        "web_autorise": s["web"],
        "skill_charge": skill_disponible,
        "outils": outils,
        "mots": mots,
        "duree_s": round(time.time() - debut),
        "cout_usd": final.get("total_cost_usd"),
        "tours": final.get("num_turns"),
        "erreur": final.get("is_error") or (proc.returncode != 0 and not texte),
        "controles": controles,
        "controles_reussis": all(controles.values()),
    }
    (sortie / f"{s['id']}.md").write_text(
        f"# {s['id']} — {s['titre']} ({s['groupe']})\n\n"
        f"Web autorisé : {'oui' if s['web'] else 'non'} · outils utilisés : {', '.join(outils) or 'aucun'} · "
        f"{resultat['duree_s']} s · coût {resultat['cout_usd']} $\n\n"
        f"## Demande\n\n{s['demande']}\n\n## Attendu\n\n{s['attendu']}\n\n## Réponse obtenue\n\n{texte}\n\n"
        "## Contrôles automatiques\n\n" + "\n".join(f"- {'✔' if v else '✘'} `{k}`" for k, v in controles.items()) + "\n",
        encoding="utf-8",
    )
    print(
        s["id"],
        "contrôles",
        "réussis" if resultat["controles_reussis"] else "ÉCHEC",
        resultat["duree_s"],
        "s",
        "quota 5 h :",
        utilisation,
        flush=True,
    )
    return resultat


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    sortie.mkdir(parents=True, exist_ok=True)
    paralleles = int(argv[argv.index("--paralleles") + 1]) if "--paralleles" in argv else 4
    ids = [a for a in argv[1:] if re.fullmatch(r"S\d\d", a)]
    choisis = [s for s in SCENARIOS if not ids or s["id"] in ids]
    with ThreadPoolExecutor(paralleles) as ex:
        resultats = list(ex.map(lambda s: executer(s, sortie), choisis))
    bilan_f = sortie / "bilan.json"
    anciens = {r["id"]: r for r in json.loads(bilan_f.read_text())["resultats"]} if bilan_f.exists() else {}
    anciens.update({r["id"]: r for r in resultats})
    tous = [anciens[k] for k in sorted(anciens)]
    bilan_f.write_text(
        json.dumps(
            {
                "scenarios": len(tous),
                "controles_reussis": sum(r["controles_reussis"] for r in tous),
                "skill_charge": sum(bool(r["skill_charge"]) for r in tous),
                "cout_total_usd": round(sum(r["cout_usd"] or 0 for r in tous), 2),
                "resultats": tous,
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
