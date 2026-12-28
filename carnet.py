"""Le carnet : toutes les notes prises dans les vidéos, telles quelles, pour la page.

    notes/carnet.json        la liste des vidéos regardées (écrite par nuage.py)
    notes/videos/<id>.json   une vidéo et ses notes
    notes/anglais/<id>.json  l'anglais de ces notes : {"texte français": "texte anglais"} (écrit par traduction.py)

Sur le PC, ces fichiers sont copiés dans les données d'Unlock : le carnet s'ouvre même sans Internet.
"""
import hashlib
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request

import langue

EN_LIGNE = "https://raw.githubusercontent.com/pe4kk/unlock/main/notes/"
TAILLE = 3_000_000  # octets
IDENTIFIANT = r"[A-Za-z0-9_-]{11}"
TEXTES = ("heros", "theme", "phase", "etat", "situation", "conseil", "details", "pourquoi", "erreur", "passage", "vu")


def entree(contenu):
    """Une vidéo dans la liste. L'empreinte change dès qu'une note change."""
    v, themes = contenu["video"], {}
    for f in contenu["fiches"]:
        if f.get("theme"):
            themes[f["theme"]] = themes.get(f["theme"], 0) + 1
    brut = json.dumps(contenu, ensure_ascii=False, sort_keys=True).encode()
    return {"id": v["id"], "titre": v.get("titre") or v["id"], "chaine": v.get("chaine") or "",
            "publiee": v.get("publiee") or "", "duree": v.get("duree"), "vu": v.get("vu_jusqua") or 0,
            "statut": v.get("statut") or "a_voir", "notes": len(contenu["fiches"]),
            "themes": sorted(themes, key=lambda t: (-themes[t], t))[:3], "empreinte": hashlib.sha1(brut).hexdigest()[:12]}


def ecrire(chemin, contenu):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    provisoire = chemin.with_name(chemin.name + ".tmp")
    provisoire.write_text(json.dumps(contenu, ensure_ascii=False), encoding="utf-8")
    os.replace(provisoire, chemin)


# ---------------------------------------------------------------- lecture prudente

def _texte(objet, champ):
    t = objet.get(champ)
    return t[:4000] if isinstance(t, str) else ""


def _nombre(n, maximum=360_000):
    return n if type(n) is int and 0 <= n <= maximum else None


def _identifiant(v):
    if not isinstance(v, dict) or not re.fullmatch(IDENTIFIANT, str(v.get("id"))):
        raise ValueError("identifiant de vidéo invalide")
    return v["id"]


def liste_valide(brut):
    """La liste, réduite aux champs attendus. Lève ValueError si sa forme est fausse."""
    liste = json.loads(brut)
    if not isinstance(liste, list) or len(liste) > 2000:
        raise ValueError("liste de vidéos invalide")
    return [{"id": _identifiant(e), **{k: _texte(e, k) for k in ("titre", "chaine", "publiee", "statut", "empreinte")},
             "duree": _nombre(e.get("duree")), "vu": _nombre(e.get("vu")) or 0, "notes": _nombre(e.get("notes")) or 0,
             "themes": [t for t in e.get("themes") or [] if isinstance(t, str)][:3]} for e in liste]


