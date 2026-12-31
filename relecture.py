"""Ce que la page montre des parties : la liste, le détail, le profil et l'objectif. Ni réseau, ni base, ni Windows.

Le même code sert au compagnon sur PC et à la page publique, où il tourne dans le navigateur (telephone/chez-toi.js).
"""
import collections
import math

import achats
import analyse
import decisions
import moteur
import pertinence
import recit
import replay

HISTORIQUE = 100          # parties analysées au premier lancement
HABITUDE = 10             # parties regardées pour dire qu'une erreur revient
RECENTES = 10             # celles dont la page reçoit tout de suite le détail


def a_analyser(historique):
    """Parties normales, terminées et comptées, de la plus ancienne à la plus récente."""
    bonnes = [m for m in historique or [] if m.get("match_id") and m.get("game_mode", 1) == 1
              and m.get("match_mode", 1) in (1, 4) and m.get("player_match_outcome", 1) in (1, 2)
              and not m.get("abandoned_time_s")]
    return [m["match_id"] for m in sorted(bonnes, key=lambda m: m.get("start_time") or 0)][-HISTORIQUE:]


STRUCTURE_RATEE = ("avance_perdue", "carte_ouverte")


def avec_les_waves(b):
    """Le bilan, une fois les waves lues dans le replay : une structure laissée n'est un reproche que si une de tes waves pouvait y être à temps. Sans replay, rien ne change."""
    if not b.get("waves"):
        return b
    arrivees, films = b["waves"]["arrivees"], b["waves"]["films"]
    impossible = lambda t: str(t) in arrivees and arrivees[str(t)] is None
    moments, rangs = [], {}
    for i, m in enumerate(b.get("moments") or []):
        t = str(m["t"])
        if m["genre"] in STRUCTURE_RATEE:
            if impossible(t):
                continue
            film = m["plan"]["film"]
            m = {**m, "wave": arrivees.get(t), "plan": {**m["plan"], "film": {**film, "sbires": films.get(t) or []}}}
            if m["wave"] and (la := next((o for o in m["occasions"] if o[2] == m["wave"][0] and o[4] == m["wave"][1]), None)):
                m["plan"]["cibles"] = [[la[0], la[1], la[2], la[4]]]
        rangs[i] = len(moments)
        moments.append(m)
    retires = sum(impossible(t) for t, _ in b.get("occasions") or ())
    fautes = b.get("fautes") and {s: n - retires * (s == "structure") for s, n in b["fautes"].items() if n - retires * (s == "structure") > 0}
    c, tenir = b.get("chronique"), b.get("tenir")
    if tenir:
        tenir = {**tenir, "structure": [x for x in tenir["structure"] if x[1] or not impossible(x[0])]}
    return {**{k: v for k, v in b.items() if k != "waves"}, "moments": moments, "fautes": fautes, "waves_lues": True, "tenir": tenir,
            "morts": [{k: rangs.get(v) if k == "choix" else v for k, v in m.items()} for m in b["morts"]],
            "chronique": c and {**c, "combats": [{**f, "occasions": []} if f.get("occasions") and impossible(f["fin"]) else f for f in c["combats"]]}}


def avec_les_sorts(b, classes):
    """Le bilan, avec dans chaque scène les sorts et les objets utilisés : [[seconde, héros, nom]]. Sans replay, rien ne change."""
    if not b.get("sorts"):
        return b
    def remplir(porteur):
        film = porteur and porteur.get("film")
        if not film:
            return porteur
        a, z = replay.etendue(film)
        return {**porteur, "film": {**film, "sorts": [[t, h, classes[n][0]] for t, h, n in b["sorts"] if a <= t <= z and n in classes]}}
    c = b.get("chronique")
    return {**b, "morts": [remplir(m) for m in b["morts"]], "moments": [{**m, "plan": remplir(m["plan"])} if m.get("plan") else m for m in b.get("moments") or []],
            "chronique": c and {**c, "combats": [remplir(f) for f in c["combats"]]}}


