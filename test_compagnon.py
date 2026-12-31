"""python -m unittest : analyse, objectif, boucle et page, sans réseau, ni Steam, ni Windows."""
import http.client
import io
import json
import os
import random
import re
import sqlite3
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

import analyse as a
import carnet
import coach
import compagnon as c
import decisions
import installation
import reglages
import recit

NOMS = {1: "Haze", 10: "Paradox"}
BASE_AMIE, BASE_ENNEMIE = 0, 400  # mètres, sur un axe
DUREE = 1300


def joueur(place, equipe, metres, morts=(), degats=100, **k):
    """Part de sa base, puis reste immobile à `metres` de l'origine."""
    return {"account_id": 100 + place, "player_slot": place, "team": equipe, "hero_id": 10 if place == 1 else 1,
            "kills": 1, "deaths": len(morts), "assists": 2, "death_details": list(morts), "metres": metres,
            "stats": [{"time_stamp_s": t, "net_worth": place * t, "boss_damage": degats, "player_damage": 50}
                      for t in (180, 600, 1200, DUREE)], **k}


def mort(t, tueur=7, duree=20, metres=300):
    return {"game_time_s": t, "death_duration_s": duree, "killer_player_slot": tueur,
            "death_pos": {"x": metres * a.UNITES_PAR_METRE, "y": 0, "z": 0}}


def trajet(j, retard=0):
    """Relevé i = seconde i, plus `retard` ; à la mort, la vie tombe à 0 et la position aussi."""
    depart = BASE_AMIE if j["team"] == 0 else BASE_ENNEMIE
    x, vie = [], []
    for i in range(DUREE + retard):
        t = i - retard
        mort_ici = any(m["game_time_s"] <= t < m["game_time_s"] + m["death_duration_s"] for m in j["death_details"])
        metres = 0 if mort_ici else depart if t < 60 else j["metres"](t) if callable(j["metres"]) else j["metres"]
        x.append(round(metres * a.UNITES_PAR_METRE))
        vie.append(0 if mort_ici else 100)
    return {"player_slot": j["player_slot"], "x_min": 0, "x_max": 20000, "y_min": 0, "y_max": 20000,
            "x_pos": x, "y_pos": [0] * len(x), "health": vie}


def partie(joueurs, identifiant=5, debut=1000, trajets=True, retards=None, **k):
    # Un joueur de chaque équipe reste à sa base : elles sont ainsi toujours connues.
    joueurs = [*joueurs, joueur(5, 0, BASE_AMIE), joueur(12, 1, BASE_ENNEMIE)]
    return {"match_info": {
        "match_id": identifiant, "start_time": debut, "duration_s": DUREE, "winning_team": 0, "game_mode": 1,
        "match_mode": 1, "players": joueurs, "match_paths": {"interval_s": 1.0, "x_resolution": 20000,
        "y_resolution": 20000, "paths": [trajet(j, (retards or {}).get(j["player_slot"], 0)) for j in joueurs]}
        if trajets else None, **k}}


def analyser(p):
    return a.analyser(p, 101, NOMS)


