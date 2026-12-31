// Sur le téléphone, il n'y a pas d'Unlock qui tourne : la page lit des fichiers posés à côté d'elle.
// Ce script passe avant ceux d'Unlock, qui restent identiques à ceux du PC.
// La page publique (index.html, sur GitHub) n'a aucune partie réelle : elle rejoue un exemple, et ses images restent chez Valve et YouTube.
const PUBLIQUE = document.documentElement.hasAttribute("data-publique");
const FICHIERS = PUBLIQUE ? ["telephone/public.json", "telephone/exemple.json", "telephone/vide.json", "telephone/journal.json"]
  : ["etat.json", "direct.json", "images.json", "journal.json"];
const IMAGES_LOCALES = {};
// Une petite image peut être écrite dans images.json même (« data: ») : la page privée ne peut avoir que 512 fichiers.
const locale = u => { const l = IMAGES_LOCALES[u]; return !l ? u : l.startsWith("data:") ? l : `i/${l}`; };
{
  const poser = Element.prototype.setAttribute, src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
  Element.prototype.setAttribute = function (k, v) { return poser.call(this, k, k === "href" && this.localName === "image" ? locale(v) : v); };
  Object.defineProperty(HTMLImageElement.prototype, "src", {...src, set(v) { src.set.call(this, locale(v)); }});
}
// Le direct rejoué : combien de morts sont déjà arrivées. 0 : pas de démonstration.
const aSoi = () => !PUBLIQUE || Boolean(chezToi.compte);  // les parties montrées sont celles du lecteur, pas l'exemple
let demo = 0, rejouee = null, lue = null;
let pret; const prete = new Promise(ok => { pret = ok; });
const vraiFetch = window.fetch.bind(window), vraiIntervalle = window.setInterval.bind(window);
async function lire(fichier) { const r = await vraiFetch(fichier); if (!r.ok) throw new Error(`${fichier} : ${r.status}`); return r.json(); }
window.fetch = async (u, ...reste) => {
  // Le carnet : la page publique lit les notes là où elles sont dans le dépôt.
  if (/^\/carnet[./]/.test(u)) return vraiFetch(PUBLIQUE ? u.replace(/^\/carnet\/(.+)\.en\.json$/, "notes/anglais/$1.json").replace(/^\/carnet\//, "notes/videos/").replace(/^\/carnet/, "notes/carnet") : u.slice(1), ...reste);
  // Le détail des parties, sauf la dernière qui est dans etat.json : un fichier chacune, lu quand on l'ouvre.
  const partie = /^\/partie\/(\d+)\.json$/.exec(u)?.[1];
  if (partie) {
    if (PUBLIQUE && chezToi.compte) { const p = await chezToi.detail(partie); return {ok: Boolean(p), status: p ? 200 : 404, json: async () => p}; }
    return vraiFetch(PUBLIQUE ? "telephone/partie-exemple.json" : `partie/${partie}.json`, ...reste);
  }
  if (u !== "/etat.json") return vraiFetch(u, ...reste);
  await prete;
  lue ??= (async () => {
    const [d, direct, images, journal] = await Promise.all(FICHIERS.map(lire));
    Object.assign(IMAGES_LOCALES, images); rejouee = direct;
    return {...d, journal};
  })();
  const d = await lue;
  if (PUBLIQUE && chezToi.compte) await chezToi.pret;  // l'état gardé la dernière fois : la partie ouverte se rouvre au même endroit
  return {json: async () => PUBLIQUE && chezToi.compte ? chezToi.completer(d) : demo ? {...d, direct: {...rejouee, morts: rejouee.morts.slice(0, demo)}} : d};
};
window.setInterval = (f, ...a) => f.name === "actualiser" ? 0 : vraiIntervalle(f, ...a);  // rien ne change tout seul ici
// La page peut être affichée dans un cadre qui refuse de toucher à l'historique : la navigation doit marcher quand même.
for (const k of ["pushState", "replaceState"]) {
  const vrai = history[k].bind(history);
  history[k] = (...a) => { try { vrai(...a); } catch { /* tant pis pour l'adresse */ } };
}
// La page publique, laissée ouverte ou gardée sur l'écran d'accueil, prend la nouvelle version quand on y revient.
if (PUBLIQUE) {
  const ici = document.documentElement.dataset.version;
  const verifier = async () => {
    if (document.visibilityState !== "visible") return;
    try {
      const v = await (await vraiFetch("telephone/version.json", {cache: "no-store"})).json();
      if (!/^\w{10}$/.test(v) || v === ici || sessionStorage.getItem("version") === v) return;
      sessionStorage.setItem("version", v);  // un seul essai par version
      location.replace(`${location.pathname}?v=${v}${location.hash}`);
    } catch { /* hors ligne : la page déjà là suffit */ }
  };
  document.addEventListener("visibilitychange", verifier); verifier();
}
if (!location.hash) history.replaceState(null, "", "#/nouveautes");
