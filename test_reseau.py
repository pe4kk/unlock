"""Un certificat refusé par Python, accepté ou non par Windows."""
import ssl
import subprocess
import unittest
import urllib.error
import urllib.request
from unittest import mock

import reseau

PERIME = urllib.error.URLError(ssl.SSLCertVerificationError("certificate has expired"))


class TestReseau(unittest.TestCase):
    def setUp(self):
        reseau.demandes.clear()
        reseau.racines.clear()

    def demander(self, reponses, windows=None, fois=1):
        """(ce que renvoie la dernière demande, les questions à Windows, les contextes du second essai)"""
        recu, contextes = None, []
        with mock.patch.object(urllib.request.HTTPSHandler, "https_open", autospec=True, side_effect=reponses) as essais, \
             mock.patch.object(ssl, "enum_certificates", lambda magasin: [], create=True), \
             mock.patch.object(reseau.subprocess, "run", side_effect=windows, return_value=mock.Mock(returncode=1, stdout=b"")) as run:
            https = reseau.Https()
            for _ in range(fois):
                try:
                    recu = https.https_open(urllib.request.Request("https://exemple.fr/prive?a=1"))
                except urllib.error.URLError as e:
                    recu = e
            contextes = [a.args[0]._context for a in essais.call_args_list]
        return recu, run.call_args_list, contextes

    def test_refuse_a_tort_on_reessaie(self):
        recu, questions, contextes = self.demander([PERIME, "ok"])
        self.assertEqual((recu, len(questions)), ("ok", 1))
        self.assertEqual(questions[0].kwargs["env"]["SITE"], "exemple.fr")  # l'adresse complète ne part pas
        self.assertTrue(contextes[1].check_hostname)
        self.assertEqual(contextes[1].verify_mode, ssl.CERT_REQUIRED)

    def test_vraiment_mauvais_reste_refuse(self):
        recu, questions, _ = self.demander([PERIME] * 6, fois=3)
        self.assertIs(recu, PERIME)
        self.assertEqual(len(questions), 1)  # pas une question à chaque demande

    def test_sans_powershell(self):
        for panne in (FileNotFoundError(), subprocess.TimeoutExpired("powershell", 45)):
            reseau.demandes.clear()
            self.assertEqual(self.demander([PERIME, "ok"], windows=panne)[0], "ok")

    def test_une_autre_panne_ne_lance_rien(self):
        panne = urllib.error.URLError(ConnectionRefusedError())
        self.assertEqual(self.demander([panne])[:2], (panne, []))

    def test_illisible(self):
        self.assertFalse(reseau.valable(b"pas un certificat"))


if __name__ == "__main__":
    unittest.main()
