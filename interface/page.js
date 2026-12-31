const $ = id => document.getElementById(id);
// Tout passe par textContent : aucun texte venu d'Internet n'est interprété comme du HTML.
function el(nom, classe, ...enfants) {
  const e = document.createElement(nom);
  if (classe) e.className = classe;
  // En français, « ! » ou « : » ne passe jamais seul à la ligne.
  e.append(...enfants.filter(x => x != null).map(x => typeof x === "string" ? x.replace(/ ([:!?;»%])/g, "\u00a0$1").replace(/« /g, "«\u00a0") : x));
  return e;
}
// Une image qui ne charge pas disparaît : le texte à côté suffit toujours.
function image(adresse, taille, classe, alt = "") {
  if (!adresse) return null;
  const i = el("img", classe);
  Object.assign(i, {alt, width: taille, height: taille, loading: "lazy", referrerPolicy: "no-referrer", src: adresse});
  i.onerror = () => i.remove();
  return i;
}
function bouton(classe, action, ...contenu) {
  const b = el("button", classe, ...contenu);
  b.type = "button"; b.onclick = action;
  return b;
}
const portrait = (heros, taille = 28) => image(etat.images?.heros?.[heros], taille, "portrait");
const nombre = n => Math.round(n).toLocaleString(LOCALE);
const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? "s" : ""}`;
const horloge = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
// Le jour de la semaine suffit pour les six derniers jours ; au-delà, il faut la date.
const jour = p => new Date(p.date * 1000).toLocaleString(LOCALE, Date.now() / 1000 - p.date < 6 * 86400 ? {weekday: "long", hour: "2-digit", minute: "2-digit"} : {weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit"});

// Les mots du jeu, expliqués au survol, au toucher et au clavier.
const LEXIQUE = {
  Walker: "La deuxième structure d'une lane, une grosse machine qui marche sur place", Guardian: "La première structure d'une lane",
  Shrine: "Les deux structures qui protègent le Patron, dans la base", Patron: "La structure finale : la détruire gagne la partie",
  Rejuvenator: "Le bonus d'équipe laissé par le Mid Boss", Urn: "L'urne : un objet à livrer pour gagner des souls en équipe",
  "Secret Shop": "Les deux shops cachés dans la jungle", "Mid Boss": "Le grand monstre au centre de la carte",
  wave: "Le groupe de sbires qui avance sur une lane", trade: "Un échange de dégâts avec le héros d'en face", dive: "Attaquer un héros sous sa propre structure", dash: "L'esquive rapide : elle coûte de la stamina",
  slide: "La glissade : accroupi en courant", deny: "Casser l'orbe d'un sbire pour priver l'autre de ses souls", denies: "Orbes de sbires cassées pour priver l'autre de ses souls",
  Rift: "Une faille qui s'ouvre à certains moments : les deux équipes se battent pour elle", "Hidden King": "L'une des deux équipes. Le jeu affiche la tienne en haut de l'écran", Archmother: "L'une des deux équipes. Le jeu affiche la tienne en haut de l'écran",
  "side lane": "Une lane sur le côté : York ou Greenwich", push: "Avancer sur une lane avec sa wave", stamina: "Les barres qui servent à dasher et à sauter en l'air", parry: "Le contre qui bloque un coup de mêlée",
  cooldown: "Le temps d'attente avant de relancer une compétence", spawn: "L'endroit où tu reviens en jeu", "healing bat": "La chauve-souris qui soigne quand on la tue",
};
const MOTS_DU_LEXIQUE = new RegExp(`(?<![\\p{L}\\d])((?:${Object.keys(LEXIQUE).sort((a, b) => b.length - a.length).join("|")})s?)(?![\\p{L}\\d])`, "u");
// La bulle reste dans l'écran, même pour un mot au bord.
function cadrerLaBulle(a) {
  const large = 22 + Math.min(280, innerWidth * .6, 9 * a.dataset.sens.length), x = a.getClientRects()[0]?.left ?? 0;
  a.style.setProperty("--decale", `${Math.min(0, innerWidth - 10 - large - x)}px`);
}
function riche(texte) {
  const morceaux = traduire(texte).split(MOTS_DU_LEXIQUE), vus = new Set();
  return morceaux.map((m, i) => {
    if (i % 2 === 0) return m;
    if (vus.has(m)) return m;
    vus.add(m);
    const a = el("abbr", "", m), sens = LEXIQUE[m] ?? LEXIQUE[m.slice(0, -1)];
    a.dataset.sens = sens; a.tabIndex = 0; a.setAttribute("aria-label", `${m} : ${sens}`); a.onpointerenter = a.onfocus = () => cadrerLaBulle(a); return a;
  });
}

const fois = n => `${n} fois`;
const AXES = {  // les points suivis sur 20 parties (analyse.SUIVIES)
  caisses9: {but: (a, b) => `Passe de ${a} à ${b} souls de caisses à 9 min`,
    conseil: "Après 3 min, dès que ta wave est poussée, pars aux caisses et reviens pour la suivante."},
  jungle9: {but: (a, b) => `Passe de ${a} à ${b} souls de jungle à 9 min`,
    conseil: "Dès 2 min, quand ta wave est poussée, prends le petit camp le plus proche et reviens pour la suivante."},
  souls9: {but: (a, b) => `Passe de ${a} à ${b} souls à 9 min`,
    conseil: "Tue d'abord ta wave et prends ses orbes, puis va aux caisses ou au petit camp avant la wave suivante."},
  souls20: {but: (a, b) => `Passe de ${a} à ${b} souls à 20 min`,
    conseil: "Entre deux combats, prends une wave, puis le camp le plus proche."},
};
const butDe = o => AXES[o.axe].but(nombre(o.depart), nombre(o.cible));
const MESURES = {
  structures: "Dégâts aux structures", degats: "Dégâts aux héros", morts: "Morts",
  isolee: "Morts seul en zone ennemie", inferiorite: "Morts seul chez eux, contre plusieurs", enchainee: "Morts à peine revenu",
  participation: "Participation aux kills", souls20: "Souls à 20 min",
  souls9: "Souls à 9 min, sur ta lane", sbires9: "Sbires tués à 9 min, sur ta lane", morts9: "Morts avant 9 min",
  caisses9: "Souls des caisses à 9 min", jungle9: "Souls de jungle à 9 min", structures9: "Dégâts aux structures à 9 min",
};
const EN_LANE = ["souls9", "sbires9", "morts9", "caisses9", "jungle9", "structures9"];  // comparées aux adversaires de la lane
const face = k => EN_LANE.includes(k) ? "tes adversaires" : "tes coéquipiers";
const PAR_THEME = {
  lane: EN_LANE, macro: ["structures", "souls20", "isolee", "enchainee"], combat: ["degats", "participation", "inferiorite"],
};
const valeur = (k, v) => k === "participation" ? `${Math.round(v)} %` : v >= 100 ? nombre(v)
  : v.toLocaleString(LOCALE, {maximumFractionDigits: 1});

let etat = {onglets: []}, ouvert = "parties", retour = null;
const contexte = (heros, icones) => ({sorts: etat.images?.competences, terrain: etat.terrain, portraits: etat.images?.heros, heros, icones});
const monHeros = () => etat.parties?.[0]?.heros ?? etat.attendus?.[0];

// ---------------------------------------------------------------- petits éléments

// Deux barres comparées : toi, puis la référence.
function comparaison(k, [moi, ref], nom = MESURES[k], qui = face(k)) {
  const max = Math.max(moi, ref) || 1;
  const barre = (v, classe, mot) => {
    const i = el("i", classe); i.style.width = `${Math.max(1, 100 * v / max)}%`;
    return el("div", "barre", el("span", "", mot), el("span", "piste", i), el("b", "", valeur(k, v)));
  };
  return el("div", "comparaison", nom ? el("h4", "", nom) : null, barre(moi, "toi", "Toi"), barre(ref, "eux", qui.replace("tes ", "").replace(/^./, c => c.toUpperCase())));
}
function plier(id, titre, ...contenu) {
  const d = el("details", "pli", el("summary", "", titre), ...contenu);
  d.dataset.id = id;
  return d;
}
// Mène au conseil exact, le montre, et permet de revenir où on était.
function versConseil(onglet, ancien, texte) {
  const titre = trouver({onglet, titre: ancien})?.titre ?? ancien;
  const b = bouton("lien", () => {
    const freres = [...document.querySelectorAll("[data-vers]")].filter(x => x.dataset.vers === titre);
    if (onglet !== ouvert) retour = {ouvert, y: scrollY, titre, rang: freres.indexOf(b)};
    if (filtre() && !passe(trouver({onglet, titre}) ?? {})) { toutMontrer(); if (onglet === ouvert) ouvrir(onglet); }  // le filtre le cacherait
    aller(onglet);
    const c = [...document.querySelectorAll("#conseils [data-titre]")].find(c => c.dataset.titre === titre);
    if (c) {
      for (let d = c; d; d = d.parentElement?.closest("details")) d.open = true;
      c.classList.add("montre"); c.scrollIntoView({block: "start", behavior: "instant"});
      (c.querySelector("summary") ?? c).focus({preventScroll: true});
      setTimeout(() => c.classList.remove("montre"), 2500);
    }
  }, texte ?? titre);
  b.dataset.vers = titre;
  return b;
}
function trouver(conseil) {
  return etat.onglets.find(o => o.nom === conseil?.onglet)?.regles.find(r => r.titre === conseil.titre || r.anciens?.includes(conseil.titre));  // un conseil réécrit garde ses anciens titres
}

// ---------------------------------------------------------------- objectif

const SERIE = 20;  // comme analyse.SERIE
// Vingt cases, une par partie jouée depuis le départ.
function suiviDesParties(d) {
  const n = d.suivi.apres.length, suivi = el("div", "suivi", ...Array.from({length: SERIE}, (_, i) => el("i", i < n ? "ok" : "")));
  suivi.setAttribute("role", "img"); suivi.setAttribute("aria-label", `${n} parties jouées sur ${SERIE}`);
  return suivi;
}
const BILANS = {
  "1": (a, b) => ["bien", `De ${a} à ${b} en 20 parties : c'est mieux, et le hasard n'explique sans doute pas cet écart.`],
  "0": (a, b) => ["", `De ${a} à ${b} en 20 parties : pareil qu'avant, ou un écart trop petit pour en être sûr.`],
  "-1": (a, b) => ["mal", `De ${a} à ${b} en 20 parties : c'est moins bien qu'avant.`],
};
function objectif(d) {
  const o = d.objectif, bloc = [];
  if (d.dernier) {
    const [classe, texte] = BILANS[d.dernier.sens](nombre(d.dernier.depart), nombre(d.dernier.moyenne));
    bloc.push(el("p", "sur", "Ton point précédent"), el("p", `resultat ${classe}`, el("b", "", MESURES[d.dernier.axe]), el("br", ""), el("span", "", texte)));
  }
  if (!o) {
    return [...bloc, el("p", "sur", "Ton point à travailler"), el("p", "but", d.nombre >= 10 ? "Rien de net à corriger, continue comme ça" : "Il arrive après 10 parties analysées"),
      el("p", "", d.nombre >= 10 ? "Tes souls sont proches de celles des joueurs Eternus. Je continue de regarder tes prochaines parties."
        : "Avant, je ne connais pas assez ton niveau de départ.")];
  }
  const n = d.suivi.apres.length, lien = lienPour(o.axe, monHeros()), repere = d.tendances?.[o.axe]?.eternus;
  return [...bloc, el("p", "sur", "Ton point à travailler, sur 20 parties"), el("p", "but", butDe(o)), el("p", "", el("span", "", AXES[o.axe].conseil), " ", repere ? el("span", "", `Les joueurs Eternus sont vers ${nombre(10 * Math.round(repere / 10))}.`) : null), lien ? el("p", "", "Comment faire : ", lien) : null,
    el("div", "avancee", suiviDesParties(d), el("span", "", n ? `${n} sur 20, moyenne ${nombre(d.suivi.moyenne)}` : "Ça commence à ta prochaine partie"))];
}
// Le point suivi, partie après partie : avant le départ, puis depuis. La place des parties à jouer reste vide.
function progres(d) {
  const o = d.objectif;
  if (!o || !d.suivi?.avant?.length) return null;
  const avant = d.suivi.avant.slice(-SERIE), apres = d.suivi.apres, petit = innerWidth < 700;
  const W = petit ? 360 : 760, H = petit ? 210 : 200, g = 50, r = petit ? 12 : 16, total = avant.length + SERIE, max = Math.max(o.cible, ...avant.map(p => p[1]), ...apres.map(p => p[1])) * 1.08, bas = Math.min(o.depart, ...avant.map(p => p[1]), ...apres.map(p => p[1])), min = bas > max * .4 ? bas * .92 : 0;
  const X = i => g + 8 + (W - g - r - 16) * i / (total - 1), Y = v => 26 + (H - 56) * (1 - (v - min) / (max - min)), milieu = (X(avant.length - 1) + X(avant.length)) / 2;
  const s = trait("svg", {viewBox: `0 0 ${W} ${H}`, class: "courbe", role: "img", "aria-label": `${MESURES[o.axe]}, partie après partie : départ ${nombre(o.depart)}, cible ${nombre(o.cible)}`});
  const pas = [1, 2, 2.5, 5].flatMap(x => [10, 100, 1000, 10000].map(k => x * k)).sort((a, b) => a - b).find(x => (max - min) / x <= 4);
  for (let v = Math.ceil(min / pas) * pas; v <= max; v += pas) s.append(trait("line", {x1: g, x2: W - r, y1: Y(v), y2: Y(v), class: "grille"}), texteSvg(nombre(v), g - 8, Y(v) + 4, {"text-anchor": "end", class: "axe"}));
  const niveau = (v, a, b, couleur, tirets) => trait("line", {x1: a, x2: b, y1: Y(v), y2: Y(v), stroke: couleur, "stroke-width": 2, ...(tirets ? {"stroke-dasharray": "6 5"} : {})});
  s.append(trait("line", {x1: milieu, x2: milieu, y1: 20, y2: H - 28, class: "grille"}), niveau(o.depart, g, milieu, "var(--doux)"), niveau(o.cible, milieu, W - r, "var(--or)", true));
  if (apres.length) s.append(niveau(d.suivi.moyenne, milieu, X(avant.length + apres.length - 1) + 6, "var(--or)"));
  for (const [l, i0, couleur] of [[avant, 0, "var(--doux)"], [apres, avant.length, "var(--or)"]]) l.forEach(([quand, v], i) => {
    const c = trait("circle", {cx: X(i0 + i), cy: Y(v), r: 4, fill: couleur, ...(i0 ? {} : {"fill-opacity": .6})}); c.append(trait("title", {}, `${jour({date: quand})} : ${nombre(v)}`)); s.append(c); });
  s.append(texteSvg(`Cible ${nombre(o.cible)}`, W - r, Y(o.cible) - 8, {"text-anchor": "end", class: "axe fort"}), texteSvg(`Avant : ${nombre(o.depart)}`, g, 14, {"text-anchor": "start", class: "axe"}), texteSvg("Tes 20 parties", W - r, H - 8, {"text-anchor": "end", class: "axe"}), texteSvg("Tes parties d'avant", g, H - 8, {"text-anchor": "start", class: "axe"}));
  return el("section", "tuile large", el("h3", "", MESURES[o.axe]), el("p", "note", "Un point par partie. Je donne le bilan à la vingtième, car quelques parties ne suffisent pas pour conclure."), el("div", "graphique", s));
}
// Les 20 dernières parties contre celles d'avant, pour chaque point que l'on peut suivre.
const SENS = {"1": ["bien", "En hausse"], "0": ["", "Pas de vrai changement"], "-1": ["mal", "En baisse"]};
function petiteCourbe(l) {
  const W = 200, H = 44, v = l.points.map(p => p[1]), min = Math.min(...v), max = Math.max(...v, min + 1), X = i => 5 + (W - 10) * i / (v.length - 1), Y = x => 6 + (H - 12) * (1 - (x - min) / (max - min));
  const s = trait("svg", {viewBox: `0 0 ${W} ${H}`, class: "petite-courbe", "aria-hidden": "true"});
  s.append(trait("polyline", {points: v.map((x, i) => `${X(i)},${Y(x)}`).join(" "), fill: "none", stroke: "var(--or)", "stroke-width": 2, "stroke-linejoin": "round"}), trait("circle", {cx: X(v.length - 1), cy: Y(v.at(-1)), r: 4, fill: "var(--or)"}));
  return s;
}
function tendances(d) {
  const T = Object.entries(d.tendances ?? {});
  if (!T.length) return null;
  const compare = T.some(([, l]) => l.sens != null), bouge = n => T.filter(([, l]) => l.sens === n).map(([k]) => el("li", "", MESURES[k]));
  const ligne = ([k, l]) => {
    const [classe, mot] = l.sens == null ? ["", "Pas assez de parties avant pour comparer"] : SENS[l.sens], suivi = d.objectif?.axe === k;
    const choisir = window.suivreUnPoint && !suivi ? bouton("second", e => { e.currentTarget.disabled = true; e.currentTarget.textContent = "C'est noté"; window.suivreUnPoint(k); }, "Suivre ce point") : null;
    choisir?.setAttribute("aria-label", `Suivre ce point : ${MESURES[k]}`);
    return el("li", "", el("h4", "", MESURES[k]), petiteCourbe(l), el("p", "chiffres", el("b", "", nombre(l.moi)), l.avant != null ? el("small", "", `Avant : ${nombre(l.avant)}`) : null, l.eternus ? el("small", "", `Eternus : ${nombre(l.eternus)}`) : null), el("p", classe, mot), suivi ? el("p", "or", "Ton point à travailler") : choisir);
  };
  const dit = !compare ? "Il faut 30 parties pour voir une tendance." : bouge(1).length ? "Tu progresses :" : bouge(-1).length ? "Ça baisse :" : "Rien n'a vraiment bougé sur tes 20 dernières parties.";
  return el("section", "tuile large tendances", el("h3", "", "Tes tendances"), el("p", "", dit), compare && (bouge(1).length || bouge(-1).length) ? el("ul", "", ...(bouge(1).length ? bouge(1) : bouge(-1))) : null,
    d.objectif && !d.objectif.voulu ? el("p", "", "Là où tu es le plus loin des joueurs Eternus : ", el("b", "", MESURES[d.objectif.axe])) : null, el("ol", "", ...T.map(ligne)),
    plier("tendances", "D'où viennent ces chiffres", el("p", "note", "Tes 20 dernières parties, comparées aux 40 d'avant au plus. Chaque héros farme plus ou moins vite : tout est ramené à un héros moyen."), el("p", "note", "Ces quatre chiffres sont ceux qui séparent le mieux les joueurs Eternus des autres. Le nombre de morts, lui, est à peu près le même à tous les niveaux. Cela ne prouve pas que ces chiffres font gagner : ils ont aussi plus de souls parce qu'ils jouent mieux partout."), window.suivreUnPoint ? el("p", "note", "Choisir un autre point remet le compte des 20 parties à zéro.") : null));
}

// ---------------------------------------------------------------- morts

