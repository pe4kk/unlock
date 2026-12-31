"""Après un patch : quels conseils faut-il relire ?

    python3 patchs.py                    les lignes de patch qui touchent un conseil, depuis sa dernière relecture
    python3 patchs.py --patch 2026-11-29 un seul patch, sans tenir compte des relectures
    python3 patchs.py --relu 2026-12-22  après avoir tout relu et corrigé : note ce jour dans le champ « revu » de chaque conseil

Un conseil est touché quand un grand changement vise son sujet, ou quand une de ses phrases donne un chiffre du même genre.
C'est une liste à lire, pas un verdict : un changement de chiffre n'abîme souvent rien.
Les notes viennent de deadlock-api, qui recopie les nouvelles Steam. Rien n'en est gardé dans le dépôt.
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request

import coach
import regles

ADRESSE = "https://api.deadlock-api.com/v2/patches"
# Ce que le conseil dit en français, et ce que la ligne du patch dit en anglais.
SUJETS = {
    "caisses": (r"\bcaisses?\b", r"\b(crates?|breakables?)\b"),
    "statues": (r"\bstatues?\b", r"\b(statues?|golden goose)\b"),
    "healing bats": (r"\bhealing bats?\b", r"\b((healing|health) (snacks?|bats?)|heal bats?)\b"),
    "camps": (r"\bcamps?\b", r"\b(haunts?|neutrals?|camps?|denizens?)\b"),
    "machines": (r"\bmachines?\b|Sinner", r"Sinner"),
    "Mid Boss": (r"Mid Boss|Rejuvenator|\bcrista(l|ux)\b|\bdu boss\b", r"mid-?\s?boss|rejuv"),
    "Rift": (r"\bRifts?\b", r"\brifts?\b"),
    "Urn": (r"\bUrns?\b", r"\burn\b"),
    "Guardian": (r"\bGuardians?\b|\bstructures?\b|\bobjectifs?\b", r"\bguardians?\b|damage to objectives"),
    "Walker": (r"\bWalkers?\b|\bstructures?\b|\bobjectifs?\b", r"\bwalkers?\b|damage to objectives|objectives nearby"),
    "Shrine": (r"\bShrines?\b", r"\bshrines?\b"),
    "Patron": (r"\bPatron\b", r"\bpatron\b"),
    "bonus du pont": (r"bonus du pont|\bbuffs?\b", r"\b(bridge buffs?|power-?ups?)\b"),
    "orbes": (r"\borbes?\b", r"\b(soul orbs?|orbs?|den(y|ies|ied))\b"),
    "sbires": (r"\bsbires?\b", r"^(?!.*\bobjectives?\b).*\btroopers?\b"),
    "retour après une mort": (r"réappar|temps de retour|reviens plus tard|joueur le plus riche|es le plus riche", r"\brespawn time\b.*\b(player|hero)|\bextra respawn\b"),
    "zipline": (r"\bziplines?\b", r"\bzip ?-?lines?\b"),
    "parry": (r"\bparry|\bpare[rs]?\b", r"\bparr(y|ies|ied|ying)\b"),
    "stamina": (r"\bstamina\b|\bdash", r"\b(stamina|dash|air dash|dash-?jump)\b"),
    "slide": (r"\bslides?\b|\bgliss", r"\b(slid(e|es|ing))\b"),
    "Secret Shop": (r"Secret Shop", r"secret shop"),
}
SURNOMS = {"Living Ink": r"\bpein(s|ture|dre)\b", "Time Wall": r"\bton mur\b", "Pulse Grenade": r"\bbombes?\b", "Kinetic Carbine": r"\bCarbine\b", "Paradoxical Swap": r"\bSwap\b"}  # comment nos conseils les appellent
COURANTS = {"caisses", "camps", "Guardian", "Walker", "orbes", "sbires", "stamina", "Mid Boss", "zipline"}  # cités partout, en passant
QUI_ET_COMPETENCE = re.compile(r"^-+\s*([^:]{2,40}):\s*(?:(.{3,40}?)\s+-\s+)?")
SANS_EFFET = re.compile(r"\bFixed\b|\bSandbox\b|\bHUD\b|\btooltip\b|\bvisual change\b|performance improvements|\bnow shows\b|numbers next to them|^-+\s*(Note:|Added an? .*(indicator|countdown|icon)|Hovering|Holding the)", re.I)  # réparations et affichage


def lignes(contenu):
    """Les lignes d'une note de patch : tout ce qui commence par un tiret."""
    texte = re.sub(r"<[^>]+>", "\n", html.unescape(contenu or ""))
    return [x.strip() for x in texte.split("\n") if re.match(r"\s*-+\s*\S", x)]