class Analyse(unittest.TestCase):
    def erreurs(self, morts, *autres, **k):
        moi = joueur(1, 0, k.pop("metres", 300), morts)
        return [m["erreurs"] for m in analyser(partie([moi, *autres], **k))["morts"]]

    def test_seul_ou_accompagne(self):
        ennemi = joueur(7, 1, 310)
        self.assertEqual(self.erreurs([mort(900)], ennemi), [["isolee"]])
        self.assertEqual(self.erreurs([mort(900)], joueur(2, 0, 280), ennemi), [[]])
        self.assertEqual(self.erreurs([mort(300)], ennemi), [[]])  # phase de lane

    def test_seul_chez_soi_n_est_pas_une_erreur(self):
        self.assertEqual(self.erreurs([mort(900, metres=100)], joueur(7, 1, 110), metres=100), [[]])

    def test_au_milieu_on_n_est_chez_personne(self):
        for metres, attendu in ((210, []), (260, ["isolee"])):  # les bases sont à 0 et 400 m
            self.assertEqual(self.erreurs([mort(900, metres=metres)], joueur(7, 1, metres + 5), metres=metres), [attendu])

    def test_avance_de_l_equipe(self):
        b = analyser(partie([joueur(1, 0, 300)]))  # la valeur vaut place × temps : 1 et 5 contre 12
        self.assertEqual(b["avances"][0], [180, (1 + 5 - 12) * 180])

    def test_allie_mort_ne_compte_pas(self):
        self.assertEqual(self.erreurs([mort(900)], joueur(2, 0, 280, [mort(880, metres=280)]), joueur(7, 1, 310)),
                         [["isolee"]])

    def test_inferiorite_et_tueur_lointain(self):
        moi = {"metres": 300}  # seul chez eux
        self.assertEqual(self.erreurs([mort(900, **moi)], joueur(8, 1, 305), joueur(7, 1, 330), **moi), [["isolee", "inferiorite"]])
        self.assertEqual(self.erreurs([mort(900, **moi)], joueur(8, 1, 305), joueur(7, 1, 360), **moi), [["isolee"]])  # personne ne le voyait 10 s avant

    def genre(self, *autres, moi=300, **k):
        b = analyser(partie([joueur(1, 0, moi, [mort(900)]), *autres], **k))
        return b["morts"][0]["verdict"]["genre"], b["morts"][0]["erreurs"]

    def test_une_mort_n_est_pas_toujours_une_erreur(self):
        ennemi, a_deux = joueur(7, 1, 310), joueur(2, 0, 290)
        self.assertEqual(self.genre(ennemi), ("evitable", ["isolee"]))
        tue = joueur(8, 1, 310, [mort(890, metres=310)])
        self.assertEqual(self.genre(ennemi, tue), ("echangee", []))  # un kill contre ta mort
        self.assertEqual(self.genre(ennemi, objectives=[{"team": 1, "team_objective_id": 7, "destroyed_time_s": 910}]), ("echangee", []))
        allie = joueur(2, 0, 290, [mort(905, metres=290)])
        self.assertEqual(self.genre(ennemi, allie), ("ensemble", []))
        self.assertEqual(self.genre(ennemi, a_deux), ("indecise", []))

    def test_seul_depuis_peu_n_est_pas_une_erreur(self):
        """31/12/2026 : seul depuis moins de dix secondes, ou un allié à moins de 90 m : aussi fréquent chez les Eternus."""
        ennemi = joueur(7, 1, 310)
        self.assertEqual(self.genre(ennemi, joueur(2, 0, lambda t: 290 if t < 885 else 100)), ("indecise", []))
        self.assertEqual(self.genre(ennemi, joueur(2, 0, 240)), ("indecise", []))
        self.assertEqual(self.genre(ennemi, joueur(2, 0, 200)), ("evitable", ["isolee"]))

    def test_le_danger_arrive_trop_tard_pour_etre_vu(self):
        arrive = [joueur(p, 1, lambda t: 310 if t >= 895 else 390) for p in (7, 8, 9)]
        self.assertEqual(self.genre(joueur(2, 0, 290), *arrive), ("indecise", []))
        self.assertEqual(self.genre(joueur(2, 0, 290), *[joueur(p, 1, 310) for p in (7, 8, 9)]), ("indecise", []))  # un allié à côté : un risque normal
        self.assertEqual(self.genre(*[joueur(p, 1, 215) for p in (7, 8, 9)], moi=210), ("indecise", []))  # seul, mais au milieu : pareil chez les meilleurs
        self.assertEqual(self.genre(*[joueur(p, 1, 310) for p in (7, 8, 9)]), ("evitable", ["isolee", "inferiorite"]))

    def test_mourir_peu_apres_un_retour_n_est_pas_une_faute(self):
        """31/12/2026 : dans les 90 s, cela suit 30 % des retours des Eternus et 26 % de ceux des joueurs de bas rang."""
        self.assertEqual(self.erreurs([mort(600), mort(700), mort(900)], joueur(2, 0, 280)), [[], [], []])

    def test_premiere_barre_du_patron(self):
        """Quand elle tombe, les défenseurs déjà morts reviennent 20 s plus tôt, jamais moins de 10 s après. Les autres morts ne changent pas."""
        info = {"objectives": [{"team": 1, "team_objective_id": 9, "destroyed_time_s": 1000}],
                "players": [{"team": e, "death_details": [{"game_time_s": t, "death_duration_s": d} for t, d in ((900, 60), (980, 70), (985, 30), (992, 15), (1010, 60))]} for e in (0, 1)]}
        durees = lambda j: [m["death_duration_s"] for m in j["death_details"]]
        nous, eux = a.retours_reels(info)["players"]
        self.assertEqual((durees(nous), durees(eux)), ([60, 70, 30, 15, 60], [60, 50, 25, 15, 60]))

    def test_a_heros_egal(self):
        """Deux joueurs qui font chacun ce que fait d'habitude leur héros sont à égalité."""
        with mock.patch.dict(decisions.MEILLEURS, {"poids_des_heros": {"Dynamo": {"degats": .8}, "Haze": {"degats": 1.25}}}):
            lui, elle = {"hero_id": 5}, {"hero_id": 6}
            noms = {5: "Dynamo", 6: "Haze"}
            self.assertAlmostEqual(a.a_heros_egal(noms, lui, "degats", [(elle, 25000)]), 16000)
            self.assertAlmostEqual(a.a_heros_egal(noms, lui, "structures", [(elle, 25000)]), 25000)  # rien de connu : rien ne change

    def test_ranked_d_abord(self):
        ranked, normales = [{"classee": True}] * 20, [{"classee": False}] * 3
        self.assertEqual((len(a.ranked_d_abord(ranked + normales)), len(a.ranked_d_abord(ranked[1:] + normales))), (20, 22))

    def test_trajet_en_retard_recale(self):
        """Audit : le trajet d'un allié a 40 s de retard ; ses morts permettent de le recaler."""
        def approche(t):
            return 280 if t >= 880 else 100
        allie = joueur(2, 0, approche, [mort(700, metres=100)])
        self.assertEqual(self.erreurs([mort(900)], allie, joueur(7, 1, 310)), [[]])
        self.assertEqual(self.erreurs([mort(900)], allie, joueur(7, 1, 310), retards={2: 40}), [[]])

    def test_deplacements(self):
        """5 m par seconde, un slide sur quatre ; ni la zipline, ni les combats, ni la mort ne comptent."""
        info = partie([joueur(1, 0, lambda t: 5 * (t % 40), [mort(900)])])
        t = info["match_info"]["match_paths"]["paths"][0]
        n = len(t["x_pos"])
        self.assertIsNone(analyser(info)["deplacements"])  # relevé sans les gestes
        t["move_type"] = [4 if i % 4 == 0 else 0 for i in range(n)]
        t["combat_type"] = [0] * n
        d = analyser(info)["deplacements"]
        self.assertAlmostEqual(d["vitesse"], 5, delta=.3)
        self.assertAlmostEqual(d["slide"], 25, delta=2)
        self.assertEqual(d["air"], 0)
        t["combat_type"] = [1] * n
        self.assertIsNone(analyser(info)["deplacements"])
        t["combat_type"], t["move_type"] = [0] * n, [6] * n
        self.assertIsNone(analyser(info)["deplacements"])
        b = lambda h, v: {"heros": h, "deplacements": {"vitesse": v}}
        self.assertEqual(a.moyennes_des_pas([b("Violet", 7), b("Violet", 8), b("Violet", 9), b("Haze", 7), {"heros": "Haze"}]), {"Violet": {"parties": 3, "vitesse": 8}})

    def test_modes_speciaux_non_comptes(self):
        moi = joueur(1, 0, 300)
        self.assertTrue(analyser(partie([moi]))["comptee"])
        for k in ({"game_mode": 4}, {"match_mode": 3}, {"not_scored": True}, {"trajets": False}):
            self.assertFalse(analyser(partie([moi], **k))["comptee"], k)
        self.assertFalse(analyser(partie([{**moi, "abandon_match_time_s": 500}]))["comptee"])

    def test_equipe_reduite_ne_compte_pour_personne(self):
        moi = joueur(1, 0, 300)
        for quand, comptee in ((200, False), (DUREE - 60, True)):
            for equipe in (0, 1):
                self.assertEqual(analyser(partie([moi, joueur(3, equipe, 300, abandon_match_time_s=quand)]))["comptee"], comptee)

    def test_street_brawl_sans_recit_de_lane(self):
        b = analyser(partie([joueur(1, 0, 300), joueur(7, 1, 310)], game_mode=4))
        self.assertEqual((b["chronique"], b["moments"], b["farm"]), (None, [], []))

    def test_retard_qui_grandit(self):
        """Le trajet prend du retard petit à petit : entre deux repères, on compte un retard intermédiaire."""
        j = joueur(1, 0, lambda t: t / 4)  # il avance tout droit
        t = a.Trajets(partie([j])["match_info"])
        t.reperes[1] = [(0, 0), (1000, 40)]
        self.assertEqual([t._indice(1, x) for x in (0, 500, 1000, 1100)], [-1, 519, 1039, 1139])

    def test_echange_avec_ta_mort_dedans(self):
        def genre(allies, ennemis):
            autres = [joueur(p, 0, 300, [mort(902)]) for p in (2, 3)[:allies]] + [joueur(p, 1, 300, [mort(903)]) for p in (7, 8)[:ennemis]]
            return analyser(partie([joueur(1, 0, 300, [mort(900)]), *autres]))["morts"][0]["verdict"]["genre"]
        self.assertEqual((genre(0, 1), genre(1, 2)), ("echangee", "echangee"))
        self.assertNotEqual(genre(1, 1), "echangee")  # deux morts chez vous, une chez eux

    @mock.patch.dict(decisions.MEILLEURS, {"poids_des_heros": {}})
    def test_mesures(self):
        b = analyser(partie([joueur(1, 0, 300, degats=900), joueur(2, 0, 280, degats=300)]))
        self.assertEqual(b["mesures"]["structures"], [900, 200])  # l'allié resté à la base fait 100
        self.assertEqual((b["heros"], b["victoire"], b["kda"], b["duree"]), ("Paradox", True, [1, 0, 2], "21:40"))
        with self.assertRaises(coach.Erreur):
            a.analyser(partie([joueur(1, 0, 0)]), 999, NOMS)

    def test_faits_d_une_mort(self):
        m = analyser(partie([joueur(1, 0, 300, [mort(900)]), joueur(2, 0, 280), joueur(7, 1, 310)]))["morts"][0]
        self.assertEqual(m["faits"], {"seconde": 900, "allies": 1, "ennemis": 1, "chez_eux": True, "verdict": "indecise", "duree": 900,
                                      "revenu": False, "vie": 100})
        self.assertEqual(sorted((h, allie) for h, allie, *_ in m["autour"]), [("Haze", False), ("Haze", True)])

    def test_degats_subis(self):
        def recu(source, degats, cible=1):
            return {"source_details_index": source, "damage_to_players": [{"target_player_slot": cible, "damage": [0, degats]}]}
        matrice = {"source_details": {"stat_type": [0, 0, 0, 1, 0], "source_name": ["Bullet", "Ability", "bombe", "bombe", "bombe_crit"]},
                   "damage_dealers": [{"dealer_player_slot": 7, "damage_sources": [
                       recu(0, 300), recu(1, 100), recu(2, 70), recu(3, 999), recu(4, 30), recu(0, 50, cible=2)]},
                       {"damage_sources": [recu(0, 500)]}]}  # sans numéro de joueur : un sbire
        b = analyser(partie([joueur(1, 0, 300), joueur(7, 1, 310)], damage_matrix=matrice))
        self.assertEqual(b["degats_subis"], {"genres": {"armes": 300, "competences": 100, "melee": 0},
                                             "sources": [["Haze", "bombe", 100]]})
        self.assertIsNone(analyser(partie([joueur(1, 0, 300)]))["degats_subis"])

    def test_origine_des_souls(self):
        moi, allie = joueur(1, 0, 300), joueur(2, 0, 280)
        moi["stats"][-1] |= {"gold_neutral_creep": 500, "gold_neutral_creep_orbs": 100}
        allie["stats"][-1] |= {"gold_neutral_creep": 1000}
        self.assertEqual(analyser(partie([moi, allie]))["souls"]["jungle"], [600, 500])  # l'autre allié n'a rien

    @mock.patch.dict(decisions.MEILLEURS, {"poids_des_heros": {}})
    def test_lane_comparee_aux_adversaires_directs(self):
        lane = [joueur(1, 0, 300, assigned_lane=1), joueur(2, 0, 300, assigned_lane=1),
                joueur(7, 1, 310, assigned_lane=1), joueur(9, 1, 310, assigned_lane=4)]
        self.assertEqual(analyser(partie(lane))["mesures"]["souls9"], [180, 7 * 180])

    def test_caisses_et_guardian_en_lane(self):
        """Valve range les caisses à part : gold_treasure est un bonus d'équipe, pas des caisses."""
        moi, lui = joueur(1, 0, 300, assigned_lane=1), joueur(7, 1, 310, assigned_lane=1)
        tot = {"time_stamp_s": 540, "boss_damage": 2000, "gold_neutral_creep": 300, "gold_neutral_creep_orbs": 50,
               "gold_sources": [{"source": 12, "gold": 400, "gold_orbs": None}, {"source": 5, "gold": 90}]}
        moi["stats"] = [tot, {**tot, "time_stamp_s": 1300, "gold_treasure": 1000, "boss_damage": 5000}]
        b = analyser(partie([moi, lui, joueur(2, 0, 280)]))
        self.assertEqual([b["mesures"][k][0] for k in ("caisses9", "jungle9", "structures9")], [400, 350, 2000])
        self.assertEqual((b["souls"]["caisses"][0], b["souls"]["objectifs"][0]), (400, 1000))

    def test_petits_ecarts_ignores(self):
        self.assertEqual(a.revue({"caisses9": [0, 120], "structures9": [100, 2000]}), ["structures9"])

    def test_revue_seulement_ce_qui_a_manque(self):
        self.assertEqual(a.revue({"structures": [1000, 4000], "degats": [900, 1000], "souls20": [700, 1000],
                                  "isolee": [4, 1], "morts": [9, 1]}),
                         ["structures", "isolee", "souls20"])