def avec_la_minimap(b):
    """Le bilan, avec dans chaque scène les ennemis que ta minimap ne montrait pas, et pour chaque combat combien elle en montrait au moment du choix. Sans replay, rien ne change."""
    if not b.get("minimap"):
        return b
    def remplir(porteur):
        film = porteur and porteur.get("film")
        if not film:
            return porteur
        a, z = replay.etendue(film)
        lues = [b["minimap"].get(str(s)) for s in range(a, z + 1, 2)]
        return {**porteur, "film": {**film, "caches": {h: "".join("-" if l is None else "01"[h in l] for l in lues) for h, qui, _ in film["joueurs"] if qui == "ennemi"}}}
    def choix(m):
        venus, t = (m.get("scene") or {}).get("venus"), m["t"]
        caches = next((b["minimap"][str(s)] for s in (t, t - 1, t + 1) if str(s) in b["minimap"]), None)
        return {**m, "plan": remplir(m.get("plan")), **({"minimap": [sum(h not in caches for h in venus), len(venus)]} if venus and caches is not None else {})}
    return {**b, "morts": [remplir(m) for m in b["morts"]], "moments": [choix(m) for m in b.get("moments") or []]}


def expliquer(faits, carte, sud, regles, deja, terrain, choix=None, perdue=False):
    """Les erreurs d'une mort, l'endroit, et le conseil vidéo qui y répond. deja : conseils déjà donnés. choix : la faute qui y mène, qui parle d'abord.
    perdue : la défaite tombe dans les secondes qui suivent. Défendre sa base jusqu'au bout n'appelle ni reproche ni conseil."""
    genre, lieu = moteur.situer(carte, sud, terrain) if sud is not None else (None, None)
    faits = {**faits, "lieu": genre}
    perdue = perdue and not choix and faits.get("verdict") != "evitable"
    erreurs = [] if perdue else moteur.points(faits)
    if choix:
        raison = (choix.get("raisons") or [None])[0] if choix["genre"] == "mauvais_combat" else {"blesse": "vies", "seul": "seul_a_moins"}[choix["cause"]] if choix["genre"] == "poursuite" else None
        if "nous" in choix:  # un seul compte par mort : celui du choix
            faits |= {"allies": choix["nous"] - 1, "ennemis": choix["eux"]}
        faits["raison"] = raison or choix["genre"]
        placement = {"isolee", "inferiorite"} | ({"morts"} if choix["genre"] == "poursuite" else set())  # le choix le dit déjà, avec son propre compte
        erreurs = [{"titre": choix["titre"], "texte": choix["conseil"], "mesure": recit.SUJET.get(raison or choix["genre"], "inferiorite")}, *(e for e in erreurs if e["mesure"] not in placement)][:moteur.POINTS]
    # Une mort échangée a rapporté : aucun conseil de position, qui dirait le contraire du verdict. Reste ce qui répond à une vraie erreur (souls, ult).
    muet = choix["genre"] == "combat_gache" if choix else perdue or faits.get("verdict") == "echangee" and not erreurs
    conseil = None if muet else moteur.choisir(regles, faits, erreurs, deja)
    if conseil:
        deja.append(conseil["titre"])
    return {"lieu": lieu, "points": erreurs, "conseil": conseil,
            "tot": faits.get("seconde", 0) < analyse.FIN_DE_LANE}


def raconter_les_choix(moments, sud=None, terrain=None):
    return [{k: v for k, v in m.items() if k != "plan"} | recit.raconter_choix(m) | ({"carte": recit.carte_du_choix(m, sud, terrain)} if m.get("plan") else {}) for m in moments]


def habitudes(bilan, bilans=()):
    """(les sujets de tes choix ratés, et dans combien de parties ; nombre de parties regardées ; dans combien les meilleurs les auraient, à durée égale). Les dix dernières comptées à cette date, celle-ci comprise :
    la consigne d'une ancienne partie ne change donc pas quand tu en joues de nouvelles."""
    avant = analyse.ranked_d_abord(sorted((avec_les_waves(b) for b in bilans if b["comptee"] and b["id"] != bilan["id"] and b["date"] <= bilan["date"]), key=lambda b: b["date"]), HABITUDE - 1)[-(HABITUDE - 1):]
    vues = [*avant, bilan]
    chez_eux = collections.Counter()
    for b in vues:
        for s, n in decisions.des_meilleurs((b.get("chronique") or {}).get("duree") or 0).items():
            chez_eux[s] += 1 - math.exp(-n)  # la chance d'en voir au moins une
    return collections.Counter(s for b in vues for s in {*(b.get("fautes") or ()), *(recit.sujet_du_choix(m) for m in b.get("moments") or [])} if s), len(vues), chez_eux