def date_du_patch(p):
    """Le jour écrit dans le titre (« 11-29-2026 »), sinon celui de la publication."""
    m = re.search(r"\b(\d\d)-(\d\d)-(\d{4})\b", p.get("title") or "")
    return f"{m[3]}-{m[1]}-{m[2]}" if m else (p.get("pub_date") or "")[:10]


def textes(r):
    """Ce que le joueur lit. Pas les sources : leur titre cite souvent un héros sans rapport."""
    def tout(x):
        return x if isinstance(x, str) else " ".join(map(tout, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else ""
    return " ".join(tout(r.get(k)) for k in ("titre", "quoi_faire", "details", "erreur", "schema"))


def cite(nom, texte):
    return bool(re.search(rf"(?<!\w){re.escape(nom)}(?!\w)", texte))


def phrases(r):
    """(le titre, la consigne, les détails), phrase par phrase. Le titre et la consigne sont le cœur du conseil."""
    coupe = lambda x: [p for p in re.split(r"(?<=[.!?:;])\s+", x or "") if p]
    return [r["titre"]], coupe(r.get("quoi_faire")), coupe(r.get("details"))


# Ce que change la ligne, et comment une phrase française donne ce genre de chiffre.
GENRES = [
    (r"respawn", r"revien|réappar|repouss"),
    (r"cooldown|duration|timer|(?<!respawn )\btime\b", r"\d\s*(s|secondes?|min|minutes?)\b|\d+:\d\d"),
    (r"bount|souls?\b", r"\d\s*(000\s*)?souls\b"),
    (r"damage|dps|\bburn\b", r"\d\s*(% de )?(dégâts|points de vie|pv)\b|\d+\s*% (plus fort|de dégâts)"),
    (r"health|\bhp\b|\bheal|lifesteal|regen|barrier", r"\d\s*(% de ta vie|points de vie|pv)\b|rend \d"),
    (r"range|radius|distance|width", r"\d\s*(m|mètres)\b"),
    (r"speed|slow", r"\d+\s*% (de vitesse|plus vite)|\d\s*m/s"),
]


def grand_changement(ligne):
    """Un quart de plus ou de moins, ou une règle nouvelle : le geste conseillé peut changer, pas seulement le chiffre."""
    if m := re.search(r"\(~(\d+(?:\.\d+)?)%", ligne):  # l'effet réel, quand la ligne le donne
        return float(m[1]) >= 25
    m = re.search(r"from [+-]?(\d+(?:\.\d+)?)\S*(?: \+ [\d./a-z]+)? to [+-]?(\d+(?:\.\d+)?)", ligne)
    if m:
        avant, apres = float(m[1]), float(m[2])
        return abs(apres - avant) >= avant / 4
    m = re.search(r"by (\d+(?:\.\d+)?)\s?%", ligne)
    return float(m[1]) >= 25 if m else True


def sujets(ligne, r, heros=None):
    """Ce que cette ligne peut changer dans ce conseil. heros : celui de l'onglet, s'il y en a un.

    Citer un sujet ne suffit pas : presque tous les conseils parlent de sbires. Il faut l'un des trois :
    le changement est grand et vise le cœur du conseil (son titre, pour un mot que tous emploient comme sbires ou Walker) ; une phrase en donne un chiffre du même genre ;
    ou l'ancien chiffre y est encore."""
    if SANS_EFFET.search(ligne):
        return []
    m = QUI_ET_COMPETENCE.match(ligne)
    qui, competence = m.groups() if m else ("", None)
    # « Crates: … » et « Mid-Boss: … » parlent d'eux-mêmes ; « Warden: Stamina… » ne parle que de Warden.
    reperes = {nom: lambda p, fr=fr: re.search(fr, p, re.I) for nom, (fr, en) in SUJETS.items() if re.search(en, qui or ligne, re.I)}
    if competence:
        reperes[competence] = lambda p: cite(competence, p) or competence in SURNOMS and re.search(SURNOMS[competence], p, re.I)
    elif qui and qui != heros:  # la page d'un héros le cite partout : ses autres chiffres ne touchent que les phrases qui en parlent
        reperes[qui] = lambda p: cite(qui, p)
    if not reperes:
        return []
    titre, consigne, details = phrases(r)
    genres = [fr for en, fr in GENRES if re.search(en, ligne, re.I)]
    grand = grand_changement(ligne)
    return [nom for nom, parle in reperes.items()
            if grand and any(parle(p) for p in (titre if nom in COURANTS else titre + consigne))
            or any(parle(p) and (chiffre_perime(ligne, p) or any(re.search(g, p, re.I) for g in genres)) for p in (*titre, *consigne, *details))]


def chiffre_perime(ligne, texte):
    """L'ancien chiffre, s'il est encore écrit dans le conseil : « from 80 to 90 » et un conseil qui dit 80."""
    return next((n for n in re.findall(r"from [+-]?(\d+(?:\.\d+)?)", ligne) if float(n) > 3 and re.search(rf"(?<![\d,:]){re.escape(n.replace('.', ','))}(?![\d,:])", texte)), None)


def trop_tard(ligne, onglet):
    """« after 10m » : la lane est finie, ses conseils ne sont pas concernés."""
    m = re.search(r"\bafter (\d+)m\b", ligne)
    return bool(m and int(m[1]) >= 10 and onglet["nom"] == "lane")


def touches(onglets, patchs, un_seul=None):
    """[(onglet, conseil, [(jour, ligne, sujets)])] : les lignes sorties après la relecture du conseil, ou celles d'un seul jour."""
    par_jour = sorted((date_du_patch(p), lignes(p.get("content"))) for p in patchs)
    sortie = []
    for o in onglets:
        for r in o["regles"]:
            depuis = r.get("revu") or r.get("date") or ""
            l = [(jour, x, s) for jour, xs in par_jour if (jour == un_seul if un_seul else jour > depuis) for x in xs
                 if not trop_tard(x, o) and (s := sujets(x, r, o["titre"] if o["heros"] else None))]
            if l:
                sortie.append((o, r, l))
    return sortie


def telecharger():
    with urllib.request.urlopen(urllib.request.Request(ADRESSE, headers={"User-Agent": "Unlock"}), timeout=60) as r:
        return json.loads(r.read(20_000_000))


def principal(args):
    coach.sorties_utf8()
    if "--relu" in args:
        jour = dt.date.fromisoformat(args[args.index("--relu") + 1]).isoformat()
        for f in sorted(regles.DOSSIER.glob("*.json")):
            f.write_text(regles.ecrire([{**r, "revu": jour} for r in json.loads(f.read_text("utf-8"))]), encoding="utf-8")
        return print(f"Conseils relus jusqu'au patch du {jour}. Lancer regles.py.")
    un_seul = args[args.index("--patch") + 1] if "--patch" in args else None
    trouves = touches(regles.compagnon.onglets(regles.DOSSIER, coach.lire_toml(coach.ICI / "config.toml")["heros"]), telecharger(), un_seul)
    par_ligne = {}
    for o, r, l in trouves:
        for jour, ligne, s in l:
            vieux = chiffre_perime(ligne, textes(r))
            par_ligne.setdefault((jour, ligne), []).append(f"{o['titre']} : {r['titre']}" + (f"   <<< dit encore {vieux}" if vieux else ""))
    for (jour, ligne), l in sorted(par_ligne.items(), key=lambda x: (x[0][0], not any("<<<" in c for c in x[1]))):
        print(f"\n{jour}  {ligne.lstrip('- ')}", *(f"   {c}" for c in sorted(l, key=lambda c: "<<<" not in c)), sep="\n")
    print(f"\n{len(trouves)} conseils à relire." if trouves else "Aucun conseil touché depuis la dernière relecture.")


if __name__ == "__main__":
    principal(sys.argv[1:])
