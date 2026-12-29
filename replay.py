"""Ce que seul le replay d'une partie sait : le coup qui t'a tué, ce qui t'a fait le plus mal, et ce que ta minimap montrait.

deadlock-api.com lit le replay et ne renvoie que les lignes demandées. Le même code sert au PC et au navigateur : ici, ni réseau, ni base.
Valve efface les replays au bout d'un mois environ (relevé le 29 décembre 2026) : sans eux, la partie garde les explications d'avant.
"""
import json

import analyse

GARDES = 29 * 86400       # secondes : au-delà, le replay n'existe presque jamais
CADENCE = 64              # tops par seconde du jeu
ENTITE = 0x3FFF           # le numéro d'un personnage, dans les identifiants du replay
FENETRE = 10              # secondes avant la mort où l'on compte les dégâts
CARTE = ("m_nEntIndex", "m_bVisibleOnMap")


def a_lire(bilan, maintenant):
    """Vrai si le replay peut encore apprendre quelque chose sur cette partie."""
    return bool(bilan.get("morts")) and "replay" not in bilan and bilan.get("equipe") in (0, 1) and maintenant - bilan["date"] < GARDES


def horloge(bilan, s):
    """La seconde du replay, qui continue de compter pendant les pauses, et l'écart qui peut rester : une à deux secondes, plus une par pause (vérifié sur 10 parties)."""
    avant = [d for t, d in bilan.get("pauses") or () if t <= s]
    return s + sum(avant), 2 + len(avant)


def demande(bilan):
    """Ce qu'on envoie à /matches/demo/query. Le numéro de la partie, et rien sur le joueur."""
    secondes = [(m, *horloge(bilan, m["seconde"])) for m in bilan["morts"]]
    pres = " or ".join(f"tick between {(s - FENETRE) * CADENCE} and {(s + ecart) * CADENCE}" for _, s, ecart in secondes)
    avant = sorted({s - analyse.RECUL + k for m, s, ecart in secondes if m.get("arrivee") for k in range(ecart)}) or [0]
    camp = f'"m_iTeamNum"={bilan["equipe"] + 2}'
    champs = ",".join(f'"m_vecFOWEntities__{c}" {c}' for c in CARTE)
    return {"match_id": bilan["id"], "format": "ndjson", "queries": [
        'select distinct "m_hHeroPawn" p,"m_PlayerDataGlobal__m_nHeroID" h,"m_iTeamNum" t from CCitadelPlayerController',
        f"select tick,entindex_victim v,entindex_attacker a,killer_ability_id k from HeroKilledEvent where {pres}",
        f"select tick,entindex_victim v,entindex_attacker a,ability_id k,health_lost d,victim_health_max m from DamageEvent where victim_class=1 and health_lost>0 and ({pres})",
        f"select tick,{champs} from CCitadelTeam where {camp} and tick in (select max(tick) from CCitadelTeam where {camp} and tick/{CADENCE} in ({','.join(map(str, avant))}) group by tick/{CADENCE})"]}


def numero(nom):
    """Le numéro que le jeu donne à un sort ou à un objet, d'après son nom interne (MurmurHash2)."""
    b, m, plein = nom.lower().encode(), 0x5BD1E995, 0xFFFFFFFF
    h, i = 0x31415926 ^ len(b), 0
    while len(b) - i >= 4:
        k = int.from_bytes(b[i:i + 4], "little") * m & plein
        h, i = h * m & plein ^ (k ^ k >> 24) * m & plein, i + 4
    if i < len(b):
        h = (h ^ int.from_bytes(b[i:], "little")) * m & plein
    h = (h ^ h >> 13) * m & plein
    return h ^ h >> 15