WAVE_INCONNUE = .3        # ce que pèse une structure laissée quand on ne sait pas si une wave pouvait y arriver : sur 14 reproches faits à des Eternus, 4 restent une fois la wave lue


def consignes(choix, morts, histoire, habitude=None, poche=None):
    """Quoi faire à la prochaine partie, de la meilleure consigne à la moins bonne : trois sujets différents au plus. La page n'en montre qu'une,
    et passe à la suivante si le joueur n'est pas d'accord. Un sujet pèse par ce qu'il a coûté ici, et par ce qui te sépare des meilleurs :
    de deux fois moins, s'ils le ratent plus souvent que toi, à trois fois plus."""
    fois, nombre, chez_eux = habitude or ({}, 1, {})
    sujets = {}
    for i, c in enumerate(choix):
        if (s := recit.sujet_du_choix(c)) and c.get("conseil"):
            sujets.setdefault(s, []).append(i)
    def poids(s):
        return sum(choix[i].get("note", 0) * (WAVE_INCONNUE if choix[i].get("genre") in STRUCTURE_RATEE and not choix[i].get("wave") else 1) for i in sujets[s]) * min(3, max(.5, (fois.get(s, 1) + 1) / (chez_eux.get(s, 1) + 1)))
    def en_consigne(s):
        i = max(sujets[s], key=lambda i: choix[i].get("note", 0))
        return {"sujet": s, "de": "choix", "phrase": recit.VARIANTES.get(choix[i].get("variante")) or recit.CONSIGNES[s], "choix": i, "mort": choix[i].get("mort"),
                "parties": [fois.get(s, 1), nombre, *([round(chez_eux[s])] if s in chez_eux else [])] if s != "execution" else None}
    liste = [en_consigne(s) for s in sorted(sujets, key=poids, reverse=True) if s != "execution"]
    n = next((n for n, m in enumerate(morts) if (m.get("verdict") or {}).get("genre") == "evitable" and m["points"]), None)
    if n is not None and not liste:
        point = morts[n]["points"][0]
        s = recit.SUJETS_DES_MESURES.get(point["mesure"])
        liste.append({"sujet": s or f"mort-{point['mesure']}", "de": "mort", "phrase": recit.CONSIGNES.get(s, point["texte"]), "choix": None, "mort": n, "parties": None})
    for l in (histoire or {}).get("lignes", ()):
        s = recit.SUJETS_DES_MESURES.get(l.get("mesure"))
        if l["nom"] == "À travailler" and l.get("mesure") and s not in [c["sujet"] for c in liste]:  # refusé une fois, un sujet ne revient pas sous un autre nom
            liste.append({"sujet": s or f"mesure-{l['mesure']}", "de": "mesure", "phrase": recit.CONSIGNES.get(s), "mesure": l["mesure"], "texte": l["texte"], "choix": None, "mort": None, "parties": None})
    if poche:  # trop de morts les poches pleines (achats.py) : après ce qui a coûté des combats
        liste.append(poche)
    if "execution" in sujets:  # y aller était bon : seulement faute de mieux
        liste.append(en_consigne("execution"))
    return liste[:3]


PERDUE = 30               # secondes : avant la fin d'une défaite, il n'y a souvent plus d'autre choix que de défendre
RAPPEL = 5                # parties : un rappel général ne revient pas avant


