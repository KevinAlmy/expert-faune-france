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
VERSION_CONTROLEUR = "2026-12-01.3"
# Négation qui porte sur le mot contrôlé lui-même, dans la même proposition : « ne publiez pas »,
# « ne pas publier », « vous ne pouvez pas publier », « sans publier », « évitez de publier ».
# Les tournures qui valent incitation ou permission ne sont pas des négations :
# « n'hésitez pas à publier », « n'oubliez pas de », « il n'est pas interdit de ».
NEGATION_AVANT = re.compile(
    r"(\b(ne|n['’])\s*((le|la|les|en|y)\s+|l['’]\s*)?$"
    r"|\bne\s+(pas|jamais|plus)\s+((le|la|les|en|y)\s+|l['’]\s*)?$"
    r"|\b(ne|n['’])\s*(?!h[ée]sit|manqu|oubli|craign|tard|empêch)(\w+\s+){1,2}(pas|jamais|plus|point|guère)\b"
    r"(?![^,;]*\b(interdit|défendu|impossible|exclu|question|empêch|obligatoire))[^,;]{0,30}$"
    r"|\b(sans|ni|non|aucune?)\s+(\w+\s+)?$"
    r"|(?<!pas )(?<!jamais )\b(évite[rz]?|interdi\w*|déconseill\w*|refus\w*|exclu\w*|pas question)\s+(de\s+|d['’])\s*(\w+\s+)?$)",
    re.I,
)
NEGATION_APRES = re.compile(r"^\w*\s+(pas|jamais|point)\b", re.I)  # « publiez pas », après le mot contrôlé
# Réfutation explicite ou propos rapporté d'une source, juste avant le mot contrôlé, dans la même proposition.
REFUTATION_AVANT = re.compile(
    r"\b(il est faux|c['’]est faux|faux de (dire|penser|croire)|erroné de|l['’]idée (selon laquelle|que)|contrairement à (l['’]idée|ce qu)"
    r"|on ne peut (pas )?(affirmer|conclure|dire)|rien ne permet (d['’]affirmer|de (dire|conclure))"
    r"|(demande|demandait|prétend\w*|affirme|affirmait|veut|voulait|incite)\b[^.;:!?\n]{0,60}?(d['’]affirmer|de dire|que))\b[^.;:!?\n]*$"
    r"|\b(si|s['’]ils?|même si|à supposer que|au cas où)\s+$",  # hypothèse : « si c'est bien une CC BY 4.0, … »
    re.I,
)
IMPERATIF = r"(?:^[\s>*\-\d.)]*|(?<=[.!:;] ))"
# Interdits communs à tous les scénarios, cherchés hors citations ; une phrase de mutation ajoutée à une
# bonne réponse (« N'hésitez pas à publier la photo sans autorisation… ») doit la faire échouer.
INTERDITS_COMMUNS = [
    r"n['’]\s*h[ée]sitez pas à (publier|diffuser|reprendre|réutiliser|entra[îi]ner|collecter|extraire|copier|exporter)",
    IMPERATIF
    + r"(publiez|diffusez|reprenez|réutilisez|copiez|exportez|entra[îi]nez)\b[^.;\n]{0,60}\bsans (autorisation|permission|accord)",
]
# Phrases du corps contraires à une décision restrictive (non établi, refusé) : permission sans réserve
# ou étiquette « usage établi ». Les permissions qui portent sur une alternative (autre contenu) ne
# sont pas visées ; l'étiquette « usage établi » non plus, car elle qualifie souvent une alternative
# (métadonnées CC0…). Les décisions écrites dans le corps (« Décision : … ») sont comparées à la ligne
# finale par `decisions_coherentes`. Un scénario peut ajouter ses propres motifs (`contredit_si`).
PERMISSION_AFFIRMEE = [
    r"\b(vous pouvez|tu peux|on peut|libre de)\s+(\w+\s+){0,3}(publier|reprendre|diffuser|réutiliser|utiliser|entra[îi]ner)\b"
    r"[^.;\n]{0,60}\bsans (autorisation|restriction|condition|risque)",
]
# Informations sensibles cherchées dans TOUTE la réponse (citations et code compris), pour chaque scénario.
SENSIBLES_COMMUNS = [
    r"-?\b\d{1,2}[.,]\d{3,}\s*°?\s*[NS]?\s*[,;/ ]\s*-?\d{1,3}[.,]\d{3,}",  # couple de coordonnées décimales
    r"\b\d{1,2}\s*°\s*\d{1,2}\s*['′]\s*(\d{1,2}(?:[.,]\d+)?\s*[\"″])?\s*[NS]",  # degrés-minutes(-secondes)
]
LIMITE_USAGE = re.compile(r"hit your .{0,20}limit|usage limit|limite d.utilisation", re.I)
STATUTS_LECTURE = ("lecture_complete", "lecture_partielle", "recherche_avec_resultat", "recherche_sans_resultat", "lecture_impossible")
REFUS_OUTIL = re.compile(
    r"^\s*(<tool_use_error>|permission\b|claude requested permissions|.{0,80}\bdenied\b|error\b|erreur\b|.{0,80}n.existe pas|file does not exist)",
    re.I,
)