def lire(bilan, fichiers, noms, classes):
    """fichiers : les quatre réponses, dans l'ordre des questions. Renvoie une ligne par mort : {"final": [héros, nom interne], "pire": [héros, nom interne, dégâts, part de ta vie],
    "carte": [ennemis affichés, parmi ceux qui arrivaient]}. Ce qui n'est pas sûr n'y est pas."""
    joueurs, tues, coups, cartes = [[json.loads(l) for l in decompresser(f).decode().splitlines()] for f in fichiers]
    heros = {j["p"] & ENTITE: (noms.get(j["h"], "?"), j["t"]) for j in joueurs if j.get("p") and j.get("h")}
    camp, sorts = bilan["equipe"] + 2, {numero(c): c for c in classes}
    moi = next((e for e, h in heros.items() if h == (bilan["heros"], camp)), None)
    def ennemi(e):
        return heros[e][0] if e in heros and heros[e][1] != camp else None
    sortie = []
    for mort in bilan["morts"]:
        (s, ecart), l = horloge(bilan, mort["seconde"]), {}
        t = next((t for t in tues if t["v"] == moi and -1 <= t["tick"] / CADENCE - s <= ecart), None)
        if t:
            if ennemi(t.get("a")) and t.get("k") in sorts:
                l["final"] = [ennemi(t["a"]), sorts[t["k"]]]
            par_sort = {}
            recus = [c for c in coups if c["v"] == moi and t["tick"] - FENETRE * CADENCE <= c["tick"] <= t["tick"]]
            for c in recus:
                if ennemi(c.get("a")):
                    par_sort[c["a"], c.get("k")] = par_sort.get((c["a"], c.get("k")), 0) + c["d"]
            pire = max(par_sort, key=par_sort.get, default=None)
            vie = max((c.get("m") or 0 for c in recus), default=0)
            if pire and pire[1] in sorts and vie:
                l["pire"] = [ennemi(pire[0]), sorts[pire[1]], round(par_sort[pire]), min(100, round(100 * par_sort[pire] / vie))]
        voulu = (t["tick"] if t else 0) - analyse.RECUL * CADENCE
        carte = min(cartes, key=lambda c: abs(c["tick"] - voulu), default=None)
        if t and carte and mort.get("arrivee") and abs(carte["tick"] - voulu) <= 1.5 * CADENCE:
            entites, montres = ([v for k, v in carte.items() if k.lower().endswith(c)][0] for c in ("entindex", "visibleonmap"))
            eux = {ennemi(n >> 1 & ENTITE): v for n, v in zip(entites, montres) if ennemi(n >> 1 & ENTITE)}
            vus = {h for h, v in eux.items() if v}
            if len(eux) == 6:
                l["carte"] = [len(vus), len(vus & set(mort["arrivee"][5]))]
        sortie.append(l)
    return sortie


# ---------------------------------------------------------------- zstd
# Les réponses sont compressées en zstd, que ni Python 3.11 ni les navigateurs ne savent ouvrir. D'après la RFC 8878, sans dictionnaire.

LONGUEURS = ([*range(16), 16, 18, 20, 22, 24, 28, 32, 40, 48, 64, *(1 << n for n in range(7, 17))], [0] * 16 + [1, 1, 1, 1, 2, 2, 3, 3, 4, *range(6, 17)])
COPIES = ([*range(3, 35), 35, 37, 39, 41, 43, 47, 51, 59, 67, 83, 99, *((1 << n) + 3 for n in range(7, 17))], [0] * 32 + [1, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5, *range(7, 17)])
HABITUELLES = ((6, [4, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 1, 1, 1, 1, 1, -1, -1, -1, -1]),
               (5, [1, 1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, -1, -1, -1, -1, -1]),
               (6, [1, 4, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, -1, -1, -1, -1, -1, -1, -1]))


class Bits:
    """Se lit de la fin vers le début, comme zstd l'écrit."""
    def __init__(self, brut):
        self.n = int.from_bytes(brut, "little")
        self.reste = self.n.bit_length() - 1  # le premier 1 n'est qu'une borne
        self.brut = brut

    def lire(self, k):
        self.reste -= k
        if not k:
            return 0
        a = self.reste
        if a < 0:
            return (int.from_bytes(self.brut[:8], "little") & (1 << max(0, a + k)) - 1) << -a if a + k > 0 else 0
        return int.from_bytes(self.brut[a >> 3:(a + k + 7) >> 3], "little") >> (a & 7) & (1 << k) - 1


