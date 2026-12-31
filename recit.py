"""Raconte une partie en dix lignes. Ni réseau ni fichier.

1. chronique() garde les faits utiles d'une partie : combats, structures, positions. analyse.py l'appelle une fois.
2. raconter() en tire le bilan affiché : ce qui a décidé la partie, ton rôle, et quoi travailler.

Un combat, une structure ou une avance concernent toute l'équipe : le texte dit « vous ». « Tu » reste pour ce que le joueur a fait.
Il reste toujours quelque chose à travailler, même sans une seule mort.
"""
import math

import analyse
import moteur
from communs import horodatage

COMBAT = 3           # morts, au moins
PAUSE, ETENDUE = 20, 80   # deux morts du même combat : moins de 20 s et de 80 m d'écart
LOIN = 80            # mètres : au-delà, tu n'étais pas dans ce combat
SUITE = 90           # secondes : ce qui tombe juste après un combat
APRES_LANE = 12 * 60
LANE = {1: "jaune", 5: "jaune", 3: "bleue", 7: "bleue", 4: "verte", 8: "verte"}  # numéros de Valve, vérifiés sur dix parties
POIDS = analyse.POIDS
# À 9 min, absents de meilleurs.json : 23 et 55 joueurs du haut des classements du héros, 229 et 546 parties d'après City Never Sleeps (moyenne de chacun, puis médiane).
STRUCTURES9 = {"Violet": 900, "Paradox": 1500}


# ---------------------------------------------------------------- les faits

def chronique(info, moi, trajets):
    """Tout ce qui s'est passé, vu de ton équipe. Les héros sont donnés par leur numéro."""
    joueurs, chutes = info["players"], []
    for j in joueurs:
        for m in j.get("death_details") or []:
            if m.get("death_pos"):
                chutes.append((m["game_time_s"], j, (m["death_pos"]["x"], m["death_pos"]["y"])))
    chutes.sort(key=lambda c: c[0])
    groupes = []
    for c in chutes:
        for g in reversed(groupes):
            if c[0] - g[-1][0] <= PAUSE and any(math.dist(c[2], q[2]) <= ETENDUE * analyse.UNITES_PAR_METRE for q in g):
                g.append(c)
                break
        else:
            groupes.append([c])
    combats = []
    for g in groupes:
        if len(g) < COMBAT:
            continue
        debut = g[0][0]
        centre = tuple(sum(q[2][k] for q in g) / len(g) for k in (0, 1))
        places = []
        for j in joueurs:
            chute = next((q[2] for q in g if q[1] is j), None)
            p = trajets.position(j["player_slot"], debut - 3) if analyse.en_vie(j, debut - 1) else chute  # revenu pendant le combat : là où il meurt
            if p:
                metres = math.dist(p, centre) / analyse.UNITES_PAR_METRE
                places.append([j["hero_id"], "toi" if j is moi else "allie" if j["team"] == moi["team"] else "ennemi",
                               *analyse.sur_carte(*p), chute is not None, round(metres)])
        combats.append({"debut": debut, "fin": g[-1][0], "perdus": sum(q[1]["team"] == moi["team"] for q in g),
                        "tues": sum(q[1]["team"] != moi["team"] for q in g), "centre": analyse.sur_carte(*centre), "places": places})
    prises = [[o["destroyed_time_s"], o["team"] != moi["team"], analyse.nom_objectif(o["team_objective_id"]), LANE.get(o["team_objective_id"])]
              for o in info.get("objectives") or [] if o.get("destroyed_time_s") and o["team_objective_id"]]  # 0 : la fin de la partie
    prises += [[b["destroyed_time_s"], b.get("team_claimed") == moi["team"], "Mid Boss", None] for b in info.get("mid_boss") or [] if b.get("destroyed_time_s")]
    return {"duree": info.get("duration_s") or 0, "combats": combats, "prises": sorted(prises, key=lambda p: p[0]),
            "morts": [[t, j["hero_id"], "toi" if j is moi else "allie" if j["team"] == moi["team"] else "ennemi", *analyse.sur_carte(*p)] for t, j, p in chutes],
            "miennes": sorted([m["game_time_s"], m.get("death_duration_s") or 0] for m in moi.get("death_details") or [])}


# ---------------------------------------------------------------- les mots

def rond(n):
    """Un ordre de grandeur suffit : 27 996 se lit 28 000."""
    n = abs(n)
    return moteur.milliers(round(n, -3) if n >= 10000 else round(n, -2))


def liste(mots):
    return mots[0] if len(mots) == 1 else f"{', '.join(mots[:-1])} et {mots[-1]}"


def butin(prises):
    noms = [p[2] for p in prises]
    def dire(nom):
        n = noms.count(nom)
        if nom == "Patron":
            return "la première phase du Patron"
        return "le Mid Boss" if nom == "Mid Boss" else f"{n} {nom}{'s' if n > 1 else ''}"
    return liste([dire(n) for n in dict.fromkeys(sorted(noms, key=lambda n: -POIDS[n]))])


def valeur(prises):
    return sum(POIDS[p[2]] for p in prises)


# ---------------------------------------------------------------- le bilan

def loin(f):
    """Ta place dans ce combat si tu en étais loin, et en vie. Mort, tu n'as pas de place."""
    moi = next((p for p in f["places"] if p[1] == "toi"), None)
    return moi if moi and moi[5] > LOIN and not moi[4] else None


def sans_toi(b):
    """Les combats perdus où tu aurais pu être : après la lane, en vie, loin, ailleurs qu'à la base, et pas dans les dernières secondes. Le seul compte, partout."""
    c = b["chronique"]
    return [f for f in c["combats"] if f["debut"] >= APRES_LANE and f["perdus"] > f["tues"] and loin(f)
            and c["duree"] - f["debut"] > SUITE and moteur.situer(loin(f)[2:4], b.get("sud"), None)[0] != "base"]  # rentrer acheter n'est pas une erreur


def moment_cle(b):
    """La période où l'écart a le plus bougé dans le sens du résultat, tant que la partie était encore ouverte.
    Jamais avant le dernier moment où les futurs perdants menaient nettement : la partie n'était pas encore décidée."""
    sens, points = 1 if b["victoire"] else -1, [[0, 0], *b["avances"]]
    def poids(k):
        avant, apres = points[k - 1][1] * sens, points[k][1] * sens
        return (apres - avant) * (1 if avant < 10000 else .5 if avant < 20000 else .25)
    encore = max((i for i, q in enumerate(points) if q[1] * sens <= -8000), default=0)
    k = max(range(encore + 1, len(points)), key=poids, default=0)
    return (*points[k - 1], *points[k]) if k and poids(k) >= 3000 else None


