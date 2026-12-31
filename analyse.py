"""Analyse d'une partie de Deadlock, sans réseau ni fichier : des données en entrée, un bilan en sortie."""
import bisect
import math
import statistics

import achats
from communs import Erreur, horodatage

VERSION = 32              # à augmenter quand les calculs changent : les parties sont alors refaites
UNITES_PAR_METRE = 39.37  # le moteur Source compte en pouces
CARTE = 10752             # rayon de la carte, en unités du jeu
RAYON = 35                # mètres : 90 % des tueurs sont plus près que ça
ISOLE, LOIN = 10, 90      # secondes et mètres : seul chez eux depuis assez longtemps, avec personne pour venir vite
MILIEU = 0.16          # au milieu de la carte, on n\'est chez personne : ni avancé, ni à l\'abri
ECHANGE, RECUL = 20, 10  # secondes : un kill vaut échange à 20 s près ; le danger se juge 10 s avant la mort
POIDS = {"Guardian": 1, "Base Guardian": 1, "Walker": 2, "Shrine": 3, "Patron": 4, "Mid Boss": 3}
FIN_DE_LANE = 8 * 60
BILAN_DE_LANE = 9 * 60    # Valve fait un relevé à cette minute
MORTS = ("isolee", "inferiorite")
MESURES = {  # nom : vrai si plus haut veut dire mieux
    "isolee": False, "inferiorite": False, "morts": False,
    "structures": True, "degats": True, "participation": True, "souls20": True,
    "souls9": True, "sbires9": True, "morts9": False, "caisses9": True, "jungle9": True, "structures9": True,
}
CAISSES, BONUS = 12, 8  # numéro de source des caisses et statues chez Valve ; puis des bonus d'équipe, à part de gold_treasure (les urnes)
FACE_A_FACE = {  # à 9 min, comparées aux adversaires de la lane, pas aux coéquipiers
    "souls9": ("net_worth",), "sbires9": ("creep_kills",), "morts9": ("deaths",), "caisses9": ("caisses",),
    "jungle9": ("gold_neutral_creep", "gold_neutral_creep_orbs"), "structures9": ("boss_damage",)}
ECART_MINIMAL = {"caisses9": 200, "jungle9": 200, "structures9": 500}  # en dessous, c'est du hasard, pas une erreur


def sur_carte(x, y):
    """Position sur l'image de la carte : [part depuis la gauche, part depuis le haut]."""
    return [round(min(1, max(0, (x / CARTE + 1) / 2)), 4), round(min(1, max(0, (1 - y / CARTE) / 2)), 4)]


class Trajets:
    """Position de chaque joueur au fil de la partie.

    Le relevé i ne correspond pas toujours à la seconde i : un trajet prend du retard petit à petit.
    On le recale sur les morts, datées par ailleurs, qui se voient comme une chute de la vie à 0.
    """
    def __init__(self, info):
        d = info.get("match_paths") or {}
        self.pas = d.get("interval_s") or 1
        self.rx, self.ry = d.get("x_resolution") or 1, d.get("y_resolution") or 1
        self.trajets = {t["player_slot"]: t for t in d.get("paths") or []}
        self.reperes = {}
        for j in info["players"]:
            t = self.trajets.get(j["player_slot"])
            if t:
                self.reperes[j["player_slot"]] = self._recaler(t, j, info.get("duration_s", 0))

    def _brut(self, t, i):
        if not 0 <= i < min(len(t["x_pos"]), len(t["y_pos"])):
            return None
        return (t["x_min"] + t["x_pos"][i] / self.rx * (t["x_max"] - t["x_min"]),
                t["y_min"] + t["y_pos"][i] / self.ry * (t["y_max"] - t["y_min"]))

    def _recaler(self, t, joueur, duree):
        vie = t.get("health") or []
        chutes = [i for i in range(1, len(vie)) if vie[i] == 0 and vie[i - 1] > 0]
        surplus = max(0, len(t["x_pos"]) - int(duree / self.pas))
        reperes = []
        for m in sorted(joueur.get("death_details") or [], key=lambda m: m["game_time_s"]):
            if not m.get("death_pos"):
                continue
            attendu, lieu = m["game_time_s"] / self.pas, (m["death_pos"]["x"], m["death_pos"]["y"])
            retards = [i - attendu for i in chutes if -2 <= i - attendu <= surplus + 3
                       and (p := self._brut(t, i - 1)) and math.dist(p, lieu) < 12 * UNITES_PAR_METRE]
            retards = [r for r in retards if not reperes or r >= reperes[-1][1] - 1]
            if retards:
                reperes.append((m["game_time_s"], min(retards)))
        if not reperes or reperes[0][1] > 1:
            reperes.insert(0, (0, 1))
        fin = len(t["x_pos"]) - duree / self.pas  # à la fin de la partie, le retard se lit dans la longueur du trajet
        if duree > reperes[-1][0] and fin >= reperes[-1][1]:
            reperes.append((duree, fin))
        return reperes

    def vie(self, joueur, instant):
        """Part de vie à cet instant, en %."""
        t = self.trajets.get(joueur)
        i = self._indice(joueur, instant) if t else -1
        return t["health"][i] if t and 0 <= i < len(t.get("health") or []) else None

    def position(self, joueur, instant):
        t = self.trajets.get(joueur)
        return self._brut(t, self._indice(joueur, instant)) if t else None

    def _indice(self, joueur, instant):
        r = self.reperes[joueur]
        k = bisect.bisect([a for a, _ in r], instant)
        if 0 < k < len(r):  # entre deux repères, le retard grandit petit à petit : 2,4 % de positions fausses, contre 6,5 % avec le repère le plus proche
            (a, avant), (b, apres) = r[k - 1], r[k]
            retard = avant + (apres - avant) * (instant - a) / (b - a)
        else:
            retard = r[min(k, len(r) - 1)][1]
        return round(instant / self.pas + retard) - 1


