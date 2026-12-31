"""Tes achats dans une partie : la liste, ce que les joueurs Eternus achètent avec le même héros, et les morts avec trop de souls en poche. Ni réseau, ni fichier autre que notes/achats.json.

Les morts « riches » séparent les niveaux (31 décembre 2026, 480 parties ranked Eternus et 480 de Acolyte à Ritualist) : 22 % des morts après 9 min chez les Eternus,
35 % plus bas, et autant dans les victoires que dans les défaites. La liste des objets, elle, n'est qu'une habitude : jamais un reproche.
"""
import json
from pathlib import Path

REPERES = json.loads(chemin.read_text(encoding="utf-8")) if (chemin := Path(__file__).with_name("notes") / "achats.json").exists() else None
DE_QUOI_ACHETER = 3200     # souls
APRES = 9 * 60
PLACES = 12                # objets : au-delà, garder ses souls est normal
FIN = 30                   # secondes : dans la dernière défense, on n'a plus le temps d'acheter
AU_MOINS, NET = 3, 1.5     # morts riches, et combien de fois plus que les Eternus : vrai dans 8 % de leurs parties, 22 % à plus bas rang
COURANT, RARE = 50, 10     # % des joueurs Eternus du même héros


def prix(numero):
    return REPERES["prix"].get(str(numero))


def relever(joueur, duree):
    """{"liste": [[seconde, numéro de l'objet, seconde de vente ou None]], "poches": [[seconde de la mort, souls non dépensées]]}, ou None sans repères.
    Valve relève la richesse toutes les 3 à 5 minutes : entre deux relevés, on avance tout droit."""
    if not REPERES:
        return None
    tous = [(i["game_time_s"], i["item_id"], i.get("sold_time_s") or 0, (i.get("flags") or 0) & 1) for i in joueur.get("items") or [] if prix(i["item_id"])]
    points = [(0, 0), *((s["time_stamp_s"], s.get("net_worth") or 0) for s in joueur.get("stats") or [])]
    poches = []
    for t in sorted(m["game_time_s"] for m in joueur.get("death_details") or []):
        apres = next((n for n, p in enumerate(points) if p[0] >= t), None)
        if t < APRES or duree - t < FIN or not apres:
            continue
        (a, u), (b, v) = points[apres - 1], points[apres]
        tenus = [n for d, n, vendu, _ in tous if d < t and not 0 < vendu < t]
        if len(tenus) < PLACES:
            poches.append([t, max(0, round(u + (v - u) * (t - a) / max(1, b - a)) - sum(map(prix, tenus)))])
    # Un objet qui en devient un autre n'est pas vendu : il reste dans la liste, sans heure de vente.
    return {"liste": [[t, n, vendu if vendu and not monte else None] for t, n, vendu, monte in sorted(tous)], "poches": poches if tous else []}


def riches(b):
    """[morts avec de quoi acheter, morts regardées, ce qu'un joueur Eternus aurait aux mêmes minutes, leurs instants], ou None."""
    poches = (b.get("achats") or {}).get("poches") or []
    if not poches or not REPERES:
        return None
    attendu = sum(next(part for debut, part in reversed(REPERES["riches"]) if t >= debut) for t, _ in poches)
    instants = [t for t, n in poches if n >= DE_QUOI_ACHETER]
    return [len(instants), len(poches), round(attendu, 1), instants]


def trop_riche(b):
    r = riches(b)
    return bool(r and r[0] >= AU_MOINS and r[0] >= NET * r[2])


def raconter(b, objets):
    """Ce que montre la rubrique « Tes achats ». objets : {numéro: [nom, image]}."""
    l = (b.get("achats") or {}).get("liste") or []
    if not l or not REPERES:
        return None
    eux = REPERES["heros"].get(b["heros"]) or {"parties": 0, "objets": []}
    habitude = {n: (part, minute) for n, part, minute in eux["objets"]}
    siens = {n for _, n, _ in l}
    compris = set(siens)  # avoir l'objet plus cher, c'est avoir ceux qu'il remplace
    for n in siens:
        compris.update(REPERES["bases"].get(str(n), ()))
    fin = (b.get("chronique") or {}).get("duree") or 0
    manquent = [[objets[n][0], part, minute] for n, part, minute in eux["objets"] if part >= COURANT and n not in compris and n in objets and 60 * minute < fin]
    r = riches(b)
    return {"liste": [[t, objets[n][0], prix(n), vendu, *(habitude.get(n) or (None, None))] for t, n, vendu in l if n in objets],
            "manquent": sorted(manquent, key=lambda x: -x[1])[:4], "parties": eux["parties"], "riches": r, "trop": trop_riche(b)}


def consigne(b):
    """La consigne à donner quand trop de morts arrivent les poches pleines, ou None."""
    if not trop_riche(b):
        return None
    n, total, *_ = riches(b)
    return {"sujet": "poche", "de": "mesure", "phrase": "Va acheter avant le prochain combat quand tu as 3 200 souls ou plus en poche.", "mesure": None,
            "texte": f"{n} de tes {total} morts après 9 min arrivent avec de quoi acheter un objet à 3 200 souls.", "choix": None, "mort": None, "parties": None}
