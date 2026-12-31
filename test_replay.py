"""Lire un replay : la demande envoyée, la réponse décompressée, et ce qu'on en dit. Valeurs inventées."""
import base64
import json
import unittest

import langue
import recit
import relecture
import replay

COMPRESSE = (
    'D77#BVE+gW4*-_aEEAv^+PP?b{p+f_lf7xvP89a9OfCQ;03`so%jz={tM8hjk_oM>x@{0;T#}pmILHtvC=!4}0Z}*{3W`8sA*W#(5C8{&Aai?KmmAWK=e?wnRl2gwjAwo{4$b@2``1^c'
    'hN*0K+qfe-cCD>mL>eo~)E{Gz`BYRNc8;mIJQ<hxiZm@FM?2+SZYCMl3stkDR>S1@idoI-RXh!r+_Z8I{Y>MIVKqj08|PyBT*qj)fPknW1_Yr&+LE*wAVgpgQ&i>w5<nm*449%2i~xf%'
    '0)zmknSct4q6`X*<p@aNZoV)ML)=Ez3@G9%0;N>$kvgpGa(?p^0UOs<&RO#wq|e5*iY@(<*MjJe*<P77_r(R5Bp6hguG9j15sAf7TDc#DTs<!Di@qI;|6Mz<WSIHo?r-j3B4Gm#^M$Qy'
    'MEZy(XECydgxfH869kzlJ91E`c+1})d%zogAmTR;tnLU#BH%=mMW|hl6OE50R60&U`&PYg5U(He_$Km%b&+F2qtvCf3?Wdih5?_jW>ch90cD21+Xi?VRdJ>|RY4Xkd{ge`a(n-fg$<Ki'
    'x)oC@OSQ5B$AKQVCcJ>yYsnok@y(grN3%NWH%8ZJx&9zUmV&ACMVAH')


def texte():
    x, l = 1, []
    for _ in range(400):
        x = x * 48271 % 2147483647
        l.append(["tick", "damage", "victim", "minimap", str(x % 9999)][x % 5])
    return " ".join(l).encode()


def brut(lignes):
    """Une réponse du service, en zstd sans compression."""
    b = "\n".join(map(json.dumps, lignes)).encode()
    return b"\x28\xb5\x2f\xfd\x00\x58" + (len(b) << 3 | 1).to_bytes(3, "little") + b


class Zstd(unittest.TestCase):
    def test_decompresser(self):
        self.assertEqual(replay.decompresser(base64.b85decode(COMPRESSE)), texte())
        self.assertEqual(replay.decompresser(brut([{"a": 1}])), b'{"a": 1}')
        with self.assertRaises(ValueError):
            replay.decompresser(b"<html>")

    def test_numero(self):
        self.assertEqual(replay.numero("citadel_ability_static_charge"), 1074714947)
        self.assertEqual(replay.numero("ability_power_surge"), 539192269)


