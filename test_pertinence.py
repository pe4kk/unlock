import unittest
from unittest import mock

import pertinence


def bilan(**plus):
    b = {"id": 1, "date": 1000, "heros": "Violet", "comptee": True, "victoire": False, "avances": [[300, 500], [600, -900], [900, 1200]],
         "chronique": {"combats": [], "miennes": [], "tournant": None, "objectifs": []}, "morts": [], "mesures": {}}
    return b | plus


class Note(unittest.TestCase):
    def setUp(self):
        cle = mock.patch.object(pertinence.recit, "moment_cle", return_value=None)
        cle.start()
        self.addCleanup(cle.stop)

    def test_une_partie_serree_apprend_plus_qu_une_partie_pliee(self):
        pliee = bilan(avances=[[300, 8000], [600, 15000], [900, 30000]], victoire=True)
        self.assertGreater(pertinence.noter(bilan())["note"], pertinence.noter(pliee)["note"])

    def test_les_erreurs_comptent(self):
        mort = {"erreurs": ["enchainee"], "verdict": {"genre": "evitable"}}
        q = pertinence.noter(bilan(morts=[mort, mort]))
        self.assertGreater(q["note"], pertinence.noter(bilan())["note"])
        self.assertIn("2 de tes morts pouvaient s'éviter", q["raisons"])

    def test_une_avance_perdue_se_dit(self):
        q = pertinence.noter(bilan(avances=[[300, 0], [600, 12000], [900, -5000]]))
        self.assertTrue(any("12" in r and "10:00" in r for r in q["raisons"]), q)

    def test_non_comptee(self):
        self.assertEqual(pertinence.noter(bilan(comptee=False))["niveau"], 0)

    def test_niveaux(self):
        self.assertEqual([pertinence.niveau(n) for n in (0, 14, 15, 35, 54, 55, 100)], [0, 0, 1, 2, 2, 3, 3])

    def test_mots_cles(self):
        b = bilan(kda=[5, 1, 3], duree="35:00", victoire=False, avances=[[300, 500], [1500, 14000], [2000, -4000]],
                  mesures={"souls9": [7000, 5000], "structures": [500, 4000], "morts": [1, 6], "degats": [100, 100]})
        b["chronique"]["duree"] = 2100
        mots = pertinence.mots_cles(b)
        self.assertEqual(len(mots), 3)
        self.assertIn(["avance perdue", "mal"], [m[:2] for m in mots])
        self.assertIn(["lane", "bien"], [m[:2] for m in mots])
        self.assertEqual(pertinence.mots_cles(b | {"comptee": False}), [])


if __name__ == "__main__":
    unittest.main()
