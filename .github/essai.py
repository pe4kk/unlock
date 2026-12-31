"""Le parcours d'un joueur sur un vrai Windows, avec un Steam et un Deadlock factices. Lancé par windows.yml, jamais sur ton PC."""
import base64
import ctypes
import json
import os
import subprocess
import sys
import time
import urllib.request
import winreg
from pathlib import Path

RACINE = "http://127.0.0.1:8765"
CHEZ = Path.home() / "DeadlockCoach"
SORTIE = Path("captures").resolve()
SORTIE.mkdir(exist_ok=True)
ratés = []


def dire(nom, ok, detail=""):
    print(("OK    " if ok else "RATE  ") + nom, detail, flush=True)
    if not ok:
        ratés.append(nom)


def lire(chemin):
    return json.load(urllib.request.urlopen(RACINE + chemin, timeout=20))


def appuyer(**demande):
    r = urllib.request.Request(RACINE + "/action", json.dumps(demande).encode(), {"Origin": RACINE, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))["ok"]


def vivant():
    try:
        return bool(lire("/etat.json"))
    except OSError:
        return False


def attendre(quoi, secondes=60):
    fin = time.time() + secondes
    while time.time() < fin:
        if quoi():
            return True
        time.sleep(1)
    return False


def ecran(nom):
    subprocess.run(["powershell", "-NoProfile", "-Command", "Add-Type -A System.Windows.Forms,System.Drawing;$b=[Windows.Forms.Screen]::PrimaryScreen.Bounds;"
                    "$i=New-Object Drawing.Bitmap $b.Width,$b.Height;[Drawing.Graphics]::FromImage($i).CopyFromScreen(0,0,0,0,$i.Size);"
                    f"$i.Save('{SORTIE / (nom + '.jpg')}',[Drawing.Imaging.ImageFormat]::Jpeg)"], check=False)
    print(f"IMAGE {nom} " + base64.b64encode((SORTIE / (nom + ".jpg")).read_bytes()).decode(), flush=True)  # se lit aussi dans le journal de l'essai


def steam_factice():
    steam = Path("steam").resolve()
    jeu, compte = steam / "steamapps/common/Deadlock/game/citadel", steam / "userdata/1/config"
    (jeu / "cfg").mkdir(parents=True, exist_ok=True)
    compte.mkdir(parents=True, exist_ok=True)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
        winreg.SetValueEx(k, "SteamPath", 0, winreg.REG_SZ, steam.as_posix())
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam\ActiveProcess") as k:
        winreg.SetValueEx(k, "ActiveUser", 0, winreg.REG_DWORD, 1)
    return jeu, compte


def lancer(commande, dossier, secondes=300):
    r = subprocess.run(commande, cwd=dossier, input="\r\n" * 5, text=True, capture_output=True, encoding="utf-8", errors="replace", timeout=secondes, shell=True)
    print(r.stdout[-2500:], r.stderr[-1500:], flush=True)
    return r.returncode