GLISSE, EN_L_AIR, ZIPLINE = 4, (7, 8), 6  # numéros de Valve
MESURE_DES_PAS = (7 * 60, 45 * 60)  # après la lane, quand on traverse la carte


def deplacements(j, trajets, duree):
    """Comment ce joueur se déplace après la lane, à pied et hors combat : mètres par seconde, part du temps en slide et en l'air."""
    s, t = j["player_slot"], trajets.trajets.get(j["player_slot"]) or {}
    genres, combats = t.get("move_type") or [], t.get("combat_type") or []
    n = metres = glisse = air = 0
    avant = None
    for instant in range(MESURE_DES_PAS[0], min(int(duree) - 20, MESURE_DES_PAS[1])):
        i = trajets._indice(s, instant) if genres and combats and en_vie(j, instant) else -1
        lieu = trajets.position(s, instant) if 0 <= i < min(len(genres), len(combats)) else None
        if lieu and avant and ZIPLINE not in (genres[i], avant[1]) and not combats[i]:
            pas = math.dist(lieu, avant[0]) / UNITES_PAR_METRE
            if pas < 40:  # au-delà : téléportation ou retour en jeu
                n, metres, glisse, air = n + 1, metres + pas, glisse + (genres[i] == GLISSE), air + (genres[i] in EN_L_AIR)
        avant = (lieu, genres[i]) if lieu else None
    return {"vitesse": round(metres / n, 2), "slide": round(100 * glisse / n, 1), "air": round(100 * air / n, 1)} if n >= 120 else None


def moyennes_des_pas(bilans):
    """{héros: déplacements moyens et nombre de parties}, à partir de trois parties mesurées avec ce héros."""
    par_heros = {}
    for b in bilans:
        if b.get("deplacements"):
            par_heros.setdefault(b["heros"], []).append(b["deplacements"])
    return {h: {"parties": len(l), **{k: round(statistics.mean(d[k] for d in l), 2) for k in l[0]}} for h, l in par_heros.items() if len(l) >= 3}


def en_vie(joueur, instant):
    return not any(m["game_time_s"] <= instant < m["game_time_s"] + (m.get("death_duration_s") or 0)
                   for m in joueur.get("death_details") or [])


def lire(s, champ):
    if champ in ("caisses", "bonus"):
        return sum((g.get("gold") or 0) + (g.get("gold_orbs") or 0) for g in s.get("gold_sources") or [] if g.get("source") == (CAISSES if champ == "caisses" else BONUS))
    return s.get(champ) or 0


def releve(joueur, instant, champ="net_worth"):
    """Dernière valeur connue avant cet instant (Valve fait un relevé toutes les 3 à 5 minutes)."""
    r = [s for s in joueur.get("stats") or [] if s["time_stamp_s"] <= instant]
    return lire(r[-1], champ) if r else 0


def bases(joueurs, trajets):
    """Position de départ de chaque équipe."""
    lieux = {}
    for equipe in {j["team"] for j in joueurs}:
        p = [q for j in joueurs if j["team"] == equipe and (q := trajets.position(j["player_slot"], 3))]
        if p:
            lieux[equipe] = (statistics.median(x for x, _ in p), statistics.median(y for _, y in p))
    return lieux


def prises_de(info):
    """[instant, l'équipe qui prend, le nom] : structures et Mid Boss, sans la fin de la partie."""
    return ([[o["destroyed_time_s"], 1 - o["team"], nom_objectif(o["team_objective_id"])] for o in info.get("objectives") or []
             if o.get("destroyed_time_s") and o["team_objective_id"]]
            + [[b["destroyed_time_s"], b.get("team_claimed"), "Mid Boss"] for b in info.get("mid_boss") or [] if b.get("destroyed_time_s")])


def juger(m, moi, joueurs, trajets, lieux, prises):
    """Une mort n'est pas une erreur en soi. Que voyait-on dix secondes avant, et qu'a-t-elle rapporté ?

    Échangée : au moins autant de morts chez eux que chez vous, la tienne comprise.
    Règle choisie sur 287 parties, puis testée sur 297 autres. À durée égale, les joueurs moins bien classés ont 10 % de morts
    évitables de plus que les meilleurs (de 1 à 19 %). L'écart est faible : c'est un indice, pas une preuve. L'ancien critère
    d'infériorité, lui, allait dans le mauvais sens (6 % de moins)."""
    t, ici = m["game_time_s"], m.get("death_pos")
    retour = t + (m.get("death_duration_s") or 0)
    kills = perdus = 0
    for j in joueurs:
        for d in j.get("death_details") or [] if j is not moi else []:
            p = d.get("death_pos")
            if ici and p and abs(d["game_time_s"] - t) <= ECHANGE and math.dist((ici["x"], ici["y"]), (p["x"], p["y"])) <= 80 * UNITES_PAR_METRE:
                kills += j["team"] != moi["team"]
                perdus += j["team"] == moi["team"]
    gagne = [n for s, e, n in prises if e == moi["team"] and t - ECHANGE <= s <= retour + 15]
    cede = [n for s, e, n in prises if e != moi["team"] and t <= s <= retour + 15]
    avant = entourage(moi, t - RECUL, joueurs, trajets, lieux) if en_vie(moi, t - RECUL) else None
    seul = isole(moi, t - RECUL, joueurs, trajets, lieux)
    moins = bool(seul and avant["ennemis"] > 1)  # ailleurs, les meilleurs meurent aussi souvent à moins nombreux (relevé le 28 décembre 2026 sur 560 parties) : un risque normal
    if kills > perdus or gagne and sum(map(POIDS.get, gagne)) >= sum(map(POIDS.get, cede)):
        genre = "echangee"
    elif seul:
        genre = "evitable"
    else:
        genre = "ensemble" if perdus else "indecise"
    return {"genre": genre, "seul": seul, "moins": moins, "kills": kills, "perdus": perdus, "gagne": gagne, "avant": avant}


