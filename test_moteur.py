import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import compagnon
import moteur
import relecture

ICI = Path(__file__).resolve().parent
TERRAIN = {"lanes": {"jaune": [[.2, .2], [.2, .8]], "bleue": [[.5, 0], [.5, 1]], "verte": [[.8, .2], [.8, .8]]}}


def regle(titre, pour=(), quand=None):
    return {"titre": titre, "pour": list(pour), **({"quand": quand} if quand else {})}


def onglet(*regles, nom="macro", heros=False, titre="Macro"):
    return {"nom": nom, "titre": titre, "heros": heros, "regles": list(regles)}


class Points(unittest.TestCase):
    def titres(self, **faits):
        return [p["titre"] for p in moteur.points({"seconde": 900, "duree": 120, **faits})]

    def test_erreurs(self):
        self.assertEqual(self.titres(allies=0, ennemis=3, chez_eux=True), ["Seul contre 3 chez eux"])
        self.assertEqual(self.titres(allies=1, ennemis=4), [])  # avec un allié à côté : un risque normal
        self.assertEqual(self.titres(allies=0, ennemis=3, chez_eux=True, seconde=200), [])  # en lane, c'est normal
        self.assertEqual(self.titres(revenu=True, duree=40), [])  # arrive autant aux meilleurs
        self.assertEqual(self.titres(vie=30.4), ["Déjà à 30 % de vie"])
        self.assertEqual(self.titres(), [])
        self.assertEqual(self.titres(souls=4000, valeur=20000, ultime=True, structures=0, duree=400), [])  # aussi fréquent à très haut niveau
        self.assertEqual(self.titres(souls=5000, valeur=20000), ["5\u202f000 souls non dépensées"])

    def test_trois_au_plus(self):
        self.assertEqual(len(self.titres(allies=0, ennemis=3, chez_eux=True, revenu=True, duree=40, vie=20,
                                         souls=5000, valeur=20000, ultime=True)), 3)


class CeQueDitLeReplay(unittest.TestCase):
    FEU = regle("Garder Flame Dash", ["degats"], [{"pret": ["Flame Dash"], "allies": [0, 0]}])

    def choix(self, regles, erreurs=(), **faits):
        return moteur.choisir([onglet(*regles)], {"seconde": 900, "allies": 0, **faits}, [{"mesure": e} for e in erreurs])

    def test_un_sort_pret(self):
        """Le conseil sort avec la raison que le replay a vue, même quand l'erreur affichée est une question de place."""
        attendu = {"onglet": "combat", "titre": "Garder Flame Dash", "pourquoi": "Flame Dash était prêt et n'a pas servi."}
        self.assertEqual({**self.choix([self.FEU], ["isolee"], pret=["Flame Dash", "Napalm"]), "onglet": "combat"}, attendu)
        self.assertIsNone(self.choix([self.FEU], pret=["Napalm"]))
        self.assertIsNone(self.choix([self.FEU]))  # replay pas encore lu
        self.assertIsNone(self.choix([self.FEU], ["souls20"], pret=["Flame Dash"]))

    def test_lance_subi_et_objets(self):
        vol = regle("Atterrir", quand=[{"lance": {"Flight": [10, 18]}}])
        self.assertEqual(self.choix([vol], lance={"Flight": 12.4})["pourquoi"], "Tu avais lancé Flight 12 s avant ta mort.")
        self.assertIsNone(self.choix([vol], lance={"Flight": 3, "Stake": 12}))
        hex_ = regle("Prendre Dispel Magic", quand=[{"subi": ["Slowing Hex"], "sans": ["Dispel Magic"]}])
        self.assertEqual(self.choix([hex_], subi=["Slowing Hex"], objets=[])["pourquoi"], "Un ennemi proche venait d'utiliser Slowing Hex.")
        self.assertIsNone(self.choix([hex_], subi=["Slowing Hex"], objets=["Dispel Magic"]))
        self.assertIsNone(self.choix([hex_], subi=["Slowing Hex"]))

    def test_conditions_mal_ecrites(self):
        for cas in ({"lance": ["Flight"]}, {"lance": {"Flight": [None, None]}}, {"pret": []}, {"pret": "Flight"}, {"inconnu": ["x"]}):
            with self.assertRaises(ValueError):
                moteur.verifier([cas])