def bilan(date, isolee=0, inferiorite=0, structures=(100, 100), **k):
    return {"id": date, "date": date, "comptee": True, "heros": "Paradox", "victoire": True, "kda": [1, 1, 1],
            "duree": "30:00", "morts": [], "mesures": {
                "isolee": [isolee, 1], "inferiorite": [inferiorite, 1],
                "structures": list(structures)}, **k}


class Arret(unittest.TestCase):
    def test_un_compagnon_tout_juste_lance_s_arrete(self):
        """31/12/2026 : lancé une seconde avant la désinstallation, il ignorait la demande d'arrêt, plus vieille que lui, et tournait toujours."""
        with tempfile.TemporaryDirectory() as d, mock.patch.object(installation.compagnon, "ARRET", Path(d) / "arret"), mock.patch.object(installation, "dire"), \
                mock.patch.object(installation, "occupe", side_effect=[True, True, True, False]), mock.patch.object(installation.time, "sleep", side_effect=lambda _: installation.compagnon.ARRET.unlink()) as pauses:
            installation.arreter()
        self.assertEqual(pauses.call_count, 2)


class Recit(unittest.TestCase):
    """Le bilan d'une partie. Les joueurs 1 à 3 sont dans ton équipe, 7 à 9 en face."""
    TERRAIN = {"lanes": {}, "structures": []}

    def raconter(self, joueurs, avances=(), **k):
        b = analyser(partie(joueurs, **k))
        return recit.raconter({**b, "avances": [list(x) for x in avances] or b["avances"]}, self.TERRAIN)

    def lignes(self, r, nom):
        return [l["texte"] for l in r["lignes"] if l["nom"] == nom]

    def combat(self, t, metres=300, **k):
        return [joueur(1, 0, k.get("moi", metres), k.get("mes", ())), joueur(2, 0, metres, [mort(t, metres=metres)]), joueur(3, 0, metres, [mort(t + 5, metres=metres)]),
                joueur(4, 0, metres, [mort(t + 8, metres=metres)]), joueur(7, 1, metres), joueur(8, 1, metres)]

    def test_avance_perdue(self):
        r = self.raconter(self.combat(900), [(600, 20000), (1200, -4000)], winning_team=1,
                          objectives=[{"team": 0, "team_objective_id": 7, "destroyed_time_s": 940}, {"team": 0, "team_objective_id": 0, "destroyed_time_s": 1300}])
        self.assertEqual(r["titre"], "Vous meniez de 20\u202f000 souls à 10:00, et vous perdez quand même.")
        texte, = self.lignes(r, "Le tournant")
        self.assertIn("vos 20\u202f000 souls d'avance deviennent 4\u202f000 de retard", texte)
        self.assertIn("Combat perdu 3 morts à 0, puis ils prennent 1 Walker.", texte)
        carte = next(l["carte"] for l in r["lignes"] if "carte" in l)
        self.assertEqual(sum(p[4] for p in carte["pions"]), 3)  # trois croix
        self.assertEqual(carte["tombees"], [])  # le Walker n'est pas encore tombé

    def test_ta_place_dans_le_combat(self):
        fin = [(600, 0), (1200, -9000)]
        for mes, moi, attendu in (([mort(870, duree=60)], 300, "Tu étais déjà mort."), ([mort(900)], 300, "Tu y meurs."), ((), 100, "Tu étais loin"), ((), 300, None)):
            texte, = self.lignes(self.raconter(self.combat(900, mes=mes, moi=moi), fin, winning_team=1), "Le tournant")
            self.assertEqual(attendu in texte if attendu else "Tu " not in texte, True, texte)

    def test_les_combats_manques_ne_sont_pas_un_reproche(self):
        """31/12/2026 : un ou plusieurs, y aller ne rapporte rien de plus en moyenne."""
        def equipe(*instants):
            allies = [joueur(p, 0, 300, [mort(t + p, metres=300) for t in instants]) for p in (2, 3, 4)]
            return [joueur(1, 0, 100), *allies, joueur(7, 1, 300), joueur(8, 1, 300)]
        dit = lambda *t: any("sans toi" in x for x in self.lignes(self.raconter(equipe(*t), winning_team=1), "À travailler"))
        self.assertEqual((dit(800), dit(750, 900, 1050)), (False, False))

    def test_victoire_sans_mort_a_toujours_quelque_chose_a_travailler(self):
        r = self.raconter([joueur(1, 0, 300, assigned_lane=1), joueur(2, 0, 300), joueur(7, 1, 310, assigned_lane=1)], [(600, 5000), (1200, 9000)])
        self.assertIn("aucune mort", self.lignes(r, "Bien joué")[0])
        travail = self.lignes(r, "À travailler")
        self.assertEqual(len(travail), 2)
        self.assertTrue(all("Les meilleurs avec Paradox" in t for t in travail), travail)

    def test_partie_finie_trop_tard(self):
        r = self.raconter([joueur(1, 0, 300), joueur(7, 1, 310)], [(600, 15000), (1200, -4000)], winning_team=1,
                          objectives=[{"team": 1, "team_objective_id": 7, "destroyed_time_s": 700}])
        self.assertIn("aucune structure prise après 11:40, soit 10 min", self.lignes(r, "À travailler")[0])

    def test_dix_lignes_au_plus(self):
        r = self.raconter(self.combat(900, mes=[mort(700), mort(790), mort(900)]), [(600, 20000), (1200, -4000)], winning_team=1)
        self.assertLessEqual(len(r["lignes"]), 5)
        self.assertLess(len(r["titre"]) + sum(len(l["nom"]) + len(l["texte"]) for l in r["lignes"]), 650)

    def test_le_tournant_vient_apres_leur_derniere_avance(self):
        t = recit.moment_cle({"victoire": False, "avances": [[600, 0], [900, -9000], [1500, 30000], [1800, 20000], [2100, -12000]]})
        self.assertEqual(t, (1800, 20000, 2100, -12000))

    def test_victoire_malgre_un_retour(self):
        titre, court = recit.resultat({"victoire": True, "avances": [[600, 5000], [1200, 32000], [1800, -1000], [2100, 6000]]})
        self.assertEqual(court, "Gagnée malgré leur retour")
        self.assertIn("Vous meniez de 32\u202f000 souls à 20:00", titre)

    def test_sans_positions(self):
        self.assertIsNone(self.raconter([joueur(1, 0, 300)], trajets=False))