def isole(moi, t, joueurs, trajets, lieux):
    """Seul chez eux depuis ISOLE secondes, sans allié à moins de LOIN mètres. Avancer seul est aussi fréquent à tous les niveaux ; y mourir après y être
    resté l'est 1,4 fois plus que la moyenne chez les débutants, et 0,7 à 0,8 fois chez les Eternus (31 décembre 2026, 1 715 parties en deux lots, à héros égal)."""
    def seul(s, rayon):
        e = entourage(moi, s, joueurs, trajets, lieux, rayon) if en_vie(moi, s) else None
        return bool(e and e["allies"] == 0 and e["chez_eux"])
    return seul(t, LOIN) and all(seul(s, RAYON) for s in range(t - ISOLE + 1, t))


def entourage(moi, t, joueurs, trajets, lieux, rayon=None):
    """Alliés et ennemis en vie autour d'un joueur, et de quel côté de la carte il est."""
    ici = trajets.position(moi["player_slot"], t)
    adverses = [l for e, l in lieux.items() if e != moi["team"]]
    if not ici or not adverses or moi["team"] not in lieux:
        return None
    n = {True: 0, False: 0}
    for j in joueurs:
        p = trajets.position(j["player_slot"], t) if j is not moi and en_vie(j, t) else None
        n[j["team"] == moi["team"]] += bool(p) and math.dist(ici, p) <= (rayon or RAYON) * UNITES_PAR_METRE
    a, b = lieux[moi["team"]], adverses[0]
    return {"allies": n[True], "ennemis": n[False], "chez_eux": math.dist(ici, a) - math.dist(ici, b) > MILIEU * math.dist(a, b)}


FAUTES = ("mauvais_combat", "poursuite", "seul_a_moins")      # le choix était mauvais : la mort pouvait s'éviter
REUSSITES = ("combat_arrache", "combat_rejoint", "avance_prise")


def accorder(morts, moments):
    """Une mort et le choix qui y mène disent la même chose : un seul verdict, repris partout. Change les morts et les moments."""
    for n, c in enumerate(moments):
        fin = c.get("fin", c["heure"]) + 5 * ("fin" in c)
        i = next((i for i, m in enumerate(morts) if c["heure"] - 1 <= m["seconde"] <= fin and m["verdict"] and "choix" not in m), None)
        if i is None or c["genre"] not in (*FAUTES, *REUSSITES, "combat_gache"):
            continue
        v = morts[i]["verdict"]
        if c["genre"] in FAUTES:
            v["rapporte"], v["genre"] = v["genre"] == "echangee", "evitable"
        elif c["genre"] == "combat_gache":  # y aller était le bon choix, mais le combat est perdu : ni une faute, ni un échange
            v["genre"], morts[i]["erreurs"] = "ensemble", []
        elif v["genre"] == "evitable":
            v["genre"], morts[i]["erreurs"] = "echangee", []
        morts[i]["choix"], c["mort"] = n, i


def morts_de(moi, joueurs, trajets, lieux, prises=()):
    par_place = {j["player_slot"]: j for j in joueurs}
    morts, retour = [], None
    for m in sorted(moi.get("death_details") or [], key=lambda m: m["game_time_s"]):
        t = m["game_time_s"]
        tueur = par_place.get(m.get("killer_player_slot"))
        ici = (m["death_pos"]["x"], m["death_pos"]["y"]) if m.get("death_pos") else None
        allies = ennemis = avance = None
        autour = []
        if ici and trajets.trajets:
            allies = ennemis = 0
            for j in joueurs:
                p = trajets.position(j["player_slot"], t)
                if j is moi or not p or not en_vie(j, t):
                    continue
                proche = math.dist(ici, p) <= RAYON * UNITES_PAR_METRE
                if math.dist(ici, p) <= 2 * RAYON * UNITES_PAR_METRE:
                    autour.append([j["hero_id"], j["team"] == moi["team"], *sur_carte(*p)])
                if j["team"] == moi["team"]:
                    allies += proche
                else:
                    ennemis += proche or j is tueur  # un tueur lointain compte aussi
            adverses = [l for e, l in lieux.items() if e != moi["team"]]
            if moi["team"] in lieux and adverses:
                a, b = lieux[moi["team"]], adverses[0]
                avance = math.dist(ici, a) - math.dist(ici, b) > MILIEU * math.dist(a, b)
        erreurs = []
        verdict = juger(m, moi, joueurs, trajets, lieux, prises) if t >= FIN_DE_LANE and allies is not None else None
        if verdict and verdict["genre"] == "evitable":
            erreurs += ["isolee"] * verdict["seul"] + ["inferiorite"] * verdict["moins"]
        duree = t - (retour or 0)
        retour_avant, retour = retour is not None, t + (m.get("death_duration_s") or 0)
        morts.append({"seconde": t, "allies": allies, "ennemis": ennemis, "avance": avance,
                      "carte": sur_carte(*ici) if ici else None, "autour": autour,
                      "tueur": tueur["hero_id"] if tueur else None, "erreurs": erreurs, "verdict": verdict,
                      # Avec un verdict, les faits décrivent la situation dix secondes avant : là où on pouvait encore choisir.
                      "faits": {"seconde": t, "allies": allies, "ennemis": ennemis, "chez_eux": avance,
                                **((verdict or {}).get("avant") or {}), "verdict": (verdict or {}).get("genre"),
                                "duree": duree, "revenu": retour_avant,
                                "vie": trajets.vie(moi["player_slot"], t - 15) if duree > 15 else None}})
    return morts


GENRES = {"Bullet": "armes", "Ability": "competences", "Melee": "melee"}


