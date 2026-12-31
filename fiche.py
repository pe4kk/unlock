"""La fiche du jeu, à lire avant chaque analyse : notes/fiche.md, puis notes/fiche/heros.md, objets.md et lieux.md.

    python3 fiche.py    relit les fiches du jeu et les achats sur deadlock-api, puis réécrit les tableaux. À refaire après chaque patch.

notes/fiche.md vient de connaissances.json (connaissances.py l'écrit). Ici, seulement les tableaux que personne ne doit remplir à la main.
Deux sortes de colonnes, jamais mélangées : ce que le jeu écrit (vie, prix, places) et ce que les joueurs font (achats), qui change
avec les patchs et ne prouve pas qu'un choix fait gagner.
"""
import collections
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import coach
import connaissances
from compagnon import api

DOSSIER = connaissances.FICHIER.parent / "fiche"
DEPUIS, JUSQUA = 1796083200, 1797897600  # du 1er au 22 décembre 2026 : après le patch du 30/11, avant les objets gratuits du Broker
PERIODE, BADGE = "du 1er au 21 décembre 2026", 91  # Phantom et plus
METRE = .0254  # une unité du jeu est un pouce
SORTES = {"weapon": "arme", "spirit": "spirit", "vitality": "vitalité"}
CAMPS = {"weak": "petit", "medium": "moyen", "strong": "gros", "vault": "Sinner's Sacrifice"}
PLURIEL = {**CAMPS, "weak": "petits camps", "medium": "camps moyens", "strong": "gros camps"}


def filtre(heros=None):
    return f"min_average_badge={BADGE}&min_unix_timestamp={DEPUIS}&max_unix_timestamp={JUSQUA}" + (f"&hero_id={heros}" if heros else "")


def en_vente(objets):
    """Les objets du shop en partie normale : ni ceux de Street Brawl (niveau 5), ni ceux du Broker, qui n'ont pas de nom."""
    return [o for o in objets if o["type"] == "upgrade" and o.get("shopable") and not o.get("disabled") and o["item_tier"] < 5 and not o["name"].startswith("upgrade_")]


def nombre(x):
    return f"{float(x):g}".replace(".", ",")


def tableau(titres, lignes):
    return ["| " + " | ".join(titres) + " |", "|" + "---|" * len(titres)] + ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]


def heros(tous, objets, achats, premiers, parties):
    """achats[id] et premiers[id] : ce que renvoie deadlock-api pour ce héros."""
    vente, par_nom = {o["id"]: o for o in en_vente(objets)}, {o["class_name"]: o for o in objets}
    numero = {o["id"]: o["name"] for o in objets}
    jeu, choix = [], []
    for h in sorted(tous, key=lambda h: h["name"]):
        s = {k: v["value"] for k, v in h["starting_stats"].items()}
        sorts = [par_nom[h["items"][f"signature{n}"]] for n in range(1, 5)]
        recharge = lambda a: nombre(re.sub(r"[^\d.]", "", str(a["properties"]["AbilityCooldown"]["value"])) or 0)
        jeu.append([h["name"], s["max_health"], nombre(h["standard_level_up_upgrades"]["MODIFIER_VALUE_BASE_HEALTH_FROM_LEVEL"]), nombre(s["base_health_regen"]), nombre(s["max_move_speed"]), nombre(s["sprint_speed"]), s["stamina"],
                    ", ".join(a["name"] + (f" ({r} s)" if (r := recharge(a)) != "0" else " (sans recharge)") for a in sorts)])
        somme, pris = collections.Counter(), collections.Counter()
        for x in achats[h["id"]]:
            if o := vente.get(x["item_id"]):
                somme[o["item_slot_type"]] += x["matches"] * o["cost"]
                pris[o["name"]] += x["matches"]
        total, n = sum(somme.values()), parties[h["id"]]
        part = {k: round(100 * somme[k] / total) for k in SORTES}
        p = max((x for x in premiers[h["id"]] if x["ability_id"]), key=lambda x: x["matches"])
        tous_n = sum(x["matches"] for x in premiers[h["id"]])
        choix.append([h["name"], *part.values(), f"{numero[p['ability_id']]} ({100 * p['matches'] / tous_n:.0f} %)", ", ".join(f"{o} {100 * k / n:.0f}" for o, k in pris.most_common(6)), n])
    return "\n".join([
        "# Les héros", "", f"Écrit par `fiche.py`. Fiches du jeu au patch du {connaissances.DERNIER_PATCH}.", "",
        "## Ce que le jeu écrit", "", "Vie, régénération par seconde, vitesse et sprint (m/s) de départ. « Par boon » : la vie gagnée à chaque niveau. Sorts dans l'ordre 1 à 4, avec leur recharge de base, sans amélioration ni objet.", "",
        *tableau(["Héros", "Vie", "Par boon", "Régén.", "Vitesse", "Sprint", "Stamina", "Sorts"], jeu), "",
        "## Ce que les joueurs font", "",
        f"Une façon de jouer, pas une règle : Phantom et plus, {PERIODE}. À refaire après un gros patch. Un achat fréquent ne prouve pas qu'il fait gagner, et ces parts ne disent pas d'où viennent les dégâts.", "",
        "- Arme, spirit, vitalité : part des souls d'objets, en %. Un objet acheté puis revendu compte.", "- Premier sort au maximum : le plus courant, avec sa part des parties.", "- Objets : les six plus achetés, avec leur part des parties en %.", "",
        *tableau(["Héros", "Arme", "Spirit", "Vitalité", "Premier sort au maximum", "Objets les plus achetés", "Parties"], sorted(choix, key=lambda l: -l[1])), ""])