def principal():
    seul = Path("Téléchargements de Léo").resolve()  # un accent et des espaces, comme dans la vraie vie
    seul.mkdir(exist_ok=True)
    (seul / "installer.bat").write_bytes(Path("installer.bat").read_bytes())
    dire("installation avec le seul fichier installer.bat", lancer("installer.bat", seul) == 0)
    dire("la page répond", attendre(vivant))
    dire("sans Steam, la page le dit", "Steam" in lire("/pc.json")["controles"][0]["nom"] and lire("/pc.json")["controles"][0]["etat"] == "faire")
    bureau = Path(os.path.expandvars(r"%USERPROFILE%\Desktop"))
    dire("icône sur le bureau", (bureau / "Unlock.lnk").exists(), [f.name for f in bureau.glob("*.lnk")])
    demarrage = Path(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"))
    dire("démarre avec Windows", (demarrage / "Unlock.lnk").exists())

    jeu, compte = steam_factice()
    etats = lambda: [c["etat"] for c in lire("/pc.json")["controles"]]
    dire("compte Steam trouvé sans relancer", attendre(lambda: etats()[:3] == ["ok"] * 3, 30), etats())
    dire("-condebug absent : la page le dit", etats()[3:] == ["faire", "voir"], etats())
    dire("page et Paramètres sans erreur", subprocess.run(["node", ".github/captures.js", str(SORTIE), "avant"]).returncode == 0)
    (compte / "localconfig.vdf").write_text('"apps" { "1422450" { "LaunchOptions" "-condebug" } }', "utf-8")
    (jeu / "cfg/video.txt").write_text('"v" { "setting.fullscreen" "0" }', "utf-8")
    dire("-condebug écrit, jeu pas relancé : la page le dit", etats()[3] == "faire", etats())
    (jeu / "console.log").write_text("", "utf-8")
    dire("tout est prêt", etats() == ["ok"] * 5, etats())

    u = ctypes.windll.user32
    devant = u.GetForegroundWindow()
    dire("la pop-up s'affiche", appuyer(action="tester"))
    time.sleep(1)
    dire("la pop-up ne prend pas le clavier", u.GetForegroundWindow() == devant)
    ecran("popup")
    dire("régler", appuyer(action="regler", choix={"cote": "gauche", "heros": ["Haze"]}))
    time.sleep(9)
    appuyer(action="tester")
    time.sleep(1)
    ecran("popup_gauche")
    time.sleep(10)
    longue = {"titre": "31:47, tué par Mo & Krill", "sous_titre": "Sur la lane jaune, côté ennemi", "carte": [.5, .85], "sud": True, "duree": 8, "fond": str(CHEZ / "donnees/images/carte.png"),
              "points": [{"titre": "Seul contre 3 chez eux", "texte": "Compté 10 s avant ta mort. Avance seulement si un allié peut te rejoindre."}, {"titre": "12\u202f345 souls non dépensées", "texte": ""}],
              "pied": "Passer derrière ton équipe quand tes compétences sont en cooldown"}  # inventée : la plus longue, dans les deux langues
    ouvertes = [subprocess.Popen([sys.executable, str(CHEZ / "programme" / "popup.py")], stdin=subprocess.PIPE) for _ in range(2)]
    for p, langue, cote in zip(ouvertes, ("fr", "en"), ("gauche", "droite")):
        p.stdin.write(json.dumps({**longue, "langue": langue, "cote": cote}).encode())
        p.stdin.close()
    time.sleep(3)
    ecran("popup_longue")
    dire("la pop-up la plus longue, en français et en anglais", [p.wait(20) for p in ouvertes] == [0, 0])
    dire("page et Paramètres sans erreur, une fois prêt", subprocess.run(["node", ".github/captures.js", str(SORTIE), "apres"]).returncode == 0)

    dire("mise à jour", lancer(f'"{CHEZ / "programme" / "mettre-a-jour.bat"}"', CHEZ, 400) == 0)
    dire("Unlock revient après la mise à jour", attendre(vivant))
    r = lire("/pc.json")["reglages"]
    dire("les réglages survivent à la mise à jour", r["cote"] == "gauche" and r["heros"] == ["Haze"], r)
    dire("arrêter", appuyer(action="arreter") and attendre(lambda: not vivant(), 20))
    dire("relancer", bool(subprocess.Popen(["cmd", "/c", "start", "", str(bureau / "Unlock.lnk")])) and attendre(vivant))
    dire("désinstaller", lancer(f'"{CHEZ / "programme" / "desinstaller.bat"}"', CHEZ) == 0)
    dire("plus d'icône et plus rien ne tourne", not (bureau / "Unlock.lnk").exists() and not vivant())
    print("--- journal.txt\n" + (CHEZ / "donnees/journal.txt").read_text("utf-8")[-4000:])


sys.stdout.reconfigure(encoding="utf-8")
principal()
print("\nRATÉS :", ratés or "aucun")
sys.exit(bool(ratés))
