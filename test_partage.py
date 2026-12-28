import re, shutil, subprocess, unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent


class Partage(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node absent")
    def test_service(self):
        if subprocess.run(["node", "-e", "require('node:sqlite')"], capture_output=True).returncode:
            self.skipTest("Node sans SQLite")
        r = subprocess.run(["node", "--no-warnings", str(ICI / "partage/essai.mjs")], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_eteint_au_depart(self):
        """La page publique charge le partage avant les avis ; la page privée ne le charge pas."""
        import sys
        sys.path.insert(0, str(ICI / "telephone"))
        import construire
        self.assertNotIn("partage.js", construire.page())
        t = (ICI / "index.html").read_text("utf-8")
        self.assertLess(t.index("telephone/partage.js"), t.index("telephone/avis.js"))
        self.assertIn("if (!partage || partage.code) {", (ICI / "telephone/avis.js").read_text("utf-8"))
        self.assertRegex((ICI / "telephone/partage.js").read_text("utf-8"), re.compile(r'service: "(https://[\w.-]+)?"'))
