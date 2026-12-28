"""Quelles parties méritent d'être revues ? Une note de 0 à 100, montrée sur 10, et les raisons en clair. Ni réseau ni fichier.

Une partie apprend beaucoup quand elle s'est jouée à peu de chose, quand tes choix ont pesé, et quand une erreur se répète.
Une partie pliée d'avance, dans un sens ou dans l'autre, apprend peu. La note classe des parties entre elles : elle ne dit pas si tu as bien joué.
"""
import recit
from communs import horodatage

NIVEAUX = ((6, "À revoir d'abord"), (4, "Utile"), (2, "Si tu as le temps"), (0, "Peu à apprendre"))  # sur 10, comme sur la page


def niveau(note):
    """3 : à revoir d'abord ; 0 : peu à apprendre."""
    return next(3 - i for i, (seuil, _) in enumerate(NIVEAUX) if int(note / 10 + .5) >= seuil)


def noter(b, derniere=None, suivis=()):
    """{note, niveau, mot, raisons}. derniere : la date de ta partie la plus récente. suivis : les héros que tu travailles."""
    c = b.get("chronique")
    if not b["comptee"] or not c or not b.get("avances"):
        return {"note": 0, "niveau": 0, "mot": "Non comptée", "raisons": []}
    points, avances = [], [v for _, v in b["avances"]]
    def ajouter(n, raison=None):
        points.append((n, raison))

    # 1. La partie était-elle encore à prendre ? L'écart compte moins quand tout le monde est riche.
    ouverts = [abs(v) <= max(3000, 6 * t) for t, v in b["avances"]]
    ajouter(25 * sum(ouverts) / len(ouverts), "La partie est restée longtemps serrée" if sum(ouverts) >= .7 * len(ouverts) else None)
    t, mieux = max(b["avances"], key=lambda q: q[1])
    if not b["victoire"] and mieux >= 6000:
        ajouter(min(22, 8 + mieux / 1500), f"Vous meniez de {recit.rond(mieux)} souls " + (f"à {horodatage(t)}" if t < b["avances"][-1][0] else "à la fin"))

    # 2. As-tu pesé dans le moment décisif ?
    if cle := recit.moment_cle(b):
        debut, _, fin, _ = cle
        sens = 1 if b["victoire"] else -1
        dedans = [f for f in c["combats"] if debut <= f["debut"] <= fin and sens * (f["tues"] - f["perdus"]) >= 1]
        mortes = [m for m, _ in c["miennes"] if debut <= m <= fin]
        absent = [f for f in dedans if any(p[1] == "toi" and not p[4] and p[5] > recit.LOIN for p in f["places"])]
        if not b["victoire"] and mortes:
            ajouter(14, f"Tu meurs au tournant de la partie, à {horodatage(mortes[0])}")
        elif not b["victoire"] and absent:
            ajouter(12, "Tu étais loin du combat décisif")

    # 3. Les erreurs : une qui se répète apprend plus qu'une erreur isolée.
    genres = [(m.get("verdict") or {}).get("genre") for m in b["morts"]]
    if n := genres.count("evitable"):
        ajouter(min(16, 3 + 4 * n), f"{n} de tes morts pouvaient s'éviter" if n > 1 else "Une de tes morts pouvait s'éviter")
    vite = sum("enchainee" in m["erreurs"] for m in b["morts"])
    if vite >= 2:
        ajouter(6, f"{vite} fois, tu meurs à peine revenu en jeu")

    # 4. Tes choix, comparés à ceux des meilleurs (decisions.py) : ceux qui pesaient encore sur la partie.
    rates = [m for m in b.get("moments") or [] if not m["bien"]]
    if rates:
        ajouter(min(14, 1.5 * sum(min(4, m["note"]) for m in rates)), f"{len(rates)} de tes choix sont à revoir" if len(rates) >= 3 else None)

    # 5. Ce qui te sert maintenant.
    if b["heros"] in suivis:
        ajouter(12, f"Tu travailles {b['heros']} en ce moment")
    if derniere:
        jours = (derniere - b["date"]) / 86400
        ajouter(max(0, 10 - jours), "Elle est toute récente" if jours < 2 else None)
    note = round(min(100, sum(n for n, _ in points)))
    raisons = [r for _, r in sorted(points, key=lambda p: -p[0]) if r]
    return {"note": note, "niveau": niveau(note), "mot": NIVEAUX[3 - niveau(note)][1], "raisons": raisons[:3]}


# ---------------------------------------------------------------- trois mots pour une partie

BIEN, MAL, NEUTRE = "bien", "mal", "neutre"