def effets(o):
    """Les chiffres que montre la boutique, dans leur ordre : « +12 % Bullet Resist »."""
    dit = []
    for section in o.get("tooltip_sections") or []:
        for bloc in section["section_attributes"]:
            for cle in dict.fromkeys(bloc.get("elevated_properties", []) + bloc.get("important_properties", []) + bloc.get("properties", [])):
                p = o["properties"].get(cle) or {}
                m = re.fullmatch(r"(-?[\d.]+)\s*(\D*)", str(p.get("value")))
                if not m or not float(m[1]) or not p.get("label"):
                    continue
                signe = "+" if "+" in (p.get("prefix") or "") or "sign" in (p.get("prefix") or "") and float(m[1]) > 0 else ""
                unite = m[2] or (p.get("postfix") or "")
                dit.append(f"{signe}{nombre(m[1])}{' ' + unite.strip() if unite.strip() else ''} {p['label']}")
    return dit


def objets_md(objets):
    par_nom, lignes = {o["class_name"]: o["name"] for o in objets}, []
    vente = sorted(en_vente(objets), key=lambda o: (list(SORTES).index(o["item_slot_type"]), o["cost"], o["name"]))
    for sorte, nom in SORTES.items():
        lignes += [f"## {nom.capitalize()}", "", *tableau(["Objet", "Prix", "Actif", "Vient de", "Chiffres"], [
            [o["name"], o["cost"], "oui" if o["is_active_item"] else "", ", ".join(par_nom.get(c, c) for c in o.get("component_items") or []), ", ".join(dict.fromkeys(effets(o)))]
            for o in vente if o["item_slot_type"] == sorte]), ""]
    return "\n".join(["# Les objets", "", f"Écrit par `fiche.py`, d'après les fiches du jeu au patch du {connaissances.DERNIER_PATCH}. {len(vente)} objets vendus en partie normale ; ceux de Street Brawl et du Broker n'y sont pas.", "",
                      "Les chiffres gardent les noms anglais de la boutique. Ils ne disent pas tout : une condition (« après 10 s sans dégât ») n'est écrite que dans le jeu. Qui achète quoi : `heros.md`.", "", *lignes])


def lieux(carte):
    metres = lambda p: [round(v * METRE) for v in p]
    cote = lambda y: "Hidden King" if y < -5 else "Archmother" if y > 5 else "milieu"
    # les lanes sont à environ -200, 0 et 200 m ; les bridge buffs, à 100 m, sont juste entre deux
    lane = lambda x: ("bleue (mid)" if abs(x) < 80 else ("jaune" if x < 0 else "verte") if abs(x) > 120 else "entre bleue et " + ("jaune" if x < 0 else "verte"))
    ligne = lambda nom, p: [nom, lane(p[0]), cote(p[1]), *p]
    camps = sorted(carte["neutral_camps"], key=lambda c: (list(CAMPS).index(c["kind"]), c["position"][0]))
    e = carte["entities"]
    seuls = [("Bridge buff", "bridge_buffs"), ("Unstable Rift", "unstable_rifts"), ("Apparition d'urne", "soul_urn_spawns"), ("Dépôt d'urne", "soul_urn_pads"), ("Téléporteur", "teleporters")]
    return "\n".join([
        "# Les lieux", "", f"Écrit par `fiche.py`, d'après la carte du jeu au patch du {connaissances.DERNIER_PATCH}.", "",
        "Positions en mètres depuis le centre de la carte : x va de la lane jaune (négatif) à la verte (positif), y de la base Hidden King (négatif) à celle d'Archmother (positif), z est la hauteur.",
        "La lane indiquée est la plus proche à vol d'oiseau : ça ne dit pas par où on y va.", "",
        "## Combien", "", *[f"- {n} {nom}" for nom, n in (("petites caisses", len(e["crates"])), ("grosses caisses", len(e["tough_crates"])), ("statues dorées", len(e["golden_statues"])), ("Healing Snacks", len(e["healing_snacks"])))],
        *[f"- {sum(c['kind'] == k for c in camps)} {nom}" for k, nom in PLURIEL.items()], "",
        "Tous ne sont pas là au même moment, et la carte ne dit pas si un point sert vraiment en partie.", "",
        "## Objectifs neutres et shops", "", *tableau(["Lieu", "Lane", "Côté", "x", "y", "z"], [ligne(nom, metres(x["position"])) for nom, cle in seuls for x in e[cle]] +
                                                 [ligne({"lane": "Shop de lane", "secret": "Shop secret", "base": "Shop de base"}[x["kind"]], metres(x["position"])) for x in e["shops"]]), "",
        "## Camps", "", *tableau(["Camp", "Lane", "Côté", "x", "y", "z", "Nom interne"], [ligne(CAMPS[c["kind"]], metres(c["position"])) + [c["name"]] for c in camps]), ""])


if __name__ == "__main__":
    coach.sorties_utf8()
    DOSSIER.mkdir(exist_ok=True)
    tous, objets = [h for h in api("/assets/heroes?only_active=true") if h.get("player_selectable") and not h.get("disabled")], api("/assets/items")
    parties = {x["hero_id"]: x["matches"] for x in api("/analytics/hero-stats?" + filtre())}
    with ThreadPoolExecutor(4) as ex:
        achats = dict(zip([h["id"] for h in tous], ex.map(lambda h: api("/analytics/item-stats?" + filtre(h["id"])), tous)))
        premiers = dict(zip([h["id"] for h in tous], ex.map(lambda h: api("/analytics/ability-max-first-stats?" + filtre(h["id"])), tous)))
    for nom, texte in (("heros", heros(tous, objets, achats, premiers, parties)), ("objets", objets_md(objets)), ("lieux", lieux(api("/assets/map")))):
        (DOSSIER / f"{nom}.md").write_text(texte, encoding="utf-8")
        print(f"notes/fiche/{nom}.md : {len(texte)} caractères")
