"""Les choix du joueur sur son PC, et la liste « Tout est prêt ? » de la page.

Les choix vivent dans donnees/reglages.json : une mise à jour remplace config.toml, jamais ce fichier.
"""
import json
import os
import re
from pathlib import Path

import coach
import direct
import langue

FICHIER = coach.DONNEES / "reglages.json"
JEU = "1422450"  # Deadlock, dans Steam
HEROS_MAX = 3


def valides(brut):
    """Seulement les choix connus et bien formés."""
    brut, choix = brut if isinstance(brut, dict) else {}, {}
    if isinstance(brut.get("popup"), bool):
        choix["popup"] = brut["popup"]
    if brut.get("cote") in ("droite", "gauche"):
        choix["cote"] = brut["cote"]
    if brut.get("langue") in langue.LANGUES:
        choix["langue"] = brut["langue"]
    if type(brut.get("duree")) is int and 5 <= brut["duree"] <= 60:
        choix["duree"] = brut["duree"]
    if type(brut.get("compte")) is int and brut["compte"] > 0:
        choix["compte"] = brut["compte"]
    heros = brut.get("heros")
    if isinstance(heros, list) and all(isinstance(h, str) and 0 < len(h) <= 40 for h in heros):
        if heros := list(dict.fromkeys(heros))[:HEROS_MAX]:
            choix["heros"] = heros
    return choix


def lire(fichier=None):
    try:
        return valides(json.loads((fichier or FICHIER).read_text("utf-8")))
    except (OSError, ValueError):
        return {}


def ecrire(choix, fichier=None):
    fichier = fichier or FICHIER
    fichier.parent.mkdir(parents=True, exist_ok=True)
    provisoire = fichier.with_name(fichier.name + ".tmp")
    provisoire.write_text(json.dumps(valides(choix), ensure_ascii=False, indent=1), "utf-8")
    os.replace(provisoire, fichier)


def appliquer(config, choix):
    """Les choix passent devant config.toml. Le même dictionnaire est gardé : le direct le lit aussi."""
    choix, d = valides(choix), config.setdefault("direct", {})
    d |= {k: choix[k] for k in ("popup", "cote", "duree", "langue") if k in choix}
    if "heros" in choix:
        config["heros"] = choix["heros"]
    if "compte" in choix:
        config.setdefault("compagnon", {})["compte"] = choix["compte"]
    return config


def depuis_config(config):
    """Les choix faits autrefois dans config.toml, avant qu'une mise à jour ne le remplace."""
    return valides({**config.get("direct", {}), "heros": config.get("heros"),
                    "compte": config.get("compagnon", {}).get("compte")})


# ---------------------------------------------------------------- tout est prêt ?

def _texte(fichier):
    try:
        return Path(fichier).read_text("utf-8", errors="replace")
    except OSError:
        return ""


def options_de_lancement(vdf, jeu=JEU):
    """Ce que le joueur a écrit dans les options de lancement de Deadlock. None si Steam n'en dit rien."""
    for m in re.finditer(rf'"{jeu}"\s*\{{', vdf):
        niveau, i = 1, m.end()
        for p in re.finditer(r'"(?:\\.|[^"\\])*"|[{}]', vdf[i:]):  # les accolades écrites entre guillemets ne comptent pas
            niveau += {"{": 1, "}": -1}.get(p[0], 0)
            if not niveau:
                bloc = vdf[i:i + p.start()]
                break
        else:
            bloc = vdf[i:]
        if o := re.search(r'"LaunchOptions"\s*"((?:\\.|[^"\\])*)"', bloc):
            return o[1]
    return None


def option_ecrite(steam, compte):
    vdf = _texte(Path(steam) / "userdata" / str(compte or 0) / "config" / "localconfig.vdf") if steam else ""
    return "-condebug" in (options_de_lancement(vdf) or "").lower().split()


def plein_ecran(video):
    """Vrai : plein écran exclusif. Faux : fenêtré. None : le fichier du jeu ne le dit pas."""
    lu = dict(re.findall(r'"setting\.(\w+)"\s*"([^"]*)"', video))
    if "fullscreen" not in lu:
        return None
    return lu["fullscreen"] == "1" and lu.get("coop_fullscreen") != "1"


def controles(steam, compte, parties):
    """Les étapes avant la première partie. etat : ok, faire (il manque quelque chose) ou voir (à vérifier soi-même)."""
    def ligne(nom, etat, texte, **reste):
        return {"nom": nom, "etat": etat, "texte": texte, **reste}

    if not steam:
        return [ligne("Steam", "faire", "Steam est introuvable sur ce PC. Lance-le une fois, puis attends quelques secondes.")]
    liste = [ligne("Steam", "ok", "Trouvé.")]
    liste.append(ligne("Ton compte", "ok", f"Trouvé, {parties} parties lues." if parties > 1 else "Trouvé. Tes parties arrivent.") if compte else
                 ligne("Ton compte", "faire", "Connecte-toi à Steam : je reconnais ton compte tout seul."))
    journal = direct.trouver_journal(steam)
    if not journal:
        return [*liste, ligne("Deadlock", "faire", "Le jeu n'est pas installé sur ce PC, ou je ne le trouve pas.")]
    liste.append(ligne("Deadlock", "ok", "Trouvé."))
    ecrite = option_ecrite(steam, compte)
    if ecrite and journal.exists():
        liste.append(ligne("Le journal du jeu", "ok", "L'option -condebug est en place."))
    elif ecrite:
        liste.append(ligne("Le journal du jeu", "faire", "L'option -condebug est en place. Lance Deadlock une fois, et ce sera bon."))
    else:
        liste.append(ligne("Le journal du jeu", "faire", "Dans Steam, propriétés de Deadlock, « Options de lancement », écris -condebug. "
                           "Sans ça, pas de pop-up pendant la partie. Steam ne l'enregistre parfois qu'en se fermant.", copier="-condebug", lien=f"steam://gameproperties/{JEU}"))
    exclusif = plein_ecran(_texte(journal.parent / "cfg" / "video.txt"))
    liste.append(ligne("L'affichage", "ok", "Le jeu n'est pas en plein écran exclusif : la pop-up peut passer devant.") if exclusif is False else
                 ligne("L'affichage", "faire" if exclusif else "voir", "Dans Deadlock, options vidéo, choisis « fenêtré sans bordure ». En plein écran exclusif, la pop-up reste cachée derrière le jeu."))
    return liste
