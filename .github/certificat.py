"""Un PC à qui il manque le certificat racine d'un site, et qui en garde un vieux, périmé. Lancé par windows.yml, jamais sur ton PC."""
import socket
import ssl
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")


def ps(script):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, errors="replace")
    print(r.stdout, r.stderr, flush=True)


def essai(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Unlock"}), timeout=30) as r:
            return f"ok {r.status}"
    except OSError as e:
        return str(e)


def chaine(hote):
    c = ssl.create_default_context()
    with c.wrap_socket(socket.create_connection((hote, 443), 20), server_hostname=hote) as s:
        for d in s.get_unverified_chain():
            x = ssl._ssl  # affichage seulement
            open("c.der", "wb").write(d)
            ps("$c=New-Object Security.Cryptography.X509Certificates.X509Certificate2 (Resolve-Path c.der).Path; $c.Subject+' <- '+$c.Issuer+' '+$c.NotAfter")


SITES = ["https://github.com/pe4kk/unlock/archive/refs/heads/main.zip", "https://raw.githubusercontent.com/pe4kk/unlock/main/README.md", "https://api.deadlock-api.com/v1/assets/heroes", "https://letsencrypt.org/"]
print(sys.version)
for h in ("github.com", "codeload.github.com", "raw.githubusercontent.com", "api.deadlock-api.com", "assets-bucket.deadlock-api.com"):
    print("==", h)
    chaine(h)
print("avant", [essai(u) for u in SITES])
LISTE = "Get-ChildItem Cert:\\LocalMachine\\Root,Cert:\\LocalMachine\\AuthRoot,Cert:\\LocalMachine\\CA,Cert:\\CurrentUser\\Root,Cert:\\CurrentUser\\CA | ? {($_.Subject+$_.Issuer) -match 'ISRG|Encrypt|DST'}"
ps(LISTE + " | % {$_.PSParentPath.Split(':')[-1]+' '+$_.Subject+' <- '+$_.Issuer+' '+$_.NotAfter}")
ps(LISTE + " | Remove-Item -Force")
print("sans racine", [essai(u) for u in SITES])
open("vieux.pem", "wb").write(subprocess.run(["curl.exe", "-sSf", "https://raw.githubusercontent.com/letsencrypt/website/main/static/certs/isrg-root-x1-cross-signed.pem"], capture_output=True).stdout)
ps(LISTE + " | % {'apres curl raw: '+$_.PSParentPath.Split(':')[-1]+' '+$_.Subject+' <- '+$_.Issuer}")
ps(LISTE + " | Remove-Item -Force")
ps("Import-Certificate -FilePath vieux.pem -CertStoreLocation Cert:\\LocalMachine\\CA")
print("sans racine, avec le vieux", [essai(u) for u in SITES])
for u in SITES:
    r = subprocess.run(["curl.exe", "-sS", "--ssl-revoke-best-effort", "-o", "NUL", "-w", "%{http_code}", u], capture_output=True, text=True)
    print("curl", u, r.stdout, r.stderr, "puis python :", essai(u))
ps(LISTE + " | % {$_.PSParentPath.Split(':')[-1]+' '+$_.Subject+' <- '+$_.Issuer+' '+$_.NotAfter}")