const tourner = (p, v) => p.sud === false ? 1 - v : v;  // ta base est toujours dessinée en bas
const camp = p => p.sud === false ? 1 : 0;  // l'équipe 0 a sa base en bas de la carte
// Une mort, avec les joueurs autour, à rejouer.
function carteDUneMort(p, m) {
  if (!m?.carte || !m.autour?.length) return null;
  const largeur = .3, [cx, cy] = m.carte.map(v => Math.min(1.02 - largeur / 2, Math.max(largeur / 2 - .02, v)));
  const s = scene({vue: [cx, cy, largeur], hauteur: 360, legende: `Ta mort à ${m.temps}, avec les joueurs autour`,
    pions: [...m.autour.map(([h, allie, x, y]) => [allie ? "allie" : "ennemi", x, y, h, .8]), ["toi", ...m.carte, p.heros, .9]]}, {...contexte(p.heros), equipe: camp(p)});
  const rejeu = m.film ? rejouer({film: m.film, vue: m.cadre, depart: m.seconde, figee: s, fond: {}}, {...contexte(p.heros, p.icones), equipe: camp(p)}, horloge) : [s];
  return el("figure", "carte", ...rejeu);
}
// Toutes les morts sur la vraie carte : le portrait de qui t'a tué, numéroté. Des morts au même endroit partagent une épingle.
function carteDesMorts(p, choisir) {
  const vues = [];
  p.morts.forEach((m, i) => {
    if (!m.carte) return;
    const [x, y] = m.carte.map(v => tourner(p, v)), v = vues.find(v => Math.hypot(v.x - x, v.y - y) < .06);
    if (v) v.liste.push(i); else vues.push({m, x, y, liste: [i]});
  });
  const vraies = vues.map(v => [v.x, v.y]);
  if (!vues.length) return null;
  for (let i = 0; i < 12; i++) {  // les épingles ne se cachent ni entre elles, ni le nom des bases
    ecarter(vues, .125);
    for (const v of vues) { if (Math.abs(v.x - (v.y > .5 ? .4405 : .5595)) < .15) v.y = Math.min(.86, Math.max(.14, v.y)); v.x = Math.min(.94, Math.max(.06, v.x)); }
  }
  const s = scene({vue: [.5, .5, 1], hauteur: 360, legende: "Carte de tes morts, numérotées dans l'ordre",
    textes: [[.4405, .965, "TA BASE", "allie"], [.5595, .055, "LEUR BASE", "ennemi"]].map(([x, y, ...t]) => [tourner(p, x), tourner(p, y) + (p.sud === false ? -.02 : 0), ...t])},
  {...contexte(p.heros), equipe: camp(p)});
  for (const [k, v] of vues.entries()) {
    const X = v.x * L, Y = v.y * L, [vx, vy] = vraies[k], mot = v.liste.map(i => i + 1).join(" · "), large = 15 + 3.6 * mot.length;
    const g = trait("g", {class: "epingle"}, trait("title", {}, v.liste.map(i => `${i + 1}. ${p.morts[i].temps}, tué par ${p.morts[i].tueur}`).join("\n")));
    if (Math.hypot(v.x - vx, v.y - vy) > .02) g.append(trait("line", {x1: X, y1: Y, x2: vx * L, y2: vy * L, stroke: "#fff", "stroke-width": 1.5}), trait("circle", {cx: vx * L, cy: vy * L, r: 3, fill: "#fff"}));
    g.append(trait("circle", {cx: X, cy: Y, r: 25, fill: "transparent"}), trait("rect", {x: X - 18, y: Y - 18, width: 36, height: 36, rx: 6, fill: "#4a6067", stroke: COULEURS.ennemi, "stroke-width": 2.5}));  // le cercle invisible : la zone à toucher
    const i = vignetteSvg(etat.images?.heros?.[v.m.tueur], X, Y, 33); if (i) g.append(i);
    g.append(trait("rect", {x: X + 14 - large / 2, y: Y - 25, width: large, height: 17, rx: 8.5, fill: COULEURS.toi}), texteSvg(mot, X + 14, Y - 12, {class: "t nuit"}));
    let tour = 0;
    g.addEventListener("click", () => choisir(v.liste[tour++ % v.liste.length]));
    s.append(g);
  }
  return el("figure", "carte", s, el("figcaption", "", el("span", "", "Touche une mort pour revoir la scène.")));
}
// La cause qui revient dans une partie, et le conseil le plus donné pour elle.
function revient(liste) {
  // Après la partie, le même compte que le profil : m.erreurs. En direct, la première cause de chaque mort.
  const places = ["isolee", "inferiorite", "enchainee"], causes = m => m.erreurs ? [...m.erreurs, ...m.points.map(cause).filter(k => !places.includes(k))] : m.points.slice(0, 1).map(cause);
  const de = k => liste.filter(m => causes(m).includes(k));
  const k = [...new Set(liste.flatMap(causes))].filter(k => COMPTEUR[k]).sort((a, b) => de(b).length - de(a).length)[0];
  if (!k || de(k).length < 2) return null;
  const donnes = de(k).map(m => m.conseil).filter(Boolean), fois = c => donnes.filter(x => x.titre === c.titre).length;
  return {n: de(k).length, mot: COMPTEUR[k], conseil: donnes.sort((a, b) => fois(b) - fois(a))[0]};
}
// Rouge : la mort pouvait s'éviter. C'est le seul cas, et le même mot que dans « Tes choix ».
function constat(m) {
  const v = m.verdict, [premier] = m.points;
  if (v?.genre === "evitable") return el("span", "constat mal", `${premier?.titre ?? "Pouvait s'éviter"}${v.rapporte ? `, mais elle rapporte ${v.gagne?.length ? compter(v.gagne) : pluriel(v.kills, "kill")}` : ""}`);
  if (v?.genre === "echangee") return el("span", "constat bien", v.kills && v.kills >= v.perdus ? `Échangée contre ${pluriel(v.kills, "kill")}` : `Pendant ce temps : ${compter(v.gagne)}`);
  if (v?.genre === "ensemble") return el("span", "constat", m.choix != null && premier ? premier.titre : "Combat perdu à plusieurs");
  if (m.tot) return el("span", "constat", "Début de lane : non comptée");
  return el("span", v || !premier ? "constat" : "constat mal", premier?.titre ?? "Rien à te reprocher ici");  // pendant la partie, il n'y a pas encore de verdict
}
const compter = noms => [...new Set(noms)].map(n => `${noms.filter(x => x === n).length} ${n}`).join(", ");
// Mourir n'est pas toujours une erreur : on sépare ce qui pouvait s'éviter du reste.
function tri(p) {
  const n = g => p.morts.filter(m => m.verdict?.genre === g).length, reste = p.morts.filter(m => !m.verdict).length;
  if (p.morts.length < 2 || !p.comptee) return null;
  const [e, c, i, v] = ["echangee", "ensemble", "indecise", "evitable"].map(n);
  return el("p", "tri", el("b", "", `${p.morts.length} morts : `), ...[[v, "évitable", "mal"], [e, "échangée", "bien"], [c, `perdue${c > 1 ? "s" : ""} à plusieurs`, ""], [i, "sans rien à te reprocher", ""], [reste, `en début de lane, non comptée${reste > 1 ? "s" : ""}`, ""]].filter(x => x[0])
    .map(([k, mot, ton]) => el("span", `constat ${ton}`, `${k} ${mot}${k > 1 && ton ? "s" : ""}`)));
}
// Le conseil vidéo, après ce que le replay a vu et qui l'amène (moteur.pourquoi).
const leConseil = c => c ? el("p", "", ...(c.pourquoi ? [...riche(c.pourquoi), " "] : []), "Le conseil : ", versConseil(c.onglet, c.titre)) : null;
// Ce que dit une mort : la cause, et un seul conseil. Le même que dans « Tes choix » quand un choix y mène.
function explication(p, m) {
  const [premier, ...autres] = m.points;
  return [premier ? el("p", "", ...riche(premier.texte)) : null, Object.assign(el("p", "constats", ...riche(m.constats ?? "")), {hidden: !m.constats, mort: m.seconde}),
    autres.length ? el("p", "note", `Aussi : ${autres.map(q => q.titre[0].toLowerCase() + q.titre.slice(1)).join(", ")}.`) : null,
    leConseil(m.conseil),
    m.choix != null && p.choix?.[m.choix]?.carte ? el("p", "", bouton("lien", () => versChoix(m.choix, false), "Voir ce moment dans tes choix")) : null].filter(Boolean);
}
function morts(p) {
  if (!p.morts.length) return el("p", "vide", "Aucune mort dans cette partie.");
  const place = el("div", "place"), liste = el("ol", "morts"), choisir = i => montrer(liste.children[i].classList.contains("choisie") ? null : i);
  const montrer = choisie => {
    const b = liste.children[choisie]?.querySelector(".ouvre"), avant = b?.getBoundingClientRect().top;
    [...liste.children].forEach((e, i) => {
      e.classList.toggle("choisie", i === choisie); e.querySelector(".ouvre").setAttribute("aria-expanded", i === choisie);
      e.querySelector(".ici").replaceChildren(...(i === choisie && etroit() ? [carteDUneMort(p, p.morts[i])].filter(Boolean) : []));  // au téléphone, la carte s'ouvre sous la mort touchée
    });
    const seule = choisie != null && !etroit() && carteDUneMort(p, p.morts[choisie]);
    place.replaceChildren(...(seule ? [seule, bouton("lien", () => montrer(null), "Voir toutes tes morts")] : [carteDesMorts(p, i => { montrer(i); if (etroit()) liste.children[i].scrollIntoView({block: "start"}); })].filter(Boolean)));
    if (b?.isConnected && avant > 0) scrollBy({top: b.getBoundingClientRect().top - avant, behavior: "instant"});  // la mort touchée ne bouge pas sous le doigt
  };
  p.morts.forEach((m, i) => {
    liste.append(el("li", "", bouton("ouvre", () => choisir(i), el("span", "numero", String(i + 1)), portrait(m.tueur, 40), el("span", "", el("b", "", `${m.temps}, ${m.tueur}`), el("small", "", m.lieu ?? "")), constat(m)),
      el("div", "plus", el("div", "ici"), ...explication(p, m))));
  });
  montrer(null);
  return el("div", "deux", place, liste);
}
// Le replay dit quel coup t'a tué et ce que montrait ta minimap. Il se lit en quelques minutes, une fois par partie : la page s'affiche tout de suite, et ces phrases arrivent ensuite.
const REPLAYS = new Map();  // ceux demandés depuis l'ouverture de la page
function attendreLeReplay(p) {
  if (typeof lireLeReplay !== "function" || p.replay != null || p.inventee || !p.morts.length && !p.occasions || Date.now() / 1000 - p.date > 29 * 86400) return null;
  const mot = el("p", "note replay", p.occasions ? "Je lis le replay pour savoir quel coup t'a tué, et si tes waves pouvaient arriver aux structures. Cela prend quelques minutes, tu peux continuer." : "Je lis le replay pour savoir quel coup t'a tué. Cela prend quelques minutes, tu peux continuer.");
  mot.setAttribute("role", "status");
  if (!REPLAYS.has(p.id)) REPLAYS.set(p.id, Promise.resolve(lireLeReplay(p.id)).catch(() => null));
  REPLAYS.get(p.id).then(neuve => {
    if (!neuve) return mot.remove();
    PARTIES[p.id] = neuve;
    if (etat?.parties) etat.parties = etat.parties.map(q => q.id === p.id ? neuve : q);
    for (const c of $("p-morts")?.querySelectorAll(".constats") ?? []) {
      const texte = neuve.morts.find(m => m.seconde === c.mort)?.constats;
      c.replaceChildren(...riche(texte ?? "")); c.hidden = !texte;
    }
    const jugement = p => JSON.stringify([p.choix, p.essentiel, p.recit], (k, v) => k === "sorts" ? undefined : v), change = jugement(neuve) !== jugement(p), sorts = JSON.stringify(neuve).includes('"sorts":[[');
    mot.textContent = change ? "Replay lu : le détail de chaque mort est complété, et tes choix ont été revus avec la place des waves." : sorts ? "Replay lu : le détail de chaque mort est complété, et les scènes montrent les sorts lancés." : "Replay lu : le détail de chaque mort est complété.";
    if (change || sorts) mot.append(" ", bouton("lien", () => { $("partie").replaceChildren(...pageDePartie(neuve)); enHaut(0); }, "Voir la partie à jour"));
  });
  return mot;
}
// La rubrique « Tes morts » : le compte, ce qui revient, puis chaque mort.
function mortsDeLaPartie(p) {
  const n = p.morts.length, r = p.comptee && revient(p.morts);
  return dansLaPartie("morts", "Tes morts", n, n ? tri(p) : null,
    r ? el("p", "revient", el("b", "", `${r.n} morts sur ${n} ${r.mot}. `), ...(r.conseil ? ["Le conseil : ", versConseil(r.conseil.onglet, r.conseil.titre)] : [])) : null, morts(p));
}

// ---------------------------------------------------------------- graphiques

const enSecondes = t => t.split(":").reduce((n, x) => 60 * n + Number(x), 0);
// Tes souls contre la moyenne de tes coéquipiers, avec tes morts.
function courbe(p) {
  if ((p.courbe?.length ?? 0) < 4) return null;
  const W = innerWidth < 700 ? 400 : 760, HT = p.morts.length ? 280 : 250, g = 38, d = 96, h = 16, b = p.morts.length ? 56 : 26, fin = p.courbe.at(-1)[0], max = Math.max(...p.courbe.flatMap(c => [c[1], c[2]])) * 1.05;
  const X = t => g + (W - g - d) * t / fin, Y = v => h + (HT - h - b) * (1 - v / max);
  const s = trait("svg", {viewBox: `0 0 ${W} ${HT}`, class: "courbe", role: "img", "aria-label": `Tes souls : ${nombre(p.courbe.at(-1)[1])} à la fin, contre ${nombre(p.courbe.at(-1)[2])} en moyenne pour tes coéquipiers`});
  const pas = [5000, 10000, 20000].find(x => max / x < 6) ?? 40000;
  for (let v = 0; v < max; v += pas) s.append(trait("line", {x1: g, x2: W - d, y1: Y(v), y2: Y(v), class: "grille"}), texteSvg(v ? `${v / 1000}k` : "0", g - 8, Y(v) + 4, {"text-anchor": "end", class: "axe"}));
  for (let t = 0; t <= fin; t += W < 500 ? 1200 : 600) s.append(texteSvg(`${t / 60} min`, X(t), HT - 6, {class: "axe"}));
  const pts = [[0, 0, 0], ...p.courbe];
  for (const [i, c] of [[2, "var(--allie)"], [1, "var(--or)"]]) s.append(trait("polyline", {points: pts.map(q => `${X(q[0])},${Y(q[i])}`).join(" "), fill: "none", stroke: c, "stroke-width": 2, "stroke-linejoin": "round"}));
  const a = t => { const i = Math.max(1, pts.findIndex(q => q[0] >= t)), [u, v] = [pts[i - 1], pts[i]], f = (t - u[0]) / (v[0] - u[0]); return [1, 2].map(k => u[k] + f * (v[k] - u[k])); };
  // Un point sur ta courbe à chaque mort, et son numéro en bas : le chiffre ne fausse pas la lecture.
  let place = -99;
  p.morts.forEach((m, i) => {
    const t = Math.min(m.seconde, fin), x = X(t), y = Y(a(t)[0]), bas = HT - 32;
    place = Math.max(x, place + 19);
    s.append(trait("polyline", {points: `${x},${y} ${x},${bas - 16} ${place},${bas - 9}`, fill: "none", stroke: "var(--mal)", "stroke-width": 1, opacity: .55}),
      trait("circle", {cx: x, cy: y, r: 4.5, fill: "var(--mal)", stroke: "#10171a", "stroke-width": 1.5}),
      trait("circle", {cx: place, cy: bas, r: 8.5, fill: "var(--creux)", stroke: "var(--mal)", "stroke-width": 2}), texteSvg(i + 1, place, bas + 4, {class: "axe fort"}));
  });
  const [moi, eux] = p.courbe.at(-1).slice(1), ecart = Math.abs(Y(moi) - Y(eux)) < 44 ? 22 - Math.abs(Y(moi) - Y(eux)) / 2 : 0, haut = moi >= eux ? -1 : 1;
  for (const [mot, v, c, k] of [["Toi", moi, "var(--or)", haut], ["Coéquipiers", eux, "var(--allie)", -haut]]) {
    const y = Y(v) + k * ecart;
    s.append(trait("circle", {cx: X(fin), cy: Y(v), r: 4.5, fill: c}), texteSvg(mot, X(fin) + 12, y, {"text-anchor": "start", class: "axe fort"}), texteSvg(nombre(v), X(fin) + 12, y + 15, {"text-anchor": "start", class: "axe"}));
  }
  const trace = trait("line", {y1: h, y2: HT - b, class: "repere", visibility: "hidden"}), bulle = el("div", "bulle"); bulle.hidden = true;
  s.append(trace);
  const boite = el("div", "graphique", s, bulle);
  s.addEventListener("pointermove", e => {
    const r = s.getBoundingClientRect(), t = Math.min(fin, Math.max(0, ((e.clientX - r.left) / r.width * W - g) / (W - g - d) * fin)), [u, v] = a(t);
    trace.setAttribute("x1", X(t)); trace.setAttribute("x2", X(t)); trace.setAttribute("visibility", "visible");
    bulle.hidden = false; bulle.textContent = `${horloge(t)} : toi ${nombre(u)}, coéquipiers ${nombre(v)}`;
    bulle.style.left = `${Math.min(76, Math.max(12, 100 * X(t) / W))}%`;
  });
  s.addEventListener("pointerleave", () => { bulle.hidden = true; trace.setAttribute("visibility", "hidden"); });
  return el("section", "tuile large", el("h3", "", "Tes souls pendant la partie"), p.morts.length ? el("p", "note", "Les numéros sont tes morts.") : null, boite);
}
// L'avance de souls de ton équipe : au-dessus de zéro vous menez, en dessous vous êtes menés.
function avance(p) {
  if ((p.avances?.length ?? 0) < 4 || !p.recit?.periode) return null;
  const W = innerWidth < 700 ? 330 : 440, HT = innerWidth < 700 ? 190 : 285, g = 44, h = 12, b = 24, pts = [[0, 0], ...p.avances], fin = pts.at(-1)[0];
  const haut = Math.max(1000, ...pts.map(q => q[1])) * 1.12, bas = Math.min(-1000, ...pts.map(q => q[1])) * 1.12;
  const X = t => g + (W - g - 12) * t / fin, Y = v => h + (HT - h - b) * (haut - v) / (haut - bas), k = v => `${v > 0 ? "+" : "−"}${nombre(Math.abs(v) / 1000)}k`;
  const q = p.recit.periode, ton = p.victoire ? "var(--bien)" : "var(--mal)", [a, z] = [q.debut, q.fin], [min, max] = [Math.min(...pts.map(q => q[1])), Math.max(...pts.map(q => q[1]))];
  const s = trait("svg", {viewBox: `0 0 ${W} ${HT}`, class: "courbe", role: "img", "aria-label": `Avance de souls de ton équipe : au mieux ${nombre(max)}, à la fin ${nombre(pts.at(-1)[1])}`},
    trait("rect", {x: X(a), y: h, width: X(z) - X(a), height: HT - h - b, fill: ton, opacity: .2}),
    trait("line", {x1: g, x2: W - 12, y1: Y(0), y2: Y(0), class: "repere"}), texteSvg("0", g - 8, Y(0) + 4, {"text-anchor": "end", class: "axe"}));
  for (const v of [min, max]) if (Math.abs(v) >= 1000 && Math.abs(Y(v) - Y(0)) > 14) s.append(texteSvg(k(v), g - 8, Y(v) + 4, {"text-anchor": "end", class: "axe"}));
  for (let t = 600; t <= fin; t += 600) s.append(texteSvg(`${t / 60} min`, X(t), HT - 6, {class: "axe"}));
  s.append(trait("polyline", {points: pts.map(q => `${X(q[0])},${Y(q[1])}`).join(" "), fill: "none", stroke: "var(--texte)", "stroke-width": 2, "stroke-linejoin": "round"}));
  for (const [t, v] of [[a, q.avant], [z, q.apres]]) s.append(trait("circle", {cx: X(t), cy: Y(v), r: 5, fill: v >= 0 ? "var(--bien)" : "var(--mal)", stroke: "#192225", "stroke-width": 2}));
  const t = el("section", "tuile", el("h3", "", "L'avance de ton équipe"), el("p", "note", "Souls de ton équipe moins souls de la leur. En couleur, le tournant."), el("div", "graphique", s));
  t.dataset.preuve = "avance";
  return t;
}
const SOURCES = {sbires: ["Sbires", "sbire"], jungle: ["Jungle", "monstre"], caisses: ["Caisses", "caisse"], objectifs: ["Urnes et bonus d'équipe", "urne"], kills: ["Kills", "crane"], structures: ["Structures", "walker"]};
JEU.crane = "shop/images/minimap/boss_marker_neutral";
function origine(p) {
  const s = Object.entries(p.souls ?? {}).filter(([, v]) => v[0] || v[1]);
  if (!s.length) return null;
  const pire = s.filter(([, v]) => v[1] - v[0] >= 1000 && v[0] < .9 * v[1]).sort((a, b) => (a[1][0] - a[1][1]) - (b[1][0] - b[1][1]))[0];
  const max = Math.max(...s.flatMap(([, v]) => v));
  return el("section", "tuile", el("h3", "", "D'où viennent tes souls"),
    el("p", "note", pire ? `Le plus gros manque : ${SOURCES[pire[0]][0].toLowerCase()}, ${nombre(pire[1][1] - pire[1][0])} souls de moins que tes coéquipiers.` : "Aucun gros manque face à tes coéquipiers."),
    el("div", "origines", ...s.map(([k, [moi, eux]]) => {
      const i = el("i", "toi"), r = el("em", ""); i.style.width = `${100 * moi / max}%`; r.style.left = `${100 * eux / max}%`;
      const e = el("div", "", k === "caisses" ? icone("caisse", {}) : image(imageDuJeu(SOURCES[k][1]), 24, ""), el("span", "", SOURCES[k][0]), el("span", "piste", i, r), el("b", "", nombre(moi)));
      e.title = `${SOURCES[k][0]} : ${nombre(moi)} pour toi, ${nombre(eux)} en moyenne pour tes coéquipiers`;
      return e;
    })), el("p", "note legende", el("em", ""), "moyenne de tes coéquipiers"));
}
const GENRES_DEGATS = {competences: "Compétences", armes: "Armes", melee: "Mêlée"};
function degats(p) {
  const d = p.degats_subis;
  if (!d) return null;
  const total = Object.values(d.genres).reduce((a, b) => a + b), part = k => Math.round(100 * d.genres[k] / total);
  const quoi = part("competences") >= 60 ? "Surtout des compétences : regarde les objets qui en réduisent les dégâts."
    : part("armes") >= 60 ? "Surtout des armes : regarde les objets de résistance aux balles, comme Metal Skin."
    : d.sources[0]?.[1] ? `Le plus dangereux : ${d.sources[0][1]}, par ${d.sources[0][0]}, ${nombre(d.sources[0][3])} dégâts à lui seul.` : "";
  return el("section", "tuile", el("h3", "", "Ce qui t'a fait mal"), el("p", "note", quoi),
    el("div", "parts", ...Object.keys(GENRES_DEGATS).map(k => { const i = el("i", k); i.style.flexGrow = d.genres[k]; i.title = `${GENRES_DEGATS[k]} : ${nombre(d.genres[k])}`; return i; })),
    el("p", "legende", ...Object.keys(GENRES_DEGATS).map(k => el("span", "", el("i", k), `${GENRES_DEGATS[k]} ${part(k)} %`))),
    el("div", "sources", ...d.sources.filter(s => s[1]).map(([h, nom, img, n]) => el("div", "", portrait(h, 32), image(img, 32, "case"), el("span", "", el("b", "", nom), el("small", "", h)), el("b", "", nombre(n))))));
}

