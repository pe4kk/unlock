"""Unlock : tourne à côté du jeu et analyse tes parties tout seul.

Il ne lit pas la mémoire du jeu et ne modifie rien. Pendant la partie, il explique tes morts après
coup, sans jamais dire où sont les ennemis.

    python compagnon.py             lance le compagnon et ouvre la page
    python compagnon.py --discret   pareil, sans ouvrir la page (démarrage avec Windows)
"""
import collections
import gzip
import http.client
import json
import os
import re
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import analyse
import carnet
import coach
import direct
import langue
import moteur
import reglages
import relecture
import replay
import reseau
from communs import Erreur
from relecture import a_analyser

API = "https://api.deadlock-api.com/v1"
PORT = 8765
ARRET = coach.DONNEES / "arret"
RIEN = {None: {"titre": "Aucune erreur nette", "texte": "Rien à corriger de sûr sur cette mort."},  # la pop-up, quand la mort n'a pas de reproche
        "echangee": {"titre": "Mort échangée", "texte": "Dans ce combat, ils ont perdu au moins autant de joueurs que vous."}}
PAUSE = 5
# Règles rédigées dans le cloud à partir des vidéos.
REGLES_EN_LIGNE = "https://raw.githubusercontent.com/pe4kk/unlock/main/notes/regles/"
ANGLAIS_EN_LIGNE = "https://raw.githubusercontent.com/pe4kk/unlock/main/interface/anglais/conseils.json"
TAILLE_REGLES, TAILLE_ANGLAIS = 200_000, 2_000_000   # octets
CARTE = "https://assets-bucket.deadlock-api.com/assets-api-res/images/maps/minimap_midtown_mid.png"
ETUDE = json.loads((coach.ICI / "notes" / "etude.json").read_text("utf-8"))  # ce que les parties des meilleurs montrent, à confirmer ou non
REPERES = json.loads((coach.ICI / "notes" / "reperes.json").read_text("utf-8"))["heros"]  # déplacements des très bons joueurs
THEMES = {"lane": "Lane", "macro": "Macro", "combat": "Combats"}


def api(chemin, corps=None):
    requete = urllib.request.Request(
        API + chemin, data=json.dumps(corps).encode() if corps is not None else None,
        headers={"User-Agent": "deadlock-coach/2.0", "Content-Type": "application/json",
                 "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(requete, timeout=60) as r:
        brut = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            brut = gzip.decompress(brut)
        return json.loads(brut or b"null")


def telecharger(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "deadlock-coach/2.0"}), timeout=60) as r:
        return r.read()


# ---------------------------------------------------------------- Steam (Windows)

def registre(cle, nom):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cle) as k:
            return winreg.QueryValueEx(k, nom)[0]
    except (ImportError, OSError):
        return None


def compte_steam(config):
    voulu = int(config.get("compagnon", {}).get("compte", 0))
    if voulu > 76561197960265728:  # SteamID64 vers identifiant de compte
        voulu -= 76561197960265728
    return voulu or registre(r"Software\Valve\Steam\ActiveProcess", "ActiveUser") or None


URL_PARTIE = re.compile(rb"replay(\d+)\.valve\.net/1422450/(\d+)_(\d+)\.(meta|dem)\.bz2")


def parties_du_cache(dossier, depuis):
    """Parties que Steam vient de télécharger : {id: numéros nécessaires pour les retrouver}."""
    trouvees = {}
    if not dossier or not Path(dossier).is_dir():
        return trouvees
    for f in Path(dossier).rglob("*"):
        try:
            if not f.is_file() or f.stat().st_mtime < depuis:
                continue
            with f.open("rb") as flux:
                m = URL_PARTIE.search(flux.read(65536))
        except OSError:
            continue  # Steam est en train d'écrire ce fichier
        if m:
            sel = "metadata_salt" if m[4] == b"meta" else "replay_salt"
            trouvees.setdefault(int(m[2]), {"match_id": int(m[2]), "cluster_id": int(m[1])})[sel] = int(m[3])
    return trouvees


# ---------------------------------------------------------------- règles du cloud

NIVEAUX = ("general", "intermediaire", "avance")


PHASES = ("lane", "mid", "late")  # avant 9 min, de 9 à 20 min, après. Un conseil sans phase vaut toute la partie
PHASE_DU_GROUPE = {"Lane": ["lane"], "Début de partie": ["lane"], "Après la lane": ["mid"]}


def auteur(source):
    """Qui parle : le nom entre parenthèses à la fin du titre. Les vidéos qui montrent Lomein comptent pour un seul joueur."""
    titre = source["titre"]
    if "Lomein" in titre:
        return "Lomein"
    m = re.search(r"\(([^()]+)\)\s*$", titre)
    return m[1] if m else titre


def certitude(regle):
    """« mesure » : vérifié sur des parties, écrit à la main. Sinon, on compte les auteurs différents."""
    if regle.get("certitude") == "mesure":
        return "mesure"
    return "plusieurs" if len({auteur(s) for s in regle["sources"]}) > 1 else "un"


