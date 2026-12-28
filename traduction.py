"""L'anglais : trouve les textes français du code et des conseils, et dit lesquels ne sont pas encore traduits.

    python3 traduction.py                 ce qui manque dans anglais/*.json (à remplir à la main)
    python3 traduction.py --carnet        traduit les nouvelles notes de vidéos avec Gemini (voir nuage.py)

La page et la pop-up gardent leurs textes en français. interface/langue.js et langue.py les remplacent au dernier moment,
d'après anglais/*.json : {"texte français": "texte anglais"}. Une partie qui change s'écrit {} dans le français, {1}, {2}… dans l'anglais.
"""
import ast
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
MOTS = re.compile(r"[a-zàâäçéèêëîïôöùûüœ]+", re.I)
FRANCAIS = set("""le la les un une des du de et ou où à au aux en dans sur sous avec sans pour par pas plus moins ne ni que qui quoi dont
ton ta tes toi tu te il ils elle elles on nous vous vos votre leur leurs son sa ses ce cet cette ces est sont était étais fait dit
seul seule mort morts tué tués partie parties souls9 conseil conseils avant après puis chez contre jamais toujours aucun aucune rien""".split())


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
