"""Fichiers : écritures atomiques, dossiers d'exécution isolés, archives sûres.

- Une écriture passe par un fichier temporaire du même dossier puis ``os.replace`` : jamais
  de fichier à moitié écrit ; une cible qui est un lien symbolique est refusée.
- Une fiche fournie en entrée n'est jamais réécrite : la sortie va dans un dossier distinct.
- Un dossier de sortie existant n'est jamais vidé : chaque exécution crée un sous-dossier neuf.
- L'extraction d'archive refuse les chemins absolus, ``..``, les liens et les tailles excessives.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import os
import shutil
import stat
import tempfile
import zipfile
from collections.abc import Iterator
from pathlib import Path

from .erreurs import ErreurFichier

TAILLE_MAX_ARCHIVE = 2 * 1024**3
TAILLE_MAX_MEMBRE = 1024**3


def ecrire_atomique(chemin: Path, contenu: str | bytes, interdits: tuple[Path, ...] = ()) -> Path:
    """Écrit ``contenu`` dans ``chemin`` de façon atomique."""
    chemin = Path(chemin)
    for i in interdits:
        if i.exists() and chemin.resolve() == Path(i).resolve():
            raise ErreurFichier(f"écriture refusée : {chemin} est un fichier d'entrée")
    if chemin.is_symlink():
        raise ErreurFichier(f"écriture refusée : {chemin} est un lien symbolique")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    donnees = contenu.encode("utf-8") if isinstance(contenu, str) else contenu
    fd, tmp = tempfile.mkstemp(prefix=f".{chemin.name}.", dir=chemin.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(donnees)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, chemin)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        raise
    return chemin


def ecrire_json(chemin: Path, document: object, interdits: tuple[Path, ...] = ()) -> Path:
    return ecrire_atomique(chemin, json.dumps(document, ensure_ascii=False, indent=2) + "\n", interdits)


def lire_json(chemin: Path) -> object:
    p = Path(chemin)
    if p.is_symlink():
        raise ErreurFichier(f"lecture refusée : {p} est un lien symbolique")
    return json.loads(p.read_text(encoding="utf-8"))


def nouveau_dossier_sortie(racine: Path, nom: str) -> Path:
    """Sous-dossier neuf ``racine/nom/AAAAMMJJ-HHMMSS[-n]`` ; jamais un dossier existant."""
    base = Path(racine) / nom
    base.mkdir(parents=True, exist_ok=True)
    horodatage = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    for n in range(1000):
        cible = base / (horodatage if n == 0 else f"{horodatage}-{n}")
        try:
            cible.mkdir()
            return cible
        except FileExistsError:
            continue
    raise ErreurFichier(f"impossible de créer un dossier de sortie neuf sous {base}")


@contextlib.contextmanager
def dossier_execution(prefixe: str = "expert-faune-") -> Iterator[Path]:
    """Dossier temporaire privé (0700), toujours supprimé à la sortie."""
    d = Path(tempfile.mkdtemp(prefix=prefixe))
    os.chmod(d, stat.S_IRWXU)
    try:
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


def extraire_zip(archive: Path, destination: Path, membres: set[str] | None = None) -> list[Path]:
    """Extraction sûre : chemins relatifs uniquement, pas de lien, tailles bornées."""
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    extraits = []
    with zipfile.ZipFile(archive) as z:
        total = 0
        for info in z.infolist():
            nom = info.filename
            if membres is not None and Path(nom).name not in membres:
                continue
            if info.is_dir():
                continue
            if nom.startswith(("/", "\\")) or ".." in Path(nom).parts or ":" in nom:
                raise ErreurFichier(f"archive refusée : chemin dangereux {nom!r}")
            if stat.S_ISLNK(info.external_attr >> 16):
                raise ErreurFichier(f"archive refusée : lien symbolique {nom!r}")
            if info.file_size > TAILLE_MAX_MEMBRE:
                raise ErreurFichier(f"archive refusée : membre trop volumineux {nom!r}")
            total += info.file_size
            if total > TAILLE_MAX_ARCHIVE:
                raise ErreurFichier("archive refusée : taille totale excessive")
            cible = (destination / Path(nom).name).resolve()
            if destination not in cible.parents:
                raise ErreurFichier(f"archive refusée : sortie hors du dossier {nom!r}")
            with z.open(info) as src:
                ecrire_atomique(cible, src.read())
            extraits.append(cible)
    return extraits
