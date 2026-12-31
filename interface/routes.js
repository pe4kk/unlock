// Les box routes et les healing bats, lane par lane : la page « Box routes » de l'onglet Lane.
// Les vidéos sont lues chez YouTube, jamais copiées. Les cartes sont dessinées par schemas.js.

// Équipe-lane : [titre, vidéo, seconde, auteur, format]. « debout » : une vidéo faite pour le téléphone.
const ROUTES_FILMEES = {
  "hk-jaune": [["Route 1", "A3IJJFAgEag", 0, "BoxRun", "debout"], ["Route 2", "wGKkB_Bi5yc", 0, "BoxRun", "debout"]],
  "hk-bleue": [["Route courte puis route longue", "ls2P06a74HU", 9, "Leif"]],
  "hk-verte": [["Route 1", "iC5xvFujIlA", 0, "BoxRun", "debout"], ["Route 2", "TKztfBXs43A", 0, "BoxRun", "debout"]],
  "ar-jaune": [["Route courte puis route longue", "ls2P06a74HU", 377, "Leif"]],
  "ar-bleue": [["Route facile", "dwF8SA4lJTo", 0, "BoxRun", "debout"], ["Route 1", "dalBTKYBLgg", 0, "BoxRun", "debout"]],
  "ar-verte": [["Route 1", "ik3UcaPFQY0", 0, "BoxRun", "debout"], ["Route 2", "uCza3CchV3M", 0, "BoxRun", "debout"]],
};
// Les passages qui reviennent dans au moins 5 parties sur 12 (Eternus, décembre 2026). Places de 0 à 1 sur la carte.
// caisses : [x, y, combien, dont grosses]. chemin : un passage réduit à quelques droites, sans joueur ni partie. vers : le plus tôt, le milieu, le plus tard, en secondes. vu : [fois, parties].
const TRAJETS = [
  {ou: "hk-jaune", souls: 238, duree: 13, vers: [180, 240, 834], vu: [9, 6], niveau: "rue", caisses: [[0.0528, 0.4725, 1, 1], [0.064, 0.526, 1, 1], [0.0878, 0.5402, 2, 0], [0.0871, 0.5618, 1, 0], [0.0952, 0.6042, 1, 1]], chemin: [0.082, 0.472, 0.057, 0.472, 0.064, 0.521, 0.092, 0.544, 0.105, 0.54, 0.104, 0.491, 0.107, 0.547, 0.091, 0.563, 0.104, 0.58, 0.096, 0.6]},
  {ou: "hk-bleue", souls: 290, duree: 15, vers: [228, 432, 828], vu: [18, 8], niveau: 11, caisses: [[0.4698, 0.6826, 1, 1], [0.4429, 0.6308, 2, 0], [0.5141, 0.6935, 2, 0], [0.5171, 0.6674, 2, 0], [0.4947, 0.6638, 1, 0]], chemin: [0.44, 0.717, 0.466, 0.683, 0.479, 0.641, 0.443, 0.636, 0.469, 0.693, 0.517, 0.688, 0.516, 0.672, 0.496, 0.656], video: ["Leif", 9, "long"]},
  {ou: "hk-verte", souls: 199, duree: 6, vers: [204, 456, 876], vu: [12, 9], niveau: "rue", caisses: [[0.7693, 0.587, 2, 1], [0.7354, 0.5811, 2, 0], [0.785, 0.5547, 1, 0]], chemin: [0.796, 0.584, 0.737, 0.582, 0.785, 0.56], video: ["Leif", 140, ""]},
  {ou: "hk-verte", souls: 272, duree: 12, vers: [234, 564, 888], vu: [8, 5], niveau: "rue", caisses: [[0.8451, 0.683, 1, 0], [0.7589, 0.7775, 1, 1], [0.7351, 0.7716, 1, 0], [0.6581, 0.7262, 1, 1], [0.6879, 0.715, 1, 1]], chemin: [0.824, 0.644, 0.843, 0.68, 0.803, 0.668, 0.767, 0.681, 0.759, 0.774, 0.732, 0.769, 0.711, 0.739, 0.662, 0.728, 0.684, 0.72], video: ["Leif", 99, "long"]},
  {ou: "ar-jaune", souls: 168, duree: 8, vers: [180, 240, 390], vu: [9, 8], niveau: "rue", caisses: [[0.2345, 0.4118, 1, 1], [0.2656, 0.4122, 2, 0], [0.266, 0.4342, 1, 0], [0.2053, 0.4428, 1, 0]], chemin: [0.209, 0.415, 0.263, 0.412, 0.264, 0.431, 0.22, 0.446, 0.205, 0.44], video: ["Leif", 377, ""]},
  {ou: "ar-jaune", souls: 242, duree: 14, vers: [192, 396, 864], vu: [8, 6], niveau: "rue", caisses: [[0.2055, 0.4042, 2, 0], [0.2664, 0.3903, 1, 1], [0.2768, 0.4051, 2, 0]], chemin: [0.17, 0.395, 0.178, 0.384, 0.208, 0.401, 0.26, 0.392, 0.288, 0.401], video: ["Leif", 397, ""]},
  {ou: "ar-jaune", souls: 250, duree: 11, vers: [204, 474, 852], vu: [8, 6], niveau: "rue", caisses: [[0.1541, 0.3889, 1, 0], [0.1496, 0.3192, 1, 1], [0.1194, 0.343, 1, 0], [0.1462, 0.2976, 3, 0]], chemin: [0.154, 0.409, 0.155, 0.392, 0.18, 0.369, 0.17, 0.341, 0.149, 0.322, 0.116, 0.342, 0.146, 0.286], video: ["Leif", 353, "long"]},
  {ou: "ar-bleue", souls: 219, duree: 8, vers: [180, 408, 852], vu: [21, 11], niveau: 11, caisses: [[0.4754, 0.3728, 3, 1], [0.4751, 0.3936, 1, 0], [0.5293, 0.3198, 1, 1]], chemin: [0.494, 0.433, 0.474, 0.351, 0.478, 0.393, 0.496, 0.393, 0.535, 0.315], video: ["Leif", 234, ""]},
  {ou: "ar-bleue", souls: 180, duree: 8, vers: [186, 462, 798], vu: [5, 5], niveau: "rue", caisses: [[0.4382, 0.3698, 1, 0], [0.4565, 0.3344, 1, 0], [0.4727, 0.3118, 1, 0], [0.4853, 0.3291, 1, 0], [0.5065, 0.3358, 1, 0]], chemin: [0.443, 0.41, 0.437, 0.36, 0.458, 0.325, 0.475, 0.315, 0.508, 0.338], video: ["Leif", 245, "long"]},
  {ou: "ar-verte", souls: 212, duree: 12, vers: [180, 222, 654], vu: [6, 6], niveau: "rue", caisses: [[0.9237, 0.5223, 1, 1], [0.9077, 0.4606, 2, 0], [0.9271, 0.4762, 1, 1]], chemin: [0.885, 0.506, 0.921, 0.519, 0.919, 0.506, 0.881, 0.448, 0.88, 0.424, 0.865, 0.426, 0.875, 0.451, 0.904, 0.459, 0.918, 0.475]},
  {ou: "ar-verte", souls: 214, duree: 15, vers: [318, 516, 606], vu: [6, 5], niveau: 29, caisses: [[0.7688, 0.389, 2, 0], [0.7396, 0.4252, 1, 1], [0.793, 0.3506, 1, 1]], chemin: [0.787, 0.395, 0.767, 0.388, 0.771, 0.396, 0.751, 0.402, 0.74, 0.425, 0.761, 0.41, 0.784, 0.42, 0.796, 0.415, 0.795, 0.35], video: ["Leif", 484, "presque"]},
  {ou: "tous-tunnel", souls: 469, duree: 16, vers: [318, 624, 876], vu: [17, 12], niveau: "descend", caisses: [[0.383, 0.4648, 1, 1], [0.3579, 0.4085, 2, 1], [0.3802, 0.4085, 1, 1], [0.3888, 0.3531, 2, 1], [0.369, 0.3531, 2, 1], [0.3445, 0.3531, 1, 0], [0.3384, 0.3839, 1, 0]], chemin: [0.402, 0.472, 0.397, 0.462, 0.385, 0.464, 0.408, 0.436, 0.374, 0.402, 0.361, 0.406, 0.378, 0.409, 0.402, 0.39, 0.388, 0.354, 0.347, 0.356, 0.34, 0.39]},
  {ou: "tous-tunnel", souls: 598, duree: 10, vers: [636, 708, 882], vu: [13, 11], niveau: "sous", caisses: [[0.4725, 0.5164, 2, 1], [0.4723, 0.4857, 1, 1], [0.4874, 0.4679, 1, 1], [0.5275, 0.4836, 2, 1], [0.5275, 0.5143, 1, 1], [0.5126, 0.5326, 1, 1]], chemin: [0.474, 0.538, 0.475, 0.487, 0.487, 0.471, 0.525, 0.485, 0.525, 0.513, 0.507, 0.528], video: ["LordNM", 574, ""]},
];
// [équipe-lane, x, y, mètres au-dessus de la rue, prises suivies, dont par la zipline, secondes sur la zipline (de, à), seconde chez LordNM, parties, double]
const BATS = [
  ["hk-jaune", 0.2098, 0.6652, 32, 12, 10, 3, 5, 0, 7, 0],
  ["hk-jaune", 0.1012, 0.6458, 16, 8, 7, 3, 4, 699, 6, 0],
  ["hk-jaune", 0.2188, 0.6711, 24, 7, 3, 0, 0, 0, 5, 0],
  ["hk-jaune", 0.2381, 0.6436, 15, 13, 3, 0, 0, 0, 4, 0],
  ["hk-bleue", 0.5833, 0.5536, 22, 14, 1, 0, 0, 0, 6, 0],
  ["hk-verte", 0.8694, 0.6376, 15, 10, 8, 2, 3, 240, 8, 0],
  ["hk-verte", 0.8385, 0.7321, 20, 3, 1, 0, 0, 0, 3, 0],
  ["ar-jaune", 0.1272, 0.381, 12, 19, 14, 2, 5, 807, 9, 0],
  ["ar-jaune", 0.1305, 0.314, 25, 14, 6, 0, 0, 820, 6, 1],
  ["ar-bleue", 0.4226, 0.4405, 18, 13, 0, 0, 0, 0, 6, 0],
  ["ar-verte", 0.8958, 0.3587, 16, 17, 17, 2, 3, 0, 11, 0],
  ["ar-verte", 0.8542, 0.3065, 21, 9, 9, 2, 6, 219, 6, 0],
  ["ar-verte", 0.7756, 0.3095, 18, 6, 6, 5, 7, 0, 3, 0],
  ["ar-verte", 0.744, 0.317, 26, 14, 1, 0, 0, 0, 3, 0],
];