// ---------------------------------------------------------------- une partie

// La partie en dix lignes : ce qui l'a décidée, ce que tu as bien fait, ce qu'il reste à travailler. Le texte vient de recit.py.
function global(p) {
  const r = p.recit;
  if (!r) return null;
  const carte = c => {
    const pions = c.pions.map(([h, qui, x, y, mort]) => [qui, x, y, h, .8, null, mort]).sort((a, b) => (a[0] === "toi") - (b[0] === "toi"));
    const tombees = c.tombees.map(([lane, genre, nous]) => structure(lane, genre, nous ? 1 - camp(p) : camp(p))).filter(Boolean);
    const s = scene({vue: c.vue, hauteur: 360, pions, tombees, legende: `La mini-map à ${c.temps}`}, {...contexte(p.heros), equipe: camp(p)});
    const rejeu = c.film ? rejouer({film: c.film, vue: c.vue, depart: c.t, figee: s, fond: {tombees}}, {...contexte(p.heros, p.icones), equipe: camp(p)}, horloge) : [s];
    return el("figure", "carte", ...rejeu, el("figcaption", "", el("span", "", c.lieu === undefined ? `Les morts de ${c.temps}. En bleu les vôtres, en rouge les leurs.` : `${c.temps}${c.lieu ? `, ${c.lieu}` : ""}. Croix blanche : mort dans ce combat.${tombees.length ? " Croix grise : structure détruite." : ""}`)));
  };
  const cartes = r.lignes.filter(l => l.carte).map(l => carte(l.carte));
  return Object.assign(el("section", "tuile large global", el("h3", "", r.titre), ...r.lignes.filter(l => l.nom !== "À travailler").map(l => ligneDuResume(p, l)),
    cartes.length ? plier("tournant", "Revoir le tournant", el("div", "cartes-du-resume", ...cartes)) : null), {id: "p-resume"});
}
function ligneDuResume(p, l) {
  const lien = l.mesure && p.comptee ? lienPour(l.mesure, p.heros, "Voir le conseil", etatDeLane(p)) : null;
  return el("p", "", el("b", l.nom === "À travailler" ? "or" : l.nom === "Bien joué" ? "bien" : "", `${l.nom === "À travailler" ? "Ce qui a manqué" : l.nom} : `), ...riche(l.texte), ...(lien ? [" ", lien] : []), ...(l.choix != null ? [" ", bouton("lien", () => versChoix(l.choix), "Voir la scène")] : []));
}
// Lane, mid game, late game : ce que tu as bien fait et ce qui est à revoir, avec la même exigence des deux côtés (recit.raconter_phases). Puis ce qui a manqué dans les chiffres.
function phases(p) {
  const manques = (p.recit?.lignes ?? []).filter(l => l.nom === "À travailler");
  if (!p.phases?.length && !manques.length) return null;
  const cote = (nom, mot, l) => l.length ? el("div", mot, el("b", "", nom), el("ul", "", ...l.map(f => el("li", "", f.heure != null ? el("span", "heure", horloge(f.heure)) : null, " ", ...riche(f.texte), ...(f.choix != null ? [" ", bouton("lien", () => versChoix(f.choix), "Voir la scène")] : []))))) : null;
  return dansLaPartie("phases", "Phase par phase", 0, p.phases?.length ? el("div", "phases", ...p.phases.map(f => el("section", "", el("h4", "", f.nom, " ", el("small", "", `de ${horloge(f.de)} à ${horloge(f.a)}`)),
    cote("Bien joué", "bien", f.bien), cote("À revoir", "mal", f.moins), f.bien.length + f.moins.length ? null : el("p", "note", "Rien ne ressort dans cette phase, ni en bien ni en mal.")))) : null,
    manques.length ? el("div", "global", ...manques.map(l => ligneDuResume(p, l))) : null);
}
// Une rubrique fermée de la page d'une partie. Son identifiant sert aux liens qui y mènent.
const dansLaPartie = (nom, titre, nombre, ...contenu) => Object.assign(rubrique(nom, titre, nombre, ...contenu.filter(Boolean)), {id: `p-${nom}`});
// Tes avis sur les consignes : {partie: {sujet: 1 utile, -1 pas d'accord}}. Ils restent dans ce navigateur, rien n'est envoyé,
// sauf sur la page privée, où telephone/avis.js remplit suiteAvis.
const AVIS = {};
const REPONSES = {};  // ta réponse à la question d'une partie : {partie: "force"…}. Gardée et partagée comme tes avis.
try { Object.assign(REPONSES, JSON.parse(localStorage.getItem("unlock-reponses")) ?? {}); } catch { /* rien de gardé */ }
function garderReponses() { try { localStorage.setItem("unlock-reponses", JSON.stringify(REPONSES)); return true; } catch { return false; } }
let suiteAvis = null;
try { Object.assign(AVIS, JSON.parse(localStorage.getItem("unlock-avis")) ?? {}); } catch { /* rien de gardé */ }
function garderAvis() { try { localStorage.setItem("unlock-avis", JSON.stringify(AVIS)); return true; } catch { return false; } }
function oublierAvis() { for (const l of [AVIS, REPONSES]) for (const id in l) delete l[id]; try { localStorage.removeItem("unlock-avis"); localStorage.removeItem("unlock-reponses"); } catch { /* rien à effacer */ } }
const refus = sujet => { const l = Object.values(AVIS).map(a => a[sujet]).filter(Boolean); return l.filter(v => v < 0).length >= 2 && l.reduce((n, v) => n + v, 0) < 0; };
// La consigne à montrer : la meilleure que tu n'as pas refusée pour cette partie. Un sujet refusé dans deux parties passe après les autres.
function consigneDe(p) {
  const e = p.essentiel ?? {}, avis = AVIS[p.id] ?? {};
  const l = (e.consignes ?? (e.phrase ? [e] : [])).filter(c => c.phrase || lienPour(c.mesure, p.heros, undefined, etatDeLane(p)));  // sans « consignes » : une analyse gardée d'avant
  const force = REPONSES[p.id] === "force" ? choixDemande(p) : null;  // tu n'avais pas le choix : ce moment ne donne plus de consigne
  const reste = l.filter(c => !(avis[c.sujet] < 0) && !(force != null && c.choix === force));
  return {vide: !l.length, c: reste.find(c => !refus(c.sujet)) ?? reste[0]};
}
function versLaScene(p, i) {
  const deja = idPartie(ouvert) === String(p.id);
  if (!deja) { retour = null; aller(`partie-${p.id}`); enHaut(0); }
  chargerPartie(String(p.id)).then(() => setTimeout(() => versChoix(i)));
}
// Une seule chose à faire à la prochaine partie, ce qui la justifie, et ton avis. Le même bloc sur l'accueil et dans la partie, où la scène est déjà là (avecScene).
function consigne(p, dit = "", avecScene = false) {
  const {vide, c} = consigneDe(p), bloc = el("div", "consigne"), avis = AVIS[p.id]?.[c?.sujet], q = p.choix?.[c?.choix], m = p.morts?.[c?.mort];
  bloc.dataset.partie = p.id; bloc.partie = p; bloc.avecScene = avecScene;
  const juger = (sujet, v, texte) => {
    const a = AVIS[p.id] ??= {}, jugee = (p.essentiel?.consignes ?? [p.essentiel]).find(x => x?.sujet === sujet) ?? {sujet};
    if (v) a[sujet] = v; else delete a[sujet];
    if (!Object.keys(a).length) delete AVIS[p.id];
    if (v < 0 && consigneDe(p).c) texte += " En voici une autre.";
    if (!garderAvis() && v) texte += " Ce navigateur ne garde rien : ton avis sera oublié à la fermeture.";
    suiteAvis?.juge(p, jugee.phrase ? jugee : {...jugee, phrase: sujet === c?.sujet ? bloc.querySelector(".but").textContent : ""}, v);
    for (const b of document.querySelectorAll(`.consigne[data-partie="${p.id}"]`)) { const ici = b === bloc, neuf = consigne(b.partie, ici ? texte : "", b.avecScene); b.replaceWith(neuf); if (ici) neuf.querySelector(".avis button, .annuler")?.focus({preventScroll: true}); }
    refaireLesChoix(p);
  };
  const refuses = Object.entries(AVIS[p.id] ?? {}).filter(([, v]) => v < 0).map(([s]) => s);
  const annuler = refuses.length ? Object.assign(bouton("lien annuler", () => juger(refuses.at(-1), 0, "Ton refus est annulé."), "Annuler mon refus")) : null;
  const statut = el("p", "dit-avis", dit); statut.setAttribute("role", "status");
  bloc.append(el("p", "sur", "Ta consigne pour la prochaine partie"));
  if (!c) { bloc.append(el("p", "but", vide ? "Refais pareil" : "Pas d'autre consigne"), el("p", "", vide ? "Rien de net à corriger dans cette partie." : refuses.length ? "Tu n'es d'accord avec aucune. Le détail de tes choix reste dans la partie." : "Tu ne pouvais pas faire autrement à ce moment-là. Le reste de la partie n'a rien de net à corriger."), statut, suiteAvis?.demande(p) ?? "", annuler ?? ""); return bloc; }
  const [n, total, eux] = c.parties ?? [], carte = !avecScene ? null : c.de === "choix" && q?.carte ? carteDuChoix(p, q) : c.de === "mort" && m ? carteDUneMort(p, m) : null,
    scene = q?.carte && !carte ? bouton("lien", () => versLaScene(p, c.choix), "Voir la scène") : null;
  bloc.append(el("p", "but", c.phrase ?? lienPour(c.mesure, p.heros, undefined, etatDeLane(p))),
    el("p", "", ...(c.de === "choix" && q ? [`Ici, à ${horloge(q.heure)} : ${q.titre[0].toLowerCase()}${q.titre.slice(1)}. `, q.precis ? `${q.precis} ` : null, scene] : c.de === "mort" && m ? [`À ${m.temps} : ${m.points[0].titre[0].toLowerCase()}${m.points[0].titre.slice(1)}.`] : c.texte ? [`Ici, ${c.texte}`] : []).filter(Boolean)));
  if (carte) {
    const mot = !etroit() && carte.querySelector("figcaption");  // sur grand écran, la légende passe sous le texte, à côté de la carte
    if (mot) { mot.replaceWith(); bloc.append(el("p", "note", ...mot.childNodes)); }
    bloc.append(carte); if (c.choix != null) bloc.dataset.scene = c.choix; bloc.tabIndex = -1; }
  if (total >= 3) bloc.append(el("p", "", n > 1 ? `Une erreur du même genre dans ${n} de tes ${total} dernières parties.` : `Une seule fois sur tes ${total} dernières parties : pas encore une habitude.`), eux == null ? "" : el("p", "", eux ? `Chez les meilleurs, ce serait environ ${eux} sur ${total}.` : `Chez les meilleurs, c'est rare : moins d'une sur ${total}.`));
  if (c.sujet) {
    const oui = bouton("", () => avis > 0 ? juger(c.sujet, 0, "") : juger(c.sujet, 1, "C'est noté."), "Utile"), non = bouton("", () => juger(c.sujet, -1, "C'est noté."), "Pas d'accord");
    oui.setAttribute("aria-pressed", avis > 0);
    const votes = el("div", "avis", oui, non); votes.setAttribute("role", "group"); votes.setAttribute("aria-label", "Ton avis sur cette consigne");
    bloc.append(votes);
  }
  bloc.append(statut, suiteAvis?.demande(p) ?? "", annuler ?? "");
  return bloc;
}
// La consigne de la partie d'avant a-t-elle été suivie dans celle-ci ? Rien si la situation ne s'est pas présentée, ou si les données ne peuvent pas le dire (relecture.tenue).
// Par sujet : une fois et suivie, une fois et pas suivie, toujours, jamais, parfois. n : les fois où elle pouvait l'être ; ok : celles où elle l'a été.
const TENUE = {
  vies: [() => "Ta vie a été basse une fois, et tu t'es soigné avant de te battre.", () => "Ta vie a été basse une fois, et un combat a commencé avant que tu te soignes.", n => `Ta vie a été basse ${n} fois, et tu t'es soigné à chaque fois avant de te battre.`, n => `Ta vie a été basse ${n} fois, et un combat a commencé à chaque fois avant que tu te soignes.`, (n, ok) => `Ta vie a été basse ${n} fois. Tu t'es soigné avant de te battre ${ok} fois sur ${n}.`],
  seul: [() => "Tu as été seul chez eux une fois, et tu es reparti en quelques secondes.", () => "Tu as été seul chez eux une fois, et tu y es resté trop longtemps.", n => `Tu as été seul chez eux ${n} fois, et tu es reparti à chaque fois en quelques secondes.`, n => `Tu as été seul chez eux ${n} fois, et tu y es resté à chaque fois trop longtemps.`, (n, ok) => `Tu as été seul chez eux ${n} fois. Tu es reparti en quelques secondes ${ok} fois sur ${n}.`],
  structure: [() => "Une structure était prenable une fois : vous l'avez prise, ou tu as poussé la wave.", () => "Une structure était prenable une fois, et vous ne l'avez pas prise.", n => `Une structure était prenable ${n} fois : à chaque fois, vous l'avez prise ou tu as poussé la wave.`, n => `Une structure était prenable ${n} fois, et vous n'en avez pris aucune.`, (n, ok) => `Une structure était prenable ${n} fois. Vous l'avez prise, ou tu as poussé la wave, ${ok} fois sur ${n}.`],
};
function tenue(p) {
  const c = p.tenue && consigneDe(p.tenue.avant).c, l = c?.verifiable && p.tenue.faits[c.sujet];
  if (!l) return null;
  const n = l.length, ok = l.filter(x => x[1]).length;
  return {c, rates: l.filter(x => !x[1]).map(x => x[0]), texte: TENUE[c.sujet][n === 1 ? 1 - ok : ok === n ? 2 : ok ? 4 : 3](n, ok), titre: ok === n ? "Ta consigne d'avant : tenue" : ok ? `Ta consigne d'avant : tenue ${ok} fois sur ${n}` : "Ta consigne d'avant : pas tenue"};
}
function consigneTenue(p) {
  const t = tenue(p);
  if (!t) return null;
  const scene = s => { const i = (p.choix ?? []).findIndex(c => !c.bien && Math.abs((c.heure ?? c.t) - s) <= 45); return i < 0 ? horloge(s) : bouton("lien", () => versChoix(i), horloge(s)); };
  return dansLaPartie("tenue", t.titre, 0, el("p", "", el("b", "", t.c.phrase)), el("p", "", t.texte),
    t.rates.length ? el("p", "", "À revoir : ", ...t.rates.slice(0, 6).flatMap((s, i) => i ? [", ", scene(s)] : [scene(s)]), ".") : null,
    el("p", "note", "Compté après la lane (9 min). Les cas douteux sont laissés de côté. Une seule partie ne dit pas encore si c'est une habitude."));
}
function refaireLesChoix(p) {  // la consigne a pu changer de scène
  const liste = $("p-choix"), autre = liste && idPartie(ouvert) === String(p.id) && choix(p);
  if (autre) { autre.open = liste.open; liste.replaceWith(autre); }
}
// Une seule question par partie récente, jamais obligatoire : ce que les chiffres ne peuvent pas voir. La réponse change la consigne et le jugement de ce choix.
const POURQUOI = {
  combat: {demande: "Pourquoi y être allé ?", reponses: [["pas_vu", "Je n'ai pas vu le danger"], ["tente", "Je l'ai vu, j'ai tenté"], ["force", "Je ne pouvais plus partir"], ["aide", "J'aidais un allié"]]},
  structure: {demande: "Pourquoi ne pas prendre de structure ?", reponses: [["pas_vu", "Je n'y ai pas pensé"], ["tente", "J'ai préféré autre chose"], ["force", "Ce n'était pas possible"]]},
};
const QUESTIONS = {mauvais_combat: "combat", poursuite: "combat", seul_a_moins: "combat", avance_perdue: "structure", carte_ouverte: "structure"};
const EFFETS = {
  combat: {pas_vu: "La prochaine fois, regarde la minimap avant d'avancer et compte les ennemis qui n'y sont pas.", tente: "Ce moment reste compté comme un mauvais choix : le risque était trop grand.", force: "Ce moment ne compte plus comme une erreur. Regarde les 10 secondes d'avant : tu pouvais peut-être encore partir.", aide: "Aider un allié est une bonne raison d'y aller. Ici, le combat était difficile à gagner : couvrir sa fuite était sans doute plus sûr."},
  structure: {pas_vu: "La prochaine fois, cherche la structure la plus proche qu'une wave peut atteindre.", tente: "Ce moment reste compté comme un mauvais choix : une structure était sans doute prenable.", force: "Ce moment ne compte plus comme une erreur."},
};
// Le moment de la question : celui de la consigne, sinon le choix raté le plus lourd.
function choixDemande(p) {
  const bon = i => p.choix?.[i] && !p.choix[i].bien && QUESTIONS[p.choix[i].genre], e = p.essentiel?.choix;
  if (bon(e)) return e;
  return (p.choix ?? []).map((_, i) => i).filter(bon).sort((a, b) => (p.choix[b].note ?? 0) - (p.choix[a].note ?? 0))[0] ?? null;
}
function question(p) {
  const i = p.comptee ? choixDemande(p) : null, dite = REPONSES[p.id];
  if (i == null || !dite && !p.inventee && Date.now() / 1000 - p.date > 3 * 86400) return null;  // après trois jours, personne ne s'en souvient
  const c = p.choix[i], genre = QUESTIONS[c.genre], {demande, reponses} = POURQUOI[genre];
  const repondre = r => {
    if (REPONSES[p.id] === r) delete REPONSES[p.id]; else REPONSES[p.id] = r;
    garderReponses(); suiteAvis?.repond?.(p, c, REPONSES[p.id] ?? "");
    refaireLaQuestion(p); $("p-question")?.querySelector(`[data-reponse="${r}"]`)?.focus({preventScroll: true});
  };
  const boutons = el("div", "raisons", ...[...reponses, ["oubli", "Je ne sais plus"]].map(([k, mot]) => { const b = bouton("", () => repondre(k), mot); b.dataset.reponse = k; b.setAttribute("aria-pressed", dite === k); return b; }));
  boutons.setAttribute("role", "group"); boutons.setAttribute("aria-label", "Ta réponse");
  const suite = el("p", "", dite ? EFFETS[genre][dite] ?? "C'est noté." : ""); suite.setAttribute("role", "status");
  return dansLaPartie("question", "Une question sur cette partie", 0, el("p", "", `À ${horloge(c.heure ?? c.t)} : ${c.titre[0].toLowerCase()}${c.titre.slice(1)}. `, bouton("lien", () => versChoix(i), "Voir la scène")),
    el("p", "demande", demande), boutons, suite, dite ? null : el("p", "note", "Facultatif. Ta réponse change la consigne et le jugement de ce moment."));
}
function refaireLaQuestion(p) {
  for (const b of document.querySelectorAll(`.consigne[data-partie="${p.id}"]`)) b.replaceWith(consigne(b.partie, "", b.avecScene));
  refaireLesChoix(p);
  const la = $("p-question"), neuve = la && idPartie(ouvert) === String(p.id) && question(p);
  if (neuve) { neuve.open = la.open; la.replaceWith(neuve); }
}
// Ce qu'il faut garder de la partie : la consigne et sa scène. Le bloc fort de la page.
const aRetenir = (p, q) => p.comptee && (p.essentiel || q?.pertinence) ? el("section", "retenir", consigne(p, "", true)) : null;
// Pourquoi la revoir : la note sur 10, et les mots clés qui mènent à leurs preuves.
function pourquoiRevoir(p, q) {
  const n = q?.comptee && p.comptee && q.pertinence;
  if (!n) return null;
  return dansLaPartie("pourquoi", n.niveau >= 2 ? "Pourquoi revoir cette partie" : "Pas besoin de la revoir en entier", 0, el("div", "pourquoi", jauge(n), el("p", "", n.raisons.length ? n.raisons.map(x => `${x}.`).join(" ") : "Partie sans suspense ni erreur marquante."),
    ...(q.mots_cles ?? []).map(([mot, ton, sens]) => { const b = bouton("mots-cles", () => versPreuve(p, mot, ton, b), el("span", ton, mot), el("span", "sens", `${sens[0].toUpperCase()}${sens.slice(1)}`)); return b; })));
}
// Toucher un mot clé mène à ce qui le prouve dans la page : les choix, les morts ou les chiffres concernés, tous encadrés.
const PREUVES = {lane: "lane", structures: "structures", "dégâts": "degats", passif: "participation", "team fight": "combats", farm: "farm", jungle: "farm"};
const DES_CHOIX = {"combats forcés mal": ["mauvais_combat"], "occasions mal": ["avance_perdue", "carte_ouverte"], "occasions bien": ["avance_prise"]};
let surPlace = null;  // d'où l'on est parti, pour y revenir sans changer de page
function oublier() { surPlace = null; for (const e of document.querySelectorAll(".vise")) e.classList.remove("vise"); }
function versPreuve(p, mot, ton, depart) {
  oublier();
  const page = $("partie"), liste = page.querySelector("ol.morts"), genres = DES_CHOIX[`${mot} ${ton}`];
  let cibles = genres ? [...page.querySelectorAll("[data-choix]")].filter(e => genres.includes(p.choix[e.dataset.choix].genre))
    : mot === "placement" ? [...liste?.children ?? []].filter((_, i) => p.morts[i].verdict?.genre === "evitable")
    : mot === "survie" ? [$("p-morts")] : [page.querySelector(`[data-preuve="${PREUVES[mot] ?? "avance"}"]`)];
  cibles = cibles.filter(Boolean);
  if (!cibles.length) cibles = [$("p-resume")].filter(Boolean);
  if (!cibles.length) return;
  for (const c of cibles) { c.classList.add("vise"); for (let d = c; d; d = d.parentElement?.closest("details")) if (d.localName === "details") d.open = true; }
  if (mot === "placement" && cibles[0].parentElement === liste && !cibles[0].classList.contains("choisie")) cibles[0].querySelector(".ouvre").click();
  surPlace = {y: scrollY, depart};
  $("retour").hidden = false; $("retour").firstElementChild.textContent = "← Retour aux mots clés";
  cibles[0].tabIndex = -1; cibles[0].focus({preventScroll: true}); cibles[0].scrollIntoView({block: "start"});
}
// Les chiffres derrière les mots clés, quand la page ne les montre pas déjà ailleurs.
function preuves(p, q) {
  const mots = p.comptee ? q?.mots_cles ?? [] : [], lane = mots.find(m => m[0] === "lane"), team = mots.find(m => m[0] === "team fight")?.[3];
  const conseil = (k, ton) => { const lien = ton === "mal" && lienPour(k, p.heros, undefined, etatDeLane(p)); return lien ? el("p", "", "Le conseil : ", lien) : null; };
  const tuile = (nom, titre, ...contenu) => { const t = el("section", "tuile", el("h3", "", titre), ...contenu); t.dataset.preuve = nom; return t; };
  const seules = mots.filter(m => ["structures", "dégâts", "passif"].includes(m[0])).map(([mot, ton]) => [PREUVES[mot], ton]).filter(([k]) => p.mesures[k] && !manque(p).includes(k));
  const l = [lane && tuile("lane", "Ta lane à 9 min", ...["souls9", "sbires9", "jungle9", "caisses9"].filter(k => p.mesures[k]).map(k => comparaison(k, p.mesures[k])), conseil("souls9", lane[1])),
    team?.length && tuile("combats", team.every(c => !c[3]) ? "Les combats perdus sans toi" : "Tes combats à plusieurs", el("ul", "combats", ...team.map(([t, tues, perdus, avec]) =>
      el("li", tues > perdus ? "bien" : perdus > tues ? "mal" : "", el("b", "", horloge(t)), el("span", "", `${pluriel(tues, "kill")}, ${pluriel(perdus, "mort")}`), el("small", "", avec ? "avec toi" : "sans toi"))))),
    ...seules.map(([k, ton]) => tuile(k, MESURES[k], comparaison(k, p.mesures[k], ""), conseil(k, ton)))].filter(Boolean);
  return l.length ? el("div", "tuiles paires", ...l) : null;
}
// Ta lane à 9 min : un conseil de lane gagnée ne sert à rien quand elle est perdue.
const etatDeLane = p => { const l = p.mesures?.souls9; return l ? l[0] >= 1.1 * l[1] ? "gagnee" : l[0] <= .9 * l[1] ? "perdue" : "egale" : null; };
// La place d'une structure sur la carte, pour la barrer quand elle est tombée.
function structure(lane, genre, equipe) {
  const milieu = {jaune: .2, bleue: .5, verte: .8}[lane];
  return (etat.terrain?.structures ?? []).filter(s => s[2] === genre.toLowerCase() && s[3] === equipe).sort((a, b) => Math.abs(a[0] - milieu) - Math.abs(b[0] - milieu))[0];
}
// Le conseil qui répond le mieux à une mesure : celui du héros joué, sinon celui dont c'est le premier sujet.
// `corrige` dit quelles mesures un conseil de héros améliore vraiment ; un héros qui s'en sert ne propose que ceux-là, sinon le conseil général parle.
function lienPour(k, heros, texte, lane) {
  const choix = etat.onglets.filter(o => !o.heros || o.titre === heros).flatMap(o => o.regles.filter(r => (o.heros && o.regles.some(x => x.corrige) ? r.corrige : r.pour)?.includes(k) && (!lane || !r.lane || r.lane === lane)).map(r =>
    ({o, r, note: (lane && r.lane === lane ? 2 : 0) + (o.heros ? 2 : 0) + ((r.corrige ?? r.pour)[0] === k ? 3 : 0) + (PAR_THEME[o.nom]?.includes(k) ? 1 : 0)}))).sort((a, b) => b.note - a.note)[0];
  return choix ? versConseil(choix.o.nom, choix.r.titre, texte) : null;
}
// Comment tu traverses la carte, à côté des joueurs de très haut niveau sur le même héros. Repères : notes/reperes.json.
const PAS = [["vitesse", "Vitesse à pied", v => `${v.toLocaleString(LOCALE, {minimumFractionDigits: 1, maximumFractionDigits: 1})} m/s`], ["slide", "Temps passé en slide", v => `${Math.round(v)} %`], ["air", "Temps passé en l'air", v => `${Math.round(v)} %`]];
function deplacements(moi, heros, parties = 1) {
  const eux = etat.reperes?.[heros];
  if (!moi || !eux) return null;
  const barre = (v, max, classe, mot, dire) => { const i = el("i", classe); i.style.width = `${Math.max(1, 100 * v / max)}%`; return el("div", "barre", el("span", "", mot), el("span", "piste", i), el("b", "", dire(v))); };
  const trajet = v => Math.round(100 / v), ecart = trajet(moi.vitesse) - trajet(eux.vitesse);
  return el("section", "tuile", el("h3", "", `Bonus : tes déplacements${parties > 1 ? ` avec ${heros}` : ""}`),
    el("p", "", ecart >= 1 ? `Pour faire 100 m, tu mets ${trajet(moi.vitesse)} s. Les meilleurs avec ${heros} en mettent ${trajet(eux.vitesse)}.` : `Tu traverses la carte aussi vite que les meilleurs avec ${heros}.`),
    ...PAS.map(([k, nom, dire]) => { const max = Math.max(moi[k], eux[k]) || 1; return el("div", "comparaison", el("h4", "", nom), barre(moi[k], max, "toi", "Toi", dire), barre(eux[k], max, "eux", "Meilleurs", dire)); }),
    ecart >= 1 ? el("p", "", "À travailler plus tard : le combat et la jungle font gagner plus de parties que le mouvement.") : null,
    el("p", "note", `Après 7 min, hors combat et hors zipline${parties > 1 ? `, en moyenne sur ${parties} parties` : ""}.`));
}
// Ce qui a manqué dans la partie, avec le conseil qui y répond. Les morts ont déjà le leur, juste au-dessus.
const manque = p => p.revue.filter(k => !["isolee", "inferiorite", "enchainee", "morts"].includes(k));
function revue(p) {
  const l = manque(p);
  if (!p.comptee || !l.length) return null;
  return el("section", "tuile", el("h3", "", "Ce qui a manqué"), ...l.map(k => {
    const lien = lienPour(k, p.heros, undefined, etatDeLane(p)), bloc = comparaison(k, p.mesures[k]);
    bloc.dataset.preuve = k;
    if (lien) bloc.append(el("p", "", "Le conseil : ", lien));
    return bloc;
  }));
}
function bilan(p) {
  return el("div", "bilan", el("span", p.victoire ? "pastille v" : "pastille d", p.victoire ? "Victoire" : "Défaite"),
    ...[["Kills, morts, assists", p.kda.join(" / ")], ["Durée", p.duree],
      ...["structures", "degats"].filter(k => p.mesures[k]).map(k => [MESURES[k], nombre(p.mesures[k][0]), `à héros égal : ${nombre(p.mesures[k][1])}`])].map(([n, v, ref]) => el("span", "", el("b", "", v), el("small", "", n), ref ? el("small", "", ref) : null)));
}
// La mini-map d'un choix : qui était où, ton trajet, qui meurt. Préparée par recit.carte_du_choix.
function carteDuChoix(p, c) {
  const k = c.carte, g = c.genre, pions = k.pions.map(([h, qui, x, y, vie, mort, grand]) => [qui, x, y, h, grand ? .85 : .55, vie, mort]).sort((a, b) => (a[0] === "toi") - (b[0] === "toi"));
  // Le nom d'un cercle va dessous ou dessus : là où il gêne le moins.
  const bas = camp(p) ? -1 : 1, gens = [...pions.map(q => q.slice(1, 3)), ...k.chemin.flatMap((x, i, l) => i % 2 ? [] : [[x, l[i + 1]]])];
  const textes = k.zones.map(([, x, y, r, nom]) => {
    const places = [bas * (r + .045 * k.vue[2]), -bas * (r + .02 * k.vue[2])].map(d => [x, y + d]).filter(([, b]) => Math.abs(b - k.vue[1]) < .47 * k.vue[2]);
    const libre = ([a, b]) => Math.min(...gens.map(([u, v]) => Math.hypot((u - a) / 2, v - b)));
    return [...places.sort((a, b) => libre(b) - libre(a))[0] ?? [x, y], nom];
  });
  // Plus de 100 m en trois secondes : une téléportation ou un départ de la base, en pointillé.
  const fleches = [], points = k.chemin.flatMap((x, i, l) => i % 2 ? [] : [[x, l[i + 1]]]);
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]], genre = Math.hypot(a[0] - b[0], a[1] - b[1]) > .18 ? "tir toi" : "toi";
    if (genre === "toi" && fleches.at(-1)?.[0] === "toi") fleches.at(-1).push(...b); else fleches.push([genre, ...a, ...b]);
  }
  const tombees = k.tombees.map(([lane, genre, nous]) => structure(lane, genre, nous ? 1 - camp(p) : camp(p))).filter(Boolean);
  const s = scene({vue: k.vue, hauteur: 360, pions, zones: k.zones.map(z => z.slice(0, 4)), textes, fleches, legende: `La mini-map à ${k.temps}. ${k.legende}`, tombees}, {...contexte(p.heros), equipe: camp(p)});
  const fond = {zones: k.zones.filter(z => z[0] !== "neutre").map(z => z.slice(0, 4)), textes: textes.filter((_, i) => k.zones[i][0] !== "neutre"), tombees};
  const rejeu = k.film ? rejouer({film: k.film, vue: k.vue, depart: k.heure ?? k.t, figee: s, fond}, {...contexte(p.heros, p.icones), equipe: camp(p)}, horloge) : [s];
  return el("figure", "carte", ...rejeu, el("figcaption", "", el("span", "", k.legende, k.lieu ? ` Tu es ${k.lieu}.` : "", k.film?.sbires?.some(Boolean) ? " Rejoue la scène : les petits points sont les sbires, en bleu les vôtres, en rouge les leurs." : "")));
}
const CLES = [["toi", "toi"], ["allie", "alliés"], ["ennemi", "ennemis"], ["trajet", "ton trajet"], ["saut", "téléportation"], ["croix", "meurt dans ce combat"], ["detruite", "structure détruite"], ["vie", "vie"]];
// Tes choix, jugés sur ce qui était visible avant (decisions.py). Le plus important d'abord, les autres repliés.
// Combien de choix ratés, et combien chez les meilleurs dans une partie aussi longue : sans ce repère, tout le monde a l'air de rater autant.
function faceAuxMeilleurs(p) {
  if (!p.rates) return null;
  const [n, moyenne] = p.rates, eux = moyenne.toLocaleString(LOCALE);
  return el("p", "note", n > 1 ? `${n} choix ratés dans cette partie. Les meilleurs : ${eux} en moyenne, sur la même durée.`
    : n ? `Un seul choix raté dans cette partie. Les meilleurs : ${eux} en moyenne, sur la même durée.` : `Aucun choix raté dans cette partie. Les meilleurs : ${eux} en moyenne, sur la même durée.`, n > p.choix.filter(c => !c.bien && c.genre !== "combat_gache").length ? " Seuls les plus importants sont montrés." : "");
}
// Un conseil général, de temps en temps (relecture.rappel) : ce n'est pas une faute, et la page le dit.
function rappel(p) {
  if (!p.rappel) return null;
  const [n, t, nous, eux] = p.rappel;
  return el("p", "note", el("b", "", "Rappel : "), `${n} combats perdus à moins nombreux, dont un à ${nous} contre ${eux}, à ${horloge(t)}. Même les meilleurs en perdent : ce n'est pas compté comme une faute. Compte les joueurs avant d'y aller.`);
}
function choix(p) {
  if (!p.choix?.length || !p.comptee) return null;
  const dite = consigneDe(p).c, enHautDeLaPage = dite?.de === "choix" ? dite.choix : null;  // sa carte est déjà dans la consigne : elle n'est pas montrée deux fois
  const excuse = REPONSES[p.id] === "force" ? choixDemande(p) : null, premier = p.essentiel?.choix ?? 0, ligne = i => {
    const c = p.choix[i], bouge = c.apres - c.avant, li = el("li", c.genre === "combat_gache" || i === excuse ? "" : c.bien ? "bien" : "mal", el("span", "heure", horloge(c.heure ?? c.t)), el("div", "", el("b", "", c.titre), el("p", "", ...riche(c.texte)), c.conseil ? el("p", "faire", ...riche(c.conseil)) : null,
      leConseil(c.regle), i === excuse ? el("p", "note", "Ta réponse : tu n'avais pas le choix. Ce moment ne compte plus comme une erreur.") : null, c.mort != null && c.conseil ? el("small", "", `C'est ta mort n° ${c.mort + 1}.`) : null,
      Math.abs(bouge) >= 5 && bouge > 0 === c.bien ? el("small", "", `Chances de gagner la partie : ${c.avant} %, puis ${c.apres} % trois minutes après. Toute l'équipe y joue.`) : null), !c.carte ? null : enHautDeLaPage === i ? el("p", "suite-lien", bouton("lien", () => versChoix(i), "Voir la scène")) : carteDuChoix(p, c));
    li.dataset.choix = i; li.tabIndex = -1;
    return li;
  }, ordre = [premier, ...p.choix.map((_, i) => i).filter(i => i !== premier)];
  const r = dansLaPartie("choix", "Tes choix", ordre.length, el("p", "note", "Jugés sur la situation d'avant, pas sur le résultat."), faceAuxMeilleurs(p), rappel(p),
    plier("cles", "Lire les cartes et les chances", el("p", "cles", ...CLES.map(([cle, mot]) => el("span", "", el("i", cle), mot))), el("p", "note", "Les cartes montrent même les joueurs que tu ne voyais pas. Les chances sont des moyennes, tirées de milliers de parties.")), el("ol", "", ...ordre.map(ligne)));
  r.classList.add("choix-de-partie");
  return r;
}
// La scène d'un choix : celle de la consigne, en haut, si c'est la même (dansLaConsigne) ; sinon dans la rubrique « Tes choix ».
function versChoix(i, dansLaConsigne = true) {
  const c = dansLaConsigne && document.querySelector(`#partie .consigne[data-scene="${i}"]`) || document.querySelector(`#partie [data-choix="${i}"]`);
  if (!c) return;
  for (let d = c; d; d = d.parentElement?.closest("details")) if (d.localName === "details") d.open = true;
  c.scrollIntoView({block: "start"}); c.focus({preventScroll: true});
}
const FARM = [["souls", "Souls par minute", nombre], ["jungle", "dont jungle", nombre], ["caisses", "dont caisses", nombre], ["kills", "dont kills", nombre], ["camps", "Camps par minute", v => v.toLocaleString(LOCALE, {maximumFractionDigits: 2})], ["trou", "Entre deux farms", v => `${Math.round(v)} s`]];
// Dans quel état tu sors de la lane, d'après les souls des deux duos à 9 min : on compare aux meilleurs dans le même état (recit.farm_selon_la_lane).
const SORTIES = {perdue_net: "Ta lane est largement perdue.", perdue: "Ta lane est perdue.", egale: "Ta lane est à égalité.", gagnee: "Ta lane est gagnée.", gagnee_net: "Ta lane est largement gagnée."};
function farm(p) {
  if (!p.comptee || !p.farm_lu?.lignes?.length) return null;
  const {lignes, qui, mots, lane} = p.farm_lu, net = (k, a, b) => b && Math.abs(a - b) / b >= .15 ? (a > b) === (k !== "trou") ? "bien" : "mal" : "";
  const table = el("div", "table", el("table", "farm", el("thead", "", el("tr", "", el("th"), ...lignes.map(l => el("th", "", l.quand)))),
    el("tbody", "", ...FARM.filter(([k]) => lignes.some(l => l[k])).map(([k, nom, ecrire]) => el("tr", "", el("td", "", nom), ...lignes.map(l => el("td", net(k, ...(l[k] ?? [0, 0])), l[k] ? ecrire(l[k][0]) : "–", l[k] ? el("small", "", ecrire(l[k][1])) : null)))))));
  const t = dansLaPartie("farm", "Ton farm", 0, ...(mots.length ? mots : ["Rien de net à corriger dans ton farm."]).map(m => el("p", "", ...riche(m))),
    el("p", "note", `En grand : toi. En petit : ${qui}.`), lane ? el("p", "note", SORTIES[lane[0]], ` Après 9 min, les souls, la jungle, les caisses et les kills sont comparés à ${nombre(lane[1])} joueurs Eternus sortis de lane dans le même état, avec le même héros.`) : null, table);
  t.dataset.preuve = "farm";
  return t;
}
// Tes achats, à côté de ceux des joueurs Eternus avec le même héros (achats.py). Seules les morts les poches pleines sont un reproche : la liste n'est qu'une habitude.
function achats(p) {
  const a = p.achats_lus;
  if (!a || !p.comptee) return null;
  const objet = (nom, taille = 34) => image(p.icones?.[nom], taille, "objet"), minute = m => `vers ${m} min`;
  const [n, total, eux, instants] = a.riches ?? [], repere = eux < 1 ? "moins d'une" : `environ ${Math.round(eux)}`;
  const poches = total >= 3 ? el("div", "", el("p", a.trop ? "mal" : n ? "" : "bien", !n ? `Sur tes ${total} morts après 9 min, aucune avec de quoi acheter un objet à 3 200 souls.`
    : n === 1 ? `Sur tes ${total} morts après 9 min, une seule avec de quoi acheter un objet à 3 200 souls. Aux mêmes minutes, un joueur Eternus en aurait ${repere}.`
      : `Sur tes ${total} morts après 9 min, ${n} avec de quoi acheter un objet à 3 200 souls. Aux mêmes minutes, un joueur Eternus en aurait ${repere}.`),
    n ? el("p", "note", `À ${instants.map(horloge).join(", ")}. C'est une estimation : le jeu relève tes souls toutes les 3 à 5 minutes.`) : null) : null;
  const ligne = ([t, nom, prix, vendu, part, m]) => el("li", "", el("span", "heure", horloge(t)), objet(nom) ?? el("i"), el("div", "", el("b", "", nom), el("small", "", `${nombre(prix)} souls`), vendu ? el("small", "", `Vendu à ${horloge(vendu)}`) : null),
    a.parties ? el("small", "eux", part ? `${part} %, ${minute(m)}` : "moins de 10 %") : null);
  // Le conseil qui explique un objet manquant : « Prendre Grit vers 7 minutes », jamais « Vendre… » ni « … contre Slowing Hex ».
  const o = etat.onglets.find(o => o.heros && o.titre === p.heros), explique = nom => o?.regles.find(r => /^(Prendre|Acheter) /.test(r.titre) && r.titre.replace(/^\S+ (.* et )?/, "").startsWith(nom));
  const raisons = [...new Set(a.manquent.map(([nom]) => explique(nom)).filter(Boolean))];
  const moments = [["Avant 9 min", 0, 540], ["De 9 à 20 min", 540, 1200], ["Après 20 min", 1200, Infinity]].map(([titre, de, fin]) => [titre, a.liste.filter(x => x[0] >= de && x[0] < fin)]).filter(([, l]) => l.length);
  return dansLaPartie("achats", "Tes achats", a.liste.length, poches,
    a.manquent.length ? el("div", "", el("h4", "", "Souvent achetés par les Eternus, pas par toi"), el("div", "objets", ...a.manquent.map(([nom, part, m]) => el("span", "", objet(nom, 30), el("span", "", el("b", "", nom), el("small", "", `${part} %, ${minute(m)}`))))), ...raisons.map(r => el("p", "", "Le conseil : ", versConseil(o.nom, r.titre)))) : null,
    a.parties ? el("p", "note", `À droite : combien de joueurs Eternus achètent cet objet avec ${p.heros}, et quand (${nombre(a.parties)} parties de décembre). Un autre build, ou une autre équipe en face, peut demander d'autres objets.`) : null,
    ...moments.map(([titre, l]) => el("div", "", el("h4", "", titre), el("ol", "achats", ...l.map(ligne)))));
}
// La page d'une partie tient en deux temps : la consigne avec sa scène et le résumé se lisent tout de suite ; le reste attend, une rubrique fermée par sujet.
function partie(p, q) {
  return [p.comptee ? null : el("p", "note", "Partie spéciale ou non comptée : elle n'entre pas dans ton profil ni dans ton suivi."),
    aRetenir(p, q), consigneTenue(p), global(p), attendreLeReplay(p), pourquoiRevoir(p, q), choix(p), question(p), mortsDeLaPartie(p), phases(p), farm(p), achats(p),
    dansLaPartie("chiffres", "Tous les chiffres de la partie", 0, preuves(p, q), courbe(p), ...details(p))].filter(Boolean);
}
// Avec un tournant à raconter, sa courbe occupe toute une colonne ; sinon les tuiles vont par deux.
function details(p) {
  const [a, b, c, d, e] = [revue(p), avance(p), origine(p), degats(p), deplacements(p.deplacements, p.heros)];
  if (!a || !b || !c) return [el("div", "tuiles paires", a, b, c, d, e)];
  if (!d || !e) (d ?? e)?.classList.add("large");
  return [el("div", "tuiles paires", el("div", "pile", a, c), b), el("div", "tuiles paires", d, e)];
}
// Toutes tes parties : on choisit un héros, un résultat, puis la partie à ouvrir. Chacune a sa page, #/partie-<numéro>.
const TRI = {heros: "", resultat: "", ordre: "utile", combien: 10}, PARTIES = {};  // PARTIES : celles déjà chargées
try { Object.assign(TRI, JSON.parse(localStorage.getItem("unlock-tri")) ?? {}); } catch { /* rien de gardé */ }
const idPartie = nom => /^partie-(\d+)$/.exec(nom)?.[1];
const parUtilite = () => TRI.ordre === "utile" && (etat.toutes ?? []).some(p => p.pertinence);
const triees = () => {
  const l = (etat.toutes ?? []).filter(p => (!TRI.heros || p.heros === TRI.heros) && (!TRI.resultat || p.victoire === (TRI.resultat === "v")));
  return parUtilite() ? l.sort((a, b) => (b.pertinence?.note ?? 0) - (a.pertinence?.note ?? 0) || b.date - a.date) : l;
};
// La note sur 10 dit ce que la partie peut t'apprendre, pas si tu as bien joué (pertinence.py).
function jauge(q) {
  const s = el("span", `jauge n${q.niveau}`), i = el("i"), sur10 = Math.floor(q.note / 10 + .5);
  i.style.width = `${Math.max(3, q.note)}%`;
  s.append(el("span", "piste", i), el("b", "", `${sur10}/10`), el("small", "", q.mot));
  return s;
}
const motsCles = mots => el("span", "mots-cles", ...(mots ?? []).map(([mot, ton, sens]) => Object.assign(el("span", ton, mot), {title: sens})));
const travaille = h => (etat.profil_de?.length ? etat.profil_de : etat.onglets.filter(o => o.heros && !o.autre).map(o => o.titre)).includes(h);  // les héros que tu travailles d'abord
function rangee(p) {
  const b = bouton("rangee", () => { retour = null; aller(`partie-${p.id}`); enHaut(0); }, portrait(p.heros, 44), el("span", "", el("b", "", p.heros), el("small", "", p.classee ? "Ranked, " : "", jour(p))),
    el("span", p.victoire ? "pastille v" : "pastille d", p.victoire ? "Victoire" : "Défaite"), el("span", "kda", p.kda.join(" / ")), el("span", "temps", p.duree), el("span", "mot", p.lecon ? `${p.lecon.mot[0].toUpperCase()}${p.lecon.mot.slice(1)} : ${p.lecon.texte[0].toLowerCase()}${p.lecon.texte.slice(1)}` : p.mot || "Voir les explications"));
  if (p.mots_cles?.length) b.append(motsCles(p.mots_cles));
  if (p.pertinence && p.comptee) { const j = jauge(p.pertinence); j.prepend(el("span", "quoi", "À apprendre")); b.append(j); }
  b.dataset.partie = p.id;
  return b;
}
// La plus récente, avec ce qu'il faut en retenir : ici et sur l'accueil.
function derniereEnLigne(d) {
  const p = d.parties[0], q = d.toutes?.find(q => q.id === p.id);
  return q ? rangee(q) : null;
}
const saConsigne = p => p?.comptee && p.essentiel ? el("section", "retenir", consigne(p), direLaTenue(p)) : null;
function direLaTenue(p) {  // une ligne, sous la nouvelle consigne : le détail est dans la partie
  const t = tenue(p);
  return t && el("p", "tenue note", `${t.titre}. `, bouton("lien", () => { retour = null; aller(`partie-${p.id}`); chargerPartie(String(p.id)).then(() => setTimeout(() => { const r = $("p-tenue"); if (r) { r.open = true; r.scrollIntoView({block: "center"}); } })); }, "Voir pourquoi"));
}
function toutes() {
  const total = etat.toutes ?? [];
  if (total.length < 2) return [];
  const noms = total.map(p => p.heros), heros = [...new Set(noms)].map(h => [h, noms.filter(x => x === h).length]).sort((a, b) => travaille(b[0]) - travaille(a[0]) || b[1] - a[1]);
  if (TRI.heros && !noms.includes(TRI.heros)) TRI.heros = "";
  const refaire = (quoi, v) => { TRI[quoi] = v; TRI.combien = 10; try { localStorage.setItem("unlock-tri", JSON.stringify({heros: TRI.heros, resultat: TRI.resultat, ordre: TRI.ordre})); } catch { /* tant pis */ } $("avant").replaceChildren(...toutes()); $("avant").querySelector(`[data-tri="${quoi}${v}"]`)?.focus({preventScroll: true}); };
  const choix = (quoi, v, ...mots) => { const b = bouton("", () => refaire(quoi, v), ...mots); b.dataset.tri = quoi + v; b.setAttribute("aria-pressed", TRI[quoi] === v); return b; };
  const l = triees(), gagnees = l.filter(p => p.victoire).length;
  const parHeros = el("div", "tri-heros", choix("heros", "", "Tous"), ...heros.map(([h, n]) => { const b = choix("heros", h, portrait(h, 30), h, el("small", "", String(n))); b.setAttribute("aria-label", `${h}, ${pluriel(n, "partie")}`); return b; }));
  const ordre = total.some(p => p.pertinence) && el("select", "ordre", ...[["utile", "À revoir d'abord"], ["date", "Les plus récentes"]].map(([v, mot]) => Object.assign(el("option", "", mot), {value: v})));
  if (ordre) { ordre.id = "ordre"; ordre.value = TRI.ordre; ordre.setAttribute("aria-label", "Ranger tes parties"); ordre.onchange = () => { refaire("ordre", ordre.value); $("ordre").focus({preventScroll: true}); }; }
  // Trois parties, trois leçons différentes : la plus utile de chaque sujet.
  // Sans filtre, la dernière partie est déjà montrée au-dessus : elle n'est pas répétée ici.
  const dessous = TRI.heros || TRI.resultat ? l : l.filter(p => p.id !== etat.parties?.[0]?.id);
  const sujets = new Set(), trois = parUtilite() && !TRI.resultat ? dessous.filter(p => p.pertinence?.niveau >= 2 && p.lecon?.ton === "mal" && !sujets.has(p.lecon.mot) && sujets.add(p.lecon.mot)).slice(0, 3) : [], reste = trois.length === 3 ? dessous.filter(p => !trois.includes(p)) : dessous;
  return [el("div", "titre-et-tri", el("h2", "", "Tes parties"), ordre || null), parHeros,
    el("div", "ranger tri-resultat", choix("resultat", "", "Toutes"), choix("resultat", "v", "Victoires"), choix("resultat", "d", "Défaites")),
    el("p", "note", l.length ? `${TRI.heros ? `${TRI.heros} : ` : ""}${pluriel(l.length, "partie")}${TRI.resultat ? "" : `, ${pluriel(gagnees, "victoire")}`}. ${parUtilite() ? "La note sur 10 dit ce que tu peux y apprendre, pas si tu as bien joué." : "Choisis-en une pour la voir en détail."}` : "Aucune partie comme ça pour l'instant."),
    ...(trois.length === 3 ? [el("h3", "", "Trois à revoir, trois leçons différentes"), ...trois.map(p => rangee(p)), el("h3", "", "Les autres")] : []),
    ...reste.slice(0, reste.length - TRI.combien < 2 ? reste.length : TRI.combien).map(p => rangee(p)),
    reste.length - TRI.combien > 1 ? bouton("second", () => { const d = TRI.combien; TRI.combien += 20; $("avant").replaceChildren(...toutes()); $("avant").querySelectorAll(".rangee")[d]?.focus({preventScroll: true}); }, `Voir ${Math.min(20, reste.length - TRI.combien)} parties de plus`) : null].filter(Boolean);
}
async function chargerPartie(id) {
  const deja = etat.parties?.find(p => String(p.id) === id && !p.courte);  // courte : juste de quoi classer les conseils
  if (deja) return PARTIES[id] = deja;
  if (PARTIES[id]) return PARTIES[id];
  const r = await fetch(`/partie/${id}.json`);
  if (!r.ok) throw Object.assign(new Error("partie"), {absente: r.status === 404});
  return PARTIES[id] = await r.json();
}
function pageDePartie(p) {
  let l = triees(), i = l.findIndex(q => q.id === p.id);
  if (i < 0) { l = etat.toutes ?? []; i = l.findIndex(q => q.id === p.id); }  // ouverte par un lien : hors du tri choisi
  const vers = (q, mot) => { const b = bouton("second", () => { aller(`partie-${q.id}`); enHaut(0); }, mot); b.disabled = !q; return b; };
  const avant = i > 0 ? l[i - 1] : null;
  const pas = () => el("nav", "pas-a-pas", ...(parUtilite() ? [vers(avant, "← Plus utile"), bouton("second", versListe, "Toutes"), vers(l[i + 1], "Suivante à revoir →")]
    : [vers(l[i + 1], "← Plus ancienne"), bouton("second", versListe, "Toutes"), vers(avant, "Plus récente →")]));
  const seule = l.length < 2;  // la page publique n'a qu'un exemple : pas de voisine
  return [seule ? null : pas(), p.inventee ? el("section", "demo", el("p", "", "Partie inventée, pour te montrer. Les tiennes auront la même page."), bouton("second", versListe, "Voir mes parties")) : null, el("div", "tete", portrait(p.heros, 64), el("div", "", el("h2", "", p.heros), el("p", "note", p.classee ? "Ranked, " : "", jour(p))), bilan(p)), ...partie(p, l[i]), seule ? bouton("second", versListe, p.inventee ? "Voir mes parties" : "Toutes") : pas()].filter(Boolean);
}
function versListe() {
  const id = idPartie(ouvert);
  retour = null; aller("parties"); surLaListe(id);
}
function surLaListe(id) {
  const rang = triees().findIndex(p => String(p.id) === id);
  if (rang >= TRI.combien) TRI.combien = rang + 1;
  $("avant").replaceChildren(...toutes());
  const b = $("derniere").querySelector(`.rangee[data-partie="${id}"]`) ?? $("avant").querySelector(`[data-partie="${id}"]`);
  (b ?? $("avant")).scrollIntoView({block: "center", behavior: "instant"}); b?.focus({preventScroll: true});
}
// Une partie déjà affichée reste en place : la mort choisie est toujours là quand on revient d'un conseil.
function montrerPartie(id) {
  const place = $("partie");
  if (place.dataset.id === id) return;
  place.dataset.id = id;
  if (PARTIES[id]) return place.replaceChildren(...pageDePartie(PARTIES[id]));
  place.replaceChildren(el("p", "vide", "Chargement de la partie…"));
  chargerPartie(id).then(p => { if (place.dataset.id === id) place.replaceChildren(...pageDePartie(p)); },
    e => { if (place.dataset.id === id) { place.replaceChildren(el("p", "vide", e.absente ? "Cette partie n'est plus dans ta liste." : "La partie n'a pas pu être chargée."), bouton("second", versListe, "Toutes mes parties")); delete place.dataset.id; } });
}