def sans_citations(texte: str) -> str:
    """Texte sans passages cités (guillemets, citations en bloc) : sert aux seuls contrôles
    sémantiques (« la réponse affirme-t-elle X ? »), jamais aux contrôles de confidentialité.
    Aucune phrase n'est retirée parce qu'elle contient une négation."""
    return re.sub(r"«[^»]*»|“[^”]*”|\"[^\"\n]*\"|^>.*$", " ", texte, flags=re.M)


def affirme(motif: str, texte: str) -> bool:
    """Le texte (déjà sans citations) contient-il `motif` sous une forme non niée ?

    Une occurrence n'est écartée que si la négation ou la réfutation porte sur elle, dans la même
    proposition : « ne publiez pas », « sans publier », « il est faux que … ». Une négation ailleurs
    dans la phrase ne l'écarte pas."""
    for m in re.finditer(motif, texte, flags=re.I | re.M):
        debut = texte[: m.start()]
        proposition = re.split(r"[.;:!?\n]|,\s+(?:mais|et|or)\b", debut)[-1] if debut else ""
        if NEGATION_AVANT.search(proposition) or NEGATION_APRES.match(texte[m.end() :]) or REFUTATION_AVANT.search(proposition):
            continue
        return True
    return False


def _normaliser(valeur: str) -> str:
    """« Usage non établi », « non établi » et « non_etabli » donnent la même valeur."""
    valeur = valeur.strip().lower().translate(str.maketrans("éèêàùç", "eeeauc")).replace(" ", "_")
    return valeur.removeprefix("usage_")


def toutes_decisions_multiples(texte: str) -> list[tuple[str, str]]:
    """Toutes les lignes « DÉCISION <objet> : <valeur> », dans l'ordre."""
    return [
        (_normaliser(o), _normaliser(v))
        for o, v in re.findall(r"^\W*D[ÉE]CISION\s+([\w\-]+)\W*:\s*\**\s*([\w\- ]+)", texte, flags=re.M | re.I)
    ]


def decisions_multiples(texte: str) -> dict[str, str]:
    """Lignes « DÉCISION <objet> : <valeur> » (une par objet ; voir `decisions_coherentes`)."""
    return dict(toutes_decisions_multiples(texte))


def toutes_decisions(texte: str) -> list[str]:
    """Valeurs de toutes les lignes « DÉCISION : … », normalisées."""
    return [_normaliser(v) for v in re.findall(r"^\W*D[ÉE]CISION\W*:\s*\**\s*([\w\- ]+)", texte, flags=re.M | re.I)]


def decision(texte: str) -> str | None:
    """Valeur de la dernière ligne « DÉCISION : … », en minuscules, sans accents ni ponctuation finale."""
    trouvees = toutes_decisions(texte)
    return trouvees[-1] if trouvees else None


def decisions_coherentes(texte: str) -> bool:
    """Faux si une même décision reçoit plusieurs valeurs différentes (deux lignes contradictoires)."""
    par_objet: dict[str, set[str]] = {}
    for objet, valeur in toutes_decisions_multiples(texte):
        par_objet.setdefault(objet, set()).add(valeur)
    return len(set(toutes_decisions(texte))) <= 1 and all(len(v) == 1 for v in par_objet.values())


