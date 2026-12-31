// Dessine les schémas des conseils à partir des vraies images du jeu : carte, portraits, icônes.
// Un schéma est une simple description dans notes/regles/*.json ; le guide est dans notes/SCHEMAS.md.
const BASE = "https://assets-bucket.deadlock-api.com/assets-api-res/images/";
const JEU = {
  sbire: "shop/images/npcs/trooper",  guardian: "shop/images/npcs/tier_1_boss", walker: "shop/images/npcs/tier_2_boss",
  patron: "shop/images/npcs/patron", shrine: "shop/images/npcs/shield_generator", monstre: "shop/images/npcs/neutral_bot",
  t1: "shop/images/getting_started/map_t1", t2: "shop/images/getting_started/map_t2",
  rejuvenator: "shop/images/getting_started/map_rejuv", orbe: "shop/images/guide/orb_icon",
  camp: "shop/images/minimap/neutral_medium", "petit camp": "shop/images/minimap/neutral_small",
  "gros camp": "shop/images/minimap/neutral_large", coffre: "shop/images/minimap/neutral_vault",
  boutique: "shop/images/minimap/minimap_shop", soin: "shop/images/minimap/health_pad",
  caisse: "shop/images/minimap/item_crate_spawn", urne: "shop/images/minimap/soul_jar_marker",
  "sbire et orbe": "shop/images/getting_started/lane_training_trooper_coin", logo: "shop/images/main_menu/logo_logo",
};
// Vraies images du jeu, toutes de la carte « City Never Sleeps » (la minimap y montre les quartiers en carrés gris), sauf `bonus`, cadré sur l'objet seul : YouTube sert trois vues de chaque vidéo. [vidéo, vue, cadre x, y, largeur en %, chaîne, petit cadre].
const PHOTOS = {
  hauteur: ["jKqXJfRawzc", 3, 26, 22, 40, "AndrewChicken"], ruelle: ["qi8css3PxxQ", 3, 28, 27, 40, "AVG"],
  // Nos images 3D : le fichier à la place de la vidéo, pas de chaîne.
  pont: ["lane-pont.webp", 0, 14, 0, 80],
  "deux machines": ["TYk1kx_rK0w", 2, 6, 10, 55, "V3sr"],
  "machine": ["XQ9Me39F8Fw", 1, 20, 11, 57, "Djinnsenng Games", [54, 11, 24]], "égouts": ["9L0QtSVC32o", 1, 30, 12, 42, "FpvDronemancer", [34, 34, 26]],
  avenue: ["19gKDmxn0Gc", 2, 31, 20, 46, "Midknight"], boulevard: ["qsa0t5AdJKA", 3, 31, 13, 47, "Midknight"],
  vague: ["DbunQheCEKg", 3, 20, 8, 56, "Side Quest"], sbire: ["DbunQheCEKg", 3, 14, 31, 22, "Side Quest", [30, 38, 7]], "tire sur un sbire": ["RIJYwW_LSwE", 1, 28, 30, 32, "RyanCentral"], "sbire arrive": ["cTjdCuImgUQ", 1, 56, 46, 30, "ovvcci"], "retour en lane": ["cTjdCuImgUQ", 1, 2, 22, 46, "ovvcci"], orbe: ["Qib5-898IhI", 2, 44.5, 33, 20.5, "Save Slot Replay", [54.5, 36, 12]], "lane violet": ["lz40rN-cGrY", 3, 30, 13, 44, "3 Minute Deadlock"], "living ink": ["T0jI9Uk95Qc", 3, 28, 14, 42, "Deadlock Pro Gameplay"],
  poussee: ["ICGa6m4E_cA", 2, 31, 14, 53, "Zerggy"],
  couloir: ["qsa0t5AdJKA", 1, 30, 12, 48, "Midknight"], angle: ["ls2P06a74HU", 2, 26, 10, 42, "Leif"],
  "walker entier": ["3x-eogGmmdA", 2, 32, 3, 48, "MichaHil"], walker: ["3x-eogGmmdA", 2, 51, 6, 28, "MichaHil"],
  "sous le guardian": ["8NgjimzR8HY", 2, 31, 14, 46, "Tangerine"], toit: ["AOprsvGL9Ag", 1, 14, 12, 70, "DuckFilms"],
  zipline: ["64gI8rQOyKc", 3, 27, 13, 46, "Paz", [33, 8, 24]],
  caisse: ["X94oxlqTOU4", 3, 40, 36, 38, "M1-Demo", [42.5, 51, 14]], bonus: ["xuNED2jnEBY", 1, 40, 27, 15, "Karebu"],
  boutique: ["N9cmZnSj_JU", 2, 4, 0, 80, "Gart", [28, 0, 40]],
};
// Les compteurs du jeu restés sur une photo : [x, y, largeur, hauteur] à couvrir, puis le décalage du morceau de la même photo qui les remplace, et son ombre.
const RETOUCHES = {
  vague: [[1, 51, 19, 18, -1, -16], [-3, -4, 106, 9, 0, 5.5]], hauteur: [[-3, 58, 15, 16, 78, -9]], ruelle: [[-3, 55, 11, 12, 10, 0]],
  "deux machines": [[-2, 48.5, 10, 5, 22, 0], [-3, 57, 12, 15, 21, 0], [8, 57, 10, 15, 10, 0], [27, 51, 10, 21, -10, 0], [36, 51, 8, 21, -17, 0]], machine: [[2, 49, 18, 20, 40, 0]],
};
// Les problèmes sans image dans le jeu : une vie qui baisse, un contrôle, une brûlure.
const SIGNES = {
  coeur: ["#ef6f5c", "M12 21C5 15 2 12 2 8a5 5 0 0 1 10-2 5 5 0 0 1 10 2c0 4-3 7-10 13Z"], goutte: ["#ef6f5c", "M12 2c4 6 7 9 7 13a7 7 0 0 1-14 0c0-4 3-7 7-13Z"],
  dash: ["#e8b64c", "M10 5l11 7-11 7v-5H2v-4h8Z"], saut: ["#e8b64c", "M12 2l8 9h-5v6H9v-6H4ZM4 20h16v2H4Z"], slide: ["#e8b64c", "M2 6l13 9V9l7 9-10 3 2-3L2 10ZM2 21h7v2H2Z"],
  crane: ["#ef6f5c", "M12 2a8 8 0 0 0-8 8c0 3 1 5 3 6v4h10v-4c2-1 3-3 3-6a8 8 0 0 0-8-8ZM7 9h4v4H7ZM13 9h4v4h-4Z"], rate: ["#ef6f5c", "M5 2l7 7 7-7 3 3-7 7 7 7-3 3-7-7-7 7-3-3 7-7-7-7Z"],
  croix: ["#6cc79a", "M9 3h6v6h6v6h-6v6H9v-6H3V9h6Z"], vitesse: ["#e8b64c", "M3 5l8 7-8 7ZM12 5l9 7-9 7Z"], sortie: ["#e8b64c", "M3 3h9v4H7v10h5v4H3ZM14 7l7 5-7 5v-3h-4v-4h4Z"],
  temps: ["#e8b64c", "M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20Zm0 3a7 7 0 1 1 0 14a7 7 0 1 1 0-14ZM11 7h2v5h4v2h-6Z"], mur: ["#9fb0b5", "M3 5h8v4H3ZM13 5h8v4h-8ZM3 10h4v4H3ZM9 10h6v4H9ZM17 10h4v4h-4ZM3 15h8v4H3ZM13 15h8v4h-8Z"],
  balle: ["#c98a3a", "M8 22V10c0-4 2-7 4-8 2 1 4 4 4 8v12Z"], eclair: ["#a77bd8", "M13 2 4 14h6l-2 8 10-13h-6Z"], flamme: ["#ef8a3c", "M12 2c1 5 6 7 6 13a6 6 0 0 1-12 0c0-3 2-4 3-7 1 2 2 2 3 2 1-3 0-5 0-8Z"],
};
// Une photo cadrée dans un rectangle de l × h, en SVG.
function photo(nom, l, h, petit = false) {
  if (!Object.hasOwn(PHOTOS, nom)) return null;
  const [video, vue, ...reste] = PHOTOS[nom], [x, y, part] = petit && reste[4] || reste, W = 100 * l / part, H = W * 9 / 16;
  return vignetteSvg(vue ? `https://i.ytimg.com/vi/${video}/maxres${vue}.jpg` : VUES3D + video, W / 2 - x / 100 * W, H / 2 - Math.min(y / 100 * H, H - h), W, H, {preserveAspectRatio: "none"});
}
const CARTE = BASE + "maps/minimap_midtown_mid.png";
// Nos trois lanes refaites en 3D et vues de haut : chacune couvre un quart de la carte en largeur, à la même échelle que le plan du jeu.
const petite3D = nom => leger ? nom.replace(".webp", "-mini.webp") : nom;
const VUES3D = new URL(".", document.currentScript.src).href, VUE3D = {large: .25, haut: .25 * 2368 / 2688};
const imageDuJeu = nom => Object.hasOwn(JEU, nom) ? `${BASE}${JEU[nom]}.webp` : null;
// Nos figurines : une planche par couleur, une pose par ligne, une direction par colonne (0 vers la droite, puis tous les 45°, sens inverse des aiguilles).
// Le Guardian de chaque lane, dessiné par nous : le tien de dos, celui d'en face tourné vers toi. `pieds` : où il touche le sol, en part de la hauteur ; `tete` : la place qu'il lui faut au-dessus.
const GARDIEN = {large: 42, haut: 61, pieds: .88, tete: 47};
const POSES = ["repos", "course", "tir", "slide", "sort", "mort"], FIGURINE = {taille: 66, pieds: .68, tete: 41, badge: 10.5};
// window.FIGURINES_HEROS : un héros peut avoir sa propre planche, {Héros: {image, taille, pieds, tete}}. Aucune n'est dans le dépôt : voir telephone/LISEZMOI.md.
const caseDe = (pose, dx, dy) => `${(Math.round(Math.atan2(-dy, dx) / (Math.PI / 4)) + 8) % 8} ${Math.max(0, POSES.indexOf(pose))} 1 1`;
function figurine(camp, pose, dx, dy, x, y, heros) {
  const propre = window.FIGURINES_HEROS?.[heros], {taille: t, pieds} = propre ?? FIGURINE;
  // Une planche de héros n'a pas la couleur de son camp : c'est le cercle au sol qui la donne.
  return trait("g", {}, trait("ellipse", {cx: x, cy: y, rx: pose === "mort" ? 21 : 12, ry: pose === "mort" ? 12 : 7.5, fill: "#05080a", "fill-opacity": .5, ...(propre && {stroke: COULEURS[camp], "stroke-width": 2})}),
    trait("svg", {x: x - t / 2, y: y - t * pieds, width: t, height: t, viewBox: caseDe(pose, dx, dy)},
      trait("image", {href: VUES3D + petite3D(propre?.image ?? `figurines-${camp}.webp`), width: 8, height: POSES.length, preserveAspectRatio: "none"})));
}
const COULEURS = {toi: "#e8b64c", allie: "#5aa9e6", ennemi: "#ef6f5c", neutre: "#c3cac7", bien: "#6cc79a", mal: "#ef6f5c", violet: "#a77bd8"};
const LANES = {jaune: "#f1cc30", bleue: "#29b1cc", verte: "#59b247"};
const ALLIES = ["Abrams", "Dynamo", "Ivy", "Kelvin", "McGinnis"], ENNEMIS = ["Haze", "Seven", "Bebop", "Wraith", "Infernus", "Lash"];

