"""Récupère les vrais modèles 3D de tes héros dans TON jeu installé, pour tes images privées. Rien n'est envoyé nulle part.
Lance `modeles-3d.bat`. L'outil Source 2 Viewer (gratuit, licence MIT) est téléchargé la première fois depuis son dépôt officiel.
Les fichiers restent dans donnees/modeles, que git ignore : les modèles appartiennent à Valve, on ne les met jamais en ligne."""
import io
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
OUTILS, SORTIE = ICI / "donnees" / "outils", ICI / "donnees" / "modeles"
OUTIL = "https://github.com/ValveResourceFormat/ValveResourceFormat/releases/latest/download/cli-windows-x64.zip"
JEU = "steam:1422450/game/citadel/pak01_dir.vpk"  # Steam sait où le jeu est installé, même sur un autre disque
HEROS = {"violet": "hero_artist", "paradox": "hero_chrono"}


class Souci(Exception):
    """Un problème expliqué en clair."""


def outil():
    exe = OUTILS / "Source2Viewer-CLI.exe"
    if not exe.exists():
        print("Je télécharge Source 2 Viewer (une seule fois)…")
        with urllib.request.urlopen(OUTIL, timeout=300) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(OUTILS)
    return exe


def lancer(exe, *options):
    r = subprocess.run([str(exe), "-i", JEU, *options], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=OUTILS, timeout=1800)
    if r.returncode:
        raise Souci("L'outil n'a pas pu lire le jeu. Vérifie que Deadlock est installé et à jour, puis relance.\n" + (r.stderr or r.stdout)[-600:])
    return r.stdout


def chemin_du_modele(fiches, heros):
    """Le modèle d'un héros, lu dans les fiches du jeu : les dossiers ne portent pas toujours son nom."""
    debut = re.search(rf"^\s*{heros}\s*=\s*$", fiches, re.M)
    modele = debut and re.search(r'm_strModelName\s*=\s*(?:\w+:)?"([^"]+)\.vmdl"', fiches[debut.end():])
    suivant = debut and re.search(r"^\s*hero_\w+\s*=\s*$", fiches[debut.end():], re.M)
    if not modele or suivant and suivant.start() < modele.start():
        raise Souci(f"Je ne trouve pas le modèle de {heros} : le jeu a dû changer.")
    return modele[1] + ".vmdl_c"


def exporter():
    exe = outil(); SORTIE.mkdir(parents=True, exist_ok=True)
    print("Je cherche les modèles dans le jeu…")
    fiches = lancer(exe, "-f", "scripts/heroes.vdata_c", "-d", "-o", "-")
    for nom, heros in HEROS.items():
        modele = chemin_du_modele(fiches, heros)
        for suite, options in (("", []), ("-animations", ["--gltf_export_animations"])):  # sans les animations, le fichier est plus facile à envoyer
            cible = SORTIE / f"{nom}{suite}.glb"
            print(f"  {cible.name}…", end=" ", flush=True)
            lancer(exe, "-f", modele, "-o", str(cible), "--gltf_export_format", "glb", "--gltf_textures_adapt", *options)
            if not cible.exists():
                raise Souci(f"L'outil n'a rien écrit pour {nom}.")
            print(f"{cible.stat().st_size / 1e6:.0f} Mo")
    return SORTIE


if __name__ == "__main__":
    try:
        dossier = exporter()
    except (Souci, OSError, subprocess.SubprocessError, zipfile.BadZipFile) as e:
        sys.exit(f"\n{e}")
    print(f"\nC'est prêt : {dossier}\nGarde ces fichiers pour toi, ne les mets pas en ligne.")
    if sys.platform == "win32":
        subprocess.Popen(["explorer", str(dossier)])
