"""Erreurs explicites : aucune ne doit pouvoir passer pour un succès."""


class ErreurExpertFaune(Exception):
    """Erreur de base du skill."""


class ErreurConfiguration(ErreurExpertFaune):
    """Registre, profil ou fichier de configuration invalide ou illisible."""


class ErreurValidation(ErreurExpertFaune):
    """Document non conforme à son schéma ou à un invariant."""


class ErreurDependance(ErreurExpertFaune):
    """Dépendance obligatoire absente (par exemple ``jsonschema``)."""


class ErreurFichier(ErreurExpertFaune):
    """Écriture refusée (lien symbolique, chemin hors du dossier prévu, fichier d'entrée…)."""


class ErreurReseau(ErreurExpertFaune):
    """Base des erreurs réseau, classées pour ne jamais confondre panne, limitation, refus et absence."""

    def __init__(self, message: str, url: str | None = None) -> None:
        super().__init__(message)
        self.url = url


class Panne(ErreurReseau):
    """Erreur passagère : délai dépassé, connexion impossible, erreur 5xx."""


class Limitation(ErreurReseau):
    """Quota ou limitation de débit (429) ; ``retry_after`` en secondes si le serveur l'indique."""

    def __init__(self, message: str, url: str | None = None, retry_after: float | None = None) -> None:
        super().__init__(message, url)
        self.retry_after = retry_after


class Refus(ErreurReseau):
    """Accès refusé (401, 403, protection anti-robots) : ne jamais contourner."""


class Absence(ErreurReseau):
    """Ressource inexistante (404, 410)."""


class Interdit(ErreurReseau):
    """Requête bloquée par le skill lui-même (protocole, destination interne, taille, type)."""
