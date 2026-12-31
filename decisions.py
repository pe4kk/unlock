"""Tes choix dans une partie, comparés à ceux des meilleurs dans la même situation. Ni réseau, ni fichier autre que notes/meilleurs.json.

Tout se juge avec ce qui était visible AVANT : un combat se juge dix secondes avant la première mort, jamais à son résultat
(ou, si tu fuyais déjà, quand l'ennemi est arrivé).
1. Fil : la partie seconde par seconde, vue de ton équipe.
2. chance() et cote() : la chance de gagner la partie, et celle de gagner un combat. Calculées sur des milliers de parties, vérifiées sur
   d'autres : elles donnent le bon gagnant environ trois fois sur quatre. Ce sont des indices, pas des preuves.
3. moments() : les choix qui ont compté. farmer() : ton farm par tranche de la partie.
"""
import json
import math
import statistics
from pathlib import Path

import analyse

METRE = analyse.UNITES_PAR_METRE
BASE = 100                     # mètres : la taille de ta base
PRES, PORTEE = 40, 90          # mètres : dans le combat ; assez près pour y aller en dix secondes
AVANT, APRES, SUITE = 10, 45, 180  # secondes : la cote, ce que tu fais ensuite, l'effet sur la partie
ECART_DE_VIE = 15              # points de % : en dessous, « vos vies étaient plus basses » n'explique pas un combat perdu
NET = .6                       # en dessous, le moment ne pesait plus sur la partie
DEBUT = 9 * 60                 # avant, c'est la lane : recit.py la compare à celle d'en face
PHASES = ((0, 540), (540, 900), (900, 1500), (1500, 2100))  # les bornes tombent sur des relevés de Valve
COMBAT, SBIRES, JUNGLE, ZIPLINE = 1, 2, 3, 6  # numéros de Valve
LANE_DE = {1: 0, 5: 0, 3: 1, 7: 1, 4: 2, 8: 2}
CHOIX = ("structure", "combat", "lane", "jungle", "base", "trajet")
SOURCES = {"sbires": (2,), "jungle": (3,), "caisses": (12,), "kills": (1, 6)}
MEILLEURS = json.loads(chemin.read_text(encoding="utf-8")) if (chemin := Path(__file__).with_name("notes") / "meilleurs.json").exists() else None


def distance(a, b):
    return math.dist(a, b) / METRE


def suites(actif, trou, debut=0):
    """[(début, fin)] des suites de secondes actives, en recollant les trous d'au plus `trou` secondes. Moins de 3 s ne compte pas."""
    l = []
    for t in (t for t, a in enumerate(actif) if a and t >= debut):
        if l and t - l[-1][1] <= trou:
            l[-1][1] = t
            l[-1][2] += 1
        else:
            l.append([t, t, 1])
    return [(a, b) for a, b, n in l if n >= 3]


class Fil:
    """La partie seconde par seconde. lieux, vies, activites et gestes : une liste par joueur."""
    def __init__(self, joueurs, moi, duree, bases, lieux, vies, activites, gestes, prises, relever):
        self.joueurs, self.moi, self.duree, self.relever = joueurs, moi, duree, relever
        self.lieux, self.vies, self.activites, self.gestes = lieux, vies, activites, gestes
        self.camp = joueurs[moi]["equipe"]
        self.nous = [k for k, j in enumerate(joueurs) if j["equipe"] == self.camp]
        self.eux = [k for k, j in enumerate(joueurs) if j["equipe"] != self.camp]
        self.bases = {True: bases[self.camp], False: bases[1 - self.camp]}
        self.terrain = math.dist(*self.bases.values())
        self.chutes = sorted((t, k, ici, tueur) for k, j in enumerate(joueurs) for t, _, ici, tueur in j["morts"] if ici)
        self.prises = sorted(prises, key=lambda p: p[0])  # [instant, équipe qui prend, nom, numéro]
        self.releves = joueurs[moi]["releves"]
        self.absent = [[(t, t + d) for t, d, *_ in j["morts"]] for j in joueurs]
        self.debout = []
        for x, y, nom, camp in MEILLEURS["structures"]:
            if camp != self.camp:  # les structures à prendre, et l'instant où elles tombent
                lane = min(range(3), key=lambda i: abs((.2, .5, .8)[i] - x))
                chute = min((t for t, e, n, i in self.prises if e == self.camp and n.lower() == nom and (nom == "patron" or LANE_DE.get(i) == lane)), default=math.inf)
                self.debout.append((((x * 2 - 1) * analyse.CARTE, (1 - y * 2) * analyse.CARTE), chute, nom, lane))

    def vivant(self, k, t):
        return self.lieux[k][t] is not None and not any(a <= t < b for a, b in self.absent[k])

    def pres(self, k, ici, t, rayon):
        return self.vivant(k, t) and distance(self.lieux[k][t], ici) < rayon

    def avancee(self, ici):
        """-1 à ta base, 0 au milieu, +1 à la leur."""
        return (math.dist(ici, self.bases[True]) - math.dist(ici, self.bases[False])) / self.terrain

    def a_la_base(self, k, t):
        ici = self.lieux[k][t]
        return ici is not None and distance(ici, self.bases[k in self.nous]) < 45

    def releve(self, t):
        return max((s for s in self.releves if s <= t), default=0)

    def seul(self, t, rayon=PRES):
        """Toi, chez eux, sans allié à moins de `rayon` mètres."""
        return self.vivant(self.moi, t) and self.avancee(self.lieux[self.moi][t]) > .1 and not any(k != self.moi and self.pres(k, self.lieux[self.moi][t], t, rayon) for k in self.nous)

    def isole(self, t):
        """Seul chez eux depuis analyse.ISOLE secondes, et personne assez près pour venir en dix secondes."""
        return self.seul(t, analyse.LOIN) and all(self.seul(max(0, s)) for s in range(t - analyse.ISOLE + 1, t))

    def seul_depuis(self, t):
        """Combien de secondes sans allié près de toi, chez eux : une minute au plus."""
        return next((n for n in range(60) if t - n < 0 or not self.seul(t - n)), 60)

    def souls(self, qui, t):
        return sum(self.relever(k, t, "net_worth") for k in qui)

    def avance(self, t):
        return self.souls(self.nous, t) - self.souls(self.eux, t)

    def elan(self, t):
        """Kills d'écart depuis le dernier relevé de Valve : les souls affichées datent de ce relevé."""
        depuis = self.releve(t)
        return sum(1 if k in self.eux else -1 for m, k, *_ in self.chutes if depuis < m <= t)

    def objectifs(self, t):
        return sum(analyse.POIDS[n] * (1 if e == self.camp else -1) for s, e, n, _ in self.prises if s <= t)

    def vivants(self, qui, t):
        return sum(self.vivant(k, t) for k in qui)

    def activite(self, k, t):
        """Ce que fait un joueur à cette seconde, d'après le relevé de Valve."""
        if not self.vivant(k, t):
            return "mort"
        a = self.activites[k][t]
        if a == SBIRES:
            ici = self.lieux[k][t]
            return "structure" if k in self.nous and any(t < chute and distance(ici, s) < 32 for s, chute, *_ in self.debout) else "lane"
        return "combat" if a == COMBAT else "jungle" if a == JUNGLE else "base" if self.a_la_base(k, t) else "trajet"


