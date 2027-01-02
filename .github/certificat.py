"""Un PC à qui il manque le certificat racine d'un site, et qui en garde un vieux, périmé. Lancé par windows.yml, jamais sur ton PC."""
import socket
import ssl
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")


def ps(script):
    r = subprocess.run(["pwsh", "-NoProfile", "-Command", script], capture_output=True, text=True, errors="replace")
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


import os
SITES = ["https://github.com/pe4kk/unlock/archive/refs/heads/main.zip", "https://raw.githubusercontent.com/pe4kk/unlock/main/README.md", "https://api.deadlock-api.com/v1/assets/heroes", "https://letsencrypt.org/"]
print(sys.version, ssl.get_default_verify_paths())
os.environ["SSL_CERT_FILE"] = os.environ["SSL_CERT_DIR"] = r"C:\absent"  # Git en installe, un PC de joueur n'en a pas
VIEUX = ["isrg-root-x1-cross-signed", "isrg-root-x2-cross-signed", "lets-encrypt-r3"]
for v in VIEUX:
    for base in ("https://raw.githubusercontent.com/letsencrypt/website/main/static/certs/", "https://letsencrypt.org/certs/"):
        r = subprocess.run(["curl.exe", "-sSfL", base + v + ".pem"], capture_output=True)
        if r.returncode == 0:
            open(v + ".pem", "wb").write(r.stdout)
            break
    else:
        print("introuvable", v, r.stderr)
ps("reg query HKLM\\SOFTWARE\\Policies\\Microsoft\\SystemCertificates\\AuthRoot; reg query HKLM\\SOFTWARE\\Microsoft\\SystemCertificates\\AuthRoot\\AutoUpdate")
LISTE = "Get-ChildItem Cert:\\LocalMachine\\Root,Cert:\\LocalMachine\\AuthRoot,Cert:\\LocalMachine\\CA | ? {($_.Subject+$_.Issuer) -match 'ISRG|Let.s Encrypt|DST'}"
VOIR = " | % {$_.PSParentPath.Split(':')[-1]+' '+$_.Subject+' <- '+$_.Issuer+' '+$_.NotAfter}"
ps("reg delete HKLM\\SOFTWARE\\Policies\\Microsoft\\SystemCertificates\\AuthRoot /v DisableRootAutoUpdate /f")
print("avant", [essai(u) for u in SITES])
for v in [None, *VIEUX]:
    print("=======", v)
    ps(LISTE + " | Remove-Item -Force")
    if v:
        ps(f"certutil -addstore CA {v}.pem")
    ps(LISTE + VOIR)
    print("python", [essai(u) for u in SITES])
    for u in SITES[:2]:
        r = subprocess.run(["curl.exe", "-sS", "--ssl-revoke-best-effort", "-o", "NUL", "-w", "%{http_code}", u], capture_output=True, text=True)
        print("curl", u, r.stdout, r.stderr[:150], "puis python :", essai(u))
    ps(LISTE + VOIR)