def raconter(b, terrain):
    """Le bilan d'une partie : un titre et quelques phrases, dont deux au plus avec une carte. None sans relevé de positions."""
    c = b.get("chronique")
    if not c or not b.get("avances"):
        return None
    ou = lambda p: moteur.situer(p, b.get("sud"), terrain)[1] if b.get("sud") is not None else None
    dans = lambda debut, fin, nous=None: [p for p in c["prises"] if debut <= p[0] <= fin and nous in (None, p[1])]
    mort_a = lambda t: any(m < t < m + d for m, d in c["miennes"])  # mourir en premier dans un combat, c'est y être
    mes, victoire, duree, lignes = b["mesures"], b["victoire"], c["duree"], []
    titre, court = resultat(b)

    def carte(f, large=False):
        vus = [p[2:4] for p in f["places"] if p[4] or p[1] == "toi"] or [f["centre"]]
        milieu = [(min(v) + max(v)) / 2 for v in zip(*vus)]
        large = large or max(max(v) - min(v) for v in zip(*vus)) > .34  # trop dispersés pour un gros plan
        vue = [.5, .5, 1] if large else [*(min(1 - .19, max(.19, v)) for v in milieu), .38]
        return {"vue": vue, "t": f["debut"] - 3, "film": monter(f.get("film"), vue), "pions": [p[:5] for p in f["places"]],
                "tombees": [[p[3], p[2], p[1]] for p in dans(0, f["debut"]) if p[3]], "temps": horodatage(f["debut"]), "lieu": ou(f["centre"])}

    # 1. la lane
    if "souls9" in mes:
        moi = mes["souls9"][0]
        nous, eux = b.get("duo9") or mes["souls9"]
        mot = "gagnée" if nous >= 1.1 * eux else "perdue" if nous <= .9 * eux else "à égalité"
        seul = f" Toi : {rond(moi)}." if abs(nous - moi) > 1 else ""
        lignes.append({"nom": "Ta lane", "texte": f"{mot}, {rond(nous)} souls{' en moyenne' if seul else ''} à 9 min contre {rond(eux)}.{seul}"})

    # 2. ce qui a décidé la partie
    cle = moment_cle(b)
    dits = []  # combats déjà racontés
    if cle:
        debut, avant, fin, apres = cle
        phrase = f"de {horodatage(debut)} à {horodatage(fin)}, {evolution(avant, apres)}."
        sens = 1 if victoire else -1
        lies = [f for f in c["combats"] if debut <= f["debut"] <= fin and sens * (f["tues"] - f["perdus"]) >= 1]
        f = max(lies, key=lambda f: 2 * sens * (f["tues"] - f["perdus"]) + valeur(dans(f["debut"], f["fin"] + SUITE, victoire)), default=None)
        if f:
            dits.append(f)
            suite, moi = dans(f["debut"], f["fin"] + SUITE, victoire), any(p[1] == "toi" and p[4] for p in f["places"])
            plus, moins = sorted((f["tues"], f["perdus"]), reverse=True)
            phrase += f" Combat {'gagné' if victoire else 'perdu'} {plus} mort{'s' if plus > 1 else ''} à {moins}"
            phrase += f", puis {'vous prenez' if victoire else 'ils prennent'} {butin(suite)}." if suite else "."
            if mort_a(f["debut"]):
                phrase += " Tu étais déjà mort."
            elif moi:
                absence = next((d for t, d in c["miennes"] if f["debut"] <= t <= f["fin"]), 0)
                phrase += f" Tu y meurs : {absence} s d'absence." if absence >= 40 else " Tu y meurs."
            elif aussi := next((q for q in c["miennes"] if f["debut"] <= q[0] <= f["fin"] + 10), None):  # mort plus loin, au même moment
                phrase += f" Tu meurs aussi, à {horodatage(aussi[0])} : {aussi[1]} s d'absence."
            elif loin(f):
                lieu = ou(loin(f)[2:4])
                phrase += f" Tu étais loin{f', {lieu}' if lieu else ''}."
            lignes.append({"nom": "Le tournant", "texte": phrase, "carte": carte(f, large=mort_a(f["debut"]) or bool(loin(f)))})
        else:
            tombes = [m for m in c["morts"] if debut < m[0] <= fin]
            nous, suite = sum(m[2] != "ennemi" for m in tombes), dans(debut + 1, fin, victoire)
            phrase += f" Pas de gros combat, mais {nous} mort{'s' if nous > 1 else ''} chez vous et {len(tombes) - nous} chez eux."
            if suite:
                phrase += f" {'Vous prenez' if victoire else 'Ils prennent'} {butin(suite)}."
            lignes.append({"nom": "Le tournant", "texte": phrase, **({"carte": {
                "vue": [.5, .5, 1], "pions": [[h, qui, x, y, True] for _, h, qui, x, y in tombes],
                "tombees": [[p[3], p[2], p[1]] for p in dans(0, fin) if p[3]], "temps": f"{horodatage(debut)} à {horodatage(fin)}"}} if tombes else {})})

    # 3. ce que tu as bien fait
    if forces := points_forts(b):
        lignes.append({"nom": "Bien joué", "texte": f"{liste(forces)}."})

    # 4. ce qu'il reste à travailler : les deux plus nets, jamais deux fois le même sujet
    pistes = a_travailler(b, c, dits, ou, dans)
    choisies = []
    for note, mesure, texte, f in sorted(pistes, key=lambda p: -p[0]):
        if len(choisies) < 2 and mesure not in {x["mesure"] for x in choisies}:
            choisies.append({"nom": "À travailler", "texte": texte, "mesure": mesure, **({"carte": carte(f, large=True)} if f else {})})
    periode = {"debut": cle[0], "avant": cle[1], "fin": cle[2], "apres": cle[3]} if cle else None
    return {"titre": titre, "court": court, "periode": periode, "lignes": lignes + choisies}


def resultat(b):
    """Le résultat, avec ce que le score ne dit pas."""
    a = b["avances"]
    if b["victoire"]:
        t, pire = min(a, key=lambda q: q[1])
        if pire <= -8000:
            return f"Vous étiez à {rond(pire)} souls de retard à {horodatage(t)}, et vous gagnez.", "Victoire renversée"
        haut, mieux = max(a, key=lambda q: q[1])
        creux = min((q for q in a if q[0] > haut), key=lambda q: q[1], default=None)
        if mieux >= 10000 and creux and creux[1] <= 2000:
            return f"Vous meniez de {rond(mieux)} souls à {horodatage(haut)}, ils reviennent, et vous gagnez quand même.", "Gagnée malgré leur retour"
        tete = next((a[k][0] for k in range(len(a)) if all(v > 2000 for _, v in a[k:])), None)
        return (f"Devant à partir de {horodatage(tete)}, et jusqu'au bout.", f"Devant dès {horodatage(tete)}") if tete and tete < a[-1][0] else ("Une partie serrée jusqu'à la fin.", "Serrée jusqu'à la fin")
    t, mieux = max(a, key=lambda q: q[1])
    if mieux >= 10000:
        return f"Vous meniez de {rond(mieux)} souls à {horodatage(t)}, et vous perdez quand même.", f"Vous meniez de {rond(mieux)} souls"
    if sum(v < 0 for _, v in a) >= .75 * len(a):
        return "Votre équipe était derrière presque toute la partie.", "Derrière presque tout le long"
    k = max(k for k, q in enumerate(a) if q[1] >= 0) if any(v >= 0 for _, v in a) else 0
    return f"Une partie serrée jusqu'à {horodatage(a[k][0])}, puis l'écart se creuse.", f"Serrée jusqu'à {horodatage(a[k][0])}"


def ecart(b, t):
    """L'avance de ton équipe au dernier relevé avant cet instant."""
    return next((v for s, v in reversed(b["avances"]) if s <= t), 0)