def mots_cles(b):
    """Trois mots au plus, du plus net au moins net : [mot, ton, ce que ça veut dire]. Au moins un reproche et un compliment s'il y en a.
    « team fight » donne aussi ses combats : [début, tués, perdus, avec toi]. La page les liste quand on touche le mot."""
    c, mes = b.get("chronique"), b["mesures"]
    if not b["comptee"] or not c or not b.get("avances"):
        return []
    mots = []
    def rapport(k, mot, haut, bas, texte, poids=1):
        """Un mot vert ou rouge quand la mesure s'écarte nettement de la référence."""
        if k not in mes or not mes[k][1]:
            return
        r = mes[k][0] / mes[k][1]
        if r >= haut or r <= bas:
            force = (r - 1) / (haut - 1) if r >= haut else (1 - r) / (1 - bas)
            mots.append((poids * min(force, 2.5), mot, BIEN if r >= haut else MAL, texte(*mes[k])))
    r = recit.rond
    rapport("souls9", "lane", 1.12, .9, lambda m, e: f"{r(m)} souls à 9 min, contre {r(e)} en face", 1.3)
    rapport("souls20", "farm", 1.12, .88, lambda m, e: f"{r(m)} souls à 20 min, contre {r(e)} pour tes coéquipiers")
    rapport("structures", "structures", 1.5, .55, lambda m, e: f"{r(m)} dégâts aux structures, contre {r(e)} pour tes coéquipiers", .9)
    rapport("degats", "dégâts", 1.35, .7, lambda m, e: f"{r(m)} dégâts aux héros, contre {r(e)} pour tes coéquipiers", .8)

    # Les combats à plusieurs : y étais-tu, et combien en avez-vous gagné ?
    grands = [f for f in c["combats"] if f["debut"] >= recit.APRES_LANE]
    dedans = [f for f in grands if any(p[1] == "toi" and (p[4] or p[5] <= recit.LOIN) for p in f["places"])]
    if len(grands) >= 4:
        manques = [f for f in grands if f not in dedans and f["perdus"] > f["tues"]]
        gagnes = sum(f["tues"] > f["perdus"] for f in dedans)
        def liste(l):
            return [[f["debut"], f["tues"], f["perdus"], f in dedans] for f in l]
        if len(manques) >= 3 and len(manques) > .35 * len(grands):
            mots.append((1 + .3 * len(manques), "team fight", MAL, f"{len(manques)} combats perdus sans toi", liste(manques)))
        elif len(dedans) >= 4 and gagnes >= .7 * len(dedans):
            mots.append((1.2 * gagnes / len(dedans) + .3, "team fight", BIEN, f"{gagnes} combats gagnés sur {len(dedans)} avec toi", liste(dedans)))
        elif len(dedans) >= 4 and gagnes <= .3 * len(dedans):
            mots.append((1.6 - gagnes / len(dedans), "team fight", MAL, f"{gagnes or 'aucun'} combat{'s' if gagnes > 1 else ''} gagné{'s' if gagnes > 1 else ''} sur {len(dedans)} avec toi", liste(dedans)))

    genres = [m["genre"] for m in b.get("moments") or []]
    if (n := genres.count("mauvais_combat")) >= 2:
        mots.append((.9 + .3 * n, "combats forcés", MAL, f"{n} combats engagés avec peu de chances de les gagner"))
    if (n := genres.count("avance_perdue") + genres.count("carte_ouverte")) >= 2:
        mots.append((.8 + .3 * n, "occasions", MAL, f"{n} fois, la carte était ouverte et rien n'a été pris"))
    elif genres.count("avance_prise") >= 2:
        mots.append((1.2, "occasions", BIEN, "des combats gagnés, puis transformés en structures"))
    apres = [t["apres"] for t in (b.get("farm") or [])[:3]]
    waves, jungle = sum(sum(a.values()) for a in apres), sum(a["jungle"] for a in apres)
    if waves >= 8 and jungle <= .08 * waves:
        mots.append((1.2, "jungle", MAL, f"après {waves} waves, {jungle or 'aucun'} passage{'s' if jungle > 1 else ''} en jungle"))
    elif waves >= 8 and jungle >= .3 * waves:
        mots.append((1.2, "jungle", BIEN, f"après {waves} waves, {jungle} passages en jungle"))

    evitables = sum((m.get("verdict") or {}).get("genre") == "evitable" for m in b["morts"])
    n = b["kda"][1]
    if evitables >= 2:
        mots.append((.5 + .45 * evitables, "placement", MAL, f"{evitables} morts évitables"))
    elif "morts" in mes and mes["morts"][1] >= 3 and n <= .5 * mes["morts"][1]:
        mots.append((1.4, "survie", BIEN, f"{n} mort{'s' if n > 1 else ''}, contre {round(mes['morts'][1])} pour tes coéquipiers"))

    avances = [v for _, v in b["avances"]]
    if not b["victoire"] and max(avances) >= 10000:
        mots.append((1.9, "avance perdue", MAL, f"vous meniez de {r(max(avances))} souls"))
    if b["victoire"] and min(avances) <= -8000:
        mots.append((1.9, "remontée", BIEN, f"vous aviez {r(min(avances))} souls de retard"))
    if "participation" in mes and mes["participation"][0] <= .6 * mes["participation"][1]:
        mots.append((1.5, "passif", NEUTRE, f"tu participes à {round(mes['participation'][0])} % des kills, contre {round(mes['participation'][1])} %"))
    if not any(abs(v) > max(3000, 6 * t) for t, v in b["avances"]):
        mots.append((.9, "serrée", NEUTRE, "l'écart est resté petit du début à la fin"))
    elif c["duree"] < 25 * 60:
        mots.append((.6, "expédiée", NEUTRE, f"finie en {b['duree']}"))
    if c["duree"] >= 45 * 60:
        mots.append((.8, "très longue", NEUTRE, b["duree"]))

    mots.sort(key=lambda m: -m[0])
    choisis = mots[:3]
    for ton in (BIEN, MAL):  # une défaite a aussi ses réussites, une victoire ses défauts
        if len(choisis) == 3 and not any(m[2] == ton for m in choisis) and (autre := next((m for m in mots if m[2] == ton), None)):
            choisis[2] = autre
    return [list(m[1:]) for m in choisis]


def lecon(mots):
    """La leçon de la partie en une phrase, tirée du reproche le plus net, sinon du premier mot : {mot, ton, texte}."""
    if not mots:
        return None
    mot, ton, texte, *_ = next((m for m in mots if m[1] == MAL), mots[0])
    return {"mot": mot, "ton": ton, "texte": f"{texte[0].upper()}{texte[1:]}."}