def regles_valides(brut):
    """Les règles, réduites aux champs attendus. Lève ValueError si quoi que ce soit cloche."""
    def texte(objet, champ, maximum):
        t = objet.get(champ) if isinstance(objet, dict) else None
        if not isinstance(t, str) or not t.strip() or len(t) > maximum:
            raise ValueError(f"champ {champ} invalide")
        return t

    def liste(valeur, maximum):
        if not isinstance(valeur, list) or not 1 <= len(valeur) <= maximum:
            raise ValueError("liste vide, trop longue ou absente")
        return valeur

    def source(s):
        propre = {"titre": texte(s, "titre", 300), "video": texte(s, "video", 11), "seconde": s.get("seconde")}
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", propre["video"]):
            raise ValueError("identifiant de vidéo invalide")
        if type(propre["seconde"]) is not int or not 0 <= propre["seconde"] < 86400:
            raise ValueError("seconde invalide")
        if s.get("quoi"):  # ce qu'on voit à ce moment de la vidéo
            propre["quoi"] = texte(s, "quoi", 80)
        if s.get("date"):  # sortie de la vidéo, pour celles que le carnet ne connaît pas
            propre["date"] = texte(s, "date", 10)
            date.fromisoformat(propre["date"])
        return propre

    if len(brut) > TAILLE_REGLES:
        raise ValueError("fichier trop gros")
    def erreurs(r, champ="pour"):  # mesures que la règle aide à corriger
        noms = r.get(champ, [])
        if not isinstance(noms, list) or not all(isinstance(n, str) and n in analyse.MESURES for n in noms):
            raise ValueError(f"champ {champ} invalide")
        return noms

    def compris(quand):  # écrit pour une version plus récente d'Unlock ? Le conseil reste, sans ses conditions.
        try:
            return bool(quand) and bool(moteur.verifier(quand))
        except ValueError:
            return False

    def schema(r):  # la page ne dessine que ce qu'elle connaît ; ici on borne seulement la taille
        if not isinstance(r["schema"], dict) or len(json.dumps(r["schema"])) > 8000:
            raise ValueError("schéma invalide")
        return r["schema"]

    def anciens(r):  # les titres d'avant : une review déjà faite retrouve son conseil
        if not isinstance(r["anciens"], list) or len(r["anciens"]) > 30:
            raise ValueError("champ anciens invalide")
        return [texte({"titre": t}, "titre", 3000) for t in r["anciens"]]

    def phases(r):
        l = r.get("phase", PHASE_DU_GROUPE.get(r.get("groupe"), []))
        if not isinstance(l, list) or not all(p in PHASES for p in l):
            raise ValueError("champ phase invalide")
        return l

    regles = [{**{k: texte(r, k, 3000) for k in ("titre", "quoi_faire", "erreur")},
             **{k: texte(r, k, 3000) for k in ("details", "groupe") if r.get(k)}, "pour": erreurs(r),
             **({"niveau": r["niveau"]} if r.get("niveau") in NIVEAUX else {}),
             **({"lane": r["lane"]} if r.get("lane") in ("gagnee", "perdue") else {}),  # le conseil ne vaut que dans cet état de la lane
             **({"phase": phases(r)} if phases(r) else {}),
             **({"schema": schema(r)} if r.get("schema") else {}),
             **({"corrige": erreurs(r, "corrige")} if r.get("corrige") else {}),
             **({"quand": r["quand"]} if compris(r.get("quand")) else {}),
             **({"anciens": anciens(r)} if r.get("anciens") else {}),
             **({"revu": r["revu"]} if re.fullmatch(r"\d{4}-\d\d-\d\d", str(r.get("revu") or "")) else {}),  # relu avec les notes de patch jusqu'à ce jour
             **({"certitude": "mesure"} if r.get("certitude") == "mesure" else {}),
             "sources": [source(s) for s in liste(r.get("sources"), 20)]} for r in liste(json.loads(brut), 90)]
    return [{**r, "certitude": certitude(r)} for r in regles]


AUTRES_HEROS = ("Haze", "Lash", "Shiv", "Drifter", "Seven", "Billy", "Silver", "Infernus", "Vindicta", "Mina", "Dynamo", "Warden", "Calico", "Venator", "Abrams", "Bebop", "Paige", "Apollo", "Vyper", "Pocket", "Mo & Krill", "Wraith", "Viscous", "Celeste", "Ivy", "Grey Talon", "Lady Geist", "Yamato", "McGinnis", "Holliday", "Kelvin", "Sinclair", "Victor", "The Doorman", "Graves", "Deadman Danny", "Rem", "Rat King", "Solomon", "Nurse Harrow", "Baba", "Mirage")  # leurs conseils sont montrés à tous ; Gemini, lui, ne cherche que les héros de config.toml


def telecharger_regles(heros, dossier):
    """Renvoie (règles reçues ?, service joignable ?). Au moindre doute, les règles en place restent."""
    recues = False
    for nom in dict.fromkeys([*THEMES, *map(coach.slug, [*heros, *AUTRES_HEROS]), "general"]):
        try:
            with urllib.request.urlopen(REGLES_EN_LIGNE + urllib.parse.quote(nom) + ".json", timeout=20) as r:
                regles = regles_valides(r.read(TAILLE_REGLES + 1))
            dossier.mkdir(parents=True, exist_ok=True)
            provisoire = dossier / f"{nom}.json.tmp"
            provisoire.write_text(json.dumps(regles, ensure_ascii=False), encoding="utf-8")
            os.replace(provisoire, dossier / f"{nom}.json")
            recues = True
        except urllib.error.HTTPError as e:
            if e.code != 404:  # 404 : pas encore de règles pour ce héros
                print(f"Règles {nom} non téléchargées : {e}")
        except (ValueError, RecursionError) as e:
            print(f"Règles {nom} ignorées : {e}")
        except (OSError, http.client.HTTPException) as e:
            print(f"Règles en ligne injoignables : {type(e).__name__} {e}")
            return recues, False
    return recues, True


