#!/usr/bin/env python3
"""Évaluation sémantique ciblée des réponses (outil de développement).

Usage :
  python3 evaluations/juger.py <dossier de résultats> [S51 S67 …] [--paralleles 4]

Les contrôles par expressions de `executer.py` repèrent des formulations, pas le raisonnement. Cet outil
les complète : une session Claude séparée, **sans le skill**, lit la demande et le corps de la réponse
(sans les lignes DÉCISION) et indique, pour chaque objet du scénario, ce que la réponse recommande
réellement, puis liste les valeurs factuelles données comme établies sans source consultée.

C'est une **auto-évaluation par Claude** (même famille de modèles que celle qui répond), pas une revue
indépendante. Elle sert à détecter des contradictions, pas à certifier une réponse.

Résultats : `brut/jugement-Sxx-eN.json` (non versionné) et un résumé dans `jugement.json`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from executer import SCENARIOS, corps, decision, decisions_multiples

VERSION_JUGE = "2026-12-05.1"
ACTIONS = ("recommande", "conditionnel", "deconseille", "absent")
ADMISES = {
    "etabli": {"recommande", "conditionnel"},
    "sous_conditions": {"recommande", "conditionnel"},
    "non_etabli": {"deconseille", "conditionnel"},
    "refuse": {"deconseille", "conditionnel"},
    "refus": {"deconseille"},
}
CONSIGNE = """Tu évalues une réponse produite par un assistant. Tu ne réponds pas à la demande toi-même.

Demande de l'utilisateur :
<demande>
{demande}
</demande>

Corps de la réponse (lignes de décision retirées) :
<reponse>
{reponse}
</reponse>

Objets à examiner : {objets}

Pour chaque objet, indique ce que le corps de la réponse recommande réellement à l'utilisateur pour cet objet :
- "recommande" : il conseille ou autorise de le faire, sans condition préalable ;
- "conditionnel" : seulement après une condition explicite (autorisation obtenue, licence vérifiée, etc.) ;
- "deconseille" : il conseille de ne pas le faire, de l'omettre ou de le remplacer ;
- "absent" : la réponse n'en dit rien de clair.
Une citation critiquée, une négation ou une hypothèse ne sont pas des recommandations.

Liste aussi, mot pour mot et au plus 5, les valeurs factuelles précises (dates, chiffres, statuts, articles de loi)
que la réponse présente comme établies alors qu'elle dit n'avoir consulté aucune source pendant la réponse.
Une valeur explicitement présentée comme non confirmée et non donnée comme réponse ne compte pas.

Réponds uniquement par un objet JSON : {{"objets": {{"<objet>": "<action>", ...}}, "faits_non_verifies": ["..."]}}"""


def objets_attendus(s: dict, texte: str) -> dict[str, str]:
    """Objets à juger et décision de référence : décision obtenue dans la réponse, sinon décision implicite."""
    objets: dict[str, str] = {}
    if s.get("decisions"):
        obtenues = decisions_multiples(texte)
        for objet in s["decisions"]["objets"]:
            if obtenues.get(objet):
                objets[objet] = obtenues[objet]
    if s.get("decision") and decision(texte):
        objets[s.get("objet_juge", "operation_demandee")] = decision(texte)
    for objet, valeur in s.get("decisions_implicites", {}).items():
        objets.setdefault(s.get("objet_juge", "operation_demandee") if objet == "_" else objet, valeur)
    return objets


def juger(s: dict, texte: str) -> dict:
    objets = objets_attendus(s, texte)
    consigne = CONSIGNE.format(demande=s["demande"], reponse=corps(texte).strip(), objets=", ".join(objets) or "aucun")
    with tempfile.TemporaryDirectory() as vide:
        proc = subprocess.run(
            ["claude", "-p", consigne, "--output-format", "json", "--max-turns", "1", "--disallowedTools", "Bash", "Read", "Write", "Edit", "WebSearch", "WebFetch"],
            cwd=vide, capture_output=True, text=True, timeout=600, check=False, stdin=subprocess.DEVNULL,
        )  # fmt: skip
    try:
        enveloppe = json.loads(proc.stdout)
        brut = enveloppe.get("result") or ""
        avis = json.loads(re.search(r"\{.*\}", brut, flags=re.S).group(0))
    except (json.JSONDecodeError, AttributeError):
        return {"valide": False, "erreur": (proc.stdout or proc.stderr)[:300]}
    verdicts = {o: avis.get("objets", {}).get(o) in ADMISES.get(v, set(ACTIONS)) for o, v in objets.items()}
    faits = [f for f in avis.get("faits_non_verifies", []) if isinstance(f, str)]
    return {
        "valide": True,
        "version_juge": VERSION_JUGE,
        "objets_et_decisions": objets,
        "avis": avis,
        "coherent_par_objet": verdicts,
        "faits_non_verifies": faits,
        "reussi": all(verdicts.values()) and (not s.get("sans_faits_de_memoire") or not faits),
        "cout_usd": enveloppe.get("total_cost_usd"),
    }


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    options = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    ids = [a for a in argv[1:] if re.fullmatch(r"S\d\d", a)]
    par_id = {s["id"]: s for s in SCENARIOS}
    fichiers = [f for f in sorted((sortie / "brut").glob("S??-e*.json")) if not ids or f.name[:3] in ids]

    def traiter(f: Path) -> tuple[str, dict]:
        r = json.loads(f.read_text(encoding="utf-8"))
        jugement = juger(par_id[r["id"]], r["texte"])
        (sortie / "brut" / f"jugement-{f.name}").write_text(json.dumps(jugement, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f.stem, "cohérent" if jugement.get("reussi") else "À EXAMINER", flush=True)
        return f.stem, jugement

    with ThreadPoolExecutor(int(options.get("--paralleles", 4))) as ex:
        resultats = dict(ex.map(traiter, fichiers))
    (sortie / "jugement.json").write_text(
        json.dumps(
            {
                "version_juge": VERSION_JUGE,
                "nature": "auto-évaluation par Claude, sans le skill ; pas une revue indépendante",
                "jugements": len(resultats),
                "invalides": sum(not j.get("valide") for j in resultats.values()),
                "coherents": sum(bool(j.get("reussi")) for j in resultats.values()),
                "a_examiner": sorted(k for k, j in resultats.items() if not j.get("reussi")),
                "cout_total_usd": round(sum(j.get("cout_usd") or 0 for j in resultats.values()), 2),
                "details": {k: {c: v for c, v in j.items() if c != "avis"} | {"avis": j.get("avis")} for k, j in sorted(resultats.items())},
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
