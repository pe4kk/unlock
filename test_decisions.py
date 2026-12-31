import json
import re
import unittest
import unittest.mock
from pathlib import Path

import analyse
import decisions
import recit
import relecture

A, B = (0, -9000), (0, 9000)  # les deux bases


def fil(lieux=None, morts=None, activites=None, duree=1500, prises=(), vies=None, souls=None):
    """Une partie inventée : tout le monde est à sa base, sauf ce qu'on précise. Places 0 à 5 : ton équipe ; 6 à 11 : la leur."""
    n = duree + 1
    gens = [{"equipe": int(k > 5), "releves": [540, 900, 1500], "morts": (morts or {}).get(k, [])} for k in range(12)]
    return decisions.Fil(gens, 0, duree, {0: A, 1: B}, [[(lieux or {}).get(k, B if k > 5 else A)] * n for k in range(12)],
                         [[(vies or {}).get(k, 100)] * n for k in range(12)], [(activites or {}).get(k, [0] * n) for k in range(12)], [[0] * n for _ in range(12)],
                         prises, lambda k, t, champ: (souls or {}).get(k, 10) * t if champ == "net_worth" else 0)


class Chances(unittest.TestCase):
    def test_partie_egale(self):
        self.assertAlmostEqual(decisions.chance(fil(), 1000), .5)

    def test_avance_et_vivants(self):
        self.assertGreater(decisions.chance(fil(souls={k: 13 for k in range(6)}), 1000), .6)
        absent = fil(morts={6: [(990, 30, B, None)], 7: [(990, 30, B, None)]})
        self.assertGreater(decisions.chance(absent, 1000), .5)

    def test_cote(self):
        a_deux = {0: (0, 0), 1: (100, 0), 6: (200, 0)}
        c = decisions.cote(fil(a_deux), 1000, [(0, 0), (200, 0)], (0, 0))
        self.assertEqual((c["nous"], c["eux"]), (2, 1))
        self.assertGreater(c["p"], .6)
        blesses = decisions.cote(fil(a_deux, vies={0: 20, 1: 20}), 1000, [(0, 0), (200, 0)], (0, 0))
        self.assertLess(blesses["p"], c["p"])
        self.assertLess(blesses["raisons"]["vies"], 0)


