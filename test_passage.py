"""Le passage quotidien, avec des vidéos, des conseils et des réponses inventés."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import coach
import passage


def note(conseil, seconde=65, importance=2, **plus):
    return {"seconde": seconde, "heros": "general", "theme": "lane", "importance": importance, "situation": "À 1:05, la wave arrive.",
            "conseil": conseil, "details": "Vu une fois. À copier : oui", "erreur": "Attendre.", "passage": "Vu : la wave.", **plus}


FAIT = {"id": "x", "fait": "Un Walker a deux attaques.", "certitude": "sûr", "patch": "2099-01-01", "apres_patchs": "confirmé", "verifie": "2099-01-01"}


class Passage(unittest.TestCase):
    def dossier(self, *notes, faits=(FAIT,), noms=frozenset(), patchs=(), touches=()):
        video = {"id": "aaaaaaaaaaa", "titre": "Une partie", "chaine": "Quelqu'un", "publiee": "2026-12-01", "resumes": [{"modele": "gemini-helium"}]}
        return passage.composer([(video, list(notes))], [{"nom": "lane", "regles": [{"titre": "Casser les caisses"}]}], list(faits), noms, list(patchs), list(touches))

    def test_aucune_note_ne_disparait(self):
        t = self.dossier(note("Pousse la wave."), note("Regarde le décor.", importance=1))
        grandes, petites = t.split("## Petites notes (1)")
        self.assertIn("Pousse la wave.", grandes)
        self.assertIn("Regarde le décor.", petites)
        self.assertNotIn("À copier", t)

    def test_conseils_faits_et_patchs(self):
        t = self.dossier(note("Pousse."), faits=[FAIT, {**FAIT, "apres_patchs": "à revérifier"}], patchs=["2099-01-02 - Crates: moins"], touches=["Lane : Casser les caisses"])
        self.assertIn("- C0 Casser les caisses", t)
        self.assertIn("- F0 (sûr) Un Walker", t)
        self.assertIn("- F1 (sûr, À REVÉRIFIER) Un Walker", t)
        self.assertIn("Conseils à relire : Lane : Casser les caisses", t)

    def test_un_nom_deforme(self):
        noms = {"Metal Skin", "Kinetic Carbine"}
        self.assertEqual(passage.noms_deformes(["Prends Metal Skinn. Achète Metal Skin, puis Kinetic Carbine."], noms), {"Metal Skinn": "Metal Skin"})

    def test_quand_s_arreter(self):
        for texte, attendu in (("Arrêt : vidéo déjà vue, ou inconnue", "suivante"), ("Arrêt : vidéos restantes en échec, à réessayer", "suivante"),
                               ("Arrêt : Gemini indisponible (503)", "attendre"), ("Arrêt : quota Gemini atteint (429)", "stop"),
                               ("Arrêt : clé Gemini absente ou refusée (400)", "stop"), ("Traceback", "stop")):
            self.assertEqual(passage.suite(texte), attendu, texte)

    def test_les_videos_dans_l_ordre(self):
        reponses = iter(["Arrêt : Gemini indisponible (503)", "Arrêt : vidéo déjà vue, ou inconnue", "Arrêt : quota Gemini atteint (429)"])
        vus, pauses = [], []
        with tempfile.TemporaryDirectory() as d, mock.patch.object(passage, "ICI", Path(d)), mock.patch("builtins.print"):
            (Path(d) / "notes").mkdir()
            (Path(d) / "notes/etat.json").write_text('{"videos": [{"id": "aaaaaaaaaaa", "statut": "vue"}, {"id": "bbbbbbbbbbb", "statut": "a_voir"}]}')
            (Path(d) / "config.toml").write_text("videos = [" + ",".join(f'"https://youtu.be/{x * 11}"' for x in "abcd") + "]")
            passage.regarder(60, lambda v, m: vus.append(v) or SimpleNamespace(stdout=next(reponses), stderr=""), pauses.append)
        self.assertEqual(vus, ["b" * 11, "b" * 11, "c" * 11])
        self.assertEqual(len(pauses), 1)

    def test_les_secrets(self):
        cle = "AIza" + "x" * 25
        self.assertEqual(len(passage.secrets(f"+ une clé {cle}\n- {cle}\n+ rien")), 1)
        self.assertEqual(len(passage.secrets("+ compte 7656119" + "0" * 10)), 1)

    def test_la_liste_de_la_page_privee(self):
        reponse = [{"type": "text", "text": '{"files": [{"path": "etat.json", "sha256": "ab"}]}'}]
        self.assertEqual(passage.trouver_liste(reponse), {"etat.json": "ab"})
        self.assertIsNone(passage.trouver_liste([{"text": "rien"}]))


class Envoi(unittest.TestCase):
    """Deux copies d'un dépôt : l'autre fil a envoyé avant nous."""
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)
        self.git(self.d, "init", "-q", "--bare", "-b", "main", "commun")
        for n in ("moi", "autre"):
            self.git(self.d, "clone", "-q", "commun", n)
            self.git(self.d / n, "config", "user.email", "x@example.org")
            self.git(self.d / n, "config", "user.name", "x")
        self.ecrire("autre", {"index.html": "1", "texte": "1"})
        self.git(self.d / "moi", "pull", "-q", "origin", "main")
        (self.d / "message").write_text("Notes")
        self.addCleanup(mock.patch.stopall)
        mock.patch.object(passage, "ICI", self.d / "moi").start()
        mock.patch.object(passage, "fin", lambda: passage.git("add", "-A") or True).start()
        mock.patch("builtins.print").start()

    def git(self, ou, *args):
        import subprocess
        return subprocess.run(["git", *args], cwd=ou, check=True, capture_output=True, text=True).stdout

    def ecrire(self, qui, fichiers):
        for n, t in fichiers.items():
            (self.d / qui / n).write_text(t)
        self.git(self.d / qui, "add", "-A")
        self.git(self.d / qui, "commit", "-qm", "x")
        self.git(self.d / qui, "push", "-q", "origin", "HEAD:main")

    def test_une_page_refaite_des_deux_cotes(self):
        self.ecrire("autre", {"index.html": "2", "plus": "2"})
        (self.d / "moi/index.html").write_text("3")
        self.assertTrue(passage.envoyer(str(self.d / "message")))
        self.assertEqual(self.git(self.d / "commun", "show", "main:index.html"), "3")
        self.assertEqual(self.git(self.d / "commun", "show", "main:plus"), "2")

    def test_les_memes_lignes(self):
        self.ecrire("autre", {"texte": "2"})
        (self.d / "moi/texte").write_text("3")
        self.assertFalse(passage.envoyer(str(self.d / "message")))
        self.assertEqual(self.git(self.d / "commun", "show", "main:texte"), "2")


if __name__ == "__main__":
    unittest.main()