def degats_subis(info, place, noms):
    """D'où viennent les dégâts reçus des héros ennemis : par genre, puis les trois pires sources."""
    d = info.get("damage_matrix") or {}
    details = d.get("source_details") or {}
    heros = {j["player_slot"]: j["hero_id"] for j in info["players"] if j["player_slot"] != place}
    genres, sources = dict.fromkeys(GENRES.values(), 0), {}
    for donneur in d.get("damage_dealers") or []:
        qui = donneur.get("dealer_player_slot")
        for s in donneur.get("damage_sources") or []:
            i = s["source_details_index"]
            if qui not in heros or details["stat_type"][i] != 0:  # 0 : dégâts reçus par la cible
                continue
            recus = sum(c["damage"][-1] for c in s["damage_to_players"]
                        if c["target_player_slot"] == place and c["damage"])
            nom = details["source_name"][i]
            if nom in GENRES:
                genres[GENRES[nom]] += recus
            elif nom[:1].islower() and recus:
                cle = heros[qui], nom.removesuffix("_crit")
                sources[cle] = sources.get(cle, 0) + recus
    if not sum(genres.values()):
        return None
    pires = sorted(sources.items(), key=lambda s: -s[1])[:3]
    return {"genres": genres, "sources": [[noms.get(h, "?"), nom, n] for (h, nom), n in pires]}


DERNIERES = 30             # secondes avant la mort : ce qu'on regarde pour dire ce qui t'a fait le plus mal


def pire_coup(info, moi, trajets, mort):
    """Ce qui t'a fait le plus mal dans tes dernières secondes : [héros, nom interne du sort, dégâts au moins, part de ta vie]. None si ce n'est pas sûr.

    Valve ne donne pas le coup final, seulement les dégâts cumulés de chaque sort toutes les trois minutes. On prend donc la tranche de la mort, et on
    retire à chaque ennemi toute la vie que tu y as perdue près de lui avant ces dernières secondes : le premier doit rester devant tous les autres.
    Relevé le 28 décembre 2026 : possible pour une mort sur cinq environ."""
    d = info.get("damage_matrix") or {}
    temps, details, t, moi_, eux = d.get("sample_time_s") or [], d.get("source_details") or {}, mort["game_time_s"], moi["player_slot"], {j["player_slot"]: j for j in info["players"] if j["team"] != moi["team"]}
    n = next((n for n, s in enumerate(temps) if s >= t), None)
    vies = (trajets.trajets.get(moi_) or {}).get("health") or []
    maxi = releve(moi, t, "max_health")
    if n is None or not vies or not maxi:
        return None
    def valeur(l, k):  # les relevés vides du début ne sont pas envoyés : la liste s'aligne sur la fin
        k -= len(temps) - len(l)
        return l[k] if 0 <= k < len(l) else 0
    bas, haut = {}, {}  # sans les tirs critiques, qui peuvent compter double, et avec
    for donneur in d.get("damage_dealers") or []:
        qui = donneur.get("dealer_player_slot")
        for s in donneur.get("damage_sources") or [] if qui in eux else []:
            i = s["source_details_index"]
            nom = details["source_name"][i]
            if details["stat_type"][i] != 0 or nom in GENRES:
                continue
            recus = sum(valeur(c["damage"], n) - valeur(c["damage"], n - 1) for c in s["damage_to_players"] if c["target_player_slot"] == moi_)
            cle = qui, nom.removesuffix("_crit")
            haut[cle] = haut.get(cle, 0) + recus
            if cle[1] == nom:
                bas[cle] = bas.get(cle, 0) + recus
    if not bas:
        return None
    def vie(s):
        i = trajets._indice(moi_, s)
        return vies[i] if 0 <= i < len(vies) else 0
    debut, retour = temps[n - 1] if n else 0, t + (mort.get("death_duration_s") or 0) + 1
    avant = dict.fromkeys({q for q, _ in bas}, 0)
    for s in (*range(debut, max(debut, t - DERNIERES)), *range(min(temps[n], retour), temps[n])):
        perdue, ici = (vie(s) - vie(s + 1)) * maxi / 100, trajets.position(moi_, s)
        if perdue > 0 and ici and en_vie(moi, s):
            for q in avant:
                la = trajets.position(q, s)
                if la and math.dist(ici, la) < 80 * UNITES_PAR_METRE:
                    avant[q] += 1.2 * perdue  # les boucliers cachent une partie des dégâts
    cle = max(bas, key=bas.get)
    sur = bas[cle] - avant[cle[0]]
    if sur < max(150, .1 * maxi, *(x for k, x in haut.items() if k != cle), 0):
        return None
    return [eux[cle[0]]["hero_id"], cle[1], round(sur), min(100, round(100 * sur / maxi))]


def arrivee(moi, joueurs, trajets, t):
    """Trois ennemis ou plus près de toi, quand il y en avait un au plus huit secondes avant : [avant, après, qui a avancé,
    kills de ton équipe ailleurs pendant ce temps, morts de ton équipe ailleurs, les héros qui arrivent, ennemis en vie avant]. None sinon.
    Un fait, pas une faute. « eux », « toi » ou « tous » : qui a réduit la distance avec ceux qui viennent d'arriver."""
    lieu = lambda j, s: trajets.position(j["player_slot"], s) if en_vie(j, s) else None
    loin, pres = lieu(moi, t - RECUL), lieu(moi, t - 2)
    if not loin or not pres:
        return None
    rayon, eux = 40 * UNITES_PAR_METRE, [j for j in joueurs if j["team"] != moi["team"]]
    a, b = [{j["player_slot"]: p for j in eux if (p := lieu(j, s))} for s in (t - RECUL, t - 2)]
    avant, apres = {k for k, p in a.items() if math.dist(p, loin) < rayon}, {k for k, p in b.items() if math.dist(p, pres) < rayon}
    if len(avant) > 1 or len(apres) < 3:
        return None
    toi = lui = 0
    for k in apres - avant:
        if k in a:  # sinon il revient tout juste en jeu
            ecart = math.dist(loin, a[k])
            toi, lui = toi + ecart - math.dist(pres, a[k]), lui + ecart - math.dist(loin, b[k])
    qui_est = {j["player_slot"]: j.get("hero_id") for j in eux}
    ailleurs = [j["team"] == moi["team"] for j in joueurs if j is not moi for d in j.get("death_details") or []
                if d.get("death_pos") and -RECUL <= d["game_time_s"] - t <= 20 and math.dist(pres, (d["death_pos"]["x"], d["death_pos"]["y"])) > 2 * rayon]
    return [len(avant), len(apres), "eux" if lui > 0 and lui >= 2 * toi else "toi" if toi > 0 and toi >= 2 * lui else "tous", ailleurs.count(False), ailleurs.count(True),
            [qui_est[k] for k in apres - avant], len(a)]


