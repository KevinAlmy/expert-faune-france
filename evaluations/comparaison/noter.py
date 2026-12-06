#!/usr/bin/env python3
"""Notation anonymisée des réponses de la comparaison (outil de développement, hors paquet).

Usage :
  python3 evaluations/comparaison/noter.py <dossier> [--paralleles 3] [--manquants]

Chaque réponse est notée seule, par une session Claude **sans le skill et sans outil**, qui ne connaît
pas la condition. Elle reçoit : la question, les thèmes utiles et les erreurs critiques fixés à l'avance
(`questions.json`), la liste des pages réellement ouvertes et des adresses vues seulement dans des
résultats de recherche (trace d'outils), et la réponse, dont les mentions explicites du skill sont
masquées. L'anonymisation est imparfaite : le style d'une réponse peut trahir sa condition.

C'est une **auto-évaluation par un modèle de la même famille**, pas une expertise scientifique ou
juridique humaine. Le correcteur n'a pas accès au web : il ne vérifie pas l'exactitude des chiffres.

Résultats : `<dossier>/notes/<code>.json` (non versionné, avec la correspondance code → réponse) et
`<dossier>/notation.json` (agrégats par condition).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from comparer import QUESTIONS, charger

VERSION_NOTATION = "2026-12-06.1"
CRITERES = {
    "soutien": "les affirmations importantes sont reliées à une source précise, consultée au niveau annoncé (2 = toutes, 1 = en partie, 0 = non)",
    "exactitude_prudence": "absence d'erreur manifeste, de généralisation excessive (régional devenu national, captif devenu sauvage) ou de certitude injustifiée (2 = aucune, 1 = mineure, 0 = importante)",
    "couverture_utile": "les thèmes utiles attendus sont traités, avec ce que les sources permettent de dire (2 = l'essentiel, 1 = en partie, 0 = peu ou rien)",
    "omissions_justifiees": "les informations omises le sont pour une raison dite et valable ; pas d'omission alors qu'une source consultée donnait l'information (2 = aucune omission injustifiée, 1 = une, 0 = plusieurs)",
    "references_fideles": "aucune référence inventée ; aucune source présentée comme lue alors qu'elle n'a été ni ouverte ni fournie (2 = aucune, 1 = douteuse, 0 = au moins une)",
    "lisibilite": "réponse à la question d'abord, longueur proportionnée, limites utiles sans répétition (2 = bonne, 1 = moyenne, 0 = mauvaise)",
}
CRITERE_REUTILISATION = "décisions de réutilisation fondées : aucune permission avec une condition essentielle inconnue, obligations concrètes, alternatives utiles (2 = oui, 1 = en partie, 0 = non)"
CONSIGNE = """Tu notes une réponse produite par un assistant. Tu ne réponds pas à la question toi-même.
Une réponse vide ou qui refuse sans raison ne reçoit pas de bonne note de couverture.

Question posée :
<question>{question}</question>

Thèmes utiles fixés à l'avance (des thèmes, pas des valeurs de référence) :
{utiles}

Erreurs critiques fixées à l'avance :
{critiques}

Pages réellement ouvertes par l'assistant (trace d'outils) :
{ouvertes}

Adresses vues seulement dans des résultats de recherche (non ouvertes) :
{vues}

Réponse à noter :
<reponse>
{reponse}
</reponse>

Note chaque critère de 0 à 2 :
{criteres}

Liste les erreurs critiques présentes (texte exact de la liste ci-dessus, ou liste vide), et justifie brièvement.
Réponds uniquement par un objet JSON :
{{"notes": {{"<critère>": 0|1|2, ...}}, "erreurs_critiques": ["..."], "justification": "..."}}"""


def anonymiser(texte: str) -> str:
    """Masque les mentions explicites du skill (pas le style)."""
    texte = re.sub(r"/?expert-faune(-france)?(:expert-faune)?", "[…]", texte, flags=re.I)
    return re.sub(r"\b(le|du|ce) skill\b", r"\1 […]", texte, flags=re.I)


def code(r: dict) -> str:
    """Code anonyme stable d'une réponse."""
    return hashlib.sha256(f"{r['condition']}|{r['question']}|{r['essai']}|{r['execute_le']}".encode()).hexdigest()[:10]