class Moments(unittest.TestCase):
    ici, eux = (0, 0), {k: (200, 0) for k in range(6, 10)}
    la_bas, en_face = (0, 1500), {k: (200, 1500) for k in range(6, 10)}  # de leur côté de la carte

    def test_seul_contre_quatre(self):
        m = decisions.moments(fil({0: self.la_bas, **self.en_face}, morts={0: [(1000, 30, self.la_bas, 6)]}))
        self.assertEqual([(x["genre"], x["t"], x["nous"], x["eux"]) for x in m], [("mauvais_combat", 990, 1, 4)])
        self.assertIn("nombre", m[0]["raisons"])
        self.assertIn("1 contre 4", recit.raconter_choix(m[0])["texte"])

    def test_combat_a_60_metres(self):
        """31/12/2026 : deux alliés meurent à 60 m, et avec toi c'était jouable. Y aller ne rapporte rien de plus, en moyenne : pas un reproche."""
        la = (60 * decisions.METRE, 0)
        lieux = {0: la, 1: self.ici, 2: self.ici, 6: (50, 0), 7: (50, 0)}
        m = decisions.moments(fil(lieux, morts={1: [(1000, 30, self.ici, 6)], 2: [(1005, 30, self.ici, 7)]}))
        self.assertEqual([x for x in m if not x["bien"]], [])

    def test_combat_gagne_converti_ou_non(self):
        lieux = {0: self.ici, 1: self.ici, 6: (50, 0), 7: (50, 0)}
        morts = {6: [(1000, 30, self.ici, 0)], 7: [(1004, 30, self.ici, 1)]}
        genres = lambda **k: {x["genre"] for x in decisions.moments(fil(lieux, morts, **k))}
        self.assertIn("avance_perdue", genres())
        self.assertIn("avance_prise", genres(prises=[(1050, 0, "Walker", 7)]))

    def test_rien_de_pris_faute_de_temps(self):
        """Si le deuxième ennemi mort revient avant qu'on puisse frapper une structure, n'avoir rien pris n'est pas une faute."""
        lieux = {0: self.ici, 1: self.ici, 6: (50, 0), 7: (50, 0)}
        morts = lambda duree: {6: [(1000, duree, self.ici, 0)], 7: [(1004, duree, self.ici, 1)]}
        f = fil(lieux, morts(60))
        self.assertEqual(decisions.retours(f, 1004), [56, 60])
        metres = decisions.a_prendre(f, 1004)[0][0]
        juste = round(metres / 8 + 10)
        for duree, attendu in ((juste + 3, True), (juste - 3, False)):
            self.assertEqual("avance_perdue" in {x["genre"] for x in decisions.trouver(fil(lieux, morts(duree)))[0]}, attendu)

    def test_moins_nombreux_se_garde_pour_le_rappel(self):
        """Perdu à 2 contre 4 avec un allié : pas une faute, mais compté à part."""
        lieux = {0: self.la_bas, 1: self.la_bas, **self.en_face}
        trouves, risques = decisions.trouver(fil(lieux, morts={0: [(1000, 30, self.la_bas, 6)]}))
        self.assertEqual(([m["genre"] for m in trouves if not m["bien"]], risques), ([], [[1000, 2, 4]]))

    def chasse(self, arrivee, vie, allie=None):
        """Un ennemi plein de vie vient de sa base, tu recules vers la tienne, il te suit et te tue à 1000. arrivee : ta place quand il te rejoint."""
        f = fil({**({1: allie} if allie else {})}, morts={0: [(1000, 30, (0, arrivee - 1200), 6)]}, vies={0: vie}, souls={6: 25})
        for t in range(1501):
            f.lieux[0][t] = (0, arrivee - 60 * max(0, min(20, t - 980)))
            f.lieux[6][t] = (0, max(arrivee - 1000, arrivee + 400 + 300 * (980 - t)) if t < 980 else arrivee + 400 - 60 * (min(t, 1000) - 980))
        return [m for m in decisions.trouver(f)[0] if not m["bien"]]

    def test_poursuivi_n_est_pas_mal_engage(self):
        """Il vient, tu recules : l'erreur, s'il y en a une, est d'avant."""
        blesse, = self.chasse(0, 50)
        self.assertEqual((blesse["genre"], blesse["cause"], blesse["vie"], recit.sujet_du_choix(blesse)), ("poursuite", "blesse", 50, "vies"))
        self.assertLess(blesse["t"], 985)
        self.assertIn("il te reste 50 % de ta vie", recit.raconter_choix(blesse)["texte"])
        seul, = self.chasse(3000, 100)
        self.assertEqual((seul["genre"], seul["cause"], recit.sujet_du_choix(seul)), ("poursuite", "seul", "seul"))
        self.assertEqual(self.chasse(-2000, 100), [])  # de ton côté, en pleine forme : rien à te reprocher

    def test_carte_du_moment(self):
        """La carte montre exactement ce que dit le texte : 1 contre 4, ta mort, et ton trajet."""
        m = decisions.moments(fil({0: self.la_bas, **self.en_face}, morts={0: [(1000, 30, self.la_bas, 6)]}))[0]
        self.assertNotIn("vu", m)
        p = m["plan"]
        self.assertEqual([sum(q[5] and (q[1] == "ennemi") == eux for q in p["pions"]) for eux in (False, True)], [1, 4])
        self.assertEqual([q[1] for q in p["pions"] if q[6]], ["toi"])
        c = recit.carte_du_choix(m, True, None)
        self.assertEqual(c["zones"][0][4], "1 contre 4")
        self.assertTrue(all(c["vue"][2] / 2 <= v <= 1 - c["vue"][2] / 2 for v in c["vue"][:2]))

    def test_film(self):
        """Cinq signes par image, une image toutes les deux secondes, et des tirets pendant ta mort."""
        film = decisions.filmer(fil({0: self.ici}, morts={0: [(1000, 30, self.ici, 6)]}), 990, 1010)
        moi = film["joueurs"][0][2]
        self.assertEqual((len(film["joueurs"]), len(moi)), (12, 11 * 5))
        self.assertEqual((moi[:5], moi[-5:]), ("i0i0z", "-----"))
        self.assertEqual(film["morts"][0][:2], [1000, 0])
        monte = recit.monter(film, [.5, .5, .3])  # les deux bases sont hors du cadre
        self.assertEqual([j[1] for j in monte["joueurs"]], ["toi"])
        self.assertEqual(monte["morts"][0][1], 0)

    def test_trajet(self):
        f = fil()
        f.lieux[0] = [(20 * decisions.METRE * t / 3, 0) for t in range(1501)]
        self.assertEqual(len(decisions.chemin(f, 100, 109)), 4)
        self.assertEqual(decisions.chemin(fil(), 100, 109), [])

    def test_a_moins_nombreux(self):
        """Un risque que les meilleurs prennent autant : perdu, ce n'est pas une faute. Sauf seul chez eux, ou avec des vies trop basses."""
        def raisons(lieux, **k):
            morts = {0: [(1000, 30, lieux[0], 6)]}
            return [x["raisons"][0] for x in decisions.moments(fil(lieux, morts, **k)) if x["genre"] == "mauvais_combat"]
        self.assertEqual(raisons({0: self.la_bas, **self.en_face}), ["nombre"])
        self.assertEqual(raisons({0: self.la_bas, 1: self.la_bas, **self.en_face}), [])
        self.assertEqual(raisons({0: self.ici, **self.eux}), [])
        self.assertEqual(raisons({0: self.ici, 1: self.ici, 6: (200, 0), 7: (200, 0)}, vies={0: 15, 1: 15}), ["vies"])

    def test_chaque_genre_se_raconte(self):
        commun = dict(cote=30, nous=2, eux=3, vies=(50, 90), tues=1, perdus=2, raisons=["vies"], metres=60, avec=50, prises=["Walker"], suite="base",
                      secondes=20, manque=2, duree=40, plus=2)
        for g in ("mauvais_combat", "combat_gache", "combat_arrache", "combat_rejoint", "combat_evite", "avance_prise", "avance_perdue",
                  "seul_a_moins", "carte_ouverte"):
            r = recit.raconter_choix({"genre": g, **commun})
            self.assertTrue(r["titre"] and r["texte"], g)

    def test_un_pourcentage_est_toujours_explique(self):
        m = decisions.moments(fil({0: self.la_bas, **self.en_face}, morts={0: [(1000, 30, self.la_bas, 6)]}))[0]
        self.assertEqual(m["heure"], 1000)  # l'heure montrée est celle de la mort
        self.assertIn("% de chances de le gagner : vous étiez moins nombreux", recit.raconter_choix(m)["texte"])

    def test_plus_de_morts_que_de_joueurs_au_depart(self):
        m = {"genre": "mauvais_combat", "cote": 26, "nous": 2, "eux": 1, "vies": (80, 90), "perdus": 4, "tues": 0, "raisons": ["souls", "vies"]}
        t = recit.raconter_choix(m)["texte"]
        self.assertIn("À 2 contre 1 au début, puis 4 contre 1.", t)
        self.assertIn("ils étaient plus riches et vos vies étaient plus basses (80 % contre 90 %)", t)

    def test_ceux_qui_arrivent_ensuite_sont_comptes(self):
        """Dix secondes avant, 1 contre 1. Deux alliés et un ennemi rejoignent le combat : le texte le dit."""
        f = fil({0: self.ici, 6: (50, 0)}, morts={0: [(1000, 30, self.ici, 6)], 7: [(1008, 30, (100, 0), 1)]})
        for t in range(1501):
            f.lieux[1][t] = f.lieux[2][t] = self.ici if t >= 1004 else A
        total = decisions.presents(f, 990, 1008, self.ici, f.chutes)
        self.assertEqual(total, [3, 2])
        x = {"genre": "mauvais_combat", "cote": 26, "nous": 1, "eux": 1, "total": total, "vies": (80, 90), "perdus": 1, "tues": 1, "raisons": ["souls"]}
        self.assertIn("À 1 contre 1 au début, puis 3 contre 2.", recit.raconter_choix(x)["texte"])

    def test_un_petit_ecart_de_vie_n_explique_rien(self):
        def raisons(vie):
            return next(m["raisons"] for m in decisions.trouver(fil({0: self.la_bas, 1: self.la_bas, **self.en_face}, {0: [(1000, 30, self.la_bas, 6)]}, vies={0: vie, 1: vie}))[0] if "raisons" in m)
        self.assertIn("vies", raisons(30))
        lieux = {0: self.ici, 1: self.ici, 6: (200, 0), 7: (200, 0)}
        for m in decisions.trouver(fil(lieux, {0: [(1000, 30, self.ici, 6)]}, vies={0: 90, 1: 90}))[0]:
            self.assertNotIn("vies", m.get("raisons", ()))


