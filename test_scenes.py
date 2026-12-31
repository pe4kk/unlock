"""Les scènes mal jugées un jour, signalées par un joueur : chaque version doit les juger comme il faut.

Une scène de plus ? Une fonction qui la reconstruit avec des valeurs inventées (le dépôt est public : jamais une vraie partie), et une ligne dans SCENES."""
import unittest

import analyse
import decisions
import recit
import relecture
from test_decisions import fil

M = decisions.METRE  # les places sont en mètres vers leur base : 0 au milieu, négatif de ton côté


def scene(places, vies, morts, souls=None):
    """places et vies : {joueur: seconde -> valeur}. Joueur 0 : toi ; 1 à 5 : tes alliés ; 6 à 11 : les ennemis."""
    f = fil(morts={k: [(t, duree, (0, ou * M), tueur)] for k, (t, duree, ou, tueur) in morts.items()}, souls=souls)
    for t in range(f.duree + 1):
        for k, ou in places.items():
            f.lieux[k][t] = (0, ou(t) * M)
        for k, vie in vies.items():
            f.vies[k][t] = vie(t)
    return f


def reproches(f):
    return [recit.raconter_choix(m)["titre"] for m in decisions.trouver(f)[0] if not m["bien"]]


def poursuivi_apres_un_combat():
    """28/12/2026 : à moitié de vie après un duel, tu recules ; un ennemi en pleine forme arrive de sa base et te suit 25 secondes."""
    entre = lambda a, b, x: max(a, min(b, x))
    return scene({0: lambda t: 15 - 1.6 * entre(0, 25, t - 975), 6: lambda t: 45 - 1.4 * entre(0, 25, t - 975) + 15 * entre(0, 12, 975 - t)},
                 {0: lambda t: entre(5, 51, 51 - 2 * (t - 975)) if t >= 975 else 51}, {0: (1000, 30, -25, 6)})


def perdu_a_deux_contre_quatre():
    """28/12/2026 : à moins nombreux, mais avec un allié. Les meilleurs le font autant."""
    return scene({0: lambda t: 30, 1: lambda t: 32, **{k: lambda t: 40 for k in range(6, 10)}}, {}, {0: (1000, 30, 30, 6)})


def rattrape_en_pleine_forme_chez_soi():
    """28/12/2026 : tu recules de ton côté avec toute ta vie, et l'ennemi, plus riche, te rattrape."""
    f = poursuivi_apres_un_combat()
    return scene({0: lambda t: f.lieux[0][t][1] / M - 60, 6: lambda t: f.lieux[6][t][1] / M - 60}, {}, {0: (1000, 30, -85, 6)}, souls={6: 25})


def a_peine_seul_chez_eux():
    """31/12/2026 : ton allié part au moment où ils arrivent. Seul depuis cinq secondes : les Eternus meurent ainsi autant que les autres."""
    return scene({0: lambda t: 40, 1: lambda t: 45 if t < 985 else 200, **{k: lambda t: 50 for k in range(6, 9)}}, {}, {0: (1000, 30, 40, 6)})


def seul_longtemps_chez_eux():
    """31/12/2026 : la même mort, mais aucun allié à moins de 90 m depuis plus de dix secondes. Deux fois plus rare chez les Eternus."""
    return scene({0: lambda t: 40, **{k: lambda t: 50 for k in range(6, 9)}}, {}, {0: (1000, 30, 40, 6)})


def seulement_plus_riches(eux=14):
    """31/12/2026 : à deux contre deux, ils sont 40 % plus riches. À tous les niveaux, un combat pareil ne se gagne qu'une fois sur cinq."""
    return scene({0: lambda t: 0, 1: lambda t: 3, 6: lambda t: 5, 7: lambda t: 5}, {}, {0: (1000, 30, 0, 6)}, souls={k: eux for k in range(6, 12)})


def a_peine_plus_riches():
    """31/12/2026 : le même combat, contre des ennemis 20 % plus riches. Trop peu pour en faire un reproche."""
    return seulement_plus_riches(12)


