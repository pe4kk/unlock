"""L'anglais : dit quels textes ne sont pas encore traduits, et traduit les notes des vidéos.

    python3 traduction.py            ce qui manque dans interface/anglais/, prêt à remplir. Rien ne s'affiche : tout y est
    python3 traduction.py --carnet   traduit les nouvelles notes des vidéos avec Gemini (nuage.py le fait à chaque passage)

La page et la pop-up gardent leurs textes en français. interface/langue.js et langue.py les remplacent juste avant de les afficher.
    interface/anglais/conseils.json   les conseils de notes/regles
    interface/anglais/page.json       les textes du code
    interface/anglais/journal.json    les nouveautés (telephone/journal.json) et l'étude (notes/etude.json)
    notes/anglais/<id>.json           les notes d'une vidéo, traduites par Gemini
Partout la même forme : {"texte français": "texte anglais"}. Une partie qui change s'écrit {} en français, {1}, {2}… en anglais.
"""
import ast
import json
import re
import sys
import time
from pathlib import Path

import carnet
import coach
import langue

ICI = Path(__file__).resolve().parent
# ---------------------------------------------------------------- les textes du code

def chaines_js(t):
    """Tous les textes d'un script : une partie ${…} devient {}. Un lecteur simple, suffisant pour nos fichiers."""
    sorties = []

    def code(i, fin):
        avant = "("  # dernier signe utile : dit si « / » ouvre une expression régulière
        profondeur = 0
        while i < len(t):
            c = t[i]
            if fin and c == "}" and not profondeur:
                return i + 1
            if t.startswith("//", i):
                i = t.find("\n", i)
                if i < 0:
                    return len(t)
                continue
            if t.startswith("/*", i):
                i = t.index("*/", i) + 2
                continue
            if c in "\"'":
                j, s = i + 1, ""
                while t[j] != c:
                    if t[j] == "\\":
                        m = re.match(r"\\u([0-9a-fA-F]{4})", t[j:])
                        s += chr(int(m[1], 16)) if m else {"n": "\n"}.get(t[j + 1], t[j + 1])
                        j += 6 if m else 2
                    else:
                        s += t[j]
                        j += 1
                sorties.append(s)
                i, avant = j + 1, '"'
                continue
            if c == "`":
                i, avant = gabarit(i + 1), '"'
                continue
            if c == "/" and (avant in "(,=:[!&|?{};>+" or re.search(r"\breturn\s*$", t[max(0, i - 9):i])):
                j, classe = i + 1, False
                while t[j] != "/" or classe:
                    classe = t[j] == "[" or classe and t[j] != "]"
                    j += 2 if t[j] == "\\" else 1
                i, avant = j + 1, '"'
                continue
            profondeur += (c == "{") - (c == "}")
            if not c.isspace():
                avant = c
            i += 1
        return i

    def gabarit(i):
        s = ""
        while t[i] != "`":
            if t[i] == "\\":
                s += {"n": "\n"}.get(t[i + 1], t[i + 1])
                i += 2
            elif t.startswith("${", i):
                s += "{}"
                i = code(i + 2, True)
            else:
                s += t[i]
                i += 1
        sorties.append(s)
        return i + 1

    code(0, False)
    return sorties


def chaines_py(t):
    arbre, sorties, passes = ast.parse(t), [], set()
    for n in ast.walk(arbre):  # la documentation n'est pas affichée
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant):
            passes.add(id(n.body[0].value))
    for n in ast.walk(arbre):
        if isinstance(n, ast.JoinedStr):
            sorties.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
            passes.update(id(v) for v in n.values if isinstance(v, ast.Constant))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in passes:
            sorties.append(n.value)
    return sorties


# Les fichiers dont les textes se voient. Le reste (nuage.py, regles.py…) ne parle qu'à ceux qui tiennent le projet.
CODE = ("page.html", "interface/page.js", "interface/schemas.js", "interface/routes.js", "interface/adversaires.js", "interface/apparence.js", "interface/pc.js", "telephone/chez-toi.js", "telephone/nouveautes.js", "telephone/avis.js", "telephone/partage.js",
        "telephone/atelier.js", "analyse.py", "communs.py", "relecture.py", "decisions.py", "pertinence.py", "moteur.py", "recit.py", "achats.py", "popup.py", "direct.py",
        "compagnon.py", "reglages.py", "installation.py")
