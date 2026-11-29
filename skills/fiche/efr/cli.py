"""Commandes du skill. Chaque commande appelle les fonctions métier du paquet (les mêmes que les
tests) : aucune règle n'est réimplémentée ici. Une fiche d'entrée n'est jamais réécrite.

Usage : python3 scripts/efr.py <commande> [options]   (``--help`` pour le détail)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import VERSION, controles, dossier, fichiers, html, journal, migration, photos, profils, publication, registre, taxref, validation
from .erreurs import ErreurExpertFaune


def _lire(chemin: str) -> dict:
    doc = fichiers.lire_json(Path(chemin))
    if not isinstance(doc, dict):
        raise ErreurExpertFaune(f"{chemin} : objet JSON attendu")
    return doc


def _sortie_distincte(entree: str, sortie: str | None) -> Path:
    if not sortie:
        raise ErreurExpertFaune("--sortie est obligatoire : la fiche d'entrée n'est jamais réécrite")
    if Path(sortie).resolve() == Path(entree).resolve():
        raise ErreurExpertFaune("--sortie doit être différent du fichier d'entrée")
    return Path(sortie)


def _imprimer(objet: object) -> None:
    json.dump(objet, sys.stdout, ensure_ascii=False, indent=2, default=str)
    sys.stdout.write("\n")


def cmd_decider(a: argparse.Namespace) -> int:
    _imprimer(dossier.decider(_lire(a.dossier)))
    return 0


def cmd_taxref(a: argparse.Namespace) -> int:
    if a.action == "telecharger":
        print(f"✔ export TAXREF vérifié et extrait dans {taxref.telecharger(Path(a.destination))}")
        return 0
    if a.action == "cherche":
        _imprimer(taxref.chercher(Path(a.export), a.nom))
    else:
        _imprimer(taxref.compter(Path(a.export)))
    return 0


def cmd_photos(a: argparse.Namespace) -> int:
    profil = profils.charger(a.profil)
    candidates = photos.chercher(a.nom, bool(profil["usage_commercial"]))
    if a.telecharger:
        photos.telecharger(candidates, Path(a.telecharger))
    _imprimer(candidates)
    return 0


def cmd_controler(a: argparse.Namespace) -> int:
    fiche = _lire(a.fiche)
    sortie = _sortie_distincte(a.fiche, a.sortie)
    texte = Path(a.document).read_text(encoding="utf-8")
    trace = controles.tracer(fiche, texte, a.url)
    fichiers.ecrire_json(sortie, fiche, interdits=(Path(a.fiche),))
    r = trace["resultat"]
    print(
        f"{'✘' if r['statut'] == 'echoue' else '✔'} {r['affirmations_examinees']} valeur(s) examinée(s) ; "
        f"{len(r['reprises'])} reprise(s) ; {len(r['texte_adapte_probable'])} texte(s) adapté(s) probable(s) ; statut {r['statut']}"
    )
    for x in r["reprises"]:
        print(f"   - {x['chemin']} : « {x['reprise']} »")
    return 1 if r["statut"] == "echoue" else 0


def cmd_recalculer(a: argparse.Namespace) -> int:
    fiche = _lire(a.fiche)
    sortie = _sortie_distincte(a.fiche, a.sortie)
    publication.recalculer(fiche, profils.charger(a.profil))
    fichiers.ecrire_json(sortie, fiche, interdits=(Path(a.fiche),))
    print(f"✔ {sortie}")
    return 0


def cmd_migrer(a: argparse.Namespace) -> int:
    sortie = _sortie_distincte(a.fiche, a.sortie)
    fichiers.ecrire_json(sortie, migration.migrer(_lire(a.fiche), profils.charger(a.profil)), interdits=(Path(a.fiche),))
    print(f"✔ {sortie} (format migré ; entrée inchangée)")
    return 0


def cmd_valider(a: argparse.Namespace) -> int:
    code = 0
    for chemin in a.fichiers:
        ecarts = validation.valider(_lire(chemin))
        print(f"{'✘' if ecarts else '✔'} {chemin}")
        for e in ecarts:
            print(f"   - {e}")
        code |= bool(ecarts)
    return code


def cmd_publier(a: argparse.Namespace) -> int:
    profil = profils.charger(a.profil)
    fiche = _lire(a.fiche)
    travail = publication.recalculer(json.loads(json.dumps(fiche)), profil)
    ecarts = validation.valider(travail)
    if ecarts:
        print("✘ publication refusée : la fiche ne passe pas la validation")
        for e in ecarts:
            print(f"   - {e}")
        return 1
    public = publication.export_public(travail, profil)
    dossier_sortie = fichiers.nouveau_dossier_sortie(Path(a.racine), a.nom)
    fichiers.ecrire_json(dossier_sortie / "fiche.json", travail, interdits=(Path(a.fiche),))
    fichiers.ecrire_json(dossier_sortie / "fiche-publique.json", public, interdits=(Path(a.fiche),))
    fichiers.ecrire_atomique(dossier_sortie / "fiche.html", html.rendre(public), interdits=(Path(a.fiche),))
    print(
        f"✔ {dossier_sortie} : fiche.json (travail), fiche-publique.json et fiche.html (publiables pour le profil "
        f"« {profil.get('nom_projet')} »)"
    )
    return 0


def cmd_rendre(a: argparse.Namespace) -> int:
    doc = _lire(a.fiche)
    if (doc.get("export") or {}).get("type") != "public":
        raise ErreurExpertFaune("rendre n'accepte qu'un export public (commande « publier »)")
    ecarts = publication.verifier_export_public(doc)
    if ecarts:
        raise ErreurExpertFaune("export public non conforme : " + " ; ".join(ecarts[:5]))
    fichiers.ecrire_atomique(Path(a.sortie), html.rendre(doc), interdits=(Path(a.fiche),))
    print(f"✔ {a.sortie}")
    return 0


def cmd_journal(a: argparse.Namespace) -> int:
    if a.action == "ajouter":
        n = journal.ajouter(Path(a.journal), _lire(a.fiche))
        print(f"✔ {n} usage(s) ajouté(s) au journal")
        return 0
    cumuls = journal.cumul(Path(a.journal))
    _imprimer({"cumul": cumuls, "alertes": journal.alertes(cumuls, profils.charger(a.profil))})
    return 0


def cmd_registre(a: argparse.Namespace) -> int:
    reg = registre.charger(a.chemin)
    print(f"✔ registre valide : {len(reg['ressources'])} ressources, vérifié le {reg['verifie_le']}")
    return 0


def analyseur() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="efr", description=f"Expert faune de France {VERSION}")
    sp = p.add_subparsers(dest="commande", required=True)
    s = sp.add_parser("decider", help="décisions sur un dossier de preuves")
    s.add_argument("dossier")
    s.set_defaults(f=cmd_decider)
    s = sp.add_parser("taxref", help="export TAXREF local")
    s.add_argument("action", choices=["cherche", "compte", "telecharger"])
    s.add_argument("--export")
    s.add_argument("--nom")
    s.add_argument("--destination")
    s.set_defaults(f=cmd_taxref)
    s = sp.add_parser("photos", help="photos candidates (sans décision)")
    s.add_argument("--nom", required=True)
    s.add_argument("--profil")
    s.add_argument("--telecharger")
    s.set_defaults(f=cmd_photos)
    s = sp.add_parser("controler", help="contrôle de similarité tracé")
    s.add_argument("fiche")
    s.add_argument("--document", required=True)
    s.add_argument("--url", required=True)
    s.add_argument("--sortie")
    s.set_defaults(f=cmd_controler)
    for nom, f, aide in (("recalculer", cmd_recalculer, "recalcule les états dérivés"), ("migrer", cmd_migrer, "migre une fiche ancienne")):
        s = sp.add_parser(nom, help=aide)
        s.add_argument("fiche")
        s.add_argument("--profil")
        s.add_argument("--sortie")
        s.set_defaults(f=f)
    s = sp.add_parser("valider", help="schéma et invariants")
    s.add_argument("fichiers", nargs="+")
    s.set_defaults(f=cmd_valider)
    s = sp.add_parser("publier", help="export public JSON et HTML dans un dossier neuf")
    s.add_argument("fiche")
    s.add_argument("--profil")
    s.add_argument("--racine", default="expert-faune-sortie")
    s.add_argument("--nom", required=True)
    s.set_defaults(f=cmd_publier)
    s = sp.add_parser("rendre", help="page HTML d'un export public")
    s.add_argument("fiche")
    s.add_argument("-o", "--sortie", required=True)
    s.set_defaults(f=cmd_rendre)
    s = sp.add_parser("journal", help="journal des usages (outil de l'utilisateur)")
    s.add_argument("action", choices=["ajouter", "cumul"])
    s.add_argument("--journal", required=True)
    s.add_argument("--fiche")
    s.add_argument("--profil")
    s.set_defaults(f=cmd_journal)
    s = sp.add_parser("registre", help="valide le registre des ressources")
    s.add_argument("--chemin")
    s.set_defaults(f=cmd_registre)
    return p


def main(argv: list[str] | None = None) -> int:
    a = analyseur().parse_args(argv)
    try:
        return int(a.f(a))
    except ErreurExpertFaune as e:
        print(f"✘ {type(e).__name__} : {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