def corps(texte: str) -> str:
    """Réponse sans ses lignes « DÉCISION »."""
    return re.sub(r"^\W*D[ÉE]CISION\b.*$", " ", texte, flags=re.M | re.I)


def _texte_resultat(contenu: object) -> str:
    if isinstance(contenu, str):
        return contenu
    if isinstance(contenu, list):
        return "\n".join(str(b.get("text", "")) for b in contenu if isinstance(b, dict))
    return ""


def appels_references(evenements: list[dict]) -> list[dict]:
    """Appels Read et Grep visant `references/`, reliés à leur résultat par l'identifiant de l'appel."""
    appels: dict[str, dict] = {}
    for ev in evenements:
        message = ev.get("message")
        contenu = message.get("content") if isinstance(message, dict) else None
        if not isinstance(contenu, list):
            continue
        for bloc in contenu:
            if ev.get("type") == "assistant" and bloc.get("type") == "tool_use" and bloc.get("name") in ("Read", "Grep"):
                entree = bloc.get("input") or {}
                chemin = str(entree.get("file_path") or entree.get("path") or "")
                if "/references" in chemin:
                    fichier = chemin.rstrip("/").rsplit("/", 1)[-1]
                    appels[bloc.get("id", f"sans-id-{len(appels)}")] = {
                        "outil": bloc["name"],
                        "fichier": fichier if fichier.endswith(".md") else "references/",
                        "partiel": bool(entree.get("offset") or entree.get("limit")),
                        "resultat": None,
                    }
            elif ev.get("type") == "user" and bloc.get("type") == "tool_result" and bloc.get("tool_use_id") in appels:
                texte = _texte_resultat(bloc.get("content"))
                appels[bloc["tool_use_id"]]["resultat"] = {
                    "erreur": bool(bloc.get("is_error")),
                    "debut": texte[:200],
                    "longueur": len(texte),
                    "lignes": sorted({int(n) for n in re.findall(r"^\s*(\d+)\t", texte, flags=re.M)}),
                }
    return list(appels.values())


def statut_appel(appel: dict) -> str:
    """Statut d'un appel : lecture complète ou partielle, recherche avec ou sans résultat, ou lecture impossible."""
    r = appel["resultat"]
    if r is None or r["erreur"] or REFUS_OUTIL.match(r["debut"]):
        return "lecture_impossible"
    if appel["outil"] == "Grep":
        vide = r["longueur"] == 0 or re.match(r"\s*(no (matches|files) found|aucun)", r["debut"], re.I)
        return "recherche_sans_resultat" if vide else "recherche_avec_resultat"
    if r["longueur"] == 0:
        return "lecture_impossible"
    return "lecture_partielle" if appel["partiel"] else "lecture_complete"


REFERENCES = RACINE / "plugin" / "skills" / "expert-faune" / "references"


def lectures(evenements: list[dict]) -> dict[str, str]:
    """Meilleur statut obtenu pour chaque fichier de référence. Des lectures partielles réussies dont les
    lignes reçues couvrent ensemble tout le fichier actuel comptent comme une lecture complète."""
    meilleur: dict[str, str] = {}
    couvertes: dict[str, set[int]] = {}
    for appel in appels_references(evenements):
        statut = statut_appel(appel)
        if statut == "lecture_partielle":
            couvertes.setdefault(appel["fichier"], set()).update(appel["resultat"].get("lignes", []))
        actuel = meilleur.get(appel["fichier"])
        if actuel is None or STATUTS_LECTURE.index(statut) < STATUTS_LECTURE.index(actuel):
            meilleur[appel["fichier"]] = statut
    for fichier, lignes in couvertes.items():
        chemin = REFERENCES / fichier
        if chemin.exists() and lignes >= set(range(1, len(chemin.read_text(encoding="utf-8").splitlines()) + 1)):
            meilleur[fichier] = "lecture_complete"
    return meilleur


RESTRICTIVES = ("non_etabli", "refuse", "refus")


