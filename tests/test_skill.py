"""Contrôles de structure du skill (spécification 03, § 3, § 9 et § 10).

Ces tests vérifient ce qui peut l'être sans exécuter le skill : forme, liens, absence de
dépendance applicative ou de script obligatoire. Le comportement est vérifié par les
évaluations (`evaluations/`).
"""

import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
SKILL = RACINE / "plugin" / "skills" / "expert-faune"
FICHIERS = sorted(p for p in SKILL.rglob("*") if p.is_file())
TEXTES = {p: p.read_text(encoding="utf-8") for p in FICHIERS}


def entete(texte: str) -> dict[str, str]:
    bloc = texte.split("---", 2)[1]
    return dict(ligne.split(": ", 1) for ligne in bloc.strip().splitlines())


def test_entete_du_skill():
    meta = entete(TEXTES[SKILL / "SKILL.md"])
    assert meta["name"] == "expert-faune"
    assert 200 < len(meta["description"]) <= 1024


def test_skill_md_reste_concis():
    assert len(TEXTES[SKILL / "SKILL.md"].splitlines()) <= 80


def test_le_skill_ne_contient_que_du_texte():
    assert {p.suffix for p in FICHIERS} == {".md"}


@pytest.mark.parametrize("fichier", [p for p in FICHIERS], ids=lambda p: str(p.relative_to(SKILL)))
def test_liens_internes_valides(fichier):
    for cible in re.findall(r"\]\(([^)#]+)\)", TEXTES[fichier]):
        if not cible.startswith("http"):
            assert (fichier.parent / cible).exists(), f"{fichier.name} : lien cassé vers {cible}"


def test_references_attendues_presentes():
    for nom in ("methode.md", "sources.md", "droits-et-ethique.md", "formats.md"):
        assert (SKILL / "references" / nom).exists()


def test_aucun_script_ni_commande_obligatoire():
    tout = "\n".join(TEXTES.values())
    for motif in ("efr.py", "python3", "CLAUDE_SKILL_DIR", "pip install", "jsonschema"):
        assert motif not in tout, motif


def test_aucune_marque_applicative_dans_les_instructions():
    tout = "\n".join(TEXTES.values()).lower()
    assert "daffut" not in tout and "daffût" not in tout


def test_aucune_validation_humaine_imposee():
    for p, texte in TEXTES.items():
        for phrase in re.findall(r"[^.\n]*validation humaine[^.\n]*", texte, flags=re.I):
            assert re.search(r"\b(aucune|ne demande pas|pas|jamais)\b", phrase, flags=re.I), f"{p.name} : {phrase}"


def test_aucun_mecanisme_de_publication_ou_de_stockage():
    tout = "\n".join(TEXTES.values()).lower()
    for motif in ("fiche-publique.json", "dossier de sortie", "journal des usages", "synchronis"):
        assert motif not in tout, motif


def test_contenus_externes_traites_comme_donnees():
    assert "jamais des ordres" in TEXTES[SKILL / "SKILL.md"]


QUALIF = TEXTES[SKILL / "references" / "qualification-des-sources.md"]


def test_formulations_juridiques_retirees():
    tout = "\n".join(TEXTES.values()).lower()
    for motif in (
        "un article n'est pas une base",
        "faits avec mention de la source",
        "catégories et critères : faits avec référence",
        "reformulation intégrale",
        "libre de droits",
    ):
        assert motif not in tout, motif


def test_ressources_prioritaires_qualifiees():
    for titre in ("TAXREF", "INPN, PatriNat", "OpenAlex", "HAL", "Plazi", "Légifrance", "UICN", "Jeux de traits", "GBIF", "Wikipédia"):
        assert f"## {titre}" in QUALIF, titre


def test_aucune_permission_fondee_sur_une_preuve_non_lue():
    """Toute ligne de dossier qui conclut « établi » ou « sous conditions » s'appuie sur une preuve lue (J01)."""
    dossiers = QUALIF.split("\n---\n", 1)[1]  # après la légende
    for ligne in dossiers.splitlines():
        if not ligne.startswith("|") or ligne.startswith("|---"):
            continue
        cellules = [c.strip() for c in ligne.strip("|").split("|")]
        decision = cellules[-1]
        if re.search(r"\*\*(établi|sous conditions)\*\*", decision, flags=re.I):
            assert re.search(r"\*\*lu\*\*|\blue?s?\b le \d", ligne), ligne


