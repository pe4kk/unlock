"""Ce que la page montre des parties : la liste, le détail, le profil et l'objectif. Ni réseau, ni base, ni Windows.

Le même code sert au compagnon sur PC et à la page publique, où il tourne dans le navigateur (telephone/chez-toi.js).
"""
import analyse
import decisions
import moteur
import pertinence
import recit

HISTORIQUE = 100          # parties analysées au premier lancement
RECENTES = 10             # celles dont la page reçoit tout de suite le détail


def a_analyser(historique):
    """Parties normales, terminées et comptées, de la plus ancienne à la plus récente."""
    bonnes = [m for m in historique or [] if m.get("match_id") and m.get("game_mode", 1) == 1
              and m.get("match_mode", 1) in (1, 4) and m.get("player_match_outcome", 1) in (1, 2)
              and not m.get("abandoned_time_s")]
    return [m["match_id"] for m in sorted(bonnes, key=lambda m: m.get("start_time") or 0)][-HISTORIQUE:]


def expliquer(faits, carte, sud, regles, deja, terrain):
    """Les erreurs d'une mort, l'endroit, et le conseil vidéo qui y répond. deja : conseils déjà donnés."""
    genre, lieu = moteur.situer(carte, sud, terrain) if sud is not None else (None, None)
    faits = {**faits, "lieu": genre}
    erreurs = moteur.points(faits)
    conseil = moteur.choisir(regles, faits, erreurs, deja)
    if conseil:
        deja.append(conseil["titre"])
    return {"lieu": lieu, "points": erreurs, "conseil": conseil,
            "tot": faits.get("seconde", 0) < analyse.FIN_DE_LANE}


def raconter_les_choix(moments, sud=None, terrain=None):
    """Ce que font les meilleurs n'est dit qu'une fois par genre : répété à chaque ligne, on ne le lit plus."""
    choix, dits = [], set()
    for m in moments:
        c = {k: v for k, v in m.items() if k != "plan"} | recit.raconter_choix(m)
        if m.get("plan"):
            c["carte"] = recit.carte_du_choix(m, sud, terrain)
        if m["genre"] in dits:
            c["conseil"] = c["conseil"].split(" Les meilleurs, dans ce cas")[0]
        dits.add(m["genre"])
        choix.append(c)
    return choix


def relire(bilan, regles, images, direct_vu=()):
    """Tout ce que la page montre d'une partie finie. Ce qui a été vu en direct est plus précis : on s'en sert."""
    deja, morts = [], []
    for m in bilan["morts"]:
        vus = next((d for d in direct_vu if abs(d["seconde"] - m["seconde"]) <= 4), {})
        faits = {**m["faits"], **{k: v for k, v in vus.items() if v is not None and not (m["faits"].get("verdict") and k in ("verdict", "allies", "ennemis", "chez_eux"))}, "heros": bilan["heros"],
                 "tueur": m["tueur"]}
        cadre = [*(min(1.02 - .15, max(.15 - .02, v)) for v in m["carte"]), .3] if m["carte"] else None
        morts.append({k: v for k, v in m.items() if k not in ("faits", "film")} | ({"cadre": cadre, "film": recit.monter(m.get("film"), cadre)} if cadre else {})
                     | expliquer(faits, m["carte"], bilan.get("sud"), regles, deja, images.get("terrain")))
    subis = bilan.get("degats_subis")
    if subis:
        classes = images.get("classes", {})
        subis = {**subis, "sources": [[h, *classes.get(n, [None, None]), d] for h, n, d in subis["sources"]]}
    return {**{k: v for k, v in bilan.items() if k not in ("chronique", "moments", "farm")}, "morts": morts, "degats_subis": subis, "revue": analyse.revue(bilan["mesures"]),
            "recit": recit.raconter(bilan, images.get("terrain")), "choix": raconter_les_choix(bilan.get("moments") or [], bilan.get("sud"), images.get("terrain")), "farm_lu": recit.raconter_farm(bilan)}


def resumer(bilan, suivis, derniere=None):
    """Une ligne de la liste des parties. Le détail se demande partie par partie, à /partie/<numéro>.json."""
    court = (recit.raconter(bilan, None) or {}).get("court", "") if bilan["comptee"] else "Non comptée"
    return {**{k: bilan[k] for k in ("id", "date", "heros", "victoire", "kda", "duree", "comptee")}, "mot": court,
            "mots_cles": pertinence.mots_cles(bilan), "pertinence": pertinence.noter(bilan, derniere, suivis)}


def farm(bilans=()):
    """L'onglet Farm : les repères des meilleurs, et tes moyennes par héros (3 parties au moins)."""
    if not decisions.MEILLEURS:
        return None
    joues = [b["heros"] for b in bilans]
    return {**decisions.MEILLEURS["farm"], "toi": {"tous": recit.farm_moyen(bilans), "nombre": len(joues),
            "heros": {h: {"nombre": joues.count(h), "farm": recit.farm_moyen([b for b in bilans if b["heros"] == h])} for h in dict.fromkeys(joues) if joues.count(h) >= 3}}}


def parties(bilans, regles, images, suivis, objectif, dernier, vus=None):
    """La part de l'état de la page qui dépend des parties. bilans : du plus ancien au plus récent."""
    comptees = [b for b in bilans if b["comptee"]]
    return {"parties": [relire(b, regles, images, (vus or {}).get(b["id"], ())) for b in bilans[::-1][:RECENTES]],
            "toutes": [resumer(b, suivis, bilans[-1]["date"]) for b in bilans[::-1]], "nombre": len(comptees),
            "farm": farm(comptees), "profil": analyse.profil(comptees), "objectif": objectif, "dernier": dernier,
            "suivi": analyse.suivre(comptees, objectif) if objectif else None, "pas": analyse.moyennes_des_pas(comptees)}