ORIGINES = {"sbires": ("gold_lane_creep", "gold_lane_creep_orbs", "gold_denied"),
            "jungle": ("gold_neutral_creep", "gold_neutral_creep_orbs"), "caisses": ("caisses",), "objectifs": ("gold_treasure", "bonus"),
            "kills": ("gold_player", "gold_player_orbs"), "structures": ("gold_boss", "gold_boss_orb")}


def origine_des_souls(joueur):
    fin = (joueur.get("stats") or [{}])[-1]
    return {k: sum(lire(fin, c) for c in champs) for k, champs in ORIGINES.items()}


# Lane, mid game, late game. Les bornes tombent sur des relevés de Valve : on compte juste ce qui s'est passé entre deux.
PHASES = (0, 540), (540, 1200), (1200, None)
DANS_UNE_PHASE = {"souls": ("net_worth",), "degats": ("player_damage",), "structures": ("boss_damage",), "jungle": ("gold_neutral_creep", "gold_neutral_creep_orbs"),
                  "caisses": ("caisses",), "denies": ("denies",), "soins": ("teammate_healing", "teammate_barriering"), "kills": ("kills", "assists"), "morts": ("deaths",)}


def phases(info, moi):
    """Toi face aux onze autres joueurs de la partie, phase par phase : [[début, fin, {mesure: [ta place sur 12, toi, leur moyenne]}]].
    Ils ont ton rang, le même temps de jeu et le même patch : la même règle convient donc à tous les niveaux."""
    duree, autres = info.get("duration_s") or 0, [j for j in info["players"] if j is not moi]
    if len(autres) != 11:
        return []
    sortie = []
    for debut, fin in PHASES:
        fin = min(fin or duree, duree)
        if fin - debut < 180:  # trop court pour en dire quelque chose
            break
        faits = {}
        for nom, champs in DANS_UNE_PHASE.items():
            gagne = lambda j: sum(releve(j, fin, c) - releve(j, debut, c) for c in champs)
            toi, eux = gagne(moi), [gagne(j) for j in autres]
            faits[nom] = [1 + sum(n > toi for n in eux), toi, round(statistics.mean(eux), 1)]
        sortie.append([debut, fin, faits])
    return sortie


def nom_objectif(numero):
    if numero in (0, 9):
        return "Patron"
    if 1 <= numero <= 4:
        return "Guardian"
    if 5 <= numero <= 8:
        return "Walker"
    return "Shrine" if numero in (10, 11) else "Base Guardian"


def avances(info, moi):
    """[instant, souls de ton équipe moins souls de la leur], à chaque relevé."""
    return [[t, sum(releve(j, t) * (1 if j["team"] == moi["team"] else -1) for j in info["players"])]
            for t in (s["time_stamp_s"] for s in moi.get("stats") or [])]


def raconter_faits(info, moi, trajets, noms):
    """Les combats et les structures, pour le bilan écrit par recit.py. Rien sans relevé de positions."""
    if not trajets.trajets or info.get("game_mode", 1) != 1:  # Street Brawl n'a ni lanes ni Walkers : le même récit n'aurait pas de sens
        return None
    import recit  # recit se sert de ce module : l'importer en haut tournerait en rond
    c = recit.chronique(info, moi, trajets)
    for f in c["combats"]:
        f["places"] = [[noms.get(h, "?"), *reste] for h, *reste in f["places"]]
    c["morts"] = [[t, noms.get(h, "?"), *reste] for t, h, *reste in c["morts"]]
    return c


def juger_les_choix(info, moi, trajets, lieux, noms, combats, chutes):
    import decisions  # même raison
    fil = decisions.depuis(info, moi, trajets, lieux) if info.get("game_mode", 1) == 1 else None
    def nommer(film):
        for j in film["joueurs"]:
            j[0] = noms.get(j[0], "?")
        return film
    if fil:  # les scènes à rejouer : chaque combat, et chacune de tes morts
        for c in combats:
            fin = min(fil.duree, int(c["fin"]))
            c["occasions"] = decisions.occasions(fil, fin) if c["tues"] - c["perdus"] >= 2 and fil.vivant(fil.moi, fin) else []
            c["film"] = nommer(decisions.filmer(fil, c["debut"] - 10, min(c["fin"] + 8, c["debut"] + 60)))
        for m in chutes:
            m["film"] = nommer(decisions.filmer(fil, m["seconde"] - 14, m["seconde"] + 4))
    trouves, risques = decisions.trouver(fil)
    ratees = [[m["t"], m["occasions"]] for m in trouves if "occasions" in m]
    reproches = [(m["heure"] - 1, m.get("fin", m["heure"]) + 5 * ("fin" in m)) for m in trouves if not m["bien"]]
    tenir = decisions.situations(fil, trouves)
    moments = decisions.moments(fil, trouves=trouves)
    for m in moments:
        nommer(m["plan"]["film"])
        for p in (*m["plan"]["pions"], *filter(None, [m["plan"].get("allie")])):
            p[0] = noms.get(p[0], "?")
        s = m["scene"]
        s |= {k: noms.get(s[k], "?") for k in ("par",) if s.get(k)} | {k: [noms.get(s[k][0], "?"), *s[k][1:]] for k in ("tueur",) if s.get(k)}
        s |= {"eux": [noms.get(h, "?") for h in s["eux"]], "allies": [[v, noms.get(h, "?")] for v, h in s["allies"]]} if "eux" in s else {}
        s |= {"venus": [noms.get(h, "?") for h in s["venus"]]} if "venus" in s else {}
    return {"moments": moments, "reproches": reproches, "occasions": ratees, "risques": risques, "tenir": tenir, "fautes": decisions.compter(trouves) if fil else None, "farm": decisions.farmer(fil)}


