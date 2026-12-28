"""python -m unittest : passage dans le cloud, sans réseau, avec de fausses réponses Google."""
import io
import json
import tempfile
import time
import tomllib
import unittest
import urllib.error
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import coach
import compagnon
import nuage
import test_coach
from test_coach import erreur, fiche


class Google(test_coach.Google):
    def __call__(self, url, cle=None, corps=None, delai=60):
        if "/oembed?" in url:
            return b'{"title": "Deadlock guide", "author_name": "Ch"}'
        return super().__call__(url, cle, corps, delai)


class Dossier(unittest.TestCase):
    """Un dossier notes/ à part, et une seule vidéo choisie."""
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.notes = Path(tmp.name) / "notes"
        self.config = tomllib.loads((coach.ICI / "config.toml").read_text(encoding="utf-8"))
        self.config.update(videos=["aaaaaaaaaaa"], chaines=[])
        self.config["limites"].update(minutes_par_morceau=10, minutes_par_morceau_partie=10, duree_max=20, minutes_par_jour=340)
        pause = mock.patch.object(coach.time, "sleep")
        pause.start()
        self.addCleanup(pause.stop)

    def passage(self, http, minutes=9):
        sortie = io.StringIO()
        with mock.patch.object(coach, "http", http), redirect_stdout(sortie):
            nuage.passage(self.notes, self.config, minutes)
        return sortie.getvalue()

    def lire(self, nom):
        return json.loads((self.notes / nom).read_text(encoding="utf-8"))

    def contenu(self):
        return {f.relative_to(self.notes).as_posix(): f.read_bytes() for f in self.notes.rglob("*") if f.is_file()}