def evolution(avant, apres):
    if avant > 1000 and apres < -1000:
        return f"vos {rond(avant)} souls d'avance deviennent {rond(apres)} de retard"
    if avant < -1000 and apres > 1000:
        return f"vos {rond(avant)} souls de retard deviennent {rond(apres)} d'avance"
    if abs(avant) <= 1000:
        return f"l'égalité devient {rond(apres)} souls {'d’avance' if apres > 0 else 'de retard'}".replace("’", "'")
    if avant * apres > 0:
        return f"{'votre avance' if apres > 0 else 'votre retard'} passe de {rond(avant)} à {rond(apres)} souls"
    return f"{'votre avance' if avant > 0 else 'votre retard'} de {rond(avant)} souls disparaît"


PHASES = "Lane", "Mid game", "Late game"
# Un compliment suit la même exigence qu'un reproche : 1er ou 2e des 12 joueurs, et nettement devant la moyenne des autres.
# Relevé le 28 décembre 2026 sur 1 000 parties : chaque ligne sort dans 10 à 20 % des phases d'un joueur quelconque, et dans 25 à 40 % de celles des pros.
SALUER = {"souls": lambda n, x, y: f"N° {n} des 12 joueurs en souls : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "degats": lambda n, x, y: f"N° {n} des 12 joueurs en dégâts aux héros : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "structures": lambda n, x, y: f"N° {n} des 12 joueurs en dégâts aux structures : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "jungle": lambda n, x, y: f"N° {n} des 12 joueurs en souls de jungle : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "caisses": lambda n, x, y: f"N° {n} des 12 joueurs en souls de caisses : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "soins": lambda n, x, y: f"N° {n} des 12 joueurs pour les soins et boucliers aux alliés : {rond(x)}, contre {rond(y)} en moyenne pour les autres.",
          "denies": lambda n, x, y: f"N° {n} des 12 joueurs en denies : {x}, contre {y:.0f} en moyenne pour les autres." if y >= 1 else f"N° {n} des 12 joueurs en denies : {x}, contre moins d'un en moyenne pour les autres.",
          "kills": lambda n, x, y: f"N° {n} des 12 joueurs en kills et assists : {x}, contre {y:.0f} en moyenne pour les autres." if y >= 1 else f"N° {n} des 12 joueurs en kills et assists : {x}, contre moins d'un en moyenne pour les autres."}
AU_MOINS = {"denies": 3, "kills": 3, "caisses": 300, "soins": 500, "structures": 500, "jungle": 300}  # en dessous, être devant ne veut rien dire


def raconter_phases(b, choix, morts):
    """La partie en lane, mid game et late game : [{nom, de, a, bien: [{texte, choix?}], moins: […]}], deux ou trois faits au plus de chaque côté.
    Une phase où rien ne ressort reste vide, et la page le dit : aucun compliment pour remplir."""
    import decisions
    sortie, dits = [], set()
    poids = ((decisions.MEILLEURS or {}).get("poids_des_heros") or {}).get(b.get("heros")) or {}
    naturel = {k: max(1, poids.get(m, 1)) for k, m in (("souls", "souls20"), ("degats", "degats"), ("structures", "structures"), ("jungle", "jungle9"), ("caisses", "caisses9"))}  # ce que ton héros fait de plus que les autres ne vaut pas un compliment
    for nom, (debut, fin, faits) in zip(PHASES, b.get("phases") or ()):
        la = lambda t: debut <= t < fin
        devant = [(k in dits, -x / max(y, .1), k) for k, (n, x, y) in faits.items() if k in SALUER and n <= 2 and x >= max(1.2 * y * naturel.get(k, 1), AU_MOINS.get(k, 1))]
        bien = []
        for _, _, k in sorted(devant)[:2]:
            dits.add(k)
            bien.append({"texte": SALUER[k](*faits[k])})
        n, x, y = faits["morts"]
        if x == 0 and y >= 1.5:
            bien.append({"texte": f"Aucune mort, quand les autres en ont {y:.0f} en moyenne."})
        siens = sorted(((i, c) for i, c in enumerate(choix) if la(c["heure"])), key=lambda c: -c[1]["note"])
        bien += [{"texte": f"{c['titre']}. {c['texte'].split('. ')[0].rstrip('.')}.", "choix": i, "heure": c["heure"]} for i, c in siens if c["bien"]][:1]
        moins = [{"texte": f"{c['titre']}. {c.get('precis') or c['texte'].split('. ')[0].rstrip('.') + '.'}", "choix": i, "heure": c["heure"]} for i, c in siens if not c["bien"]][:2]
        if len(moins) < 2:
            moins += [{"texte": f"Mort évitable. {m['points'][0]['titre']}.", "heure": m["seconde"]} for m in morts
                      if la(m["seconde"]) and m.get("choix") is None and (m.get("verdict") or {}).get("genre") == "evitable" and m["points"]][:1]
        n, x, y = faits["souls"]
        if n >= 11 and x <= .75 * y:
            moins.append({"texte": f"N° {n} des 12 joueurs en souls : {rond(x)}, contre {rond(y)} en moyenne pour les autres.", "mesure": "souls20" if debut else "souls9"})
        n, x, y = faits["morts"]
        if n == 1 and x >= max(3, 1.75 * y):
            moins.append({"texte": f"{x} morts, contre {y:.0f} en moyenne pour les autres.", "mesure": "morts" if debut else "morts9"})
        sortie.append({"nom": nom, "de": debut, "a": fin, "bien": bien[:3], "moins": moins[:3]})
    return sortie


def coup_dit(coup, classes):
    """Le nom d'un coup du replay : « Static Charge (Seven) », « les tirs de Haze »… None si on ne sait pas le nommer."""
    heros, sort = coup[:2]
    nom = (classes.get(sort) or classes.get(sort.removesuffix("_dot")) or [None])[0]
    if sort.startswith("citadel_weapon") or nom == "Gun Damage":
        return f"les tirs de {heros}"
    return f"la mêlée de {heros}" if "melee" in sort and nom == "Melee" else f"{nom} ({heros})" if nom else None