def frequences(b, i):
    """La table des fréquences écrite à partir de l'octet i : (précision, fréquences, octet suivant)."""
    n, p = int.from_bytes(b[i:i + 512], "little"), 4
    precision = (n & 15) + 5
    reste, l = (1 << precision) + 1, []
    while reste > 1:
        k = reste.bit_length()
        v, petit = n >> p & (1 << k) - 1, (1 << k) - 1 - reste
        if v & (1 << k - 1) - 1 < petit:
            v, p = v & (1 << k - 1) - 1, p + k - 1
        else:
            p += k
            if v >= 1 << k - 1:
                v -= petit
        l.append(v - 1)
        reste -= abs(v - 1)
        while v == 1:
            v = n >> p & 3
            l, p, v = l + [0] * v, p + 2, 1 if v == 3 else 0
    return precision, l, i + (p + 7 >> 3)


def table(precision, l):
    """La table de décodage : pour chaque état, (symbole, bits à lire, base du prochain état)."""
    taille = 1 << precision
    cases, haut, prochain = [0] * taille, taille - 1, {}
    for s, n in enumerate(l):
        if n == -1:
            cases[haut], haut = s, haut - 1
        prochain[s] = abs(n)
    place = 0
    for s, n in enumerate(l):
        for _ in range(max(0, n)):
            cases[place] = s
            place = place + (taille >> 1) + (taille >> 3) + 3 & taille - 1
            while place > haut:
                place = place + (taille >> 1) + (taille >> 3) + 3 & taille - 1
    sortie = []
    for s in cases:
        x = prochain[s]
        prochain[s] += 1
        k = precision + 1 - x.bit_length()
        sortie.append((s, k, (x << k) - taille))
    return precision, sortie