class Nuage(Dossier):
    def test_regarde_puis_se_souvient(self):
        g = Google([], [fiche(conseil="Prends l'épée")])
        texte = self.passage(g)
        self.assertIn("Vidéos terminées : 1 (encore 0 à voir)", texte)
        self.assertIn("plus de vidéo", texte)
        d = self.lire("videos/aaaaaaaaaaa.json")
        self.assertEqual((d["video"]["statut"], d["fiches"][0]["conseil"]), ("vue", "Prends l'épée"))
        self.assertIsInstance(d["video"]["resumes"], list)
        self.assertIn("épée", (self.notes / "videos/aaaaaaaaaaa.json").read_text(encoding="utf-8"))
        self.assertGreater(self.lire("etat.json")["consommation"][0]["secondes"], 0)
        # Aucune règle demandée à Gemini : c'est Claude qui les écrit.
        self.assertFalse([c for _, c in g.appels if c and "regles" in
                          c["generationConfig"]["responseJsonSchema"]["properties"]])
        self.assertEqual(d["video"]["resumes"][0]["deroule"], [{"minute": "0:20", "quoi": "il tire sur la vague"}])
        self.assertNotIn("deroule", self.lire("etat.json")["videos"][0]["resumes"][0])  # pas écrit deux fois
        e, = self.lire("carnet.json")
        self.assertEqual((e["id"], e["notes"], e["themes"], e["statut"]), ("aaaaaaaaaaa", 2, ["lane"], "vue"))
        avant, g.appels = self.contenu(), []
        self.assertIn("Nouvelles notes : 0", self.passage(g))
        self.assertEqual(self.contenu(), avant)  # aucune différence git
        self.assertFalse([u for u, _ in g.appels if "generateContent" in u])

    def test_quota_au_milieu_puis_reprise(self):
        """Le premier morceau est déjà dans les fichiers quand le quota coupe le second."""
        g = Google([], [fiche()])
        morceaux = []

        def http(url, cle=None, corps=None, delai=60):
            if corps:
                if morceaux:
                    raise erreur(429)
                morceaux.append(corps)
            return g(url, cle, corps, delai)
        texte = self.passage(http)
        self.assertIn("Arrêt : quota Gemini atteint", texte)
        self.assertIn("Vidéos terminées : 0 (encore 1 à voir)", texte)
        d = self.lire("videos/aaaaaaaaaaa.json")
        self.assertEqual((d["video"]["statut"], d["video"]["vu_jusqua"], len(d["fiches"])), ("a_voir", 600, 1))
        g.appels.clear()
        self.passage(g)
        debuts = [c["contents"][0]["parts"][0]["videoMetadata"]["startOffset"] for _, c in g.appels if c]
        self.assertEqual(debuts[0], "600s")
        self.assertEqual(self.lire("videos/aaaaaaaaaaa.json")["video"]["statut"], "vue")

    def test_arret_force_garde_les_morceaux(self):
        g = Google([], [fiche()])

        def http(url, cle=None, corps=None, delai=60):
            if corps and self.contenu():
                raise SystemExit(143)
            return g(url, cle, corps, delai)
        with self.assertRaises(SystemExit):
            self.passage(http)
        self.assertEqual(len(self.lire("videos/aaaaaaaaaaa.json")["fiches"]), 1)

    def test_duree_maximale(self):
        g = Google([], [fiche()])
        self.assertIn("durée maximale atteinte", self.passage(g, minutes=-1))
        self.assertFalse([u for u, _ in g.appels if "generateContent" in u])
        self.assertEqual(self.lire("etat.json")["videos"][0]["id"], "aaaaaaaaaaa")

    def test_cle_absente_n_est_pas_une_erreur(self):
        for e in (erreur(403), urllib.error.URLError(OSError("Tunnel connection failed: 403 Forbidden"))):
            self.assertIn("clé Gemini absente", self.passage(mock.Mock(side_effect=e)))

    def test_panne_ou_fichier_abime(self):
        with mock.patch.object(nuage, "NOTES", self.notes), mock.patch("sys.stderr", io.StringIO()), \
                mock.patch.object(coach, "http", side_effect=urllib.error.URLError("coupé")):
            self.assertEqual(nuage.principal([]), 1)
            (self.notes / "etat.json").write_text("{abîmé", encoding="utf-8")
            avant = self.contenu()
            self.assertEqual(nuage.principal([]), 1)
        self.assertEqual(self.contenu(), avant)

    def test_colonnes_generiques(self):
        """Colonne ajoutée, retirée ou absente : rien n'est perdu et rien ne casse."""
        base = coach.ouvrir_base(":memory:")
        base.execute("ALTER TABLE fiches ADD COLUMN nouvelle TEXT")
        base.execute("INSERT INTO videos(id,titre,statut) VALUES('aaaaaaaaaaa','[Deadlock] é','a_voir')")
        base.execute("INSERT INTO fiches(video,seconde,nouvelle) VALUES('aaaaaaaaaaa',5,'[1, 2]')")
        nuage.sauver(base, self.notes)
        base.close()
        fichier = self.notes / "videos" / "aaaaaaaaaaa.json"
        self.assertEqual(self.lire("videos/aaaaaaaaaaa.json")["fiches"][0]["nouvelle"], [1, 2])
        ancien = {"video": {"id": "bbbbbbbbbbb", "inconnue": 1}, "fiches": [{"seconde": 3}]}
        fichier.with_name("bbbbbbbbbbb.json").write_text(json.dumps(ancien), encoding="utf-8")
        base = nuage.reconstruire(self.notes)
        self.addCleanup(base.close)
        self.assertEqual([tuple(l) for l in base.execute("SELECT id, titre, statut FROM videos ORDER BY id")],
                         [("aaaaaaaaaaa", "[Deadlock] é", "a_voir"), ("bbbbbbbbbbb", None, "a_voir")])

    def test_fichier_de_video_plus_recent_que_l_etat(self):
        """Arrêt entre les deux écritures : la vidéo n'est pas regardée deux fois."""
        self.passage(Google([], [fiche()]))
        etat = self.lire("etat.json")
        etat["videos"][0]["statut"] = "a_voir"
        (self.notes / "etat.json").write_text(json.dumps(etat), encoding="utf-8")
        base = nuage.reconstruire(self.notes)
        self.addCleanup(base.close)
        self.assertEqual(base.execute("SELECT statut FROM videos").fetchone()[0], "vue")

    def test_minutes_du_jour(self):
        self.config["limites"]["minutes_par_jour"] = 5
        with mock.patch.object(time, "time", return_value=1000.0):
            self.assertIn("minutes du jour utilisées", self.passage(Google([], [fiche()])))