JAMAIS_VUS = re.compile(  # pour les journaux et les vérifications : des textes français que le joueur ne lit pas
    r"« quand »|chaque cas de|invalide|fichier trop gros|liste vide|^Direct \{\} :|^Règles |^Anglais non|^Historique indisponible|^Images? indisponibles?|^Pop-up impossible"
    r"|^Partie \{\} (:|analysée)|Compagnon lancé|installation automatique est prévue|^Langue · |^combats forcés mal$|^ol\.|\(\?!|^(?=.*\d)[\w-]{11}$")  # le dernier : le numéro d'une vidéo


def textes_du_code():
    vus = {}
    for nom in CODE:
        t = (ICI / nom).read_text("utf-8")
        textes = re.findall(r'(?:>|aria-label=")([^<>"{}]+)(?=[<"])', t) if nom.endswith(".html") else chaines_js(t) if nom.endswith(".js") else chaines_py(t)
        if nom == "moteur.py":  # FAITS décrit les conditions des conseils, pour qui les écrit
            faits = re.search(r"^FAITS = \{.*?^\}", t, re.S | re.M)[0]
            textes = [x for x in textes if x not in faits]
        for x in textes:
            for ligne in x.split("\n") if nom == "installation.py" else [x]:  # l'installateur traduit ligne par ligne
                vus.setdefault(ligne.strip(), nom)
    return {x: nom for x, nom in vus.items() if semble_francais(x) and not JAMAIS_VUS.search(x)}


def semble_francais(x):
    """Des mots français, et pas un nom technique : une classe, une adresse, une requête."""
    if not re.search(r"[^\W\d_]{2}", x) or re.search(r"https?:|SELECT|CREATE |[<>;=]|^[#.\[/$]|\bimport\b|\.(js|py|json|webp)\b|donnees", x) and "Paramètres" not in x and "journal.txt" not in x:
        return False
    if re.fullmatch(r"[a-z0-9_ -]*(\{\})?", x):  # sans accent ni majuscule : une classe CSS, le plus souvent
        return False
    return bool(langue.FRANCAIS.search(x))


# Les champs d'un conseil qui ne s'affichent pas, ou pas tels quels.
CACHES = {"anciens", "phase", "certitude", "revu", "heros", "niveau", "pour", "quand", "lane", "date", "video", "type", "objets", "icones", "photo", "decor", "calques", "zones", "pions", "fleches", "vue", "statut", "jour", "tombees", "signe"}