def plus_riches_et_blesses():
    """31/12/2026 : le même combat avec peu de vie. Là, le reproche est la vie."""
    f = seulement_plus_riches()
    return scene({k: (lambda t, k=k: f.lieux[k][t][1] / M) for k in (0, 1, 6, 7)}, {0: lambda t: 75, 1: lambda t: 75}, {0: (1000, 30, 0, 6)}, souls={k: 14 for k in range(6, 12)})


def walker_sans_wave():
    """31/12/2026 : deux ennemis morts à 15:40 et 15:43, un Walker à 130 m, et aucune wave ne pouvait y arriver avant leur retour. Le joueur : « je veux bien push, mais je ne sais pas si c'était possible »."""
    f = scene({0: lambda t: 0, 1: lambda t: 3, 6: lambda t: 5, 7: lambda t: 5}, {}, {6: (940, 40, 5, 0), 7: (943, 45, 5, 1)})
    x = next(m for m in decisions.trouver(f)[0] if m["genre"] == "avance_perdue")
    m = {**x, "vu": None, "scene": {"retours": decisions.retours(f, x["t"])[:2]}, "plan": {"cibles": [o[:3] + [o[4]] for o in x["occasions"]], "film": {"t": 0, "joueurs": []}}}
    return {"occasions": [[x["t"], x["occasions"]]], "moments": [m], "morts": [], "fautes": {"structure": 1}, "chronique": None}


SCENES = ((poursuivi_apres_un_combat, ["Resté avec peu de vie"]), (perdu_a_deux_contre_quatre, []), (rattrape_en_pleine_forme_chez_soi, []),
          (a_peine_seul_chez_eux, []), (seul_longtemps_chez_eux, ["Combat mal engagé"]), (seulement_plus_riches, ["Combat mal engagé"]), (a_peine_plus_riches, []), (plus_riches_et_blesses, ["Combat mal engagé"]))


class Choix(unittest.TestCase):
    def test_la_vie_passe_avant_la_richesse(self):
        x = next(m for m in decisions.trouver(plus_riches_et_blesses())[0] if not m["bien"])
        self.assertEqual((x["raisons"], recit.sujet_du_choix(x)), (["vies", "souls"], "vies"))

    def test_un_walker_ne_se_reproche_que_si_une_wave_pouvait_y_etre(self):
        b = walker_sans_wave()
        t = str(b["occasions"][0][0])
        dit = recit.raconter_choix(b["moments"][0])  # sans replay : on ne sait pas, et on le dit
        self.assertIn("La place de ta wave n'est pas connue.", dit["texte"])
        self.assertTrue(dit["conseil"].startswith("Si une wave pouvait arriver"))
        self.assertEqual(relecture.avec_les_waves({**b, "waves": {"arrivees": {t: None}, "films": {}}})["moments"], [])
        o = b["occasions"][0][1][0]
        venue = relecture.avec_les_waves({**b, "waves": {"arrivees": {t: [o[2], o[4], 960]}, "films": {}}})["moments"][0]
        self.assertIn("une de vos waves y arrive à 16:00", recit.raconter_choix(venue)["texte"])

    def test_chaque_scene_est_bien_jugee(self):
        for faire, attendu in SCENES:
            with self.subTest(faire.__doc__):
                self.assertEqual(reproches(faire()), attendu)