class Replay(unittest.TestCase):
    CLASSES = {"ability_power_surge": ["Power Surge", ""], "citadel_weapon_haze_set": ["Censure", ""], "citadel_ability_melee_warden": ["Melee", ""]}
    NOMS = {1: "Violet", 2: "Seven", 3: "Haze", 4: "Warden", 5: "Kelvin", 6: "Wraith", 7: "Ivy"}

    def setUp(self):
        self.bilan = {"id": 1, "date": 1000, "heros": "Violet", "equipe": 0, "compte": 987654321,
                      "morts": [{"seconde": 600, "arrivee": [0, 3, "eux", 0, 0, ["Seven", "Haze"], 5]}, {"seconde": 900, "arrivee": None}]}

    def lire(self, tues, coups, montres):
        joueurs = [{"p": 0x4000 + 70 + h, "h": h, "t": 2 if h == 1 else 3} for h in self.NOMS]
        carte = {"tick": 590 * 64 + 63, "m_nentindex": [2 * (70 + h) for h in self.NOMS] + [1], "m_bvisibleonmap": [h in montres for h in self.NOMS] + [True]}
        return replay.lire(self.bilan, [brut(joueurs), brut(tues), brut(coups), brut([carte])], self.NOMS, self.CLASSES)

    def test_a_lire(self):
        self.assertTrue(replay.a_lire(self.bilan, 1000 + 86400))
        self.assertFalse(replay.a_lire(self.bilan, 1000 + 31 * 86400))
        self.assertFalse(replay.a_lire(self.bilan | {"replay": [{}]}, 1000 + 86400))

    def test_waves(self):
        """Un Walker prenable à 100 m : ta wave y arrive-t-elle avant leur retour ? Deux sbires à vous, de la bonne lane, à moins de 30 m."""
        x, y = .5, .3
        cible = [x, y, "walker", 1, 100, 610, 620]
        bilan = {"id": 1, "date": 1000, "equipe": 0, "heros": "Violet", "morts": [], "pauses": [[100, 40]], "occasions": [[600, [cible]]],
                 "moments": [{"t": 600, "genre": "avance_perdue", "bien": False, "occasions": [cible], "plan": {"cibles": [], "film": {"t": 598, "joueurs": [["Violet", "toi", "i0i0z" * 3]]}}}],
                 "fautes": {"structure": 1}, "chronique": {"combats": [{"fin": 600, "occasions": [cible]}]}}
        self.assertTrue(replay.a_lire(bilan, 2000))
        self.assertFalse(replay.a_lire({**bilan, "occasions": [], "chronique": None}, 2000))
        demande = replay.demande(bilan)["queries"]
        self.assertIn(f"{(610 + 40) * 64}", demande[4])
        self.assertEqual(len(replay.demande({**bilan, "occasions": [], "chronique": None, "moments": []})["queries"]), 4)
        def sbire(s, camp, lane, metres):
            u, v = (x * 2 - 1) * 10752 + metres * 39.37, (1 - y * 2) * 10752
            cx, cy = (int((w + 32768) // 512) for w in (u, v))
            return {"tick": (s + 40) * 64, "t": camp + 2, "l": lane, "cx": cx, "cy": cy, "x": u + 32768 - 512 * cx, "y": v + 32768 - 512 * cy}
        self.assertIn("ImportantAbilityUsedEvent", demande[5])
        lire = lambda *l: replay.completer(bilan, [brut([]), brut([]), brut([]), brut([]), brut(list(l)), brut([])], self.NOMS, self.CLASSES)["waves"]
        deux = [sbire(614, 0, 4, 10), sbire(614, 0, 4, 20)]
        self.assertEqual(lire(*deux)["arrivees"], {"600": ["walker", 100, 614]})
        for ratees in ([sbire(614, 0, 4, 10)], [sbire(614, 1, 4, 10), sbire(614, 1, 4, 20)], [sbire(614, 0, 1, 10), sbire(614, 0, 1, 20)], [sbire(614, 0, 4, 60), sbire(614, 0, 4, 70)]):
            self.assertEqual(lire(*ratees)["arrivees"], {"600": None})
        self.assertEqual(lire()["arrivees"], {})  # rien de relevé : on ne sait pas
        self.assertEqual([len(i) for i in lire(sbire(600, 0, 4, 10), sbire(600, 1, 4, 90))["films"]["600"]], [0, 10, 0])

        venue = relecture.avec_les_waves({**bilan, "waves": lire(*deux)})
        self.assertEqual((venue["moments"][0]["wave"], venue["fautes"], venue["moments"][0]["plan"]["cibles"]), (["walker", 100, 614], {"structure": 1}, [[x, y, "walker", 100]]))
        sans = relecture.avec_les_waves({**bilan, "morts": [{"choix": 0}, {"choix": None}], "waves": lire(sbire(614, 1, 4, 10))})
        self.assertEqual((sans["moments"], sans["fautes"], sans["morts"], sans["chronique"]["combats"][0]["occasions"]), ([], {}, [{"choix": None}, {"choix": None}], []))
        self.assertEqual(relecture.avec_les_waves(sans), sans)
        self.assertIs(relecture.avec_les_waves(bilan), bilan)

    def test_sorts(self):
        """Les sorts des scènes seulement, calés sur ta mort que le replay date une seconde plus tard, même quand il n'y a pas de wave à lire."""
        film = {"t": 590, "joueurs": [["Violet", "toi", "i0i0z" * 6], ["Seven", "ennemi", "i0i0z" * 6], ["Haze", "ennemi", "i0i0z" * 6]]}
        bilan = {**self.bilan, "pauses": [[700, 30]], "morts": [{"seconde": 600, "arrivee": None, "film": film}, {"seconde": 900, "arrivee": None, "film": {**film, "t": 894}}]}
        demande = replay.demande(bilan)["queries"]
        self.assertEqual(len(demande), 5)
        self.assertNotIn("where", demande[4])  # toute la partie : la recharge d'un sort se compte depuis son dernier lancer
        joueurs = [{"p": 0x4000 + 70 + h, "h": h, "t": 2 if h == 1 else 3} for h in self.NOMS]
        lances = [{"tick": 596 * 64, "p": 0x4000 + 72, "n": "ability_power_surge"}, {"tick": 929 * 64, "p": 0x4000 + 73, "n": "citadel_weapon_haze_set"},
                  {"tick": 597 * 64, "p": 0x4000 + 72, "n": "inconnu"}, {"tick": 597 * 64, "p": None, "n": "ability_power_surge"}]
        lu = replay.completer(bilan, [brut(joueurs), brut([{"tick": 601 * 64, "v": 71, "a": 72, "k": 1}]), brut([]), brut([]), brut(lances)], self.NOMS, self.CLASSES)
        self.assertEqual(lu["sorts"], [[595, "Seven", "ability_power_surge"], [898, "Haze", "citadel_weapon_haze_set"]])
        self.assertNotIn("waves", lu)
        une, deux = relecture.avec_les_sorts({**bilan, **lu}, self.CLASSES)["morts"]
        self.assertEqual((une["film"]["sorts"], deux["film"]["sorts"]), ([[595, "Seven", "Power Surge"]], [[898, "Haze", "Censure"]]))
        monte = recit.monter({**une["film"], "morts": [], "prises": []}, [0, 0, 1, 1])
        self.assertEqual(monte["sorts"], [[595, 1, "Power Surge"]])

    def test_pouvoirs(self):
        """Ce que tes sorts et les leurs disaient juste avant ta mort : prêt sans avoir servi, lancé peu avant, subi. Un sort jamais lancé ou une mort trop rapide ne disent rien."""
        bilan = {**self.bilan, "pauses": [], "morts": [{"seconde": 600, "arrivee": None, "tueur": "Seven", "autour": [["Seven", False, .5, .5]]}]}
        joueurs = [{"p": 0x4000 + 70 + h, "h": h, "t": 2 if h == 1 else 3} for h in self.NOMS]
        noms = {"encre": ["Living Ink", None], "vague": ["Flow State", None], "toile": ["Still Life", None], "ability_power_surge": ["Power Surge", None], "couteau": ["Dagger", None]}
        lance = lambda s, h, n: {"tick": (s + 1) * 64, "p": 0x4000 + 70 + h, "n": n}
        lances = replay.lire_sorts(bilan, [lance(500, 1, "encre"), lance(585, 1, "vague"), lance(594, 2, "ability_power_surge"), lance(596, 3, "couteau"), lance(599, 1, "vague")], joueurs, [{"tick": 601 * 64, "v": 71}], self.NOMS, noms)
        coup = lambda s: {"tick": (s + 1) * 64, "v": 71, "a": 72}
        def lu(*coups):
            feu = replay.sous_le_feu(bilan, joueurs, [{"tick": 601 * 64, "v": 71}], [coup(s) for s in coups], self.NOMS)
            return feu[0], replay.pouvoirs(bilan, bilan["morts"][0], lances, feu[0], noms, {"encre": 22, "vague": 23, "toile": 35})
        self.assertEqual(lu(596, 598, 600), (4, {"pret": ["Living Ink"], "lance": {"Flow State": 1}, "subi": ["Power Surge"]}))  # Haze est loin ; Still Life n'a jamais servi
        self.assertEqual(lu(590, 599)[1]["pret"], [])  # touché il y a longtemps, puis tué en une seconde
        self.assertEqual(lu(599)[0], 1)
        self.assertNotIn("pouvoirs", replay.garder_les_sorts(bilan, lances, [None], noms))

    def test_minimap(self):
        """Ce que ta minimap montrait pendant tes scènes : qui est caché, image par image, et combien de ceux qui sont venus on voyait au moment du choix."""
        film = {"t": 590, "joueurs": [["Violet", "toi", "i0i0z" * 3], ["Seven", "ennemi", "i0i0z" * 3], ["Haze", "ennemi", "i0i0z" * 3]], "morts": [], "prises": []}
        choix = {"t": 592, "heure": 602, "genre": "mauvais_combat", "bien": False, "cote": 20, "nous": 1, "eux": 1, "vies": [90, 90], "tues": 0, "perdus": 1, "raisons": ["nombre"],
                 "scene": {"venus": ["Seven", "Haze"], "eux": [], "allies": [], "vie": None}, "plan": {"pions": [], "chemin": [], "film": film}}
        bilan = {**self.bilan, "pauses": [[100, 40]], "morts": [], "moments": [choix]}
        demande = replay.demande(bilan)["queries"]
        for s in (590, 592, 594):
            self.assertIn(str(s + 40 + replay.RETARD), demande[3])
        joueurs = [{"p": 0x4000 + 70 + h, "h": h, "t": 2 if h == 1 else 3} for h in self.NOMS]
        carte = lambda s, montres: {"tick": (s + 40 + replay.RETARD) * 64 + 60, "m_nentindex": [2 * (70 + h) for h in self.NOMS] + [None], "m_bvisibleonmap": [h in montres for h in self.NOMS] + [True]}
        lu = replay.completer(bilan, [brut(joueurs), brut([]), brut([]), brut([carte(590, {2, 3}), carte(592, {3})]), brut([])], self.NOMS, self.CLASSES)
        vu = relecture.avec_la_minimap({**bilan, **lu})
        m = vu["moments"][0]
        self.assertEqual(m["minimap"], [1, 2])
        self.assertEqual(m["plan"]["film"]["caches"], {"Seven": "01-", "Haze": "00-"})  # la dernière image n'a pas été lue : on ne sait pas
        self.assertEqual(recit.monter(m["plan"]["film"], [0, 0, 1, 1])["caches"], {1: "01-"})
        dit = recit.raconter_choix(m)
        self.assertIn("À 9:52, ta minimap montrait 1 des 2 ennemis venus dans ce combat.", dit["texte"])
        self.assertIn("minimap", dit["conseil"])
        for minimap, attendu in (([2, 2], "À 9:52, ta minimap montrait les 2 ennemis venus dans ce combat."), ([0, 2], "À 9:52, ta minimap ne montrait aucun des 2 ennemis venus dans ce combat."),
                                 ([0, 1], "À 9:52, ta minimap ne montrait pas l'ennemi venu dans ce combat."), ([1, 1], "À 9:52, ta minimap montrait l'ennemi venu dans ce combat.")):
            self.assertIn(attendu, recit.raconter_choix({**m, "minimap": minimap})["texte"])
        self.assertNotIn("minimap", recit.raconter_choix(choix)["texte"])
        self.assertIs(relecture.avec_la_minimap(bilan), bilan)

    def test_la_demande_ne_dit_rien_du_joueur(self):
        d = json.dumps(replay.demande(self.bilan))
        self.assertNotIn("987654321", d)
        self.assertIn("590", d)

    def test_coup_final_et_pire(self):
        surge, tirs = replay.numero("ability_power_surge"), replay.numero("citadel_weapon_haze_set")
        coups = [{"tick": 599 * 64, "v": 71, "a": 73, "k": tirs, "d": 300, "m": 1000}, {"tick": 598 * 64, "v": 71, "a": 73, "k": tirs, "d": 200, "m": 1000},
                 {"tick": 600 * 64, "v": 71, "a": 72, "k": surge, "d": 100, "m": 1000}, {"tick": 580 * 64, "v": 71, "a": 72, "k": surge, "d": 900, "m": 1000}, {"tick": 600 * 64, "v": 72, "a": 71, "k": surge, "d": 999, "m": 1000}]
        une, deux = self.lire([{"tick": 600 * 64 + 20, "v": 71, "a": 72, "k": surge}], coups, {2, 4})
        self.assertEqual(une, {"final": ["Seven", "ability_power_surge"], "pire": ["Haze", "citadel_weapon_haze_set", 500, 50], "carte": [2, 1]})
        self.assertEqual(deux, {})
        dit = recit.constats(self.bilan["morts"][0], self.CLASSES, une)
        for phrase in ("Ta minimap montrait alors 2 ennemis sur 5 en vie.", "Le coup final : Power Surge (Seven).", "les tirs de Haze, 500 dégâts dans tes 10 dernières secondes, soit 50 % de ta vie"):
            self.assertIn(phrase, dit)

    def test_pauses(self):
        """Le replay compte aussi le temps des pauses : sans les ajouter, on lirait un autre moment de la partie."""
        self.bilan["pauses"] = [[100, 40], [700, 99]]
        self.assertEqual(replay.horloge(self.bilan, 600), (640, 3))
        self.assertIn(f"between {630 * 64} and {643 * 64}", replay.demande(self.bilan)["queries"][1])
        surge = replay.numero("ability_power_surge")
        self.assertEqual(self.lire([{"tick": 641 * 64, "v": 71, "a": 72, "k": surge}], [], set())[0], {"final": ["Seven", "ability_power_surge"]})
        self.assertEqual(self.lire([{"tick": 600 * 64, "v": 71, "a": 72, "k": surge}], [], set())[0], {})

    def test_sans_ennemi_ni_nom(self):
        """Une tour qui achève, ou un sort que nos listes ne connaissent pas : on se tait, et l'ancien calcul reste."""
        une = self.lire([{"tick": 600 * 64, "v": 71, "a": 500, "k": 42}], [{"tick": 599 * 64, "v": 71, "a": 73, "k": 42, "d": 300, "m": 1000}], set())[0]
        self.assertEqual(une, {"carte": [0, 0]})
        dit = recit.constats({**self.bilan["morts"][0], "coup": ["Haze", "ability_power_surge", 788, 40]}, self.CLASSES, une)
        self.assertIn("Ta minimap ne montrait alors aucun ennemi.", dit)
        self.assertIn("au moins 750", dit)

    def test_meme_coup(self):
        vu = {"final": ["Warden", "citadel_ability_melee_warden"], "pire": ["Warden", "citadel_ability_melee_warden", 700, 45]}
        for final, attendu in ((["Haze", "citadel_weapon_haze_set"], "The final blow: gunfire from Haze."), (["Warden", "citadel_ability_melee_warden"], "melee from Warden")):
            self.assertIn(attendu, langue.livre().traduire(recit.constats({}, self.CLASSES, {"final": final})))
        self.assertIn("Ce qui t'a tué : la mêlée de Warden. C'est aussi ce qui t'a fait le plus mal : 700 dégâts", recit.constats({}, {"citadel_ability_melee_warden": ["Melee", ""]}, vu))
        # au milieu d'autres phrases, chacune doit encore se traduire
        entier = langue.livre().traduire(recit.constats(self.bilan["morts"][0], self.CLASSES, {**vu, "carte": [2, 1]}))
        self.assertIsNone(langue.FRANCAIS.search(entier), entier)


if __name__ == "__main__":
    unittest.main()
