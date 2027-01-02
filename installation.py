"""Installe, met à jour ou retire Unlock. À lancer avec installer.bat.

Tout va dans C:\\Users\\<toi>\\DeadlockCoach :
  programme   remplacé à chaque mise à jour
  donnees     ta clé, tes règles et ton historique, jamais effacés par une mise à jour
"""
import io
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import webbrowser
import zipfile
from pathlib import Path

import coach
import compagnon
import langue
import reglages
import reseau

NOM, ANCIEN_NOM = "Unlock", "Coach Deadlock"
RACINE = coach.DONNEES.parent  # garde son nom d'origine : la clé et l'historique y sont déjà
PROGRAMME = RACINE / "programme"
VERSION_EN_LIGNE = "https://github.com/pe4kk/unlock/archive/refs/heads/main.zip"
SUITES = {"fr": (" - mettre à jour", " - désinstaller"), "en": (" - update", " - uninstall")}  # les noms du menu Démarrer
FICHIERS = ("*.py", "*.html", "*.toml", "*.md", "*.bat")


def en_francais():
    """La langue choisie dans les Paramètres, sinon celle de Windows."""
    if choisie := reglages.lire().get("langue"):
        return choisie == "fr"
    try:
        import ctypes
        return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x0C
    except (AttributeError, OSError):
        return True


def dire(texte, afficher=print):
    """Un message, dans la langue du joueur."""
    return afficher(texte if en_francais() else "\n".join(langue.livre().traduire(ligne) for ligne in texte.split("\n")))


def anciens_dossiers():
    """Les copies téléchargées avant l'installation, où se trouvent déjà la clé et les règles."""
    dossiers = [coach.ICI]
    for depart in {Path.home() / "Downloads", *list(coach.ICI.parents)[1:3]}:
        for motif in ("unlock-main*", "unlock-main*/unlock-main*",
                      "random-stuff*/deadlock-coach", "random-stuff*/random-stuff*/deadlock-coach"):  # l'ancien dépôt
            dossiers += depart.glob(motif)
    return list(dict.fromkeys(dossiers))


def occupe():
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", compagnon.PORT)) == 0


def arreter():
    if not occupe():
        return
    dire("Arrêt du compagnon en cours...")
    dire("Si une ancienne fenêtre noire du compagnon est ouverte, ferme-la.")
    compagnon.ARRET.parent.mkdir(parents=True, exist_ok=True)
    limite = time.time() + 90  # il peut être au milieu d'un téléchargement
    while occupe():
        compagnon.ARRET.write_text("")  # répété : tout juste lancé, le compagnon ignore une demande plus vieille que lui
        if time.time() > limite:
            dire("Ferme l'ancienne fenêtre noire du compagnon, puis appuie sur Entrée. ", input)
            limite = time.time() + 10
        time.sleep(1)


def ps(texte):
    return "'" + str(texte).replace("'", "''") + "'"


def retirer_raccourcis(*noms):
    """Noms exacts seulement : « Unlock* » pourrait toucher un autre logiciel."""
    fichiers = ",".join(ps(nom + suite + ".lnk") for nom in noms
                        for suite in ("", *SUITES["fr"], *SUITES["en"]))
    return ("foreach ($d in 'Desktop','Startup','Programs') { foreach ($f in " + fichiers + ") { "
            "Remove-Item -LiteralPath (Join-Path ([Environment]::GetFolderPath($d)) $f) "
            "-ErrorAction SilentlyContinue } }\n")


def console():
    """Python avec sa fenêtre : Unlock tourne avec pythonw, qui n'en a pas."""
    avec = Path(sys.executable).with_name("python.exe")
    return avec if avec.exists() else Path(sys.executable)


def garder_les_choix():
    """Avant de remplacer config.toml, garde ce que le joueur y avait changé. Une seule fois."""
    if reglages.FICHIER.exists():
        return
    try:
        ancien = coach.lire_toml(PROGRAMME / "config.toml")
    except (OSError, coach.Erreur):
        ancien = {}
    reglages.ecrire(reglages.depuis_config(ancien))


def attendre(secondes=40):
    """Vrai dès que la page répond."""
    limite = time.time() + secondes
    while not occupe():
        if time.time() > limite:
            return False
        time.sleep(0.5)
    return True