class Situer(unittest.TestCase):
    def test_lieux(self):
        def ou(x, y, sud=True):
            return moteur.situer([x, y], sud, TERRAIN)
        self.assertEqual(ou(.2, .3), ("lane", "sur la lane jaune, côté ennemi"))
        self.assertEqual(ou(.2, .3, False), ("lane", "sur la lane jaune, de ton côté"))
        self.assertEqual(ou(.8, .5), ("lane", "sur la lane verte"))
        self.assertEqual(ou(.35, .7), ("jungle", "dans la jungle, de ton côté"))
        self.assertEqual(ou(.5, .5)[0], "centre")
        self.assertEqual((ou(.5, .95)[0], ou(.5, .95, False)[0]), ("base", "base ennemie"))
        self.assertEqual(moteur.situer(None, True, TERRAIN), (None, None))
        self.assertEqual(moteur.situer([.35, .7], True, None)[0], "jungle")  # carte pas encore téléchargée


class Choisir(unittest.TestCase):
    def choix(self, regles, deja=(), **faits):
        faits = {"seconde": 900, **faits}
        c = moteur.choisir([onglet(*regles)], faits, moteur.points(faits), deja)
        return c and c["titre"]

    def test_situation(self):
        ivy = regle("Contre Ivy", quand=[{"tueur": ["Ivy"], "minute": [8, None]}])
        self.assertEqual(self.choix([ivy], tueur="Ivy"), "Contre Ivy")
        self.assertIsNone(self.choix([ivy], tueur="Haze"))
        self.assertIsNone(self.choix([ivy], tueur="Ivy", seconde=60))
        self.assertIsNone(self.choix([ivy]))  # un fait inconnu ne correspond jamais

    def test_erreur_principale_d_abord(self):
        nombre = regle("Compte les ennemis", ["isolee"], [{"allies": [0, 0]}])
        structure = regle("Frappe", ["structures"], [{"structures": [0, 0], "minute": [12, None]}])
        self.assertEqual(self.choix([structure, nombre], allies=0, ennemis=3, chez_eux=True, structures=0), "Compte les ennemis")

    def test_varie(self):
        a, b = (regle(t, ["isolee"], [{"allies": [0, 0]}]) for t in "AB")
        self.assertEqual(self.choix([a, b], allies=0, ennemis=3, chez_eux=True), "A")
        self.assertEqual(self.choix([a, b], ["A"], allies=0, ennemis=3, chez_eux=True), "B")

    def test_aucun_conseil_plutot_qu_un_conseil_a_cote(self):
        """31/12/2026 : « Combat gagné mais blessé ? Rentre acheter » était donné 60 fois pour une mort qui n'avait rien à voir."""
        self.assertIsNone(self.choix([regle("Rentre acheter", ["isolee"])], allies=0, ennemis=3, chez_eux=True))

    def test_heros_et_lane(self):
        faits = {"seconde": 1200, "heros": "Violet", "allies": 0, "ennemis": 3}
        erreurs = moteur.points(faits)
        paradox = onglet(regle("P", ["inferiorite"]), nom="paradox", heros=True, titre="Paradox")
        self.assertIsNone(moteur.choisir([paradox], faits, erreurs))
        self.assertIsNone(moteur.choisir([onglet(regle("L", ["inferiorite"]), nom="lane")], faits, erreurs))

    def test_conditions_refusees(self):
        for faux in ({}, [], [{}], [{"inconnu": True}], [{"minute": 8}], [{"minute": [None, None]}],
                     [{"minute": ["8", None]}], [{"chez_eux": 1}], [{"tueur": "Ivy"}], [{"tueur": []}]):
            with self.assertRaises(ValueError, msg=faux):
                moteur.verifier(faux)

    def test_regles_livrees(self):
        """Chaque conseil publié a un schéma, et ses conditions sont valides."""
        connus = {v[0] for v in json.loads((ICI / "telephone" / "atelier.json").read_text(encoding="utf-8"))["classes"].values()}
        for f in (ICI / "notes" / "regles").glob("*.json"):
            for r in compagnon.regles_valides(f.read_bytes()):
                self.assertTrue(r.get("schema") and r.get("groupe") and r.get("niveau"), r["titre"])
                schema = r["schema"]
                for scene in [*schema.get("scenes", []), *(e[0] for e in schema.get("etapes", []) if isinstance(e[0], dict))]:
                    self.assertFalse(scene.get("photo") and (scene.get("pions") or scene.get("fleches")), f"pion sur une photo : {r['titre']}")
            for r in json.loads(f.read_text(encoding="utf-8")):
                if "quand" in r:
                    moteur.verifier(r["quand"])
                    for nom in (n for cas in r["quand"] for c in ("pret", "lance", "subi", "objets", "sans") for n in cas.get(c, ())):  # une faute dans un nom, et le conseil ne sortirait jamais
                        self.assertIn(nom, connus, r["titre"])

    def test_films(self):
        """Un conseil étape par étape : chaque nom existe, et personne n'agit avant d'être arrivé."""
        films = [(r["titre"], r["schema"]["film"]) for f in (ICI / "notes" / "regles").glob("*.json") for r in json.loads(f.read_text("utf-8")) if "film" in r["schema"]]
        self.assertTrue(films)
        for titre, film in films:
            self.assertTrue(("lane" in film) != ("vue" in film), titre)
            self.assertIn("bien", [v["ton"] for v in film["versions"]], titre)
            for v in film["versions"]:
                self.assertTrue(2 <= len(v["etapes"]) <= 6, titre)
                la = set(v["depart"])
                for e in v["etapes"]:
                    self.assertTrue(e["dit"].strip() and len(e["dit"]) <= 90, e["dit"])
                    self.assertLessEqual(set(e), {"dit", "duree", "va", "saut", "vie", "tirs", "gestes", "zones", "barres", "textes"}, titre)
                    la |= set(e.get("saut", {}))
                    self.assertLessEqual({*e.get("va", {}), *e.get("vie", {}), *e.get("gestes", {}), *(n for t in e.get("tirs", []) for n in t[:2])}, la, e["dit"])
                    self.assertTrue(all(len(p) >= 2 and len(p) % 2 == 0 for p in [*e.get("va", {}).values(), *e.get("saut", {}).values()]), e["dit"])
                self.assertLessEqual(la, set(film["acteurs"]), titre)


