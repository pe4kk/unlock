"""Après un patch : quels conseils faut-il relire ?

    python3 patchs.py                    les lignes de patch qui touchent un conseil, depuis sa dernière relecture
    python3 patchs.py --patch 2026-11-29 un seul patch, sans tenir compte des relectures
    python3 patchs.py --relu 2026-12-22  après avoir tout relu et corrigé : note ce jour dans le champ « revu » de chaque conseil

Un conseil est touché quand une ligne du patch parle d'un héros, d'un objet, d'une compétence ou d'un élément du jeu qu'il cite.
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
    "healing bats": (r"\bhealing bats?\b", r"\b(healing (snacks?|bats?)|heal bats?)\b"),
    "camps": (r"\bcamps?\b", r"\b(haunts?|neutrals?|camps?|denizens?)\b"),
    "machines": (r"\bmachines?\b|Sinner", r"Sinner"),
    "Mid Boss": (r"Mid Boss|Rejuvenator", r"mid-?\s?boss|rejuv"),
    "Rift": (r"\bRifts?\b", r"\brifts?\b"),
    "Urn": (r"\bUrns?\b", r"\burn\b"),
    "Guardian": (r"\bGuardians?\b", r"\bguardians?\b|damage to objectives"),
    "Walker": (r"\bWalkers?\b", r"\bwalkers?\b|damage to objectives|objectives nearby"),
    "Shrine": (r"\bShrines?\b", r"\bshrines?\b"),
    "Patron": (r"\bPatron\b", r"\bpatron\b"),
    "bonus du pont": (r"bonus du pont|\bbuffs?\b", r"\b(bridge buffs?|power-?ups?)\b"),
    "orbes": (r"\borbes?\b", r"\b(soul orbs?|orbs?|den(y|ies|ied))\b"),
    "sbires": (r"\bsbires?\b", r"\btroopers?\b"),
    "retour après une mort": (r"réappar|temps de retour|morts pour longtemps", r"\brespawn time\b.*\b(player|hero)|\bextra respawn\b"),
    "zipline": (r"\bziplines?\b", r"\bzip ?-?lines?\b"),
    "parry": (r"\bparry|\bpare[rs]?\b", r"\bparr(y|ies|ied|ying)\b"),
    "stamina": (r"\bstamina\b|\bdash", r"\b(stamina|dash|air dash|dash-?jump)\b"),
    "slide": (r"\bslides?\b|\bgliss", r"\b(slid(e|es|ing))\b"),
    "Secret Shop": (r"Secret Shop", r"secret shop"),
}
QUI_ET_COMPETENCE = re.compile(r"^-+\s*([^:]{2,40}):\s*(?:(.{3,40}?)\s+-\s+)?")
SANS_EFFET = re.compile(r"\bFixed\b|\bSandbox\b|\bHUD\b|^-+\s*(Note:|Added an? .*(indicator|countdown|icon)|Hovering|Holding the)", re.I)  # réparations et affichage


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


def sujets(ligne, texte, heros=None):
    """Ce que cette ligne et ce conseil ont en commun. heros : celui de l'onglet, s'il y en a un."""
    if SANS_EFFET.search(ligne):
        return []
    m = QUI_ET_COMPETENCE.match(ligne)
    qui, competence = m.groups() if m else ("", None)
    # « Crates: … » et « Mid-Boss: … » parlent d'eux-mêmes ; « Warden: Stamina… » ne parle que de Warden.
    trouves = [nom for nom, (fr, en) in SUJETS.items() if re.search(en, qui or ligne, re.I) and re.search(fr, texte, re.I)]
    if competence and cite(competence, texte):
        trouves.append(competence)
    elif qui and cite(qui, texte) and (qui != heros or not competence):  # sur la page de Paradox, « Paradox: Time Wall » ne touche que les conseils sur Time Wall
        trouves.append(qui)
    return trouves


def chiffre_perime(ligne, texte):
    """L'ancien chiffre, s'il est encore écrit dans le conseil : « from 80 to 90 » et un conseil qui dit 80."""
    return next((n for n in re.findall(r"from [+-]?(\d+(?:\.\d+)?)", ligne) if float(n) > 3 and re.search(rf"(?<![\d,]){re.escape(n.replace('.', ','))}(?![\d,])", texte)), None)


def touches(onglets, patchs, un_seul=None):
    """[(onglet, conseil, [(jour du patch, ligne, sujets)])], pour les patchs sortis après la dernière relecture du conseil."""
    par_jour = sorted((date_du_patch(p), lignes(p.get("content"))) for p in patchs)
    sortie = []
    for o in onglets:
        for r in o["regles"]:
            texte, depuis = textes(r), r.get("revu") or r.get("date") or ""
            l = [(jour, x, s) for jour, xs in par_jour if (jour == un_seul if un_seul else jour > depuis) for x in xs if (s := sujets(x, texte, o["titre"] if o["heros"] else None))]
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