def depuis(info, moi, trajets, bases):
    """Le fil d'une partie de deadlock-api.com. None s'il manque des positions."""
    joueurs, duree = info["players"], int(info.get("duration_s") or 0)
    if not MEILLEURS or len(bases) != 2 or len(joueurs) != 12 or any(j["player_slot"] not in trajets.trajets for j in joueurs):
        return None
    place = {j["player_slot"]: k for k, j in enumerate(joueurs)}
    lieux, colonnes = [], {"health": [], "combat_type": [], "move_type": []}
    for j in joueurs:
        s, t = j["player_slot"], trajets.trajets[j["player_slot"]]
        rangs = [trajets._indice(s, x) for x in range(duree + 1)]
        lieux.append([trajets._brut(t, i) for i in rangs])
        for c, l in colonnes.items():
            v = t.get(c) or []
            l.append([v[i] if 0 <= i < len(v) else 0 for i in rangs])
    gens = [{"equipe": j["team"], "heros": j.get("hero_id"), "releves": [s["time_stamp_s"] for s in j.get("stats") or []],
             "morts": [(int(m["game_time_s"]), m.get("death_duration_s") or 0, (m["death_pos"]["x"], m["death_pos"]["y"]) if m.get("death_pos") else None,
                        place.get(m.get("killer_player_slot"))) for m in j.get("death_details") or []]} for j in joueurs]
    for l, j in zip(lieux, gens):  # au retour, le relevé montre encore une seconde ou deux la zone d'attente, hors de la carte
        for m, d, *_ in j["morts"]:
            attente = l[m + d - 1] if 0 < m + d <= duree else None
            for t in range(m + d, min(duree, m + d + 5) + 1):
                if attente is None or l[t] is None or distance(l[t], attente) > 1:
                    break
                l[t] = None
    prises = [(o["destroyed_time_s"], 1 - o["team"], analyse.nom_objectif(o["team_objective_id"]), o["team_objective_id"])
              for o in info.get("objectives") or [] if o.get("destroyed_time_s") and o["team_objective_id"]]
    prises += [(b["destroyed_time_s"], b.get("team_claimed"), "Mid Boss", None) for b in info.get("mid_boss") or [] if b.get("destroyed_time_s")]

    def relever(k, t, champ):
        if champ in SOURCES:
            r = [s for s in joueurs[k].get("stats") or [] if s["time_stamp_s"] <= t]
            return sum((g.get("gold") or 0) + (g.get("gold_orbs") or 0) for g in r[-1].get("gold_sources") or [] if g.get("source") in SOURCES[champ]) if r else 0
        return analyse.releve(joueurs[k], t, champ)
    return Fil(gens, joueurs.index(moi), duree, bases, lieux, colonnes["health"], colonnes["combat_type"], colonnes["move_type"], prises, relever)


# ---------------------------------------------------------------- les chances

def sigmoide(x):
    return 1 / (1 + math.exp(-max(-30, min(30, x))))


def chance(f, t, qui="niveau"):
    """La chance de gagner la partie à cet instant, entre 0 et 1."""
    m = t / 60
    e, o, a, tard = f.avance(t) / (3000 + 900 * m), f.objectifs(t) / 5, (f.vivants(f.nous, t) - f.vivants(f.eux, t)) / 3, min(m, 40) / 20
    return sigmoide(sum(p * x for p, x in zip(MEILLEURS["chance"][qui], (e, e * tard, f.elan(t) / 5, o, o * tard, a, a * tard))))