def constats(m, classes, vu=None):
    """Des faits sur une mort, jamais un reproche : les pros meurent autant quand trois ennemis arrivent d'un coup (relevé le 28 décembre 2026, 3 176 joueurs)."""
    l = []
    if m.get("arrivee"):
        avant, apres, qui, kills, morts = m["arrivee"][:5]
        l.append("Dix secondes avant ta mort, un seul ennemi était à moins de 40 m de toi." if avant else "Dix secondes avant ta mort, aucun ennemi n'était à moins de 40 m de toi.")
        l.append(f"Deux secondes avant, ils étaient {apres}.")
        l.append({"eux": "Ce sont eux qui sont venus vers toi.", "toi": "C'est toi qui es allé vers eux.", "tous": "Vous avez avancé les uns vers les autres."}[qui])
        gagne = (m.get("verdict") or {}).get("gagne") or []
        if kills > morts:
            l.append(f"Pendant ce temps, ton équipe fait ailleurs {kills - morts} kills de plus que l'adversaire." if kills - morts > 1 else "Pendant ce temps, ton équipe fait ailleurs un kill de plus que l'adversaire.")
        elif gagne:
            l.append(f"Pendant ce temps, ton équipe prend {butin([(0, 0, n) for n in gagne])}.")
    vu = vu or {}
    if m.get("arrivee") and vu.get("carte"):
        montres, arrivants = vu["carte"]
        vivants = m["arrivee"][6]
        l.insert(1, "Ta minimap ne montrait alors aucun ennemi." if not montres
                 else f"Ta minimap montrait alors {montres} ennemis sur {vivants} en vie, mais aucun de ceux qui arrivaient." if montres > 1 and not arrivants
                 else f"Ta minimap montrait alors {montres} ennemis sur {vivants} en vie." if montres > 1
                 else f"Ta minimap montrait alors un seul ennemi sur {vivants} en vie, et pas un de ceux qui arrivaient." if not arrivants
                 else f"Ta minimap montrait alors un seul ennemi sur {vivants} en vie.")
    coups = []  # dit d'abord : c'est ce qu'on cherche en ouvrant une mort
    final, pire = (coup_dit(vu[k], classes) if vu.get(k) else None for k in ("final", "pire"))
    if final and final == pire:
        coups += [f"Ce qui t'a tué : {final}.", f"C'est aussi ce qui t'a fait le plus mal : {moteur.milliers(vu['pire'][2])} dégâts dans tes 10 dernières secondes, soit {vu['pire'][3]} % de ta vie."]  # deux phrases : la traduction se fait phrase par phrase
    elif final:
        coups.append(f"Le coup final : {final}.")
    if pire and final != pire:
        coups.append(f"Ce qui t'a fait le plus mal : {pire}, {moteur.milliers(vu['pire'][2])} dégâts dans tes 10 dernières secondes, soit {vu['pire'][3]} % de ta vie.")
    elif not pire and m.get("coup"):
        heros, sort, degats, part = m["coup"]
        nom = (classes.get(sort) or classes.get(sort.removesuffix("_dot")) or [None])[0]
        if sort.startswith("citadel_weapon") or nom == "Gun Damage":
            coups.append(f"Ce qui t'a fait le plus mal : les tirs de {heros}, au moins {moteur.milliers(degats // 50 * 50)} dégâts dans tes 30 dernières secondes, soit {part} % de ta vie.")
        elif nom:
            coups.append(f"Ce qui t'a fait le plus mal : {nom} ({heros}), au moins {moteur.milliers(degats // 50 * 50)} dégâts dans tes 30 dernières secondes, soit {part} % de ta vie.")
    return " ".join(coups + l)


def points_forts(b):
    mes, forts, equipe = b["mesures"], [], " en moyenne dans l'équipe, à héros égal"
    def net(k, seuil, texte):
        if k in mes and mes[k][1] and mes[k][0] >= seuil * mes[k][1]:
            forts.append((mes[k][0] / mes[k][1], texte(*mes[k])))
    net("degats", 1.2, lambda m, e: f"{rond(m)} dégâts aux héros, contre {rond(e)} en moyenne dans l'équipe, à héros égal")
    net("structures", 1.2, lambda m, e: f"{rond(m)} dégâts aux structures, contre {rond(e)}{'' if forts else equipe}")
    net("souls20", 1.1, lambda m, e: f"{rond(m)} souls à 20 min, contre {rond(e)}{'' if forts else ' pour tes coéquipiers, à héros égal'}")
    if not b["kda"][1]:
        forts.insert(0, (9, "aucune mort"))
    elif "morts" in mes and mes["morts"][0] <= .6 * mes["morts"][1]:
        forts.append((1, f"{b['kda'][1]} mort{'s' if b['kda'][1] > 1 else ''} seulement, contre {round(mes['morts'][1])} en moyenne dans l'équipe"))
    return [t for _, t in forts[:1 if b["kda"][1] else 2]]


def a_travailler(b, c, dits, ou, dans):
    """Les pistes possibles : [note, mesure, phrase, combat à montrer]. La dernière existe toujours en lane."""
    mes, duree, pistes = b["mesures"], c["duree"], []
    t, mieux = max(b["avances"], key=lambda q: q[1])
    derniere = max((p[0] for p in c["prises"] if p[1] and p[2] != "Mid Boss"), default=0)
    if not b["victoire"] and mieux >= 10000 and duree - derniere >= 300 and derniere:
        pistes.append((12, "structures", f"vous n'avez pas fini la partie : aucune structure prise après {horodatage(derniere)}, soit {round((duree - derniere) / 60)} min.", None))
    rates = sans_toi(b)
    perdus = [f for f in c["combats"] if f["debut"] >= APRES_LANE and f["perdus"] > f["tues"]]
    if len(rates) >= 2 and len(rates) > .35 * len(perdus):  # même les meilleurs manquent près d'un combat perdu sur trois
        f = max(rates, key=lambda f: (f not in dits, f["perdus"] - f["tues"]))
        lieu = ou(loin(f)[2:4])
        pistes.append((5 + 1.5 * len(rates) + f["perdus"] - f["tues"], "participation", f"{len(rates)} combats perdus sans toi, sur {len(perdus)}. "
                       + f"À {horodatage(f['debut'])}, {f['perdus']} alliés meurent pendant que tu es à {10 * round(loin(f)[5] / 10)} m{f', {lieu}' if lieu else ''}.", f))
    verdicts = {m["seconde"]: (m.get("verdict") or {}).get("genre") for m in b["morts"]}
    for t, d in c["miennes"]:
        perdu = [p for p in dans(t, t + d, False) if not any(f["debut"] <= p[0] <= f["fin"] + SUITE for f in dits)]
        if t >= APRES_LANE and valeur(perdu) >= 2 and verdicts.get(t) in (None, "evitable", "indecise"):  # un combat perdu à plusieurs n'est pas ta faute
            pistes.append(((4 if abs(ecart(b, t)) < 25000 else 0) + valeur(perdu), "morts", f"ta mort à {horodatage(t)} dure {d} s. Pendant ce temps, vous perdez {butin(perdu)}.", None))
    n = len(b["morts"])
    for k, texte in (("isolee", "tu étais seul en zone ennemie, et ça n'a rien rapporté"),):
        fois = sum(k in m["erreurs"] for m in b["morts"])
        if fois >= 2:
            pistes.append((3 + 1.5 * fois + 3 * fois / n, k, f"{'à chacune' if fois == n else f'à {fois}'} de tes {n} morts, {texte}.", None))
    vides = [f for f in c["combats"] if f["debut"] >= APRES_LANE and f["tues"] - f["perdus"] >= 2 and not loin(f) and any(p[1] == "toi" and not p[4] for p in f["places"])
             and f.get("occasions") and not dans(f["debut"], f["fin"] + SUITE, True) and duree - f["fin"] > SUITE]
    if vides:
        pistes.append((4 + 2 * len(vides), "structures", f"{len(vides)} combat{'s gagnés' if len(vides) > 1 else ' gagné'} nettement, sans structure derrière ({liste([horodatage(f['debut']) for f in vides])}).", None))
    for k, quoi in (("caisses9", "souls de caisses"), ("jungle9", "souls de jungle"), ("structures9", "dégâts aux structures"), ("sbires9", "sbires tués")):
        if k in mes and mes[k][0] < .7 * mes[k][1] and mes[k][1] - mes[k][0] >= analyse.ECART_MINIMAL.get(k, 4):
            pistes.append((4 + 4 * (1 - mes[k][0] / mes[k][1]), k, f"à 9 min, {moteur.milliers(mes[k][0])} {quoi}, contre {moteur.milliers(mes[k][1])} en face, à héros égal.", None))
    if "structures" in mes and mes["structures"][0] < .7 * mes["structures"][1]:
        pistes.append((4 + 5 * (1 - mes["structures"][0] / mes["structures"][1]), "structures", f"{rond(mes['structures'][0])} dégâts aux structures, contre {rond(mes['structures'][1])} en moyenne dans l'équipe, à héros égal.", None))
    if "participation" in mes and mes["participation"][0] < .7 * mes["participation"][1]:
        pistes.append((4 + 5 * (1 - mes["participation"][0] / mes["participation"][1]), "participation", f"tu participes à {round(mes['participation'][0])} % des kills, contre {round(mes['participation'][1])} % pour tes coéquipiers, à héros égal.", None))
    qui, repere = repere_de_lane(b["heros"])
    for k, quoi in (("jungle9", "souls de jungle"), ("caisses9", "souls de caisses"), ("structures9", "dégâts aux structures")):
        if k in mes and repere.get(k) and mes[k][0] < .8 * repere[k]:
            pistes.append((3 * (1 - mes[k][0] / repere[k]), k, f"à 9 min, {moteur.milliers(mes[k][0])} {quoi}. {qui[0].upper()}{qui[1:]} : {moteur.milliers(repere[k])}.", None))
    return pistes