class ConsigneTenue(unittest.TestCase):
    """À la partie suivante : la consigne a-t-elle été suivie, chaque fois qu'elle pouvait l'être ?"""
    def situations(self, sujet, trouves=(), changer=lambda f: None, **quoi):
        f = fil(**quoi)
        changer(f)
        return decisions.situations(f, list(trouves))[sujet]

    def test_rien_ne_s_est_presente(self):
        self.assertEqual(decisions.situations(fil(), []), {"vies": [], "seul": [], "structure": []})
        self.assertIsNone(decisions.situations(None, []))

    def test_la_vie_basse(self):
        ailleurs = (0, 0)
        def bas(jusqua, combat):
            def changer(f):
                for t in range(700, jusqua):
                    f.vies[0][t] = 30
                if combat:
                    for t in range(730, 800):
                        f.lieux[6][t], f.activites[0][t] = ailleurs, decisions.COMBAT
            return changer
        lieux = {0: ailleurs}
        self.assertEqual(self.situations("vies", changer=bas(740, False), lieux=lieux), [[700, True]])
        self.assertEqual(self.situations("vies", changer=bas(800, True), lieux=lieux), [[700, False]])
        self.assertEqual(self.situations("vies", changer=lambda f: (bas(800, True)(f), [f.lieux[6].__setitem__(t, ailleurs) for t in range(705, 800)], [f.activites[0].__setitem__(t, 1) for t in range(705, 800)]), lieux=lieux), [])  # rattrapé tout de suite : pas de choix

    def test_seul_chez_eux(self):
        def aller(secondes):
            return lambda f: [f.lieux[0].__setitem__(t, (B[0] * .6, B[1] * .6)) for t in range(700, 700 + secondes)]
        for secondes, attendu in ((3, []), (8, [[700, True]]), (15, []), (40, [[700, False]])):  # entre 10 et 20 s, on ne tranche pas
            self.assertEqual(self.situations("seul", changer=aller(secondes)), attendu, secondes)

    def test_un_choix_rate_compte_une_seule_fois(self):
        rate = {"genre": "seul_a_moins", "bien": False, "t": 730}
        aller = lambda f: [f.lieux[0].__setitem__(t, (B[0] * .6, B[1] * .6)) for t in range(700, 740)]
        self.assertEqual(self.situations("seul", [rate], aller), [[730, False]])

    def partie(self, n, **quoi):
        return {"id": n, "date": n, "comptee": True, "morts": [], "tenir": {"vies": [[700, True], [900, False]], "seul": [], "structure": []}} | quoi

    def test_seulement_ce_qui_se_verifie(self):
        def avant(sujet, variante):
            return lambda b: {"id": b["id"], "heros": "Violet", "mesures": {}, "choix": [{"genre": "poursuite", "bien": False, "note": 2, "variante": variante}],
                              "essentiel": {"choix": 0, "consignes": [{"sujet": sujet, "de": "choix", "phrase": "…", "choix": 0}]}}
        a, b = self.partie(1), self.partie(2)
        t = relecture.tenue(b, [a, b], avant("vies", "traine"))
        self.assertEqual((t["avant"]["id"], t["faits"]), (1, {"vies": [[700, True], [900, False]]}))
        self.assertIsNone(relecture.tenue(b, [a, b], avant("vies", "allie_bas")))  # la vie d'un allié
        self.assertIsNone(relecture.tenue(b, [a, b], avant("souls", None)))
        self.assertIsNone(relecture.tenue(b, [a, b], avant("seul", "repars")))  # jamais seul chez eux : rien à dire
        self.assertIsNone(relecture.tenue(a, [a, b], avant("vies", "traine")))  # la première partie
        self.assertIsNone(relecture.tenue(b, [a | {"comptee": False}, b], avant("vies", "traine")))
        mort = {"seconde": 1200, "verdict": {"genre": "evitable"}}
        self.assertEqual(relecture.tenue(b | {"morts": [mort]}, [a, b], avant("seul", "repars"))["faits"], {"seul": [[1200, False]]})