def cote(f, t, autour, lieu, avec_toi=False):
    """La chance de gagner un combat, et ce qui la fait : {raison: poids}. avec_toi : si tu y allais."""
    d = [min((distance(f.lieux[k][t], ici) for ici in autour), default=999) if f.vivant(k, t) else None for k in range(len(f.joueurs))]
    if avec_toi and d[f.moi] is not None:
        d[f.moi] = 0
    def camp(qui):
        la = [k for k in qui if d[k] is not None and d[k] < PRES]
        return (len(la), sum(d[k] is not None and PRES <= d[k] < PORTEE for k in qui), sum(d[k] is not None and d[k] >= PORTEE for k in qui),
                statistics.mean(f.vies[k][t] for k in la) if la else 0, statistics.mean(f.relever(k, t, "net_worth") for k in la) if la else 0)
    a, b, m = camp(f.nous), camp(f.eux), t / 60
    x = (a[0] - b[0], (a[0] - b[0]) * min(m - 9, 25) / 20, a[1] - b[1], a[2] - b[2], (a[3] - b[3]) / 50, math.log(max(1, a[4]) / max(1, b[4])) * 4,
         f.avance(t) / (3000 + 900 * m), -f.avancee(lieu), f.elan(t) / 3)
    p = [c * v for c, v in zip(MEILLEURS["duel"], x)]
    raisons = {"nombre": p[0] + p[1], "renforts": p[2], "vies": p[4], "souls": p[5] + p[6], "terrain": p[7]}
    return {"p": sigmoide(sum(p)), "raisons": raisons, "nous": a[0], "eux": b[0], "vies": (round(a[3]), round(b[3])), "souls": (round(a[4]), round(b[4]))}


def combats(f):
    """Les morts groupées en combats : à moins de 20 s et de 80 m l'une de l'autre."""
    l = []
    for c in f.chutes:
        g = next((g for g in reversed(l) if c[0] - g[-1][0] <= 20 and any(distance(c[2], q[2]) < 80 for q in g)), None)
        g.append(c) if g else l.append([c])
    return l


def presents(f, t, fin, ici, chutes):
    """[combien des vôtres, combien des leurs] sont venus dans ce combat, du début à la dernière mort : à moins de PRES, ou morts dedans."""
    tombes = {k for _, k, *_ in chutes}
    la = [k in tombes or any(f.pres(k, ici, s, PRES) for s in range(max(0, t), min(f.duree, fin) + 1, 2)) for k in range(len(f.joueurs))]
    return [sum(la[k] for k in f.nous), sum(la[k] for k in f.eux)]


def ensuite(f, t, secondes=APRES):
    """Le choix d'après, avec les mêmes seuils que ceux qui ont servi à mesurer les meilleurs."""
    n = dict.fromkeys((*CHOIX, "mort"), 0)
    for s in range(t + 1, min(f.duree, t + secondes) + 1):
        n[f.activite(f.moi, s)] += 1
    if n["structure"] >= 4:
        return "structure"
    if n["base"] >= 12:
        return "base"
    if n["combat"] >= 12:
        return "combat"
    if n["jungle"] >= 8 and n["jungle"] >= n["lane"]:
        return "jungle"
    return "lane" if n["lane"] >= 8 else "trajet"


# ---------------------------------------------------------------- la carte d'un moment

def chemin(f, debut, fin):
    """Ton trajet, un point toutes les trois secondes, sans les piétinements. Vide si tu ne bouges presque pas."""
    points = []
    for t in (*range(debut, fin, 3), fin):
        ici = f.lieux[f.moi][min(t, f.duree)]
        if ici is not None and (not points or distance(ici, points[-1]) >= 6):
            points.append(ici)
    return points if len(points) > 1 else []


CHIFFRES = "0123456789abcdefghijklmnopqrstuvwxyz"
IMAGE = 2  # secondes entre deux images d'un film