def farm(date, caisses, jungle=640, **k):
    """Une partie au niveau Eternus, sauf pour les caisses."""
    return {**bilan(date, **k), "mesures": {"caisses9": [caisses, 400], "jungle9": [jungle, 400], "souls9": [6950, 6000], "souls20": [19800, 18000]}}


class Objectif(unittest.TestCase):
    """Un seul point, suivi sur 20 parties."""
    def setUp(self):  # un héros sans poids : ses chiffres restent tels quels
        self.avant = [farm(i, 200 + 100 * (i % 3), heros="?") for i in range(1, 41)]
        self.objectif, _ = a.mettre_a_jour(self.avant, None, None)

    def suite(self, plus, combien=20):
        return self.avant + [farm(100 + i, 200 + plus + 100 * (i % 3), heros="?") for i in range(combien)]

    def test_il_faut_dix_parties(self):
        self.assertIsNone(a.nouvel_objectif(self.avant[:9]))
        self.assertIsNotNone(a.nouvel_objectif(self.avant[:10]))

    def test_le_point_le_plus_loin_des_eternus(self):
        self.assertEqual((self.objectif["axe"], self.objectif["depart"], self.objectif["depuis"]), ("caisses9", 300, 40))
        self.assertTrue(300 < self.objectif["cible"] < 400)

    def test_un_tres_bon_joueur_n_a_rien_a_corriger(self):
        self.assertIsNone(a.nouvel_objectif([farm(i, 600 + 50 * (i % 3), heros="?") for i in range(40)]))

    def test_vingt_parties_puis_le_bilan(self):
        self.assertEqual(a.mettre_a_jour(self.suite(200, 19), self.objectif, None), (self.objectif, None))
        self.assertIsNone(a.suivre(self.suite(200, 19), self.objectif)["sens"])  # jamais de verdict avant la fin
        nouveau, dernier = a.mettre_a_jour(self.suite(200), self.objectif, None)
        self.assertEqual((dernier["sens"], dernier["depart"], dernier["moyenne"]), (1, 300, 495))

    def test_sans_changement_il_dit_pareil(self):
        for plus in (0, 15, -15):
            _, dernier = a.mettre_a_jour(self.suite(plus), self.objectif, None)
            self.assertEqual(dernier["sens"], 0)
        self.assertEqual(a.mettre_a_jour(self.suite(-190), self.objectif, None)[1]["sens"], -1)

    def test_le_hasard_ne_passe_pas_pour_un_progres(self):
        """Des parties tirées au sort, sans aucun progrès : « mieux » doit rester rare."""
        hasard, mieux = random.Random(4), 0
        for _ in range(300):
            parties = [farm(i, max(0, hasard.gauss(250, 240)), hasard.gauss(300, 280), heros="?") for i in range(60)]
            o = a.nouvel_objectif(parties[:40])
            mieux += bool(o) and a.suivre(parties, o)["sens"] == 1
        self.assertLess(mieux / 300, .07)

    def test_partie_trop_courte(self):
        """Sans bilan de lane, elle ne compte pas."""
        self.assertEqual(len(a.suivre(self.avant + [bilan(50), farm(51, 300)], self.objectif)["apres"]), 1)

    def test_le_joueur_choisit(self):
        o, _ = a.mettre_a_jour(self.suite(0, 5), self.objectif, None, "souls20")
        self.assertEqual((o["axe"], o["depuis"]), ("souls20", 104))
        self.assertEqual(a.mettre_a_jour(self.suite(0, 5), self.objectif, None, "morts"), (self.objectif, None))

    def test_un_objectif_d_avant_est_remplace(self):
        vieux = {"axe": "caisses9", "cible": 3, "habitude": 2, "depuis": 1, "heros": []}
        self.assertEqual(a.mettre_a_jour(self.avant, vieux, {**vieux, "total": 1, "reussi": False}), (self.objectif, None))

    def test_le_suivi_part_de_la_derniere_partie(self):
        """Le point se choisit sur les ranked, mais les 20 parties se comptent après la dernière jouée, ranked ou non."""
        parties = [{**b, "classee": b["date"] <= 30} for b in self.avant]
        for voulu in (None, "caisses9"):
            o, _ = a.mettre_a_jour(parties, None, None, voulu)
            self.assertEqual((o["depuis"], a.suivre(parties, o)["apres"]), (40, []))

    def test_heros_egal(self):
        with mock.patch.dict(decisions.MEILLEURS, {"poids_des_heros": {"Lent": {"caisses9": .5}}}):
            self.assertEqual(a.a_poids_egal(farm(1, 200, heros="Lent"), "caisses9"), 400)

    def test_tendances(self):
        t = a.tendances(self.suite(200))
        self.assertEqual((t["caisses9"]["sens"], t["jungle9"]["sens"], len(t["caisses9"]["points"])), (1, 0, 20))
        self.assertIsNone(a.tendances(self.avant[:15])["caisses9"]["sens"])
        self.assertEqual(a.tendances(self.avant[:5]), {})