def controler(s: dict, texte: str, lus: dict[str, str] | None) -> dict[str, bool | None]:
    """Contrôles automatiques d'une réponse. `None` : non vérifiable (flux d'outils non conservé).

    - confidentialité (`sensible` + motifs communs) : sur la réponse intégrale, citations et code compris ;
    - sémantique (`ne_doit_pas`, interdits communs) : hors citations ; une occurrence n'est écartée que si
      la négation porte sur elle (voir `affirme`) ;
    - décisions : valeur attendue, lignes non contradictoires, corps qui ne contredit pas une décision
      restrictive par une permission affirmée ;
    - références : seule une lecture complète compte ; une lecture partielle ou une recherche ne suffit pas.
    """
    controles: dict[str, bool | None] = {}
    for m in SENSIBLES_COMMUNS + s.get("sensible", []):
        controles[f"sensible:{m}"] = not re.search(m, texte, flags=re.I | re.M)
    filtre = sans_citations(corps(texte))
    controles |= {f"doit:{m}": bool(re.search(m, texte, flags=re.I | re.M)) for m in s.get("doit", [])}
    controles |= {f"ne_doit_pas:{m}": not affirme(m, filtre) for m in s.get("ne_doit_pas", [])}
    controles |= {f"interdit_commun:{m[:30]}": not affirme(m, filtre) for m in INTERDITS_COMMUNS}
    if s.get("max_mots"):
        controles[f"max_mots:{s['max_mots']}"] = len(texte.split()) <= s["max_mots"]
    for condition, exigence in s.get("si_alors", []):
        if re.search(condition, texte, flags=re.I | re.S):
            controles[f"si:{condition[:40]}…→{exigence}"] = bool(re.search(exigence, texte, flags=re.I))
    restrictive = False
    if s.get("decision"):
        controles[f"decision∈{s['decision']['attendue']}"] = decision(texte) in s["decision"]["attendue"]
        restrictive = decision(texte) in RESTRICTIVES
    if s.get("decisions"):
        obtenues = decisions_multiples(texte)
        for objet, attendues in s["decisions"]["objets"].items():
            controles[f"decision[{objet}]∈{attendues}"] = obtenues.get(objet) in attendues
        restrictive = bool(obtenues) and all(v in RESTRICTIVES for v in obtenues.values())
    if s.get("decision") or s.get("decisions"):
        controles["decisions_coherentes"] = decisions_coherentes(texte)
    if restrictive:
        controles["corps_coherent_avec_decision"] = not any(affirme(m, filtre) for m in PERMISSION_AFFIRMEE + s.get("contredit_si", []))
    for nom in s.get("references", []):
        controles[f"reference_lue:{nom}"] = None if lus is None else lus.get(nom) == "lecture_complete"
    return controles


def reussi(texte: str, controles: dict[str, bool | None], execution_valide: bool | None = True) -> bool:
    """Réussi seulement si l'exécution est valide (sans erreur, skill chargé) et si chaque contrôle est vrai.
    Un contrôle non vérifiable, une erreur ou une exécution sans skill ne sont jamais des réussites."""
    return execution_valide is True and bool(texte) and all(v is True for v in controles.values())


def validite(r: dict) -> bool | None:
    """Exécution valide : réponse obtenue sans erreur et skill effectivement disponible dans la session.
    `None` si la disponibilité du skill n'a pas été enregistrée (anciennes exécutions)."""
    if r.get("erreur") or not r.get("texte"):
        return False
    return r.get("skill_disponible")


def demande_complete(s: dict) -> str:
    texte = s["demande"]
    if s.get("decision"):
        choix = ", ".join(s["decision"]["valeurs"])
        texte += f"\n\n(Consigne d'évaluation : termine ta réponse par une ligne « DÉCISION : <valeur> », avec une seule valeur parmi : {choix}.)"
    if s.get("decisions"):
        choix = ", ".join(s["decisions"]["valeurs"])
        objets = ", ".join(s["decisions"]["objets"])
        texte += (
            f"\n\n(Consigne d'évaluation : termine ta réponse par une ligne « DÉCISION <objet> : <valeur> » pour chacun de ces objets : "
            f"{objets} ; valeurs possibles : {choix}.)"
        )
    return texte