def a_heros_egal(noms, moi, mesure, valeurs):
    """La moyenne des autres, ramenée à ton héros. Dynamo fait 27 % de dégâts de moins que la moyenne des héros à tous les niveaux : ce n'est pas un point faible.
    valeurs : [(joueur, sa valeur)]. notes/meilleurs.json (poids_des_heros) : ce que fait chaque héros, 1 pour la moyenne des coéquipiers."""
    import decisions
    tous = (decisions.MEILLEURS or {}).get("poids_des_heros") or {}
    poids = lambda j: (tous.get(noms.get(j["hero_id"])) or {}).get(mesure) or 1
    return statistics.mean(v / poids(j) for j, v in valeurs) * poids(moi)


PATRON = 9                # numéro de Valve : la première barre de vie du Patron
RACCOURCI, AU_MOINS_MORT = 20, 10  # secondes


def retours_reels(info):
    """La même partie, avec les vraies durées de mort. Valve donne la durée prévue, mais quand la première barre d'un Patron tombe, ses défenseurs
    déjà morts reviennent 20 s plus tôt, jamais moins de 10 s après (vérifié sur 150 parties, le 30 décembre 2026)."""
    chutes = {o["team"]: o["destroyed_time_s"] for o in info.get("objectives") or [] if o.get("team_objective_id") == PATRON and o.get("destroyed_time_s")}
    def corriger(m, chute):
        t, d = m["game_time_s"], m.get("death_duration_s") or 0
        reste = t + d - chute
        return {**m, "death_duration_s": chute - t + max(AU_MOINS_MORT, reste - RACCOURCI)} if t <= chute and reste > AU_MOINS_MORT else m
    return {**info, "players": [{**j, "death_details": [corriger(m, chutes[j["team"]]) for m in j["death_details"]]} if j["team"] in chutes and j.get("death_details") else j
                                for j in info["players"]]}


