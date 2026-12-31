"""Fabrique la partie montrée en exemple sur la page publique : entièrement inventée, puis lue par le même code que les vraies.

python3 telephone/exemple.py
Écrit exemple-resume.json (la ligne de la liste) et partie-exemple.json (la page complète). Aucune donnée d'un vrai joueur.
"""
import json, math, random, sys
from itertools import cycle
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
DUREE, MOI, BASES = 1935, 0, ((.5, .93), (.5, .07))
HEROS = ["Paradox", "Abrams", "Ivy", "Lash", "Wraith", "Bebop", "Haze", "Seven", "Vindicta", "Warden", "Infernus", "McGinnis"]  # six chez toi, six en face
LANES = [.8, .8, .5, .5, .2, .2] * 2
# Souls par minute de chacun : avant 9 min, de 9 à 20, après. Ta lane est gagnée, puis ils passent devant, puis vous revenez.
RYTHMES = [(690, 1250, 1650), (560, 1000, 1400), (600, 1050, 1500), (590, 1000, 1450), (610, 1100, 1500), (580, 1000, 1400),
           (560, 1250, 1300), (590, 1300, 1350), (570, 1200, 1250), (580, 1150, 1250), (600, 1250, 1300), (560, 1150, 1200)]
# Les combats : début, lieu, qui y va, qui meurt (décalage, joueur, tueur).
COMBATS = [
    (300, (.8, .47), [0, 1, 6, 7], [(6, 7, 0)]),
    (655, (.5, .4), [2, 3, 8, 9, 10], [(5, 3, 8), (12, 2, 10)]),
    (742, (.8, .3), [0, 6, 7, 8, 9], [(8, 0, 6)]),  # la faute à montrer : seul chez eux
    (905, (.2, .62), [4, 5, 3, 10, 11, 9], [(5, 5, 10), (11, 10, 4)]),
    (1062, (.5, .5), [0, 2, 3, 7, 8, 9, 10, 11], [(4, 2, 8), (9, 0, 7), (13, 3, 9)]),
    (1290, (.8, .66), [0, 1, 2, 4, 6, 7, 8], [(6, 6, 0), (10, 8, 4), (16, 7, 1), (19, 2, 7)]),
    (1505, (.5, .45), [0, 1, 2, 3, 4, 7, 9, 10, 11], [(5, 9, 0), (9, 11, 3), (15, 3, 10), (18, 10, 4)]),
    (1690, (.22, .33), [0, 4, 5, 6, 8], [(5, 0, 6), (9, 8, 5), (13, 6, 4)]),
    (1850, (.5, .16), [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11], [(8, 7, 0), (12, 10, 1), (17, 6, 4), (22, 1, 9), (26, 9, 0)]),
]
# Les structures : instant, équipe qui la perd, numéro de Valve (1 à 4 Guardian, 5 à 8 Walker, 10 et 11 Shrine, 0 Patron).
OBJECTIFS = [(520, 1, 4), (700, 0, 3), (790, 0, 4), (950, 1, 1), (1105, 0, 7), (1130, 0, 8), (1345, 1, 8), (1370, 1, 3), (1555, 1, 7), (1735, 1, 5), (1882, 1, 10), (1896, 1, 11), (DUREE, 1, 0)]


# Ce que tu achètes : la seconde et le nom interne. Rien entre 17:50 et 25:40 : trois morts les poches pleines.
ACHATS = [(20, "upgrade_medic_bullets"), (330, "upgrade_high_velocity_mag"), (480, "upgrade_long_range"), (790, "upgrade_magic_burst"), (1080, "upgrade_express_shot"), (1560, "upgrade_magic_tempo")]
SORTS = {}  # {héros: ses quatre sorts, en noms internes}, rempli depuis les images du jeu


def achats_inventes(k, souls, chutes):
    import replay
    return [{"game_time_s": t, "item_id": replay.numero(n), "sold_time_s": 0, "flags": 0} for t, n in ACHATS] if k == MOI else []


def sorts_inventes():
    """Chacun lance ses sorts pendant les scènes, à tour de rôle."""
    l = []
    for n, h in enumerate(HEROS):
        siens = cycle(SORTS.get(h) or [])
        for debut, _, gens, _ in COMBATS:
            if n in gens and SORTS.get(h):
                l += [[debut + d + n * .4, h, next(siens)] for d in range(-4 + n % 3, 24, 5)]
    return sorted(l)