# ---------------------------------------------------------------- les choix, écrits à partir de decisions.py

MANQUE = {"nombre": "Attends un allié, ou lâche ce combat.", "renforts": "Frappe vite et repars, ou n'y va pas.", "vies": "Va te soigner avant.",
          "souls": "Évite le combat de face, prends des souls ailleurs.", "terrain": "Recule pour les faire venir."}
CONTRE = {"nombre": "vous étiez moins nombreux", "renforts": "leurs renforts étaient plus près", "vies": "vos vies étaient plus basses", "souls": "ils étaient plus riches", "terrain": "c'était chez eux"}
POUR = {"nombre": "vous étiez plus nombreux", "renforts": "vos renforts étaient plus près", "vies": "vos vies étaient plus hautes", "souls": "vous étiez plus riches", "terrain": "c'était chez vous"}
SUJET = {"nombre": "inferiorite", "renforts": "inferiorite", "vies": "morts", "souls": "souls20", "terrain": "isolee",  # la mesure qui choisit le conseil vidéo
         "seul_a_moins": "isolee", "blesse": "morts", "seul": "isolee"}


# La consigne d'après-partie : une situation, puis quoi faire. Les mêmes mots pour le même sujet, d'une partie à l'autre, pour qu'on la reconnaisse.
CONSIGNES = {"vies": "Soigne-toi avant de te battre quand vos vies sont plus basses que les leurs.",
             "souls": "Quand ils sont plus riches, prends des souls ailleurs au lieu de les combattre de face.",
             "terrain": "Chez eux, recule pour les faire venir au lieu d'attaquer de face.",
             "patience": "Quand rien ne vous donne l'avantage, recule et attends un meilleur moment.",
             "structure": "Quand ils sont moins nombreux, prends une structure, ou pousse la wave si aucune n'est prenable.",
             "rejoindre": "Quand un combat commence près de toi, pars tout de suite aider ton équipe.",
             "seul": "N'avance pas chez eux quand aucun allié n'est assez près pour t'aider.",
             "tard": "En fin de partie, avance avec un allié près de toi : une mort y dure plus longtemps.",
             "execution": "Revois ce combat : ta cible, tes sorts et ta place."}
SUJETS = {"avance_perdue": "structure", "carte_ouverte": "structure", "seul_a_moins": "seul", "combat_sans_toi": "rejoindre", "combat_gache": "execution"}
SUJETS_DES_MESURES = {"isolee": "seul", "inferiorite": "seul", "structures": "structure", "morts": "tard"}  # les mêmes sujets, vus par les chiffres


def sujet_du_choix(m):
    """De quoi parle un choix raté. None pour une réussite."""
    if m["bien"]:
        return None
    if m.get("genre") == "mauvais_combat":  # moins nombreux ou bientôt : une faute seulement si tu étais seul chez eux
        raison = (m.get("raisons") or ["patience"])[0]
        return "seul" if raison in ("nombre", "renforts") else raison
    if m.get("genre") == "poursuite":
        return "vies" if m.get("cause") == "blesse" else "seul"
    return SUJETS.get(m.get("genre"))


# Les mêmes sujets, quand la scène permet d'en dire plus : la situation exacte, puis quoi faire.
VARIANTES = {"toi_bas": "Soigne-toi avant de te battre quand ta vie est basse.",
             "traine": "Quand ta vie est basse, pars te soigner avant qu'un ennemi arrive.",
             "repars": "Quand tu es seul chez eux, repars avant qu'ils arrivent.",
             "allie_bas": "Quand un allié est presque mort, attends qu'il se soigne avant d'attaquer.",
             "un_riche": "Évite de te battre contre un ennemi bien plus riche que toi, sauf avec un gros avantage.",
             "allie_proche": "Quand un allié est tout près, attends-le avant d'avancer chez eux.",
             "a_portee": "Après un combat gagné, frappe une structure avant leur retour si une wave en est proche. Sinon, pousse la wave.",
             "ouverte": "Quand il leur manque au moins deux joueurs, frappe une structure si une wave en est proche. Sinon, pousse la wave."}