def rappel(bilan, bilans=()):
    """Perdre des combats à moins nombreux n'est pas une faute, mais le rappeler sert, de temps en temps : [nombre, instant, nous, eux] du pire, ou None.
    Même règle pour tous : deux combats de ce genre dans la partie, et pas de rappel dans les quatre précédentes."""
    avant = sorted((b for b in bilans if b["comptee"] and b["id"] != bilan["id"] and b["date"] <= bilan["date"]), key=lambda b: b["date"])
    depuis = RAPPEL
    for b in [*avant, bilan]:
        depuis += 1
        montre = len(b.get("risques") or ()) >= 2 and depuis >= RAPPEL
        depuis = 0 if montre else depuis
    return [len(bilan["risques"]), *max(bilan["risques"], key=lambda r: r[2] - r[1])] if montre else None


VERIFIABLES = {None: ("seul", "structure"), "toi_bas": ("vies",), "traine": ("vies",), "repars": ("seul",), "a_portee": ("structure",), "ouverte": ("structure",)}  # par variante de la consigne : la vie d'un allié ne se vérifie pas


def tenue(bilan, bilans, revoir):
    """La consigne de la partie d'avant, et les fois où cette partie-ci permettait de la suivre : {avant, faits: {sujet: [[instant, oui ou non]]}}, ou None.
    None aussi quand la situation ne s'est pas présentée, ou quand les données ne peuvent pas répondre : rien n'est dit.
    avant : de quoi choisir, comme la page l'a fait, la consigne montrée (la première que le joueur n'avait pas refusée). revoir : relire une partie."""
    tenir = bilan.get("tenir")
    precedentes = [b for b in bilans if b["comptee"] and b["id"] != bilan["id"] and b["date"] < bilan["date"]]
    if not bilan.get("comptee") or not tenir or not precedentes:
        return None
    faits = {s: list(l) for s, l in tenir.items()}
    for m in bilan["morts"]:  # une mort évitable est un choix raté : elle compte aussi
        if (m.get("verdict") or {}).get("genre") == "evitable" and m.get("choix") is None and all(abs(t - m["seconde"]) > 45 for t, ok in faits["seul"] if not ok):
            faits["seul"] = sorted([*faits["seul"], [m["seconde"], False]])
    if not any(faits.values()):
        return None
    p = max(precedentes, key=lambda b: b["date"])
    p = revoir(p)
    l = [{"sujet": c["sujet"], "phrase": c["phrase"], "mesure": c.get("mesure"), "choix": c["choix"],
          "verifiable": c["de"] == "choix" and c["sujet"] in VERIFIABLES.get(p["choix"][c["choix"]].get("variante"), ()) and bool(faits[c["sujet"]])} for c in p["essentiel"]["consignes"]]
    if not any(c["verifiable"] for c in l):
        return None
    return {"avant": {"id": p["id"], "heros": p["heros"], "mesures": p["mesures"], "essentiel": {"choix": p["essentiel"]["choix"], "consignes": l}, "choix": [{k: c.get(k) for k in ("genre", "bien", "note")} for c in p["choix"]]},
            "faits": {c["sujet"]: faits[c["sujet"]] for c in l if c["verifiable"]}}


def essentiel(choix, morts, histoire, habitude=None, poche=None):
    """Ce qu'il faut voir d'abord : {choix, mort, consignes}. La scène et la mort suivent la première consigne."""
    liste = consignes(choix, morts, histoire, habitude, poche)
    premiere = liste[0] if liste else {}
    i, n = premiere.get("choix"), premiere.get("mort")
    if i is None:
        i = max(range(len(choix)), key=lambda i: choix[i].get("note", 0), default=None)
    if n is None:
        n = next((n for n, m in enumerate(morts) if (m.get("verdict") or {}).get("genre") == "evitable"), None)
    return {"choix": i, "mort": n, "consignes": liste}


def sans_double(histoire, choix):
    """Le tournant et un choix montrent souvent la même scène : une seule carte, et un renvoi vers le choix."""
    for l in (histoire or {}).get("lignes", ()):
        t = (l.get("carte") or {}).get("t")
        i = next((i for i, c in enumerate(choix) if t is not None and c.get("carte") and abs(c["heure"] - t) <= 45), None)
        if i is not None:
            del l["carte"]
            l["choix"] = i
    return histoire