def fabriquer(numeros, analyse):
    hasard = random.Random(7)
    monde = lambda p: ((p[0] * 2 - 1) * analyse.CARTE, (1 - p[1] * 2) * analyse.CARTE)
    morts = [[] for _ in HEROS]
    for debut, lieu, _, chutes in COMBATS:
        for d, qui, tueur in chutes:
            morts[qui].append((debut + d, 14 + (debut + d) // 42, tueur, (lieu[0] + hasard.uniform(-.02, .02), lieu[1] + (.012 if qui < 6 else -.012))))
    absent = lambda k, t: next((m for m in morts[k] if m[0] <= t < m[0] + m[1]), None)

    def etapes(k):  # où va le joueur : la lane, puis lane et jungle en alternance, et les combats quand il y est
        camp, l, y0 = k >= 6, LANES[k], BASES[k >= 6][1]
        front = lambda t: .5 + (.035 if not camp else -.035) + (.03 * math.sin(t / 47 + k))
        pas = [(0, BASES[camp]), (12, BASES[camp]), (34, (l, .72 if not camp else .28)), (48, (l, front(48)))]
        t = 60
        while t < 540:
            pas.append((t, (l + hasard.uniform(-.022, .022), front(t)))); t += 9
        while t < DUREE:
            chez = .66 if not camp else .34
            pas.append((t, (l + hasard.uniform(-.02, .02), chez + hasard.uniform(-.06, .02) * (1 if not camp else -1)))); t += 26
            pas.append((t, (l + (.5 - l) * .45 + hasard.uniform(-.05, .05), chez + .05 * (1 if not camp else -1) + hasard.uniform(-.04, .04)))); t += 24
        for debut, lieu, gens, _ in COMBATS:
            if k in gens:
                pas = [p for p in pas if not debut - 34 < p[0] < debut + 34]
                a = 2 * math.pi * k / 12
                pas += [(debut - 12, (lieu[0] + .055 * math.cos(a), lieu[1] + (.06 if not camp else -.06) + .02 * math.sin(a)))] + [
                    (debut + s, (lieu[0] + .028 * math.cos(a + s / 9), lieu[1] + (.018 if not camp else -.018) + .016 * math.sin(a + s / 7))) for s in range(-4, 30, 5)]
        for s, perdant, numero in OBJECTIFS:  # après un combat gagné, l'équipe va prendre la structure
            if (k >= 6) != bool(perdant) and s > 760 and k % 6 in (0, 1, 3, 4) and not absent(k, s - 6):
                x, y = {3: (.5, .62), 4: (.8, .62), 7: (.5, .74), 8: (.8, .74), 1: (.2, .62), 5: (.2, .74), 10: (.46, .87), 11: (.54, .87), 0: (.5, .92)}[numero]
                y = 1 - y if perdant else y
                pas = [p for p in pas if not s - 16 < p[0] < s + 4] + [(s - 12, (x + hasard.uniform(-.02, .02), y + (.03 if perdant else -.03))), (s, (x + hasard.uniform(-.02, .02), y + (.03 if perdant else -.03)))]
        for m in morts[k]:
            pas = [p for p in pas if not m[0] - 1 <= p[0] < m[0] + m[1] + 25] + [(m[0], m[3]), (m[0] + m[1], BASES[camp]), (m[0] + m[1] + 25, (l, .74 if not camp else .26))]
        return sorted(pas)

    joueurs, traces = [], []
    en_combat = lambda k, t: next((c for c in COMBATS if k in c[2] and c[0] - 3 <= t <= c[0] + 27), None)
    for k, nom in enumerate(HEROS):
        pas, xs, ys, vies, combats, allures, vie = etapes(k), [], [], [], [], [], 100
        for t in range(DUREE + 1):
            i = max(i for i, p in enumerate(pas) if p[0] <= t); a, b = pas[i], pas[min(i + 1, len(pas) - 1)]
            part = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            mort, c = absent(k, t), en_combat(k, t)
            x, y = mort[3] if mort and t < mort[0] + 3 else BASES[k >= 6] if mort else tuple(u + (v - u) * part for u, v in zip(a[1], b[1]))
            prochaine = next((m[0] for m in morts[k] if 0 < m[0] - t <= 12), None)
            vie = 0 if mort else 100 if absent(k, t - 1) else round(100 * (prochaine - t) / 13) if prochaine else max(38, vie - 3) if c else min(100, vie + 1)
            x, y = monde((x, y)); xs.append(x); ys.append(y); vies.append(vie)
            lane = abs((x / analyse.CARTE + 1) / 2 - LANES[k]) < .035
            combats.append(1 if c and not mort else 0 if mort or t < 40 else 2 if lane and t % 26 < 15 else 3 if not lane and t % 50 > 28 else 0)
            allures.append(4 if t % 17 == 0 else 7 if t % 11 < 2 else 0)
        traces.append({"player_slot": k + 1, "x_min": -analyse.CARTE, "y_min": -analyse.CARTE, "x_max": analyse.CARTE, "y_max": analyse.CARTE, "x_pos": [round((x / analyse.CARTE + 1) / 2 * 16383) for x in xs],
                       "y_pos": [round((y / analyse.CARTE + 1) / 2 * 16383) for y in ys], "health": vies, "combat_type": combats, "move_type": allures})
        kills = [m[0] for l in morts for m in l if m[2] == k]
        aides = [debut + d for debut, _, gens, chutes in COMBATS for d, qui, tueur in chutes if k in gens and tueur != k and (qui < 6) != (k < 6)]
        a, b, c = RYTHMES[k]
        souls = lambda t: round(600 + a * min(t, 540) / 60 + b * max(0, min(t, 1200) - 540) / 60 + c * max(0, t - 1200) / 60 + 260 * sum(x <= t for x in kills) - 700)
        fort = 1.15 if k == MOI else .8 + .05 * (k % 5)
        releves = [{"time_stamp_s": t, "net_worth": souls(t), "kills": sum(x <= t for x in kills), "deaths": sum(m[0] <= t for m in morts[k]), "assists": sum(x <= t for x in aides),
                    "gold_lane_creep": round(souls(t) * (.34 if k == MOI else .38)), "gold_lane_creep_orbs": round(souls(t) * .16), "gold_neutral_creep": round(souls(t) * (.1 if k == MOI else .15)), "gold_player": 300 * sum(x <= t for x in kills),
                    "gold_boss": round(souls(t) * .08), "gold_treasure": round(souls(t) * .02), "gold_sources": [{"source": analyse.CAISSES, "gold": round(souls(t) * (.03 if k == MOI else .06)), "gold_orbs": 0}],
                    "creep_kills": round(t / 60 * (3 if k == MOI else 2.7)), "neutral_kills": round(t / 40), "player_damage": round(fort * 9 * t + 6 * max(0, t - 900)), "boss_damage": round((3.1 if k == MOI else 1.6 + .2 * (k % 4)) * t), "denies": t // 400}
                   for t in (180, 360, 540, 720, 900, 1200, 1500, 1800, DUREE)]
        joueurs.append({"account_id": k + 1, "player_slot": k + 1, "team": int(k >= 6), "hero_id": numeros[nom], "assigned_lane": {.2: 1, .5: 4, .8: 6}[LANES[k]], "kills": len(kills), "deaths": len(morts[k]), "assists": len(aides), "net_worth": souls(DUREE),
                        "stats": releves, "items": achats_inventes(k, souls, [m[0] for m in morts[k]]), "abandon_match_time_s": 0,
                        "death_details": [{"game_time_s": m[0], "death_duration_s": m[1], "killer_player_slot": m[2] + 1, "time_to_kill_s": 6, "death_pos": dict(zip("xyz", (*monde(m[3]), 0))), "killer_pos": dict(zip("xyz", (*monde(m[3]), 0)))} for m in morts[k]]})
    sources = [("Bullet", 0), ("Ability", 0), ("Melee", 0)]
    degats = [{"dealer_player_slot": k + 1, "damage_sources": [{"source_details_index": i, "damage_to_players": [{"target_player_slot": 1, "damage": [n]}]} for i, n in enumerate((2100 + 300 * (k % 3), 1500 + 700 * (k == 7), 200))]} for k in range(6, 12)]
    return {"match_id": 1, "start_time": 1795000000, "duration_s": DUREE, "winning_team": 0, "game_mode": 1, "match_mode": 1, "not_scored": False, "players": joueurs,
            "objectives": [{"team": e, "team_objective_id": n, "destroyed_time_s": t} for t, e, n in OBJECTIFS], "mid_boss": [{"team_killed": 0, "team_claimed": 0, "destroyed_time_s": 1590}],
            "match_paths": {"interval_s": 1, "x_resolution": 16383, "y_resolution": 16383, "paths": traces},
            "damage_matrix": {"damage_dealers": degats, "source_details": {"stat_type": [n for _, n in sources], "source_name": [s for s, _ in sources]}}}


if __name__ == "__main__":
    import analyse, construire, relecture
    onglets, cfg, _, c = construire.conseils()
    bilan = analyse.analyser(fabriquer({n: i for i, n in c.noms.items()}, analyse), MOI + 1, c.noms)
    interne = {v[0]: k for k, v in c.images["classes"].items()}
    SORTS.update({h: [interne[n] for n, _ in c.images["competences"][h]] for h in HEROS})
    bilan["sorts"] = sorts_inventes()
    page = relecture.relire(bilan, c.regles if hasattr(c, "regles") else {o["nom"]: o["regles"] for o in onglets}, c.images) | {"inventee": True}
    for nom, d in (("partie-exemple.json", page), ("exemple-resume.json", relecture.resumer(bilan, cfg["heros"], bilan["date"]))):
        (ICI / nom).write_text(json.dumps(d, ensure_ascii=False), "utf-8")
    for x in page["choix"]: print(analyse.horodatage(x["heure"]), x["titre"], "|", x["texte"])
    for m in page["morts"]: print(m["temps"], m["verdict"], [p["titre"] for p in m["points"]])
    for l in page["recit"]["lignes"]: print(l["nom"], l["texte"])