def raccourcis(python):
    """Bureau, menu Démarrer et démarrage avec Windows."""
    maj, retirer = SUITES["fr" if en_francais() else "en"]
    liens = [("Desktop", NOM, python, "compagnon.py"),
             ("Startup", NOM, python, "compagnon.py --discret"),
             ("Programs", NOM, python, "compagnon.py"),
             ("Programs", NOM + maj, console(), "installation.py maj --pause"),
             ("Programs", NOM + retirer, console(), "installation.py retirer --pause")]
    script = "$ErrorActionPreference = 'Stop'; $w = New-Object -ComObject WScript.Shell\n"
    for dossier, nom, cible, options in liens:
        script += (f"$l = $w.CreateShortcut((Join-Path ([Environment]::GetFolderPath({ps(dossier)})) {ps(nom + '.lnk')}))\n"
                   f"$l.TargetPath = {ps(cible)}; $l.Arguments = {ps(options)}; "
                   f"$l.WorkingDirectory = {ps(PROGRAMME)}; $l.IconLocation = {ps(PROGRAMME / 'interface' / 'unlock.ico')}; $l.Save()\n")
    autres = [NOM + s for l in SUITES.values() for s in l if s not in (maj, retirer)]  # la langue a pu changer
    return script + retirer_raccourcis(ANCIEN_NOM, *autres)


def powershell(script):
    # Le fichier est en UTF-8 avec BOM : PowerShell 5 lit alors correctement les accents.
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "raccourcis.ps1"
        f.write_text(script, encoding="utf-8-sig")
        return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(f)]).returncode


def installer():
    dire(f"Installation de {NOM}\n")
    arreter()
    coach.recuperer_ancienne_version(anciens_dossiers())
    garder_les_choix()
    if coach.ICI != PROGRAMME.resolve():
        PROGRAMME.mkdir(parents=True, exist_ok=True)
        for motif in FICHIERS:
            for f in coach.ICI.glob(motif):
                if not f.name.startswith("cles") or f.name == "cles.exemple.toml":
                    shutil.copy2(f, PROGRAMME / f.name)
        shutil.copytree(coach.ICI / "interface", PROGRAMME / "interface", dirs_exist_ok=True)
        (PROGRAMME / "notes").mkdir(exist_ok=True)
        for nom in ("meilleurs.json", "achats.json", "reperes.json", "etude.json"):  # les repères des très bons joueurs
            shutil.copy2(coach.ICI / "notes" / nom, PROGRAMME / "notes" / nom)
    # L'ancienne version passait par une tâche planifiée : elle ferait double emploi.
    subprocess.run(["schtasks", "/Delete", "/TN", "DeadlockCoach", "/F"], capture_output=True)
    sans_fenetre = Path(sys.executable).with_name("pythonw.exe")
    python = sans_fenetre if sans_fenetre.exists() else Path(sys.executable)
    if powershell(raccourcis(python)):
        dire("Les raccourcis n'ont pas pu être créés. Tu peux lancer le coach avec lancer.bat.")
    subprocess.Popen([str(python), str(PROGRAMME / "compagnon.py")], cwd=PROGRAMME)
    if not attendre():
        raise coach.Erreur(f"Unlock est installé mais ne démarre pas. Ce qui cloche est écrit dans {coach.DONNEES / 'journal.txt'}")
    dire("\nC'est installé. La page s'ouvre dans ton navigateur.\n"
          "Ouvre les Paramètres, en haut à droite : « Tout est prêt ? » te dit s'il reste quelque chose à régler.\n"
          "Unlock se lance ensuite tout seul avec Windows.\n"
          f"Pour revoir la page : icône « {NOM} » sur ton bureau.")


def mettre_a_jour():
    dire("Téléchargement de la dernière version...")
    with urllib.request.urlopen(VERSION_EN_LIGNE, timeout=120) as r:
        archive = zipfile.ZipFile(io.BytesIO(r.read()))
    with tempfile.TemporaryDirectory() as d:
        archive.extractall(d)
        nouveau = next(Path(d).glob("*/installation.py")).parent
        dire("Vérification...")
        # Une version cassée ne remplace jamais celle qui marche.
        if subprocess.run([str(console()), "-m", "unittest", "-q"], cwd=nouveau).returncode:
            raise coach.Erreur("La nouvelle version ne passe pas ses tests. Rien n'a été changé.")
        subprocess.run([str(console()), "installation.py"], cwd=nouveau, check=True)


def desinstaller():
    arreter()
    powershell(retirer_raccourcis(NOM, ANCIEN_NOM))
    dire(f"Le coach ne se lancera plus. Pour tout effacer, y compris ton historique, "
         f"supprime le dossier {RACINE}")


if __name__ == "__main__":
    coach.sorties_utf8()
    reseau.preparer()
    if os.name != "nt":
        sys.exit("L'installation automatique est prévue pour Windows. Ailleurs : python compagnon.py")
    args = [a for a in sys.argv[1:] if a != "--pause"]
    code = 0
    try:
        {"": installer, "maj": mettre_a_jour, "retirer": desinstaller}[args[0] if args else ""]()
    except (coach.Erreur, OSError, subprocess.SubprocessError, zipfile.BadZipFile) as e:
        dire(f"Erreur : {e}")
        code = 1
    if "--pause" in sys.argv:
        dire("\nAppuie sur Entrée pour fermer cette fenêtre. ", input)
    sys.exit(code)