def video_valide(contenu):
    """Une vidéo et ses notes, réduites à ce que la page affiche."""
    if not isinstance(contenu, dict) or not isinstance(contenu.get("fiches"), list):
        raise ValueError("notes invalides")
    v, resumes = contenu.get("video"), []
    identifiant = _identifiant(v)
    for r in v.get("resumes") if isinstance(v.get("resumes"), list) else []:
        if isinstance(r, dict) and _nombre(r.get("debut")) is not None and _nombre(r.get("fin")) is not None:
            resumes.append({"debut": r["debut"], "fin": r["fin"], "resume": _texte(r, "resume"),
                            "deroule": [{"minute": x["minute"], "quoi": _texte(x, "quoi")} for x in r.get("deroule") or []
                                        if isinstance(x, dict) and re.fullmatch(r"\d{1,3}(:\d\d){1,2}", _texte(x, "minute"))]})
    return {"video": {"id": identifiant, **{k: _texte(v, k) for k in ("titre", "chaine", "publiee", "statut")},
                      "duree": _nombre(v.get("duree")), "vu_jusqua": _nombre(v.get("vu_jusqua")) or 0, "resumes": resumes},
            "fiches": [{**{k: _texte(f, k) for k in TEXTES}, "seconde": f["seconde"], "importance": _nombre(f.get("importance"), 3) or 2}
                       for f in contenu["fiches"] if isinstance(f, dict) and _nombre(f.get("seconde")) is not None and _texte(f, "conseil")]}


def lire(dossiers, video=None, anglais=False):
    """Le contenu du premier de ces dossiers qui a la liste, les notes d'une vidéo, ou leur anglais. None s'il n'y a rien."""
    for d in dossiers:
        try:
            return (d / ("anglais" if anglais else "videos") / f"{video}.json" if video else d / "carnet.json").read_bytes()
        except OSError:
            continue
    return None


# ---------------------------------------------------------------- copie sur le PC

def _telecharger(nom):
    with urllib.request.urlopen(EN_LIGNE + nom, timeout=20) as r:
        brut = r.read(TAILLE + 1)
    if len(brut) > TAILLE:
        raise ValueError("fichier trop gros")
    return brut


def telecharger(dossier):
    """Copie ce qui a changé. Renvoie vrai si tout est à jour. Au moindre doute, les notes en place restent."""
    try:
        nouvelles = liste_valide(_telecharger("carnet.json"))
        anciennes = {e["id"]: e for e in liste_valide(lire([dossier]) or b"[]")}
    except (OSError, ValueError, RecursionError, http.client.HTTPException) as e:
        print(f"Carnet non téléchargé : {type(e).__name__} {e}")
        return False
    gardees, complet, reseau = [], True, True
    for e in nouvelles:
        fichier = dossier / "videos" / f"{e['id']}.json"
        if e["notes"] and (anciennes.get(e["id"]) != e or not fichier.exists()):
            try:
                if not reseau:
                    raise ValueError("connexion perdue")
                contenu = json.loads(_telecharger(f"videos/{e['id']}.json"))
                propre = video_valide(contenu)
                if entree(contenu)["empreinte"] != e["empreinte"]:
                    raise ValueError("la liste et les notes ne vont pas encore ensemble")
                ecrire(fichier, propre)
                (dossier / "anglais" / fichier.name).unlink(missing_ok=True)  # à reprendre avec les nouvelles notes
            except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, http.client.HTTPException) as x:
                if reseau:
                    print(f"Notes de {e['id']} non téléchargées : {type(x).__name__} {x}")
                reseau = reseau and (isinstance(x, urllib.error.HTTPError) or not isinstance(x, (OSError, http.client.HTTPException)))
                complet, e = False, anciennes.get(e["id"]) if fichier.exists() else None
        if e:
            gardees.append(e)
            if e["notes"] and reseau and not (dossier / "anglais" / fichier.name).exists():
                try:
                    ecrire(dossier / "anglais" / fichier.name, langue.valide(_telecharger(f"anglais/{fichier.name}")))
                except (OSError, ValueError, RecursionError, http.client.HTTPException):
                    pass  # pas encore traduite : les notes restent en français
    if gardees:
        ecrire(dossier / "carnet.json", gardees)
    return complet


def tourner(dossier):
    """Quelques fois par jour, dans son propre fil : l'analyse des parties n'attend pas."""
    while True:
        try:
            complet = telecharger(dossier)
        except Exception as e:  # disque plein, par exemple : le reste d'Unlock continue
            print(f"Carnet non mis à jour : {type(e).__name__} {e}")
            complet = False
        time.sleep(6 * 3600 if complet else 600)