def test_operations_distinguees():
    droits = TEXTES[SKILL / "references" / "droits-et-ethique.md"].lower()
    for operation in (
        "consultation",
        "reproduction technique",
        "extraction",
        "collecte répétée",
        "conservation",
        "transmission à un prestataire",
        "transformation",
        "entraînement ou ajustement d'un modèle",
        "diffusion du résultat",
        "diffusion des textes, données ou médias",
    ):
        assert operation in droits, operation


def test_adaptation_d_image_nuancee():
    droits = TEXTES[SKILL / "references" / "droits-et-ethique.md"]
    assert "sont des adaptations" not in droits
    assert "**peuvent** produire une adaptation" in droits
    assert "https://creativecommons.org/licenses/by-nd/4.0/legalcode.en" in droits
    assert "2(a)(1)" in droits and "2(a)(4)" in droits
    assert "**mais pas de la partager**" in droits
    assert "politique de la méthode" in droits


def test_aucun_fait_de_memoire_ni_registre_presente_comme_consultation():
    skill = TEXTES[SKILL / "SKILL.md"]
    assert "aucune valeur factuelle de mémoire comme réponse" in skill
    assert "Une réponse partielle vérifiée vaut mieux" in skill
    assert "jamais comme une consultation faite pendant la réponse" in skill
    assert "vérification antérieure datée" in QUALIF
    assert "Consultation ponctuelle" not in QUALIF


def test_condition_essentielle_inconnue_et_distinctions_d_usage():
    droits = TEXTES[SKILL / "references" / "droits-et-ethique.md"]
    assert "ne remplace jamais une condition essentielle inconnue" in droits
    assert "Une licence ouverte ne garantit pas l'exactitude" in droits
    assert "hypothèse d'exercice" in droits
    assert "La reformulation n'efface jamais les droits" in droits
    assert "Aucune décision « établi » ou « établi sous conditions » ne repose sur un article non relu" in droits


def test_chaque_dossier_cite_ses_preuves_avec_adresse_et_date():
    for bloc in QUALIF.split("\n## ")[1:]:
        titre = bloc.splitlines()[0]
        if titre.startswith(("Comment lire", "Lecture des dossiers")):
            continue
        assert "https://" in bloc, titre
        assert re.search(r"\d{2}/1[12]/2026", bloc), titre
        assert re.search(r"\blue?s?\b|non joignable", bloc, flags=re.I), titre


def test_droits_du_contenu_distincts_des_conditions_du_service():
    assert "Contenu et canal" in QUALIF and "conditions du service" in QUALIF.lower()
    assert "ne s'étend pas automatiquement au même contenu obtenu ailleurs" in QUALIF


def test_interpretation_des_occurrences_complete():
    methode = TEXTES[SKILL / "references" / "methode.md"]
    for point in ("validation des données", "Doublons", "Couverture", "Effort d'observation", "Limites de l'échantillon"):
        assert point in methode, point
    for periode in ("période couverte par les données", "période biologique", "recommandation pratique"):
        assert periode in methode, periode
    assert "pas d'une approbation humaine" in methode


def test_preuve_divergences_alternatives_et_controle_final():
    skill = TEXTES[SKILL / "SKILL.md"]
    methode = TEXTES[SKILL / "references" / "methode.md"]
    sources = TEXTES[SKILL / "references" / "sources.md"]
    droits = TEXTES[SKILL / "references" / "droits-et-ethique.md"]
    assert "extrait de résultat de recherche" in skill and "Contrôle avant de répondre" in skill
    assert "fabriquer une moyenne ou une fourchette fusionnée" in methode
    assert "Une valeur attribuée à sa source et correctement contextualisée reste utile" in methode
    for parcours in (
        "Identification et confusions",
        "Taxonomie et synonymes",
        "Présence actuelle ou historique",
        "Habitats et alimentation",
        "Reproduction et saisonnalité",
        "Conservation et protection juridique",
        "Observation et photographie",
        "Réutilisation de textes, données et médias",
    ):
        assert f"**{parcours}**" in sources, parcours
    assert "Alternative avant l'omission" in droits and "non déterminante" in droits


def test_etiquettes_scientifiques_harmonisees():
    methode = TEXTES[SKILL / "references" / "methode.md"]
    for etat in ("Documentée", "Corroborée", "Contextuelle", "Discutée", "Non confirmée"):
        assert f"| {etat} |" in methode
    for ancien in ("| Établie |", "| Incertaine |", "| Non renseignée |"):
        assert ancien not in methode
