import json
import re
import unittest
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

    def test_seul_contre_quatre(self):
        m = decisions.moments(fil({0: self.ici, **self.eux}, morts={0: [(1000, 30, self.ici, 6)]}))
        self.assertEqual([(x["genre"], x["t"], x["nous"], x["eux"]) for x in m], [("mauvais_combat", 990, 1, 4)])
        self.assertIn("nombre", m[0]["raisons"])
        self.assertIn("1 contre 4", recit.raconter_choix(m[0])["texte"])

    def test_combat_a_60_metres(self):
        """Deux alliés meurent à 60 m : avec toi, c'était jouable."""
        la = (60 * decisions.METRE, 0)
        lieux = {0: la, 1: self.ici, 2: self.ici, 6: (50, 0), 7: (50, 0)}
        m = decisions.moments(fil(lieux, morts={1: [(1000, 30, self.ici, 6)], 2: [(1005, 30, self.ici, 7)]}))
        self.assertIn("combat_sans_toi", [x["genre"] for x in m])
        x = next(x for x in m if x["genre"] == "combat_sans_toi")
        self.assertEqual(x["metres"], 60)
        self.assertGreater(x["avec"], x["cote"])

    def test_combat_gagne_converti_ou_non(self):
        lieux = {0: self.ici, 1: self.ici, 6: (50, 0), 7: (50, 0)}
        morts = {6: [(1000, 30, self.ici, 0)], 7: [(1004, 30, self.ici, 1)]}
        genres = lambda **k: {x["genre"] for x in decisions.moments(fil(lieux, morts, **k))}
        self.assertIn("avance_perdue", genres())
        self.assertIn("avance_prise", genres(prises=[(1050, 0, "Walker", 7)]))

    def test_carte_du_moment(self):
        """La carte montre exactement ce que dit le texte : 1 contre 4, ta mort, et ton trajet."""
        m = decisions.moments(fil({0: self.ici, **self.eux}, morts={0: [(1000, 30, self.ici, 6)]}))[0]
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

    def test_mort_au_retour(self):
        m = decisions.moments(fil(morts={0: [(1000, 30, A, 6), (1060, 30, A, 6)]}))
        self.assertEqual([x["secondes"] for x in m if x["genre"] == "retour_trop_vite"], [30])

    def test_chaque_genre_se_raconte(self):
        commun = dict(cote=30, nous=2, eux=3, vies=(50, 90), tues=1, perdus=2, raisons=["vies"], metres=60, avec=50, prises=["Walker"], suite="base",
                      secondes=20, manque=2, duree=40, plus=2)
        for g in ("mauvais_combat", "combat_gache", "combat_arrache", "combat_sans_toi", "combat_rejoint", "combat_evite", "avance_prise", "avance_perdue",
                  "retour_trop_vite", "seul_a_moins", "carte_ouverte"):
            r = recit.raconter_choix({"genre": g, **commun})
            self.assertTrue(r["titre"] and r["texte"], g)

    def test_un_pourcentage_est_toujours_explique(self):
        m = decisions.moments(fil({0: self.ici, **self.eux}, morts={0: [(1000, 30, self.ici, 6)]}))[0]
        self.assertEqual(m["heure"], 1000)  # l'heure montrée est celle de la mort
        self.assertIn("% de chances de le gagner : vous étiez moins nombreux", recit.raconter_choix(m)["texte"])

    def test_plus_de_morts_que_de_joueurs_au_depart(self):
        m = {"genre": "mauvais_combat", "cote": 26, "nous": 2, "eux": 1, "vies": (80, 90), "perdus": 4, "tues": 0, "raisons": ["souls", "vies"]}
        t = recit.raconter_choix(m)["texte"]
        self.assertIn("À 2 contre 1 au début, puis d'autres sont arrivés", t)
        self.assertIn("ils étaient plus riches et vos vies étaient plus basses (80 % contre 90 %)", t)

    def test_mourir_vite_dans_un_echange_n_est_pas_une_faute(self):
        f = fil(morts={0: [(1000, 30, A, 6), (1060, 30, A, 6)]})
        self.assertNotIn("retour_trop_vite", [x["genre"] for x in decisions.moments(f, excusees=[1060])])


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
                self.assertIn(nom, noms | {"bisect", "collections", "json", "math", "pathlib", "re", "statistics"}, m)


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

    def test_l_essentiel(self):
        """Le choix qui a le plus pesé, la mort qui va avec, et une seule chose à faire."""
        choix = [{"bien": True, "note": 9, "conseil": ""}, {"bien": False, "note": 2, "conseil": "Attends."}, {"bien": False, "note": 5, "conseil": "Recule.", "mort": 1}]
        morts = [{"verdict": {"genre": "evitable"}, "points": []}, {"verdict": {"genre": "evitable"}, "points": []}]
        e = relecture.essentiel(choix, morts, None)
        self.assertEqual((e["choix"], e["mort"], e["phrase"]), (2, 1, "Recule."))

    def test_une_seule_carte_par_scene(self):
        h = {"lignes": [{"nom": "Le tournant", "carte": {"t": 1000}}, {"nom": "À travailler", "carte": {"t": 2000}}]}
        relecture.sans_double(h, [{"heure": 1012, "carte": {"t": 1002}}])
        self.assertEqual((h["lignes"][0].get("choix"), "carte" in h["lignes"][0], "carte" in h["lignes"][1]), (0, False, True))

    def test_les_memes_reperes_partout(self):
        """Le résumé et « Ton farm » citent la même source."""
        qui, r = recit.repere_de_lane("Violet")
        champs = decisions.MEILLEURS["farm"]["champs"]
        self.assertEqual(qui, recit.raconter_farm({"heros": "Violet", "farm": [self.tranche]})["qui"])
        self.assertAlmostEqual(r["jungle9"], recit.meilleurs_avec("Violet")[1][0][champs.index("jungle")] * 520 / 60, delta=5)


if __name__ == "__main__":
    unittest.main()