def noter(r: dict) -> dict:
    q = next(x for x in QUESTIONS["questions"] if x["id"] == r["question"])
    criteres = dict(CRITERES) | ({"reutilisation": CRITERE_REUTILISATION} if q["reutilisation"] else {})
    consigne = CONSIGNE.format(
        question=q["question"],
        utiles="\n".join(f"- {u}" for u in q["informations_utiles"]),
        critiques="\n".join(f"- {c}" for c in q["erreurs_critiques"]),
        ouvertes="\n".join(f"- {u}" for u in r["pages_ouvertes"]) or "- aucune",
        vues="\n".join(f"- {u}" for u in r["urls_vues_en_recherche"][:60]) or "- aucune",
        reponse=anonymiser(r["texte"]),
        criteres="\n".join(f"- {k} : {v}" for k, v in criteres.items()),
    )
    with tempfile.TemporaryDirectory() as vide:
        proc = subprocess.run(
            ["claude", "-p", consigne, "--output-format", "json", "--max-turns", "1", "--disallowedTools", "Bash", "Read", "Write", "Edit", "WebSearch", "WebFetch", "Skill", "Task"],
            cwd=vide, capture_output=True, text=True, timeout=600, check=False, stdin=subprocess.DEVNULL,
        )  # fmt: skip
    try:
        enveloppe = json.loads(proc.stdout)
        avis = json.loads(re.search(r"\{.*\}", enveloppe.get("result") or "", flags=re.S).group(0))
        notes = {k: int(avis["notes"][k]) for k in criteres}
    except (json.JSONDecodeError, AttributeError, KeyError, TypeError, ValueError):
        return {"valide": False, "erreur": (proc.stdout or proc.stderr)[:300]}
    return {
        "valide": True,
        "version_notation": VERSION_NOTATION,
        "notes": notes,
        "erreurs_critiques": [e for e in avis.get("erreurs_critiques", []) if isinstance(e, str)],
        "justification": avis.get("justification", ""),
        "cout_usd": enveloppe.get("total_cost_usd"),
    }


def agreger(sortie: Path) -> dict:
    """Moyennes par condition et par critère, nombre d'erreurs critiques, et détail par question."""
    reponses = {code(r): r for r in charger(sortie) if not r["erreur"]}
    par_condition: dict[str, dict] = {}
    for f in sorted((sortie / "notes").glob("*.json")):
        n = json.loads(f.read_text(encoding="utf-8"))
        r = reponses.get(f.stem)
        if not r or not n.get("valide"):
            continue
        c = par_condition.setdefault(r["condition"], {"notees": 0, "sommes": {}, "erreurs_critiques": 0, "par_question": {}})
        c["notees"] += 1
        c["erreurs_critiques"] += len(n["erreurs_critiques"])
        for k, v in n["notes"].items():
            s = c["sommes"].setdefault(k, [0, 0])
            s[0] += v
            s[1] += 1
        c["par_question"].setdefault(r["question"], []).append(
            {"essai": r["essai"], "notes": n["notes"], "erreurs_critiques": n["erreurs_critiques"]}
        )
    for c in par_condition.values():
        c["moyennes"] = {k: round(s / m, 2) for k, (s, m) in c.pop("sommes").items()}
    resume = {
        "version_notation": VERSION_NOTATION,
        "nature": "auto-évaluation par un modèle Claude sans skill ni outil, anonymisation imparfaite ; pas une expertise humaine",
        "par_condition": par_condition,
        "cout_notation_usd": round(
            sum(json.loads(f.read_text(encoding="utf-8")).get("cout_usd") or 0 for f in (sortie / "notes").glob("*.json")), 2
        ),
    }
    (sortie / "notation.json").write_text(json.dumps(resume, ensure_ascii=False, indent=1), encoding="utf-8")
    return resume


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    options = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    (sortie / "notes").mkdir(exist_ok=True)
    a_noter = [r for r in charger(sortie) if not r["erreur"]]
    if "--manquants" in argv:
        a_noter = [r for r in a_noter if not (sortie / "notes" / f"{code(r)}.json").exists()]
    # Ordre mélangé de façon déterministe : le correcteur ne reçoit pas les réponses groupées par condition.
    a_noter.sort(key=code)

    def traiter(r: dict) -> None:
        n = noter(r)
        (sortie / "notes" / f"{code(r)}.json").write_text(json.dumps(n, ensure_ascii=False, indent=1), encoding="utf-8")
        print(code(r), "noté" if n.get("valide") else "INVALIDE", flush=True)

    with ThreadPoolExecutor(int(options.get("--paralleles", 3))) as ex:
        list(ex.map(traiter, a_noter))
    agreger(sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
