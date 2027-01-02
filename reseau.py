"""Les certificats des sites, sur Windows.

Python lit les certificats rangés dans Windows, avec deux défauts : il s'arrête sur un vieux certificat périmé même si un
autre chemin est bon, et il ne fait pas venir une racine absente, que Windows ne range qu'au premier besoin. Quand un site
change d'autorité (GitHub, fin décembre 2026), il peut donc le refuser à tort : « certificate has expired ».
Remède, après un refus seulement : une visite avec le curl de Windows, qui fait venir la racine, puis un second essai sans
les certificats périmés. La vérification n'est jamais coupée : un mauvais certificat reste refusé.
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
ATTENTE = 600  # secondes avant de refaire la visite du même site
verrou, visites = threading.Lock(), {}


def visiter(site):
    """Seul le nom du site est envoyé, pas l'adresse demandée."""
    with verrou:
        if time.monotonic() - visites.get(site, -ATTENTE) < ATTENTE:
            return
        visites[site] = time.monotonic()
        try:
            # best-effort : comme un navigateur, accepte que la liste des certificats révoqués soit injoignable
            subprocess.run([str(CURL), "-sS", "--ssl-revoke-best-effort", "--max-time", "20", "-o", "NUL", f"https://{site}/"],
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError):
            pass  # le second essai dira si ça suffit


def valable(der):
    """Vrai pour le certificat d'une autorité, à une date où il vaut."""
    seul = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        seul.load_verify_locations(cadata=der)
        return any(ssl.cert_time_to_seconds(c["notBefore"]) <= time.time() <= ssl.cert_time_to_seconds(c["notAfter"]) for c in seul.get_ca_certs())
    except (ssl.SSLError, ValueError):
        return False


def contexte():
    """Le contexte habituel de Python (certificat et nom du site vérifiés), sans les certificats périmés de Windows."""
    bons = {der for magasin in ("CA", "ROOT") for der, sorte, usages in ssl.enum_certificates(magasin)
            if sorte == "x509_asn" and (usages is True or ssl.Purpose.SERVER_AUTH.oid in usages) and valable(der)}
    return ssl.create_default_context(cadata=b"".join(bons)) if bons else ssl.create_default_context()


class Https(urllib.request.HTTPSHandler):
    def __init__(self):
        super().__init__()
        self.actuel = urllib.request.HTTPSHandler()

    def https_open(self, demande):
        try:
            return self.actuel.https_open(demande)
        except urllib.error.URLError as e:
            if not isinstance(e.reason, ssl.SSLCertVerificationError):
                raise
        visiter(urllib.parse.urlsplit(demande.full_url).netloc)
        self.actuel = urllib.request.HTTPSHandler(context=contexte())
        return self.actuel.https_open(demande)


def preparer():
    """À appeler une fois au lancement : vaut ensuite pour tous les urlopen du programme."""
    if os.name == "nt":
        urllib.request.install_opener(urllib.request.build_opener(Https()))
