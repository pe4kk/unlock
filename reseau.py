"""Les certificats des sites, sur Windows.

Python lit les certificats rangés dans Windows, avec deux défauts : il s'arrête sur un vieux certificat périmé même si un
autre chemin est bon, et il ne fait pas venir une racine absente, que Windows ne range qu'au premier besoin. Quand un site
change d'autorité (GitHub, fin décembre 2026), il peut donc le refuser à tort : « certificate has expired ».
Remède, après un refus seulement : demander à Windows s'il accepte ce site et par quelle racine, puis un second essai avec
cette racine et sans les certificats périmés. La vérification n'est jamais coupée : un mauvais certificat reste refusé.
"""
import base64
import os
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ATTENTE = 600  # secondes avant de redemander à Windows pour le même site
# Ouvre la connexion, la referme sans rien demander, et n'écrit la racine que si Windows accepte le site sans réserve.
DEMANDE = """$ErrorActionPreference = 'Stop'
$t = New-Object Net.Sockets.TcpClient
if (-not $t.ConnectAsync($env:SITE, 443).Wait(10000)) { exit 1 }
$t.ReceiveTimeout = $t.SendTimeout = 10000
$s = New-Object Net.Security.SslStream($t.GetStream(), $false, {
  param($qui, $certificat, $chaine, $erreurs)
  if ($erreurs -ne 'None') { return $false }
  $script:racine = [Convert]::ToBase64String($chaine.ChainElements[$chaine.ChainElements.Count - 1].Certificate.RawData)
  return $true })
$s.AuthenticateAsClient($env:SITE, $null, [Security.Authentication.SslProtocols]::Tls12, $false)
$script:racine"""
verrou, demandes, racines = threading.Lock(), {}, set()


def demander_a_windows(site):
    """Retient la racine par laquelle Windows accepte ce site. Ne renvoie rien : le second essai dira si ça suffit."""
    with verrou:
        if time.monotonic() - demandes.get(site, -ATTENTE) < ATTENTE:
            return
        demandes[site] = time.monotonic()
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", DEMANDE], env={**os.environ, "SITE": site},
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=45,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if r.returncode == 0 and r.stdout.strip():
                racines.add(base64.b64decode(r.stdout.strip(), validate=True))
        except (OSError, ValueError, subprocess.SubprocessError):
            pass


def valable(der):
    """Vrai pour le certificat d'une autorité, à une date où il vaut."""
    seul = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        seul.load_verify_locations(cadata=der)
        return any(ssl.cert_time_to_seconds(c["notBefore"]) <= time.time() <= ssl.cert_time_to_seconds(c["notAfter"]) for c in seul.get_ca_certs())
    except (ssl.SSLError, ValueError):
        return False


def contexte():
    """Le contexte habituel de Python (certificat et nom du site vérifiés), sans les certificats périmés."""
    bons = {der for der in racines if valable(der)} | {
            der for magasin in ("CA", "ROOT") for der, sorte, usages in ssl.enum_certificates(magasin)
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
        demander_a_windows(urllib.parse.urlsplit(demande.full_url).hostname)
        self.actuel = urllib.request.HTTPSHandler(context=contexte())
        return self.actuel.https_open(demande)


def preparer():
    """À appeler une fois au lancement : vaut ensuite pour tous les urlopen du programme."""
    if os.name == "nt":
        urllib.request.install_opener(urllib.request.build_opener(Https()))