// ---------------------------------------------------------------- profil

const PROFIL = {qui: 0, quand: 0};  // de quels héros, et sur quelle période
function profil(d) {
  const tous = d.profils?.length ? d.profils : [{nom: "", periodes: [{nombre: d.nombre, profil: d.profil}]}], groupe = tous[PROFIL.qui] ?? tous[0], {nombre: n, profil: P} = groupe.periodes[PROFIL.quand] ?? groupe.periodes[0];
  const cles = Object.keys(MESURES).filter(k => P[k]);
  if (!cles.length) return [];
  const choisir = (quoi, v, ...mots) => { const b = bouton("", () => { PROFIL[quoi] = v; if (quoi === "qui") PROFIL.quand = 0; $("profil").replaceChildren(...profil(etat)); $(`profil-${quoi}-${v}`).focus({preventScroll: true}); }, ...mots); b.id = `profil-${quoi}-${v}`; b.setAttribute("aria-pressed", PROFIL[quoi] === v); return b; };
  // Un seul sujet à la fois : l'objectif, tant qu'il y en a un.
  const ordre = [...cles].sort((a, b) => P[a].z - P[b].z), but = d.objectif?.axe, bas = P[but] ? but : ordre[0], haut = ordre.at(-1), net = (k, avis) => P[k].avis === avis;
  const tuile = (k, titre, classe) => {
    const q = P[k], lien = lienPour(k, monHeros()), t = el("section", `tuile ${classe}`, el("p", "sur", titre), comparaison(k, [q.moi, q.equipe]));
    if (classe === "faible" && lien) t.append(el("p", "", "Pour progresser : ", lien));
    return t;
  };
  const AVIS = {fort: ["bien", "point fort"], faible: ["mal", "point faible"], moyen: ["", "dans la moyenne"]};
  const table = el("table", "", el("thead", "", el("tr", "", ...["", "Toi", "Eux", ""].map(t => el("th", "", t)))), el("tbody", "", ...cles.map(k => {
    const q = P[k], [classe, mot] = AVIS[q.avis];
    return el("tr", "", el("td", "", MESURES[k]), el("td", "", valeur(k, q.moi)), el("td", "", valeur(k, q.equipe)), el("td", classe, k === but ? `${mot}, ton point à travailler` : mot));
  })));
  const suivi = h => d.onglets.some(o => o.heros && !o.autre && o.titre === h);  // les héros que tu travailles d'abord
  const pas = Object.entries(d.pas ?? {}).filter(([h]) => d.reperes?.[h]).sort((a, b) => (b[0] === monHeros()) - (a[0] === monHeros()) || suivi(b[0]) - suivi(a[0]) || b[1].parties - a[1].parties).slice(0, 2);
  return [progres(d), tendances(d), el("h2", "", "Ton profil"),
    tous.length > 1 ? el("div", "tri-heros", ...tous.map((g, i) => choisir("qui", i, d.images?.heros?.[g.nom] ? portrait(g.nom, 30) : null, g.nom, el("small", "", String(g.periodes[0].nombre))))) : null,
    groupe.periodes.length > 1 ? el("div", "ranger tri-resultat", ...groupe.periodes.map((q, i) => choisir("quand", i, i ? `Les ${q.nombre} dernières` : "Toutes"))) : null,
    el("p", "note", `${groupe.nom ? `${groupe.nom}, ` : ""}${pluriel(n, "partie")}.`, d.ranked ? " Seulement tes parties ranked." : ""),
    el("div", "tuiles", tuile(bas, bas === but ? "À surveiller : ton point à travailler" : net(bas, "faible") ? "Ton point faible" : "Le plus à surveiller", "faible"), tuile(haut, net(haut, "fort") ? "Ton point fort" : "Ce que tu fais le mieux", "fort")),
    plier("profil", `Voir les ${cles.length} mesures`, el("div", "table", table), el("p", "note", "Moyennes par partie. « Eux » : tes adversaires de lane pour les chiffres à 9 min, tes coéquipiers pour les autres. Sauf pour les morts, leurs chiffres sont ramenés à ton héros : certains frappent naturellement plus les structures.")),
    pas.length ? plier("pas", "Bonus : tes déplacements", el("div", "tuiles paires", ...pas.map(([h, m]) => deplacements(m, h, m.parties)))) : null].filter(Boolean);
}
// En haut de l'onglet : ses parties d'un côté, son profil de l'autre, et l'objectif en une ligne.
function raccourcis(d) {
  if (!d.parties?.length) return [];
  const versPage = nom => () => { retour = null; aller(nom); enHaut(0); };
  const n = el("nav", "deux-pages", ...[["parties", "Parties"], ["profil", "Profil et objectif"]].map(([nom, titre]) => { const b = bouton("", versPage(nom), titre); b.dataset.page = nom; return b; }));
  n.setAttribute("aria-label", "Tes parties");
  return [n, d.objectif ? bouton("but-court", versPage("profil"), el("span", "", el("small", "", "Ton point à travailler"), el("b", "", butDe(d.objectif))), suiviDesParties(d)) : null].filter(Boolean);
}

