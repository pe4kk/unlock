// La langue de la page. Tout est écrit en français dans le code ; en anglais, chaque texte est remplacé juste avant d'être affiché,
// d'après interface/anglais/*.json : {"texte français": "texte anglais"}. Une partie qui change s'écrit {} en français, {1}, {2}… en anglais.
// langue.py fait la même chose pour la pop-up : un changement ici se fait aussi là-bas (test_traduction.py les compare).
// Ce script est lu avant la page. Un texte sans traduction reste en français : python3 traduction.py dit lesquels.
const LANGUES = {fr: "Français", en: "English"};
const LANGUE = (() => {
  let choisie = null;
  try { choisie = localStorage.getItem("unlock-langue"); } catch { /* rien de gardé */ }
  if (choisie in LANGUES) return choisie;
  return /^fr/i.test(globalThis.navigator?.language ?? "fr") ? "fr" : "en";  // jamais choisie : celle du navigateur
})();
const LOCALE = LANGUE === "fr" ? "fr-FR" : "en-GB";
const TRADUIRE = {exacts: new Map(), motifs: [], faits: new Map(), sorties: new Set(), mots: new Set()};

// ---------------------------------------------------------------- traduire un texte

const propre = s => s.replace(/[\u00a0\u202f]/g, " ").replace(/’/g, "'");
const FRANCAIS = /[àâçéèêëîïôûùœ]|(^|[^\p{L}])(le|la|les|un|une|des|du|de|et|ou|au|aux|en|dans|sur|sous|avec|sans|pour|par|pas|plus|moins|ne|ni|que|qui|dont|ton|ta|tes|toi|tu|il|ils|elle|elles|on|nous|vous|vos|votre|leur|leurs|son|sa|ses|ce|cet|cette|ces|est|sont|mort|morts|partie|parties|souls par|chez|contre|puis|aucun|aucune|[ldnsjmt]')(?=$|[^\p{L}])/iu;
const nombres = s => s.replace(/(\d) (?=\d{3}(?!\d))/g, "$1,").replace(/(\d),(?=\d{1,2}(?!\d))/g, "$1.").replace(/(\d) %/g, "$1%");
const MINUSCULES = /(?<![\p{L}\d])\p{Ll}+/gu;
const PHRASES = /(?<=[.!?…]) (?=[A-ZÀ-Ý0-9«✗])/;
const NOMS_PROPRES = /^(I |I'|Guardian|Walker|Patron|Shrine|Mid Boss|Steam|Deadlock|Windows|Unlock|Violet|Paradox|Haze|Flow State|Still Life|Living Ink|Eternus|Sentinel|YouTube|[A-Z]{2})/;
const avecCasse = (modele, s) => /^\p{Lu}/u.test(modele) ? s.replace(/^\p{Ll}/u, c => c.toUpperCase()) : /^\p{Ll}/u.test(modele) && !NOMS_PROPRES.test(s) ? s.replace(/^\p{Lu}/u, c => c.toLowerCase()) : s;

function ajouterTraductions(dico) {
  for (const [fr, en] of Object.entries(dico)) {
    for (const m of en.match(MINUSCULES) ?? []) TRADUIRE.mots.add(m);
    const cle = propre(fr).trim(), morceaux = cle.split("{}");
    if (morceaux.length === 1) { TRADUIRE.exacts.set(cle, en); const autre = cle.replace(/^\p{L}/u, c => c === c.toLowerCase() ? c.toUpperCase() : c.toLowerCase()); if (!TRADUIRE.exacts.has(autre)) TRADUIRE.exacts.set(autre, avecCasse(autre, en)); continue; }
    const fixe = morceaux.join("").length, long = morceaux.reduce((a, b) => b.length > a.length ? b : a).slice(1);  // sans la première lettre : sa casse peut changer
    const sur = x => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), debut = morceaux[0].replace(/^\p{L}/u, "");
    const premiere = morceaux[0][debut.length === morceaux[0].length ? 1e9 : 0];
    TRADUIRE.motifs.push({en, fixe, long, forme: new RegExp(`^${premiere ? `[${premiere.toLowerCase()}${premiere.toUpperCase()}]` : ""}${[debut, ...morceaux.slice(1)].map(sur).join("(.*?)")}$`, "su")});
  }
  TRADUIRE.motifs.sort((a, b) => b.fixe - a.fixe);
  TRADUIRE.faits.clear();
}

// Renvoie [le texte, vrai si tout a été compris].
function essayerDeTraduire(s, fond = 0) {
  if (!/\p{L}/u.test(s)) return [nombres(s), true];
  const deja = TRADUIRE.faits.get(s);
  if (deja) return deja;
  const garder = r => { if (r[1] || !fond) TRADUIRE.faits.set(s, r); return r; };
  if (TRADUIRE.exacts.has(s)) return garder([TRADUIRE.exacts.get(s), true]);
  let mieux = null;
  const phrases = fond < 6 ? s.split(PHRASES) : [], une = phrases.length > 1 ? phrases.map(p => traduireLeMorceau(p, fond + 1)) : [];
  if (une.length && une.every(x => x[1])) return garder([une.map(x => x[0]).join(" "), true]);  // phrase par phrase d'abord : plus sûr, et bien plus rapide
  if (fond < 6) {
    for (const {en, fixe, long, forme} of TRADUIRE.motifs) {
      if (!s.includes(long)) continue;
      const m = forme.exec(s);
      if (!m) continue;
      let sur = true;
      const parties = m.slice(1).map(x => { const [t, ok] = traduireLeMorceau(x, fond + 1); sur &&= ok; return t; });
      const r = [avecCasse(s, en.replace(/\{(\d)\}/g, (_, n) => parties[n - 1] ?? "")), sur];
      if (sur) return garder(r);
      if (fixe >= 12 || fixe >= 4 && !m.slice(1).some(x => FRANCAIS.test(x))) mieux ??= r;  // trop peu de mots sûrs : mieux vaut tout le français qu'un mélange
    }
    if (une.length && (!mieux || une.filter(x => x[1]).length * 2 >= une.length)) return garder([une.map(x => x[0]).join(" "), false]);
  }
  // Un « s » de pluriel, un nom de héros, ou des mots déjà anglais.
  const compris = /^e?[sx]?$/.test(s) || !FRANCAIS.test(s) && (s.match(MINUSCULES) ?? []).every(m => TRADUIRE.mots.has(m));
  return garder(compris ? [nombres(s), true] : mieux ?? [s, false]);
}
// Un morceau garde ses espaces et sa ponctuation autour.
function traduireLeMorceau(s, fond) {
  const [, avant, coeur, apres] = /^(\s*)(.*?)(\s*)$/s.exec(s);
  if (!coeur) return [s, true];
  let [, tete, dedans, queue] = /^([,.:;(«\-–→←✗✓ ]*)(.*?)([,.:;)»… ]*)$/s.exec(coeur);
  if (queue.includes("»") && !tete.includes("«")) { const i = queue.lastIndexOf("»") + 1; dedans += queue.slice(0, i); queue = queue.slice(i); }  // un titre qui finit par un mot entre guillemets garde les deux
  const autre = dedans && dedans !== coeur;
  let t, ok;
  if (!autre || TRADUIRE.exacts.has(coeur) || !TRADUIRE.exacts.has(dedans)) [t, ok] = essayerDeTraduire(coeur, fond);
  if (!ok) {
    if (autre) { const [u, bien] = essayerDeTraduire(dedans, fond); if (bien) [t, ok] = [tete.replace("« ", "“") + u + queue.replace(" »", "”").replace(" :", ":"), true]; }
  }
  return [avant + t + apres, ok];
}
function traduire(s) {
  if (LANGUE === "fr" || !s || TRADUIRE.sorties.has(s)) return s;
  const [t] = traduireLeMorceau(propre(s), 0), r = t.replace(/\b0 (game|kill|death|win|note|tip|video)\b/g, "0 $1s");
  if (r.length > 12) TRADUIRE.sorties.add(r);
  return r;
}

// ---------------------------------------------------------------- traduire la page

const DICTIONNAIRES = ["conseils", "page", "journal"];
const ATTRIBUTS = ["title", "aria-label", "placeholder", "alt", "data-sens", "aria-valuetext"];
const langueVraiFetch = globalThis.fetch?.bind(globalThis), OU = globalThis.document?.currentScript?.src;
const lireAnglais = async nom => { const u = new URL(`anglais/${nom}.json`, OU); u.search = new URL(OU).search; const r = await langueVraiFetch(u); if (!r.ok) throw new Error(`${nom} : ${r.status}`); ajouterTraductions(await r.json()); };
let languePrete = Promise.resolve();
if (LANGUE !== "fr" && OU) {
  const racine = document.documentElement, textes = new WeakMap(), attributs = new WeakMap();
  racine.lang = LANGUE;
  racine.style.visibility = "hidden";  // ne pas montrer un instant le français
  // Les pseudos Steam restent tels quels.
  const unTexte = n => {
    if (textes.get(n) === n.data || !n.data.trim() || n.parentElement?.closest(".joueur span,.compte b,script,style,[translate=no]")) return;
    const t = traduire(n.data);
    textes.set(n, t);
    if (t !== n.data) n.data = t;
  };
  const unElement = e => {
    for (const a of ATTRIBUTS) {
      const v = e.getAttribute(a);
      if (!v || attributs.get(e)?.[a] === v) continue;
      const t = traduire(v);
      attributs.set(e, {...attributs.get(e), [a]: t});
      if (t !== v) e.setAttribute(a, t);
    }
  };
  const toutDedans = n => {
    if (n.nodeType === 3) return unTexte(n);
    if (n.nodeType !== 1) return;
    unElement(n);
    for (const m = document.createTreeWalker(n, 5); m.nextNode();) m.currentNode.nodeType === 3 ? unTexte(m.currentNode) : unElement(m.currentNode);
  };
  languePrete = Promise.race([Promise.allSettled(DICTIONNAIRES.map(lireAnglais)), new Promise(ok => setTimeout(ok, 5000))]).then(() => {
    toutDedans(racine);
    // Avant chaque affichage : ce qui vient de changer, et rien d'autre.
    new MutationObserver(l => { for (const x of l) x.type === "childList" ? x.addedNodes.forEach(toutDedans) : x.type === "characterData" ? unTexte(x.target) : unElement(x.target); })
      .observe(racine, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRIBUTS});
    racine.style.visibility = "";
  });
}
function changerDeLangue(langue) {
  try { localStorage.setItem("unlock-langue", langue); } catch { /* ce navigateur ne garde rien */ }
  location.reload();
}
if (typeof module === "object") module.exports = {ajouterTraductions, essayerDeTraduire, traduire};
