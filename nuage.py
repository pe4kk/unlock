"""Regarde les vidéos depuis une session Claude dans le cloud, sans le PC du joueur.

    python3 nuage.py               regarde ce que le quota du jour permet, pendant 9 minutes au plus. Les vidéos de la liste
                                   notées avec l'ancienne méthode sont relues d'abord
    python3 nuage.py --minutes 30  pareil, plus longtemps
    python3 nuage.py --relire <id> revoit les morceaux notés avec l'ancienne méthode, moins complète, et remplace leurs
                                   notes (identifiant ou lien YouTube). À relancer jusqu'à « tout est relu »
    python3 nuage.py --voir <id>   regarde seulement cette vidéo, avant toute relecture. À relancer jusqu'à « déjà vue »

Tout ce qui doit durer est dans notes/, car la machine est effacée après chaque session :
  etat.json          les vidéos connues et le temps déjà utilisé
  videos/<id>.json   une vidéo et ses fiches
  anglais/<id>.json  ses fiches en anglais (traduction.py)
  carnet.json        la liste des vidéos regardées, que la page affiche
  regles/            les règles, rédigées ensuite par Claude à partir des fiches
La vraie clé Gemini est ajoutée en route par le proxy : ce programme ne la voit jamais.
"""
import argparse
import json
import os
import signal
import sqlite3
import sys
import time
from contextlib import closing

import carnet
import coach
import traduction

NOTES = coach.ICI / "notes"


class Gemini(coach.Gemini):
    """Retient pourquoi Gemini a cessé de répondre, pour le résumé final."""
    panne = None

    def json(self, parties, schema):
        self.panne = None
        try:
            return super().json(parties, schema)
        except coach.Indisponible as e:
            self.panne = str(e)
            raise


# ---------------------------------------------------------------- fichiers <-> base

def lisible(valeur):
    """Une liste rangée en texte dans la base devient une vraie liste, plus facile à relire."""
    if isinstance(valeur, str) and valeur.startswith("["):
        try:
            liste = json.loads(valeur)
        except ValueError:
            return valeur
        if en_texte(liste) == valeur:  # seulement si le retour en base est exact
            return liste
    return valeur


def en_texte(valeur):
    return json.dumps(valeur, ensure_ascii=False) if isinstance(valeur, list) else valeur


def lignes(base, requete, *valeurs):
    return [{k: lisible(l[k]) for k in l.keys()} for l in base.execute(requete, valeurs)]


def inserer(base, table, ligne):
    """Ignore les colonnes que la base ne connaît pas ; celles qui manquent gardent leur défaut."""
    connues = {c["name"] for c in base.execute(f"PRAGMA table_info({table})")}
    ligne = {k: en_texte(v) for k, v in ligne.items() if k in connues}
    base.execute(f"INSERT OR REPLACE INTO {table}({','.join(ligne)}) VALUES({','.join('?' * len(ligne))})",
                 list(ligne.values()))


def reconstruire(notes):
    """Base en mémoire, refaite depuis les fichiers."""
    etat, *videos = [json.loads(f.read_text(encoding="utf-8")) if f.exists() else {} for f in
                     (notes / "etat.json", *sorted((notes / "videos").glob("*.json")))]
    base = coach.ouvrir_base(":memory:")
    for table in ("consommation", "videos"):
        for ligne in etat.get(table, []):
            inserer(base, table, ligne)
    for d in videos:
        # Fichier écrit avant etat.json : en cas d'arrêt entre les deux, c'est lui qui est à jour.
        inserer(base, "videos", d["video"])
        for fiche in d["fiches"]:
            inserer(base, "fiches", {**fiche, "video": d["video"]["id"]})
    base.commit()
    return base


def ecrire(chemin, contenu):
    """Remplace le fichier d'un seul coup, et seulement s'il change."""
    texte = json.dumps(contenu, ensure_ascii=False, indent=1) + "\n"
    if chemin.exists() and chemin.read_text(encoding="utf-8") == texte:
        return
    chemin.parent.mkdir(parents=True, exist_ok=True)
    provisoire = chemin.with_name(chemin.name + ".tmp")
    provisoire.write_text(texte, encoding="utf-8")
    os.replace(provisoire, chemin)


def sans_deroule(video):
    """Le déroulé, long, reste dans le fichier de la vidéo : inutile de le répéter dans etat.json."""
    resumes = video.get("resumes")
    if not isinstance(resumes, list):
        return video
    return {**video, "resumes": [{k: x for k, x in r.items() if k != "deroule"} for r in resumes]}


def sauver(base, notes):
    videos, liste, etat = lignes(base, "SELECT * FROM videos ORDER BY id"), [], []
    for v in videos:
        fiches = [{k: x for k, x in f.items() if k not in ("id", "video")} for f in
                  lignes(base, "SELECT * FROM fiches WHERE video=? ORDER BY seconde, id", v["id"])]
        if fiches or v["statut"] == "vue":
            contenu = {"video": v, "fiches": fiches}
            ecrire(notes / "videos" / f"{v['id']}.json", contenu)
            liste.append(carnet.entree(contenu))
            v = sans_deroule(v)
        etat.append(v)
    ecrire(notes / "carnet.json", liste)
    ecrire(notes / "etat.json", {
        "consommation": lignes(base, "SELECT * FROM consommation ORDER BY jour"), "videos": etat})


# ---------------------------------------------------------------- passage du jour

def compter(base):
    return dict(base.execute("SELECT video, count(*) FROM fiches GROUP BY video").fetchall())