const L = 360;  // largeur d'une scène, en unités du dessin
let numeroSvg = 0;
function trait(nom, attributs, ...enfants) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", nom);
  for (const [k, v] of Object.entries(attributs)) if (v != null) e.setAttribute(k, v);
  e.append(...enfants.filter(x => x != null));
  return e;
}
function vignetteSvg(adresse, x, y, l, h = l, plus = {}) {
  if (!adresse) return null;
  const i = trait("image", {href: adresse, x: x - l / 2, y: y - h / 2, width: l, height: h, ...plus});
  i.addEventListener("error", () => i.remove());
  return i;
}
const texteSvg = (t, x, y, plus = {}) => trait("text", {x, y, "text-anchor": "middle", class: "t", ...plus}, String(t));

// Trois cadrages de la même rue : x, y, largeur, hauteur.
const RUES = [[330, 62, 1268, 420], [-250, 40, 1268, 420], [60, 105, 1000, 332]];
// Sans carte, une scène mesure 100 sur 70 et se passe dans une vraie rue du jeu, contre une façade, ou vue du dessus.
const DECORS = {
  rue: (h, n) => [vignetteSvg(`${BASE}shop/images/main_menu/bg_city.webp`, ...RUES[n % RUES.length]), trait("rect", {width: L, height: h, fill: "#10171a", opacity: .5})],
  facade: (h, n) => [vignetteSvg(`${BASE}shop/images/main_menu/${n % 2 ? "background_nyc_cityscape_bw" : "three_lane_map_db_image"}.webp`, ...(n % 2 ? [n % 4 > 1 ? 330 : -10, 60, 1010, 568] : [40, 110, 960, 320])),
    trait("rect", {width: L, height: h, fill: n % 2 ? "#1c2f38" : "#10171a", opacity: .55})],
  dessus: h => [trait("rect", {width: L, height: h, fill: "#2a3438"}), ...[12, h - 12].map(y => trait("line", {x1: 0, x2: L, y1: y, y2: y, stroke: "#5d6d70", "stroke-width": 3})),
    trait("line", {x1: 0, x2: L, y1: h / 2, y2: h / 2, stroke: "#4c5a5e", "stroke-width": 3, "stroke-dasharray": "18 16"})],
  fosse: h => [trait("rect", {width: L, height: h, fill: "#4a4644"}), ...[[.47, "#5d5752"], [.42, "#2c2a2f"], [.36, "#211f26"]].map(([r, fill]) =>
    trait("circle", {cx: L / 2, cy: h * .52, r: h * r, fill, stroke: "#767069", "stroke-width": 1.5}))],
};
// Écarte les pions qui se touchent, sans les emmener loin de leur vraie place.
function ecarter(points, mini) {
  for (let tour = 0; tour < 30; tour++) for (const [i, a] of points.entries()) for (const b of points.slice(i + 1)) {
    const dx = b.x - a.x || .01, dy = b.y - a.y || .01, d = Math.hypot(dx, dy), k = (mini - d) / d / 2;
    if (d < mini) { a.x -= dx * k; a.y -= dy * k; b.x += dx * k; b.y += dy * k; }
  }
  return points;
}
// La même scène vue par l'autre équipe : les pions ne bougent pas à l'écran, la carte tourne dessous.
function retourner(s) {
  const points = (liste, de) => liste?.map(p => p.map((v, i) => i >= de && i < de + 2 ? 1 - v : v));
  return {...s, vue: [1 - s.vue[0], 1 - s.vue[1], s.vue[2]], pions: points(s.pions, 1), zones: points(s.zones, 1), textes: points(s.textes, 0), numeros: points(s.numeros, 0), tombees: points(s.tombees, 0),
    fleches: s.fleches?.map(([genre, ...p]) => [genre, ...p.map(v => 1 - v)]), barres: s.barres?.map(p => p.map(v => typeof v === "number" ? 1 - v : v))};
}
// Une lane vue de haut, d'un Guardian à l'autre, sur la vraie carte. On y place tout en % de l'image : [0, 0] en haut à gauche, ta base en bas.
const PLANS = {verte: [.84, .5], bleue: [.5, .5], jaune: [.16, .5]}, PLAN = {large: .23, haut: 330};
function deplier(s) {
  const [cx, cy] = PLANS[s.lane], k = PLAN.large, kh = k * PLAN.haut / L, zoom = Number(s.zoom) || 1, [ax, ay] = s.autour ?? [50, 50];
  const mx = x => cx + (x / 100 - .5) * k, my = y => cy + (y / 100 - .5) * kh;
  const points = (liste, de) => liste?.map(p => p.map((v, i) => i === de ? mx(v) : i === de + 1 ? my(v) : v));
  const suite = p => p.map((v, i) => typeof v !== "number" ? v : i % 2 ? my(v) : mx(v));
  return {hauteur: s.petit ? 240 : PLAN.haut, ...s, plan: true, vue: [mx(ax), my(ay), k / zoom], calques: s.calques ?? ["structures"],
    pions: points(s.pions, 1), textes: points(s.textes, 0), numeros: points(s.numeros, 0), zones: points(s.zones, 1)?.map(z => z.map((v, i) => i === 3 ? v / 100 * k : v)),
    fleches: s.fleches?.map(([genre, ...p]) => [genre, ...suite(p)]), barres: s.barres?.map(suite)};
}
// Une scène : un bout de la vraie carte (vue : centre et largeur), une lane vue de haut, ou un décor.
function scene(s, ctx) {
  if (Object.hasOwn(PLANS, s.lane ?? "")) s = deplier(s);
  if (ctx.sol === 1 && s.vue) { s = retourner(s); ctx = {...ctx, equipe: 1}; }
  // Un conseil à deux héros nommés : si tu joues celui dessiné en allié, « TOI » change de place.
  if (s.pions?.some(p => p[0] === "toi" && p[3] && p[3] !== ctx.heros) && s.pions.some(p => p[0] === "allie" && p[3] === ctx.heros)) {
    const echange = x => x.map(([genre, ...p]) => [genre.replace(/toi|allie/, q => q === "toi" ? "allie" : "toi"), ...p]);
    s = {...s, pions: echange(s.pions), fleches: echange(s.fleches ?? [])};
  }
  const id = `s${++numeroSvg}`, reelle = !s.vue && photo(s.photo, L, Number(s.hauteur) || 250), nombre = v => Number(v) || 0;
  const H = nombre(s.hauteur) || 250;
  const vue = Array.isArray(s.vue) ? s.vue.map(nombre) : null;
  const e = vue ? L / vue[2] : L / 100;
  // Ta base est toujours en bas : pour l'autre équipe, toute la carte fait demi-tour.
  const sens = vue && ctx.equipe === 1 ? -1 : 1;
  const X = x => vue ? sens * (nombre(x) - vue[0]) * e + L / 2 : nombre(x) * e;
  const Y = y => vue ? sens * (nombre(y) - vue[1]) * e + H / 2 : nombre(y) * e;
  const svg = trait("svg", {viewBox: `0 0 ${L} ${H}`, class: "scene", role: "img", "aria-label": s.legende || "Schéma"});
  const defs = trait("defs", {}), dessin = trait("g", {});
  for (const [nom, c] of Object.entries(COULEURS))
    defs.append(trait("marker", {id: `${id}-${nom}`, viewBox: "0 0 10 10", refX: 7, refY: 5, markerWidth: 4.2, markerHeight: 4.2, orient: "auto-start-reverse"},
      trait("path", {d: "M0 0 10 5 0 10Z", fill: c})));
  defs.append(trait("pattern", {id: `${id}-brique`, width: 22, height: 14, patternUnits: "userSpaceOnUse"}, trait("rect", {width: 22, height: 14, fill: "#5e4338"}),
    trait("path", {d: "M0 0H22M0 7H22M6 0V7M17 7V14", stroke: "#432e26", "stroke-width": 1.4, fill: "none"})));
  svg.append(defs, trait("rect", {y: s.plan ? -90 : 0, width: L, height: s.plan ? H + 90 : H, fill: s.plan ? "#66757a" : "#343f43"}), dessin);
  const bord = s.plan ? Math.min(...[-1, 1].map(k => Y(.5 + k * VUE3D.haut / 2))) : 0;  // le haut de l'image de la lane : on ne montre jamais plus loin
  const mettre = (...x) => dessin.append(...x.filter(Boolean)), poses = [], mots = [];  // les structures dessinées, et les mots à écrire en dernier
  // Un mot qui tomberait sur une structure monte ou descend juste assez.
  const libre = (x, y, large) => [0, -14, 14, -26, 26, -38].map(d => y + d).find(v => v > 12 && v < H - 3 && !poses.some(p => Math.abs(p.x - x) < p.r + large && v > p.y - p.r - 2 && v - 11 < p.y + p.r)) ?? y;

  if (vue) {
    mettre(trait("image", {href: CARTE, x: L / 2 - vue[0] * e, y: H / 2 - vue[1] * e, width: e, height: e, transform: sens < 0 ? `rotate(180 ${L / 2} ${H / 2})` : null}));
    if (s.plan) for (const [nom, [cx, cy]] of Object.entries(PLANS)) {  // la vraie lane, en 3D, posée pile sur le plan
      const l = VUE3D.large * e, h = VUE3D.haut * e;
      if (Math.abs(X(cx) - L / 2) > (l + L) / 2) continue;
      mettre(vignetteSvg(`${VUES3D}${petite3D(`lane-${nom}.webp`)}`, X(cx), Y(cy), l, h, {transform: sens < 0 ? `rotate(180 ${X(cx)} ${Y(cy)})` : null}),
        trait("rect", {y: -90, width: L, height: H + 90, fill: "#0b1114", opacity: .14}));
    }
    const t = ctx.terrain ?? {}, calques = s.calques ?? ["lanes", "structures"];
    const dedans = ([x, y]) => X(x) > -20 && X(x) < L + 20 && Y(y) > -20 && Y(y) < H + 20;
    if (calques.includes("lanes")) for (const [nom, ligne] of Object.entries(t.lanes ?? {}))
      mettre(trait("polyline", {points: ligne.map(([x, y]) => `${X(x)},${Y(y)}`).join(" "), fill: "none", stroke: LANES[nom] ?? "#999", "stroke-width": 5, "stroke-linejoin": "round", opacity: .5}));
    if (calques.includes("caisses")) for (const p of (t.caisses ?? []).filter(dedans))
      mettre(trait("rect", {x: X(p[0]) - 3, y: Y(p[1]) - 3, width: 6, height: 6, rx: 1, fill: "#e0a765"}));
    const poser = (calque, choisir, taille) => calques.includes(calque) && (t[calque] ?? []).filter(dedans).forEach(p =>
      mettre(vignetteSvg(imageDuJeu(choisir(p)), X(p[0]), Y(p[1]), taille)));
    poser("camps", p => ({weak: "petit camp", medium: "camp", strong: "gros camp", vault: "coffre"})[p[2]] ?? "camp", 50);
    poser("boutiques", () => "boutique", 26);
    poser("soins", () => "soin", 13);
    poser("urne", () => "urne", 26);
    if (calques.includes("bonus")) for (const p of (t.bonus ?? []).filter(dedans)) mettre(
      trait("circle", {cx: X(p[0]), cy: Y(p[1]), r: 11, fill: "#7c4ec4", stroke: "#fff", "stroke-width": 1.5}), texteSvg("+", X(p[0]), Y(p[1]) + 6, {class: "t gros"}));
    const tombee = (x, y) => (s.tombees ?? []).some(p => Math.hypot(x - p[0], y - p[1]) < .05);
    if (calques.includes("structures")) for (const [x, y, genre, equipe] of (t.structures ?? []).filter(dedans)) {
      if (tombee(x, y)) { mettre(trait("path", {d: `M${X(x) - 8} ${Y(y) - 8}l16 16m0-16l-16 16`, stroke: "#8d9996", "stroke-width": 4, "stroke-linecap": "round"})); continue; }
      if (s.plan && genre === "guardian") {
        const camp = equipe === (ctx.equipe ?? 0) ? "allie" : "ennemi", {large, haut, pieds, tete} = GARDIEN, py = Math.max(Y(y), bord + tete);  // l'image de la lane s'arrête juste derrière lui
        poses.push({x: X(x), y: py, r: 18, debout: tete});
        mettre(trait("ellipse", {cx: X(x), cy: py, rx: 18, ry: 9.5, fill: "#05080a", "fill-opacity": .5, stroke: COULEURS[camp], "stroke-width": 2}),
          vignetteSvg(`${VUES3D}gardien-${camp}.webp`, X(x), py - haut * (pieds - .5), large, haut));
        continue;
      }
      const c = equipe === (ctx.equipe ?? 0) ? COULEURS.allie : COULEURS.ennemi, r = genre === "patron" ? 15 : 11;
      poses.push({x: X(x), y: Y(y), r});
      mettre(trait("rect", {x: X(x) - r, y: Y(y) - r, width: 2 * r, height: 2 * r, rx: 4, fill: "#10171a", stroke: c, "stroke-width": 2}),
        genre === "patron" ? vignetteSvg(imageDuJeu("patron"), X(x), Y(y), 25) : vignetteSvg(imageDuJeu(genre === "walker" ? "t2" : "t1"), X(x), Y(y), 15));
    }
  }
  if (!vue) mettre(...(DECORS[s.decor] ?? DECORS.rue)(H, ctx.variante ?? 0));
  if (reelle) mettre(reelle, trait("rect", {width: L, height: H, fill: "#10171a", opacity: .16}));
  for (const [x, y, l, h, dx, dy, ombre] of reelle && RETOUCHES[s.photo] || []) {
    const n = `${id}-r${defs.childNodes.length}`, copie = photo(s.photo, L, H);
    copie.setAttribute("transform", `translate(${-dx * e} ${-dy * e})`);
    defs.append(trait("filter", {id: `${n}f`, x: "-50%", y: "-50%", width: "200%", height: "200%"}, trait("feGaussianBlur", {stdDeviation: 4})),
      trait("mask", {id: n, maskUnits: "userSpaceOnUse", x: 0, y: 0, width: L, height: H}, trait("rect", {x: X(x), y: Y(y), width: l * e, height: h * e, rx: 8, fill: "#fff", filter: `url(#${n}f)`})));
    reelle.after(trait("g", {mask: `url(#${n})`}, copie, ombre ? trait("rect", {width: L, height: H, fill: "#141c3c", opacity: ombre}) : ""));
  }
  for (const [x, y, l, h, nom] of s.murs ?? []) mettre(
    trait("rect", {x: X(x), y: Y(y), width: nombre(l) * e, height: nombre(h) * e, fill: `url(#${id}-brique)`, stroke: "#2b1f1a", "stroke-width": 1.5}),
    s.decor === "facade" ? trait("rect", {x: X(x) - 2, y: Y(y) - 2, width: nombre(l) * e + 4, height: 6, rx: 1, fill: "#b79a86"}) : null,
    nom ? texteSvg(nom, X(nombre(x) + nombre(l) / 2), Y(nombre(y) + nombre(h) / 2) + 4, {class: "t doux"}) : null);
  for (const [ton, x, y, r, nom] of s.zones ?? []) mettre(
    trait("circle", {cx: X(x), cy: Y(y), r: nombre(r) * e, fill: COULEURS[ton] ?? COULEURS.neutre, "fill-opacity": .2, stroke: COULEURS[ton] ?? COULEURS.neutre, "stroke-width": 2, "stroke-dasharray": "5 4"}),
    nom ? texteSvg(nom, X(x), Y(y) + nombre(r) * e + 15) : null);
  for (const [x1, y1, x2, y2, nom] of s.barres ?? []) mettre(
    trait("line", {x1: X(x1), y1: Y(y1), x2: X(x2), y2: Y(y2), stroke: "#6fd6f2", "stroke-width": 8, "stroke-linecap": "round"}),
    nom ? texteSvg(nom, (X(x1) + X(x2)) / 2, Math.max(Y(y1), Y(y2)) + 18) : null);
  for (const [genre, ...p] of s.fleches ?? []) {
    const tir = genre.startsWith("tir"), qui = tir ? genre.slice(4) || "toi" : genre, c = COULEURS[qui] ?? COULEURS.neutre;
    const pts = []; for (let i = 0; i + 1 < p.length; i += 2) pts.push(`${X(p[i])},${Y(p[i + 1])}`);
    mettre(trait("polyline", {points: pts.join(" "), class: "contour", fill: "none"}),
      trait("polyline", {points: pts.join(" "), fill: "none", stroke: c, "stroke-width": tir ? 2.5 : 4, "stroke-linejoin": "round", "stroke-linecap": "round",
        "stroke-dasharray": tir ? "2 7" : null, "marker-end": `url(#${id}-${COULEURS[qui] ? qui : "neutre"})`}));
  }
  let a = 0, n = 0;
  let haut = 0; const badges = [];
  const figurines = s.plan && s.petit;  // de près, sur nos lanes en 3D
  // Ce que fait une figurine se lit dans le dessin : sa flèche dit si elle court ou si elle tire ; sinon elle regarde l'adversaire le plus proche.
  const geste = (camp, x, y, x0, y0) => {
    const siennes = (s.fleches ?? []).filter(([g, ...p]) => (g.startsWith("tir") ? g.slice(4) || "toi" : g) === camp && Math.hypot(X(p[0]) - x0, Y(p[1]) - y0) < 48);
    const f = siennes.find(([g]) => g.startsWith("tir")) ?? siennes[0];
    if (f) return {pose: f[0].startsWith("tir") ? "tir" : camp === "toi" && /slide/i.test(s.legende ?? "") ? "slide" : "course", dx: X(f[3]) - X(f[1]), dy: Y(f[4]) - Y(f[2])};
    const venu = camp === "toi" && pions.find(p => p.genre === "depart");
    if (venu) return {pose: "course", dx: x - venu.x, dy: y - venu.y};
    const face = pions.filter(p => /^(toi|allie|ennemi)$/.test(p.genre) && (p.genre === "ennemi") !== (camp === "ennemi")).sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y))[0];
    return {pose: "repos", dx: face ? face.x - x : 0, dy: face ? face.y - y : camp === "ennemi" ? 1 : -1};
  };
  const pions = (s.pions ?? []).map(([genre, x, y, nom, taille, vie, mort, pose]) => ({genre, nom, vie, mort, pose, x: X(x), y: Y(y), x0: X(x), y0: Y(y), r: (nombre(taille) || 1) * (s.plan ? 18 : vue ? 16 : 21)}));
  if (vue) {
    const heros = pions.filter(p => p.genre !== "image" && !p.genre.startsWith("sbires"));
    ecarter(heros, 33);
    if (!s.ton) for (const p of heros) for (const q of poses) {  // un héros ne cache pas une structure
      const dx = p.x - q.x || .01, dy = p.y - q.y || .01, d = Math.hypot(dx, dy), mini = q.r + p.r + 1;
      if (p.genre !== "toi" && d < mini) { p.x = q.x + dx * mini / d; p.y = q.y + dy * mini / d; }
    }
    if (!s.ton) ecarter(heros, 33);
  }
  if (s.plan) {  // une figurine ou un Guardian debout dépasse du point qu'il marque : on montre un peu plus de rue au-dessus
    haut = Math.ceil(Math.min(90, Math.max(0, -bord), Math.max(0, ...poses.filter(q => q.debout).map(q => q.debout - q.y), ...(figurines ? pions : []).filter(p => /^(toi|allie|ennemi)$/.test(p.genre)).map(p => (p.vie != null ? 78 : 66) + (window.FIGURINES_HEROS ? 9 : 0) - p.y))));
    svg.setAttribute("viewBox", `0 ${-haut} ${L} ${H + haut}`);
  }
  if (figurines) pions.sort((p, q) => p.y - q.y);  // celui de devant cache celui de derrière
  for (let {genre, nom, vie, mort, pose, x0, y0, x: px, y: py, r} of pions) {
    if (genre === "?") { mettre(trait("rect", {x: px - 13, y: py - 13, width: 26, height: 26, rx: 5, fill: "#2a1f1d", stroke: COULEURS.ennemi, "stroke-width": 2, "stroke-dasharray": "4 3"}), texteSvg("?", px, py + 7, {class: "t gros"})); continue; }
    if (genre === "image" && Object.hasOwn(PHOTOS, nom)) {
      const decoupe = `${id}-p${dessin.childNodes.length}`, g = trait("svg", {x: px - r, y: py - r, width: 2 * r, height: 2 * r, viewBox: "0 0 100 100"}, photo(nom, 100, 100, true));
      defs.append(trait("clipPath", {id: decoupe}, trait("circle", {cx: px, cy: py, r})));
      mettre(trait("g", {"clip-path": `url(#${decoupe})`}, g), trait("circle", {cx: px, cy: py, r, fill: "none", stroke: "#f0eadc", "stroke-width": 2})); continue;
    }
    if (genre === "image") {
      mettre(vignetteSvg(ctx.icones?.[nom] ?? imageDuJeu(nom), px, py, 2 * r)); continue;
    }
    if (genre.startsWith("sbire")) {
      const c = genre === "sbires" ? COULEURS.allie : COULEURS.ennemi;
      for (const [dx, dy] of (genre === "sbire_e" ? [[0, 0]] : vue ? [[-9, 5], [9, 5], [0, -8]] : [[-14, 8], [14, 8], [0, -12]])) mettre(trait("circle", {cx: px + dx, cy: py + dy, r: vue ? 7.5 : 12, fill: "#10171a", stroke: c, "stroke-width": 2}),
        vignetteSvg(imageDuJeu("sbire"), px + dx, py + dy, vue ? 12 : 19));
      continue;
    }
    if (genre === "depart") {  // où tu étais avant de bouger
      const decoupe = `${id}-p${dessin.childNodes.length}`;
      defs.append(trait("clipPath", {id: decoupe}, trait("circle", {cx: px, cy: py, r})));
      mettre(vignetteSvg(ctx.portraits?.[ctx.heros], px, py, 2 * r, 2 * r, {"clip-path": `url(#${decoupe})`, opacity: .4}), trait("circle", {cx: px, cy: py, r, fill: "none", stroke: COULEURS.toi, "stroke-width": 2, "stroke-dasharray": "4 4", opacity: .7})); continue;
    }
    const camp = genre === "toi" ? "toi" : genre === "allie" ? "allie" : "ennemi";
    const debout = figurines && {x: px, ...geste(camp, px, py, x0, y0), ...(mort ? {pose: "mort"} : pose ? {pose} : {})};
    const heros = camp === "toi" ? nom ?? ctx.heros : nom ?? (camp === "allie" ? ALLIES[a++ % 5] : ENNEMIS[n++ % 6]);
    if (debout) { mettre(figurine(camp, debout.pose, debout.dx, debout.dy, px, py, heros)); r = FIGURINE.badge;
      const pied = py, dessus = debout.pose === "mort" ? 27 : debout.pose === "slide" ? 33 : (window.FIGURINES_HEROS?.[heros] ?? FIGURINE).tete + 9, sommet = r + (vie != null ? 14 : 2) - haut, gene = (x, y) => y < sommet || x < r || x > L - r || [...poses, ...badges].some(p => Math.hypot(p.x - x, p.y - y) < p.r + r - 2);
      // Le portrait au-dessus de la tête, sinon à côté.
      const cote = Math.max(sommet, pied - dessus + 15);
      [px, py] = [[px, pied - dessus], [px + 21, cote], [px - 21, cote]].find(q => !gene(...q)) ?? [px + 21, cote];
      badges.push({x: px, y: py, r}); if (camp === "toi") mots.push(texteSvg("TOI", debout.x, Math.min(H - 4, pied + 17), {class: "t toi"})); }
    // Les ennemis sont carrés, les alliés ronds : la couleur n'est jamais le seul repère.
    const forme = plus => camp === "ennemi" ? trait("rect", {x: px - r, y: py - r, width: 2 * r, height: 2 * r, rx: 4, ...plus}) : trait("circle", {cx: px, cy: py, r, ...plus});
    const decoupe = `${id}-p${dessin.childNodes.length}`;
    defs.append(trait("clipPath", {id: decoupe}, forme({})));
    mettre(forme({fill: "#4a6067"}), vignetteSvg(ctx.portraits?.[heros], px, py, 2 * r, 2 * r, {"clip-path": `url(#${decoupe})`}),
      forme({fill: "none", stroke: COULEURS[camp], "stroke-width": camp === "toi" ? 3.5 : 2.5}),
      mort ? trait("path", {d: `M${px - r * .75} ${py - r * .75}l${1.5 * r} ${1.5 * r}m0 ${-1.5 * r}l${-1.5 * r} ${1.5 * r}`, stroke: "#fff", "stroke-width": 3, "stroke-linecap": "round", "stroke-opacity": .9}) : null);
    if (camp === "toi" && !debout) {  // dessous, sinon dessus, sinon à côté : jamais sur un autre dessin
      const gene = [...poses, ...(vue ? pions.filter(p => p.x !== px || p.y !== py) : [])], bas = Math.min(H - 4, py + r + 13);
      const [mx, my] = [[px, bas], [px, py - r - 6], [px + r + 15, py + 4], [px - r - 15, py + 4]].find(([x, y]) => y > 12 && !gene.some(p => Math.abs(p.x - x) < p.r + 11 && y > p.y - p.r - 1 && y - 10 < p.y + p.r)) ?? [px, bas];
      mots.push(texteSvg("TOI", mx, my, {class: "t toi"}));
    }
    if (vie != null) mettre(trait("rect", {x: px - 20, y: py - r - 13, width: 40, height: 8, rx: 2, fill: "#10171a", stroke: "#f0eadc", "stroke-width": 1}),
      trait("rect", {x: px - 19, y: py - r - 12, width: 38 * nombre(vie) / 100, height: 6, rx: 1, fill: camp === "ennemi" || vie < 35 ? COULEURS.ennemi : COULEURS.bien}));
  }
  for (const [x, y, nom] of s.numeros ?? []) {
    const b = badges.find(p => Math.hypot(p.x - X(x), p.y - Y(y)) < p.r + 12), nx = b ? b.x + (X(x) > b.x ? 1 : -1) * (b.r + 13) : X(x);
    mettre(trait("circle", {cx: nx, cy: Y(y), r: 10, fill: COULEURS.toi}), texteSvg(nom, nx, Y(y) + 5, {class: "t nuit"}));
  }
  for (const [x, y, nom, ton] of s.textes ?? []) mettre(texteSvg(nom, X(x), libre(X(x), Y(y), nom.length * 3.3), {fill: COULEURS[ton] ?? null}));
  mettre(...mots);
  return svg;
}