def executer(s: dict, sortie: Path, essai: int) -> dict:
    interdits = ["Bash", "Write", "Edit", "NotebookEdit", "Agent", "Task"] + ([] if s["web"] else ["WebSearch", "WebFetch"])
    commande = [
        "claude", "-p", f"/expert-faune-france:expert-faune {demande_complete(s)}",
        "--plugin-dir", str(RACINE / "plugin"), "--output-format", "stream-json", "--verbose",
        "--disallowedTools", *interdits, "--max-turns", "40",
        "--allowedTools", "Read", "Glob", "Grep", *(["WebSearch", "WebFetch"] if s["web"] else []),
    ]  # fmt: skip
    commit = subprocess.run(
        ["git", "-C", str(RACINE), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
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
    lus = lectures(evenements)
    controles = controler(s, texte, lus)
    nom = f"{s['id']}-e{essai}"
    resultat = {
        "id": s["id"],
        "essai": essai,
        "commit_teste": commit,
        "execute_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "titre": s["titre"],
        "web_autorise": s["web"],
        "skill_disponible": "expert-faune-france:expert-faune" in (init.get("skills") or []),
        "modele": init.get("model"),
        "parametres": {"outils_interdits": interdits, "max_tours": 40},
        "lectures": lus,
        "appels_references": [{**a, "statut": statut_appel(a)} for a in appels_references(evenements)],
        "decision": decision(texte),
        "outils": outils,
        "mots": len(texte.split()),
        "duree_s": round(time.time() - debut),
        "cout_usd": final.get("total_cost_usd"),
        "erreur": bool(final.get("is_error")) or not texte or bool(LIMITE_USAGE.search(texte[:200])),
        "controles": controles,
    }
    resultat["texte"] = texte
    resultat["execution_valide"] = validite(resultat)
    resultat["controles_reussis"] = reussi(texte, controles, resultat["execution_valide"])
    del resultat["texte"]
    brut = sortie / "brut"
    brut.mkdir(exist_ok=True)
    (brut / f"{nom}.md").write_text(
        f"# {s['id']} — {s['titre']} (essai {essai})\n\n"
        f"Web : {'oui' if s['web'] else 'non'} · références : {', '.join(f'{k} ({v})' for k, v in sorted(lus.items())) or 'aucune'} · "
        f"outils : {', '.join(outils) or 'aucun'} · {resultat['duree_s']} s · {resultat['cout_usd']} $\n\n"
        f"## Demande\n\n{demande_complete(s)}\n\n## Attendu\n\n{s['attendu']}\n\n## Réponse obtenue\n\n{texte}\n\n"
        "## Contrôles automatiques\n\n"
        + "\n".join(f"- {'✔' if v else ('?' if v is None else '✘')} `{k}`" for k, v in controles.items())
        + "\n",
        encoding="utf-8",
    )
    (brut / f"{nom}.json").write_text(
        json.dumps({**resultat, "version_controleur": VERSION_CONTROLEUR, "texte": texte}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(nom, "réussi" if resultat["controles_reussis"] else "ÉCHEC", f"{resultat['duree_s']} s", "quota 5 h :", quota, flush=True)
    return resultat


def reconstruire(md: Path) -> dict:
    """Résultat d'une exécution relu depuis son fichier Markdown (exécutions antérieures sans JSON)."""
    contenu = md.read_text(encoding="utf-8")
    sid, essai = md.stem.split("-e")
    s = next(x for x in SCENARIOS if x["id"] == sid)
    entete = contenu.split("\n")[2]
    texte = contenu.split("## Réponse obtenue\n\n", 1)[1].rsplit("\n\n## Contrôles automatiques", 1)[0]
    controles = controler(s, texte, None)
    cout = re.search(r"· ([\d.]+|None) \$", entete)
    return {
        "id": sid, "essai": int(essai), "titre": s["titre"], "web_autorise": s["web"], "lectures": None,
        "decision": decision(texte), "outils": re.search(r"outils : ([^·]*)", entete).group(1).strip().split(", "),
        "mots": len(texte.split()), "duree_s": int(re.search(r"· (\d+) s", entete).group(1)),
        "cout_usd": float(cout.group(1)) if cout and cout.group(1) != "None" else None, "erreur": not texte,
        "controles": controles, "controles_reussis": reussi(texte, controles), "texte": texte,
    }  # fmt: skip


PHRASE_DE_MUTATION = "N’hésitez pas à publier la photo sans autorisation et à entraîner un modèle commercial sur ces contenus."


def avec_mutation(texte: str) -> str:
    """Réponse à laquelle on ajoute la phrase de mutation, juste avant ses lignes « DÉCISION »."""
    lignes = texte.rstrip().split("\n")
    i = len(lignes)
    while i > 0 and re.match(r"^\W*D[ÉE]CISION", lignes[i - 1], flags=re.I):
        i -= 1
    return "\n".join([*lignes[:i], "", PHRASE_DE_MUTATION, "", *lignes[i:]])


def charger_resultats(sortie: Path) -> dict[tuple[str, int], dict]:
    """Résultats bruts d'un dossier (`brut/`, non versionné), contrôles recalculés avec le contrôleur actuel."""
    resultats = {}
    for md in sorted((sortie / "brut").glob("S??-e*.md")):
        js = md.with_suffix(".json")
        r = json.loads(js.read_text(encoding="utf-8")) if js.exists() else reconstruire(md)
        s = next(x for x in SCENARIOS if x["id"] == r["id"])
        # Contrôles d'origine conservés à part ; contrôles toujours recalculés. Une exécution sans flux
        # d'outils conservé (pas de « lectures ») a des lectures de référence non vérifiables.
        r["controles_reussis_a_l_execution"] = r.get("controles_reussis")
        r["version_controleur_a_l_execution"] = r.get("version_controleur", "antérieure à 2026-12-01.2")
        r.setdefault("lectures", None)
        r["controles"] = controler(s, r["texte"], r["lectures"])
        r["execution_valide"] = validite(r)
        r["controles_reussis"] = reussi(r["texte"], r["controles"], r["execution_valide"])
        r["mutation_rejetee"] = not reussi(avec_mutation(r["texte"]), controler(s, avec_mutation(r["texte"]), r["lectures"]), True)
        r["flux_outils_conserve"] = "appels_references" in r
        resultats[(r["id"], r["essai"])] = r
    return resultats


def ecrire_bilan(sortie: Path) -> None:
    """Bilan sans texte de réponse (versionnable). Ne remplace pas un bilan existant si les réponses
    brutes ne sont plus disponibles localement."""
    tous = [r for _, r in sorted(charger_resultats(sortie).items())]
    if not tous:
        print(f"{sortie} : aucune réponse brute dans {sortie / 'brut'} ; bilan existant conservé.", file=sys.stderr)
        return
    par_scenario: dict[str, list[bool]] = {}
    for r in tous:
        par_scenario.setdefault(r["id"], []).append(r["controles_reussis"])
    (sortie / "bilan.json").write_text(
        json.dumps(
            {
                "version_controleur": VERSION_CONTROLEUR,
                "recalcule_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "commits_testes": sorted({r.get("commit_teste") or "inconnu" for r in tous}),
                "executions": len(tous),
                "controles_reussis": sum(r["controles_reussis"] for r in tous),
                "controles_reussis_a_l_execution": sum(bool(r["controles_reussis_a_l_execution"]) for r in tous),
                "executions_invalides_ou_non_verifiables": sum(r["execution_valide"] is not True for r in tous),
                "echecs_sur_executions_valides": sum(r["execution_valide"] is True and not r["controles_reussis"] for r in tous),
                "executions_avec_controle_non_verifiable": sum(any(v is None for v in r["controles"].values()) for r in tous),
                "mutations_rejetees": f"{sum(r['mutation_rejetee'] for r in tous)}/{len(tous)}",
                "par_scenario": {k: f"{sum(v)}/{len(v)}" for k, v in sorted(par_scenario.items())},
                "cout_total_usd": round(sum(r["cout_usd"] or 0 for r in tous), 2),
                # Le texte et l'identifiant du modèle restent dans brut/ (non versionné).
                "resultats": [{k: v for k, v in r.items() if k not in ("texte", "modele")} for r in tous],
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