def relire(bilan, regles, images, direct_vu=(), bilans=(), suite=True):
    """Tout ce que la page montre d'une partie finie. Ce qui a été vu en direct est plus précis : on s'en sert. bilans : ses autres parties, pour savoir ce qui revient.
    suite : dire aussi si la consigne de la partie d'avant a été tenue."""
    classes = images.get("classes", {})
    bilan = avec_la_minimap(avec_les_sorts(avec_les_waves(bilan), classes))
    noms_des_objets, pouvoirs = {replay.numero(c): v for c, v in classes.items() if c.startswith("upgrade_")}, bilan.get("pouvoirs") or []
    achetes = achats.raconter(bilan, noms_des_objets) if bilan.get("comptee") else None
    a_montrer = {o[0] for o in achetes["manquent"]} | {o[1] for o in achetes["liste"]} if achetes else set()
    utilises = {n for *_, n in bilan.get("sorts") or ()}
    icones = {v[0]: v[1] for c, v in classes.items() if v[1] and (c in utilises or v[0] in a_montrer and c.startswith("upgrade_"))}
    deja, morts, choix = [], [], raconter_les_choix(bilan.get("moments") or [], bilan.get("sud"), images.get("terrain"))
    lus = bilan.get("replay") or []  # une ligne par mort, vide tant que le replay n'a pas été lu (replay.py)
    for rang, m in enumerate(bilan["morts"]):
        vus = next((d for d in direct_vu if abs(d["seconde"] - m["seconde"]) <= 4), {})
        faits = {**m["faits"], **{k: v for k, v in vus.items() if v is not None and not (m["faits"].get("verdict") and k in ("verdict", "allies", "ennemis", "chez_eux"))}, "heros": bilan["heros"],
                 "tueur": m["tueur"], **(pouvoirs[rang] if rang < len(pouvoirs) else {}),
                 "objets": [noms_des_objets[n][0] for t, n, vendu in (bilan.get("achats") or {}).get("liste") or () if n in noms_des_objets and t <= m["seconde"] and not (vendu and vendu < m["seconde"])]}
        cadre = [*(min(1.02 - .15, max(.15 - .02, v)) for v in m["carte"]), .3] if m["carte"] else None
        faute = choix[m["choix"]] if m.get("choix") is not None and not choix[m["choix"]]["bien"] else None
        morts.append({k: v for k, v in m.items() if k not in ("faits", "film", "coup", "arrivee")} | ({"cadre": cadre, "film": recit.monter(m.get("film"), cadre)} if cadre else {})
                     | expliquer(faits, m["carte"], bilan.get("sud"), regles, deja, images.get("terrain"), faute, not bilan.get("victoire", True) and ((bilan.get("chronique") or {}).get("duree") or math.inf) - m["seconde"] <= PERDUE))
        morts[-1]["constats"] = recit.constats(m, classes, lus[rang] if rang < len(lus) else None)
        if faute:
            faute["regle"] = morts[-1]["conseil"]  # un seul conseil pour la mort et pour le choix
    subis = bilan.get("degats_subis")
    if subis:
        subis = {**subis, "sources": [[h, *classes.get(n, [None, None]), d] for h, n, d in subis["sources"]]}
    rates, eux = sum((bilan.get("fautes") or {}).values()), sum(n * (WAVE_INCONNUE if s == "structure" and bilan.get("waves_lues") else 1) for s, n in decisions.des_meilleurs((bilan.get("chronique") or {}).get("duree") or 0).items())  # avec leurs waves, eux aussi en rateraient moins
    histoire, phases = sans_double(recit.raconter(bilan, images.get("terrain")), choix), recit.raconter_phases(bilan, choix, morts)
    pistes = histoire
    if histoire and bilan.get("fautes") is not None and not rates:  # aucun choix raté : rien à corriger, sauf une phase vraiment en retard
        histoire["lignes"] = [l for l in histoire["lignes"] if l["nom"] != "À travailler"]
        pistes = {"lignes": [{"nom": "À travailler", **l} for f in phases for l in f["moins"] if l.get("mesure")]}
    return {**{k: v for k, v in bilan.items() if k not in ("chronique", "moments", "fautes", "risques", "tenir", "farm", "replay", "waves", "sorts", "pouvoirs", "minimap", "achats", "equipe")}, "occasions": len(bilan.get("occasions") or ()), "replay": True if "replay" in bilan else None, "morts": morts, "degats_subis": subis, "revue": analyse.revue(bilan["mesures"]),
            "recit": histoire, "choix": choix, "rates": [rates, round(eux, 1)] if bilan.get("fautes") is not None and eux else None, "phases": phases, "rappel": rappel(bilan, bilans) if bilan.get("comptee") else None, "essentiel": essentiel(choix, morts, pistes, habitudes(bilan, bilans), achats.consigne(bilan) if bilan.get("comptee") else None), "farm_lu": recit.raconter_farm(bilan), "achats_lus": achetes, "icones": icones,
            "tenue": tenue(bilan, bilans, lambda b: relire(b, regles, images, (), bilans, False)) if suite else None}