def preciser(m):
    """{precis, conseil, variante} : ce que la scène ajoute au reproche. Vide quand les données n'en disent pas plus : rester général plutôt qu'inventer."""
    s, g, p = m.get("scene"), m["genre"], m.get("plan") or {}
    if not s or m["bien"]:
        return {}
    allie, metres = p.get("allie") or (None, None)
    sujet = sujet_du_choix(m)
    if g == "poursuite":
        loin = {"precis": f"Ton allié le plus proche, {allie}, était à {metres} m."} if allie and m["cause"] == "seul" else {}
        return {**loin, "variante": "traine" if m["cause"] == "blesse" else "repars"}
    if g == "mauvais_combat" and sujet == "vies":
        bas = s["allies"][0] if s["allies"] else None
        if s["vie"] is not None and s["vie"] <= 50:
            return {"precis": f"Tu y vas avec {s['vie']} % de ta vie.", "conseil": "Soigne-toi avant d'y aller.", "variante": "toi_bas"}
        if bas and bas[0] <= 40:
            return {"precis": f"{bas[1]} n'avait plus que {bas[0]} % de sa vie.", "conseil": f"Attends que {bas[1]} se soigne, ou recule ensemble.", "variante": "allie_bas"}
    if g == "mauvais_combat" and sujet == "souls":
        if s.get("riche") and len(s["eux"]) <= 3 and s["riche"][1] >= 1.25 * s["riche"][2]:
            nom, lui, moi = s["riche"]
            return {"precis": f"{nom} avait environ {rond(lui)} souls, et toi {rond(moi)}.", "conseil": f"Évite {nom} de face, prends des souls ailleurs.", "variante": "un_riche"}
        if s.get("souls") and s["souls"][1] >= 1.08 * s["souls"][0]:
            return {"precis": f"Ils avaient environ {rond(s['souls'][1])} souls chacun, contre {rond(s['souls'][0])} chez vous."}
        if s["equipe"] <= -5000:
            return {"precis": f"Leur équipe avait environ {rond(s['equipe'])} souls d'avance."}
    if g == "mauvais_combat" and sujet == "seul":
        qui = [f"Autour de toi : {liste(s['eux'])}."] if any(s["eux"]) else []
        if allie and metres <= 100:
            return {"precis": " ".join([*qui, f"{allie} était à {metres} m de toi."]), "conseil": f"Attends {allie} avant d'avancer.", "variante": "allie_proche"}
        if allie:
            return {"precis": " ".join([*qui, f"L'allié le plus proche, {allie}, était à {metres} m : trop loin pour t'aider."])}
    if g == "combat_gache" and s.get("tueur") and s["tueur"][1] >= max(2, s["tueur"][2] / 2):
        nom, n, total = s["tueur"]
        return {"precis": f"{nom} fait les {n} kills." if n == total else f"{nom} fait {n} des {total} kills.", "conseil": f"Le choix d'y aller était bon. Revois comment {nom} a pu tuer plusieurs d'entre vous."}
    if g == "combat_gache" and s.get("premier"):
        return {"precis": "Tu meurs en premier.", "conseil": "Le choix d'y aller était bon. Revois ta place au début du combat."}
    if g in ("avance_perdue", "carte_ouverte"):
        x, r = (p.get("cibles") or [None])[0], s.get("retours") or ()
        if x and len(r) == 2:
            nom, wave = x[2].title(), m.get("wave")
            if wave:  # le replay a montré la wave : on sait que c'était possible
                nom = wave[0].title()
                return {"precis": f"Un {nom} était à {wave[1]} m, et une de vos waves y arrive à {horodatage(wave[2])}. Les deux premiers ennemis morts revenaient dans {r[0]} s et {r[1]} s.",
                        "conseil": f"Rejoins cette wave et frappe le {nom} avec elle.", "variante": "a_portee" if g == "avance_perdue" else "ouverte"}
            return {"precis": f"Un {nom} était à {x[3]} m, et les deux premiers ennemis morts revenaient dans {r[0]} s et {r[1]} s. La place de ta wave n'est pas connue.",
                    "conseil": f"Si une wave pouvait arriver au {nom}, frappe-le avec elle. Sinon, pousse la wave.", "variante": "a_portee" if g == "avance_perdue" else "ouverte"}
    if g == "seul_a_moins" and allie:
        return {"precis": f"L'allié le plus proche, {allie}, était à {metres} m."}
    return {}


def raconter_choix(m):
    """Le choix en général, puis ce que cette scène a de particulier."""
    r, plus = _raconter(m), preciser(m)
    vus, venus = m.get("minimap") or (0, 0)
    if vus < venus and vus <= m.get("nous", 0) == 1 and m["genre"] == "mauvais_combat" and (m["raisons"] or [None])[0] in ("nombre", "renforts"):  # leur nombre ne se voyait pas : ne pas demander de les compter
        plus = {**plus, "conseil": "Leur nombre ne se voyait pas sur ta minimap. Quand des ennemis y manquent, reste assez près d'un allié pour qu'il puisse t'aider."}
    return {**r, **plus, "texte": " ".join(filter(None, (r["texte"], plus.get("precis"), minimap_dite(m))))}


def minimap_dite(m):
    """Combien des ennemis venus dans ce combat ta minimap montrait au moment du choix. Un fait, pas un reproche : les très bons joueurs en ont autant de cachés
    (au moins un dans 78 % de leurs combats mal engagés, 82 % chez un joueur de bas rang ; 99 parties, relevé le 31 décembre 2026)."""
    if not m.get("minimap"):
        return None
    (vus, venus), heure = m["minimap"], horodatage(m["t"])
    if venus == 1:
        return f"À {heure}, ta minimap montrait l'ennemi venu dans ce combat." if vus else f"À {heure}, ta minimap ne montrait pas l'ennemi venu dans ce combat."
    return (f"À {heure}, ta minimap ne montrait aucun des {venus} ennemis venus dans ce combat." if not vus else f"À {heure}, ta minimap montrait les {venus} ennemis venus dans ce combat." if vus == venus
            else f"À {heure}, ta minimap montrait {vus} des {venus} ennemis venus dans ce combat.")


def _raconter(m):
    """{titre, texte, conseil} d'un moment trouvé par decisions.moments. Chaque pourcentage est suivi de ce qui l'explique."""
    f, g = m, m["genre"]
    morts = lambda n: f"{n} mort{'s' if n > 1 else ''}"
    if "cote" in f:
        solde = f"{morts(f['perdus'])} chez vous, {f['tues']} chez eux."
        nous, eux = (max(a, b) for a, b in zip(f.get("total") or (f["perdus"], f["tues"]), (f["nous"], f["eux"])))  # ceux arrivés en cours de route comptent aussi
        face = f"{f['nous']} contre {f['eux']}" + (f" au début, puis {nous} contre {eux}" if (nous, eux) != (f["nous"], f["eux"]) else "")
        def chances(favorable, seulement=""):
            mots = [(POUR if favorable else CONTRE)[k] + (f" ({f['vies'][0]} % contre {f['vies'][1]} %)" if k == "vies" else "") for k in f.get("atouts" if favorable else "raisons", ())]
            return f"{seulement}{f['cote']} % de chances de le gagner{' : ' + liste(mots) if mots else ''}"
        if f.get("ailleurs"):
            solde += f" Au même moment, à {f['ailleurs'][2]:.0f} m de là, un autre combat : {morts(f['ailleurs'][0])} chez vous, {f['ailleurs'][1]} chez eux."
    if g == "mauvais_combat":
        return {"titre": "Combat mal engagé", "texte": f"À {face}. Vous aviez {chances(False)}. {solde}",
                "conseil": MANQUE.get(f["raisons"][0] if f["raisons"] else None, "Rien ne vous donnait l'avantage : recule et attends un meilleur moment.")}
    if g == "combat_gache":
        return {"titre": "Combat gagnable, perdu", "texte": f"À {face}. Vous aviez {chances(True)}. {solde}",
                "conseil": "Le choix d'y aller était bon. Revois ce combat : ta cible, tes sorts et ta place."}
    if g == "combat_arrache":
        return {"titre": "Combat difficile, gagné", "texte": f"À {face}. Vous n'aviez que {chances(False)}. {solde}", "conseil": ""}
    if g == "combat_sans_toi":
        return {"titre": "Combat proche, sans toi", "texte": f"Un allié tombe à {f['metres']} m de toi, et tu n'y vas pas. {solde}",
                "conseil": f"Avec toi, vos chances passaient de {f['cote']} à {f['avec']} %. Pars dès que le combat commence."}
    if g == "combat_rejoint":
        return {"titre": "Bien rejoint", "texte": f"Tu étais à {f['metres']} m, tu arrives à temps. {solde}", "conseil": ""}
    if g == "combat_evite":
        return {"titre": "Bien évité", "texte": f"Même avec toi, ce combat à {f['metres']} m n'avait que {f['avec']} % de chances{' : ' + liste([CONTRE[k] for k in f['raisons']]) if f.get('raisons') else ''}. Tu n'y vas pas, et tu restes en vie.", "conseil": ""}
    if g == "avance_prise":
        return {"titre": "Combat gagné, puis un objectif pris", "texte": f"{f['tues']} morts à {f['perdus']}, puis vous prenez {butin([(0, 0, n) for n in f['prises']])}.", "conseil": ""}
    if g == "avance_perdue":
        apres = {"base": "tu rentres à la base", "trajet": "tu marches sans rien prendre", "combat": "tu restes au combat"}[f["suite"]]
        return {"titre": "Combat gagné, rien de pris", "texte": f"{f['tues']} morts à {f['perdus']} pour vous, puis {apres}. Aucune structure dans les 90 s.",
                "conseil": "Après un combat gagné, prends une structure, ou pousse la wave si aucune n'est prenable."}
    if g == "poursuite":
        lui = (m.get("scene") or {}).get("par") or "Un ennemi"
        if m["cause"] == "blesse":
            return {"titre": "Resté avec peu de vie", "texte": f"{lui} arrive quand il te reste {m['vie']} % de ta vie. Tu recules, il te suit, et tu meurs {m['secondes']} s après.",
                    "conseil": "Pars te soigner plus tôt, avant qu'un ennemi arrive."}
        return {"titre": "Rattrapé, seul chez eux", "texte": f"{lui} vient vers toi. Tu recules, il te suit, et tu meurs {m['secondes']} s après.",
                "conseil": "Seul chez eux, repars avant qu'ils arrivent, ou attends un allié."}
    if g == "seul_a_moins":
        return {"titre": "Seul chez eux, en infériorité", "texte": f"{f['manque']} alliés de moins en vie, personne près de toi, et tu es du côté ennemi. Tu meurs : {f['duree']} s d'absence.",
                "conseil": "Quand deux alliés manquent, reviens de ton côté."}
    if g == "carte_ouverte":
        quoi = {"base": "tu rentres à la base", "trajet": "tu ne prends rien"}[f["suite"]]
        return {"titre": "Carte ouverte, rien de pris", "texte": f"Ils sont {f['plus']} de moins, et {quoi} pendant 45 s.",
                "conseil": "Quand il leur manque des joueurs, prends une structure ou pousse une wave avant de retourner en jungle."}
    raise ValueError(g)