def analyser(partie, compte, noms):
    info = retours_reels(partie.get("match_info") or partie)
    joueurs = info["players"]
    moi = next((j for j in joueurs if j.get("account_id") == compte), None)
    if moi is None:
        raise Erreur("tu n'as pas joué cette partie")
    trajets = Trajets(info)
    lieux, duree = bases(joueurs, trajets), info.get("duration_s") or 0
    equipe = [j for j in joueurs if j["team"] == moi["team"]]
    lane = [j for j in joueurs if j["team"] != moi["team"] and moi.get("assigned_lane")
            and j.get("assigned_lane") == moi["assigned_lane"]] if duree >= BILAN_DE_LANE else []
    prises = prises_de(info)
    morts = {j["player_slot"]: morts_de(j, joueurs, trajets, lieux, prises) for j in equipe}
    kills = max(1, sum(j.get("kills") or 0 for j in equipe))

    def mesurer(j):
        m = morts[j["player_slot"]]
        return {**{e: sum(e in x["erreurs"] for x in m) for e in MORTS}, "morts": len(m),
                "structures": releve(j, duree, "boss_damage"), "degats": releve(j, duree, "player_damage"),
                "participation": 100 * ((j.get("kills") or 0) + (j.get("assists") or 0)) / kills,
                "souls20": releve(j, 1200) if duree >= 1200 else None}
    a_moi, autres = mesurer(moi), [(j, mesurer(j)) for j in equipe if j is not moi]
    mesures = {k: [v, a_heros_egal(noms, moi, k, [(j, x[k]) for j, x in autres])] for k, v in a_moi.items()
               if v is not None and autres}
    for k, champs in FACE_A_FACE.items():
        if lane:
            total = lambda j: sum(releve(j, BILAN_DE_LANE, c) for c in champs)
            mesures[k] = [total(moi), a_heros_egal(noms, moi, k, [(j, total(j)) for j in lane])]
    # La lane se gagne à deux : la moyenne de ton duo, et celle du duo d'en face.
    duo = [statistics.mean(releve(j, BILAN_DE_LANE) for j in l) for l in ([j for j in equipe if j.get("assigned_lane") == moi["assigned_lane"]], lane)] if lane else None
    # Une équipe réduite pendant plus de la moitié de la partie : elle ne dit rien de ton jeu, gagnée ou perdue.
    abandon = any(0 < (j.get("abandon_match_time_s") or 0) < duree / 2 for j in joueurs)
    miennes = morts[moi["player_slot"]]
    victoire = moi["team"] == info.get("winning_team")
    coequipiers = [origine_des_souls(j) for j in equipe if j is not moi]
    miens = origine_des_souls(moi)
    for m, d in zip(miennes, sorted(moi.get("death_details") or [], key=lambda d: d["game_time_s"])):
        if m["seconde"] == d["game_time_s"]:
            coup = pire_coup(info, moi, trajets, d)
            m["coup"] = coup and [noms.get(coup[0], "?"), *coup[1:]]
            m["arrivee"] = arrivee(moi, joueurs, trajets, d["game_time_s"]) if m["seconde"] >= FIN_DE_LANE else None
            if m["arrivee"]:
                m["arrivee"][5] = [noms.get(h, "?") for h in m["arrivee"][5]]
    chronique = raconter_faits(info, moi, trajets, noms)
    choix = juger_les_choix(info, moi, trajets, lieux, noms, (chronique or {}).get("combats", ()), miennes)
    accorder(miennes, choix["moments"])  # après les mesures : elles comparent des joueurs jugés de la même façon
    if choix["fautes"] is not None and (seules := sum(m["verdict"] is not None and m["verdict"]["genre"] == "evitable" and "choix" not in m and not any(a <= m["seconde"] <= z for a, z in choix["reproches"]) for m in miennes)):
        choix["fautes"]["seul"] = choix["fautes"].get("seul", 0) + seules  # une mort évitable est un choix raté, même sans autre reproche : la page ne se contredit plus
    return {
        "id": info["match_id"], "date": info.get("start_time") or 0, "duree": horodatage(duree),
        "heros": noms.get(moi["hero_id"], "?"), "equipe": moi["team"], "classee": info.get("match_mode") == 4, "pauses": [[p["game_time_s"], p["pause_duration_s"]] for p in info.get("match_pauses") or [] if p.get("pause_duration_s")], "victoire": victoire,
        "kda": [moi.get("kills") or 0, moi.get("deaths") or 0, moi.get("assists") or 0],
        # Street Brawl, bots, parties privées, annulées ou abandonnées : montrées, mais hors statistiques.
        "comptee": (info.get("game_mode", 1) == 1 and info.get("match_mode", 1) in (1, 4)
                    and not info.get("not_scored") and not moi.get("abandon_match_time_s") and not abandon
                    and moi.get("player_match_outcome", 1) in (1, 2) and bool(trajets.trajets)),
        "duo9": duo, "abandon": abandon,
        "sud": lieux[moi["team"]][1] < 0 if moi["team"] in lieux else None,
        "souls": {k: [n, statistics.mean(c[k] for c in coequipiers)] for k, n in miens.items()} if coequipiers else {},
        "courbe": [[s["time_stamp_s"], s.get("net_worth") or 0,
                    round(statistics.mean(releve(j, s["time_stamp_s"]) for j in equipe if j is not moi))]
                   for s in moi.get("stats") or []] if coequipiers else [],
        "avances": avances(info, moi),
        "deplacements": deplacements(moi, trajets, duree),
        "chronique": chronique,
        "degats_subis": degats_subis(info, moi["player_slot"], noms),
        "achats": achats.relever(moi, duree),
        "phases": phases(info, moi), "mesures": mesures, **choix,
        "morts": [{**m, "temps": horodatage(m["seconde"]),
                   "autour": [[noms.get(h, "?"), *reste] for h, *reste in m["autour"]],
                   "tueur": noms.get(m["tueur"], "?") if m["tueur"] is not None else "sbires ou structure"}
                  for m in miennes],
    }


def revue(mesures):
    """Ce qui a vraiment manqué dans une partie, du plus net au moins net : trois points au plus."""
    manques = []
    for k, (moi, reference) in mesures.items():
        if MESURES[k]:
            if moi < 0.75 * reference and reference - moi >= ECART_MINIMAL.get(k, 0):
                manques.append((1 - moi / reference, k))
        elif k != "morts" and moi >= 2 and moi >= 1.5 * reference:  # une seule mort ne prouve rien
            manques.append((1 - reference / moi, k))
    return [k for _, k in sorted(manques, reverse=True)[:3]]


# ---------------------------------------------------------------- profil et objectif

def des_siens(bilans, suivis):
    """(les parties des héros que tu travailles, ces héros), ou (toutes, []) s'il y en a moins de cinq."""
    siens = [b for b in bilans if b["heros"] in suivis]
    return (siens, [h for h in suivis if any(b["heros"] == h for b in siens)]) if len(siens) >= 5 else (bilans, [])


ASSEZ_DE_RANKED = 20       # parties : en dessous, le profil et l'objectif regardent aussi les parties normales


def ranked_d_abord(bilans, assez=ASSEZ_DE_RANKED):
    """Tes parties ranked s'il y en a assez, sinon toutes : beaucoup de joueurs n'ont pas encore débloqué la ranked."""
    ranked = [b for b in bilans if b.get("classee")]
    return ranked if len(ranked) >= assez else bilans


def profil(bilans):
    """Compare le joueur à ses coéquipiers des mêmes parties : ça neutralise victoires et défaites. Avec peu de parties, il faut un écart plus net."""
    lignes = {}
    for k, haut in MESURES.items():
        paires = [b["mesures"][k] for b in bilans if k in b["mesures"]]
        if len(paires) < 5:
            continue
        net = 2 if len(paires) >= 10 else 2.8
        ecarts = [m - e for m, e in paires]
        erreur = statistics.stdev(ecarts) / math.sqrt(len(ecarts))
        z = statistics.mean(ecarts) / erreur * (1 if haut else -1) if erreur else 0
        lignes[k] = {"moi": statistics.mean(m for m, _ in paires),
                     "equipe": statistics.mean(e for _, e in paires), "z": round(z, 1),
                     "avis": "fort" if z >= net else "faible" if z <= -net else "moyen"}
    return lignes