const EQUIPES = {hk: "Hidden King", ar: "Archmother"}, COTES = {jaune: "Jaune", bleue: "Bleue", verte: "Verte"};
let maRoute = null;  // [équipe, lane] : gardé tant que la page est ouverte
const cadre = (points, marge, mini = .11) => {  // [centre x, centre y, largeur] : tout y tient, avec un peu de rue autour
  const x = points.map(p => p[0]), y = points.map(p => p[1]), [a, b, c, d] = [Math.min(...x), Math.max(...x), Math.min(...y), Math.max(...y)];
  return [(a + b) / 2, (c + d) / 2, Math.max(mini, b - a + marge, d - c + marge)];
};
const enPaires = l => l.flatMap((v, i) => i % 2 ? [] : [[v, l[i + 1]]]);
const carteDeRoute = (s, camp) => el("div", "carte-route", scene({hauteur: 360, calques: ["structures", "caisses"], pions: [], ...s}, {...contexte(monHeros()), equipe: camp === "ar" ? 1 : 0, sol: 0}));
function hauteurDeRoute(n) {
  if (n === "sous") return "Sous terre.";
  if (n === "descend") return "Commence dehors, puis descend sous terre.";
  return n === "rue" ? "Au niveau de la rue ou juste au-dessus." : `En hauteur : jusqu'à ${n} m au-dessus de la rue.`;
}
function uneRoute(t, titre, camp) {
  const [de, milieu, a] = t.vers.map(horloge), grosses = t.caisses.reduce((n, c) => n + c[3], 0);
  const carte = carteDeRoute({legende: `${titre} sur la carte`, vue: cadre([...t.caisses, ...enPaires(t.chemin)], .045), fleches: [["toi", ...t.chemin]], numeros: t.caisses.map(([x, y], i) => [x, y, i + 1])}, camp);
  return el("section", "tuile", el("h3", "", titre), carte,
    el("dl", "chiffres-route", ...[["Souls", nombre(t.souls)], ["Durée", `${t.duree} s`], ["Souvent vers", milieu]].map(([nom, v]) => el("div", "", el("dt", "", nom), el("dd", "", v)))),
    el("p", "", hauteurDeRoute(t.niveau), " ", grosses ? `Grosses caisses : ${grosses}.` : ""),
    el("p", "note", `Vu ${t.vu[0]} fois dans ${t.vu[1]} parties sur 12, entre ${de} et ${a}.`),
    t.video ? el("p", "", lien({video: t.video[0] === "Leif" ? "ls2P06a74HU" : "y3iQ9s8FkKY", seconde: t.video[1]}, "", `Voir ces caisses à ${horloge(t.video[1])} (${t.video[0]})`)) : null);
}
function unBat([, , , haut, prises, zip, de, a, video, parties, double], i) {
  const part = zip / prises;
  const comment = de && part >= .6 ? `Monte sur la zipline, lâche-la, puis saute vers le bat. Les joueurs le prennent ${de} à ${a} secondes après être montés dessus.`
    : part >= .3 ? "En sautant depuis la rue, ou en venant de la zipline." : "Depuis la rue, en enchaînant les sauts.";
  return el("li", "", el("h3", "", double ? `Bat ${i} : deux côte à côte` : `Bat ${i}`), el("p", "", comment, " ", `Il est à ${haut} m au-dessus de la rue.`),
    el("p", "note", `Par la zipline : ${zip} sur ${prises} prises. Pris avant 10 min dans ${parties} parties sur 12.`),
    video ? el("p", "", lien({video: "y3iQ9s8FkKY", seconde: video}, "", `Voir ce bat à ${horloge(video)} (LordNM)`)) : null);
}
function pageRoutes(o) {
  maRoute ??= [etat.parties?.[0]?.sud === false ? "ar" : "hk", "jaune"];
  const contenu = el("div", "");
  const dessiner = () => {
    const [camp, lane] = maRoute, cle = `${camp}-${lane}`, bats = BATS.filter(b => b[0] === cle), routes = TRAJETS.filter(t => t.ou === cle);
    const choix = (nom, i, valeurs) => {
      const g = el("div", "ranger", ...Object.entries(valeurs).map(([v, titre]) => { const b = bouton("", () => { maRoute[i] = v; dessiner(); contenu.querySelectorAll(".choix-route .ranger")[i].querySelector("[aria-pressed=true]").focus({preventScroll: true}); }, titre); b.setAttribute("aria-pressed", maRoute[i] === v); return b; }));
      g.setAttribute("role", "group"); g.setAttribute("aria-label", nom); return g;
    };
    contenu.replaceChildren(el("div", "choix-route", choix("Ton équipe", 0, EQUIPES), choix("Ta lane", 1, COTES)),
      el("h2", "", "La route en vidéo"),
      el("div", "films-route", ...ROUTES_FILMEES[cle].map(([titre, video, seconde, auteur, format]) => {
        const v = lecteur({titre: auteur, video, seconde}, titre, format ? image(`https://i.ytimg.com/vi/${video}/oar2.jpg`, null, "", "") : null, format); return v; })),
      ROUTES_FILMEES[cle][0][4] ? el("p", "note", "Filmé sur la vraie carte avec BoxRun, un mod gratuit pour s'entraîner : il ajoute les numéros et le mot BREAK sur les caisses. ", Object.assign(el("a", "", "Le site de BoxRun"), {href: "https://boxrun.gg/", target: "_blank", rel: "noopener"})) : null,
      el("h2", "", "Ce que jouent les Eternus"),
      el("p", "", "Les passages qui reviennent le plus dans leurs parties. Ce ne sont pas toujours les mêmes caisses que dans la vidéo. Ta base est en bas."),
      el("div", "tuiles", ...routes.map((t, i) => uneRoute(t, routes.length > 1 ? `Passage ${i + 1}` : "Le passage", camp))),
      el("h2", "", "Les healing bats de ta lane"),
      el("p", "", "Un bat rend 14 % de ta vie max et revient en 2 minutes. Prends-le avant le combat, sur ta route."),
      el("section", "tuile bats-route", carteDeRoute({legende: "Les healing bats sur la carte", vue: cadre(bats.map(b => [b[1], b[2]]), .1, .26), calques: ["structures"], numeros: bats.map((b, i) => [b[1], b[2], i + 1])}, camp), el("ol", "", ...bats.map((b, i) => unBat(b, i + 1)))));
  };
  dessiner();
  const [tunnel, mid] = TRAJETS.filter(t => t.ou === "tous-tunnel");
  return [bandeau({...o, titre: "Box routes", sous: "Casser des caisses entre deux waves, et prendre les healing bats en chemin."}), versRoutes("lane-routes"), contenu,
    el("h2", "", "Quand y aller"), el("div", "liens-route", ...["Entre deux waves : 15 à 20 secondes de caisses", "Tour de caisses court ou long", "Les caisses de 3 à 6 minutes"].filter(titre => trouver({onglet: "lane", titre})).map(titre => versConseil("lane", titre))),
    rubrique("routes-sous-terre", "Plus tard, sous terre", 0, el("p", "", "Pour les deux équipes. Sur ces deux cartes, Hidden King est en bas."), el("div", "tuiles", uneRoute(tunnel, "Le tunnel à gauche du mid", "hk"), uneRoute(mid, "Sous le mid, à partir de 10 min", "hk"))),
    rubrique("routes-limites", "D'où viennent ces chiffres", 0, el("ul", "", el("li", "", "12 parties de décembre 2026 où joue une Violet Eternus, tous héros confondus."), el("li", "", "C'est ce que font de bons joueurs, pas la preuve que ces passages font gagner."), el("li", "", "Les souls sont une moyenne : une caisse rapporte plus quand la partie avance."),
      el("li", "", "Dans 215 prises de bat sur 248, le joueur n'avait échangé aucun dégât pendant les 5 secondes d'avant.")))];
}
function versRoutes(ici) {
  const b = (nom, titre) => { const x = bouton("", () => { retour = null; aller(nom); enHaut(0); }, titre); if (nom === ici) x.setAttribute("aria-current", "page"); return x; };
  const n = el("nav", "deux-pages", b("lane", "Conseils"), b("lane-routes", "Box routes"), b("lane-adversaires", "Adversaires"));
  n.setAttribute("aria-label", "Lane");
  return n;
}