class Boucle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier = Path(tmp.name)
        self.memoire = c.Memoire(":memory:")
        self.addCleanup(self.memoire.base.close)
        config = {"ia": {"modeles": ["m"], "modeles_commentaire": ["m"]}, "heros": ["Paradox"]}
        self.comp = c.Compagnon(config, {"gemini": "k"}, self.memoire, self.dossier)
        self.comp.compte = 101
        self.appels, self.panne = [], None
        for cible in (mock.patch("builtins.print"), mock.patch.object(c, "api", self.api)):
            cible.start()
            self.addCleanup(cible.stop)

    def api(self, chemin, corps=None):
        self.appels.append((chemin, corps))
        if "heroes" in chemin:
            return [{"id": i, "name": n} for i, n in NOMS.items()]
        if "metadata" in chemin:
            if self.panne:
                raise self.panne
            i = int(chemin.split("/")[2])
            return partie([joueur(1, 0, 300, [mort(900)]), joueur(7, 1, 310)], i, i)
        if "match-history" in chemin:
            return [{"match_id": i, "start_time": i} for i in (4, 5, 6)] + [
                {"match_id": 7, "start_time": 7, "game_mode": 4}, {"match_id": 8, "player_match_outcome": 3}, {}]

    def telecharges(self):
        return [x for x, _ in self.appels if "metadata" in x]

    def test_historique_complet_une_seule_fois(self):
        self.assertTrue(self.comp.tour(None, 0, True))
        self.assertFalse(self.comp.tour(None, 0, True))
        self.assertEqual(self.telecharges(), [f"/matches/{i}/metadata" for i in (6, 5, 4)])  # récentes d'abord
        self.assertEqual((self.comp.etat["nombre"], self.comp.etat["objectif"], self.comp.etat["suivi"]), (3, None, None))  # il faut dix parties

    def test_choisir_son_point(self):
        for i in range(1, 13):
            self.memoire.ajouter(101, farm(i, 200 + 100 * (i % 3)))
        self.comp.publier()
        self.assertEqual(self.comp.etat["objectif"]["axe"], "caisses9")
        self.assertFalse(self.comp.suivre("morts"))
        self.assertTrue(self.comp.suivre("souls9"))
        for _ in range(2):  # le choix ne sert qu'une fois, puis il est gardé
            self.comp.publier()
            self.assertEqual((self.comp.etat["objectif"]["axe"], len(self.comp.etat["suivi"]["avant"])), ("souls9", 12))

    def test_pannes_sans_arret(self):
        """Audit : une réponse coupée ou étrange arrêtait tout le compagnon."""
        for panne in (http.client.IncompleteRead(b""), sqlite3.OperationalError("x"), KeyError("players"),
                      urllib.error.HTTPError("u", 404, "r", {}, None)):
            self.panne = panne
            self.comp.echecs.clear()
            self.comp.tour(None, 0, True)
            self.assertIn("en attente", self.comp.message)
        with mock.patch.object(c, "api", return_value=None):
            self.comp.echecs.clear()
            self.comp.tour(None, 0, True)

    def test_numeros_du_cache_relancent_la_recherche(self):
        """Audit : après un échec, ouvrir la partie dans Deadlock ne servait à rien pendant des heures."""
        self.panne = urllib.error.HTTPError("u", 404, "r", {}, None)
        self.comp.essayer(5)
        self.comp.essayer(5)
        self.assertEqual(len(self.telecharges()), 1)
        self.panne, sels = None, {"match_id": 5, "cluster_id": 1, "metadata_salt": 2}
        self.comp.essayer(5, sels)
        self.assertIn(("/matches/salts", [sels]), self.appels)
        self.assertEqual(self.memoire.connues(101), {5})

    def test_cache_steam(self):
        f = self.dossier / "ab" / "x"
        f.parent.mkdir()
        f.write_bytes(b"\0\1http://replay404.valve.net/1422450/158978192_123456.meta.bz2\0")
        attendu = {158978192: {"match_id": 158978192, "cluster_id": 404, "metadata_salt": 123456}}
        self.assertEqual(c.parties_du_cache(self.dossier, 0), attendu)
        os.utime(f, (1, 1))
        self.assertEqual(c.parties_du_cache(self.dossier, time.time() - 60), {})
        self.assertEqual(c.parties_du_cache(None, 0), {})

    def test_bilan_de_la_partie(self):
        self.comp.tour(None, 0, True)
        p = self.comp.etat["parties"][0]
        self.assertTrue(p["recit"]["titre"])
        self.assertNotIn("chronique", p)  # les faits bruts restent dans la base

    def test_toutes_les_parties_se_choisissent(self):
        """La liste donne une ligne par partie ; le détail se demande à part, même depuis un autre fil."""
        self.comp.tour(None, 0, True)
        ligne = self.comp.etat["toutes"][0]
        self.assertEqual([p["id"] for p in self.comp.etat["toutes"]][:10], [p["id"] for p in self.comp.etat["parties"]])
        self.assertNotIn("morts", ligne)
        self.assertIn(ligne["pertinence"]["niveau"], range(4))
        serveur = c.servir(self.comp, 0)
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        racine = f"http://127.0.0.1:{serveur.server_port}/partie/"
        detail = json.load(urllib.request.urlopen(f"{racine}{ligne['id']}.json"))
        self.assertEqual(detail, json.loads(json.dumps(self.comp.etat["parties"][0])))
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(racine + "999.json")

    def test_page(self):
        self.comp.publier()
        ailleurs = mock.patch.object(coach, "DONNEES", self.dossier)
        ailleurs.start()
        self.addCleanup(ailleurs.stop)
        serveur = c.servir(self.comp, 0)
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        racine = f"http://127.0.0.1:{serveur.server_port}"
        self.assertIn(b"<title>Unlock</title>", urllib.request.urlopen(racine).read())
        self.assertEqual(json.load(urllib.request.urlopen(racine + "/etat.json"))["parties"], [])
        notes = coach.DONNEES / "notes"
        (notes / "videos").mkdir(parents=True)
        (notes / "carnet.json").write_text("[1]", encoding="utf-8")
        (notes / "videos" / "-aaaaaaaaaa.json").write_text("[2]", encoding="utf-8")
        self.assertEqual(urllib.request.urlopen(racine + "/carnet.json").read(), b"[1]")
        self.assertEqual(urllib.request.urlopen(racine + "/carnet/-aaaaaaaaaa.json").read(), b"[2]")
        for chemin, entetes in (("/cles.toml", {}), ("/etat.json", {"Host": "site-malveillant.com"}), ("/carnet/zzzzzzzzzzz.json", {}),
                                ("/carnet/../carnet.json", {}), ("/carnet.json", {"Host": "site-malveillant.com"})):
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(urllib.request.Request(racine + chemin, headers=entetes))


REGLE = {"pour": [], "titre": "Groupe-toi", "quoi_faire": "q", "erreur": "e",
         "sources": [{"titre": "V", "video": "abc-_FGHIJ1", "seconde": 12}]}