class Relire(Dossier):
    """--relire : la vidéo déjà vue est revue avec la nouvelle méthode, morceau par morceau."""
    ANCIENNES = [10, 300, 599, 600, 700, 1200]  # deux morceaux de 10 minutes, avec des notes pile sur les bords

    def setUp(self):
        super().setUp()
        (self.notes / "videos").mkdir(parents=True)
        video = {"id": "aaaaaaaaaaa", "titre": "Deadlock guide", "chaine": "Ch", "publiee": "2026-12-01", "duree": None,
                 "statut": "vue", "imposee": 1, "vu_jusqua": 1200,
                 "resumes": [{"debut": d, "fin": d + 600, "modele": "m", "resume": "ancien"} for d in (0, 600)]}
        self.ecrire(video, self.ANCIENNES)
        self.demandes, self.nouvelles, self.panne = [], 5, {}

    def ecrire(self, video, secondes):
        fiches = [{**fiche(conseil=f"ancien {s}"), "seconde": s, "vu": None} for s in secondes]
        for f in fiches:
            del f["minute"], f["a_revoir"]
        (self.notes / "videos/aaaaaaaaaaa.json").write_text(json.dumps({"video": video, "fiches": fiches}), encoding="utf-8")

    def http(self, url, cle=None, corps=None, delai=60):
        if not corps:
            return b'{"models": []}'
        e = corps["contents"][0]["parts"][0]["videoMetadata"]
        debut, fin = int(e["startOffset"][:-1]), int(e["endOffset"][:-1])
        self.demandes.append((debut, fin))
        if (debut, fin) in self.panne:
            r = self.panne[debut, fin]
            if isinstance(r, Exception):
                raise r
            return r
        fiches = [fiche(conseil=f"neuf {debut}", minute=coach.horodatage(debut + (fin - debut) * i // (self.nouvelles - 1)))
                  for i in range(self.nouvelles)]
        return test_coach.gemini_dit({"est_deadlock": True, "resume": "neuf", "fiches": fiches,
                                      "deroule": [{"minute": coach.horodatage(debut), "quoi": "vu"}]})

    def relire(self, minutes=9, video="aaaaaaaaaaa", voir=None):
        sortie, self.demandes = io.StringIO(), []
        with mock.patch.object(coach, "http", self.http), redirect_stdout(sortie):
            nuage.passage(self.notes, self.config, minutes, None if voir else video, voir)
        return sortie.getvalue()

    def conseils(self):
        return [f["conseil"] for f in self.lire("videos/aaaaaaaaaaa.json")["fiches"]]

    def test_remplace_tout_puis_ne_refait_rien(self):
        texte = self.relire()
        self.assertIn("de 0:00 à 10:00 : 3 -> 5", texte)
        self.assertIn("tout est relu", texte)
        self.assertEqual(self.conseils(), ["neuf 0"] * 5 + ["neuf 600"] * 5)  # aucune ancienne, aucune perdue au bord
        v = self.lire("videos/aaaaaaaaaaa.json")["video"]
        self.assertEqual([(r["debut"], r["fin"], r["resume"], len(r["deroule"])) for r in v["resumes"]],
                         [(0, 600, "neuf", 1), (600, 1200, "neuf", 1)])
        self.assertEqual((v["statut"], v["vu_jusqua"]), ("vue", 1200))
        self.assertEqual(self.lire("etat.json")["consommation"][0]["secondes"], 1200)
        avant = self.contenu()
        self.assertIn("tout est relu", self.relire())
        self.assertEqual((self.demandes, self.contenu()), ([], avant))

    def test_echec_garde_les_anciennes_et_reprend(self):
        self.panne = {(0, 600): erreur(400)}
        self.assertIn("en échec", self.relire())
        self.assertEqual(self.conseils(), ["ancien 10", "ancien 300", "ancien 599"] + ["neuf 600"] * 5)
        self.panne = {(0, 600): erreur(429)}
        self.assertIn("quota Gemini atteint", self.relire())
        self.panne = {}
        self.assertIn("tout est relu", self.relire())
        self.assertEqual(self.demandes, [(0, 600)])  # seulement ce qui manquait
        self.assertEqual(self.conseils(), ["neuf 0"] * 5 + ["neuf 600"] * 5)

    def test_passage_ordinaire_relit_d_abord(self):
        """Sans --relire aussi : une vidéo de la liste est relue avant que d'autres soient regardées."""
        self.config["videos"] = ["aaaaaaaaaaa", "bbbbbbbbbbb"]
        texte = self.relire(video=None)
        self.assertEqual(self.demandes[:2], [(0, 600), (600, 1200)])
        self.assertEqual(self.conseils(), ["neuf 0"] * 5 + ["neuf 600"] * 5)
        self.assertLess(texte.index("Je relis"), texte.index("Vidéos terminées"))

    def test_voir_une_seule_video(self):
        """--voir : ni relecture ni autre vidéo avant celle demandée."""
        self.config["videos"] = ["aaaaaaaaaaa", "bbbbbbbbbbb", "ccccccccccc"]
        self.relire(voir="ccccccccccc")
        self.assertTrue(self.demandes)
        self.assertEqual({v["id"] for v in self.lire("etat.json")["videos"] if v["vu_jusqua"]}, {"aaaaaaaaaaa", "ccccccccccc"})
        self.assertEqual(self.conseils(), [f"ancien {s}" for s in self.ANCIENNES])
        self.assertIn("déjà vue", self.relire(voir="ccccccccccc"))
        self.assertEqual(self.demandes, [])

    def test_moins_de_notes(self):
        """Une relecture moins riche ne remplace rien, et n'est pas refaite à chaque passage."""
        self.nouvelles = 2
        self.assertIn("les anciennes restent", self.relire())
        self.assertEqual(self.conseils(), [f"ancien {s}" for s in self.ANCIENNES])
        resumes = self.lire("videos/aaaaaaaaaaa.json")["video"]["resumes"]
        self.assertEqual([(r["resume"], len(r["deroule"])) for r in resumes], [("ancien", 1)] * 2)
        self.relire()
        self.assertEqual(self.demandes, [])

    def test_trop_long_recoupe_sans_rien_perdre(self):
        coupee = json.dumps({"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{"}]}}]}).encode()
        self.panne = {(0, 600): coupee, (300, 600): erreur(400)}
        self.relire()
        self.assertEqual(self.conseils()[:3], ["ancien 10", "ancien 300", "ancien 599"])  # une moitié en échec : rien ne change
        self.panne.pop((300, 600))
        self.assertIn("tout est relu", self.relire())
        self.assertEqual(self.conseils(), ["neuf 0"] * 5 + ["neuf 300"] * 5 + ["neuf 600"] * 5)
        self.assertEqual([(r["debut"], r["fin"]) for r in self.lire("videos/aaaaaaaaaaa.json")["video"]["resumes"]],
                         [(0, 300), (300, 600), (600, 1200)])

    def test_temps_et_minutes_du_jour(self):
        self.assertIn("durée maximale", self.relire(minutes=-1))
        self.config["limites"]["minutes_par_jour"] = 12
        self.assertIn("minutes du jour utilisées", self.relire())
        self.assertEqual(self.demandes, [(0, 600)])
        self.assertEqual(self.conseils()[-3:], ["ancien 600", "ancien 700", "ancien 1200"])

    def test_commande(self):
        for args, attendu in ((["--relire", "-lL1fJ9zhVw", "--minutes", "3"], (3, "-lL1fJ9zhVw", None)), (["--relire=abcdefghijk"], (9, "abcdefghijk", None)),
                              (["--relire", "https://youtu.be/abcdefghijk?t=3"], (9, "abcdefghijk", None)), ([], (9, None, None)),
                              (["--voir", "-lL1fJ9zhVw"], (9, None, "-lL1fJ9zhVw"))):
            with mock.patch.object(nuage, "passage") as p, mock.patch.object(nuage.traduction, "carnet_en_anglais") as anglais:
                self.assertEqual(nuage.principal(args), 0)
            anglais.assert_called_once()
            self.assertEqual(p.call_args.args[2:], attendu)
        with mock.patch("sys.stderr", io.StringIO()):
            for args in (["--relire", "court"], ["--relire"], ["--voir", "court"], ["--relire", "a" * 11, "--voir", "b" * 11]):
                with self.assertRaises(SystemExit):
                    nuage.principal(args)
            with mock.patch.object(nuage, "NOTES", self.notes), mock.patch.object(coach, "http", self.http), \
                    redirect_stdout(io.StringIO()):
                self.assertEqual(nuage.principal(["--relire", "zzzzzzzzzzz"]), 1)  # jamais regardée


class ReglesPubliees(unittest.TestCase):
    def test_lisibles_par_le_pc(self):
        for f in (nuage.NOTES / "regles").glob("*.json"):
            compagnon.regles_valides(f.read_bytes())


if __name__ == "__main__":
    unittest.main()
