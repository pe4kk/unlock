import datetime as dt
import unittest

import connaissances


class Tests(unittest.TestCase):
    def test_chaque_fait_est_complet(self):
        faits = connaissances.lire()
        self.assertEqual(len({f["id"] for f in faits}), len(faits))
        for f in faits:
            with self.subTest(f["id"]):
                self.assertIn(f["certitude"], connaissances.CERTITUDES)
                self.assertIn(f["apres_patchs"], ("confirmé", "inchangé", "à revérifier"))
                self.assertTrue(f["fait"] and f["patch"] and dt.date.fromisoformat(f["verifie"]))
                for p in f["preuves"]:
                    self.assertTrue(p["type"] in ("vidéo", "données", "jeu", "patch", "note") and dt.date.fromisoformat(p["date"]) and p["source"] and p["dit"])
                    self.assertEqual(p["type"] == "vidéo", "video" in p and "seconde" in p)
                if f["certitude"] == "sûr":  # deux sources différentes
                    self.assertGreater(len({p["source"] for p in f["preuves"]}), 1)
                    self.assertTrue(any(p["type"] != "note" for p in f["preuves"]))

    def test_seuls_les_faits_surs_et_recents_partent(self):
        faits = [{"fait": "A.", "certitude": "sûr", "verifie": "2026-12-28", "apres_patchs": "inchangé"}, {"fait": "B.", "certitude": "probable", "verifie": "2026-12-28", "apres_patchs": "inchangé"},
                 {"fait": "C.", "certitude": "sûr", "verifie": "2026-09-01", "apres_patchs": "inchangé"},
                 {"fait": "D.", "certitude": "sûr", "verifie": "2026-12-28", "apres_patchs": "à revérifier"}]
        texte = connaissances.consigne(faits, dt.date(2026, 12, 29))
        self.assertIn("- A.", texte)
        self.assertNotIn("- B.", texte)
        self.assertNotIn("- C.", texte)
        self.assertNotIn("- D.", texte)
        self.assertEqual(connaissances.consigne([]), "")

    def test_la_version_a_lire_est_a_jour(self):
        self.assertEqual(connaissances.FICHIER.with_suffix(".md").read_text("utf-8"), connaissances.a_lire(connaissances.lire()))


if __name__ == "__main__":
    unittest.main()
