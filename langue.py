"""L'anglais de la pop-up. La même façon de faire que interface/langue.js, qui traduit la page : un changement ici se fait aussi là-bas
(test_traduction.py les compare). Les textes sont dans interface/anglais/*.json."""
import functools
import json
import re
from pathlib import Path

ANGLAIS = Path(__file__).resolve().parent / "interface" / "anglais"
FICHIERS = "conseils", "page", "journal"
LANGUES = "fr", "en"
MOTS = ("le la les un une des du de et ou au aux en dans sur sous avec sans pour par pas plus moins ne ni que qui dont ton ta tes toi tu il ils elle elles on nous vous vos votre "
        "leur leurs son sa ses ce cet cette ces est sont mort morts partie parties chez contre puis aucun aucune").split()
FRANCAIS = re.compile(rf"[àâçéèêëîïôûùœ]|(?<![^\W\d_])(?:{'|'.join(MOTS)}|souls par|[ldnsjmt]')(?![^\W\d_])", re.I)
MINUSCULES = re.compile(r"(?<![^\W_])[^\W\d_A-ZÀ-ÖØ-Þ][^\W\d_A-ZÀ-ÖØ-ÞŒ]*")
PHRASES = re.compile(r"(?<=[.!?…]) (?=[A-ZÀ-Ý0-9«✗])")
NOMS_PROPRES = re.compile(r"I |I'|Guardian|Walker|Patron|Shrine|Mid Boss|Steam|Deadlock|Windows|Unlock|Violet|Paradox|Haze|Flow State|Still Life|Living Ink|Eternus|Sentinel|YouTube|[A-Z]{2}")


def propre(s):
    return re.sub(r"[\u00a0\u202f]", " ", s).replace("’", "'")


def nombres(s):
    s = re.sub(r"(\d) (?=\d{3}(?!\d))", r"\1,", s)
    return re.sub(r"(\d) %", r"\1%", re.sub(r"(\d),(?=\d{1,2}(?!\d))", r"\1.", s))


def avec_casse(modele, s):
    if modele[:1].isupper():
        return s[:1].upper() + s[1:]
    return s[:1].lower() + s[1:] if modele[:1].islower() and not NOMS_PROPRES.match(s) else s


class Dictionnaire:
    def __init__(self, dico):
        self.dico, self.exacts, self.motifs, self.faits = dico, {}, [], {}
        self.mots = {m for en in dico.values() for m in MINUSCULES.findall(en)}
        for fr, en in dico.items():
            cle = propre(fr).strip()
            morceaux = cle.split("{}")
            if len(morceaux) == 1:
                self.exacts[cle] = en
                autre = cle[:1].swapcase() + cle[1:]
                self.exacts.setdefault(autre, avec_casse(autre, en))
                continue
            premiere = morceaux[0][:1] if morceaux[0][:1].isalpha() else ""
            formes = [re.escape(m) for m in [morceaux[0][len(premiere):], *morceaux[1:]]]
            self.motifs.append((-len("".join(morceaux)), max(morceaux, key=len)[1:], en,
                                re.compile((f"[{premiere.lower()}{premiere.upper()}]" if premiere else "") + "(.*?)".join(formes), re.S)))
        self.motifs.sort(key=lambda m: m[0])

    def essayer(self, s, fond=0):
        """(le texte, vrai si tout a été compris)"""
        if not re.search(r"[^\W\d_]", s):
            return nombres(s), True
        if s in self.faits:
            return self.faits[s]
        r = self._essayer(s, fond)
        if r[1] or not fond:
            self.faits[s] = r
        return r

    def _essayer(self, s, fond):
        if s in self.exacts:
            return self.exacts[s], True
        mieux, phrases = None, PHRASES.split(s) if fond < 6 else []
        une = [self.morceau(p, fond + 1) for p in phrases] if len(phrases) > 1 else []
        if une and all(ok for _, ok in une):  # phrase par phrase d'abord : plus sûr, et bien plus rapide
            return " ".join(t for t, _ in une), True
        if fond < 6:
            for fixe, long, en, forme in self.motifs:
                if long not in s or not (m := forme.fullmatch(s)):
                    continue
                parties = [self.morceau(x, fond + 1) for x in m.groups()]
                r = avec_casse(s, re.sub(r"\{(\d)\}", lambda n: parties[int(n[1]) - 1][0] if int(n[1]) <= len(parties) else "", en)), all(ok for _, ok in parties)
                if r[1]:
                    return r
                mieux = mieux or (r if fixe <= -12 or fixe <= -4 and not any(map(FRANCAIS.search, m.groups())) else None)  # trop peu de mots sûrs : mieux vaut tout le français qu'un mélange
            if une and (not mieux or 2 * sum(ok for _, ok in une) >= len(une)):
                return " ".join(t for t, _ in une), False
        # Un « s » de pluriel, un nom de héros, ou des mots déjà anglais.
        if re.fullmatch("e?[sx]?", s) or not FRANCAIS.search(s) and self.mots.issuperset(MINUSCULES.findall(s)):
            return nombres(s), True
        return mieux or (s, False)

    def morceau(self, s, fond=0):
        avant, coeur, apres = re.fullmatch(r"(\s*)(.*?)(\s*)", s, re.S).groups()
        if not coeur:
            return s, True
        tete, dedans, queue = re.fullmatch(r"([,.:;(«\-–→←✗✓ ]*)(.*?)([,.:;)»… ]*)", coeur, re.S).groups()
        if "»" in queue and "«" not in tete:  # un titre qui finit par un mot entre guillemets garde les deux
            i = queue.rindex("»") + 1
            dedans, queue = dedans + queue[:i], queue[i:]
        autre, t, ok = dedans and dedans != coeur, None, False
        if not autre or coeur in self.exacts or dedans not in self.exacts:
            t, ok = self.essayer(coeur, fond)
        if not ok:
            if autre:
                u, bien = self.essayer(dedans, fond)
                if bien:
                    t, ok = tete.replace("« ", "“") + u + queue.replace(" »", "”").replace(" :", ":"), True
        return avant + t + apres, ok

    def traduire(self, s):
        if not isinstance(s, str) or not s:
            return s
        return re.sub(r"\b0 (game|kill|death|win|note|tip|video)\b", r"0 \1s", self.morceau(propre(s))[0])


def lire(*dossiers):
    """Les traductions livrées avec Unlock, complétées par celles d'autres dossiers (les conseils arrivés depuis Internet)."""
    dico = {}
    for d in filter(None, (ANGLAIS, *dossiers)):
        for nom in FICHIERS:
            try:
                dico |= valide((Path(d) / f"{nom}.json").read_bytes())
            except (OSError, ValueError):
                continue
    return dico


def valide(brut):
    """Des textes français et leur anglais, rien d'autre. Lève ValueError si le fichier a une autre forme."""
    dico = json.loads(brut)
    if not isinstance(dico, dict) or not all(isinstance(v, str) and v for v in dico.values()):
        raise ValueError("traductions invalides")
    return dico


@functools.lru_cache(2)
def livre(dossier=None):
    return Dictionnaire(lire(dossier))
