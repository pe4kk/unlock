"""Les certificats des sites, sur Windows.

Python ne lit que les certificats racines déjà rangés dans Windows. Or Windows ne range une racine que le jour où l'un de
ses propres outils en a besoin. Quand un site change d'autorité (GitHub, fin décembre 2026), Python peut donc le refuser,
avec « certificate has expired » s'il reste une vieille racine, alors que tout va bien.
Remède : une visite avec le curl de Windows. Il vérifie le certificat lui-même et range la racine qui manque ; Python
réessaie ensuite une fois. La vérification n'est jamais coupée : si Windows refuse aussi, la demande échoue.
"""
import os
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CURL = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "curl.exe"
ATTENTE = 600  # secondes avant de refaire la visite d'un site que Windows refuse aussi
verrou, visites = threading.Lock(), {}


def visiter(site):
    """Vrai si Windows accepte le certificat de ce site. Seul le nom du site est envoyé, pas l'adresse demandée."""
    with verrou:
        quand, bon = visites.get(site, (None, False))
        if quand is None or time.monotonic() - quand > ATTENTE:
            try:
                # best-effort : comme un navigateur, accepte que la liste des certificats révoqués soit injoignable
                bon = subprocess.run([str(CURL), "-sS", "--ssl-revoke-best-effort", "--max-time", "20", "-o", "NUL", f"https://{site}/"],
                                     stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).returncode == 0
            except (OSError, subprocess.SubprocessError):
                bon = False
            visites[site] = time.monotonic(), bon
        return bon


class Https(urllib.request.HTTPSHandler):
    def __init__(self):
        super().__init__()
        self.actuel = urllib.request.HTTPSHandler()

    def https_open(self, demande):
        try:
            return self.actuel.https_open(demande)
        except urllib.error.URLError as e:
            if not isinstance(e.reason, ssl.SSLCertVerificationError) or not visiter(urllib.parse.urlsplit(demande.full_url).netloc):
                raise
        self.actuel = urllib.request.HTTPSHandler()  # relit les certificats de Windows
        return self.actuel.https_open(demande)


def preparer():
    """À appeler une fois au lancement : vaut ensuite pour tous les urlopen du programme."""
    if os.name == "nt":
        urllib.request.install_opener(urllib.request.build_opener(Https()))