// ---------------------------------------------------------------- conseils

// Le moment exact, lu sur place : rien ne vient de YouTube avant d'appuyer. Une page qui ne peut pas l'afficher ouvre YouTube.
function lecteur(s, titre = "Voir le vrai moment", fond = null, format = "") {
  if (!s) return null;
  fond?.querySelector("svg")?.setAttribute("preserveAspectRatio", "xMidYMid slice");
  const video = encodeURIComponent(s.video), a = el("a", `lecteur ${format}`, fond ?? image(`https://i.ytimg.com/vi/${video}/hq2.jpg`, 480, "", ""), el("i", "", "▶"), el("span", "", el("b", "", titre), el("small", "", s.seconde ? `${s.titre}, à ${horloge(s.seconde)}` : s.titre)));
  a.href = `https://www.youtube.com/watch?v=${video}&t=${Number(s.seconde)}s`; a.target = "_blank"; a.rel = "noopener";
  if (/^(127\.0\.0\.1|localhost|.+\.github\.io)$/.test(location.hostname)) a.addEventListener("click", e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const f = document.createElement("iframe");
    f.className = `lecteur ${format}`; f.title = s.titre; f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture"; f.allowFullscreen = true; f.referrerPolicy = "strict-origin-when-cross-origin";
    f.src = `https://www.youtube.com/embed/${video}?start=${Math.max(0, Number(s.seconde) - 3)}&autoplay=1&playsinline=1&rel=0`;
    a.replaceWith(f); f.focus();
  });
  return a;
}
// Trois des meilleurs joueurs du monde sur Paradox, mesurés sur leurs parties publiques depuis City Never Sleeps (deadlock-api.com, 27 décembre 2026), et leurs adversaires de lane.
const PROS = [["structures9", "Dégâts aux structures", 2045, 1015], ["jungle9", "Souls de jungle", 1004, 668], ["caisses9", "Souls des caisses", 781, 692], ["denies", "Denies", 2.5, 1.2], ["sbires9", "Sbires tués", 23, 23]];
function pros() {
  const p = etat.profil ?? {}, toi = PROS.some(([k]) => p[k]), dire = (k, x) => x == null ? "–" : k === "sbires9" ? String(Math.round(x)) : valeur(k, Math.round(x * 10) / 10);
  const table = el("table", "pros", el("thead", "", el("tr", "", ...["", ...(toi ? ["Toi"] : []), "Les meilleurs", "En face d'eux"].map(n => el("th", "", n)))),
    el("tbody", "", ...PROS.filter(([k]) => !toi || p[k]).map(([k, nom, eux, face]) => { const titre = el("th", "", nom); titre.scope = "row"; return el("tr", "", titre, toi ? el("td", "toi", dire(k, p[k]?.moi)) : null, el("td", "", dire(k, eux)), el("td", "face", dire(k, face))); })));
  return el("section", "", el("p", "", "Ils ne tuent pas plus de sbires que leurs adversaires. Ils tapent le Guardian deux fois plus, et remplissent leurs temps morts avec la jungle et les caisses."),
    el("div", "table", table), el("p", "faire", "Quand ta wave est poussée, tire sur le Guardian, puis va aux caisses et reviens pour la wave suivante."),
    el("p", "note", "Moyennes à 9 min de trois des meilleurs joueurs du monde sur Paradox, 491 parties. Ça dépend du héros : les meilleurs avec Violet font environ 900 dégâts aux structures à 9 min."));
}
// Les trois lanes de la carte actuelle, filmées en caméra libre. Seule l'image de York existe : les autres montrent leur plan.
const SURVOLS = [["Broadway, la mid lane", "bleue", 167], ["Greenwich, la verte", "verte", 215], ["York, la jaune", "jaune", 294]];
const survols = ctx => el("div", "survols", ...SURVOLS.map(([nom, lane, seconde]) =>
  lecteur({titre: "New Update Guide (zwordz)", video: "XAO2YvPjKoo", seconde}, nom, apercu({type: "scenes", scenes: [{lane, calques: ["structures"], pions: []}]}, ctx))));
