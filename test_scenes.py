"""Les scènes mal jugées un jour, signalées par un joueur : chaque version doit les juger comme il faut.

Une scène de plus ? Une fonction qui la reconstruit avec des valeurs inventées (le dépôt est public : jamais une vraie partie), et une ligne dans SCENES."""
import unittest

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


SCENES = ((poursuivi_apres_un_combat, ["Resté avec peu de vie"]), (perdu_a_deux_contre_quatre, []), (rattrape_en_pleine_forme_chez_soi, []))


class Choix(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