class Morts(unittest.TestCase):
    def dit(self, verdict, seconde=1200, **faits):
        mort = {"seconde": seconde, "tueur": "Haze", "carte": None, "autour": [], "verdict": {"genre": verdict},
                "faits": {"seconde": seconde, "allies": 0, "ennemis": 3, "chez_eux": False, "duree": 200, "verdict": verdict, **faits}}
        regles = [{"nom": "combat", "titre": "Combat", "heros": False, "regles": [{"titre": "Pars au premier signe", "pour": [], "quand": [{"allies": [0, 0]}]}]}]
        b = {"id": 1, "date": 1, "comptee": False, "heros": "Paradox", "victoire": False, "mesures": {}, "chronique": {"duree": 2000}, "morts": [mort]}
        raconter, recit.raconter = recit.raconter, lambda *_: None
        try:
            m = relecture.relire(b, regles, {})["morts"][0]
        finally:
            recit.raconter = raconter
        return [p["titre"] for p in m["points"]], m["conseil"] and m["conseil"]["titre"]

    def test_une_mort_echangee(self):
        """28/12/2026 : rester à 13 % de vie pour finir un Shrine a payé. « Recule plus tôt » dirait le contraire."""
        self.assertEqual(self.dit("echangee", vie=13), ([], None))
        self.assertEqual(self.dit("ensemble", vie=13), (["Déjà à 13 % de vie"], "Pars au premier signe"))

    def test_la_base_tombe(self):
        """28/12/2026 : défendre seul sa base, 13 secondes avant la fin."""
        self.assertEqual(self.dit("ensemble", 1987, vie=20), ([], None))



class DernieresSecondes(unittest.TestCase):
    """28/12/2026 : les joueurs parlent surtout du sort qui les a tués."""
    def partie(self, vie_avant=100):
        points = {0: [(0, 0)] * 401, 1: [(500, 0)] * 401, 2: [(9000, 0)] * 401}
        vies = [100 if t < 200 else vie_avant if t < 290 else 40 for t in range(401)]

        class Trajets:
            trajets = {0: {"health": vies}}
            _indice = staticmethod(lambda joueur, t: t)
            position = staticmethod(lambda joueur, t: points[joueur][t])
        joueurs = [{"player_slot": k, "team": int(k > 0), "hero_id": 10 + k, "stats": [{"time_stamp_s": 0, "max_health": 1000}]} for k in range(3)]
        mort = {"game_time_s": 300, "death_duration_s": 60, "killer_player_slot": 1}
        joueurs[0]["death_details"] = [mort]
        # la liste d'un sort commence au premier relevé où il touche : celle de « crochet » n'a qu'une valeur, pour le dernier relevé
        source = lambda i, degats: {"source_details_index": i, "damage_to_players": [{"target_player_slot": 0, "damage": degats}]}
        info = {"players": joueurs, "damage_matrix": {"sample_time_s": [180, 360], "source_details": {"stat_type": [0, 0], "source_name": ["crochet", "bombe"]},
                "damage_dealers": [{"dealer_player_slot": 1, "damage_sources": [source(0, [450]), source(1, [900, 1100])]}]}}
        return analyse.pire_coup(info, joueurs[0], Trajets, mort)

    def test_le_sort_qui_a_fait_le_plus_mal(self):
        self.assertEqual(self.partie(), [11, "crochet", 450, 45])

    def test_rien_si_ce_n_est_pas_sur(self):
        self.assertIsNone(self.partie(vie_avant=70))  # touché près de lui plus tôt dans la même tranche : on ne sait pas quand

    def test_arrivee(self):
        def dit(chemin, ennemis):
            joueurs = [{"player_slot": k, "team": int(k > 0)} for k in range(4)]

            class Trajets:
                position = staticmethod(lambda k, t: ((chemin if k == 0 else ennemis)(t) * 39.37, 0))
            return analyse.arrivee(joueurs[0], joueurs, Trajets, 1000)
        self.assertEqual(dit(lambda t: 0, lambda t: 10 + 10 * (1000 - t))[:3], [0, 3, "eux"])
        self.assertEqual(dit(lambda t: 90 - 10 * (1000 - t), lambda t: 100)[:3], [0, 3, "toi"])
        self.assertIsNone(dit(lambda t: 0, lambda t: 20))
        self.assertIn("au moins 750 dégâts", recit.constats({"coup": ["Haze", "x", 788, 40]}, {"x": ["Smoke Bomb", ""]}))  # vers le bas : « au moins » doit rester vrai
        self.assertIn("Ce sont eux", recit.constats({"arrivee": [0, 3, "eux", 0, 0]}, {}))


if __name__ == "__main__":
    unittest.main()