// Un portrait et sa barre de vie, posés en (0, 0) : on les déplace ensuite. Les ennemis sont carrés, les alliés ronds.
function jeton(qui, nom, r, ctx, defs, id) {
  const c = COULEURS[qui], forme = plus => qui === "ennemi" ? trait("rect", {x: -r, y: -r, width: 2 * r, height: 2 * r, rx: 4, ...plus}) : trait("circle", {r, ...plus});
  defs.append(trait("clipPath", {id}, forme({})));
  const vie = trait("rect", {x: -12, y: -r - 6, height: 3, width: 24, fill: qui === "ennemi" ? COULEURS.ennemi : COULEURS.bien}), croix = trait("path", {d: `M${-r * .75} ${-r * .75}l${1.5 * r} ${1.5 * r}m0 ${-1.5 * r}l${-1.5 * r} ${1.5 * r}`, stroke: "#fff", "stroke-width": 3, "stroke-linecap": "round"});
  const barre = trait("g", {}, trait("rect", {x: -13, y: -r - 7, width: 26, height: 5, rx: 1, fill: "#10171a"}), vie), portrait = vignetteSvg(ctx.portraits?.[nom], 0, 0, 2 * r, 2 * r, {"clip-path": `url(#${id})`});
  const g = trait("g", {}, trait("title", {}, nom), forme({fill: "#4a6067"}), portrait, forme({fill: "none", stroke: c, "stroke-width": qui === "toi" ? 3.5 : 2.5}), barre, croix);
  return {g, vie, barre, croix, r};
}
// Une scène rejouée : la carte ne bouge pas, les joueurs s'y déplacent avec le curseur. Le film vient de decisions.filmer : par joueur et
// par image, cinq signes (x, y, vie en base 36). figee : la scène dessinée, montrée tant qu'on ne touche pas au curseur.
const IMAGE = 2, SAUT = .18, VITESSE = 2.5;  // secondes entre deux images ; plus loin, c'est une téléportation ; vitesse de lecture
const deHeros = nom => /^[AEIOUÉ]/.test(nom) ? `d'${nom}` : `de ${nom}`;
function rejouer({film, vue, depart, figee, fond}, ctx, horloge) {
  const joueurs = film.joueurs.map(([nom, qui, s]) => ({nom, qui, images: (s.match(/.{5}/g) ?? []).map(m => m[0] === "-" ? null
    : {x: parseInt(m.slice(0, 2), 36) / 1295, y: parseInt(m.slice(2, 4), 36) / 1295, vie: parseInt(m[4], 36) / 35})}));
  const duree = (Math.max(...joueurs.map(j => j.images.length)) - 1) * IMAGE, sens = ctx.equipe === 1 ? -1 : 1, e = L / vue[2], H = L;
  const X = x => sens * (x - vue[0]) * e + L / 2, Y = y => sens * (y - vue[1]) * e + H / 2, moi = joueurs.find(j => j.qui === "toi");
  const faits = [...film.morts.map(([t, k, x, y, tueur]) => ({t: t - film.t, k, x, y, camp: joueurs[k].qui, qui: joueurs[k].nom, tueur, mot: `${joueurs[k].qui === "toi" ? "Ta mort" : `Mort ${deHeros(joueurs[k].nom)}`}${tueur ? `, par ${tueur}` : ""}`})),
    ...film.prises.map(([t, nom, nous]) => ({t: t - film.t, camp: nous ? "ennemi" : "allie", mot: `${nous ? "Vous prenez" : "Ils prennent"} ${/^(Mid|Patron)/.test(nom) ? "le" : "un"} ${nom}`}))].sort((a, b) => a.t - b.t);
  const place = (j, t) => {  // entre deux images, on avance tout droit, sauf téléportation
    const i = Math.min(j.images.length - 1, Math.floor(t / IMAGE)), a = j.images[i], b = j.images[i + 1], k = t / IMAGE - i;
    return !a ? null : !b || Math.hypot(a.x - b.x, a.y - b.y) > SAUT ? a : {x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, vie: a.vie + (b.vie - a.vie) * k};
  };
  // Les sbires des deux équipes, lus dans le replay : par image, cinq signes chacun (n : à vous, e : à eux ; puis x et y).
  const sbires = (film.sbires ?? []).map(s => (s.match(/.{5}/g) ?? []).map(m => ({nous: m[0] === "n", x: parseInt(m.slice(1, 3), 36) / 1295, y: parseInt(m.slice(3, 5), 36) / 1295})));
  // Les sorts et les objets utilisés, lus dans le replay : l'image reste trois secondes à côté de celui qui les lance.
  const sorts = (film.sorts ?? []).map(([s, k, nom]) => ({t: s - film.t, k, nom})), DUREE_SORT = 3;
  const imageDuSort = (k, nom) => ctx.sorts?.[joueurs[k].nom]?.find(([n]) => n === nom)?.[1] ?? ctx.icones?.[nom];
  // Les ennemis que ta minimap ne montrait pas à cet instant, lus dans le replay : un signe par image, 1 pour caché.
  const cache = (n, t) => film.caches?.[n]?.[Math.min(film.caches[n].length - 1, Math.round(t / IMAGE))] === "1";
  let vagues;
  let svg, calque, trace, pions, t = Math.min(duree, Math.max(0, depart - film.t)), marche = 0, touche = false;
  const cadre = el("div", "ecran", figee), curseur = el("input", "curseur"), temps = el("output", "", horloge(film.t + t)), jouer = bouton("lire", () => marche ? arreter() : lancer(), "▶");
  Object.assign(curseur, {type: "range", min: 0, max: duree, step: .5, value: t});
  curseur.setAttribute("aria-label", "Avancer ou reculer dans la scène");
  const lances = el("p", "lances"), enToutes = s => `${Math.floor(s / 60)} min ${String(Math.floor(s % 60)).padStart(2, "0")}`, debut = Math.max(0, (faits.find(f => f.qui)?.t ?? 3) - 3), dit = el("div", "dit");
  curseur.setAttribute("aria-valuetext", enToutes(film.t + t));
  const lent = bouton("lent", () => { const l = lent.getAttribute("aria-pressed") !== "true"; lent.setAttribute("aria-pressed", l); }, "Lent"); lent.setAttribute("aria-pressed", "false"); lent.title = "Rejouer à la vitesse du jeu";
  // Ce qui se passe à cet instant, écrit sur la carte : pas besoin de la quitter des yeux.
  function raconter() {
    const passes = faits.filter(f => f.t <= t), f = passes.at(-1), morts = c => passes.filter(q => q.qui && (q.camp === "ennemi") === c).length;
    dit.textContent = f && t - f.t <= 5 ? `${horloge(film.t + f.t)} : ${LANGUE === "fr" ? f.mot[0].toLowerCase() + f.mot.slice(1) : f.mot}` : passes.some(q => q.qui) ? `Morts chez vous : ${morts(false)}, chez eux : ${morts(true)}` : "Personne n'est encore mort";
  }
  // Les sorts des cinq dernières secondes, avec leur nom : l'image seule ne suffit pas à qui ne connaît pas le héros.
  function nommer() {
    const l = sorts.filter(s => s.t <= t && t - s.t < 5).slice(-4).reverse();
    lances.replaceChildren(...l.map(s => { const q = joueurs[s.k], i = imageDuSort(s.k, s.nom), im = i && Object.assign(el("img"), {src: i, alt: "", width: 24, height: 24}); if (im) im.onerror = () => im.remove();
      return el("span", q.qui, im || null, `${q.qui === "toi" ? "Toi" : q.nom}${LANGUE === "fr" ? " :" : ":"} `, el("b", "", s.nom)); }), ...(l.length ? [] : [el("span", "", "Les sorts lancés s'affichent ici.")]));
  }
  const reperes = faits.map(f => { const i = el("i", f.camp); i.style.left = `calc(11px + (100% - 22px) * ${Math.min(1, f.t / duree)})`; return i; });
  const visage = nom => { const i = el("img"); Object.assign(i, {src: ctx.portraits?.[nom] ?? "", alt: nom, width: 26, height: 26}); return i; };
  const lignes = faits.map(f => { const b = bouton(`fait ${f.camp}`, () => { arreter(); aller(Math.max(0, f.t - 1)); }, el("b", "", horloge(film.t + f.t)), ...(f.qui ? [f.tueur ? visage(f.tueur) : null, f.tueur ? "→" : null, visage(f.qui)] : [f.mot]));
    b.setAttribute("aria-label", `${horloge(film.t + f.t)}, ${f.mot}`); b.title = f.mot; return b; });
  function ouvrir() {  // la carte vide et les pions ne sont dessinés qu'au premier geste
    svg = scene({...fond, vue, hauteur: H, pions: [], fleches: [], legende: "La scène rejouée"}, ctx);
    const defs = trait("defs", {}), id = `f${++numeroSvg}`; calque = trait("g", {}); vagues = trait("g", {}); trace = trait("polyline", {fill: "none", stroke: COULEURS.toi, "stroke-width": 3.5, "stroke-linejoin": "round", "stroke-linecap": "round", opacity: .75});
    svg.append(defs, vagues, trace, calque);
    pions = joueurs.map((j, n) => {
      return {j, ...jeton(j.qui, j.nom, j.qui === "toi" ? 14 : 12.5, ctx, defs, `${id}-${n}`), sort: null};
    });
    for (const p of pions) {
      p.sort = trait("g", {transform: `translate(${p.r + 7} ${p.r - 5})`}, trait("circle", {r: 10, fill: "#10171a", stroke: COULEURS[p.j.qui], "stroke-width": 2}), trait("image", {x: -8, y: -8, width: 16, height: 16}));
      p.sort.style.display = "none"; p.g.append(p.sort);
    }
    calque.append(...pions.filter(p => p.j.qui !== "toi").map(p => p.g), ...pions.filter(p => p.j.qui === "toi").map(p => p.g));
    cadre.replaceChildren(svg, dit);
  }
  function dessiner() {
    const vus = [], ceux = sbires[Math.min(sbires.length - 1, Math.round(t / IMAGE))] ?? [];
    vagues.replaceChildren(...ceux.map(s => trait("circle", {cx: X(s.x).toFixed(1), cy: Y(s.y).toFixed(1), r: 4, fill: s.nous ? COULEURS.allie : COULEURS.ennemi, stroke: "#10171a", "stroke-width": 1.5})));
    for (const [n, p] of pions.entries()) {
      const chute = film.morts.findLast(m => m[1] === n && m[0] - film.t <= t), ici = place(p.j, t), depuis = chute && t - (chute[0] - film.t);
      const mort = chute && (!ici || depuis < 3), lieu = mort ? {x: chute[2], y: chute[3], vie: 0} : ici;
      p.g.style.display = lieu ? "" : "none";
      if (!lieu) continue;
      p.croix.style.display = mort ? "" : "none"; p.barre.style.display = mort ? "none" : ""; p.g.style.opacity = mort ? .6 : cache(n, t) ? .45 : 1; p.g.style.strokeDasharray = !mort && cache(n, t) ? "4 3" : "";
      p.vie.setAttribute("width", 24 * lieu.vie); vus.push({p, x: X(lieu.x), y: Y(lieu.y)});
    }
    ecarter(vus, 27);
    for (const v of vus) v.p.g.setAttribute("transform", `translate(${v.x.toFixed(1)} ${v.y.toFixed(1)})`);
    const pas = []; let avant = null;  // ton trajet depuis le début, repris à zéro après une mort ou une téléportation
    for (let s = 0; moi && s <= t; s += IMAGE) { const q = moi.images[s / IMAGE]; if (!q || avant && Math.hypot(q.x - avant.x, q.y - avant.y) > SAUT) pas.length = 0; if (q) pas.push(`${X(q.x)},${Y(q.y)}`); avant = q; }
    const q = moi && place(moi, t); if (q) pas.push(`${X(q.x)},${Y(q.y)}`);
    trace.setAttribute("points", pas.join(" "));
    for (const [n, p] of pions.entries()) {
      const s = sorts.findLast(s => s.k === n && s.t <= t && t - s.t < DUREE_SORT), i = s && imageDuSort(n, s.nom);
      p.sort.style.display = i ? "" : "none";
      if (i && p.vu !== i) { p.sort.lastChild.setAttribute("href", i); p.vu = i; }
    }
  }
  const rangee = el("div", "faits", ...lignes);  // une seule rangée : elle suit la scène
  function aller(v) {
    if (!svg) ouvrir();
    t = Math.min(duree, Math.max(0, v)); curseur.value = t; temps.textContent = horloge(film.t + t); curseur.setAttribute("aria-valuetext", enToutes(film.t + t)); raconter(); if (sorts.length) nommer();
    lignes.forEach((l, i) => l.classList.toggle("passe", faits[i].t <= t));
    const l = lignes.findLast((_, i) => faits[i].t <= t); rangee.scrollLeft = l ? l.offsetLeft - rangee.offsetLeft - 40 : 0;
    dessiner();
  }
  function arreter() { cancelAnimationFrame(marche); marche = 0; jouer.textContent = "▶"; jouer.setAttribute("aria-label", "Rejouer la scène"); }
  function lancer() {
    if (!touche || t >= duree) aller(debut);
    touche = true; jouer.textContent = "❚❚"; jouer.setAttribute("aria-label", "Mettre en pause");
    let avant = performance.now();
    const pas = n => { if (!cadre.isConnected) return arreter(); aller(t + (n - avant) / 1000 * (lent.getAttribute("aria-pressed") === "true" ? 1 : VITESSE)); avant = n; if (t >= duree) return arreter(); marche = requestAnimationFrame(pas); };
    marche = requestAnimationFrame(pas);
  }
  curseur.addEventListener("input", () => { arreter(); touche = true; aller(Number(curseur.value)); });
  arreter(); if (sorts.length) nommer();
  return [cadre, el("div", "commandes", jouer, el("span", "glisse", curseur, ...reperes), temps, lent), sorts.length ? lances : null, Object.keys(film.caches ?? {}).length ? el("p", "pales", "En pâle et en pointillé : les ennemis que ta minimap ne montrait pas à cet instant.") : null, faits.length ? rangee : null].filter(Boolean);
}