def telecharger_anglais(dossier):
    """L'anglais des conseils, qui changent sans mise à jour. Au moindre doute, celui en place reste."""
    try:
        with urllib.request.urlopen(ANGLAIS_EN_LIGNE, timeout=20) as r:
            brut = r.read(TAILLE_ANGLAIS + 1)
        if len(brut) > TAILLE_ANGLAIS:
            raise ValueError("fichier trop gros")
        carnet.ecrire(dossier / "conseils.json", langue.valide(brut))
    except (OSError, ValueError, RecursionError, http.client.HTTPException) as e:
        print(f"Anglais non téléchargé : {type(e).__name__} {e}")


# ---------------------------------------------------------------- images

def lire_terrain(carte):
    """Ce que contient la vraie carte du jeu, en parts de largeur et de hauteur."""
    def lieux(liste, *champs):
        return [[round(o["left_relative"], 4), round(o["top_relative"], 4), *(o.get(c) for c in champs)] for o in liste]

    def couleur(code):
        r, v, b = (int(code[i:i + 2], 16) for i in (1, 3, 5))
        return "bleue" if b > r and b > v else "verte" if v > r else "jaune"
    e, lanes = carte.get("entities") or {}, {}
    for l in carte.get("zipline_paths") or []:
        x, y = l["origin"][:2]
        lanes[couleur(l["color"])] = [analyse.sur_carte(x + p[0], y + p[1]) for p in l["P0_points"]]
    structures = []
    for nom, p in (carte.get("objective_positions") or {}).items():
        if m := re.fullmatch(r"team([01])_(tier1|tier2|titan)(?:_\d)?", nom):
            # Ces positions sont le coin d'une icône large d'un dixième de la carte.
            structures.append([round(p["left_relative"] + .05, 4), round(p["top_relative"] + .05, 4),
                               {"tier1": "guardian", "tier2": "walker", "titan": "patron"}[m[2]], int(m[1])])
    return {"lanes": lanes, "structures": structures,
            "camps": lieux(carte.get("neutral_camps") or [], "kind"),
            "caisses": lieux(e.get("crates") or []), "boutiques": lieux(e.get("shops") or [], "kind"),
            "soins": lieux(e.get("healing_snacks") or []), "bonus": lieux(e.get("bridge_buffs") or []),
            "urne": lieux(e.get("soul_urn_pads") or [])}


def secondes(sort):
    """La recharge de base d'un sort, sans aucun point ni objet."""
    try:
        return float(sort["properties"]["AbilityCooldown"]["value"])
    except (KeyError, TypeError, ValueError):
        return 0


def illustrations():
    """Noms et images des héros, des objets et des compétences, tels que le jeu les fournit."""
    heros, objets = api("/assets/heroes"), api("/assets/items")

    def adresse(objet, *champs):
        lien = next((objet[c] for c in champs if objet.get(c)), "")
        return lien if lien.startswith("https://assets-bucket.deadlock-api.com/") else None
    par_classe = {o["class_name"]: [o["name"], adresse(o, "image_webp", "image")] for o in objets if o.get("name")}
    return {
        "noms": {h["id"]: h["name"] for h in heros},
        "jouables": sorted(h["name"] for h in heros if h.get("player_selectable") and not h.get("disabled")),
        "heros": {h["name"]: a for h in heros if (a := adresse(h.get("images") or {}, "icon_image_small_webp"))},
        "fonds": {h["name"]: a for h in heros if (a := adresse(h.get("images") or {}, "background_image_webp"))},
        "cartes": {h["name"]: a for h in heros if (a := adresse(h.get("images") or {}, "icon_hero_card_webp"))},
        "classes": {o["class_name"]: [o["name"], adresse(o, "shop_image_webp", "image_webp", "shop_image", "image")]
                    for o in objets if o.get("name") and o["name"] != o["class_name"]},
        "recharges": {o["class_name"]: s for o in objets if o.get("type") == "ability" and o.get("heroes") and (s := secondes(o)) >= 5},
        "competences": {h["name"]: [par_classe[c] for n in range(1, 5)
                                    if (c := (h.get("items") or {}).get(f"signature{n}")) in par_classe]
                        for h in heros},
        "terrain": lire_terrain(api("/assets/map")),
        "portraits": {h["id"]: a for h in heros if (a := adresse(h.get("images") or {}, "icon_image_small"))},
        "objets": {o["name"]: [o["type"], a] for o in objets
                   if (o.get("type") == "upgrade" and o.get("shopable") or o.get("type") == "ability")
                   and o.get("name")
                   and (a := adresse(o, "shop_image_webp", "image_webp", "shop_image", "image"))}}


def cites(regle, objets):
    """Les objets et compétences nommés dans une règle, dans l'ordre du texte : six au plus."""
    texte = " ".join(regle.get(c) or "" for c in ("titre", "quoi_faire", "details", "erreur"))
    trouves = []
    for nom in sorted(objets, key=len, reverse=True):  # le plus long d'abord : « Grapple Arm » n'est pas aussi « Grapple »
        if len(nom) > 4 and nom in texte and (m := re.search(rf"\b{re.escape(nom)}s?\b", texte)):  # un nom très court (« Rend ») se confond avec un mot
            trouves.append((m.start(), nom))
            texte = re.sub(rf"\b{re.escape(nom)}s?\b", lambda x: " " * len(x[0]), texte)
    trouves.sort()
    return [[nom, *objets[nom]] for _, nom in trouves[:6]]


