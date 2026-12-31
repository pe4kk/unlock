"""Ce qu'Unlock sait du jeu, avec ses preuves : notes/connaissances.json.

    python3 connaissances.py    réécrit la version à lire (notes/connaissances.md) et liste ce qu'il faut revérifier

Une ligne par fait : le fait, pourquoi, quand il sert, ses limites, ses preuves, le patch et le jour où il a été vérifié.
    sûr        deux preuves de sources différentes, dont une au moins qui ne vient pas de Gemini
    probable   une seule source sérieuse, ou une note de Helium (preuve de type « note »)
    contesté   deux sources se contredisent sur la même situation et après le même patch. Comparer d'abord les dates et le contexte :
               deux avis se complètent souvent, et un objet peu acheté ne contredit pas celui qui le conseille
    déduit     un raisonnement, que personne n'a dit ni montré
apres_patchs dit si le fait tient toujours : confirmé (preuve plus récente que le dernier patch qui en parle), inchangé (preuve plus
ancienne, aucune note de patch lue n'en parle), à revérifier. À chaque patch : lire ses notes, corriger, changer DERNIER_PATCH.
Seuls les faits sûrs et récents partent dans la demande faite à Gemini (coach.py) : une erreur s'y répéterait dans chaque note.
"""
import datetime as dt
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
FICHIER = ICI / "notes" / "connaissances.json"
CERTITUDES = ["sûr", "probable", "contesté", "déduit"]
DERNIER_PATCH = "2026-12-22"  # dernier patch de Valve pris en compte. Les notes officielles : https://api.deadlock-api.com/v2/patches (nouvelles Steam recopiées). Lues en entier du 30/10 au 22/12
JOURS = 60  # au-delà, un fait n'est plus envoyé tant qu'il n'a pas été revérifié


def lire(fichier=FICHIER):
    return json.loads(fichier.read_text("utf-8")) if fichier.exists() else []  # absent d'un Unlock installé : seul le passage quotidien s'en sert


def perime(fait, jour=None):
    return ((jour or dt.date.today()) - dt.date.fromisoformat(fait["verifie"])).days > JOURS


def consigne(faits=None, jour=None):
    """Les faits sûrs, à la fin de la demande faite à Gemini."""
    surs = [f["fait"] for f in (lire() if faits is None else faits) if f["certitude"] == "sûr" and f["apres_patchs"] != "à revérifier" and not perime(f, jour)]
    if not surs:
        return ""
    return ("\n\nFaits du jeu déjà vérifiés, pour mieux comprendre ce que tu vois et entends :\n" + "\n".join(f"- {f}" for f in surs) +
            "\nIls ne viennent pas de l'extrait : n'en fais jamais une fiche s'il ne les dit pas ou ne les montre pas. S'il dit "
            "clairement le contraire, écris ce qu'il dit et finis details par « Contredit un fait connu ».")


def a_lire(faits):
    """La même chose, pour quelqu'un qui ne lit pas le JSON."""
    lignes = ["# Ce qu'Unlock sait du jeu", "", "Écrit par `connaissances.py` : corriger `connaissances.json`, pas ce fichier."]
    for c in CERTITUDES:
        for i, f in enumerate(f for f in faits if f["certitude"] == c):
            if not i:
                lignes += ["", f"## {c.capitalize()}"]
            lignes += ["", f"**{f['fait']}**"]
            lignes += [f"- {nom} : {f[cle]}" for nom, cle in (("Pourquoi", "pourquoi"), ("Quand", "quand"), ("Limites", "limites")) if f[cle]]
            for p in f["preuves"]:
                s = p.get("seconde")
                ou = f"[{p['source']}, {s // 60}:{s % 60:02d}](https://youtu.be/{p['video']}?t={s})" if p["type"] == "vidéo" else f"[{p['source']}]({p['lien']})" if "lien" in p else p["source"]
                lignes.append(f"- Preuve du {p['date']} : {ou}, {p['dit']}")
            lignes.append(f"- Vérifié le {f['verifie']}, jusqu'au patch du {f['patch']} : {f['apres_patchs']}")
    return "\n".join(lignes) + "\n"


if __name__ == "__main__":
    import coach
    coach.sorties_utf8()
    tous = lire()
    FICHIER.with_suffix(".md").write_text(a_lire(tous), encoding="utf-8")
    for f in tous:
        if perime(f) or f["patch"] < DERNIER_PATCH or f["apres_patchs"] == "à revérifier":
            print(f"À revérifier : {f['fait']}")
    print(f"{len(tous)} faits, dont {sum(f['certitude'] == 'sûr' for f in tous)} sûrs.")
