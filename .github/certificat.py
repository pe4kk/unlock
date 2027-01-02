"""Un PC à qui il manque la racine du certificat de GitHub et qui en garde une périmée. Lancé par windows.yml, jamais sur ton PC."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SITE = "https://letsencrypt.org/"  # même autorité que GitHub depuis le 28/12/2026, et elle n'en changera pas
VIEUX = ("isrg-root-x1-cross-signed", "isrg-root-x2-cross-signed")
RACINES = ("Get-ChildItem Cert:\\LocalMachine\\Root,Cert:\\LocalMachine\\AuthRoot,Cert:\\LocalMachine\\CA"
           " | ? {($_.Subject+$_.Issuer) -match 'ISRG|DST Root'}")
ici = Path(tempfile.mkdtemp())
# Git range ses propres certificats là où Python regarde aussi : un PC de joueur n'en a pas.
SANS_GIT = {**os.environ, "SSL_CERT_FILE": str(ici / "absent"), "SSL_CERT_DIR": str(ici / "absent")}
rates = []


def ps(script):
    print(subprocess.run(["pwsh", "-NoProfile", "-Command", script], capture_output=True, text=True, errors="replace").stdout.strip()[:3000], flush=True)


def python(avant="", site=SITE):
    """Dans un nouveau Python à chaque fois : il ne relit pas les certificats en cours de route."""
    r = subprocess.run([sys.executable, "-c", f"import urllib.request as u\n{avant}\nprint(u.urlopen('{site}', timeout=30).status)"],
                       env=SANS_GIT, capture_output=True, text=True, errors="replace")
    return (r.stdout or r.stderr).strip().split("\n")[-1]


def dire(nom, ok, detail):
    print(("OK    " if ok else "RATE  ") + nom, detail, flush=True)
    if not ok:
        rates.append(nom)


for v in VIEUX:
    subprocess.run(["curl.exe", "-sSfL", "-o", str(ici / f"{v}.pem"), f"https://letsencrypt.org/certs/{v}.pem"], check=True)
# Le PC d'essai refuse de ranger les racines tout seul ; celui d'un joueur le fait.
ps("reg delete HKLM\\SOFTWARE\\Policies\\Microsoft\\SystemCertificates\\AuthRoot /v DisableRootAutoUpdate /f")
for v in VIEUX:
    print("---", v)
    for _ in range(2):  # une racine rangée à deux endroits résiste au premier passage
        ps(RACINES + " | Remove-Item -Force -ErrorAction SilentlyContinue")
    ps(f"certutil -addstore CA '{ici / v}.pem'")
    ps(RACINES + " | % {$_.Subject+' <- '+$_.Issuer+' '+$_.NotAfter}")
    r = python()
    dire("sans reseau.py, Python refuse", "certificate has expired" in r, r)
    r = python("import reseau; reseau.preparer()")
    dire("avec reseau.py, ça passe", r == "200", r)
    ps(RACINES + " | % {$_.Subject+' <- '+$_.Issuer+' '+$_.NotAfter}")
for mauvais in ("expired", "self-signed", "wrong.host"):
    r = python("import reseau; reseau.preparer()", f"https://{mauvais}.badssl.com/")
    dire(f"un vrai mauvais certificat reste refusé ({mauvais})", r != "200", r)
seul = ici / "seul"
seul.mkdir()
(seul / "installer.bat").write_bytes(Path("installer.bat").read_bytes())
r = subprocess.run("installer.bat", cwd=seul, env=SANS_GIT, input="\r\n" * 5, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
print(r.stdout[-1500:], r.stderr[-1500:])
dire("installer.bat sur ce PC", r.returncode == 0 and "Traceback" not in r.stderr, r.returncode)
journal = Path.home() / "DeadlockCoach/donnees/journal.txt"
print("--- journal.txt\n" + (journal.read_text("utf-8")[-1500:] if journal.exists() else "absent"))
print("RATÉS :", rates or "aucun")
sys.exit(bool(rates))