def icones(schema, objets):
    """Les images des objets et compétences dessinés dans un schéma."""
    if isinstance(schema, str):
        return {schema: objets[schema][1]} if schema in objets else {}
    trouvees = {}
    for x in schema.values() if isinstance(schema, dict) else schema if isinstance(schema, list) else ():
        trouvees |= icones(x, objets)
    return trouvees


def dates_des_videos(dossier):
    """La date de sortie des vidéos, quand on la connaît : un conseil trop vieux peut être faux depuis un patch."""
    try:
        return {v["id"]: v["publiee"] for v in json.loads((dossier.parent / "carnet.json").read_text("utf-8")) if v.get("publiee")}
    except (OSError, ValueError, TypeError, KeyError):
        return {}


def onglets(dossier, heros, objets=None):
    """Un onglet par fichier de règles présent : d'abord les thèmes, puis les héros."""
    tous = list(dict.fromkeys([*heros, *AUTRES_HEROS]))
    noms = {**THEMES, **{coach.slug(h): h for h in tous}, "general": "Autres conseils"}
    trouves, dates = [], dates_des_videos(dossier)
    for nom, titre in noms.items():
        try:
            regles = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        trouves.append({"nom": nom, "titre": titre, "heros": titre in tous, **({"autre": True} if titre in tous and titre not in heros else {}),
                        "regles": [{**r, **({"phase": ["lane"]} if nom == "lane" else {}), "certitude": certitude(r), **({"date": d} if (d := max((s.get("date") or dates.get(s["video"], "") for s in r["sources"]), default="")) else {}), "objets": cites(r, objets or {}), "icones": icones(r.get("schema"), objets or {})}
                                   for r in regles]})
    return trouves


# ---------------------------------------------------------------- mémoire

class Memoire:
    """Une connexion par fil d'exécution : SQLite ne se partage pas."""
    def __init__(self, chemin):
        self.base = coach.ouvrir_base(chemin)
        self.base.executescript("""
            CREATE TABLE IF NOT EXISTS bilans(id INTEGER, compte INTEGER, version INTEGER, date INTEGER,
                bilan TEXT, PRIMARY KEY(id, compte));
            CREATE TABLE IF NOT EXISTS reglages(cle TEXT PRIMARY KEY, valeur TEXT);""")

    def lire(self, cle):
        l = self.base.execute("SELECT valeur FROM reglages WHERE cle=?", (cle,)).fetchone()
        return json.loads(l[0]) if l else None

    def ecrire(self, cle, valeur):
        with self.base:
            self.base.execute("INSERT OR REPLACE INTO reglages VALUES(?,?)", (cle, json.dumps(valeur)))

    def connues(self, compte):
        return {l[0] for l in self.base.execute("SELECT id FROM bilans WHERE compte=? AND version=?",
                                                (compte, analyse.VERSION))}

    def ajouter(self, compte, bilan):
        with self.base:
            self.base.execute("INSERT OR REPLACE INTO bilans VALUES(?,?,?,?,?)",
                              (bilan["id"], compte, analyse.VERSION, bilan["date"],
                               json.dumps(bilan, ensure_ascii=False)))

    def bilans(self, compte):
        """Du plus ancien au plus récent."""
        return [json.loads(b) for b, in self.base.execute(
            "SELECT bilan FROM bilans WHERE compte=? AND version=? ORDER BY date, id", (compte, analyse.VERSION))]


# ---------------------------------------------------------------- compagnon