# Un seul point à la fois, suivi sur 20 parties. Ces quatre mesures sont celles qui séparent le mieux les joueurs Eternus des joueurs moins bien classés
# (31 décembre 2026, 210 parties ranked Eternus et 175 de Acolyte à Ritualist). Les morts, elles, sont aussi fréquentes à haut niveau : ce ne sont pas de bons points à suivre.
SUIVIES = ("caisses9", "jungle9", "souls9", "souls20")
SERIE, AVANT, DEPART = 20, 40, 10  # parties : la durée d'un suivi ; celles d'avant qui servent de repère, et le moins qu'il en faut.
# 40 et pas 20 : le point suivi est choisi parce qu'il est bas, il remonte donc un peu tout seul. Avec 20 parties de repère, un « mieux » sur 15 était faux ; avec 40, un sur 25.
NET, NET_A_PLUSIEURS = 2, 2.6  # erreurs types : en dessous, l'écart peut venir du hasard. Plus sévère quand quatre mesures sont lues d'un coup.

PEU = .3                   # écart type : plus près que ça des joueurs Eternus, il n'y a rien à corriger


def a_poids_egal(bilan, axe):
    """Ta valeur, ramenée au héros moyen : une partie de Haze et une partie de Dynamo se comparent."""
    import decisions
    poids = ((decisions.MEILLEURS or {}).get("poids_des_heros") or {}).get(bilan["heros"]) or {}
    return bilan["mesures"][axe][0] / (poids.get(axe) or 1)


def valeurs_de(bilans, axe):
    return [[b["date"], round(a_poids_egal(b, axe))] for b in bilans if axe in b["mesures"]]


def erreur_type(*groupes):
    return math.sqrt(sum(statistics.variance(g) / len(g) for g in groupes))


def sens(avant, apres, net=NET):
    """1 : mieux, -1 : moins bien, 0 : rien qui dépasse le hasard."""
    ecart, erreur = statistics.mean(apres) - statistics.mean(avant), erreur_type(avant, apres)
    return (ecart > 0) - (ecart < 0) if erreur and abs(ecart) >= net * erreur else 0


def eternus(axe):
    import decisions
    return ((decisions.MEILLEURS or {}).get("eternus") or {}).get(axe)


def tendances(bilans):
    """Tes 20 dernières parties contre celles d'avant (40 au plus), pour chaque mesure suivie. sens vaut None tant qu'il n'y a pas assez de parties d'avant."""
    lignes = {}
    for axe in SUIVIES:
        l = valeurs_de(bilans, axe)
        points, avant = l[-SERIE:], [v for _, v in l[-SERIE - AVANT:-SERIE]]
        if len(points) < DEPART:
            continue
        valeurs = [v for _, v in points]
        assez = len(avant) >= DEPART
        lignes[axe] = {"points": points, "moi": round(statistics.mean(valeurs)), "avant": round(statistics.mean(avant)) if assez else None,
                       "sens": sens(avant, valeurs, NET_A_PLUSIEURS) if assez else None, "eternus": (eternus(axe) or [None])[0]}
    return lignes


def commencer(bilans, axe):
    """Suivre ce point à partir de maintenant, ou None s'il n'y a pas assez de parties. La cible : le plus petit progrès que 20 parties peuvent montrer sans doute possible."""
    avant = [v for _, v in valeurs_de(bilans, axe)[-AVANT:]] if axe in SUIVIES else []
    if len(avant) < DEPART:
        return None
    moyenne = statistics.mean(avant)
    visible = NET * math.sqrt(statistics.variance(avant) * (1 / len(avant) + 1 / SERIE))
    return {"axe": axe, "depuis": bilans[-1]["date"], "depart": round(moyenne), "cible": 10 * round((moyenne + visible) / 10) if moyenne < 1000 else 100 * round((moyenne + visible) / 100)}


def nouvel_objectif(bilans, dernier=None):
    """Le point où tu es le plus loin des joueurs Eternus, si 20 parties suffisent pour voir un progrès."""
    choix = []
    for axe in SUIVIES:
        o, repere = commencer(bilans, axe), eternus(axe)
        retard = (repere[0] - o["depart"]) / repere[1] if o and repere else 0
        if retard >= PEU and o["cible"] <= repere[0]:
            choix.append((retard, o))
    if dernier and dernier["sens"] > 0 and len(choix) > 1:  # un point gagné laisse sa place ; un point sans progrès peut revenir
        choix = [c for c in choix if c[1]["axe"] != dernier["axe"]]
    return max(choix, key=lambda c: c[0])[1] if choix else None


def suivre(bilans, objectif):
    """Où en est le suivi : les parties d'avant, celles d'après, et le bilan quand il y en a 20."""
    l = valeurs_de(bilans, objectif["axe"])
    avant, apres = [p for p in l if p[0] <= objectif["depuis"]][-AVANT:], [p for p in l if p[0] > objectif["depuis"]][:SERIE]
    fini = len(apres) == SERIE
    return {"avant": avant, "apres": apres, "moyenne": round(statistics.mean(v for _, v in apres)) if apres else None, "fini": fini,
            "sens": sens([v for _, v in avant], [v for _, v in apres]) if fini and len(avant) >= 2 else None}


def mettre_a_jour(bilans, actuel, dernier, voulu=None):
    """Renvoie (objectif en cours, dernier objectif terminé). voulu : la mesure que le joueur choisit de suivre ; le compte repart alors de zéro."""
    maintenant = {"depuis": bilans[-1]["date"]} if bilans else {}  # le point se choisit sur les ranked, mais les 20 parties sont les prochaines, ranked ou non
    dernier = dernier if dernier and "sens" in dernier else None  # avant le 31 décembre 2026, un objectif durait 5 parties
    if voulu and (o := commencer(ranked_d_abord(bilans), voulu)):
        return {**o, **maintenant, "voulu": True}, dernier
    if actuel and "depart" in actuel and actuel["axe"] in SUIVIES:
        s = suivre(bilans, actuel)
        if not s["fini"]:
            return actuel, dernier
        dernier = {**actuel, "moyenne": s["moyenne"], "sens": s["sens"] or 0}
    nouveau = nouvel_objectif(ranked_d_abord(bilans), dernier)
    return nouveau and {**nouveau, **maintenant}, dernier