class Replay(unittest.TestCase):
    def test_le_replay_complete_la_partie(self):
        """La page demande, le téléchargement se fait à part, et la partie complétée est gardée."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch("builtins.print"), mock.patch.object(c.coach, "DONNEES", Path(tmp)):
            comp = c.Compagnon({"heros": []}, {}, None, None)
            bilan = {"id": 5, "date": time.time(), "equipe": 0, "heros": "Violet", "morts": [{"seconde": 600}]}
            comp.bilans = {5: bilan}
            reponses = [{"job_id": "a", "status": "done"}, {"status": "done", "result_urls": ["u"] * 4}]
            with mock.patch.object(c, "api", side_effect=reponses) as api, mock.patch.object(c, "telecharger", return_value=b""), \
                    mock.patch.object(c.replay, "lire", return_value=[{"final": ["Seven", "x"]}]):
                comp.telecharger_replay(bilan, 101)
            self.assertNotIn("101", json.dumps(api.call_args_list[0].args))
            self.assertTrue(comp.replays[5])
            memoire = c.Memoire(Path(tmp) / "coach.db")
            self.assertEqual(memoire.bilans(101)[0]["replay"], [{"final": ["Seven", "x"]}])
            memoire.base.close()
            with mock.patch.object(c, "api", side_effect=OSError):  # effacé, ou service en panne : rien ne casse
                comp.telecharger_replay({**bilan, "id": 6}, 101)
            self.assertFalse(comp.replays[6])
            self.assertIsNone(comp.lire_replay(7))


class AutresHeros(unittest.TestCase):
    def test_leurs_conseils_sans_toucher_aux_heros_de_gemini(self):
        config, _ = coach.lire_config()
        onglets = {o["titre"]: o for o in c.onglets(coach.ICI / "notes" / "regles", config["heros"])}
        for h in c.AUTRES_HEROS:
            self.assertNotIn(h, config["heros"])  # Gemini cherche pour chaque héros de cette liste
            self.assertTrue(onglets[h]["heros"] and onglets[h]["autre"])
            self.assertGreaterEqual(len(onglets[h]["regles"]), 5)  # en dessous, la page dit « en préparation »
        self.assertNotIn("autre", onglets[config["heros"][0]])
        self.assertNotIn("autre", {o["titre"]: o for o in c.onglets(coach.ICI / "notes" / "regles", ["Haze"])}["Haze"])  # choisi dans les Paramètres


class ReglesEnLigne(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier = Path(tmp.name) / "regles"
        self.memoire = c.Memoire(Path(tmp.name) / "coach.db")
        self.addCleanup(self.memoire.base.close)
        config = {"ia": {"modeles": ["m"], "modeles_commentaire": ["m"]}, "heros": ["Paradox"]}
        self.comp = c.Compagnon(config, {}, self.memoire, self.dossier)  # sans clé Gemini
        self.reponses, self.demandes = {}, []
        for cible in (mock.patch("builtins.print"), mock.patch.object(c.urllib.request, "urlopen", self.urlopen)):
            cible.start()
            self.addCleanup(cible.stop)

    def urlopen(self, url, timeout=None):
        nom = url.rsplit("/", 1)[1]
        self.demandes.append(nom)
        r = self.reponses.get(nom, urllib.error.HTTPError(url, 404, "absent", {}, None))
        if isinstance(r, Exception):
            raise r
        return io.BytesIO(r if isinstance(r, bytes) else json.dumps(r).encode())

    def actualiser(self):
        self.comp.prochaines_regles = 0
        self.comp.actualiser_regles()

    def en_place(self):
        return {f.name: json.loads(f.read_text(encoding="utf-8")) for f in self.dossier.glob("*")}

    def test_telechargees_puis_gardees_pendant_une_panne(self):
        self.reponses = {"paradox.json": [{**REGLE, "en_trop": 1}], "general.json": [REGLE]}
        self.comp.actualiser_regles()
        self.comp.actualiser_regles()  # trop tôt : pas de nouvelle demande
        self.assertEqual(self.demandes, ["lane.json", "macro.json", "combat.json", "paradox.json", *(f"{coach.slug(h)}.json" for h in c.AUTRES_HEROS), "general.json", "conseils.json"])
        attendu = {"paradox.json": [{**REGLE, "certitude": "un"}], "general.json": [{**REGLE, "certitude": "un"}]}  # une seule vidéo
        self.assertEqual(self.en_place(), attendu)
        for r in (urllib.error.HTTPError("u", 404, "r", {}, None), urllib.error.URLError("x"),
                  http.client.IncompleteRead(b""), b"[" * 100_000, b"\xff", b"<html>", []):
            self.reponses = {"paradox.json": r}
            self.actualiser()
            self.assertEqual(self.en_place(), attendu)

    def test_nouvel_essai_rapide_sans_reseau(self):
        self.reponses = {"lane.json": urllib.error.URLError("x")}
        self.actualiser()
        self.assertEqual(self.demandes, ["lane.json"])
        self.assertLess(self.comp.prochaines_regles, time.time() + 600)

    def test_phase(self):
        """Un conseil dit quand il sert ; sans phase, celle de son groupe, sinon toute la partie."""
        lire = lambda **k: c.regles_valides(json.dumps([{**REGLE, **k}]).encode())[0].get("phase")
        self.assertEqual((lire(phase=["mid", "late"]), lire(groupe="Lane"), lire(groupe="Survivre")), (["mid", "late"], ["lane"], None))

    def test_forme_stricte(self):
        source = REGLE["sources"][0]
        mauvaises = [[{**REGLE, "pour": ["inconnu"]}], [{**REGLE, "pour": [[]]}], [{**REGLE, "details": 3}], {}, None, [], [1], [REGLE] * 91, [{**REGLE, "titre": ""}], [{**REGLE, "erreur": 3}],
                     [{**REGLE, "quoi_faire": "x" * 3001}], [{**REGLE, "sources": []}], [{**REGLE, "sources": "x"}],
                     [{k: v for k, v in REGLE.items() if k != "erreur"}], [REGLE, {**REGLE, "sources": [1]}], [{**REGLE, "phase": ["debut"]}], [{**REGLE, "phase": "lane"}]]
        mauvaises += [[{**REGLE, "sources": [{**source, **k}]}] for k in (
            {"video": "court"}, {"video": "abcdefghij\n"}, {"video": "a&b=cdefghi"}, {"seconde": "12"},
            {"seconde": 1.5}, {"seconde": True}, {"seconde": -1}, {"titre": None}, {"date": "décembre"})]
        for m in mauvaises:
            with self.assertRaises(ValueError, msg=m):
                c.regles_valides(json.dumps(m).encode())
        with self.assertRaises(ValueError):
            c.regles_valides(json.dumps([REGLE]).encode() + b" " * c.TAILLE_REGLES)


class Carnet(unittest.TestCase):
    """Les notes des vidéos, copiées sur le PC."""
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier, self.en_ligne, self.demandes = Path(tmp.name) / "notes", {}, []
        for cible in (mock.patch("builtins.print"), mock.patch.object(carnet.urllib.request, "urlopen", self.urlopen)):
            cible.start()
            self.addCleanup(cible.stop)
        for i in ("aaaaaaaaaaa", "-bbbbbbbbbb"):
            self.publier(i, "un", "deux")
        self.publier("ccccccccccc")

    def urlopen(self, url, timeout=None):
        nom = url.removeprefix(carnet.EN_LIGNE)
        self.demandes.append(nom)
        r = self.en_ligne.get(nom, urllib.error.HTTPError(url, 404, "absent", {}, None))
        if isinstance(r, Exception):
            raise r
        return io.BytesIO(r if isinstance(r, bytes) else json.dumps(r).encode())

    def publier(self, i, *conseils):
        contenu = {"video": {"id": i, "titre": "T", "statut": "vue", "vu_jusqua": 60, "resumes": [{"debut": 0, "fin": 60, "resume": "r"}]},
                   "fiches": [{"seconde": n, "conseil": x, "theme": "lane", "en_trop": 1} for n, x in enumerate(conseils)]}
        self.en_ligne[f"videos/{i}.json"] = contenu
        liste = {e["id"]: e for e in self.en_ligne.get("carnet.json", [])} | {i: carnet.entree(contenu)}
        self.en_ligne["carnet.json"] = list(liste.values())

    def lire(self, video=None):
        return json.loads(carnet.lire([self.dossier], video))

    def telecharger(self):
        self.demandes = []
        return carnet.telecharger(self.dossier)

    def test_ne_reprend_que_ce_qui_change(self):
        self.assertTrue(self.telecharger())
        self.assertEqual([d for d in self.demandes if not d.startswith("anglais/")], ["carnet.json", "videos/aaaaaaaaaaa.json", "videos/-bbbbbbbbbb.json"])  # rien à lire dans ccc
        self.assertEqual([(e["id"], e["notes"], e["themes"]) for e in self.lire()],
                         [("aaaaaaaaaaa", 2, ["lane"]), ("-bbbbbbbbbb", 2, ["lane"]), ("ccccccccccc", 0, [])])
        d = self.lire("aaaaaaaaaaa")
        self.assertEqual([f["conseil"] for f in d["fiches"]], ["un", "deux"])
        self.assertNotIn("en_trop", d["fiches"][0])
        self.assertEqual(d["video"]["resumes"], [{"debut": 0, "fin": 60, "resume": "r", "deroule": []}])  # ancien fichier, sans déroulé
        self.publier("aaaaaaaaaaa", "un", "trois")  # autant de notes, mais une autre
        self.assertTrue(self.telecharger())
        self.assertEqual([d for d in self.demandes if not d.startswith("anglais/")], ["carnet.json", "videos/aaaaaaaaaaa.json"])

    def test_une_panne_ne_perd_rien(self):
        self.telecharger()
        avant = self.lire()
        for panne in (urllib.error.URLError("x"), http.client.IncompleteRead(b""), b"[" * 100_000, b"\xff", b"<html>", {}, [1], [{"id": "../../../x"}]):
            self.en_ligne["carnet.json"], garde = panne, self.en_ligne["carnet.json"]
            self.assertFalse(self.telecharger())
            self.assertEqual(self.lire(), avant)
            self.en_ligne["carnet.json"] = garde
        self.publier("aaaaaaaaaaa", "neuf")
        self.publier("ddddddddddd", "neuf")
        for panne in (urllib.error.URLError("x"), {"video": 1}, [], b"{", {"video": {"id": "aaaaaaaaaaa"}, "fiches": []}):
            self.en_ligne["videos/aaaaaaaaaaa.json"], garde = panne, self.en_ligne["videos/aaaaaaaaaaa.json"]
            self.assertFalse(self.telecharger())
            self.assertEqual([f["conseil"] for f in self.lire("aaaaaaaaaaa")["fiches"]], ["un", "deux"])
            self.assertEqual(self.lire()[0], avant[0])
            self.en_ligne["videos/aaaaaaaaaaa.json"] = garde
        self.assertTrue(self.telecharger())
        self.assertEqual([e["notes"] for e in self.lire()], [1, 2, 0, 1])

    def test_notes_publiees(self):
        """La liste publiée correspond aux fichiers : sinon les PC refuseraient les notes."""
        notes = coach.ICI / "notes"
        videos = [json.loads(f.read_text(encoding="utf-8")) for f in (notes / "videos").glob("*.json")]
        liste = carnet.liste_valide(carnet.lire([notes]))
        self.assertEqual({e["id"]: e["empreinte"] for e in liste}, {v["video"]["id"]: carnet.entree(v)["empreinte"] for v in videos})
        for v in videos:
            self.assertEqual(len(carnet.video_valide(v)["fiches"]), len(v["fiches"]))


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        for cible in (mock.patch.object(coach, "DONNEES", self.racine / "neuf"), mock.patch("builtins.print")):
            cible.start()
            self.addCleanup(cible.stop)

    def ancien(self, nom, fiches, cle=None, fichier="cles.toml"):
        d = self.racine / nom
        (d / "donnees" / "regles").mkdir(parents=True)
        (d / "donnees" / "regles" / "paradox.md").write_text(nom, encoding="utf-8")
        base = coach.ouvrir_base(d / "donnees" / "coach.db")
        base.executemany("INSERT INTO fiches(video) VALUES(?)", [("v",)] * fiches)
        base.commit()
        base.close()
        if cle is not None:
            (d / fichier).write_bytes(f'gemini = " {cle} "  # clé\n'.encode("cp1252"))
        return d

    def test_recupere_cle_et_fiches(self):
        dossiers = [self.ancien("a", 36, "CLE", "cles.toml.txt"), self.ancien("b", 0, ""), self.racine / "absent"]
        coach.recuperer_ancienne_version(dossiers)
        self.assertEqual(coach.lire_cles(coach.DONNEES), {"gemini": "CLE"})
        base = sqlite3.connect(coach.DONNEES / "coach.db")
        self.addCleanup(base.close)
        self.assertEqual(base.execute("SELECT count(*) FROM fiches").fetchone()[0], 36)
        self.assertEqual((coach.DONNEES / "regles" / "paradox.md").read_text(encoding="utf-8"), "a")

    def test_n_ecrase_pas_une_installation(self):
        coach.enregistrer_cles({"gemini": "ACTUELLE"})
        coach.ouvrir_base(coach.DONNEES / "coach.db").close()
        coach.recuperer_ancienne_version([self.ancien("a", 36, "VIEILLE")])
        self.assertEqual(coach.lire_cles(coach.DONNEES), {"gemini": "ACTUELLE"})

    def test_garde_les_choix_de_l_ancien_config(self):
        programme, fichier = self.racine / "programme", self.racine / "neuf" / "reglages.json"
        programme.mkdir()
        (programme / "config.toml").write_text('heros = ["Haze"]\n[compagnon]\ncompte = 0\n[direct]\npopup = false\nduree = 20\ncote = "gauche"\n', "utf-8")
        with mock.patch.object(installation, "PROGRAMME", programme), mock.patch.object(reglages, "FICHIER", fichier):
            installation.garder_les_choix()
            attendu = {"heros": ["Haze"], "popup": False, "duree": 20, "cote": "gauche"}
            self.assertEqual(reglages.lire(fichier), attendu)
            (programme / "config.toml").write_text('heros = ["Lash"]\n', "utf-8")
            installation.garder_les_choix()  # la mise à jour suivante ne change plus rien
            self.assertEqual(reglages.lire(fichier), attendu)

    def test_premiere_installation_sans_heros_impose(self):
        fichier = self.racine / "neuf" / "reglages.json"
        with mock.patch.object(installation, "PROGRAMME", self.racine / "absent"), mock.patch.object(reglages, "FICHIER", fichier):
            installation.garder_les_choix()
        self.assertEqual((fichier.exists(), reglages.lire(fichier)), (True, {}))


class Reglages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier = Path(tmp.name)
        self.fichier = self.dossier / "reglages.json"
        self.config = {"heros": ["Paradox", "Violet"], "ia": {}, "direct": {"popup": True, "cote": "droite"}}
        self.comp = c.Compagnon(self.config, {}, None, self.dossier, self.fichier)

    def test_seuls_les_choix_connus_passent(self):
        for brut in (None, [], {"popup": "non", "cote": "haut", "duree": 900, "heros": [], "compte": -1, "x": 1}, {"heros": "Haze"}, {"heros": [3]}):
            self.assertEqual(reglages.valides(brut), {})
        self.assertEqual(reglages.valides({"heros": ["A", "A", "B", "C", "D"]}), {"heros": ["A", "B", "C"]})

    def test_un_choix_s_applique_et_reste(self):
        self.comp.changer({"popup": False})
        self.comp.changer({"heros": ["Haze"]})
        self.assertFalse(self.comp.direct.reglages["popup"])  # le direct lit le même dictionnaire
        self.assertEqual(self.config["heros"], ["Haze"])
        self.assertEqual(reglages.lire(self.fichier), {"popup": False, "heros": ["Haze"]})

    def test_les_heros_les_plus_joues_sans_choix(self):
        self.comp.noms = {1: "Haze", 2: "Lash", 3: "Seven"}
        passe = [{"match_id": 100 + i, "hero_id": h} for i, h in enumerate([3] * 9 + [1, 2, 1, 3, 2, 1] * 5)]  # Seven : seulement dans les plus anciennes
        ids = [m["match_id"] for m in passe]
        self.comp.choisir_heros(passe, ids[:4])
        self.assertEqual(self.config["heros"], ["Paradox", "Violet"])  # trop tôt
        self.comp.choisir_heros(passe, ids)
        self.assertEqual(self.config["heros"], ["Haze", "Lash"])
        self.comp.changer({"heros": ["Violet"]})
        self.comp.choisir_heros(passe, ids)
        self.assertEqual(self.config["heros"], ["Violet"])

    def test_options_de_lancement(self):
        vdf = '"x" { "apps" { "570" { "LaunchOptions" "-novid" } "1422450" { "cloud" { "a" "{" } "LaunchOptions" "-high -condebug" } "730" { "LaunchOptions" "-x" } } }'
        self.assertEqual(reglages.options_de_lancement(vdf), "-high -condebug")
        self.assertIsNone(reglages.options_de_lancement(vdf.replace('"LaunchOptions" "-high -condebug"', "")))
        self.assertIsNone(reglages.options_de_lancement(""))

    def test_tout_est_pret(self):
        def etats(compte=5):
            return [l["etat"] for l in reglages.controles(self.dossier, compte, 3)]
        self.assertEqual([l["etat"] for l in reglages.controles(None, None, 0)], ["faire"])
        self.assertEqual(etats(None), ["ok", "faire", "faire"])
        jeu, compte = self.dossier / "steamapps/common/Deadlock/game/citadel", self.dossier / "userdata/5/config"
        (jeu / "cfg").mkdir(parents=True)
        compte.mkdir(parents=True)
        self.assertEqual(etats(), ["ok", "ok", "ok", "faire", "voir"])
        (compte / "localconfig.vdf").write_text('"1422450" { "LaunchOptions" "-condebug" }', "utf-8")
        self.assertEqual(etats()[3], "faire")  # l'option est écrite, mais le jeu n'a pas été relancé
        (jeu / "console.log").write_text("")
        for plein, attendu in (("1", "faire"), ("0", "ok")):
            (jeu / "cfg/video.txt").write_text(f'"VideoConfig" {{ "setting.fullscreen" "{plein}" }}', "utf-8")
            self.assertEqual(etats(), ["ok", "ok", "ok", "ok", attendu])

    def test_seule_la_page_peut_appuyer(self):
        serveur = c.servir(self.comp, 0)
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        racine = f"http://127.0.0.1:{serveur.server_port}"

        def appuyer(demande, **entetes):
            entetes = {"Origin": racine, "Content-Type": "application/json", **entetes}
            return json.load(urllib.request.urlopen(urllib.request.Request(racine + "/action", json.dumps(demande).encode(), entetes)))
        self.assertEqual(appuyer({"action": "regler", "choix": {"cote": "gauche"}}), {"ok": True})
        self.assertEqual(self.config["direct"]["cote"], "gauche")
        with mock.patch.object(self.comp, "arreter") as arreter:
            for demande, entetes in (({"action": "arreter"}, {"Origin": "https://site-malveillant.com"}), ({"action": "arreter"}, {"Origin": "null"}),
                                     ({"action": "arreter"}, {"Content-Type": "text/plain"}), ({"action": "inconnue"}, {}), ([1], {}),
                                     ({"action": "arreter"}, {"Host": "site-malveillant.com", "Origin": "http://site-malveillant.com"})):
                with self.assertRaises(urllib.error.HTTPError, msg=(demande, entetes)):
                    appuyer(demande, **entetes)
            arreter.assert_not_called()
            appuyer({"action": "arreter"})
            time.sleep(.2)
            arreter.assert_called_once()


class Images3D(unittest.TestCase):
    """Les trois lanes en 3D : un fichier manquant laisserait un trou dans tous les schémas de lane."""

    def test_box_routes(self):
        js = (coach.ICI / "interface/routes.js").read_text("utf-8")
        titres = {r["titre"] for r in json.loads((coach.ICI / "notes/regles/lane.json").read_text("utf-8"))}
        lies = re.findall(r'"([^"]+)"', re.search(r"liens-route\"\}?, \.\.\.\[(.*?)\]\.filter", js)[1])
        self.assertEqual(3, len(lies))
        self.assertLessEqual(set(lies), titres)  # un conseil renommé disparaîtrait de la page sans rien dire
        for cle in (f"{e}-{l}" for e in ("hk", "ar") for l in ("jaune", "bleue", "verte")):  # chaque lane a sa vidéo, son passage et ses bats
            for forme in (f'"{cle}": [[', f'ou: "{cle}"', f'  ["{cle}", '):
                self.assertIn(forme, js)

    def test_adversaires_et_camps(self):
        js = (coach.ICI / "interface/adversaires.js").read_text("utf-8")
        noms = re.findall(r'^  \{nom: "([^"]+)"', js, re.M)
        self.assertEqual(44, len(noms))
        duels = {n: v.split(",") for n, v in re.findall(r'^  "([^"]+)": \[([-\d,nul]+)\],$', js, re.M)}
        self.assertEqual(noms, list(duels))  # même ordre : la page lit une colonne par sa place
        self.assertEqual({len(noms)}, {len(v) for v in duels.values()})
        icones = json.loads(re.search(r"ICONES_OBJETS = (\{.*?\});", js)[1])
        cites = {o for l in re.findall(r"(?:mesures|habitude|lane): (\[\[.*?\]\])", js) for o, _ in json.loads(l)}
        self.assertEqual(cites, set(icones))
        lieux = json.loads(re.search(r"LIEUX_CAMPS = (\[.*?\]);", js)[1])
        for cle in (f"{e}-{l}" for e in ("hk", "ar") for l in ("jaune", "bleue", "verte")):
            moments = json.loads(re.search(f'"{cle}": (.*),\n', js)[1])
            self.assertEqual(4, len(moments))
            for _, *places in moments:
                self.assertTrue(places)
                self.assertTrue(all(k < len(lieux) and 0 < part <= 100 for k, part in places))

    def test_les_images_existent_et_ont_la_taille_annoncee(self):
        import struct
        dossier = coach.ICI / "interface"; js = (dossier / "schemas.js").read_text("utf-8")
        large, haut = map(int, re.search(r"haut: \.25 \* (\d+) / (\d+)", js).groups()[::-1])
        voulues = {f"lane-{n}.webp" for n in ("verte", "bleue", "jaune")} | set(re.findall(r'\["([\w-]+\.webp)", 0', js))
        for nom in voulues:
            brut = (dossier / nom).read_bytes()
            self.assertEqual(brut[8:12], b"WEBP", nom)
            self.assertLess(len(brut), 600_000, nom)
            if nom != "lane-pont.webp" and brut[12:16] == b"VP8 ":
                l, h = (v & 0x3FFF for v in struct.unpack("<HH", brut[26:30]))
                self.assertAlmostEqual(h / l, haut / large, places=2, msg=nom)

    def test_les_deux_gardiens_sont_la(self):
        dossier = coach.ICI / "interface"
        for camp in ("allie", "ennemi"):
            brut = (dossier / f"gardien-{camp}.webp").read_bytes()
            self.assertEqual(brut[12:16], b"VP8X"); self.assertLess(len(brut), 40_000)
            l, h = (int.from_bytes(brut[i:i + 3], "little") + 1 for i in (24, 27))
            large, haut = (int(re.search(rf"GARDIEN = .*?{x}: (\d+)", (dossier / "schemas.js").read_text("utf-8"))[1]) for x in ("large", "haut"))
            self.assertAlmostEqual(l / h, large / haut, places=2)

    def test_les_figurines_ont_leurs_poses(self):
        dossier = coach.ICI / "interface"; js = (dossier / "schemas.js").read_text("utf-8")
        poses = re.findall(r'"(\w+)"', re.search(r"const POSES = \[(.+?)\]", js)[1])
        self.assertEqual(poses, re.findall(r"^ '(\w+)':dict", (coach.ICI / "lanes3d" / "figurines.py").read_text("utf-8"), re.M))
        for camp in ("toi", "allie", "ennemi"):
            brut = (dossier / f"figurines-{camp}.webp").read_bytes()
            self.assertEqual(brut[12:16], b"VP8X"); self.assertLess(len(brut), 200_000)
            l, h = (int.from_bytes(brut[i:i + 3], "little") + 1 for i in (24, 27))
            self.assertEqual(l * len(poses), h * 8)


class Apparence(unittest.TestCase):
    """La police et les couleurs au choix : un fichier ou un style manquant rendrait un choix sans effet."""

    def test_chaque_choix_a_son_style_et_chaque_police_son_fichier(self):
        dossier = coach.ICI / "interface"; js, css = ((dossier / f"apparence.{x}").read_text("utf-8") for x in ("js", "css"))
        for quoi, voulus in (("police", ["detective", "theatre", "origine"]), ("couleurs", ["theatre", "minuit", "detective", "origine"])):
            ligne = next(l for l in js.splitlines() if l.strip().startswith(f"{quoi}: {{titre"))
            self.assertEqual(re.findall(r'\["(\w+)", "', ligne), voulus)
            for v in voulus[:-1]:  # « origine » est le style de page.css
                self.assertIn(f"[data-{quoi}={v}]{{--", css)
        for f in re.findall(r"url\(([^)]+)\)", css + (dossier / "page.css").read_text("utf-8")):
            self.assertEqual((dossier / f).read_bytes()[:4], b"wOF2", f)


class Modeles(unittest.TestCase):
    def test_le_fichier_autonome_reste_lisible_par_windows(self):
        brut = (coach.ICI / "modeles-3d.bat").read_bytes()
        self.assertFalse(brut.startswith(b"\xef\xbb\xbf")); self.assertEqual(brut.count(b"\n"), brut.count(b"\r\n"))
        lot, suite = brut.split(b"\r\n#SUITE#\r\n")
        lot.decode("ascii")
        for heros in (b"hero_artist", b"hero_chrono"): self.assertIn(heros, suite)


if __name__ == "__main__":
    unittest.main()