class Compagnon:
    def __init__(self, config, cles, memoire, regles, choix=None):
        """choix : le fichier où garder les réglages du joueur. Sans lui, rien n'est retenu."""
        self.choix = choix
        self.config, self.cles, self.memoire, self.dossier_regles = config, cles, memoire, regles
        self.compte = None
        self.noms, self.message = {}, "Démarrage"
        self.echecs, self.sels_envoyes, self.erreur_historique = {}, set(), False
        self.etat, self.prochaines_regles = {}, 0
        self.bilans, self.vus, self.regles = {}, {}, []
        self.voulu = None  # la mesure que le joueur vient de choisir de suivre
        self.replays = {}  # numéro de partie : « lecture », puis vrai s'il a été lu
        self.images, self.prochaines_images = {"heros": {}, "portraits": {}, "objets": {}}, 0
        self.direct = direct.Direct(config.get("direct", {}), lambda: registre(r"Software\Valve\Steam", "SteamPath"),
                                    lambda: self.compte, self.prevenir)
        self.direct.connue = lambda partie: partie in self.bilans
        self.verrou = threading.Lock()  # deux onglets peuvent régler en même temps
        self.deja, self._memoire_directe = [], None
        self.reveil = threading.Event()  # un réglage vient de changer

    # -- parties

    def charger(self, partie, sels=None):
        """Télécharge et analyse une partie. Renvoie faux si ses données ne sont pas prêtes."""
        if not self.noms:
            self.noms = {h["id"]: h["name"] for h in api("/assets/heroes")}
        if sels and partie not in self.sels_envoyes:
            api("/matches/salts", [sels])  # sans ces numéros, le service peut mettre des heures
            self.sels_envoyes.add(partie)
        try:
            donnees = api(f"/matches/{partie}/metadata")
        except urllib.error.HTTPError as e:
            if e.code in (404, 429) or e.code >= 500:
                return False
            raise
        bilan = analyse.analyser(donnees, self.compte, self.noms)
        self.memoire.ajouter(self.compte, bilan)
        print(f"Partie {partie} analysée : {bilan['heros']}, {bilan['duree']}")
        return True

    def essayer(self, partie, sels=None):
        """Réessaie de moins en moins souvent, et abandonne au bout de 8 fois."""
        if sels and partie not in self.sels_envoyes:
            self.echecs.pop(partie, None)  # nouvelle information : on repart de zéro
        essais, prochain = self.echecs.get(partie, (0, 0))
        if essais >= 8 or time.time() < prochain:
            return
        try:
            if self.charger(partie, sels):
                self.echecs.pop(partie, None)
                return
            raison = "données pas encore disponibles"
        except Erreur as e:
            essais, raison = 8, e
        except Exception as e:  # une partie étrange ne doit jamais arrêter le compagnon
            raison = f"{type(e).__name__} {e}"
        self.echecs[partie] = (essais + 1, time.time() + 120 * 2 ** essais)
        print(f"Partie {partie} : {raison}")

    def tour(self, cache, depuis, historique):
        """Cherche les nouvelles parties. Renvoie vrai si l'une d'elles a été ajoutée."""
        a_faire = parties_du_cache(cache, depuis)
        if historique:
            try:
                passe = api(f"/players/{self.compte}/match-history")
                ids, self.erreur_historique = a_analyser(passe), False
                self.choisir_heros(passe, ids)
            except Exception as e:
                ids, self.erreur_historique = [], True
                print(f"Historique indisponible : {type(e).__name__} {e}")
            for i in ids:
                a_faire.setdefault(i, None)
        connues = self.memoire.connues(self.compte)
        a_faire = [(i, s) for i, s in a_faire.items() if i not in connues]
        # Les plus récentes d'abord : la page est utile dès les premières secondes.
        debut = time.time()
        for n, (partie, sels) in enumerate(sorted(a_faire, reverse=True), 1):
            if len(a_faire) > 1:
                self.message = f"Analyse de tes parties : {n} / {len(a_faire)}"
                reste = (time.time() - debut) / (n - 1) * (len(a_faire) - n + 1) if n > 1 else 0
                self.etat = {**self.etat, "message": self.message, "reste": round(reste)}
            self.essayer(partie, sels)
            if n % 5 == 0:
                self.publier(provisoire=True)
        nouvelles = bool(self.memoire.connues(self.compte) - connues)
        attente = sum(n < 8 for n, _ in self.echecs.values())
        self.message = (f"{attente} partie(s) en attente de données" if attente else
                        "Service de statistiques injoignable, nouvel essai bientôt" if self.erreur_historique
                        else "En attente de ta prochaine partie")
        self.publier()
        return nouvelles

    # -- page

    def publier(self, provisoire=False):
        """provisoire : pendant le premier chargement, on ne fixe pas encore d'objectif."""
        bilans = self.memoire.bilans(self.compte)
        comptees = [b for b in bilans if b["comptee"]]
        cle = f"objectif-{self.compte}"
        objectif, dernier = self.memoire.lire(cle) or (None, None)
        if not provisoire:
            voulu, self.voulu = self.voulu, None
            nouveau = analyse.mettre_a_jour(comptees, objectif, dernier, voulu)
            if nouveau != (objectif, dernier):
                objectif, dernier = nouveau
                self.memoire.ecrire(cle, nouveau)
        regles = onglets(self.dossier_regles, self.config["heros"], self.images["objets"])
        # Lus ici, dans le fil de la mémoire : la page demande une partie depuis un autre fil.
        self.vus = {b["id"]: self.memoire.lire(f"direct-{b['id']}") or [] for b in bilans}
        self.bilans, self.regles = {b["id"]: b for b in bilans}, regles
        self.etat = {
            "message": self.message,
            "maj": datetime.now().strftime("%H:%M"),
            "onglets": regles,
            "images": {k: self.images.get(k, {}) for k in ("heros", "fonds", "cartes", "competences")},
            "terrain": self.images.get("terrain"), "attendus": self.config["heros"], "reperes": REPERES, "etude": ETUDE,
            **relecture.parties(bilans, regles, self.images, self.config["heros"], objectif, dernier, self.vus)}

    # -- règles du cloud

    def actualiser_regles(self):
        """Quelques fois par jour."""
        if time.time() < self.prochaines_regles:
            return
        _, joignable = telecharger_regles(self.config["heros"], self.dossier_regles)
        if joignable:
            telecharger_anglais(coach.DONNEES / "anglais")
        self.prochaines_regles = time.time() + (6 * 3600 if joignable else 300)

    def actualiser_images(self):
        """Une fois par jour : de nouveaux héros et objets sortent régulièrement."""
        if time.time() < self.prochaines_images:
            return
        self.prochaines_images = time.time() + 600
        self.images = illustrations()
        self.noms = self.images["noms"]
        self.prochaines_images = time.time() + 24 * 3600

    # -- partie en cours

    def detail(self, numero):
        bilan = self.bilans.get(numero)
        return self.relire(bilan, self.regles) if bilan else None

    def lire_replay(self, numero):
        """Le détail complété par le replay, « lecture » pendant qu'il se lit, ou None s'il n'y a rien de plus. La page redemande jusqu'à la fin."""
        bilan = self.bilans.get(numero)
        if not bilan or numero in self.replays and self.replays[numero] != "lecture":
            return self.detail(numero) if bilan and self.replays[numero] else None
        if numero not in self.replays:
            if not replay.a_lire(bilan, time.time()):
                return None
            self.replays[numero] = "lecture"
            threading.Thread(target=self.telecharger_replay, args=(bilan, self.compte), daemon=True).start()
        return "lecture"

    def telecharger_replay(self, bilan, compte):
        """deadlock-api.com lit le replay : quelques minutes d'attente. On n'envoie que le numéro de la partie."""
        fini = None
        try:
            suivi = api("/matches/demo/query", replay.demande(bilan))
            for n in range(60):
                if suivi.get("result_urls") or suivi["status"] == "failed":  # déjà lu, il dit « done » sans donner les fichiers
                    break
                time.sleep(5 if n < 6 else 15) if n else None
                suivi |= api(f"/matches/demo/query/{suivi['job_id']}")
            if suivi.get("result_urls"):
                bilan |= replay.completer(bilan, [telecharger(u) for u in suivi["result_urls"]], self.noms, self.images.get("classes", {}), self.images.get("recharges"))
                fini = True
                memoire = Memoire(coach.DONNEES / "coach.db")  # ce fil a besoin de sa propre connexion
                memoire.ajouter(compte, bilan)
                memoire.base.close()
        except Exception as e:  # effacé, trop récent, ou service en panne : les explications d'avant restent
            print(f"Partie {bilan['id']} : replay non lu ({type(e).__name__} {e})")
        self.replays[bilan["id"]] = bool(fini)

    def relire(self, bilan, regles):
        direct_vu = self.vus.get(bilan["id"])
        return relecture.relire(bilan, regles, self.images, (self.memoire.lire(f"direct-{bilan['id']}") or []) if direct_vu is None else direct_vu, list(self.bilans.values()))

    def expliquer(self, faits, carte, sud, regles, deja):
        return relecture.expliquer(faits, carte, sud, regles, deja, self.images.get("terrain"))

    def memoire_directe(self):
        """Le direct a son propre fil d'exécution, donc sa propre connexion."""
        if not self._memoire_directe:
            self._memoire_directe = Memoire(coach.DONNEES / "coach.db")
        return self._memoire_directe

    def portrait(self, heros):
        numero = next((i for i, n in self.noms.items() if n == heros), None)
        return self.fichier(numero, self.images["portraits"].get(numero))

    def fichier(self, nom, adresse):
        """Une image du jeu, téléchargée la première fois. None si c'est impossible."""
        fichier = coach.DONNEES / "images" / f"{nom}.png"
        try:
            if not fichier.exists() and adresse:
                demande = urllib.request.Request(adresse, headers={"User-Agent": "deadlock-coach/2.0"})
                with urllib.request.urlopen(demande, timeout=5) as r:
                    image = r.read(2_000_000)
                fichier.parent.mkdir(parents=True, exist_ok=True)
                fichier.write_bytes(image)
        except OSError as e:
            print(f"Image indisponible : {e}")
        return str(fichier) if fichier.exists() else None

    def parler(self):
        """La langue de la pop-up : elle traduit elle-même ses textes, juste avant de les afficher."""
        return {"langue": self.config.get("direct", {}).get("langue", "fr"), "anglais": str(coach.DONNEES / "anglais")}

    def prevenir(self, mort):
        """Explique une mort en direct et affiche la pop-up. Sans mort : confirme que la partie est suivie."""
        reglages = self.config.get("direct", {})
        contenu = {"titre": "Unlock suit ta partie", "duree": 7, "cote": reglages.get("cote", "droite"), **self.parler(),
                   "sous_titre": "Après chaque mort, je t'explique quoi corriger."}
        if mort:
            partie = self.direct.etat.get("partie")
            if mort["numero"] == 1:
                self.deja = []
            tueur, heros = self.noms.get(mort["tueur"]), self.noms.get(mort["heros"], "?")
            regles = onglets(self.dossier_regles, self.config["heros"], self.images["objets"])
            faits = {**mort["faits"], "heros": heros, "tueur": tueur}
            mort = {k: v for k, v in mort.items() if k != "faits"} | {
                "tueur": tueur or "sbires ou structure", "heros": heros, "allies": faits["allies"],
                "ennemis": faits["ennemis"], "duree": faits["duree"],
                "autour": [[self.noms.get(h, "?"), allie] for h, allie in mort.get("autour", [])],
                **self.expliquer(faits, mort["carte"], mort["sud"], regles, self.deja)}
            if partie:  # l'analyse d'après-partie s'en servira
                cle = f"direct-{partie}"
                self.memoire_directe().ecrire(cle, [*(self.memoire_directe().lire(cle) or []),
                                                    {k: v for k, v in faits.items() if k not in ("heros", "tueur")}])
            contenu |= {
                "titre": f"{mort['temps']}, tué par {tueur}" if tueur else f"Mort à {mort['temps']}",
                "sous_titre": (mort["lieu"] or "").capitalize(), "carte": mort["carte"], "sud": mort["sud"],
                "points": mort["points"] or [RIEN.get(faits.get("verdict"), RIEN[None])], "rien": not mort["points"],
                "pied": mort["conseil"]["titre"] if mort["points"] and mort["conseil"] and self.deja.count(mort["conseil"]["titre"]) < 2 else "",  # rien à corriger, rien à lire ; et le même conseil une seule fois par partie
                "duree": reglages.get("duree", 14)}
        if reglages.get("popup", True):
            try:
                if mort:
                    contenu["fond"] = self.fichier("carte", CARTE)
                    if tueur:
                        contenu["image"] = self.portrait(tueur)
                    contenu["autour"] = [[self.portrait(h), allie] for h, allie in mort["autour"] if h != tueur]
                direct.montrer(contenu)
            except OSError as e:
                print(f"Pop-up impossible : {e}")
        return mort

    # -- boucle principale

    def tourner(self):
        steam, debut, n = None, time.time(), 0
        while not (ARRET.exists() and ARRET.stat().st_mtime > debut):
            try:
                self.actualiser_regles()
                try:
                    self.actualiser_images()
                except (OSError, ValueError, KeyError, http.client.HTTPException) as e:
                    print(f"Images indisponibles : {type(e).__name__} {e}")
                ouvert = compte_steam(self.config)
                if not self.compte or ouvert and ouvert != self.compte:  # premier lancement, ou un autre compte Steam
                    self.compte, n = ouvert or self.memoire.lire("compte"), 0
                    if self.compte:
                        self.memoire.ecrire("compte", self.compte)
                        print(f"Compte Steam {self.compte}")
                        self.publier(provisoire=True)
                    else:
                        self.message = "Ouvre Steam pour que je trouve ton compte"
                        self.etat = {"message": self.message, "maj": datetime.now().strftime("%H:%M")}
                if self.compte and n % (30 // PAUSE) == 0:
                    steam = steam or registre(r"Software\Valve\Steam", "SteamPath")
                    cache = Path(steam) / "appcache" / "httpcache" if steam else None
                    self.tour(cache, debut - 24 * 3600, historique=n % (420 // PAUSE) == 0)
            except Exception:  # quoi qu'il arrive, la boucle continue
                traceback.print_exc(file=sys.stdout)
            if self.compte:
                n += 1
            if self.reveil.wait(PAUSE):
                self.reveil.clear()
                self.actualiser_regles()
                if self.compte:
                    self.publier()

    # -- réglages, depuis la page

    def changer(self, choix):
        """Enregistre les choix du joueur et les applique tout de suite."""
        choix = reglages.valides(choix)
        with self.verrou:
            if self.choix:
                reglages.ecrire({**reglages.lire(self.choix), **choix}, self.choix)
            heros = self.config["heros"]
            reglages.appliquer(self.config, choix)
            if self.config["heros"] != heros:
                self.prochaines_regles = 0
        self.reveil.set()

    def choisir_heros(self, passe, ids):
        """Sans choix du joueur, ses deux héros les plus joués sur ses 30 dernières parties, dès cinq parties.
        L'historique suffit : le choix est bon avant même la première analyse. ids : de la plus ancienne à la plus récente."""
        if not self.choix or len(ids) < 5 or reglages.lire(self.choix).get("heros"):
            return
        recentes = set(ids[-30:])
        joues = [h for m in passe if m["match_id"] in recentes and (h := self.noms.get(m.get("hero_id")))]
        if joues:
            self.changer({"heros": [h for h, _ in collections.Counter(joues).most_common(2)]})

    def en_direct(self):
        """Ce que la page sait du direct. L'option -condebug déjà écrite, il reste à relancer le jeu : les Paramètres le disent."""
        d = self.direct.etat
        if d["message"] == direct.AIDE and reglages.option_ecrite(registre(r"Software\Valve\Steam", "SteamPath"), self.compte):
            return {**d, "message": ""}
        return d

    def pc(self):
        """Ce que montrent les Paramètres sur le PC."""
        steam = registre(r"Software\Valve\Steam", "SteamPath")
        return {"reglages": reglages.depuis_config(self.config), "connus": self.images.get("jouables") or sorted(self.noms.values()),
                "controles": reglages.controles(steam, self.compte, len(self.bilans))}

    def tester(self):
        """Une pop-up d'exemple. Renvoie faux si elle n'a pas pu s'afficher."""
        try:
            p = direct.montrer({
                "titre": "12:34, tué par Haze", "sous_titre": "Exemple : ta vraie pop-up ressemblera à ça", "duree": 10,
                "cote": self.config.get("direct", {}).get("cote", "droite"), **self.parler(), "carte": [.5, .4], "sud": True,
                "fond": self.fichier("carte", CARTE), "image": self.portrait("Haze"),
                "points": [{"titre": "Seul contre 2", "texte": "Aucun allié assez près pour t'aider."}]})
        except OSError as e:
            print(f"Pop-up impossible : {e}")
            return False
        try:
            return p.wait(3) == 0
        except subprocess.TimeoutExpired:  # toujours à l'écran : tout va bien
            return True

    def suivre(self, axe):
        """Le point que le joueur choisit de travailler. La mémoire se lit dans un autre fil : c'est la boucle qui l'enregistre."""
        if axe not in analyse.SUIVIES:
            return False
        self.voulu = axe
        self.reveil.set()
        return True

    def arreter(self):
        ARRET.parent.mkdir(parents=True, exist_ok=True)
        ARRET.write_text("")
        self.reveil.set()

    def mettre_a_jour(self):
        """Dans sa propre fenêtre : la mise à jour arrête Unlock, puis le relance."""
        python = Path(sys.executable).with_name("python.exe")
        subprocess.Popen([str(python if python.exists() else sys.executable), str(coach.ICI / "installation.py"), "maj", "--pause"],
                         cwd=coach.ICI, creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))


# ---------------------------------------------------------------- page locale

class Serveur(ThreadingHTTPServer):
    # Sous Windows, cette option laisserait deux compagnons prendre le même port.
    allow_reuse_address = os.name != "nt"


def servir(compagnon, port=PORT):
    genres = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2", ".webp": "image/webp"}
    pages = {"/": ((coach.ICI / "page.html").read_bytes(), "text/html; charset=utf-8")}
    for f in (coach.ICI / "interface").iterdir():  # rien d'autre que ces fichiers n'est jamais servi
        if f.suffix in genres:
            pages[f"/interface/{f.name}"] = f.read_bytes(), genres[f.suffix]

    for f in langue.ANGLAIS.glob("*.json"):
        pages[f"/interface/anglais/{f.name}"] = f.read_bytes(), "application/json"

    notes = coach.DONNEES / "notes", coach.ICI / "notes"  # la copie à jour, sinon celle livrée avec le programme

    class Reponse(BaseHTTPRequestHandler):
        def do_GET(self):
            hote = (self.headers.get("Host") or "").split(":")[0]
            if hote not in ("127.0.0.1", "localhost"):  # un site web ne doit pas pouvoir lire la page
                return self.send_error(403)
            if self.path == "/etat.json":
                corps, genre = json.dumps({**compagnon.etat, "direct": compagnon.en_direct()}).encode(), "application/json"
            elif self.path == "/interface/anglais/conseils.json":  # avec les conseils arrivés depuis la dernière mise à jour
                corps, genre = json.dumps(langue.lire(coach.DONNEES / "anglais")).encode(), "application/json"
            elif m := re.fullmatch(rf"/carnet(?:/({carnet.IDENTIFIANT})(\.en)?)?\.json", self.path):
                corps, genre = carnet.lire(notes, m[1], bool(m[2])), "application/json"
                if corps is None:
                    return self.send_error(404)
            elif m := re.fullmatch(r"/partie/(\d{1,12})\.json", self.path):
                partie = compagnon.detail(int(m[1]))
                if partie is None:
                    return self.send_error(404)
                corps, genre = json.dumps(partie).encode(), "application/json"
            elif m := re.fullmatch(r"/replay/(\d{1,12})\.json", self.path):
                corps, genre = json.dumps(compagnon.lire_replay(int(m[1]))).encode(), "application/json"
            elif self.path == "/pc.json":
                corps, genre = json.dumps(compagnon.pc()).encode(), "application/json"
            elif self.path in pages:
                corps, genre = pages[self.path]
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", genre)
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        def do_POST(self):
            """Les boutons des Paramètres. Seule la page d'Unlock a le droit d'appuyer dessus, jamais un autre site."""
            origine, hote = self.headers.get("Origin"), self.headers.get("Host")
            if (origine != f"http://{hote}" or (hote or "").split(":")[0] not in ("127.0.0.1", "localhost")
                    or self.headers.get("Content-Type") != "application/json"):
                return self.send_error(403)
            try:
                taille = int(self.headers.get("Content-Length") or 0)
                demande = json.loads(self.rfile.read(taille)) if 0 < taille <= 4096 else None
            except ValueError:
                demande = None
            if not isinstance(demande, dict):
                return self.send_error(400)
            ok, action = True, demande.get("action")
            if action == "regler":
                compagnon.changer(demande.get("choix"))
            elif action == "suivre":
                ok = compagnon.suivre(demande.get("axe"))
            elif action == "tester":
                ok = compagnon.tester()
            elif action == "maj":
                compagnon.mettre_a_jour()
            elif action != "arreter":
                return self.send_error(400)
            corps = json.dumps({"ok": ok}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)
            if action == "arreter":  # après la réponse, sinon la page croit à une panne
                self.wfile.flush()
                compagnon.arreter()

        def log_message(self, *a):
            pass

    serveur = Serveur(("127.0.0.1", port), Reponse)  # visible depuis ce PC seulement
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    return serveur


def principal(args):
    adresse = f"http://127.0.0.1:{PORT}"
    coach.DONNEES.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None:  # lancé sans fenêtre : tout va dans le journal
        fichier = coach.DONNEES / "journal.txt"
        gros = fichier.exists() and fichier.stat().st_size > 1_000_000
        sys.stdout = sys.stderr = open(fichier, "w" if gros else "a", encoding="utf-8", buffering=1)
    coach.sorties_utf8()
    try:
        config, cles = coach.lire_config()
        reglages.appliquer(config, reglages.lire())
        compagnon = Compagnon(config, cles, Memoire(coach.DONNEES / "coach.db"), coach.DONNEES / "regles", reglages.FICHIER)
        compagnon.etat = {"message": "Démarrage", "maj": datetime.now().strftime("%H:%M")}
        try:
            servir(compagnon)
        except OSError:  # déjà lancé : on montre simplement la page
            webbrowser.open(adresse)
            return 0
        print(f"{datetime.now():%d/%m %H:%M} Compagnon lancé : {adresse}")
        if "--discret" not in args:
            webbrowser.open(adresse)
        threading.Thread(target=compagnon.direct.tourner, daemon=True).start()
        threading.Thread(target=carnet.tourner, args=(coach.DONNEES / "notes",), daemon=True).start()
        compagnon.tourner()
    except KeyboardInterrupt:
        pass
    except Erreur as e:
        print(f"Erreur : {e}")
        return 1
    return 0


if __name__ == "__main__":
    reseau.preparer()
    sys.exit(principal(sys.argv[1:]))
