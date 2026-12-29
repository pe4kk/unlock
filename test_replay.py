"""Lire un replay : la demande envoyée, la réponse décompressée, et ce qu'on en dit. Valeurs inventées."""
import base64
import json
import unittest

import langue
import recit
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


if __name__ == "__main__":
    unittest.main()