class Relire(unittest.TestCase):
    def test_le_direct_complete_l_apres_partie(self):
        """Une mort vue en direct et la même dans l'analyse, à deux secondes près, n'en font qu'une."""
        with tempfile.TemporaryDirectory() as d:
            m = compagnon.Memoire(Path(d) / "coach.db")
            m.ecrire("direct-7", [{"seconde": 902, "souls": 5000, "valeur": 20000, "allies": None}])
            u = compagnon.Compagnon({"heros": ["Paradox"], "ia": {}}, {}, m, Path(d))
            mort = {"seconde": 900, "temps": "15:00", "tueur": "Haze", "carte": [.5, .9], "autour": [],
                    "faits": {"seconde": 900, "allies": 0, "ennemis": 3, "chez_eux": True, "duree": 200}}
            p = u.relire({"id": 7, "heros": "Paradox", "sud": True, "mesures": {}, "morts": [mort]}, [])
            m.base.close()
        self.assertEqual([q["titre"] for q in p["morts"][0]["points"]][0], "Seul contre 3 chez eux")
        self.assertIn("souls non dépensées", p["morts"][0]["points"][1]["titre"])
        self.assertEqual(p["morts"][0]["lieu"], "dans ta base")

    def test_defendre_jusqu_au_bout_n_est_pas_reproche(self):
        """Mourir dans les dernières secondes d'une défaite : ni reproche ni conseil, sauf si la mort pouvait s'éviter."""
        def erreurs(seconde, verdict="ensemble", victoire=False):
            mort = {"seconde": seconde, "tueur": "Haze", "carte": None, "autour": [], "verdict": {"genre": verdict},
                    "faits": {"seconde": seconde, "allies": 0, "ennemis": 3, "chez_eux": verdict == "evitable", "duree": 200, "vie": 20, "verdict": verdict}}
            b = {"id": 1, "date": 1, "comptee": False, "heros": "Paradox", "victoire": victoire, "mesures": {}, "chronique": None, "morts": [mort]}
            with mock.patch.object(relecture.recit, "raconter", return_value=None):
                return relecture.relire(b | {"chronique": {"duree": 2000}}, [], {})["morts"][0]["points"]
        self.assertEqual(erreurs(1987), [])
        self.assertTrue(erreurs(1900) and erreurs(1987, "evitable") and erreurs(1987, victoire=True))


if __name__ == "__main__":
    unittest.main()