def monter(film, vue):
    """Le film sans les joueurs qui ne passent jamais dans le cadre."""
    if not film:
        return None
    la = lambda x, y: all(abs(v - c) <= vue[2] / 2 + .03 for v, c in zip((x, y), vue))
    def passe(s):
        return any(la(int(s[i:i + 2], 36) / 1295, int(s[i + 2:i + 4], 36) / 1295) for i in range(0, len(s), 5) if s[i] != "-")
    morts = [m for m in film["morts"] if la(*m[2:4])]
    gardes = [k for k, j in enumerate(film["joueurs"]) if passe(j[2])]
    rang = {k: n for n, k in enumerate(gardes)}
    def dedans(s):  # les sbires : un signe pour le camp, puis x et y
        return "".join(s[i:i + 5] for i in range(0, len(s), 5) if la(int(s[i + 1:i + 3], 36) / 1295, int(s[i + 3:i + 5], 36) / 1295))
    noms = {film["joueurs"][k][0]: rang[k] for k in gardes}
    return {**film, **({"caches": {noms[h]: s for h, s in film["caches"].items() if h in noms and "1" in s}} if film.get("caches") else {}), **({"sorts": [[t, noms[h], n] for t, h, n in film["sorts"] if h in noms]} if film.get("sorts") else {}), **({"sbires": [dedans(s) for s in film["sbires"]]} if film.get("sbires") else {}), "joueurs": [film["joueurs"][k] for k in gardes],
            "morts": [[t, rang[k], x, y, film["joueurs"][q][0] if q is not None else None] for t, k, x, y, q in morts if k in rang],
            "prises": [[t, n, nous, ("jaune", "bleue", "verte")[l] if l is not None else None] for t, n, nous, l in film["prises"]]}


def cadrer(points, marge, mini):
    bornes = [(min(v), max(v)) for v in zip(*points)]
    large = min(1, max(mini, max(b - a for a, b in bornes) + marge))
    return [round(min(1 - large / 2, max(large / 2, (a + b) / 2)), 4) for a, b in bornes] + [round(large, 4)]


def carte_du_choix(m, sud, terrain):
    """La mini-map d'un moment : cadrée sur ce qui compte, avec sa légende. En grand, les joueurs comptés dans les chances."""
    p, g = m["plan"], m["genre"]
    comptes = [q[2:4] for q in p["pions"] if q[5]]
    moi = next((q for q in p["pions"] if q[1] == "toi"), None)
    cibles = p.get("cibles") or []
    if comptes:
        a, b = max(((a, b) for a in comptes for b in comptes), key=lambda ab: math.dist(*ab))  # les deux plus éloignés
        centre = [(u + v) / 2 for u, v in zip(a, b)]
        rayon = max(math.dist(centre, q) for q in comptes) + .02
    points = [*([[c - rayon for c in centre], [c + rayon for c in centre]] if comptes else []), *p["chemin"], *(c[:2] for c in cibles), *([moi[2:4]] if moi else [])] or [[.5, .5]]
    proche = p.get("allie") if g in ("mauvais_combat", "combat_gache", "seul_a_moins", "poursuite") else None
    vue = cadrer(points, .1, .32)
    if (entier := cadrer([*points, *p["suivi"]], .1, .32))[2] <= max(.6, vue[2]):  # toute la scène à rejouer, si elle reste lisible
        vue = entier
    legende, zones, vies = [], [], "vies" in (m.get("raisons") or [])
    if g == "poursuite":
        legende.append("Le moment où l'ennemi arrive à moins de 40 m de toi.")
    elif comptes:
        zones.append(["neutre", *(round(c, 4) for c in centre), round(rayon, 4), f"{m['nous']} contre {m['eux']}"])
        legende.append("Le moment où l'ennemi arrive à moins de 40 m de toi." if m.get("arrive") else "Dix secondes avant la première mort de ce combat.")
    elif g in ("avance_prise", "avance_perdue"):
        legende.append("Juste après le combat : les morts n'y sont plus.")
    elif g == "seul_a_moins":
        legende.append("Dix secondes avant ta mort.")
    else:
        legende.append("Le moment où la carte s'ouvre.")
    if proche:
        legende.append(f"Ton allié le plus proche{' hors du combat' if comptes else ''}, {proche[0]}, est à {proche[1]} m de toi.")
    for x, y, nom, metres in cibles:
        zones.append(["toi", x, y, .04, f"{nom.capitalize()} à {metres} m" if metres is not None else f"{nom if nom == 'Mid Boss' else nom.capitalize()} pris"])
        if metres is not None:
            legende.append(f"Un {nom.capitalize()} à {metres} m : une de vos waves y arrive." if m.get("wave") else f"La structure la plus proche encore debout : un {nom.capitalize()}, à {metres} m.")
    return {"vue": vue, "zones": zones, "chemin": [v for q in p["chemin"] for v in q], "t": p["t"], "heure": m["heure"], "temps": horodatage(m["heure"]), "legende": " ".join(legende), "film": monter(p["film"], vue),
            "lieu": moteur.situer(moi[2:4], sud, terrain)[1] if moi and sud is not None else None,
            "pions": [[h, qui, x, y, vie if vies and compte else None, mort, not comptes or compte or qui == "toi"] for h, qui, x, y, vie, compte, mort in p["pions"]],
            "tombees": [[("jaune", "bleue", "verte")[l], n, nous] for l, n, nous in p["prises"] if l is not None]}


