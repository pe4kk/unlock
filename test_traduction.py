"""L'anglais : tout ce que le joueur lit a sa traduction, et la page traduit comme la pop-up."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import coach
import langue
import recit
import traduction

ICI = Path(__file__).resolve().parent


class Textes(unittest.TestCase):
    def test_tout_est_traduit(self):
        """En échec ? « python3 traduction.py » donne la liste, prête à remplir dans interface/anglais/."""
        self.assertEqual(traduction.manquants(), {})

    def test_les_parties_changeantes_se_retrouvent(self):
        for fr, en in langue.lire().items():
            places = set(re.findall(r"\{(\d)\}", en))
            self.assertLessEqual({int(p) for p in places}, set(range(1, fr.count("{}") + 1)), fr)
            self.assertNotIn("{}", en, fr)

    def test_un_texte_oublie_se_voit(self):
        d = langue.Dictionnaire({"Bonjour": "Hello"})
        self.assertIn("Achète avant de repartir te battre.", traduction.manquants(d)["page.json"])


class Dictionnaire(unittest.TestCase):
    d = langue.livre()

    def verifier(self, cas):
        for fr, en in cas.items():
            self.assertEqual(self.d.traduire(fr), en)

    def test_phrases_composees(self):
        self.verifier({
            "12:34, tué par Haze": "12:34, killed by Haze",
            "Sur la lane jaune, côté ennemi": "In the yellow lane, on the enemy side",
            "Seul contre 2 chez eux": "Alone against 2 on their side",
            "1\u202f600 souls non dépensées": "1,600 unspent souls",
            "À lire après : Après un combat gagné, prendre une structure": "Read later: After a won fight, take a structure",
            "À 3 contre 5. Vous aviez 13 % de chances de le gagner : vous étiez moins nombreux. 3 morts chez vous, 0 chez eux.":
                "3 against 5. You had a 13% chance of winning it: you were outnumbered. 3 deaths on your side, 0 on theirs.",
            "de 25:00 à 30:00, vos 3\u202f200 souls de retard deviennent 3\u202f900 d'avance.": "from 25:00 to 30:00, your 3,200 soul deficit turns into a 3,900 soul lead."})

    def test_les_reviews_n_ont_plus_de_francais(self):
        """Les phrases composées, sur beaucoup de scènes inventées : la partie d'exemple n'en montre que quelques-unes."""
        commun = dict(cote=30, metres=60, avec=50, prises=["Walker", "Guardian"], secondes=20, manque=2, duree=40, plus=2, vie=33)
        raisons = [[], *([a] for a in recit.CONTRE), *([a, b] for a in recit.CONTRE for b in recit.CONTRE if a != b)]
        choix = [{"genre": g, "bien": g in ("combat_arrache", "combat_rejoint", "combat_evite", "avance_prise"), "heure": 700, "note": 2, **commun, "nous": 2, "eux": 3, "total": t, "vies": v, "tues": m, "perdus": n,
                  "raisons": r, "atouts": r, "suite": s, "cause": c, "scene": {"par": "Haze", "retours": [30, 42], "eux": ["Haze", "Ivy"][:1 + i % 2], "allies": [[(30, 80)[i % 2], "Seven"]], "vie": (40, 90)[i % 2], "tueur": ["Haze", 2, 2 + i % 2], "premier": True}, "minimap": ([0, 1], [1, 1], [0, 3], [2, 3], [3, 3])[i % 5], "seul_depuis": (14, 60)[i % 2], "souls": (10000, 14000), "t": 690, "plan": {"allie": ["Seven", 70], "cibles": [[.5, .5, "walker", 130]]}, **w}
                 for g in ("mauvais_combat", "combat_gache", "combat_arrache", "combat_sans_toi", "combat_rejoint", "combat_evite", "avance_prise", "avance_perdue", "poursuite", "seul_a_moins", "carte_ouverte")
                 for i, r in enumerate(raisons) for t, v, m, n, s, c, w in [(([2, 3], [4, 5])[i % 2], ((50, 90), (100, 60))[i % 2], i % 3 + 1, i % 2, ("base", "trajet")[i % 2], ("blesse", "seul")[i % 2], ({}, {"wave": ["guardian", 90, 965]})[i % 2])]]
        choix = [c | recit.raconter_choix(c) for c in choix]
        faits = {k: (n, x, y) for k in recit.SALUER for n, x, y in [(1, 900, .4)]} | {"morts": (1, 6, 2)}
        phases = [recit.raconter_phases({"phases": [[540, 1200, {**faits, "souls": (11, 100, 900)}]] * 3}, [c], []) for c in choix]
        phases += [recit.raconter_phases({"phases": [[540, 1200, {k: (1, 9000, 40) for k in (k, "souls")} | {"morts": (9, 0, 2)}]] * 3}, [], []) for k in recit.SALUER]
        francais = lambda t: langue.FRANCAIS.search(re.sub(r"\bon\b", "", t))
        reste = {t for l in phases for f in l for x in f["bien"] + f["moins"] for t in [self.d.traduire(x["texte"])] if francais(t)}
        reste |= {t for c in choix for k in ("titre", "texte", "conseil") for t in [self.d.traduire(c[k])] if t and francais(t)}
        self.assertEqual(reste, set())

    def test_les_petits_bouts_de_la_page(self):
        """31/12/2026 : restés en français dans la page anglaise."""
        self.verifier({"1 sans rien à te reprocher": "1 with nothing to blame yourself for", "3 en début de lane, non comptées": "3 in early lane, not counted",
                       "Combat mal engagé, mais elle rapporte 1 Guardian": "Bad fight to take, but it earns 1 Guardian", "Lance « Mettre à jour » : ": "Run “Update”: "})

    def test_ce_qui_n_est_pas_connu_reste_en_francais(self):
        self.verifier({"Un texte jamais écrit nulle part.": "Un texte jamais écrit nulle part.", "Haze": "Haze", "": "", "12:34": "12:34"})

    def test_dictionnaire_abime(self):
        for brut in (b"[]", b'{"a": 1}', b'{"a": ""}', b"pas du json"):
            with self.assertRaises(ValueError):
                langue.valide(brut)

    @unittest.skipUnless(shutil.which("node"), "Node n'est pas installé")
    def test_la_page_traduit_comme_la_pop_up(self):
        textes = [x for f in ("partie-exemple", "exemple", "exemple-resume", "public", "journal")
                  for x in traduction.textes_des_donnees(json.loads((ICI / f"telephone/{f}.json").read_text("utf-8")))]
        script = """Object.defineProperty(globalThis, "navigator", {value: {language: "en"}, configurable: true});
            const L = require(process.argv[1]), fs = require("fs"), {dico, textes} = JSON.parse(fs.readFileSync(0));
            L.ajouterTraductions(dico); process.stdout.write(JSON.stringify(textes.map(L.traduire)));"""
        r = subprocess.run(["node", "-e", script, str(ICI / "interface/langue.js")], input=json.dumps({"dico": langue.lire(), "textes": textes}).encode(), capture_output=True, check=True)
        self.assertGreater(len(textes), 500)
        self.assertEqual(json.loads(r.stdout), [self.d.traduire(x) for x in textes])


class Carnet(unittest.TestCase):
    def test_seulement_les_nouveaux_textes(self):
        demandes = []

        class Faux:
            def json(self, parties, schema):
                lot = json.loads(parties[1]["text"])
                demandes.append([x["fr"] for x in lot])
                if any("panne" in x["fr"] for x in lot):
                    raise coach.Indisponible("quota")
                return {"textes": [{"n": x["n"], "en": x["fr"].upper()} for x in lot if "saute" not in x["fr"]] + [{"n": 99, "en": "?"}]}
        with tempfile.TemporaryDirectory() as d:
            notes = Path(d)
            (notes / "videos").mkdir()

            def video(*conseils):
                (notes / "videos/aaaaaaaaaaa.json").write_text(json.dumps({"video": {"id": "aaaaaaaaaaa"}, "fiches": [{"conseil": c, "seconde": 1} for c in conseils]}), "utf-8")
            lire = lambda: json.loads((notes / "anglais/aaaaaaaaaaa.json").read_text("utf-8"))
            video("un", "saute")
            self.assertEqual(traduction.traduire_carnet(Faux(), notes), (1, 1))
            self.assertEqual(lire(), {"un": "UN"})
            video("un", "deux")
            self.assertEqual(traduction.traduire_carnet(Faux(), notes), (1, 0))
            self.assertEqual((demandes[-1], lire()), (["deux"], {"un": "UN", "deux": "DEUX"}))
            video("deux", "en panne")
            self.assertEqual(traduction.traduire_carnet(Faux(), notes), (0, 1))
            self.assertEqual(lire(), {"deux": "DEUX"})


class Ton(unittest.TestCase):
    def test_pas_de_question_suivie_de_sa_reponse(self):
        """« Combat gagné ? Prends une structure » : une phrase ordinaire se lit mieux. Les anciens titres, jamais affichés, restent."""
        textes = {*traduction.textes_du_code()}
        for f in (traduction.ICI / "notes/regles").glob("*.json"):
            textes |= {x for r in json.loads(f.read_text("utf-8")) for x in traduction.textes_des_donnees({k: v for k, v in r.items() if k != "sources"})}
        self.assertEqual([x for x in textes if re.search(r"[^»] ?\? [A-ZÀÉÊ](?!l reste \{\})", x)], [])


if __name__ == "__main__":
    unittest.main()