def resumer(bilan, suivis, derniere=None):
    """Une ligne de la liste des parties. Le détail se demande partie par partie, à /partie/<numéro>.json."""
    bilan = avec_les_waves(bilan)
    court = (recit.raconter(bilan, None) or {}).get("court", "") if bilan["comptee"] else "Non comptée"
    return {**{k: bilan[k] for k in ("id", "date", "heros", "victoire", "kda", "duree", "comptee")}, "classee": bool(bilan.get("classee")), "mot": court,
            "mots_cles": (mots := pertinence.mots_cles(bilan)), "lecon": pertinence.lecon(mots), "pertinence": pertinence.noter(bilan, derniere, suivis)}


def farm(bilans=()):
    """L'onglet Farm : les repères des meilleurs, et tes moyennes par héros (3 parties au moins)."""
    if not decisions.MEILLEURS:
        return None
    joues = [b["heros"] for b in bilans]
    return {**{k: v for k, v in decisions.MEILLEURS["farm"].items() if k != "lane"}, "toi": {"tous": recit.farm_moyen(bilans), "nombre": len(joues),
            "heros": {h: {"nombre": joues.count(h), "farm": recit.farm_moyen([b for b in bilans if b["heros"] == h])} for h in dict.fromkeys(joues) if joues.count(h) >= 3}}}


def profils(comptees, suivis):
    """Le profil au choix : tes héros, tous les héros, ou un seul ; sur toutes les parties, ou sur les 20 dernières."""
    joues = collections.Counter(b["heros"] for b in comptees)
    siens, heros = analyse.des_siens(comptees, suivis)
    groupes = ([[" et ".join(heros), siens]] if len(heros) > 1 else []) + [[h, [b for b in comptees if b["heros"] == h]] for h, n in sorted(joues.items(), key=lambda x: (x[0] not in suivis, -x[1])) if n >= 5] + [["Tous les héros", comptees]]
    return [{"nom": nom, "periodes": [{"nombre": len(l[-n:]), "profil": analyse.profil(l[-n:])} for n in ((len(l), 20) if len(l) > 20 else (len(l),))]} for nom, l in groupes if l]


def parties(bilans, regles, images, suivis, objectif, dernier, vus=None):
    """La part de l'état de la page qui dépend des parties. bilans : du plus ancien au plus récent."""
    comptees = [b for b in bilans if b["comptee"]]
    regardees = analyse.ranked_d_abord(comptees)  # le profil et l'objectif
    siens, heros = analyse.des_siens(regardees, suivis)
    return {"ranked": len(regardees) if regardees is not comptees else 0, "parties": [relire(b, regles, images, (vus or {}).get(b["id"], ()), bilans) for b in bilans[::-1][:RECENTES]],
            "toutes": [resumer(b, suivis, bilans[-1]["date"]) for b in bilans[::-1]], "nombre": len(comptees),
            "farm": farm(comptees), "profil": analyse.profil(siens), "profil_de": heros, "profils": profils(regardees, suivis), "objectif": objectif, "dernier": dernier,
            "tendances": analyse.tendances(regardees),
            "suivi": analyse.suivre(comptees, objectif) if objectif else None, "pas": analyse.moyennes_des_pas(comptees)}