def raison_de_l_arret(base, gemini, config, jusqua, relire=None, voir=None):
    limites = config["limites"]
    besoin = (limites["minutes_par_morceau_partie"] + 2) * 60
    if relire:
        restants = coach.a_relire(base, relire)
        if not restants:
            return "tout est relu"
        besoin = max(fin - debut for debut, fin in restants)
    elif voir and not base.execute("SELECT 1 FROM videos WHERE statut='a_voir' AND id=?", (voir,)).fetchone():
        return "vidéo déjà vue, ou inconnue"
    elif not base.execute("SELECT 1 FROM videos WHERE statut='a_voir'").fetchone():
        return "plus de vidéo à regarder"
    if gemini.panne:
        return ("quota Gemini atteint" if "429" in gemini.panne else "Gemini indisponible") + f" ({gemini.panne})"
    if time.time() > jusqua:
        return "durée maximale atteinte, relance la commande pour continuer"
    if coach.consomme(base) + besoin > limites["minutes_par_jour"] * 60:
        return "minutes du jour utilisées"
    return ("morceaux restants" if relire else "vidéos restantes") + " en échec, à réessayer au prochain passage"


def passage(notes, config, minutes, relire=None, voir=None):
    jusqua = time.time() + minutes * 60
    with closing(reconstruire(notes)) as base:  # un fichier abîmé arrête tout ici, avant d'écrire quoi que ce soit
        regarder(base, notes, config, jusqua, relire, voir)


def regarder(base, notes, config, jusqua, relire=None, voir=None):
    # Un appel bloqué ne doit pas user toute la durée permise.
    gemini = Gemini("ajoutee-par-le-proxy", config["ia"]["modeles"], attente=5, delai=360)  # Helium a déjà mis 271 s
    avant, vues = compter(base), 0
    try:
        if relire:
            coach.relire(base, gemini, relire, config, jusqua, apres=lambda: sauver(base, notes))
        else:
            # Peu de vidéos sont vraiment bonnes : on finit d'abord d'en tirer tout ce qu'elles disent.
            for v in lignes(base, "SELECT id FROM videos WHERE imposee=1 ORDER BY id='gqufCrjMaOY' DESC, id"):
                if not voir and not gemini.panne and coach.a_relire(base, v["id"]):
                    coach.relire(base, gemini, v["id"], config, jusqua, apres=lambda: sauver(base, notes))
            vues = coach.nourrir(base, gemini, config, {}, notes / "regles", regles=False, jusqua=jusqua,
                                 apres=lambda: sauver(base, notes), seulement=voir)
        raison = raison_de_l_arret(base, gemini, config, jusqua, relire, voir)
    except coach.CleRefusee as e:
        raison = f"clé Gemini absente ou refusée ({e})"
    except coach.Indisponible as e:
        raison = str(e)
    except OSError as e:
        if "403" not in str(e):
            raise
        raison = f"clé Gemini absente : le proxy bloque encore l'accès ({e})"
    finally:
        sauver(base, notes)
    nouvelles = {v: n - avant.get(v, 0) for v, n in compter(base).items() if n > avant.get(v, 0)}
    restantes = base.execute("SELECT count(*) FROM videos WHERE statut='a_voir'").fetchone()[0]
    if relire:
        print(f"\nMorceaux à relire : {len(coach.a_relire(base, relire))}")
    else:
        print(f"\nVidéos terminées : {vues} (encore {restantes} à voir)")
    print(f"Nouvelles notes : {sum(nouvelles.values())}")
    for modele, reponses in gemini.bilan.items():
        print(f"  {modele} : " + ", ".join(f"{n} {r}" for r, n in reponses.items()))
    for v, n in sorted(nouvelles.items()):
        print(f"  {notes / 'videos' / v}.json : {n}")
    print(f"Arrêt : {raison}")


def principal(args):
    options = argparse.ArgumentParser(description="Regarde des vidéos et range les notes dans notes/.")
    options.add_argument("--minutes", type=float, default=9, help="aucun nouveau morceau après cette durée")
    options.add_argument("--relire", metavar="ID", help="revoit cette vidéo avec la méthode actuelle, plus complète")
    options.add_argument("--voir", metavar="ID", help="regarde seulement cette vidéo, avant toute relecture")
    # Un identifiant YouTube peut commencer par un tiret : sans le « = », il passerait pour une option.
    for nom in ("--relire", "--voir"):
        if nom in args[:-1]:
            i = args.index(nom)
            args = [*args[:i], f"{nom}={args[i + 1]}", *args[i + 2:]]
    choix = options.parse_args(args)
    if choix.relire is not None and choix.voir is not None:
        options.error("--relire ou --voir, pas les deux")
    relire, voir = (coach.id_video(x) if x is not None else None for x in (choix.relire, choix.voir))
    for nom, donne, lu in (("--relire", choix.relire, relire), ("--voir", choix.voir, voir)):
        if donne is not None and not lu:
            options.error(f"{nom} attend l'identifiant ou le lien d'une vidéo YouTube")
    try:
        passage(NOTES, coach.lire_toml(coach.ICI / "config.toml"), choix.minutes, relire, voir)
        traduction.carnet_en_anglais(minutes=1)
        return 0
    except (coach.Erreur, OSError, ValueError, KeyError, sqlite3.Error) as e:
        print(f"Erreur : {type(e).__name__} {e}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    coach.sorties_utf8()
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(143))  # arrêté de force : on sauve quand même
    sys.exit(principal(sys.argv[1:]))