def huffman(b, i):
    """L'arbre des lettres : (longueur maximale, table), et l'octet suivant."""
    t, i = b[i], i + 1
    if t >= 128:
        poids = [b[i + j // 2] >> (0 if j % 2 else 4) & 15 for j in range(t - 127)]
        i += (t - 126) // 2
    else:
        precision, l, d = frequences(b, i)
        precision, etats = table(precision, l)
        f, i = Bits(b[d:i + t]), i + t
        x, y, poids = f.lire(precision), f.lire(precision), []
        while True:
            s, k, base = etats[x]
            poids.append(s)
            if f.reste < k:
                poids.append(etats[y][0])
                break
            x, y = y, base + f.lire(k)
    somme = sum(1 << p - 1 for p in poids if p)
    maxi = somme.bit_length()
    poids.append(((1 << maxi) - somme).bit_length())
    cases = []
    for p in range(1, maxi + 1):
        for s, q in enumerate(poids):
            if q == p:
                cases += [(s, maxi + 1 - p)] * (1 << p - 1)
    return (maxi, cases), i


def lettres(brut, nombre, arbre):
    maxi, cases = arbre
    f, sortie = Bits(brut), bytearray()
    a = f.reste
    # par paquets : relire un grand nombre à chaque lettre serait trop lent
    while len(sortie) < nombre:
        debut = max(0, (a >> 3) - 32)
        mot, base = int.from_bytes(brut[debut:(a >> 3) + 1], "little") << maxi, debut * 8 - maxi
        while len(sortie) < nombre and (a - maxi >= base + maxi or not debut):
            s, k = cases[mot >> a - maxi - base & (1 << maxi) - 1]
            sortie.append(s)
            a -= k
    return sortie


def bloc(b, etat, sortie):
    """Un bloc compressé : des lettres, puis des copies de ce qui précède."""
    genre, forme = b[0] & 3, b[0] >> 2 & 3
    if genre < 2:
        d = (1, 2, 1, 3)[forme]
        nombre = int.from_bytes(b[:d], "little") >> (4 if forme & 1 else 3)
        texte, i = (b[d:d + nombre], d + nombre) if genre == 0 else (b[d:d + 1] * nombre, d + 1)
    else:
        d, k = ((3, 10), (3, 10), (4, 14), (5, 18))[forme]
        n = int.from_bytes(b[:d], "little") >> 4
        nombre, i = n & (1 << k) - 1, d + (n >> k)
        if genre == 2:
            etat["arbre"], d = huffman(b, d)
        if forme:
            x, y, z = (int.from_bytes(b[d + j:d + j + 2], "little") for j in (0, 2, 4))
            d, part = d + 6, (nombre + 3) // 4
            bornes = [d, d + x, d + x + y, d + x + y + z, i]
            texte = b"".join(lettres(b[bornes[j]:bornes[j + 1]], part if j < 3 else nombre - 3 * part, etat["arbre"]) for j in range(4))
        else:
            texte = lettres(b[d:i], nombre, etat["arbre"])
    n, i = b[i], i + 1
    if n >= 255:
        n, i = int.from_bytes(b[i:i + 2], "little") + 0x7F00, i + 2
    elif n >= 128:
        n, i = (n - 128 << 8) + b[i], i + 1
    if not n:
        sortie += texte
        return
    modes, i = b[i], i + 1
    for j in range(3):
        mode = modes >> 6 - 2 * j & 3
        if mode == 0:
            etat[j] = table(*HABITUELLES[j])
        elif mode == 1:
            etat[j], i = (0, [(b[i], 0, 0)]), i + 1
        elif mode == 2:
            precision, l, i = frequences(b, i)
            etat[j] = table(precision, l)
    f, (tl, to, tc) = Bits(b[i:]), (etat[j] for j in range(3))
    x, y, z = (f.lire(t[0]) for t in (tl, to, tc))
    tl, to, tc, pris, recents = tl[1], to[1], tc[1], 0, etat["recents"]
    for reste in range(n - 1, -1, -1):
        (cl, kl, bl), (co, ko, bo), (cc, kc, bc) = tl[x], to[y], tc[z]
        recul = (1 << co) + f.lire(co)
        copie = COPIES[0][cc] + f.lire(COPIES[1][cc])
        seules = LONGUEURS[0][cl] + f.lire(LONGUEURS[1][cl])
        if recul > 3:
            recents[:] = recul - 3, recents[0], recents[1]
        else:
            j = recul - 1 + (not seules)
            v = recents[j] if j < 3 else recents[0] - 1
            if j:
                recents[:] = v, recents[0], recents[2 if j == 1 else 1]
        if reste:
            x, z, y = bl + f.lire(kl), bc + f.lire(kc), bo + f.lire(ko)
        sortie += texte[pris:pris + seules]
        pris, d = pris + seules, len(sortie) - recents[0]
        if d < 0:
            raise ValueError("copie avant le début")
        while copie > 0:
            morceau = sortie[d:d + copie]
            sortie += morceau
            copie -= len(morceau)
    sortie += texte[pris:]


def decompresser(b):
    b, i, sortie = bytes(b), 0, bytearray()
    while i < len(b):
        if b[i:i + 4] != b"\x28\xb5\x2f\xfd":
            raise ValueError("ce n'est pas du zstd")
        d, i = b[i + 4], i + 5
        seul = d >> 5 & 1
        i += (not seul) + (0, 1, 2, 4)[d & 3] + (seul, 2, 4, 8)[d >> 6]
        etat, dernier, trame = {"recents": [1, 4, 8]}, 0, bytearray()
        while not dernier:
            e, i = int.from_bytes(b[i:i + 3], "little"), i + 3
            dernier, genre, taille = e & 1, e >> 1 & 3, e >> 3
            if genre == 0:
                trame += b[i:i + taille]
            elif genre == 1:
                trame += b[i:i + 1] * taille
                taille = 1
            else:
                bloc(b[i:i + taille], etat, trame)
            i += taille
        i += 4 * (d >> 2 & 1)
        sortie += trame
    return bytes(sortie)
