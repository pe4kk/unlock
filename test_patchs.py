"""Les conseils que touche un patch, avec des lignes inventées."""
import json
import re
import unittest

import compagnon
import patchs
import regles


def conseil(titre, quoi="Fais-le.", **plus):
    return {"titre": titre, "quoi_faire": quoi, "erreur": "Attendre.", "sources": [], "date": "2026-10-01", **plus}


class Patchs(unittest.TestCase):
    def onglets(self, *conseils, heros=False):
        return [{"nom": "x", "titre": "Paradox" if heros else "Lane", "heros": heros, "regles": list(conseils)}]

    def titres(self, onglets, *lignes, jour="11-29-2026"):
        contenu = "<p>" + "<br>".join(lignes) + "</p>"
        return [r["titre"] for _, r, _ in patchs.touches(onglets, [{"title": f"{jour} Update", "pub_date": "2026-11-30T00:00:00Z", "content": contenu}])]

    def test_un_element_du_jeu(self):
        o = self.onglets(conseil("Les caisses de 3 à 6 minutes"), conseil("Prendre la healing bat"), conseil("Pousser ta wave"))
        self.assertEqual(self.titres(o, "- Crates: Respawn time reduced from 200s to 100s"), ["Les caisses de 3 à 6 minutes"])
        self.assertEqual(self.titres(o, "- Healing Snacks heal increased from 1% to 2%"), ["Prendre la healing bat"])

    def test_un_heros_ne_touche_pas_tout_le_monde(self):
        o = self.onglets(conseil("Garder un dash pour fuir", "Garde une barre de stamina."), conseil("Contre Warden, reste loin"))
        self.assertEqual(self.titres(o, "- Warden: Stamina cooldown increased from 1s to 2s"), ["Contre Warden, reste loin"])

    def test_reparations_et_reglages_ignores(self):
        o = self.onglets(conseil("Les caisses"))
        self.assertEqual(self.titres(o, "- Fixed crates not dropping souls", "- Sandbox: Added crates"), [])

    def test_page_d_un_heros(self):
        o = self.onglets(conseil("Poser Time Wall"), conseil("Paradox garde sa bombe"), heros=True)
        self.assertEqual(self.titres(o, "- Paradox: Time Wall - Cooldown reduced from 9s to 5s"), ["Poser Time Wall"])

    def test_seulement_depuis_la_relecture(self):
        o = self.onglets(conseil("Les caisses", revu="2026-11-29"), conseil("Encore des caisses", revu="2026-11-28"))
        self.assertEqual(self.titres(o, "- Crates: less souls"), ["Encore des caisses"])

    def test_cite_en_passant(self):
        """Presque tous les conseils parlent de sbires ou de Walker : il faut que ce soit leur sujet, ou un chiffre du même genre."""
        o = self.onglets(conseil("Se battre depuis une hauteur", "Puis va au Walker avec tes sbires."), conseil("Attaquer un Walker en plusieurs fois"))
        self.assertEqual(self.titres(o, "- Walkers health increased from 100 to 200"), ["Attaquer un Walker en plusieurs fois"])

    def test_petit_changement(self):
        """Un petit changement ne touche que la phrase qui en donne un chiffre du même genre."""
        o = self.onglets(conseil("Les caisses, loin de la lane"), conseil("Farmer", details="Les caisses reviennent après 3 minutes."),
                         conseil("Avancer", details="Dix secondes de caisses, puis 15 secondes de combat."))
        self.assertEqual(self.titres(o, "- Crates: Respawn time reduced from 200s to 190s"), ["Farmer"])
        self.assertEqual(self.titres(o, "- Crates: growth increased from 1% to 2% (~4% more souls)"), [])

    def test_surnom_d_une_competence(self):
        o = self.onglets(conseil("Retarder ta wave avec la peinture"), conseil("Lancer Still Life"), heros=True)
        self.assertEqual(self.titres(o, "- Violet: Living Ink - Now breaks after 9 hits"), ["Retarder ta wave avec la peinture"])

    def test_apres_la_lane(self):
        o = self.onglets(conseil("Tirer sur le Guardian"))
        self.assertEqual(self.titres(o, "- Guardians are weaker after 15m"), ["Tirer sur le Guardian"])
        o[0]["nom"] = "lane"
        self.assertEqual(self.titres(o, "- Guardians are weaker after 15m"), [])

    def test_ancien_chiffre(self):
        ligne = "- Crates: Respawn time reduced from 200s to 100s"
        self.assertEqual(patchs.chiffre_perime(ligne, "Elles reviennent après 200 secondes."), "200")
        self.assertIsNone(patchs.chiffre_perime(ligne, "Elles reviennent après 100 secondes, pour 1200 souls."))


class Conseils(unittest.TestCase):
    """Les vrais conseils du dépôt."""
    def setUp(self):
        self.tous = [r for f in sorted(regles.DOSSIER.glob("*.json")) for r in compagnon.regles_valides(f.read_bytes())]

    def test_un_titre_designe_un_seul_conseil(self):
        noms = [t for r in self.tous for t in {r["titre"], *r.get("anciens", [])}]
        self.assertEqual(sorted(t for t in set(noms) if noms.count(t) > 1), [])

    def test_un_conseil_retire_garde_sa_trace(self):
        noms = {t for r in self.tous for t in (r["titre"], *r.get("anciens", []))}
        for x in json.loads((regles.DOSSIER.parent / "conseils-retires.json").read_text("utf-8")):
            self.assertTrue(x["raison"], x)
            if x.get("devenu"):
                self.assertIn(x["devenu"], noms)

    def test_ton(self):
        """Des titres simples : ni question, ni exclamation."""
        self.assertEqual([r["titre"] for r in self.tous if re.search(r"[?!]", r["titre"])], [])

    def test_certitude(self):
        une = {"titre": "Guide (Ana)", "video": "a" * 11, "seconde": 1}
        dit = lambda *s, **plus: compagnon.certitude({"sources": s, **plus})
        self.assertEqual(dit(une, {**une, "titre": "Autre guide (Ana)"}), "un")
        self.assertEqual(dit(une, {**une, "titre": "Guide (Bob)"}), "plusieurs")
        self.assertEqual(dit(une, certitude="mesure"), "mesure")


if __name__ == "__main__":
    unittest.main()