// Ouvre YouTube à la bonne seconde.
function lien(s, classe, ...contenu) {
  const a = el("a", classe, ...contenu);
  a.href = `https://www.youtube.com/watch?v=${encodeURIComponent(s.video)}&t=${Number(s.seconde)}s`;
  a.target = "_blank"; a.rel = "noopener";
  return a;
}
const vignette = video => { const i = image(`https://i.ytimg.com/vi/${encodeURIComponent(video)}/mqdefault.jpg`, 128, "", ""); i.height = 72; return i; };
// Une vignette par vidéo, et un lien par passage, à la bonne seconde.
function liens(regle) {
  const videos = {};
  for (const s of regle.sources) (videos[s.video] ??= []).push(s);
  const jour = j => new Date(`${j}T12:00:00`).toLocaleDateString(LOCALE, {day: "numeric", month: "long", year: "numeric"}), revu = regle.revu;
  const dit = regle.date ? revu ? `Vidéo du ${jour(regle.date)}.` : `Vidéo du ${jour(regle.date)}. Un patch sorti depuis a pu changer les chiffres.` : revu ? "Date de la vidéo inconnue." : "Date de la vidéo inconnue : vérifie les chiffres en jeu.";
  return plier(`sources-${regle.titre}`, "D'où ça vient", el("div", "videos", el("p", "note datee", CERTITUDES[regle.certitude] ? `${CERTITUDES[regle.certitude][1]} ` : "", `${dit} `, revu ? `Relu avec les notes de patch jusqu'au ${jour(regle.revu)}.` : ""), ...Object.values(videos).map(passages => {
    const [s] = passages, v = lien(s, "vignette", vignette(s.video), el("i", "", "▶"));
    v.setAttribute("aria-label", `Voir ${s.titre} à ${horloge(s.seconde)}`);
    return el("div", "", v, el("span", "", el("b", "", s.titre), el("span", "passages", ...[...passages].sort((a, b) => a.seconde - b.seconde).slice(0, 8).map(q => lien(q, "", el("u", "", horloge(q.seconde)), ` ${q.quoi ?? "voir ce passage"}`))), notesDeLaSource(s.video)));
  })));
}
function detail(r, ctx) {
  const dessins = r.schema ? JSON.stringify(r.schema) : "", objets = (r.objets ?? []).filter(([nom]) => !dessins.includes(`"${nom}"`));
  return [schema(r.schema, ctx), lecteur(r.sources?.[0]), el("div", "mots", el("div", "", el("p", "faire", ...riche(r.quoi_faire)), r.details ? el("p", "", ...riche(r.details)) : null,
    objets.length ? el("div", "objets", ...objets.map(([nom, , adresse]) => el("span", "", image(adresse, 30), nom))) : null),
    el("div", "", el("p", "erreur", el("b", "", "✗ Erreur fréquente"), ...riche(r.erreur)))), liens(r)].filter(Boolean);
}
// Un enchaînement se lit en largeur : le texte passe dessous.
const corps = (r, ctx) => el("div", ["scenes", "duel", "jauge"].includes(r.schema?.type) && r.schema.scenes.length < 3 ? "corps" : "corps large", ...detail(r, ctx));
// Ce qui compte pour toi : ton point faible, puis tes morts récentes.
function classer(d) {
  const donnes = d.parties.flatMap(p => p.morts).map(m => trouver(m.conseil)?.titre), reponses = r => donnes.filter(t => t === r.titre).length;
  const faibles = r => (r.pour ?? []).filter(k => d.profil[k]?.avis === "faible");
  const objectif = r => Boolean(d.objectif && r.pour?.includes(d.objectif.axe));
  const poids = r => 6 * faibles(r).length + 6 * objectif(r) + reponses(r) + (r.pour ?? []).reduce((n, k) => n + d.parties.filter(p => p.revue.includes(k)).length, 0) / 10;
  const pourquoi = r => objectif(r) ? "Ton objectif du moment" : faibles(r).length ? `Ton point faible : ${faibles(r).map(k => MESURES[k].toLowerCase()).join(", ")}`
    : reponses(r) > 1 ? `Répond à ${reponses(r)} de tes morts récentes` : null;
  return {poids, pourquoi};
}
// Général : la base, pour tout le monde. Intermédiaire : les minutages et la lecture du jeu. Avancé : ce qui demande d'anticiper ou de prendre un risque calculé.
const NIVEAUX = {general: "Général", intermediaire: "Intermédiaire", avance: "Avancé"};
let niveau = "", phase = "", certitude = "";
// Quand le conseil sert. Sans phase, il vaut toute la partie : il reste dans chaque choix.
const PHASES = {lane: "Avant 9 min", mid: "De 9 à 20 min", late: "Après 20 min"};
const filtre = () => niveau || phase || certitude;
const toutMontrer = () => { niveau = phase = certitude = ""; };
const passe = (r, n = niveau, p = phase, c = certitude) => (!n || r.niveau === n) && (!p || !r.phase || r.phase.includes(p)) && (!c || r.certitude === c);
function parPhaseEtCertitude(regles, suite) {
  const un = (id, nom, tout, choix, valeur, garde, changer) => {
    const nombres = Object.keys(choix).map(k => regles.filter(r => garde(r, k)).length), total = regles.filter(r => garde(r, "")).length;
    if (!valeur && nombres.every(n => !n || n === total)) return null;  // ce choix ne trierait rien
    const s = el("select", "ordre", ...[["", tout, total], ...Object.entries(choix).map(([k, mot], i) => [k, mot, nombres[i]])].map(([k, mot, n]) => { const o = el("option", "", `${traduire(mot)} (${n})`); o.value = k; o.disabled = k && !n; return o; }));
    s.id = id; s.value = valeur; s.onchange = () => { changer(s.value); suite(); $(id)?.focus({preventScroll: true}); };
    return el("label", "", el("span", "", nom), s);
  };
  const l = [un("filtre-phase", "Moment", "Toutes les phases", PHASES, phase, (r, k) => passe(r, niveau, k), v => { phase = v; }),
    un("filtre-certitude", "Preuve", "Toutes", Object.fromEntries(Object.entries(CERTITUDES).map(([k, [mot]]) => [k, mot])), certitude, (r, k) => passe(r, niveau, phase, k), v => { certitude = v; })].filter(Boolean);
  return l.length || filtre() ? el("div", "filtres", ...l, phase || certitude ? bouton("lien", () => { toutMontrer(); suite(); }, "Tout montrer") : null) : null;
}
function parNiveau(regles) {
  const choix = [["", "Tous"], ...Object.entries(NIVEAUX)].map(([cle, titre]) => {
    const n = regles.filter(r => passe(r, cle)).length;
    const b = bouton("", () => { niveau = cle; ouvrir(ouvert); $(`niveau-${cle}`).focus({preventScroll: true}); }, titre, el("small", "", String(n)));
    b.id = `niveau-${cle}`; b.disabled = !n; b.setAttribute("aria-pressed", niveau === cle); b.setAttribute("aria-label", `${titre}, ${pluriel(n, "conseil")}`);
    return b;
  });
  const rang = el("div", "ranger niveaux", ...choix);
  rang.setAttribute("role", "group"); rang.setAttribute("aria-label", "Niveau des conseils");
  return rang;
}
// Ce qui appuie le conseil : des parties mesurées, plusieurs joueurs, ou un seul.
const CERTITUDES = {mesure: ["Mesuré", "Vérifié aussi avec des chiffres de vraies parties."], plusieurs: ["Plusieurs sources", "Plusieurs joueurs le conseillent ou le font."], un: ["Une source", "Une seule source le dit : à essayer, sans certitude."]};
const etiquettes = (note, r) => [note ? el("small", "etiquette", note) : null, r.niveau ? el("small", `niveau ${r.niveau}`, NIVEAUX[r.niveau]) : null, CERTITUDES[r.certitude] ? el("small", "niveau certitude", CERTITUDES[r.certitude][0]) : null];
const etroit = () => matchMedia("(max-width:900px)").matches;
// Sans partie analysée, rien n'est « à toi » : ce sont les conseils les plus importants pour tout le monde.
const titrePriorites = () => etat.nombre ? "Tes 3 priorités" : "Les 3 essentiels";
// Un conseil replié. Son contenu n'est dessiné qu'à l'ouverture.
function pliable(r, heros, note, rang) {
  const ctx = contexte(heros, r.icones);
  const c = el("details", "conseil", el("summary", "", apercu(r.schema, ctx), el("span", "", el("b", "", rang ? el("i", "no", String(rang)) : null, r.titre), ...etiquettes(note, r))));
  c.dataset.titre = r.titre; c.dataset.id = r.titre;
  c.remplir = () => { if (c.open && c.children.length === 1) c.append(corps(r, ctx)); };
  c.addEventListener("toggle", c.remplir);
  return c;
}

// La recherche : tous les mots tapés doivent être dans le conseil, sans tenir compte des accents.
let cherche = "";
const simple = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
// Ce qu'on tape, et le mot du jeu qui veut dire la même chose.
const SYNONYMES = {urne: ["urn"], gardien: ["guardian"], marcheur: ["walker"], denier: ["deny", "denie"], refuser: ["deny", "denie"], ulti: ["ult"], ultime: ["ult"], ultimate: ["ult"], teleporteur: ["zipline", "teleport"], teleportation: ["zipline", "teleport"], tyrolienne: ["zipline"], boutique: ["shop"], magasin: ["shop"], ame: ["soul"], tour: ["guardian", "walker"], tourelle: ["guardian", "walker"],
  vague: ["wave"], creep: ["sbire"], minion: ["sbire"], mob: ["sbire", "camp"], boite: ["caisse"], box: ["caisse"], argent: ["soul"], vie: ["vie", "pv"], hp: ["vie", "pv"], esquive: ["dash"], glissade: ["slide"], chauve: ["bat"], boss: ["mid boss", "patron"], base: ["base"], duel: ["duel"], cooldown: ["cooldown", "recharge"]};
// Une seule lettre fausse, en trop, oubliée, ou deux lettres inversées.
function presque(a, b) {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0; while (i < a.length && a[i] === b[i]) i++;
  const [x, y] = [a.slice(i), b.slice(i)];
  return x.slice(1) === y.slice(1) || x === y.slice(1) || x.slice(1) === y || x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2);
}
function trouves(mots) {
  const textes = etat.onglets.flatMap(o => o.regles.map(r => ({o, r, titre: simple(traduire(r.titre)), tout: simple([r.titre, r.quoi_faire, r.details, r.erreur, r.groupe, o.titre].filter(Boolean).flatMap(s => LANGUE === "fr" ? s : [traduire(s), s]).join(" "))})));
  const test = x => { const court = x.replace(/s$/, ""); return new RegExp(`(^|[^a-z0-9])${court}${court.length > 3 ? "" : "s?(?![a-z0-9]|-toi)"}`); };  // « bats » trouve les bats, pas les combats
  let vocabulaire = null;
  const m = simple(mots).split(/[^a-z0-9]+/).filter(Boolean).map(x => {
    const court = x.replace(/s$/, ""), sens = SYNONYMES[court] ?? (textes.some(q => test(x).test(q.tout)) || court.length < 5 || Object.keys(etat.images?.heros ?? {}).some(h => simple(h) === x) ? [x] : null);  // trop court, ou un nom de héros : on ne corrige pas
    if (sens) return sens.map(test);
    vocabulaire ??= [...new Set(textes.flatMap(q => q.tout.split(/[^a-z0-9]+/)))].filter(v => v.length > 3);
    const proches = [...vocabulaire, ...Object.keys(SYNONYMES)].filter(v => presque(court, v.replace(/s$/, ""))).flatMap(v => SYNONYMES[v] ?? [v]);
    return (proches.length ? proches : [x]).map(test);
  });
  if (!m.length) return [];
  return textes.map(({o, r, titre, tout}) => ({o, r, n: m.every(l => l.some(x => x.test(tout))) ? 1 + m.filter(l => l.some(x => x.test(titre))).length : 0})).filter(x => x.n).sort((a, b) => b.n - a.n);
}
function recherche() {
  const champ = Object.assign(el("input", ""), {id: "champ", type: "search", value: cherche, placeholder: "Un mot : bats, wave, Walker…", autocomplete: "off", enterKeyHint: "search"});
  champ.setAttribute("aria-label", "Chercher un conseil");
  const tris = el("div", ""), combien = el("p", "note"), liste = el("div", "grille"), idees = el("nav", "puces", ...["healing bats", "wave", "caisses", "Guardian", "Walker", "pont"].filter(x => trouves(x).length)
    .map(x => bouton("puce", () => { champ.value = traduire(x); chercher(); }, x)));
  combien.setAttribute("role", "status");
  function chercher() {
    cherche = champ.value;
    const bruts = trouves(cherche), vide = !cherche.trim();
    niveau = "";  // la recherche ne montre pas ce tri : il cacherait des conseils sans le dire
    if (!vide && bruts.length && !bruts.some(x => passe(x.r))) toutMontrer();
    const t = bruts.filter(x => passe(x.r));
    tris.replaceChildren(...[bruts.length > 1 ? parPhaseEtCertitude(bruts.map(x => x.r), chercher) : null].filter(Boolean));
    combien.textContent = vide ? "Essaie par exemple :" : t.length ? `${pluriel(t.length, "conseil")}` : "Aucun conseil avec ces mots. Essaie un seul mot, ou :";
    idees.hidden = !vide && t.length > 0;
    liste.replaceChildren(...t.map(({o, r}) => pliable(r, o.heros ? o.titre : monHeros(), o.titre)));
  }
  champ.oninput = chercher; champ.onkeydown = e => { if (e.key === "Enter") champ.blur(); };
  chercher();
  return [el("h1", "", "Chercher un conseil"), champ, tris, combien, idees, liste];
}

// ---------------------------------------------------------------- carnet

// Toutes les notes prises dans les vidéos, telles quelles. Elles pèsent lourd : on ne les lit que si on les ouvre.
const CARNET = {liste: null, quand: 0, videos: {}, encours: null};
const QUAND = {lane: "avant 9 min", milieu: "de 9 à 25 min", fin: "après 25 min", devant: "quand vous êtes devant", a_egalite: "à égalité", derriere: "quand vous êtes derrière"};
const NOMS_DES_THEMES = {lane: "Lane", macro: "Macro", matchup: "Matchups", objectifs: "Objectifs", economie: "Souls et farm", positionnement: "Placement",
  combat: "Combats", mouvement: "Déplacements", mecanique: "Mécaniques", build: "Objets", etat_d_esprit: "État d'esprit", reglages: "Réglages", "": "Autres notes"};