def filmer(f, debut, fin):
    """La scène rejouée : une image toutes les deux secondes. Par joueur, cinq signes par image : x, y (deux chiffres en base 36) et la vie ; « ----- » s'il est mort."""
    debut, fin = max(0, int(debut)), min(f.duree, int(fin))
    def image(k, t):
        if not f.vivant(k, t):
            return "-----"
        x, y = (round(v * 1295) for v in analyse.sur_carte(*f.lieux[k][t]))
        return "".join(CHIFFRES[n] for n in (x // 36, x % 36, y // 36, y % 36, round(35 * max(0, min(100, f.vies[k][t])) / 100)))
    return {"t": debut, "joueurs": [[j.get("heros"), "toi" if k == f.moi else "allie" if k in f.nous else "ennemi", "".join(image(k, t) for t in range(debut, fin + 1, IMAGE))]
                                    for k, j in enumerate(f.joueurs)],
            "morts": [[t, k, *analyse.sur_carte(*ici), tueur] for t, k, ici, tueur in f.chutes if debut <= t <= fin],
            "prises": [[t, n, e == f.camp, LANE_DE.get(i)] for t, e, n, i in f.prises if debut <= t <= fin]}


def fenetre(f, m, t, ta_mort, chutes):
    """Du début à la fin de ce qu'il faut revoir : le combat entier, et ce que tu fais après s'il est gagné."""
    g = m["genre"]
    if g == "poursuite" or m.get("arrive"):  # de son arrivée à la fin
        return t - 8, min(t + 80, max(m["heure"], max(x for x, *_ in chutes) if "cote" in m else 0) + 6)
    if "cote" in m:
        return t - 6, min(t + 50, max(x for x, *_ in chutes) + 6)
    if g in ("avance_prise", "avance_perdue"):
        return max(t - 40, chutes[0][0] - AVANT), min(t + APRES, ta_mort + 4)
    if g == "carte_ouverte":
        return t - 2, min(t + APRES, ta_mort + 4)
    return t - 6, min(t + 30, ta_mort + 4)


def dessiner(f, m, autour=(), chutes=()):
    """Ce qu'il faut pour dessiner la carte d'un moment : qui était où, ton trajet, qui meurt, la structure en jeu.
    autour : les deux premiers du combat ; ceux à moins de PRES sont ceux que cote() a comptés."""
    g, moi = m["genre"], f.moi
    t = m["t"]
    ta_mort = next((x for x, k, *_ in f.chutes if k == moi and x >= t), math.inf)
    fin = min(f.duree, ta_mort, t + (AVANT + 10 if "cote" in m else 25 if g == "seul_a_moins" else APRES))
    compte = [bool(autour) and f.vivant(k, t) and min(distance(f.lieux[k][t], a) for a in autour) < PRES for k in range(len(f.joueurs))]
    morts = {k for _, k, *_ in (chutes if "cote" in m else ())} | ({moi} if g in ("seul_a_moins", "poursuite") else set())
    pions = [[j.get("heros"), "toi" if k == moi else "allie" if k in f.nous else "ennemi", *analyse.sur_carte(*f.lieux[k][t]), f.vies[k][t], compte[k], k in morts]
             for k, j in enumerate(f.joueurs) if f.vivant(k, t)]
    p = {"t": t, "pions": pions, "chemin": [analyse.sur_carte(*x) for x in chemin(f, t, int(fin))],
         "prises": [[LANE_DE.get(i), n, e == f.camp] for s, e, n, i in f.prises if s <= t]}
    a, b = fenetre(f, m, t, ta_mort, chutes)
    p["film"] = filmer(f, a, b)
    p["suivi"] = [analyse.sur_carte(*f.lieux[moi][s]) for s in range(p["film"]["t"], int(min(f.duree, b, ta_mort - 1)) + 1, 4) if f.vivant(moi, s)]
    if f.vivant(moi, t):
        ici = f.lieux[moi][t]
        allies = [(distance(f.lieux[k][t], ici), k) for k in f.nous if k != moi and f.vivant(k, t) and not compte[k]]
        if allies:  # l'allié le plus proche qui n'est pas déjà du combat
            d, k = min(allies)
            p["allie"] = [f.joueurs[k].get("heros"), round(d)]
        if g in ("avance_perdue", "carte_ouverte"):  # la plus proche encore debout ; le Walker ne se prend qu'après le Guardian de sa lane
            p["cibles"] = [[*analyse.sur_carte(*s), nom, round(d)] for d, s, nom in a_prendre(f, t)[:1]]
    if g == "avance_prise":
        p["cibles"] = [[*analyse.sur_carte(*s), nom, None] for s, chute, nom, _ in f.debout if t - 5 <= chute <= t + 90]
        if "Mid Boss" in m["prises"]:
            p["cibles"].append([.5, .5, "Mid Boss", None])
    return p


# ---------------------------------------------------------------- les moments

def a_prendre(f, t):
    """Leurs structures encore debout, la plus proche de toi d'abord : [(mètres, place, nom)]. Un Walker ne se prend qu'après le Guardian de sa lane."""
    debout = [(s, nom, lane) for s, chute, nom, lane in f.debout if t < chute and nom != "patron"]
    gardees = {lane for _, nom, lane in debout if nom == "guardian"}
    return sorted((distance(s, f.lieux[f.moi][t]), s, nom) for s, nom, lane in debout if nom != "walker" or lane not in gardees)


def retours(f, t):
    """Dans combien de secondes chaque ennemi mort revient en jeu, le premier d'abord."""
    return sorted(round(b - t) for k in f.eux for a, b in f.absent[k] if a <= t < b)


def occasions(f, t):
    """Les structures prenables, la plus proche d'abord : [[x, y, nom, lane, mètres, de, à]]. « de » et « à » : les secondes où une wave devait y être pour la frapper. Y aller (8 m/s, une bonne allure en jeu), la frapper 10 s, avant le retour du deuxième ennemi mort.
    Sinon, n'avoir rien pris n'est pas une faute. Relevé le 28 décembre 2026 sur 1 944 parties, en deux lots : le reproche ainsi réduit sépare
    mieux le niveau de l'utilisateur des pros (1,4 et 1,6 fois plus fréquent, contre 1,3 et 1,5) et reste moins fréquent chez eux."""
    r = retours(f, t)
    if len(r) < 2:
        return []
    lane = {s: l for s, _, _, l in f.debout}
    return [[*analyse.sur_carte(*s), nom, lane[s], round(d), int(t + max(0, d / 8 - 5)), t + r[1] - 10] for d, s, nom in a_prendre(f, t) if d / 8 + 10 <= r[1]]


RECUL, SUIVI, BASSE = 10, 8, 60  # mètres reculés, mètres suivis en dix secondes ; en dessous de 60 % de vie, on ne traîne pas


def poursuivi(f, mort):
    """Tu recules et ton tueur te suit : tu ne t'es pas jeté dans ce combat, il faut chercher l'erreur avant. None sinon.
    {t: quand il arrive à moins de PRES, k: lui, vie: la tienne à cet instant, vers: vrai si c'est toi qui es allé vers lui}.
    Relevé le 28 décembre 2026 sur 3 176 joueurs de deux lots de parties : près de la moitié des combats perdus où tu meurs."""
    fin, moi, bout, k = mort
    d = fin - AVANT
    if k is None or k not in f.eux or d < 0 or not all(f.vivant(q, d) for q in (moi, k)) or f.lieux[k][fin - 1] is None:
        return None
    metres = f.terrain / METRE / 2  # avancee() vaut 2 d'une base à l'autre
    recul = lambda a, b: (f.avancee(a) - f.avancee(b)) * metres
    if recul(f.lieux[moi][d], bout) < RECUL or recul(f.lieux[k][d], f.lieux[k][fin - 1]) < SUIVI:
        return None
    t, a_portee = d, lambda x: f.vivant(moi, x) and f.pres(k, f.lieux[moi][x], x, PRES)
    while t > max(1, d - 60) and f.vivant(moi, t - 1) and any(a_portee(x) for x in range(max(0, t - 6), t)):
        t -= 1
    while t < d and not a_portee(t):
        t += 1
    b, toi, lui = max(0, t - 8), 0, 0
    if f.vivant(moi, b) and f.vivant(k, b):  # qui a réduit la distance, dans les huit secondes d'avant ?
        ecart = distance(f.lieux[moi][b], f.lieux[k][b])
        toi, lui = ecart - distance(f.lieux[moi][t], f.lieux[k][b]), ecart - distance(f.lieux[moi][b], f.lieux[k][t])
    return {"t": t, "k": k, "vie": f.vies[moi][t], "vers": toi >= 10 and toi > lui}


def detailler(f, m, chutes=()):
    """Ce que recit.py peut dire de précis sur cette scène, au même instant que la carte. Rien n'est deviné : ce qui manque n'y est pas."""
    p, moi, s = m["plan"], f.moi, {}
    t, ta_mort = p["t"], next((c for c in f.chutes if c[1] == moi and c[0] == m["heure"]), None)
    nom = lambda k: f.joueurs[k].get("heros")
    if "cote" in m:
        la = {q[0]: q for q in p["pions"] if q[5]}
        nous, eux = ([k for k in camp if nom(k) in la and k != moi] for camp in (f.nous, f.eux))
        dedans = [*nous, *([moi] if any(q[1] == "toi" and q[5] for q in p["pions"]) else [])]
        s["eux"] = [nom(k) for k in eux]
        s["vie"] = f.vies[moi][t] if moi in dedans else None
        s["allies"] = sorted([f.vies[k][t], nom(k)] for k in nous)
        tueurs = [q for _, k, _, q in chutes if k in f.nous and q is not None and q in f.eux]
        if tueurs:
            k = max(set(tueurs), key=lambda k: (tueurs.count(k), -k))
            s["tueur"] = [nom(k), tueurs.count(k), len([1 for _, k, *_ in chutes if k in f.nous])]
        s["premier"] = chutes[0][1] == moi
    if not m["bien"] and (ici := chutes[0][2] if chutes and "cote" in m else ta_mort and ta_mort[2]):  # les ennemis en vie au moment du choix, et venus ensuite
        venus = [nom(k) for k in f.eux if f.vivant(k, t) and any(f.pres(k, ici, x, PRES) for x in range(t, min(f.duree, m.get("fin", m["heure"])) + 1, 2))]
        if "total" not in m or len(venus) == m["total"][1]:  # sinon, d'autres étaient morts à cet instant, et revenus depuis : le compte ne dirait pas tout
            s["venus"] = venus
    if m["genre"] in ("avance_perdue", "carte_ouverte"):
        s["retours"] = retours(f, t)[:2]
    if m["genre"] in ("seul_a_moins", "poursuite") and ta_mort:
        s["par"] = nom(ta_mort[3]) if ta_mort[3] in f.eux else None
        s["seul"] = f.vivant(moi, t) and not any(k != moi and f.pres(k, f.lieux[moi][t], t, PRES) for k in f.nous)
    return s


RISQUES = ("nombre", "renforts")  # se battre à moins nombreux : les meilleurs le font autant ou plus. Une faute seulement si tu étais isolé


PLUS_RICHES = 1.25  # en moyenne, ceux qui sont dans le combat


def reprocher(raisons, isole, souls):
    """Les raisons d'un combat mal engagé, celle à corriger d'abord, ou None si ce n'est pas une faute.
    souls : la richesse moyenne des présents, (nous, eux). La vie passe devant, si elle comptait aussi : c'est elle qu'on peut corriger tout de suite.
    Être derrière n'est pas un choix : seul compte l'écart avec ceux qu'on attaque. À 25 % de plus chez eux, une fois sur cinq gagné, à tous les niveaux ;
    les Eternus y vont autant, mais ils affrontent des Eternus : leur fréquence ne dit pas si c'est bon (31 décembre 2026, 1 715 parties, notes/connaissances.json)."""
    if raisons[:1] == ["souls"]:
        return ["vies", "souls"] if "vies" in raisons else raisons if souls[1] >= PLUS_RICHES * max(1, souls[0]) else None
    return None if raisons and raisons[0] in RISQUES and not isole else raisons


def trouver(f):
    """(tous les choix qui ont compté : [{genre, bien, t, …}] ; les combats perdus à moins nombreux, qui n'en sont pas : [instant, nous, eux]). Le texte s'écrit dans recit.py.

    heure : ce qui s'est passé, la seule heure montrée ; t : dix secondes avant, quand on pouvait encore choisir.
    Mourir juste après être revenu en jeu n'est pas une faute : dans les 90 s, cela suit 30 % des retours des Eternus, et 26 % de ceux des joueurs
    de bas rang (relevé le 31 décembre 2026 sur 3 300 retours)."""
    if f is None:
        return [], []
    moi, trouves, risques = f.moi, [], []
    memo = {}
    def v(t):
        t = max(0, min(f.duree, t))
        return memo.setdefault(t, chance(f, t))
    def garder(genre, bien, t, poids, autour=(), chutes=(), **faits):
        apres = v(min(t + SUITE, f.duree))
        ouverte = 4 * v(t) * (1 - v(t))  # une partie déjà jouée n'apprend rien
        bouge = (apres - v(t)) * (1 if bien else -1)
        trouves.append({"genre": genre, "bien": bien, "t": t, "heure": t, "avant": round(100 * v(t)), "apres": round(100 * apres),
                        "note": round(poids * ouverte * (1 + 4 * max(0, bouge)), 2), "vu": (autour, chutes), **faits})

    miennes = [(t, t + d) for t, d, *_ in f.joueurs[moi]["morts"]]
    mort_vers = lambda a, b: next((t for t, _ in miennes if a <= t <= b), None)
    tous = combats(f)
    for g in tous:
        t0, k0, ici, tueur = g[0]
        t, fin = t0 - AVANT, g[-1][0]
        if t0 < DEBUT or t0 > f.duree - 30 or tueur is None or not (f.vivant(k0, t) and f.vivant(tueur, t)):
            continue
        perdus, tues = sum(q[1] in f.nous for q in g), sum(q[1] in f.eux for q in g)
        autour = (f.lieux[k0][t], f.lieux[tueur][t])
        c = cote(f, t, autour, ici)
        def expliquer(c):  # un petit écart de vie n'explique rien : ne pas le citer
            return sorted(((k, x) for k, x in c["raisons"].items() if k != "vies" or abs(c["vies"][0] - c["vies"][1]) >= ECART_DE_VIE), key=lambda r: r[1])
        poids = expliquer(c)
        def raisons(l):  # les deux qui pèsent le plus, et au moins une : un pourcentage n'est jamais donné sans explication
            return [k for i, (k, x) in enumerate(l) if abs(x) > (.15 if i else .02)][:2]
        faits = {"autour": autour, "chutes": g, "cote": round(100 * c["p"]), "nous": c["nous"], "eux": c["eux"], "vies": c["vies"], "souls": c["souls"], "tues": tues, "perdus": perdus,
                 "total": presents(f, t, fin, ici, g), "raisons": raisons([q for q in poids if q[1] < 0]), "atouts": raisons([q for q in poids[::-1] if q[1] > 0]), "heure": t0, "fin": fin}
        if loin := max((o for o in tous if o is not g and len(o) >= 3 and abs(o[-1][0] - t0) <= 20), key=len, default=None):  # deux combats en même temps : le dire, pour que les comptes se comprennent
            faits["ailleurs"] = [sum(q[1] in f.nous for q in loin), sum(q[1] in f.eux for q in loin), round(min(distance(q[2], ici) for q in loin), -1)]
        a = min(distance(f.lieux[moi][t], i) for i in autour) if f.vivant(moi, t) else None
        dedans = a is not None and a < PRES
        gros = min(3, len(g))
        ta_mort = next((q for q in g if q[1] == moi), None)
        chasse = poursuivi(f, ta_mort) if ta_mort and dedans and perdus > tues and c["p"] <= .4 else None
        def mal_engage(la, note, faits):
            if (r := reprocher(faits["raisons"], f.isole(la), faits["souls"])) is not None:
                garder("mauvais_combat", False, la, note, **faits | {"raisons": r, "seul_depuis": f.seul_depuis(la)})
            elif faits["raisons"][0] in RISQUES and faits["nous"] < faits["eux"]:  # un risque normal, perdu cette fois : relecture.rappel en parle de temps en temps
                risques.append([t0, faits["nous"], faits["eux"]])
        if chasse:  # le combat se juge quand l'ennemi arrive, pas quand tu fuis déjà
            la, k = chasse["t"], chasse["k"]
            place = (f.lieux[moi][la], f.lieux[k][la])
            avant = cote(f, la, place, place[0])
            suite = {"autour": place, "chutes": g, "heure": ta_mort[0], "vie": chasse["vie"], "secondes": ta_mort[0] - la}
            if chasse["vie"] <= BASSE:
                garder("poursuite", False, la, 1.3 * gros * (1 - avant["p"]), cause="blesse", **suite)
            elif avant["p"] > .4:
                pass  # rien n'annonçait que ça tournerait mal
            elif chasse["vers"]:
                pires = [q for q in expliquer(avant) if q[1] < 0]
                mal_engage(la, 1.3 * gros * (1 - avant["p"]), faits | {"autour": place, "cote": round(100 * avant["p"]), "arrive": True,
                           "nous": avant["nous"], "eux": avant["eux"], "vies": avant["vies"], "souls": avant["souls"], "raisons": raisons(pires)})
            elif f.seul(la):
                garder("poursuite", False, la, 1.3 * gros * (1 - avant["p"]), cause="seul", **suite)
        elif dedans and perdus > tues and c["p"] <= .4 and ta_mort is None:
            if c["nous"] < c["eux"]:  # perdu sans y mourir : les meilleurs en ont autant
                risques.append([t0, c["nous"], c["eux"]])
        elif dedans and perdus > tues and c["p"] <= .4:
            mal_engage(t, 1.3 * gros * (1 - c["p"]), faits)
        elif dedans and perdus > tues and c["p"] >= .7 and len(g) >= 2:
            garder("combat_gache", False, t, gros * .8 * c["p"], **faits)
        elif dedans and tues > perdus and len(g) >= 2 and c["p"] <= .45:
            garder("combat_arrache", True, t, gros * (1 - c["p"]), **faits)
        elif a is not None and PRES <= a < PORTEE and len(g) >= 2:
            la = f.vivant(moi, min(f.duree, t0 + 8)) and distance(f.lieux[moi][min(f.duree, t0 + 8)], ici) < 45
            avec = cote(f, t, autour, ici, True)["p"]
            faits |= {"metres": 10 * round(a / 10), "avec": round(100 * avec)}
            if la and tues > perdus:  # ne pas y aller n'est pas une faute : à situation égale, y aller ne rapporte ni kill ni souls de plus, et on y meurt plus souvent (31 décembre 2026, 1 715 parties)
                garder("combat_rejoint", True, t, gros * .7, **faits)
            elif not la and perdus > tues and avec <= .3:
                garder("combat_evite", True, t, gros * .6, **faits)
        # un combat gagné ouvre la carte : qu'en as-tu fait ?
        if tues - perdus >= 2 and f.vivant(moi, fin) and fin < f.duree - SUITE and (dedans or distance(f.lieux[moi][fin], ici) < PRES):
            prises = [p[2] for p in f.prises if fin - 5 <= p[0] <= fin + 90 and p[1] == f.camp]
            suite = ensuite(f, fin)
            if prises:
                garder("avance_prise", True, fin, .8 + .3 * sum(map(analyse.POIDS.get, prises)), chutes=g, prises=prises, tues=tues, perdus=perdus, suite=suite)
            elif suite in ("base", "trajet", "combat") and mort_vers(fin, fin + APRES) is None and (la := occasions(f, fin)):  # mort juste après : rien pris n'est pas un choix
                garder("avance_perdue", False, fin, 1.6 if suite != "combat" else 1.2, chutes=g, tues=tues, perdus=perdus, suite=suite, occasions=la)
    for t, retour in miennes:
        if t < DEBUT or t > f.duree - 60:
            continue
        s = t - AVANT
        if f.vivant(moi, s):
            manque = f.vivants(f.eux, s) - f.vivants(f.nous, s)
            if manque >= 2 and f.isole(s):
                garder("seul_a_moins", False, s, 1.9, manque=manque, seul_depuis=f.seul_depuis(s), duree=round(retour - t), heure=t)
    # ils sont deux de moins et rien ne se passe autour de toi : le moment de prendre quelque chose
    libre = None
    for t in range(DEBUT, f.duree - 60, 5):
        ouvert = f.vivant(moi, t) and distance(f.lieux[moi][t], f.bases[True]) > BASE and f.vivants(f.nous, t) - f.vivants(f.eux, t) >= 2 and not any(f.pres(k, f.lieux[moi][t], t, 80) for k in f.eux)
        if ouvert and libre is None:
            suite, prises = ensuite(f, t), [p for p in f.prises if t <= p[0] <= t + 90 and p[1] == f.camp]
            if suite in ("base", "trajet") and not prises and mort_vers(t, t + APRES) is None and (la := occasions(f, t)) and not any(m["genre"] == "avance_perdue" and abs(m["t"] - t) < 60 for m in trouves):
                garder("carte_ouverte", False, t, 1.3, suite=suite, plus=f.vivants(f.nous, t) - f.vivants(f.eux, t), occasions=la)
        libre = (libre or t) if ouvert else None

    return [m for m in trouves if m["note"] >= NET], risques


def moments(f, combien=5, trouves=None):
    """Ceux que la page montre, dans l'ordre de la partie, avec leur carte. trouves : ce que trouver() a déjà rendu."""
    # les plus nets d'abord, jamais deux fois le même instant ; au moins une réussite s'il y en a, deux moments au plus par genre
    choisis = []
    def prendre(liste, limite):
        for m in liste:
            if len(choisis) < limite and all(abs(m["t"] - x["t"]) >= 45 for x in choisis) and sum(x["genre"] == m["genre"] for x in choisis) < 2:
                choisis.append(m)
    trouves = sorted(trouver(f)[0] if trouves is None else trouves, key=lambda m: -m["note"])
    prendre([m for m in trouves if not m["bien"]], combien - 1)
    prendre([m for m in trouves if m["bien"]], combien)
    for m in choisis:
        autour, chutes = m.pop("vu")
        m["plan"] = dessiner(f, m, autour, chutes)
        m["scene"] = detailler(f, m, chutes)
    return sorted(choisis, key=lambda m: m["t"])


def compter(trouves):
    """Combien de choix ratés par sujet, sans la limite de la page. Un combat bien choisi et perdu n'en est pas un."""
    import recit
    n = {}
    for s in map(recit.sujet_du_choix, trouves):
        if s and s != "execution":
            n[s] = n.get(s, 0) + 1
    return n


COURT, LONG = 10, 20       # secondes seul chez eux : jusqu'à COURT, c'est repartir vite ; au-delà de LONG, c'est rester (ce qui sépare les niveaux, 1 715 parties). Entre les deux, on ne tranche pas
SOIGNE, CALME = 70, 5      # % de vie retrouvée ; secondes sans ennemi à moins de PRES : on peut choisir de partir


def situations(f, trouves):
    """Les fois où une consigne pouvait être suivie, et si elle l'a été : {sujet: [[instant, oui ou non]]}. Pour dire, à la partie suivante, si elle a été tenue.
    Rien pour les sujets que les données ne peuvent pas vérifier (attendre un meilleur moment, l'exécution, éviter plus riche que soi : on ne sait pas qui attaque qui).
    Les choix ratés du même sujet comptent toujours comme « non » : la page ne dit jamais « tenue » à côté du même reproche."""
    if f is None:
        return None
    import recit
    moi, bout = f.moi, f.duree - 30
    rates = {s: [m for m in trouves if recit.sujet_du_choix(m) == s] for s in ("vies", "seul", "structure")}
    # seul chez eux : un passage d'au moins cinq secondes. S'il leur manque deux joueurs, avancer seul est permis
    seul = []
    for a, b in suites([f.seul(t, analyse.LOIN) and f.vivants(f.nous, t) - f.vivants(f.eux, t) < 2 for t in range(bout + 1)], 3, DEBUT):
        n = b - a + 1
        if n > LONG or 5 <= n <= COURT and f.vivant(moi, b + 1):
            seul.append([a, n <= COURT])
    # la vie basse et personne autour : te soigner, ou te battre quand même
    def ennemi(t):
        return any(f.pres(k, f.lieux[moi][t], t, PRES) for k in f.eux)
    vies, t = [], DEBUT
    while t < bout:
        if f.vivant(moi, t) and f.vies[moi][t] <= 50 and not f.a_la_base(moi, t) and all(f.vivant(moi, s) and not ennemi(s) for s in range(t - CALME, t + 1)):
            debut, coups = t, 0
            while t < bout:
                t += 1
                if f.vivant(moi, t) and (f.a_la_base(moi, t) or f.vies[moi][t] >= SOIGNE):
                    vies.append([debut, True])
                    break
                coups += f.vivant(moi, t) and f.vies[moi][t] <= BASSE and f.activites[moi][t] == COMBAT and ennemi(t)
                if coups >= 3 or not f.vivant(moi, t):
                    if t - debut >= 10:  # rattrapé tout de suite : tu n'as pas eu le temps de choisir
                        vies.append([debut, False])
                    break
        t += 1
    rates["vies"] = [m for m in rates["vies"] if m["genre"] == "poursuite" or f.vivant(moi, m["t"]) and f.vies[moi][m["t"]] <= 50]
    # une structure prenable : elle tombe, ou tu pousses la wave
    structure = [[m["t"], True] for m in trouves if m["genre"] == "avance_prise" and occasions(f, m["t"])]
    libre = False
    for t in range(DEBUT, max(DEBUT, f.duree - SUITE), 5):
        ouvert = f.vivant(moi, t) and f.vivants(f.nous, t) - f.vivants(f.eux, t) >= 2
        if ouvert and not libre and all(abs(t - x) >= 60 for x, _ in structure) and ensuite(f, t) in ("structure", "lane") and occasions(f, t):
            structure.append([t, True])
        libre = ouvert
    faits = {"vies": vies, "seul": seul, "structure": structure}
    for s, l in faits.items():
        for m in rates[s]:  # le même moment ne compte qu'une fois
            l[:] = [x for x in l if abs(x[0] - m["t"]) > 45] + [[m["t"], False]]
        l.sort()
    return faits


def des_meilleurs(duree):
    """Ce que les meilleurs ratent en moyenne dans une partie de cette durée (en secondes) : {sujet: nombre}."""
    return {s: n * max(0, duree - DEBUT) / 600 for s, n in ((MEILLEURS or {}).get("fautes") or {}).items()}


# ---------------------------------------------------------------- le farm

def farmer(f, qui=None):
    """Ton farm par tranche de la partie, par minute de jeu : souls par source, camps, waves, et ce que tu fais après une wave."""
    if f is None:
        return []
    k = f.moi if qui is None else qui
    actes = [f.activite(k, t) for t in range(f.duree + 1)]
    waves, camps = suites([a == "lane" for a in actes], 6), suites([a == "jungle" for a in actes], 5)
    tout, lignes, releves = sorted(waves + camps), [], f.joueurs[k]["releves"]
    for debut, fin in PHASES:
        if fin > f.duree or fin not in releves or debut and debut not in releves:
            break
        minutes = (fin - max(20, debut)) / 60
        gagne = lambda champ: (f.relever(k, fin, champ) - (f.relever(k, debut, champ) if debut else 0)) / minutes
        apres = dict.fromkeys(("jungle", "lane", "structure", "combat", "base", "rien"), 0)
        for _, t in (w for w in waves if debut <= w[0] < fin):
            voila = actes[t + 1:t + 25]
            if len(voila) == 24 and "mort" not in voila:
                premiers = {a: next((i for i, x in enumerate(voila) if x == a and (a != "lane" or i >= 6)), None) for a in apres if voila.count(a) >= 2}
                premiers = {a: i for a, i in premiers.items() if i is not None}
                apres[min(premiers, key=premiers.get) if premiers else "rien"] += 1
        trous = [b[0] - a[1] for a, b in zip(tout, tout[1:]) if debut <= a[1] < fin
                 and (entre := actes[a[1]:b[0]]).count("mort") == entre.count("base") == 0 and entre.count("combat") < 4]
        lignes.append({"souls": round(gagne("net_worth")), **{s: round(gagne(s)) for s in SOURCES},
                       "camps": round(sum(debut <= a < fin for a, _ in camps) / minutes, 2), "waves": round(sum(debut <= a < fin for a, _ in waves) / minutes, 2),
                       "camps_eux": round(sum(debut <= a < fin and f.avancee(f.lieux[k][a]) > .05 for a, _ in camps) / minutes, 2),
                       "apres": apres, "trous": [sum(trous), len(trous)]})
    return lignes