class UnSeulVerdict(unittest.TestCase):
    def accorder(self, genre, verdict, **mort):
        morts = [{"seconde": 1000, "erreurs": ["inferiorite"], "verdict": {"genre": verdict}, **mort}]
        choix = [{"genre": genre, "heure": 1000, "fin": 1004}]
        analyse.accorder(morts, choix)
        return morts[0], choix[0]

    def test_mauvais_choix_et_mort_echangee(self):
        m, c = self.accorder("mauvais_combat", "echangee")
        self.assertEqual((m["verdict"]["genre"], m["verdict"]["rapporte"], m["choix"], c["mort"]), ("evitable", True, 0, 0))

    def test_bon_choix(self):
        self.assertEqual(self.accorder("combat_gache", "evitable")[0]["verdict"]["genre"], "ensemble")
        self.assertEqual(self.accorder("combat_arrache", "evitable")[0]["verdict"]["genre"], "echangee")

    def test_debut_de_lane(self):
        morts = [{"seconde": 300, "erreurs": [], "verdict": None}]
        analyse.accorder(morts, [{"genre": "mauvais_combat", "heure": 300, "fin": 300}])
        self.assertNotIn("choix", morts[0])


class Farm(unittest.TestCase):
    def test_suites(self):
        self.assertEqual(decisions.suites([1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1], 2), [(0, 5)])

    def test_jungle_apres_une_wave(self):
        actes = [0] * 1501
        actes[100:110] = [decisions.SBIRES] * 10
        actes[115:130] = [decisions.JUNGLE] * 15
        l = decisions.farmer(fil({0: (3000, 0)}, activites={0: actes}))[0]
        self.assertEqual((l["apres"]["jungle"], l["trous"]), (1, [6, 1]))
        self.assertAlmostEqual(l["camps"], .12, places=2)
        self.assertEqual(l["souls"], round(10 * 540 / (520 / 60)))