def textes_des_donnees(x, champ=""):
    """Tous les textes d'un fichier de données, sauf les champs qui ne se lisent pas."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in CACHES:
                yield from textes_des_donnees(v, k)
    elif isinstance(x, list):
        for v in x:
            yield from textes_des_donnees(v, champ)
    elif isinstance(x, str) and langue.FRANCAIS.search(x) and " " in x:
        yield x


def connu(d, texte):
    """La traduction existe, telle quelle ou avec ses parties changeantes remplies."""
    return texte in d.dico or d.morceau(langue.propre(texte))[1]


def manquants(d=None):
    """{fichier à remplir: [textes français sans anglais]}"""
    d = d or langue.Dictionnaire(langue.lire())
    lire = lambda chemin: json.loads(chemin.read_text("utf-8"))
    sources = {"page.json": textes_du_code(),
               "conseils.json": [x for f in sorted((ICI / "notes/regles").glob("*.json")) for x in textes_des_donnees(lire(f))],
               "journal.json": [x for f in ("telephone/journal.json", "notes/etude.json") for x in textes_des_donnees(lire(ICI / f))]}
    return {nom: l for nom, textes in sources.items() if (l := [x for x in dict.fromkeys(textes) if not connu(d, x)])}


# ---------------------------------------------------------------- les notes des vidéos

CONSIGNE = """Traduis en anglais ces notes françaises sur le jeu vidéo Deadlock, pour des joueurs anglophones. Anglais simple et direct, tutoiement neutre (« you »), sans rien ajouter ni enlever.
Garde tels quels les noms de héros, d'objets, de compétences, les heures et les nombres (mais « 3,5 » devient « 3.5 » et « 28 000 » devient « 28,000 »).
Vocabulaire du jeu : sbires ou creeps = troopers ; caisses = crates ; orbes = orbs ; camp = camp ; vague = wave ; compétence = ability ; objet = item ; coéquipier = teammate ; esquive = dash ; glissade = slide ;
parade = parry ; corps à corps = melee ; bonus du pont = bridge buff ; toit = roof ; égouts = sewers ; ultime = ult ; joueur dont on parle = they ;
adversaire = opponent ; valider = confirm ou agree with, jamais validate ; « À copier : oui » = « Worth copying: yes ». Recopie chaque nombre et vérifie que « sans » et « ne… pas » ne se perdent pas.
Chaque texte a son numéro « n ». Réponds avec le même numéro et sa traduction dans « en », pour tous les textes sans exception."""
REPONSE = {"type": "object", "required": ["textes"], "properties": {"textes": {"type": "array", "items": {
    "type": "object", "required": ["n", "en"], "properties": {"n": {"type": "integer"}, "en": {"type": "string"}}}}}}
PAQUET = 5000  # signes par demande : au-delà, le modèle saute des textes


def textes_d_une_video(contenu):
    v = carnet.video_valide(contenu)
    textes = [f[k] for f in v["fiches"] for k in ("situation", "conseil", "details", "pourquoi", "erreur", "vu")]
    textes += [t for r in v["video"]["resumes"] for t in (r["resume"], *(x["quoi"] for x in r["deroule"]))]
    return [t for t in dict.fromkeys(t.strip() for t in textes) if t]


def traduire_carnet(gemini, notes=ICI / "notes", jusqua=float("inf")):
    """Complète notes/anglais/ : seulement les textes nouveaux. Renvoie (traduits, restants). S'arrête dès que Gemini ne répond plus."""
    faits = restants = 0
    ouvert = True
    for f in sorted((notes / "videos").glob("*.json")):
        cible = notes / "anglais" / f.name
        try:
            deja = langue.valide(cible.read_bytes())
        except (OSError, ValueError):
            deja = {}
        textes = textes_d_une_video(json.loads(f.read_text("utf-8")))
        dico = {t: deja[t] for t in textes if t in deja}  # une note retirée part aussi de l'anglais
        reste = [t for t in textes if t not in dico]
        while reste and ouvert and time.time() < jusqua:
            n, taille = 0, 0
            while n < len(reste) and (not n or taille + len(reste[n]) <= PAQUET):
                taille += len(reste[n])
                n += 1
            lot = dict(enumerate(reste[:n], 1))
            try:
                r = gemini.json([{"text": CONSIGNE}, {"text": json.dumps([{"n": i, "fr": t} for i, t in lot.items()], ensure_ascii=False)}], REPONSE)
            except coach.Erreur as e:
                print(f"Traduction arrêtée : {e}")
                ouvert = isinstance(e, coach.VideoIllisible)  # une réponse illisible ne concerne que ce paquet
                r = {"textes": []}
            recus = {lot[x["n"]]: x["en"].strip() for x in r["textes"] if isinstance(x, dict) and x.get("n") in lot and isinstance(x.get("en"), str) and x["en"].strip()}
            dico |= recus
            faits += len(recus)
            restants += n - len(recus)  # sauté par le modèle : au prochain passage
            reste = reste[n:]
            carnet.ecrire(cible, dico)
        restants += len(reste)
        if dico != deja:
            carnet.ecrire(cible, dico)
    return faits, restants


def carnet_en_anglais(minutes=9):
    # Le petit modèle seulement : le quota des vidéos n'est pas touché.
    gemini = coach.Gemini("ajoutee-par-le-proxy", ["gemini-flash-lite-latest"], delai=120)
    faits, restants = traduire_carnet(gemini, jusqua=time.time() + 60 * minutes)
    print(f"Carnet en anglais : {faits} textes traduits, {restants} à faire" + (" (python3 traduction.py --carnet)." if restants else "."))


def principal(args):
    coach.sorties_utf8()
    if "--carnet" in args:
        return carnet_en_anglais()
    manque = manquants()
    for nom, textes in manque.items():
        print(f"\ninterface/anglais/{nom} :\n" + json.dumps(dict.fromkeys(textes, ""), ensure_ascii=False, indent=0)[2:-2])
    print("Tout est traduit." if not manque else f"\n{sum(map(len, manque.values()))} textes à traduire.")


if __name__ == "__main__":
    principal(sys.argv[1:])