// Un conseil raconté dans l'ordre : `film` dans son schéma, une ou deux versions (l'erreur, le bon geste). Tout est inventé pour l'exemple, et la page le dit.
// Chaque étape dit où va chacun, qui tire, qui perd de la vie ; le dessin est calculé pour n'importe quel instant, donc on peut reculer.
const DUREE = 4, INSTANT = .4;  // secondes par étape ; moment d'un `saut` dans son étape
const doux = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
// Un point sur un trajet [x, y, x, y…], à la part k de sa longueur, et la direction suivie.
function surLeTrajet(points, k) {
  const bouts = points.slice(1).map((b, i) => [points[i], b, Math.hypot(b[0] - points[i][0], b[1] - points[i][1])]);
  let reste = k * bouts.reduce((n, b) => n + b[2], 0);
  for (const [i, [a, b, d]] of bouts.entries()) {
    if (reste <= d && d || i === bouts.length - 1) { const p = d ? Math.min(1, reste / d) : 1; return {x: a[0] + (b[0] - a[0]) * p, y: a[1] + (b[1] - a[1]) * p, dx: b[0] - a[0], dy: b[1] - a[1]}; }
    reste -= d;
  }
}
// Où en est chacun à l'étape i, à la part k de cette étape.
function ouEnEst(v, acteurs, i, k) {
  const etat = {};
  for (const nom of Object.keys(acteurs)) {
    let ici = v.depart[nom] ?? null, vie = 100, bouge = null;
    for (let n = 0; n <= i; n++) {
      const e = v.etapes[n], p = n < i ? 1 : k, saut = e.saut?.[nom], quand = saut ? ici ? INSTANT : 0 : 0;  // arriver dans la scène : dès le début de l'étape
      const va = e.va?.[nom], but = e.vie?.[nom];
      bouge = null;
      if (saut && p >= quand) ici = saut;
      if (va && ici && p >= quand) {
        const part = doux((p - quand) / (.85 - quand)), trajet = [ici]; for (let q = 0; q < va.length; q += 2) trajet.push([va[q], va[q + 1]]);
        const m = surLeTrajet(trajet, part); ici = [m.x, m.y]; if (part > 0 && part < 1) bouge = [m.dx, m.dy];
      }
      if (but != null) vie += (but - vie) * Math.min(1, Math.max(0, (p - .3) / .6));
    }
    etat[nom] = ici && {x: ici[0], y: ici[1], vie, bouge};
  }
  return etat;
}
function derouler(film, ctx) {
  const versions = film.versions, ecran = el("div", "version"), choix = versions.length > 1 ? versions.map((v, i) => { const [mot, signe] = TONS[v.ton]; return bouton("", () => montrer(i), `${signe} ${mot}`); }) : [];
  let arret = () => {};
  function montrer(i) {
    arret(); choix.forEach((b, n) => b.setAttribute("aria-pressed", n === i));
    const [arreter, ...pieces] = uneVersion(film, versions[i], ctx); arret = arreter; ecran.replaceChildren(...pieces);
  }
  const rang = choix.length ? el("div", "ranger", ...choix) : null;
  if (rang) { rang.setAttribute("role", "group"); rang.setAttribute("aria-label", "L'erreur ou le bon geste"); }
  montrer(versions.findIndex(v => v.ton === "bien"));
  return el("figure", "film", el("h4", "", "Étape par étape"), rang, ecran, el("p", "note", "Exemple inventé pour expliquer : les durées et les barres de vie ne sont pas celles d'une vraie partie."));
}
function uneVersion(film, v, ctx) {
  const {lane} = film, H = lane ? 240 : 250, zoom = film.zoom ?? 1, [ax, ay] = film.autour ?? [50, 50];
  // Les pions ne bougent pas à l'écran quand la carte tourne pour l'autre équipe : leurs places ne dépendent que du cadre.
  const X = x => L / 2 + (lane ? (x - ax) / 100 * zoom : (x - film.vue[0]) / film.vue[2]) * L, Y = y => H / 2 + (lane ? (y - ay) / 100 * zoom * PLAN.haut : (y - film.vue[1]) / film.vue[2] * L);
  const rayon = r => (lane ? r / 100 * zoom : r / film.vue[2]) * L;
  const debuts = [], fins = []; let duree = 0;
  for (const e of v.etapes) { debuts.push(duree); duree += e.duree ?? DUREE; fins.push(duree - .01); }
  const svg = scene({lane, petit: Boolean(lane), zoom: film.zoom, autour: film.autour, vue: film.vue, tombees: film.tombees, calques: film.calques, hauteur: H, pions: [], legende: "L'exemple, étape par étape"}, ctx);
  // Une figurine dépasse du point qu'elle marque : un peu plus de rue au-dessus, sans sortir de l'image de la lane.
  const lieux = [v.depart, ...v.etapes.flatMap(e => [e.va ?? {}, e.saut ?? {}])].flatMap(o => Object.values(o).flatMap(p => p.filter((_, i) => i % 2))), bord = lane ? Y(50) - VUE3D.haut / 2 * L * zoom / PLAN.large : 0;
  const haut = lane ? Math.ceil(Math.min(90, Math.max(0, -bord), Math.max(0, 80 - Y(Math.min(...lieux))))) : 0;
  if (lane) svg.setAttribute("viewBox", `0 ${-haut} ${L} ${H + haut}`);
  const defs = trait("defs", {}), sol = trait("g", {}), tirs = trait("g", {}), gens = trait("g", {}), mots = trait("g", {}), id = `d${++numeroSvg}`, calme = matchMedia("(prefers-reduced-motion:reduce)").matches;
  svg.append(defs, sol, gens, tirs, mots);
  const pions = Object.entries(film.acteurs).map(([nom, [genre, heros]], n) => {
    const g = trait("g", {}), p = {nom, genre, g, camp: genre === "sbires" ? "allie" : genre === "sbires_e" ? "ennemi" : genre === "cible" ? heros ?? "ennemi" : genre};
    if (genre === "cible") {  // une structure de la carte : seulement sa barre de vie, à la couleur de son camp
      const y = lane ? 13 : -26;  // un Guardian debout : la barre va à ses pieds
      p.vie = trait("rect", {x: -19, y: y + 1, width: 38, height: 5, fill: COULEURS[p.camp]}); g.append(trait("rect", {x: -20, y, width: 40, height: 7, rx: 2, fill: "#10171a", stroke: "#f0eadc", "stroke-width": 1}), p.vie);
    } else if (genre === "image") g.append(vignetteSvg(ctx.icones?.[heros] ?? imageDuJeu(heros), 0, 0, 28));
    else if (genre.startsWith("sbires")) {
      p.sbires = [[-9, 5], [9, 5], [0, -8]].map(([x, y]) => trait("g", {}, trait("circle", {cx: x, cy: y, r: 7.5, fill: "#10171a", stroke: COULEURS[p.camp], "stroke-width": 2}), vignetteSvg(imageDuJeu("sbire"), x, y, 12))); g.append(...p.sbires);
    } else {
      p.heros = heros ?? ctx.heros; Object.assign(p, jeton(p.camp, p.heros, lane ? FIGURINE.badge : 14, ctx, defs, `${id}-${n}`), {g, badge: null});
      const badge = p.barre.parentNode; p.badge = badge;
      if (lane) { p.corps = figurine(p.camp, "repos", 0, 1, 0, 0, p.heros); p.image = p.corps.querySelector("svg"); p.dessus = (window.FIGURINES_HEROS?.[p.heros] ?? FIGURINE).tete + 9; g.append(p.corps); }
      g.append(badge); if (genre === "toi") g.append(texteSvg("TOI", 0, lane ? 17 : 28, {class: "t toi"}));
    }
    gens.append(g); return p;
  });
  const lignes = v.etapes.map((e, i) => { const b = bouton("", () => { aller(debuts[i]); lancer(fins[i]); }, el("b", "", String(i + 1)), el("span", "", e.dit)); return b; });
  const curseur = el("input", "curseur"), jouer = bouton("lire", () => marche ? arreter() : lancer(), "▶"), grand = bouton("grand", () => { lancer(); jouer.focus({preventScroll: true}); }, "▶");
  Object.assign(curseur, {type: "range", min: 0, max: duree, step: .1, value: 0}); curseur.setAttribute("aria-label", "Avancer ou reculer dans l'exemple"); grand.setAttribute("aria-label", "Jouer l'exemple"); 
  const cadre = el("div", "ecran", svg, grand); let t = 0, marche = 0, etape = -1;
  function poserLeSol(e) {
    sol.replaceChildren(...(e.zones ?? []).map(([ton, x, y, r]) => trait("circle", {cx: X(x), cy: Y(y), r: rayon(r), fill: COULEURS[ton], "fill-opacity": .24, stroke: COULEURS[ton], "stroke-width": 2, "stroke-dasharray": "5 4"})),
      ...(e.barres ?? []).map(([x1, y1, x2, y2]) => trait("line", {x1: X(x1), y1: Y(y1), x2: X(x2), y2: Y(y2), stroke: "#6fd6f2", "stroke-width": 8, "stroke-linecap": "round"})));
    mots.replaceChildren(...(e.textes ?? []).map(([x, y, mot, ton]) => texteSvg(mot, X(x), Y(y), {fill: COULEURS[ton] ?? null})));
    tirs.replaceChildren(...(e.tirs ?? []).map(([de]) => trait("line", {stroke: COULEURS[pions.find(p => p.nom === de).camp], "stroke-width": 3.5, "stroke-linecap": "round", "stroke-dasharray": "5 11"})));
  }
  function dessiner() {
    const i = Math.max(0, debuts.findLastIndex(d => d <= t)), e = v.etapes[i], k = Math.min(1, (t - debuts[i]) / (e.duree ?? DUREE)), etat = ouEnEst(v, film.acteurs, i, k);
    if (i !== etape) { etape = i; poserLeSol(e); lignes.forEach((l, n) => { l.classList.toggle("passe", n < i); n === i ? l.setAttribute("aria-current", "step") : l.removeAttribute("aria-current"); }); curseur.setAttribute("aria-valuetext", `Étape ${i + 1} sur ${lignes.length}`); }
    const debout = nom => etat[nom] && etat[nom].vie > 0, ecart = (a, b) => [X(etat[b].x) - X(etat[a].x), Y(etat[b].y) - Y(etat[a].y)];
    const tire = (e.tirs ?? []).map(([de, vers, a = 0, b = 1]) => debout(de) && debout(vers) && k >= a && k < b);
    for (const [n, l] of [...tirs.children].entries()) {
      l.style.display = tire[n] ? "" : "none"; if (!tire[n]) continue;
      const [de, vers] = e.tirs[n], [dx, dy] = ecart(de, vers), d = Math.hypot(dx, dy) || 1, hauteur = nom => lane && /^(toi|allie|ennemi)$/.test(film.acteurs[nom][0]) ? 14 : 0, x = X(etat[de].x), y = Y(etat[de].y), m = Math.min(13, d / 3);
      for (const [a, w] of Object.entries({x1: x + dx / d * m, y1: y - hauteur(de) + dy / d * m, x2: x + dx * (1 - m / d), y2: y + dy * (1 - m / d) - hauteur(vers), "stroke-dashoffset": -t * 70 % 16})) l.setAttribute(a, w.toFixed(1));
    }
    for (const p of pions) {
      const q = etat[p.nom]; p.g.style.display = q && (q.vie > 0 || p.heros) ? "" : "none"; if (!q) continue;
      const x = X(q.x), y = Y(q.y), mort = q.vie <= 0; p.y = y; p.g.setAttribute("transform", `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
      if (p.genre === "image") continue;
      if (p.sbires) { p.sbires.forEach((s, n) => { s.style.display = n < Math.ceil(q.vie / 100 * 3) ? "" : "none"; }); continue; }
      p.vie.setAttribute("width", (p.genre === "cible" ? 38 : 24) * Math.max(0, q.vie) / 100); if (!p.heros) continue;
      p.croix.style.display = mort ? "" : "none"; p.barre.style.display = mort ? "none" : "";
      if (!lane) continue;
      const cible = e.tirs?.find(([de], n) => de === p.nom && tire[n])?.[1], face = pions.filter(o => o.heros && (o.camp === "ennemi") !== (p.camp === "ennemi") && debout(o.nom)).sort((a, b) => Math.hypot(...ecart(p.nom, a.nom)) - Math.hypot(...ecart(p.nom, b.nom)))[0];
      const vers = cible ? ecart(p.nom, cible) : q.bouge ?? (face ? ecart(p.nom, face.nom) : [0, p.camp === "ennemi" ? 1 : -1]), pose = mort ? "mort" : e.gestes?.[p.nom] && k < .6 ? e.gestes[p.nom] : cible ? "tir" : q.bouge ? "course" : "repos";
      p.image.setAttribute("viewBox", caseDe(pose, ...vers)); p.badge.setAttribute("transform", `translate(0 ${mort ? -27 : -p.dessus})`);
      p.image.setAttribute("transform", pose === "course" && !calme ? `translate(0 ${(-3 * Math.abs(Math.sin(t * 9))).toFixed(1)})` : "translate(0 0)");
    }
    const ordre = pions.filter(p => etat[p.nom]).sort((a, b) => a.y - b.y);  // celui de devant cache celui de derrière
    if (lane && ordre.some((p, n) => n && ordre[n - 1].g.compareDocumentPosition(p.g) & 2)) gens.append(...ordre.map(p => p.g));
  }
  function aller(s) { t = Math.min(duree, Math.max(0, s)); curseur.value = t; grand.hidden = true; dessiner(); }
  function arreter() { cancelAnimationFrame(marche); marche = 0; jouer.textContent = "▶"; jouer.setAttribute("aria-label", "Jouer l'exemple"); }
  function lancer(fin = duree) {
    cancelAnimationFrame(marche); if (t >= duree) aller(0);
    grand.hidden = true; jouer.textContent = "❚❚"; jouer.setAttribute("aria-label", "Mettre en pause");
    let avant = performance.now();
    const pas = n => { if (!cadre.isConnected || !cadre.offsetParent) return arreter(); aller(Math.min(fin, t + Math.min(.1, Math.max(0, n - avant) / 1000))); avant = n; if (t >= fin) return arreter(); marche = requestAnimationFrame(pas); };
    marche = requestAnimationFrame(pas);
  }
  curseur.addEventListener("input", () => { arreter(); aller(Number(curseur.value)); });
  arreter(); dessiner();
  const reperes = debuts.slice(1).map(d => { const i = el("i", "pas"); i.style.left = `calc(11px + (100% - 22px) * ${d / duree})`; return i; });
  return [arreter, el("div", "", cadre, el("div", "commandes", jouer, el("span", "glisse", curseur, ...reperes))), el("ol", "au-fil", ...lignes.map(l => el("li", "", l)))];
}

const TONS = {mal: ["À éviter", "✗"], bien: ["À faire", "✓"]};
function legende(s) {
  const [mot, signe] = TONS[s.ton] ?? ["", ""];
  return el("figcaption", "", mot ? el("b", s.ton, `${signe} ${mot}`) : null, s.legende ? el("span", "", s.legende) : null);
}
// Un objet, un héros, ou une photo du jeu. « mort Haze » : son portrait éteint.
function icone(nom, ctx, taille = 44, large = false) {
  if (typeof nom === "object") return el("span", "case photo", scene({hauteur: 240, ...nom}, ctx));  // une petite scène en guise d'image
  if (Object.hasOwn(PHOTOS, nom)) {
    const l = 150, h = large ? 100 : 150;
    return el("span", large ? "case photo" : "case photo carree", trait("svg", {viewBox: `0 0 ${l} ${h}`, "aria-hidden": "true"}, photo(nom, l, h, !large)));
  }
  const signe = nom.startsWith("signe ") && SIGNES[nom.slice(6)];
  if (signe) return el("span", "case", trait("svg", {viewBox: "0 0 24 24", width: taille * .8, height: taille * .8, "aria-hidden": "true"}, trait("path", {d: signe[1], fill: signe[0]})));
  const mort = nom.startsWith("mort ");
  if (mort) nom = nom.slice(5);
  if (nom.endsWith("camp")) nom = "monstre";  // l'icône de la minimap serait minuscule
  const visage = ctx.portraits?.[nom], adresse = ctx.icones?.[nom] ?? imageDuJeu(nom) ?? visage;
  const i = image(adresse, nom === "coffre" ? 1.6 * taille : taille, "icone");  // le jeu l'entoure de beaucoup de vide
  return el("span", `case${visage ? " visage" : ""}${mort ? " eteint" : ""}`, i ?? "");
}

// Les deux scènes d'un conseil gardent le même décor ; d'un conseil à l'autre, il change.
const varier = (s, ctx, dessiner) => dessiner({...ctx, variante: ctx.variante ?? [...(s.scenes[0].legende ?? "")].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 997, 7)});
const GENRES = {
  // Une ou deux scènes côte à côte.
  scenes: (s, ctx) => el("div", "scenes", ...varier(s, ctx, c => s.scenes.map(x => el("figure", x.ton ?? "", scene(x, c), legende(x))))),
  // Un enchaînement : combo, liste à cocher, étapes.
  suite: (s, ctx) => el("ol", s.etapes.some(e => e[0].pions || Object.hasOwn(PHOTOS, e[0])) ? "suite imagee" : "suite", ...s.etapes.map(([nom, titre, texte, touche]) =>
    el("li", "", icone(nom, ctx, 64, true), el("b", "", titre), texte ? el("span", "", texte) : null, touche ? el("kbd", "", touche) : null))),
  // Les étapes d'un build.
  paliers: (s, ctx) => el("ol", "paliers", ...s.colonnes.map(([nom, objets, texte]) =>
    el("li", "", el("b", "", nom), ...objets.map(o => el("span", "objet", icone(o, ctx, 44), o)), el("small", "", texte)))),
  // Une ligne du temps, en minutes. « bandes » : les grandes périodes.
  frise: (s, ctx) => {
    const part = m => `${100 * Math.min(1, m / s.fin)}%`;
    const bandes = el("div", "bandes", ...(s.bandes ?? []).map(([de, a, nom]) => {
      const b = el("span", "", nom); b.style.left = part(de); b.style.width = `calc(${part(a - de)} - 3px)`; return b;
    }));
    const ligne = el("div", "ligne", ...s.moments.map(([minute, nom, texte]) => {
      const m = el("div", "moment", icone(nom, ctx, 40), el("b", "", minute >= 60 ? "" : `${Math.floor(minute)}:${String(Math.round(minute % 1 * 60)).padStart(2, "0")}`), el("span", "", texte));
      m.style.left = part(minute); return m;
    }));
    return el("div", "frise", bandes, ligne);
  },
  // Deux camps et leurs barres de vie.
  duel: (s, ctx) => el("div", "scenes", ...s.scenes.map(x => {
    const camp = (liste, nom) => el("div", `camp ${nom}`, ...liste.map(([heros, vie]) => {
      const barre = el("i", ""); barre.style.width = `${vie}%`;
      return el("div", heros === "toi" ? "combattant moi" : "combattant", image(ctx.portraits?.[heros === "toi" ? ctx.heros : heros], 52, ""), el("span", "vie", barre), el("small", "", `${vie} %`));
    }));
    return el("figure", x.ton ?? "", el("div", "duel", camp(x.nous, "nous"), el("b", "contre", x.signe ?? "contre"), camp(x.eux, "eux")), legende(x));
  })),
  // Problème, puis réponse.
  choix: (s, ctx) => el("div", "choix", ...s.lignes.map(([nom, si, reponse, alors]) => el("div", "", icone(nom, ctx, 34), el("span", "", si), el("i", "", "→"), icone(reponse, ctx, 44), el("b", "", alors)))),
  // Des crans pleins ou vides : endurance, recharges.
  jauge: (s, ctx) => el("div", "scenes", ...s.scenes.map(x => el("figure", x.ton ?? "", el("div", x.qui && x.qui !== "toi" ? "crans eux" : "crans", image(ctx.portraits?.[!x.qui || x.qui === "toi" ? ctx.heros : x.qui], 52, "portrait"), ...Array.from({length: x.total}, (_, i) => el("i", i < x.plein ? "plein" : ""))), legende(x)))),
};
// Le même cas dans une vraie partie : l'image seule, sans pion dessus.
function vrai(s) {
  if (!Object.hasOwn(PHOTOS, s.vrai?.photo ?? "")) return null;
  const h = 210, svg = trait("svg", {viewBox: `0 0 ${L} ${h}`, class: "scene", role: "img", "aria-label": s.vrai.legende}, photo(s.vrai.photo, L, h));
  return el("figure", "vrai", svg, el("figcaption", "", el("b", "", "Dans le jeu"), el("span", "", s.vrai.legende)));
}
// Les chaînes dont viennent les photos, avec un lien vers la vidéo.
function credits(s) {
  const noms = [s.vrai?.photo, ...(s.scenes ?? []).map(x => x.photo), ...(s.etapes ?? []).map(e => e[0].photo ?? e[0]), ...(s.lignes ?? []).flatMap(e => [e[0], e[2]]), ...(s.moments ?? []).map(e => e[1])];
  const vues = [...new Map(noms.filter(n => n && Object.hasOwn(PHOTOS, n) && PHOTOS[n][1]).map(n => [PHOTOS[n][0], PHOTOS[n][5]]))];
  return vues.length ? el("p", "credits", vues.length > 1 ? "Images du jeu : " : "Image du jeu : ", ...vues.flatMap(([video, chaine], i) => {
    const a = el("a", "", vues.filter(v => v[1] === chaine).length > 1 ? `${chaine} (${1 + vues.slice(0, i).filter(v => v[1] === chaine).length})` : chaine); a.href = `https://www.youtube.com/watch?v=${video}`; a.target = "_blank"; a.rel = "noopener";
    return [i ? ", " : "", a];
  })) : null;
}
function schema(s, ctx) {
  try { return Object.hasOwn(GENRES, s?.type) ? el("div", "schema", s.film ? derouler(s.film, ctx) : null, GENRES[s.type](s, ctx), s.type !== "scenes" && s.type !== "duel" && s.type !== "jauge" && s.scenes ? GENRES.scenes(s, ctx) : null, vrai(s), credits(s)) : null; }
  catch (e) { console.warn("schéma illisible", e); return null; }  // le texte du conseil suffit
}
// Une petite image pour reconnaître un conseil replié : sa bonne scène, ou ses premières icônes.
let leger = false;  // dans une vignette, des images deux fois plus petites suffisent
function apercu(s, ctx) {
  leger = true;
  try {
    if (s?.type === "scenes") return el("span", "apercu", ...varier(s, ctx, c => [scene(s.scenes.find(x => x.ton === "bien") ?? s.scenes[0], c)]));
    const noms = {suite: () => s.etapes.map(e => e[0]), frise: () => s.moments.map(e => e[1]), choix: () => s.lignes.map(e => e[2]), paliers: () => s.colonnes.flatMap(e => e[1]),
      duel: () => { const x = s.scenes.find(x => x.ton === "bien") ?? s.scenes[0]; return [...x.nous, ...x.eux].map(e => e[0] === "toi" ? ctx.heros : e[0]); }}[s?.type]?.();
    const petite = noms?.findLast(n => typeof n === "object" && n && (n.pions?.length || n.fleches || n.zones?.length));  // une étape dessinée : elle remplit la vignette
    if (petite) return el("span", "apercu", scene(petite, ctx));
    return noms ? el("span", "apercu", ...noms.slice(0, 4).map(n => icone(n, ctx, noms.length > 3 ? 30 : 36))) : s?.type === "jauge" ? el("span", "apercu", GENRES.jauge({scenes: [{...s.scenes[0], legende: "", ton: null}]}, ctx)) : null;
  } catch { return null; } finally { leger = false; }
}