# ---------------------------------------------------------------- le farm

def meilleurs_avec(heros):
    """(les meilleurs, leurs lignes tranche par tranche) : une seule source et un seul nom, cités partout."""
    import decisions
    ref = decisions.MEILLEURS["farm"]
    lignes = ref["heros"].get(heros) or ref["heros_eternus"].get(heros)
    return (f"les meilleurs avec {heros}", lignes) if lignes else ("les meilleurs, tous héros confondus", ref["tous"])


def repere_de_lane(heros):
    """Leurs totaux à 9 min, tirés du même tableau que « Ton farm »."""
    import decisions
    if not decisions.MEILLEURS:
        return "les meilleurs", {}
    qui, lignes = meilleurs_avec(heros)
    l, minutes = dict(zip(decisions.MEILLEURS["farm"]["champs"], lignes[0] or decisions.MEILLEURS["farm"]["tous"][0])), (analyse.BILAN_DE_LANE - 20) / 60
    return qui, {**{f"{k}9": round(l[k] * minutes, -1) for k in ("jungle", "caisses")}, "structures9": STRUCTURES9.get(heros)}


ETATS_DE_LANE = (("perdue_net", 0), ("perdue", .8), ("egale", .9), ("gagnee", 1.1), ("gagnee_net", 1.25))  # les souls de ton duo à 9 min, face au duo d'en face


def farm_selon_la_lane(b):
    """(état, nombre de parties, une ligne par tranche après 9 min) des joueurs Eternus sortis de lane dans le même état que toi, avec le même héros. None s'il y a trop peu de parties.
    Relevé le 31 décembre 2026 sur 6 801 parties ranked. Une lane largement gagnée ne change leurs souls que d'environ 7 %."""
    import decisions
    if not b.get("duo9") or not b["duo9"][1]:
        return None
    etats = (decisions.MEILLEURS["farm"].get("lane") or {}).get("heros", {}).get(b["heros"]) or {}
    etat = [e for e, seuil in ETATS_DE_LANE if b["duo9"][0] >= seuil * b["duo9"][1]][-1]
    etat = next((e for e in (etat, etat.removesuffix("_net")) if e in etats), None)  # trop peu de parties : l'état voisin
    return etat and (etat, etats[etat][0], etats[etat][1:])


QUAND = ("avant 9 min", "9 à 15 min", "15 à 25 min", "25 à 35 min")


def raconter_farm(b):
    """Le farm de la partie face aux meilleurs, par tranche : {qui, lignes, mots}. None sans relevé."""
    import decisions
    if not b.get("farm") or not decisions.MEILLEURS:
        return None
    ref = decisions.MEILLEURS["farm"]
    qui, siens = meilleurs_avec(b["heros"])
    lane, lignes = farm_selon_la_lane(b), []
    for i, (quand, l, r) in enumerate(zip(QUAND, b["farm"], siens)):
        r = dict(zip(ref["champs"], r)) if r else {}
        if lane and i and lane[2][i - 1]:
            r |= dict(zip(ref["lane"]["champs"], lane[2][i - 1]))
        lignes.append({"quand": quand} | {k: [l[k], r[k]] for k in ("souls", "jungle", "caisses", "kills", "camps") if k in r and k in l}
                      | ({"trou": [round(l["trous"][0] / l["trous"][1]), r["trou"]]} if l["trous"][1] >= 3 and "trou" in r else {}))
    mots, vides = [], [l["apres"] for l in b["farm"][:3]]
    waves, jungle, combat = sum(sum(a.values()) for a in vides), sum(a["jungle"] for a in vides), sum(a["combat"] for a in vides)
    if waves >= 6:
        haut = ref["apres_wave"]
        part = round(100 * jungle / waves)
        if part < .7 * haut["jungle"]:
            mots.append(f"Avant 25 min, tu nettoies {waves} waves. Tu enchaînes avec un camp après {jungle or 'aucune'} d'entre elles, soit {part} %, contre {haut['jungle']} % pour les meilleurs."
                        + (f" Après {combat} de ces waves, tu es allé te battre." if combat >= .4 * waves else ""))
    creux = [(l["souls"][0] / l["souls"][1], l) for l in lignes if l.get("souls") and l["souls"][1]]
    if creux and (pire := min(creux, key=lambda c: c[0]))[0] <= .85:
        l = pire[1]
        source = max(("jungle", "caisses"), key=lambda k: l[k][1] - l[k][0])
        manque = l[source][1] - l[source][0]
        mots.append(f"Le creux : {l['quand']}, {moteur.milliers(l['souls'][0])} souls par minute, contre {moteur.milliers(l['souls'][1])} pour les meilleurs."
                    + (f" La plus grosse part manque en {'jungle' if source == 'jungle' else 'caisses'} : {manque} par minute." if manque >= .25 * (l["souls"][1] - l["souls"][0]) else ""))
    if creux and not mots and all(q >= 1 for q, _ in creux):
        mots.append("Tu farmes au moins autant que les meilleurs à chaque étape de la partie.")
    if lane and not (creux and pire[0] <= .85):  # nettement devant : dire d'où ça vient, pour ne pas prendre des kills pour du farm
        plus = [l for l in lignes[1:] if l.get("souls") and "kills" in l and l["souls"][0] >= 1.15 * l["souls"][1]]
        if plus:
            l = max(plus, key=lambda l: l["souls"][0] / l["souls"][1])
            source = max(("jungle", "caisses", "kills"), key=lambda k: l[k][0] - l[k][1])
            avance, part = l["souls"][0] - l["souls"][1], l[source][0] - l[source][1]
            mots.append(f"Le plus fort : {l['quand']}, {moteur.milliers(l['souls'][0])} souls par minute, contre {moteur.milliers(l['souls'][1])} pour les meilleurs."
                        + (f" La plus grosse part vient {'des kills' if source == 'kills' else 'de la jungle' if source == 'jungle' else 'des caisses'} : {part} de plus par minute." if part >= .25 * avance else ""))
    return {"qui": qui, "lignes": lignes, "mots": mots, "lane": list(lane[:2]) if lane else None}


def farm_moyen(bilans):
    """La moyenne de tes parties, tranche par tranche, dans l'ordre de meilleurs.json (farm.champs). None quand moins de 3 parties vont jusque-là."""
    import decisions
    if not decisions.MEILLEURS:
        return []
    faites = [b["farm"] for b in bilans if b.get("farm")]
    tranches = []
    for i in range(len(QUAND)):
        l = [f[i] for f in faites if len(f) > i]
        if len(l) < 3:
            tranches.append(None)
            continue
        waves, trous = sum(sum(x["apres"].values()) for x in l) or 1, sum(x["trous"][1] for x in l) or 1
        calcules = {"trou": round(sum(x["trous"][0] for x in l) / trous, 1), "apres_jungle": round(100 * sum(x["apres"]["jungle"] for x in l) / waves),
                    "apres_combat": round(100 * sum(x["apres"]["combat"] for x in l) / waves)}
        tranches.append([calcules[c] if c in calcules else round(sum(x[c] for x in l) / len(l), 2 if c in ("camps", "waves", "camps_eux") else None)
                         for c in decisions.MEILLEURS["farm"]["champs"]])
    return tranches
