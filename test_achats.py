"""Les achats dans la review. Valeurs inventées, sauf les prix, lus dans notes/achats.json."""
import unittest

import achats

CHERS = [int(n) for n, p in achats.REPERES["prix"].items() if p >= 3200]
PETITS = [int(n) for n, p in achats.REPERES["prix"].items() if p == 800]


def joueur(items, morts, richesse):
    return {"items": [{"game_time_s": t, "item_id": n, "sold_time_s": v, "flags": f} for t, n, v, f in items], "death_details": [{"game_time_s": t} for t in morts],
            "stats": [{"time_stamp_s": t, "net_worth": n} for t, n in richesse]}


class Achats(unittest.TestCase):
    def test_souls_en_poche(self):
        a, b = PETITS[:2]
        j = joueur([(60, a, 0, 0), (300, b, 700, 0), (400, 1, 0, 0)], [200, 660, 780, 1190], [(600, 5000), (900, 8000), (1200, 9000)])
        r = achats.relever(j, 1200)
        self.assertEqual(r["liste"], [[60, a, None], [300, b, 700]])  # l'inconnu n'est pas un objet de la boutique
        self.assertEqual(r["poches"], [[660, 5600 - 1600], [780, 6800 - 800]])  # ni avant 9 min, ni dans la dernière défense

    def test_un_objet_ameliore_n_est_pas_vendu(self):
        self.assertEqual(achats.relever(joueur([(60, PETITS[0], 500, 1)], [], []), 1200)["liste"], [[60, PETITS[0], None]])

    def test_reproche_seulement_loin_des_meilleurs(self):
        poches = lambda *souls: {"achats": {"liste": [], "poches": [[700 + 100 * i, n] for i, n in enumerate(souls)]}}
        self.assertIsNone(achats.consigne(poches(4000, 5000)))  # deux fois : trop peu pour conclure
        self.assertIsNone(achats.consigne({}))
        self.assertIsNone(achats.consigne(poches(*[0] * 12, 4000, 4000, 4000)))  # trois sur quinze : comme les Eternus
        self.assertEqual(achats.consigne(poches(4000, 100, 5000, 3300))["texte"], "3 de tes 4 morts après 9 min arrivent avec de quoi acheter un objet à 3 200 souls.")

    def test_objets_courants(self):
        """Un objet courant manque seulement si tu n'as ni lui, ni celui qu'il devient, et si la partie a duré assez longtemps."""
        nom, eux = next((h, x) for h, x in achats.REPERES["heros"].items() if any(p >= achats.COURANT for _, p, _ in x["objets"]))
        n, part, minute = next(o for o in eux["objets"] if o[1] >= achats.COURANT)
        objets, autre = {n: ["Cherché", ""], CHERS[0]: ["Autre", ""], **{x: [f"Objet {x}", ""] for x, *_ in eux["objets"] if x != n}}, next(p for p in PETITS if p != n)
        objets[autre] = ["Petit", ""]
        lire = lambda n, duree: [m[0] for m in achats.raconter({"heros": nom, "achats": {"liste": [[100, n, None]], "poches": []}, "chronique": {"duree": duree}}, objets)["manquent"]]
        self.assertEqual(lire(autre, 30), [])
        self.assertNotIn("Cherché", lire(n, 3600))
        self.assertIsNone(achats.raconter({"heros": nom, "achats": None}, objets))


if __name__ == "__main__":
    unittest.main()
