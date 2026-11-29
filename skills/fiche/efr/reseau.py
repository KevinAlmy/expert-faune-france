"""Accès réseau sûr et poli.

- HTTPS uniquement ; destinations internes refusées (adresses privées, de bouclage,
  lien-local, réservées) pour éviter qu'une URL issue d'une source ne vise le réseau local
  quand le skill tourne sur un serveur ;
- redirections suivies à la main (5 au plus), chacune revérifiée ;
- délai, taille maximale et types de contenu bornés ;
- User-Agent descriptif avec contact ; une requête à la fois par hôte avec un intervalle minimal ;
- 429/503 et ``Retry-After`` respectés (une nouvelle tentative au plus, si le délai est raisonnable) ;
- erreurs classées : ``Panne``, ``Limitation``, ``Refus``, ``Absence``, ``Interdit`` ;
- aucun contournement : un refus (401, 403, page de vérification anti-robots) est rendu tel quel.
Le contenu reçu est une donnée non fiable : il n'est jamais exécuté ni interprété comme instruction.
"""

from __future__ import annotations

import ipaddress
import socket
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from email.message import Message
from urllib.parse import urljoin, urlsplit

from .erreurs import Absence, Interdit, Limitation, Panne, Refus

AGENT = "ExpertFauneFranceBot/0.2 (+https://github.com/KevinAlmy/expert-faune-france)"
TAILLE_MAX = 25 * 1024 * 1024
DELAI = 30.0
INTERVALLE_MIN = 1.0
ATTENTE_MAX_RETRY_AFTER = 30.0
_dernier: dict[str, float] = {}
_verrou = threading.Lock()


@dataclass
class Reponse:
    url: str
    statut: int
    entetes: Message
    contenu: bytes

    def texte(self) -> str:
        return self.contenu.decode(self.entetes.get_content_charset() or "utf-8", errors="replace")


def _adresse_publique(hote: str) -> bool:
    try:
        infos = socket.getaddrinfo(hote, 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return True  # résolution déléguée au mandataire éventuel ; l'échec sera une panne
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            return False
    return True


def verifier_url(url: str) -> str:
    """Refuse tout ce qui n'est pas une URL HTTPS vers un hôte public."""
    p = urlsplit(url)
    if p.scheme != "https":
        raise Interdit(f"protocole refusé ({p.scheme or 'absent'}) : HTTPS obligatoire", url)
    if not p.hostname or p.username or p.password:
        raise Interdit("URL invalide ou avec identifiants", url)
    try:
        ip = ipaddress.ip_address(p.hostname)
        if not ip.is_global:
            raise Interdit("destination interne refusée", url)
    except ValueError:
        if p.hostname.endswith((".local", ".internal", ".localhost")) or p.hostname == "localhost" or not _adresse_publique(p.hostname):
            raise Interdit("destination interne refusée", url) from None
    return url


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_ouvreur = urllib.request.build_opener(_SansRedirection)


def _politesse(hote: str) -> None:
    with _verrou:
        attente = _dernier.get(hote, 0) + INTERVALLE_MIN - time.monotonic()
        if attente > 0:
            time.sleep(attente)
        _dernier[hote] = time.monotonic()


def obtenir(url: str, types: tuple[str, ...] | None = None, taille_max: int = TAILLE_MAX, plage: str | None = None) -> Reponse:
    """GET sûr. ``types`` : préfixes de Content-Type acceptés (par exemple ``("application/json",)``)."""
    courant = verifier_url(url)
    reessaye = False
    for _ in range(6):
        hote = urlsplit(courant).hostname or ""
        _politesse(hote)
        entetes = {"User-Agent": AGENT, "Accept-Encoding": "identity"}
        if plage:
            entetes["Range"] = plage
        requete = urllib.request.Request(courant, headers=entetes)  # noqa: S310 - HTTPS et hôte public vérifiés par verifier_url
        try:
            with _ouvreur.open(requete, timeout=DELAI) as r:
                longueur = r.headers.get("Content-Length")
                if longueur and longueur.isdigit() and int(longueur) > taille_max:
                    raise Interdit(f"contenu trop volumineux ({longueur} octets)", courant)
                if types and not any((r.headers.get_content_type() or "").startswith(t) for t in types):
                    raise Interdit(f"type de contenu refusé ({r.headers.get_content_type()})", courant)
                contenu = r.read(taille_max + 1)
                if len(contenu) > taille_max:
                    raise Interdit("contenu trop volumineux", courant)
                return Reponse(courant, r.status, r.headers, contenu)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                cible = e.headers.get("Location")
                if not cible:
                    raise Panne("redirection sans destination", courant) from e
                courant = verifier_url(urljoin(courant, cible))
                continue
            if e.code in (429, 503):
                ra = e.headers.get("Retry-After")
                delai = float(ra) if ra and ra.isdigit() else None
                if delai is not None and delai <= ATTENTE_MAX_RETRY_AFTER and not reessaye:
                    time.sleep(delai)
                    reessaye = True
                    continue
                raise Limitation(f"limitation du serveur (HTTP {e.code})", courant, delai) from e
            if e.code in (401, 403, 451):
                raise Refus(f"accès refusé (HTTP {e.code}) : non contourné", courant) from e
            if e.code in (404, 410):
                raise Absence(f"ressource absente (HTTP {e.code})", courant) from e
            if 500 <= e.code < 600:
                raise Panne(f"erreur du serveur (HTTP {e.code})", courant) from e
            raise Refus(f"réponse inattendue (HTTP {e.code})", courant) from e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            raise Panne(f"connexion impossible : {getattr(e, 'reason', e)}", courant) from e
    raise Interdit("trop de redirections", url)