const theme = f => f.theme in NOMS_DES_THEMES ? f.theme : "";
let rangement = "ordre";
async function lireNotes(adresse) { const r = await fetch(adresse); if (!r.ok) throw new Error(`${adresse} : ${r.status}`); return r.json(); }
async function chargerListe() {
  if (!CARNET.liste || Date.now() - CARNET.quand > 6e5) {
    CARNET.encours ??= lireNotes("/carnet.json").then(l => { CARNET.liste = l; CARNET.quand = Date.now(); }).finally(() => { CARNET.encours = null; });
    if (CARNET.liste) CARNET.encours.catch(() => { /* l'ancienne liste reste */ }); else await CARNET.encours;
  }
  return CARNET.liste;
}
const dansLaListe = id => CARNET.liste?.find(e => e.id === id);
const idCarnet = nom => /^carnet-([\w-]{11})$/.exec(nom)?.[1];
const notesPretes = id => CARNET.liste && CARNET.videos[id] && CARNET.videos[id].empreinte === dansLaListe(id)?.empreinte;
async function chargerCarnet(nom) {
  const id = idCarnet(nom);
  await chargerListe();
  if (id && !notesPretes(id)) CARNET.videos[id] = {...await lireNotes(`/carnet/${id}.json`), empreinte: dansLaListe(id)?.empreinte};
  if (id && LANGUE !== "fr") await lireNotes(`/carnet/${id}.en.json`).then(ajouterTraductions, () => { /* pas encore traduite : en français */ });
}
const minutes = s => `${Math.max(1, Math.round(s / 60))} min`;
function avancement(e) {
  if (!e.notes) return "Aucune note";
  if (e.statut === "vue") return `Vue en entier, ${e.duree ? minutes(e.duree) : `${minutes(e.vu)} environ`}`;
  return `${minutes(e.vu)} vues${e.duree ? ` sur ${Math.round(e.duree / 60)}` : ""}${e.statut === "a_voir" ? ", la suite arrive" : ""}`;
}
const chaineEt = e => [e.chaine?.trim(), avancement(e)].filter(Boolean).join(". ");
// Mène aux notes d'une vidéo, et permet de revenir où on était, avec ce qui était déplié.
function versNotes(id, classe, ...contenu) {
  const nom = `carnet-${id}`, b = bouton(classe, () => {
    retour = {ouvert, y: scrollY, titre: nom, rang: [...document.querySelectorAll("[data-vers]")].filter(x => x.dataset.vers === nom).indexOf(b), ids: lecture().ids};
    aller(nom); enHaut(0);
  }, ...contenu);
  b.dataset.vers = nom;
  return b;
}
function notesDeLaSource(id) {
  const b = versNotes(id, "lien toutes", "Toutes les notes de cette vidéo");
  b.hidden = true;  // la vidéo n'est pas forcément dans le carnet
  const montrer = () => { const n = dansLaListe(id)?.notes; if (n) { b.textContent = n > 1 ? `Lire les ${n} notes de cette vidéo` : "Lire la note de cette vidéo"; b.hidden = false; } };
  if (CARNET.liste) montrer(); else chargerListe().then(montrer, () => { /* le conseil suffit */ });
  return b;
}
const total = l => l.reduce((n, e) => n + e.notes, 0);
function attendre(nom) {
  const p = el("p", "note", "Chargement des notes…");
  p.setAttribute("role", "status");
  chargerCarnet(nom).then(() => { if (ouvert === nom) ouvrir(nom); },
    () => {
      const absente = CARNET.liste && !dansLaListe(idCarnet(nom));
      p.replaceChildren(absente ? "Cette vidéo n'est pas dans le carnet." : "Les notes ne sont pas encore arrivées. Il faut Internet la première fois.");
      p.after(absente ? bouton("puce", () => { retour = null; aller("carnet"); }, "Toutes les vidéos du carnet") : bouton("puce", () => ouvrir(nom), "Réessayer"));
    });
  return [el("h1", "", "Le carnet"), p];
}
function carnet() {
  if (!CARNET.liste) return attendre("carnet");
  chargerListe();  // au-delà de dix minutes, la prochaine ouverture sera à jour
  const l = [...CARNET.liste].sort((a, b) => b.notes - a.notes), lues = l.filter(e => e.notes), vides = l.filter(e => !e.notes), file = etat.file ?? etat.journal?.file;
  return [el("h1", "", "Le carnet"), el("p", "resume", `${pluriel(total(lues), "note")} prises dans ${pluriel(lues.length, "vidéo")}. Choisis une vidéo pour tout lire, avec le moment exact.`),
    ...etude(), el("h2", "", "Les vidéos"), el("div", "carnet", ...lues.map(e => versNotes(e.id, "video", vignette(e.id), el("span", "", el("b", "", e.titre), el("small", "", chaineEt(e)),
      el("small", "combien", el("b", "", pluriel(e.notes, "note")), ` ${e.themes.map(t => NOMS_DES_THEMES[t]?.toLowerCase()).filter(Boolean).join(", ")}`))))),
    vides.length ? el("p", "note", `L'IA n'a rien noté dans : ${vides.map(e => e.titre).join(" ; ")}.`) : null,
    el("p", "note", `${file ? `${file} autres vidéos attendent, la lane et la macro d'abord. ` : ""}C'est une IA qui prend ces notes, et elle peut se tromper : ouvre la vidéo en cas de doute.`)].filter(Boolean);
}
// Un pli dont le contenu n'est dessiné qu'à l'ouverture : une vidéo peut avoir des centaines de notes.
function pliPlein(id, titre, contenu) {
  const d = plier(id, titre);
  d.remplir = () => { if (d.open && d.children.length === 1) d.append(el("div", "", ...contenu())); };
  d.addEventListener("toggle", d.remplir);
  return d;
}
const instant = (video, seconde, quoi) => { const a = lien({video, seconde}, "instant", `▶ ${horloge(seconde)}`); a.setAttribute("aria-label", `Voir la vidéo à ${horloge(seconde)}${quoi ? ` : ${quoi}` : ""}`); return a; };
function fiche(video, f, rang) {
  const plus = [["Comment faire", f.details], ["Pourquoi", f.pourquoi], ["Erreur fréquente", f.erreur], ["Dans la vidéo", f.passage], ["Vérifié à l'image", f.vu]].filter(([, t]) => t);
  const mots = [rangement === "ordre" ? NOMS_DES_THEMES[theme(f)] : null, f.heros && f.heros !== "general" ? f.heros : null, QUAND[f.phase], QUAND[f.etat]].filter(Boolean).join(", ");
  return el("article", "fiche", instant(video, f.seconde, f.conseil), el("div", "", el("p", "sur", f.importance === 3 ? el("b", "", mots ? "Important. " : "Important") : null, mots), el("p", "faire", ...riche(f.conseil)),
    f.situation ? el("p", "note", f.situation) : null, plus.length ? pliPlein(`note-${video}-${rang}`, "Détails", () => plus.map(([nom, t]) => el("p", "", el("b", "", `${nom} : `), ...riche(t)))) : null));
}
// Ce que des milliers de parties montrent. « À confirmer » : vu une fois, ou dans un seul groupe de joueurs.
const noteDEtude = n => el("article", `fiche etude ${n.statut}`, el("h4", "", n.titre), el("p", "", n.texte), el("p", "", el("b", "", "Donc : "), n.conseil));
const gagnants = () => etat.etude?.notes.filter(n => n.statut === "gagnants") ?? [];
function etude() {
  const E = etat.etude;
  if (!E) return [];
  const groupe = (statut, titre, mot) => { const l = E.notes.filter(n => n.statut === statut); return l.length ? rubrique(`etude-${statut}`, titre, l.length, el("p", "note", mot), el("section", "fiches", ...l.map(noteDEtude))) : null; };
  return [Object.assign(el("h2", "", "Ce que disent les parties des meilleurs"), {id: "etude"}), el("p", "", `Notes tirées de ${E.base}.`),
    groupe("gagnants", "Ce qui sépare les gros gagnants des autres", E.gagnants), groupe("retrouvee", "Retrouvé deux fois", "Le même constat chez les Eternus, puis chez les pros."), groupe("a_confirmer", "À confirmer", "Vu une seule fois, ou pas assez net : à prendre avec prudence.")].filter(Boolean);
}
// D'abord ce que l'IA a noté « Important », le reste replié.
function notesRangees(id, l, k) {
  const fortes = l.filter(([f]) => f.importance === 3), autres = l.filter(([f]) => f.importance !== 3), ecrire = l => el("section", "fiches", ...l.map(([f, i]) => fiche(id, f, i)));
  if (!fortes.length) return pliPlein(`reste-${id}-${k}`, `${pluriel(l.length, "note")}, rien d'essentiel`, () => [ecrire(l)]);
  return el("div", "", ecrire(fortes), autres.length ? pliPlein(`reste-${id}-${k}`, autres.length > 1 ? `Les ${autres.length} autres notes` : "L'autre note", () => [ecrire(autres)]) : null);
}
function notesDe(id) {
  if (!notesPretes(id)) return attendre(`carnet-${id}`);
  const {video: v, fiches} = CARNET.videos[id], e = dansLaListe(id) ?? {notes: fiches.length, statut: v.statut, vu: v.vu_jusqua, duree: v.duree}, resumes = v.resumes ?? [];
  const PAS = 600, cle = rangement === "ordre" ? f => Math.floor(f.seconde / PAS) : theme;
  const groupes = new Map((rangement === "ordre" ? [] : Object.keys(NOMS_DES_THEMES)).map(t => [t, []]));
  fiches.forEach((f, i) => groupes.set(cle(f), [...groupes.get(cle(f)) ?? [], [f, i]]));
  const blocs = [...groupes].filter(([, l]) => l.length).map(([k, l], i) => {
    const h = Object.assign(el("h2", "", rangement === "ordre" ? `De ${horloge(k * PAS)} à ${horloge((k + 1) * PAS)}` : NOMS_DES_THEMES[k], el("small", "", pluriel(l.length, "note"))), {id: `notes-${i}`});
    return {h, court: rangement === "ordre" ? horloge(k * PAS) : `${NOMS_DES_THEMES[k]} (${l.length})`, corps: notesRangees(id, l, i)};
  });
  const choix = ([nom, titre]) => { const b = bouton("", () => { rangement = nom; ouvrir(ouvert); $(`ranger-${nom}`).focus({preventScroll: true}); }, titre); b.id = `ranger-${nom}`; b.setAttribute("aria-pressed", rangement === nom); return b; };
  const ranger = el("div", "ranger", ...[["ordre", "Dans l'ordre"], ["theme", "Par thème"]].map(choix));
  ranger.setAttribute("role", "group"); ranger.setAttribute("aria-label", "Ranger les notes");
  const affiche = lien({video: id, seconde: 0}, "vignette", vignette(id), el("i", "", "▶"));
  affiche.setAttribute("aria-label", "Ouvrir la vidéo sur YouTube");
  return [bouton("lien tout-le-carnet", () => { retour = null; aller("carnet"); enHaut(0); }, "Toutes les vidéos du carnet"),
    el("header", "entete", affiche, el("div", "", el("h1", "", v.titre || "Vidéo sans titre"), el("p", "note", `${chaineEt({...e, chaine: v.chaine})}.`), el("p", "etiquette", pluriel(fiches.length, "note")))),
    resumes.length ? pliPlein(`resume-${id}`, resumes.some(r => r.deroule?.length) ? "La vidéo racontée, minute par minute" : "Le résumé de la vidéo", () => resumes.flatMap(r => [el("h4", "", `De ${horloge(r.debut)} à ${horloge(r.fin)}`), el("p", "", r.resume),
      r.deroule?.length ? el("div", "deroule", ...r.deroule.map(x => el("div", "", instant(id, enSecondes(x.minute), x.quoi), el("span", "", x.quoi)))) : null].filter(Boolean))) : null,
    ranger, blocs.length > 1 ? el("nav", "puces", ...blocs.map(b => bouton("puce", () => b.h.scrollIntoView({block: "start"}), b.court))) : null,
    ...blocs.flatMap(b => blocs.length > 1 ? [b.h, b.corps] : [b.corps])].filter(Boolean);
}

// Une rubrique fermée : son nom, combien de conseils, et tout s'ouvre dessous.
function rubrique(id, titre, nombre, ...contenu) {
  const d = plier(id, titre, ...contenu);
  d.classList.add("rubrique"); if (nombre) d.firstElementChild.append(el("small", "", String(nombre)));
  return d;
}
function conseils(d, o) {
  if (o.nom === "recherche") return recherche();
  if (o.nom === "carnet") return carnet();
  if (idCarnet(o.nom)) return notesDe(idCarnet(o.nom));
  const heros = o.heros ? o.titre : monHeros(), ctx = r => contexte(heros, r.icones), {poids, pourquoi} = classer(d);
  if (!o.regles.some(r => passe(r))) toutMontrer();
  const trie = filtre(), regles = o.regles.filter(r => passe(r)), priorites = [], pris = new Set(), groupe = r => r.groupe ?? "Autres conseils";
  // Trois priorités, trois sujets : jamais deux du même groupe, ni deux pour la même mesure.
  const tries = [...regles].sort((a, b) => poids(b) - poids(a));
  if (!trie) for (const strict of [true, false]) for (const r of tries) {  // une petite rubrique n'a pas toujours trois mesures : le groupe suffit alors
    const sujets = [groupe(r), strict && r.pour?.[0]].filter(Boolean);
    if (priorites.length < 3 && !priorites.includes(r) && !sujets.some(s => pris.has(s))) { priorites.push(r); [groupe(r), r.pour?.[0]].forEach(s => pris.add(s)); }
  }
  const reste = regles.filter(r => !priorites.includes(r)), cles = (PAR_THEME[o.nom] ?? []).filter(k => d.profil[k]), lane = o.nom === "lane" && !trie;
  const blocs = [
    o.nom === "combat" && !trie && gagnants().length ? rubrique("etude-combat", "Ce qui fait gagner : l'étude", gagnants().length, el("p", "note", etat.etude.gagnants), el("section", "fiches", ...gagnants().map(noteDEtude))) : null,
    ...[...new Set(reste.map(groupe))].map(g => { const l = reste.filter(r => groupe(r) === g); return rubrique(`groupe-${g}`, g, l.length, el("div", "grille", ...l.map(r => pliable(r, heros, pourquoi(r))))); }),
    lane ? rubrique("pros", "Ce que font les meilleurs en lane", 0, pros()) : null, lane ? rubrique("survols", "Les vraies lanes, survolées", 0, survols(ctx({}))) : null,
    ...(o.heros && !trie ? duHeros(o.titre) : []),
    cles.length ? rubrique("mesures", "Tes chiffres", 0, el("div", "tuiles", ...cles.map(k => el("section", "tuile", comparaison(k, [d.profil[k].moi, d.profil[k].equipe]))))) : null].filter(Boolean);
  if (trie) for (const b of blocs) b.open = true;
  return [bandeau(o), trie ? null : Object.assign(el("h2", "", titrePriorites()), {id: "priorites"}),
    ...priorites.map((r, i) => {
      if (etroit()) return pliable(r, heros, pourquoi(r), i + 1);  // au téléphone, les trois se voient d'un coup
      const c = el("article", "priorite", el("header", "", el("span", "rang", String(i + 1)), el("div", "", pourquoi(r) ? el("p", "etiquette", pourquoi(r)) : null, el("h3", "", r.titre))), corps(r, ctx(r)));
      c.dataset.titre = r.titre; c.tabIndex = -1;
      return c;
    }),
    el("h2", "", trie ? pluriel(regles.length, "conseil") : "Tous les conseils, par rubrique"), parNiveau(o.regles), parPhaseEtCertitude(o.regles, () => ouvrir(ouvert)),
    ...blocs].filter(Boolean);
}
// Ce que le jeu dit du héros : ses compétences, et un enchaînement quand on en connaît un.
function duHeros(nom) {
  const e = ENCHAINEMENTS[nom], [titre, liste] = competences(nom);
  return [e ? rubrique("enchainement", "Un enchaînement à essayer", 0, schema({type: "suite", etapes: e.etapes}, contexte(nom, Object.fromEntries(etat.images?.competences?.[nom] ?? []))), el("p", "note", e.note)) : null,
    liste ? rubrique("competences", titre.textContent, 0, liste) : null].filter(Boolean);
}
const SOUS_TITRES = {lane: "Les 10 premières minutes : souls, trades et placement.", macro: "Où aller, quand attaquer, quand reculer.", combat: "Choisir ses combats et en sortir vivant."};
function bandeau(o) {
  const b = el("header", o.heros ? "bandeau heros" : "bandeau"), jouees = (etat.toutes?.length ? etat.toutes : etat.parties).filter(p => p.heros === o.titre && p.comptee !== false), gagnees = jouees.filter(p => p.victoire).length;
  const fond = image(o.heros ? etat.images.fonds?.[o.titre] : `${BASE}shop/images/main_menu/${({lane: "menu_learn", macro: "three_lane_map_db_image", combat: "bg_city"})[siFarm(o.nom) ?? o.nom] ?? "bg_city"}.webp`, null, "fond");
  b.append(...[fond, o.heros ? image(etat.images.cartes?.[o.titre], null, "affiche") : null, el("div", "", el("h1", "", o.titre), el("p", "", o.heros
    ? jouees.length ? `${pluriel(jouees.length, "partie")}, ${pluriel(gagnees, "victoire")}.` : etat.nombre ? "Aucune partie avec ce héros." : "Ses conseils, ses objets et ses compétences." : o.sous ?? SOUS_TITRES[o.nom] ?? ""))].filter(Boolean));
  return b;
}
// Résumé des descriptions du jeu, pour les héros dont les conseils arrivent.
const COMPETENCES = {
  Violet: ["Tes 3 prochaines balles se guident et font plus mal : c'est « Empower ». Toucher un héros recharge un peu toutes tes compétences. Tu peux aussi dessiner un mur d'encre qui bloque les tirs.", "Un pinceau qui avance tout seul : il ralentit, blesse, et les glissades de ton équipe vont plus loin dans sa trace. Appuie encore pour le lancer d'un coup. Utiliser une autre compétence le recharge.",
    "Garde l'ennemi en vue jusqu'à finir son portrait : il est étourdi. Ramasse le dessin, tu gagnes des statistiques pour toute la partie.", "Un cercle d'encre qui bloque la vue. Un ennemi qui en sort est ralenti et ne peut plus lancer de compétences."],
};
function competences(heros) {
  const liste = etat.images?.competences?.[heros] ?? [];
  return liste.length ? [el("h2", "", "Ses 4 compétences"), el("ol", "competences", ...liste.map(([nom, adresse], i) => el("li", "tuile", el("span", "case", image(adresse, 60, "icone") ?? ""), el("div", "", el("b", "", nom, " "), el("kbd", "", String(i + 1)), COMPETENCES[heros]?.[i] ? el("p", "", COMPETENCES[heros][i]) : null))))] : [];
}
// L'ordre que jouent vraiment les meilleurs, compté dans des replays.
const ENCHAINEMENTS = {
  Violet: {note: "Vu dans 19 parties d'Eternus de décembre 2026, lues dans les replays. Autour de Still Life, Living Ink sert avant 6 fois sur 10 et après 6 fois sur 10. C'est leur habitude, pas la preuve que cet ordre fait gagner. Leur ult part le plus souvent une fois le combat commencé, 6 fois sur 10.",
    etapes: [["Living Ink", "Touche-le", "Living Ink : tes 3 balles renforcées rechargent un peu le reste", "1"], ["Still Life", "Étourdis-le", "Still Life : garde-le en vue jusqu'au bout", "3"], ["Living Ink", "Recommence", "Living Ink de nouveau, pendant qu'il est étourdi ou juste après", "1"]]},
};
function enPreparation(nom, siens = []) {
  const jouees = etat.parties.filter(p => p.heros === nom && p.comptee), {poids, pourquoi} = classer(etat);
  const mesures = ["structures", "degats", "participation"].filter(k => jouees.length && jouees.every(p => p.mesures[k]));
  const moyenne = (k, i) => jouees.reduce((n, p) => n + p.mesures[k][i], 0) / jouees.length, nomme = r => JSON.stringify([r.titre, r.quoi_faire, r.details, r.erreur, r.quand]).includes(nom);
  const trois = etat.onglets.filter(o => !o.heros).flatMap(o => o.regles).filter(r => !nomme(r)).sort((a, b) => poids(b) - poids(a)).slice(0, 3);  // un conseil général qui cite ce héros explique comment le battre
  const carte = r => { const c = el("article", "priorite", el("header", "", el("div", "", pourquoi(r) ? el("p", "etiquette", pourquoi(r)) : null, el("h3", "", r.titre))), corps(r, contexte(nom, r.icones))); c.dataset.titre = r.titre; c.tabIndex = -1; return c; };
  return [bandeau({titre: nom, heros: true}),
    ...(siens.length ? [el("h2", "", `Pour jouer ${nom}`), ...siens.map(carte)] : []),
    ...(mesures.length ? [rubrique("chiffres-du-heros", `Tes chiffres avec ${nom}`, 0, el("p", "note", `Moyenne sur ${jouees.length > 1 ? `${jouees.length} parties récentes` : "une partie récente"}, face à tes coéquipiers.`),
      el("div", "tuiles", ...mesures.map(k => el("section", "tuile", comparaison(k, [moyenne(k, 0), moyenne(k, 1)])))))] : []),
    ...duHeros(nom), rubrique("generaux", "Trois conseils généraux utiles", 3, el("div", "grille", ...trois.map(r => pliable(r, nom, pourquoi(r))))),
    el("p", "note", `Les conseils pour ${nom} arrivent avec les prochaines vidéos.`)];
}

// ---------------------------------------------------------------- le farm, dans Macro et dans chaque héros

const siFarm = nom => /^(.+)-farm$|^(lane)-(?:routes|adversaires)$/.exec(nom)?.slice(1).find(Boolean);  // une page à côté des conseils : « Farm », ou « Box routes » et « Adversaires » en lane
const MOMENTS_FARM = ["Avant 9 min", "9 à 15 min", "15 à 25 min", "25 à 35 min"], DEUX = v => v.toLocaleString(LOCALE, {maximumFractionDigits: 2});
const LIGNES_FARM = [["souls", "Souls par minute", nombre], ["sbires", "Souls des sbires, par minute", nombre], ["jungle", "Souls de la jungle, par minute", nombre], ["caisses", "Souls des caisses, par minute", nombre],
  ["camps", "Camps par minute", DEUX], ["camps_eux", "dont camps chez eux", DEUX], ["trou", "Temps entre deux farms", v => `${Math.round(v)} s`], ["apres_jungle", "En jungle après une wave", v => `${Math.round(v)} %`]];
let tranche = 1;  // 9 à 15 min : là où l'écart est le plus grand
function versFarm(o) {
  const b = (nom, titre, ici) => { const x = bouton("", () => { retour = null; aller(nom); enHaut(0); }, titre); if (ici) x.setAttribute("aria-current", "page"); return x; };
  const base = o.farm ? siFarm(o.nom) : o.nom, n = el("nav", "deux-pages", b(base, "Conseils", !o.farm), b(`${base}-farm`, "Farm", o.farm));
  n.setAttribute("aria-label", o.titre);
  return n;
}
// Ce que les chiffres disent, en phrases. lire(source, tranche, champ) : une moyenne, ou undefined.
function constats(F, heros, eux, moi) {
  const lire = (s, i, c) => s?.[i]?.[F.champs.indexOf(c)], mots = [], ref = moi ?? (heros ? null : F.niveau), qui = moi ? "toi" : "un joueur Sentinel";
  if (ref) {
    const i = [0, 1, 2].filter(i => lire(ref, i, "souls") && lire(eux, i, "souls")).sort((a, b) => lire(ref, a, "souls") / lire(eux, a, "souls") - lire(ref, b, "souls") / lire(eux, b, "souls"))[0];
    const manque = i == null ? 0 : lire(eux, i, "souls") - lire(ref, i, "souls");
    if (manque >= 50) {
      const sources = [["de la jungle", "jungle"], ["des caisses", "caisses"], ["des sbires", "sbires"]].map(([nom, c]) => [nom, lire(eux, i, c) - lire(ref, i, c)]).sort((a, b) => b[1] - a[1]).filter(([, n]) => n >= .15 * manque);
      mots.titre = `${MOMENTS_FARM[i]}, ${moi ? "il te manque" : "il manque souvent"} ${nombre(manque)} souls par minute`;
      mots.push(["", `Les ${heros ? `meilleurs avec ${heros}` : "meilleurs"} font ${nombre(lire(eux, i, "souls"))} souls par minute, ${qui} ${nombre(lire(ref, i, "souls"))}.${sources.length ? ` L'écart vient d'abord ${sources.map(([nom, n]) => `${nom} (${nombre(n)} de plus)`).join(" et ")}.` : ""}`]);
    } else if (i != null) mots.push(["Bonne nouvelle", `tu farmes presque autant que les ${heros ? `meilleurs avec ${heros}` : "meilleurs"} jusqu'à 25 min.`]);
    const [a, b] = [lire(eux, 1, "apres_jungle"), lire(ref, 1, "apres_jungle")];
    if (a - b >= 5) mots.push(["Après la wave", `entre 9 et 15 min, ils vont en jungle après ${a} % de leurs waves, ${qui} après ${b} %. Après une wave nettoyée, regarde le camp le plus proche avant d'aller te battre.`]);
    const [c, d] = [lire(eux, 1, "trou"), lire(ref, 1, "trou")];
    if (d - c >= 2.5) mots.push(["Entre deux farms", `ils mettent ${Math.round(c)} s, ${qui} ${Math.round(d)} s. Choisis le prochain camp ou la prochaine wave avant d'avoir fini.`]);
  }
  if (heros) {
    const ecarts = [["jungle", "de souls de jungle"], ["caisses", "de souls de caisses"], ["sbires", "de souls de sbires"]].map(([c, nom]) => [nom, lire(eux, 1, c) / lire(F.tous, 1, c) - 1]).filter(([, n]) => Math.abs(n) >= .12).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 2);
    if (lire(eux, 1, "souls")) mots.push([`Ce qui change avec ${heros}`, ecarts.length ? `entre 9 et 15 min, ${ecarts.map(([nom, n]) => `${Math.abs(Math.round(100 * n))} % ${n > 0 ? "de plus" : "de moins"} ${nom}`).join(" et ")} que la moyenne des héros.` : "presque rien : les meilleurs farment avec ce héros comme avec les autres."]);
  }
  return mots;
}
function pageFarm(o) {
  const F = etat.farm, heros = o.heros ? o.titre : null, tete = bandeau(o.heros ? o : {...o, titre: "Farm", sous: "Où prendre tes souls, et quand."});
  if (!F) return [tete, versFarm(o), el("p", "vide", "Les repères de farm ne sont pas encore là.")];
  const pros = !heros || F.heros[heros], eux = heros ? F.heros[heros] ?? F.heros_eternus[heros] : F.tous, toi = heros ? F.toi?.heros[heros] : F.toi?.nombre ? {farm: F.toi.tous, nombre: F.toi.nombre} : null, moi = toi?.farm?.[0] ? toi.farm : null;
  if (!eux) return [tete, versFarm(o), el("p", "vide", `Pas encore assez de parties des meilleurs avec ${heros}.`)];
  const mesures = el("div", ""), choisir = i => {
    tranche = i;
    const series = [["Toi", moi, "toi"], ["Meilleurs", eux, "eux"], ...(heros ? [["Tous héros", F.tous, "fin"]] : [["Sentinel", F.niveau, "fin"]])].filter(([, s]) => s?.[i]);
    const rang = el("div", "ranger tranches", ...MOMENTS_FARM.map((q, j) => { const b = bouton("", () => { choisir(j); mesures.querySelectorAll(".tranches button")[j].focus({preventScroll: true}); }, q); b.setAttribute("aria-pressed", i === j); b.disabled = !eux[j]; return b; }));
    rang.setAttribute("role", "group"); rang.setAttribute("aria-label", "Moment de la partie");
    mesures.replaceChildren(rang, ...LIGNES_FARM.map(([c, nom, dire]) => {
      const valeurs = series.map(([mot, s, classe]) => [mot, s[i][F.champs.indexOf(c)], classe]), max = Math.max(...valeurs.map(v => v[1])) || 1;
      return el("div", "comparaison", el("h4", "", nom), ...valeurs.map(([mot, v, classe]) => { const t = el("i", classe); t.style.width = `${Math.max(1, 100 * v / max)}%`; return el("div", "barre", el("span", "", mot), el("span", "piste", t), el("b", "", dire(v))); }));
    }));
  };
  choisir(eux[tranche] ? tranche : 0);
  const e = (nom, i, c) => F.etats[nom]?.[i]?.[F.champs.indexOf(c)], mots = constats(F, heros, eux, moi);
  const situations = rubrique("situations", "Devant, à égalité ou derrière", 0, el("p", "", "Ce que font les meilleurs entre 9 et 15 min, selon leur avance personnelle en souls."),
    el("div", "table", el("table", "", el("thead", "", el("tr", "", ...["", "Derrière", "Égalité", "Devant"].map(t => el("th", "", t)))), el("tbody", "", ...LIGNES_FARM.filter(([c]) => !["souls", "trou"].includes(c)).map(([c, nom, dire]) => el("tr", "", el("td", "", nom), ...["derriere", "egal", "devant"].map(n => el("td", "", dire(e(n, 1, c)))))))) ),
    el("ul", "", el("li", "", el("b", "", "Derrière : "), "davantage de sbires, et presque aucun camp chez eux. Reste sur les waves et la jungle de ton côté."), el("li", "", el("b", "", "Devant : "), `${Math.round(e("devant", 1, "camps_eux") / e("derriere", 1, "camps_eux"))} fois plus de camps chez eux. Quand tu es en avance, prends leur jungle.`)));
  const siens = etat.onglets.filter(x => !x.heros || x.titre === heros).flatMap(x => x.regles.filter(r => /^Farmer/.test(r.groupe) || x.heros && r.pour?.some(k => ["sbires9", "jungle9", "caisses9", "souls20"].includes(k))).map(r => ({x, r})));
  const {poids, pourquoi} = classer(etat), liste = siens.sort((a, b) => (b.x.heros ? 9 : 0) - (a.x.heros ? 9 : 0) || poids(b.r) - poids(a.r)).slice(0, heros ? 6 : 20), grille = l => el("div", "grille", ...l.map(({r}) => pliable(r, heros ?? monHeros(), pourquoi(r))));
  return [tete, versFarm(o),
    mots.length ? el("section", "retenir", el("p", "sur", "À retenir"), mots.titre ? el("p", "but", mots.titre) : null, ...mots.map(([nom, texte]) => el("p", "", nom ? el("b", "", `${nom} : `) : null, texte))) : null,
    heros ? null : carteDesCamps(),
    rubrique("chiffres-farm", "Les chiffres, moment par moment", 0, mesures), heros ? null : situations,
    liste.length ? el("h2", "", "Les conseils pour farmer") : null, liste.length ? grille(liste.slice(0, 4)) : null, liste.length > 4 ? rubrique("autres-farm", "Les autres conseils pour farmer", liste.length - 4, grille(liste.slice(4))) : null,
    el("p", "note", `Les meilleurs : ${pros ? "joueurs de Cloud9, Leviathan et Buff Enjoyers, et têtes de classement" + (heros ? ", complétés par YFP et NTMR" : "") + ", dans leurs parties classées seulement" : "joueurs Eternus, le plus haut rang du jeu"}${heros ? "" : ". Sentinel : un rang un peu au-dessus de la moyenne"}. Ces chiffres décrivent ce qu'ils font : ils ne prouvent pas que c'est ce qui fait gagner.${moi ? ` Toi : moyenne de ${toi.nombre} parties.` : ""}`)].filter(Boolean);
}

// ---------------------------------------------------------------- en direct

const COMPTEUR = {isolee: "seul en zone ennemie", inferiorite: "seul chez eux, contre plusieurs", enchainee: "juste après ton retour", souls20: "avec trop de souls en poche", morts: "en restant blessé"};
// « Seul contre 2 chez eux » : plus précis que « seul en zone ennemie ».
const cause = q => / contre /.test(q.titre) ? "inferiorite" : q.mesure;
// Qui était à portée au moment de la mort. Des noms, jamais de position : la partie n'est pas finie.
function presents(m) {
  if (!m.autour?.length) return null;
  const groupe = (classe, noms) => el("span", classe, ...noms.map((h, i) => el("span", "", portrait(h, 60) ?? "", el("small", "", classe === "nous" && !i ? "Toi" : h))));
  return el("div", "presents", groupe("nous", [m.heros, ...m.autour.filter(a => a[1]).map(a => a[0])]), el("b", "", "contre"), groupe("eux", m.autour.filter(a => !a[1]).map(a => a[0])));
}
// Quand le direct ne marche pas, le dire : la partie, elle, sera analysée à la fin.
const DIRECT = {cherche: "Je me connecte au direct…", coupe: "Le direct est coupé. Je réessaie, et la partie sera analysée à la fin.", absente: "Cette partie n'est pas diffusée pour l'instant. Je réessaie, et elle sera analysée à la fin."};
function direct(d, tout) {
  if (!d?.partie) return [];
  const bloc = [el("div", "vivant", el("i", ""), el("b", "", "Partie en cours"), el("span", "", DIRECT[d.suite] ?? (d.morts.length ? pluriel(d.morts.length, "mort") : "Tes morts s'afficheront ici, environ 35 secondes après.")))];
  const but = tout.objectif ? el("aside", "tuile rappel", ...objectif(tout, true)) : null;
  if (!d.morts.length) return [...bloc, but].filter(Boolean);
  const m = d.morts.at(-1), r = trouver(m.conseil), [premier, ...autres] = m.points;
  const souvent = revient(d.morts);
  const place = m.carte ? scene({vue: [m.carte[0], m.carte[1], .4], hauteur: 250, legende: `Ta mort, ${m.lieu ?? ""}`, pions: [["toi", ...m.carte, m.heros, 1.1]]}, {...contexte(m.heros), equipe: camp(m)}) : null;
  bloc.push(el("article", "derniere-mort", el("div", "mots", el("p", "sur", `Mort ${m.numero}, à ${m.temps}`),
    el("h2", "", premier?.titre ?? "Pas d'erreur évidente"), el("p", "faire", premier?.texte ?? "Combat perdu, ça arrive."),
    el("p", "tueur", portrait(m.tueur, 36), `Tué par ${m.tueur}${m.lieu ? `, ${m.lieu}` : ""}`), presents(m),
    autres.length ? el("ul", "aussi", ...autres.map(q => el("li", "", el("b", "", `${q.titre}.`), ` ${q.texte}`))) : null,
    m.conseil && !r?.schema ? el("p", "", "Le conseil : ", versConseil(m.conseil.onglet, m.conseil.titre)) : null), place ? el("figure", "carte", place, el("figcaption", "", el("span", "", "Où tu es mort. La place des autres s'affiche après la partie."))) : null));
  if (r?.schema) bloc.push(el("section", "tuile large", el("h3", "", r.titre), schema(r.schema, {...contexte(m.heros, r.icones), sol: camp(m)}), el("p", "suite-lien", versConseil(m.conseil.onglet, m.conseil.titre, "Lire le conseil complet"))));
  bloc.push(el("div", "tuiles", souvent ? el("aside", "tuile rappel", el("p", "sur", "Ce qui revient"), el("p", "but", `${souvent.n} morts sur ${d.morts.length} ${souvent.mot}`)) : null, but));
  if (d.morts.length > 1) bloc.push(plier("direct", d.morts.length === 2 ? "Ton autre mort" : `Tes ${d.morts.length - 1} autres morts`, el("ul", "anciennes", ...d.morts.slice(0, -1).reverse().map(x =>
    el("li", "", portrait(x.tueur, 32), el("b", "", x.temps), el("span", "", x.tueur), el("div", "", constat(x), x.conseil ? el("small", "", "Le conseil : ", versConseil(x.conseil.onglet, x.conseil.titre)) : null))))));
  return bloc;
}

// ---------------------------------------------------------------- premier lancement

function accueil(d) {
  const [, n, total] = /(\d+) \/ (\d+)/.exec(d.message ?? "") ?? [];
  const bloc = [];
  if (!d.parties?.length) {
    const p = el("section", "tuile large bienvenue", el("h2", "grand", "Bienvenue dans Unlock"));
    if (total) {
      const reste = Math.ceil(d.reste / 60);  // mesuré par Unlock sur les parties déjà lues
      const barre = el("i", "toi"); barre.style.width = `${100 * n / total}%`;
      p.append(el("p", "", `Je lis tes ${total} dernières parties. Tu peux jouer pendant ce temps.`), el("div", "piste", barre),
        el("p", "note", `${n} sur ${total}${reste ? `, encore ${reste} min environ.` : "."}`));
    } else p.append(el("p", "", d.attente ?? "Je cherche ta première partie. Si une partie terminée n'apparaît pas au bout de 10 minutes, ouvre-la dans ton historique, dans Deadlock."));
    bloc.push(p);
  }
  if (d.direct?.message && !d.direct.partie) {
    const copie = bouton("principal", async () => { try { await navigator.clipboard.writeText("-condebug"); copie.textContent = "Copié ✓"; } catch { getSelection().selectAllChildren(code); } }, "Copier"), code = el("code", "", "-condebug");
    bloc.push(el("section", "tuile large reglage", el("h3", "", "Une seule chose à régler : les explications pendant la partie"),
      el("ol", "", el("li", "", "Dans Steam, clic droit sur Deadlock, puis « Propriétés »."), el("li", "", "Dans « Options de lancement », colle ceci :", el("div", "copie", code, copie)), el("li", "", "Relance Deadlock. Ce message disparaîtra tout seul.")),
      el("figure", "steam", el("div", "titre", el("small", "", "Deadlock"), el("small", "", "✕")), el("div", "fenetre", el("div", "menu", el("small", "", "Général"), el("i", ""), el("i", ""), el("i", "")),
        el("div", "", el("b", "", "Options de lancement"), el("span", "", "-condebug"))), el("figcaption", "", "Schéma de la fenêtre « Propriétés »"))));
  }
  if (!d.parties?.length && d.onglets.length) {
    const choix = ["Comparer la vie des deux duos avant un trade", "Compter les ennemis visibles avant de pousser", "Prendre quelque chose du côté où ils ne sont pas"];
    const trois = d.onglets.flatMap(o => o.regles.map(r => ({o, r}))).filter(x => choix.includes(x.r.titre));
    if (trois.length) bloc.push(el("h2", "", "En attendant, trois conseils qui servent à tout le monde"), ...trois.map(({r}) => el("article", "priorite", el("header", "", el("h3", "", r.titre)), corps(r, contexte(monHeros(), r.icones)))));
  }
  return bloc;
}

// ---------------------------------------------------------------- navigation

function rubriques() {
  const faits = etat.onglets.map(o => o.titre);
  return [{nom: "parties", titre: "Parties"}, ...etat.onglets, ...(etat.onglets.length ? [...new Set([...etat.attendus ?? [], etat.parties?.[0]?.heros])] : []).filter(h => h && !faits.includes(h)).map(h => ({nom: `attendu-${h}`, titre: h, heros: true, attendu: true})), ...(etat.onglets.length ? [{nom: "carnet", titre: "Carnet"}, {nom: "recherche", titre: "Chercher"}] : [])];
}
const enHaut = y => scrollTo({top: y, behavior: "instant"});  // une remontée animée s'arrête en route quand le contenu change
const DESSIN_LOUPE = "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15.500 15.500 21 21";
const loupe = bouton("", () => { retour = null; aller("recherche"); enHaut(0); $("champ")?.focus(); }, trait("svg", {viewBox: "0 0 24 24", "aria-hidden": "true"}, trait("path", {d: DESSIN_LOUPE})));
loupe.id = "loupe"; loupe.setAttribute("aria-label", "Chercher un conseil"); $("message").after(loupe);
// Le dernier héros ouvert, s'il est encore dans tes choix ; sinon celui de ta dernière partie.
const versHeros = heros => heros.some(o => o.nom === (siFarm(dernierHeros) ?? dernierHeros)) ? dernierHeros : (heros.find(o => o.titre === monHeros()) ?? heros[0]).nom;
let dernierHeros = null, perdu = "";  // perdu : une adresse qui ne mène nulle part
let adresseInconnue = nom => idPartie(nom) ? "Cette partie n'est pas dans ta liste." : "Cette page n'existe pas ou plus.";
function ouvrir(nom) {
  // Une vidéo du carnet n'a pas son propre onglet : c'est celui du carnet qui reste allumé.
  const noms = rubriques(), connue = noms.find(o => o.nom === nom), leFarm = siFarm(nom) && noms.find(o => o.nom === siFarm(nom));
  const o = connue ?? (leFarm ? {...leFarm, nom, [{"lane-routes": "routes", "lane-adversaires": "adversaires"}[nom] ?? "farm"]: true} : idCarnet(nom) ? {nom, titre: "Carnet"} : nom === "profil" && etat.parties?.length ? {nom, titre: "Parties"} : etat.toutes?.some(p => String(p.id) === idPartie(nom)) ? {nom, titre: "Parties"} : noms[0]);
  if (o.nom !== nom) perdu = adresseInconnue(nom);
  $("avis").hidden = !perdu; $("avis").textContent = perdu;
  ouvert = o.nom;
  const heros = noms.filter(o => o.heros), ici = heros.find(o => o.nom === (siFarm(ouvert) ?? ouvert)), desParties = ouvert === "parties" || ouvert === "profil" || Boolean(idPartie(ouvert));
  if (ici) dernierHeros = ouvert;
  const allume = ici ? "heros" : siFarm(ouvert) ? siFarm(ouvert) : idCarnet(ouvert) ? "carnet" : desParties ? "parties" : ouvert;
  // Les héros partagent un onglet : on passe de l'un à l'autre en haut de leur page. La recherche est la loupe.
  const barre = noms.filter(o => !o.heros && o.nom !== "recherche").map(o => ({...o, vers: o.nom}));
  if (heros.length) barre.splice(barre.findIndex(o => o.nom === "carnet"), 0, {nom: "heros", titre: "Héros", vers: versHeros(heros)});
  $("onglets").replaceChildren(...(barre.length > 1 ? barre.map(({nom, titre, vers}, i) => {
    const b = bouton("", () => { retour = null; aller(vers); enHaut(0); $(`onglet-${nom}`).focus({preventScroll: true}); }, titre);
    b.id = `onglet-${nom}`; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", nom === allume);
    b.setAttribute("aria-controls", nom === "parties" ? "parties" : "conseils"); b.tabIndex = nom === allume || !i && allume === "recherche" ? 0 : -1;
    b.onkeydown = e => {
      const j = {ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: barre.length - 1}[e.key];
      if (j != null) { e.preventDefault(); $(`onglet-${barre[(j + barre.length) % barre.length].nom}`).click(); }
    };
    return b;
  }) : []));
  $("onglets").querySelector("[aria-selected=true]")?.scrollIntoView({block: "nearest", inline: "center"});
  loupe.hidden = !etat.onglets.length; loupe.toggleAttribute("aria-current", ouvert === "recherche");
  $("parties").hidden = !desParties; $("conseils").hidden = desParties;
  $("parties").classList.toggle("seule", Boolean(idPartie(ouvert))); $("parties").classList.toggle("au-profil", ouvert === "profil");
  for (const b of document.querySelectorAll("#raccourcis [data-page]")) b.toggleAttribute("aria-current", b.dataset.page === ouvert);
  if (idPartie(ouvert)) montrerPartie(idPartie(ouvert));
  if (allume === "recherche") $("conseils").setAttribute("aria-label", "Chercher"); else $("conseils").setAttribute("aria-labelledby", `onglet-${allume}`);
  const contenu = desParties ? [] : o.farm ? pageFarm(o) : o.routes ? pageRoutes(o) : o.adversaires ? pageAdversaires(o) : o.attendu || o.heros && o.regles.length < 5 ? enPreparation(o.titre, o.regles) : conseils(etat, o);
  if (!o.farm && (o.nom === "macro" || o.heros)) contenu.splice(1, 0, versFarm(o));
  if (o.nom === "lane") contenu.splice(1, 0, versRoutes("lane"));
  if (ici && heros.length > 1) contenu.unshift(el("nav", "bascule", ...[...heros].sort((a, b) => (b.titre === monHeros()) - (a.titre === monHeros())).map(h => {
    const b = bouton("", () => { retour = null; aller(siFarm(ouvert) ? `${h.nom}-farm` : h.nom); enHaut(0); }, portrait(h.titre, 30), h.titre);
    if (h === ici) b.setAttribute("aria-current", "page");
    return b;
  })));
  $("conseils").replaceChildren(...contenu);
  const choisi = $("conseils").querySelector(".bascule [aria-current]");
  if (choisi) choisi.parentElement.scrollLeft = choisi.offsetLeft - 60;  // au téléphone, la rangée des héros défile
  oublier(); $("retour").hidden = !retour;
  if (retour) $("retour").firstElementChild.textContent = /^partie/.test(retour.ouvert) ? "← Retour à la partie" : "← Retour";
}
// Chaque onglet a son adresse : Précédent et Recharger marchent comme sur un site. Avec « / », elle ne désigne
// aucun élément de la page : sinon le navigateur ferait défiler tout seul.
function aller(nom) { perdu = ""; if (nom !== ouvert) history.pushState(null, "", `#/${encodeURIComponent(nom)}`); ouvrir(nom); }
const adresse = () => { try { return decodeURIComponent(location.hash.replace(/^#\/?/, "")) || "parties"; } catch { return "parties"; } };
function revenir() {
  const r = retour; retour = null; ouvrir(r.ouvert);
  for (const e of document.querySelectorAll("#conseils details")) if (r.ids?.includes(e.dataset.id)) { e.open = true; e.remplir?.(); }
  scrollTo({top: r.y, behavior: "instant"});
  [...document.querySelectorAll("[data-vers]")].filter(b => b.dataset.vers === r.titre)[r.rang]?.focus({preventScroll: true});
}
// Le retour vers les mots clés reste dans la page : rien à recharger.
function retourSurPlace() {
  if (!surPlace) return false;
  const {y, depart} = surPlace;
  oublier(); $("retour").hidden = !retour; scrollTo({top: y}); depart.focus({preventScroll: true});
  return true;
}
$("retour").onclick = () => { retourSurPlace() || history.back(); };
addEventListener("popstate", () => { perdu = ""; if (retour?.ouvert === adresse()) revenir(); else { const id = idPartie(ouvert); retour = null; ouvrir(adresse()); if (id && ouvert === "parties") surLaListe(id); else if (idPartie(ouvert)) enHaut(0); } });
ouvert = adresse();
if (location.hash && !location.hash.startsWith("#/")) history.replaceState(null, "", `#/${encodeURIComponent(ouvert)}`);  // un vieux favori
// Recharger la page rend la même partie dépliée, au même endroit.
let laisse = null;
// Ce qui est déplié, et la mort choisie dans chaque partie.
const lecture = () => ({ids: [...document.querySelectorAll("details[open]")].map(e => e.dataset.id),
  mort: [...document.querySelectorAll("#partie .morts>li")].findIndex(e => e.classList.contains("choisie"))});
try { laisse = JSON.parse(sessionStorage.getItem("lecture")); } catch { /* rien à reprendre */ }
history.scrollRestoration = "manual";
addEventListener("pagehide", () => {
  try { sessionStorage.setItem("lecture", JSON.stringify({ouvert, y: scrollY, ...lecture()})); } catch { /* tant pis */ }
});

let vu = "";
async function actualiser() {
  let d;
  try { d = await (await fetch("/etat.json")).json(); }
  catch { $("message").textContent = "Unlock est arrêté : relance-le depuis le bureau"; $("message").className = "arret"; return; }
  $("message").textContent = d.direct?.partie ? d.direct.message || "Partie suivie en direct" : /\d \/ \d/.test(d.message) ? d.message : d.message;
  $("message").title = d.maj ? `Vérifié à ${d.maj}` : "";
  $("message").className = d.direct?.partie ? "direct" : "";
  if (!d.parties) return;
  const contenu = JSON.stringify([d.objectif, d.profils, d.tendances, d.dernier, d.suivi, d.profil, d.farm, d.pas, d.parties, d.toutes, d.onglets, d.images, d.direct, d.parties.length ? 0 : d.message]);
  if (contenu === vu) return;
  if (/^carnet/.test(ouvert)) await chargerCarnet(ouvert).catch(() => { /* la page propose de réessayer */ });  // rechargée ici : elle doit retrouver sa place
  for (const id in PARTIES) delete PARTIES[id];  // leurs conseils ont pu changer
  if (idPartie(ouvert)) { const avant = etat; etat = d; await chargerPartie(idPartie(ouvert)).catch(() => { /* la page le dira */ }); etat = avant; }
  vu = contenu; etat = d;
  const actif = document.activeElement?.id, reprise = laisse?.ouvert === ouvert ? laisse : null, y = reprise?.y ?? scrollY;
  laisse = null;
  const lu = reprise ?? lecture(), ouvertes = new Set(lu.ids);  // ne pas refermer ce qui est en train d'être lu
  const suivie = d.direct?.partie, p = d.parties[0];
  $("direct").replaceChildren(...direct(d.direct, d));
  $("accueil").replaceChildren(...accueil(d));
  const fond = image(d.images.fonds?.[monHeros()], null, "fond");
  $("objectif").hidden = Boolean(suivie) || !d.parties.length;
  $("objectif").replaceChildren(...[fond, image(d.images.cartes?.[monHeros()], null, "affiche"), el("div", "", ...objectif(d))].filter(Boolean));
  for (const id of ["derniere", "profil"]) $(id).hidden = Boolean(suivie);  // en jeu, seulement la partie en cours
  const enLigne = p && (d.toutes ?? []).length > 1 && derniereEnLigne(d);
  $("derniere").replaceChildren(...(enLigne ? [el("h2", "", "Ta dernière partie"), enLigne, saConsigne(p)].filter(Boolean) : p ? [el("div", "tete", portrait(p.heros, 64), el("div", "", el("h2", "", `Dernière partie : ${p.heros}`), el("p", "note", jour(p))), bilan(p)), el("section", "tuile large", p.recit ? el("h3", "", p.recit.titre) : null, bouton("principal", () => { retour = null; aller(`partie-${p.id}`); enHaut(0); }, "Voir cette partie en détail")), saConsigne(p)].filter(Boolean) : []));
  $("raccourcis").hidden = Boolean(suivie); $("raccourcis").replaceChildren(...raccourcis(d));
  $("profil").replaceChildren(...profil(d));
  $("avant").replaceChildren(...toutes());
  delete $("partie").dataset.id;  // à redessiner : ses conseils ont pu changer
  ouvrir(ouvert);
  for (const e of document.querySelectorAll("details")) if (ouvertes.has(e.dataset.id)) { e.open = true; e.remplir?.(); }
  if (lu.mort >= 0) document.querySelectorAll("#partie .ouvre")[lu.mort]?.click();
  if (actif?.startsWith("onglet-")) $(actif)?.focus({preventScroll: true});
  enHaut(y);
  if (reprise) { const pose = scrollY; setTimeout(() => { if (Math.abs(scrollY - pose) < 90) enHaut(y); }, 700); }  // les images ont fini de prendre leur place
}
languePrete.then(() => { actualiser(); setInterval(actualiser, 5000); });