class DansLeNavigateur(unittest.TestCase):
    def test_modules(self):
        """atelier.js charge ces fichiers dans le téléphone : ils ne peuvent importer qu'eux-mêmes et la bibliothèque standard."""
        ici = Path(__file__).parent
        modules = json.loads(re.search(r"MODULES = (\[.*?\])", (ici / "telephone/atelier.js").read_text("utf-8"))[1])
        noms = {m[:-3] for m in modules if m.endswith(".py")}
        for m in noms:
            for nom in re.findall(r"^ *(?:import|from) (\w+)", (ici / f"{m}.py").read_text("utf-8"), re.M):
                self.assertIn(nom, noms | {"bisect", "collections", "functools", "json", "math", "pathlib", "re", "statistics"}, m)


class Page(unittest.TestCase):
    tranche = {"souls": 900, "sbires": 400, "jungle": 100, "caisses": 50, "camps": .3, "waves": .5, "camps_eux": .1,
               "apres": {"jungle": 1, "lane": 0, "structure": 0, "combat": 2, "base": 0, "rien": 1}, "trous": [40, 2]}

    def test_moyenne(self):
        """Trois parties au moins, et chaque champ à la place annoncée par meilleurs.json."""
        self.assertEqual(recit.farm_moyen([{"farm": [self.tranche]}] * 2), [None] * 4)
        m = recit.farm_moyen([{"farm": [self.tranche]}] * 3)
        l = dict(zip(decisions.MEILLEURS["farm"]["champs"], m[0]))
        self.assertEqual((l["souls"], l["camps"], l["trou"], l["apres_jungle"], l["apres_combat"], m[1]), (900, .3, 20, 25, 50, None))

    def test_sans_parties(self):
        """La page publique : les repères, et rien de personne."""
        self.assertEqual(relecture.farm()["toi"], {"tous": [None] * 4, "nombre": 0, "heros": {}})

    def test_partie_racontee(self):
        creux = recit.raconter_farm({"heros": "Violet", "farm": [self.tranche | {"souls": 300}]})
        self.assertIn("Le creux : avant 9 min, 300 souls", " ".join(creux["mots"]))
        self.assertTrue(all(len(l) == len(decisions.MEILLEURS["farm"]["champs"]) for l in decisions.MEILLEURS["farm"]["tous"]))

    def test_le_reproche_dit_la_scene(self):
        """Ce que les données montrent se dit ; ce qu'elles ne montrent pas ne s'invente pas."""
        combat = {"genre": "mauvais_combat", "bien": False, "nous": 1, "eux": 2, "cote": 20, "vies": [50, 90], "tues": 0, "perdus": 1, "t": 990, "heure": 1000, "fin": 1000}
        scene = {"eux": ["Haze", "Seven"], "vie": 30, "allies": [], "premier": True}
        plan = {"allie": ["Lash", 177]}
        def dire(raison, **autres):
            return recit.raconter_choix({**combat, "raisons": [raison], "scene": {**scene, **autres}, "plan": plan})
        self.assertIn("Haze et Seven. L'allié le plus proche, Lash, était à 177 m", dire("nombre")["texte"])
        self.assertIn("30 % de ta vie", dire("vies")["texte"])
        self.assertIn(f"Ils avaient environ {recit.rond(14000)} souls chacun, contre {recit.rond(10000)} chez vous.", recit.raconter_choix({**combat, "raisons": ["souls"], "scene": scene, "plan": plan, "souls": (10000, 14000)})["texte"])
        for n, dit in ((14, "depuis 14 s."), (60, "depuis plus d'une minute.")):
            self.assertIn(f"Tu étais seul chez eux {dit}", recit.raconter_choix({**combat, "raisons": ["nombre"], "scene": scene, "plan": plan, "seul_depuis": n})["texte"])
        self.assertNotIn("precis", dire("vies", vie=80))
        self.assertNotIn("precis", recit.raconter_choix({**combat, "raisons": ["vies"]}))
        for v in re.findall(r'"variante": "(\w+)"', (Path(__file__).parent / "recit.py").read_text("utf-8")):
            self.assertIn(v, recit.VARIANTES)

    def test_la_partie_par_phases(self):
        """Un compliment demande d'être dans les deux premiers et nettement devant ; une phase sans rien reste vide."""
        rien = {k: [6, 10, 10] for k in analyse.DANS_UNE_PHASE}
        b = {"phases": [[0, 540, rien], [540, 1200, {**rien, "structures": [1, 3300, 800], "souls": [2, 11000, 10000], "denies": [1, 2, 0.4]}], [1200, 2000, {**rien, "souls": [12, 5000, 10000]}]]}
        choix = [{"bien": False, "heure": 700, "note": 2, "titre": "Combat mal engagé", "texte": "À 1 contre 2. Suite.", "precis": "Autour de toi : Haze."}]
        lane, mid, late = recit.raconter_phases(b, choix, [])
        self.assertEqual((lane["bien"], lane["moins"]), ([], []))
        self.assertEqual([f["texte"][:42] for f in mid["bien"]], ["N° 1 des 12 joueurs en dégâts aux structur"])
        self.assertEqual([(f["texte"], f["choix"]) for f in mid["moins"]], [("Combat mal engagé. Autour de toi : Haze.", 0)])
        self.assertEqual((late["bien"], len(late["moins"])), ([], 1))
        self.assertEqual(recit.raconter_phases({}, [], []), [])

    def test_un_rappel_de_temps_en_temps(self):
        """Deux combats au moins dans la partie, et jamais deux rappels à moins de cinq parties. Une partie d'avant la version 23 n'en a pas."""
        parties = [{"id": n, "date": n, "comptee": True, "risques": [[600, 2, 3], [900, 1, 4]]} for n in range(1, 12)]
        self.assertEqual([b["id"] for b in parties if relecture.rappel(b, parties)], [1, 6, 11])
        self.assertEqual(relecture.rappel(parties[0], parties), [2, 900, 1, 4])
        self.assertIsNone(relecture.rappel({"id": 20, "date": 20, "comptee": True, "risques": [[600, 2, 3]]}, parties))
        self.assertIsNone(relecture.rappel({"id": 1, "date": 1, "comptee": True}, []))

    def rate(self, genre, note, **faits):
        return {"bien": False, "genre": genre, "note": note, "conseil": "Recule.", **faits}

    def test_l_essentiel(self):
        """La consigne qui a le plus pesé, avec sa scène et sa mort."""
        choix = [{"bien": True, "note": 9, "conseil": ""}, self.rate("carte_ouverte", 2), self.rate("seul_a_moins", 5, mort=1)]
        morts = [{"verdict": {"genre": "evitable"}, "points": []}, {"verdict": {"genre": "evitable"}, "points": []}]
        e = relecture.essentiel(choix, morts, None)
        self.assertEqual((e["choix"], e["mort"], [c["sujet"] for c in e["consignes"]]), (2, 1, ["seul", "structure"]))

    def test_une_habitude_passe_devant(self):
        """À peine moins grave, mais vue dans quatre parties sur dix : c'est elle qu'il faut corriger. Un combat bien choisi vient en dernier."""
        wave = {"wave": ["walker", 90, 1000]}
        choix = [self.rate("combat_gache", 9), self.rate("seul_a_moins", 3), self.rate("avance_perdue", 1, **wave), self.rate("carte_ouverte", 1, **wave)]
        l = relecture.consignes(choix, [], None, ({"structure": 4, "seul": 1}, 10, {}))
        self.assertEqual([(c["sujet"], c["parties"]) for c in l], [("structure", [4, 10]), ("seul", [1, 10]), ("execution", None)])
        sans = relecture.consignes([{k: v for k, v in c.items() if k != "wave"} for c in choix], [], None, ({"structure": 4, "seul": 1}, 10, {}))
        self.assertEqual(sans[0]["sujet"], "seul")  # wave inconnue : le reproche passe derrière

    def test_un_sujet_refuse_ne_revient_pas_autrement(self):
        h = {"lignes": [{"nom": "À travailler", "mesure": m, "texte": "…"} for m in ("isolee", "jungle9")]}
        l = relecture.consignes([self.rate("seul_a_moins", 2)], [], h)
        self.assertEqual([(c["sujet"], bool(c["phrase"])) for c in l], [("seul", True), ("mesure-jungle9", False)])

    def test_ce_qui_te_separe_des_meilleurs_passe_devant(self):
        """Une faute que les meilleurs font aussi souvent que toi pèse moins qu'une faute qu'ils ne font presque jamais."""
        choix = [self.rate("avance_perdue", 3, wave=["walker", 60, 900]), self.rate("seul_a_moins", 2)]
        l = relecture.consignes(choix, [], None, ({"structure": 5, "seul": 5}, 10, {"structure": 7.2, "seul": 1.4}))
        self.assertEqual([(c["sujet"], c["parties"]) for c in l], [("seul", [5, 10, 1]), ("structure", [5, 10, 7])])

    def test_les_meilleurs_a_duree_egale(self):
        courte, longue = (sum(decisions.des_meilleurs(60 * m).values()) for m in (20, 40))
        self.assertGreater(longue, 2 * courte)
        self.assertEqual(sum(decisions.des_meilleurs(300).values()), 0)
        self.assertLessEqual(set(decisions.MEILLEURS["fautes"]), set(recit.CONSIGNES))

    def test_habitudes(self):
        """Une partie compte une fois par sujet ; ni les suivantes, ni celles qui ne comptent pas, ni au-delà de dix."""
        def partie(n, *genres, comptee=True):
            return {"id": n, "date": n, "comptee": comptee, "moments": [{"bien": False, "genre": g} for g in genres]}
        toutes = [partie(n, "avance_perdue", "carte_ouverte") for n in range(1, 15)] + [partie(15, "poursuite", comptee=False), partie(17, "poursuite")]
        fois, n, _ = relecture.habitudes(partie(16, "seul_a_moins"), toutes)
        self.assertEqual((dict(fois), n), ({"structure": 9, "seul": 1}, 10))

    def test_chaque_faute_a_sa_consigne(self):
        source = (Path(__file__).parent / "decisions.py").read_text("utf-8")
        for genre in re.findall(r'garder\("(\w+)", False', source):
            for raison in (*recit.MANQUE, None) if genre == "mauvais_combat" else (None,):
                sujet = recit.sujet_du_choix({"bien": False, "genre": genre, "raisons": [raison] if raison else []})
                self.assertIn(sujet, recit.CONSIGNES, (genre, raison))

    def test_une_seule_carte_par_scene(self):
        h = {"lignes": [{"nom": "Le tournant", "carte": {"t": 1000}}, {"nom": "À travailler", "carte": {"t": 2000}}]}
        relecture.sans_double(h, [{"heure": 1012, "carte": {"t": 1002}}])
        self.assertEqual((h["lignes"][0].get("choix"), "carte" in h["lignes"][0], "carte" in h["lignes"][1]), (0, False, True))

    def test_farm_selon_la_lane(self):
        """Une lane largement gagnée se compare aux meilleurs qui l'ont gagnée autant. Trop peu de parties : l'état voisin, puis le repère général."""
        egale, large = [90, [1000, 150, 120, 200]], [60, [1100, 200, 120, 250]]
        farm = {**decisions.MEILLEURS["farm"], "lane": {"champs": ["souls", "jungle", "caisses", "kills"], "heros": {"Violet": {"egale": [*egale, None, None], "gagnee": [*large, None, None]}}}}
        tranche = {**self.tranche, "souls": 1700, "jungle": 210, "caisses": 100, "kills": 800}
        with unittest.mock.patch.dict(decisions.MEILLEURS, {"farm": farm}):
            lu = lambda duo, heros="Violet": recit.raconter_farm({"heros": heros, "farm": [self.tranche, tranche], "duo9": duo})
            self.assertEqual((lu([5000, 5000])["lane"], lu([5000, 5000])["lignes"][1]["souls"]), (["egale", 90], [1700, 1000]))
            self.assertEqual((lu([7000, 5000])["lane"], lu([7000, 5000])["lignes"][1]["kills"]), (["gagnee", 60], [800, 250]))
            self.assertIsNone(lu([3000, 5000])["lane"])
            self.assertIsNone(lu([5000, 5000], "Haze")["lane"])
            self.assertIn("La plus grosse part vient des kills : 550 de plus par minute.", " ".join(lu([7000, 5000])["mots"]))

    def test_les_memes_reperes_partout(self):
        """Le résumé et « Ton farm » citent la même source."""
        qui, r = recit.repere_de_lane("Violet")
        champs = decisions.MEILLEURS["farm"]["champs"]
        self.assertEqual(qui, recit.raconter_farm({"heros": "Violet", "farm": [self.tranche]})["qui"])
        self.assertAlmostEqual(r["jungle9"], recit.meilleurs_avec("Violet")[1][0][champs.index("jungle")] * 520 / 60, delta=5)


if __name__ == "__main__":
    unittest.main()
