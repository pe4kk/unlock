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
        reseau.visites.clear()

    def demander(self, reponses, curl=0, fois=1):
        """(ce que renvoie la dernière demande, les visites de curl)"""
        recu = None
        with mock.patch.object(urllib.request.HTTPSHandler, "https_open", side_effect=reponses), \
             mock.patch.object(reseau.subprocess, "run", side_effect=curl if isinstance(curl, Exception) else None,
                               return_value=mock.Mock(returncode=curl)) as run:
            https = reseau.Https()
            for _ in range(fois):
                try:
                    recu = https.https_open(urllib.request.Request("https://exemple.fr/prive?a=1"))
                except urllib.error.URLError as e:
                    recu = e
        return recu, [a.args[0] for a in run.call_args_list]

    def test_windows_accepte_on_reessaie(self):
        recu, visites = self.demander([PERIME, "ok"])
        self.assertEqual((recu, len(visites)), ("ok", 1))
        self.assertEqual(visites[0][-1], "https://exemple.fr/")  # l'adresse complète ne part pas

    def test_la_verification_n_est_jamais_coupee(self):
        recu, visites = self.demander([PERIME, "ok"], curl=60)
        self.assertIs(recu, PERIME)
        self.assertFalse({"-k", "--insecure", "--ssl-no-revoke"} & set(visites[0]))

    def test_une_seule_visite_pour_un_site_refuse(self):
        self.assertEqual(len(self.demander([PERIME] * 3, curl=60, fois=3)[1]), 1)

    def test_toujours_refuse_apres_la_visite(self):
        self.assertIs(self.demander([PERIME, PERIME])[0], PERIME)

    def test_sans_curl(self):
        for panne in (FileNotFoundError(), subprocess.TimeoutExpired("curl", 30)):
            reseau.visites.clear()
            self.assertIs(self.demander([PERIME], curl=panne)[0], PERIME)

    def test_une_autre_panne_ne_lance_rien(self):
        panne = urllib.error.URLError(ConnectionRefusedError())
        self.assertEqual(self.demander([panne]), (panne, []))


if __name__ == "__main__":
    unittest.main()
