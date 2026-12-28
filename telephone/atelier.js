// L'analyse des parties, dans le téléphone : le même code Python que sur le PC, à part de la page pour ne pas la bloquer.
// Rien n'est envoyé : les parties viennent de deadlock-api.com, et les bilans restent dans la mémoire de ce navigateur.
const VERSION = new URL(self.location).searchParams.get("v") ?? "", RACINE = new URL("../", self.location);
const PYODIDE = ["https://cdn.jsdelivr.net/npm/pyodide@314.0.8/", "https://unpkg.com/pyodide@314.0.8/"];
const MODULES = ["communs.py", "analyse.py", "moteur.py", "recit.py", "pertinence.py", "decisions.py", "relecture.py", "notes/meilleurs.json"];
const API = "https://api.deadlock-api.com/v1", A_LA_FOIS = 3;
const COLLE = `
import collections, json, sys
sys.path.insert(0, "/unlock")
import analyse, relecture
def preparer(public, atelier):
    global REGLES, IMAGES, NOMS
    p, a = json.loads(public), json.loads(atelier)
    REGLES, NOMS = p["onglets"], {int(k): v for k, v in a["noms"].items()}
    IMAGES = {**p["images"], "terrain": p["terrain"], "classes": a["classes"]}
    return analyse.VERSION
def choisir(historique):
    return json.dumps(relecture.a_analyser(json.loads(historique)))
def lire(texte, compte):
    return json.dumps(analyse.analyser(json.loads(texte), compte, NOMS))
def publier(bilans, garde):
    global BILANS
    l = sorted(json.loads(bilans), key=lambda b: b["date"])
    BILANS = {b["id"]: b for b in l}
    comptees = [b for b in l if b["comptee"]]
    objectif, dernier = json.loads(garde)
    suivis = [h for h, _ in collections.Counter(b["heros"] for b in l[-20:]).most_common(2)]
    if comptees:
        objectif, dernier = analyse.mettre_a_jour(comptees, objectif, dernier, suivis)
    return json.dumps([{**relecture.parties(l, REGLES, IMAGES, suivis, objectif, dernier), "attendus": suivis}, [objectif, dernier]])
def detail(numero):
    b = BILANS.get(numero)
    return json.dumps(b and relecture.relire(b, REGLES, IMAGES, (), BILANS.values()))
`;

// ------------------------------------------------ la mémoire du navigateur
const promesse = r => new Promise((ok, non) => { r.onsuccess = () => ok(r.result); r.onerror = () => non(r.error); });
let base = null;
async function memoire(mode, faire) {
  base ??= (() => { const r = indexedDB.open("unlock", 1); r.onupgradeneeded = () => { r.result.createObjectStore("bilans"); r.result.createObjectStore("divers"); }; return promesse(r); })();
  const t = (await base).transaction(["bilans", "divers"], mode);
  return faire(nom => t.objectStore(nom));
}
const cle = (compte, id) => `${String(compte).padStart(12, "0")}-${id}`;
const duCompte = compte => IDBKeyRange.bound(cle(compte, ""), cle(compte, "~"));

// ------------------------------------------------ Python
const texte = async u => { const r = await fetch(u); if (!r.ok) throw Object.assign(new Error(`${r.status}`), {statut: r.status}); return r.text(); };
let python = null;
function demarrer() {
  return python ??= (async () => {
    const fichiers = Promise.all([...MODULES, "telephone/public.json", "telephone/atelier.json"].map(f => texte(new URL(`${f}?v=${VERSION}`, RACINE))));
    let py, erreur;
    for (const source of PYODIDE) {
      try { py = await (await import(`${source}pyodide.mjs`)).loadPyodide({indexURL: source}); break; } catch (e) { erreur = e; }
    }
    if (!py) throw erreur;
    const lus = await fichiers, atelier = lus.pop(), publique = lus.pop();
    py.FS.mkdirTree("/unlock/notes");
    MODULES.forEach((f, i) => py.FS.writeFile(`/unlock/${f}`, lus[i]));
    py.runPython(COLLE);
    return {appeler: (nom, ...a) => py.globals.get(nom)(...a), version: py.globals.get("preparer")(publique, atelier)};
  })().catch(e => { python = null; throw e; });
}

// ------------------------------------------------ les parties d'un joueur
let tour = 0;
let lues = null, prevenir = null;  // une partie demandée trop tôt attend que les bilans soient en mémoire
const repartir = () => { lues = new Promise(ok => { prevenir = ok; }); };
repartir();
async function lire(compte) {
  const moi = ++tour, encore = () => moi === tour, dire = m => encore() && postMessage({compte, ...m});
  const deja = await memoire("readonly", async s => promesse(s("divers").get(`etat-${compte}`)));
  if (deja) dire({etat: JSON.parse(deja)});
  dire({travail: "Préparation de l'analyse…"});
  const demande = texte(`${API}/players/${compte}/match-history`).then(ok => ({ok}), erreur => ({erreur})), py = await demarrer();
  const garde = await memoire("readonly", async s => { const [c, v, g] = await Promise.all([promesse(s("bilans").getAllKeys(duCompte(compte))), promesse(s("bilans").getAll(duCompte(compte))), promesse(s("divers").get(`garde-${compte}`))]); return {bilans: new Map(c.map((k, i) => [k, v[i]])), objectif: g ?? "[null, null]"}; });
  const bilans = new Map([...garde.bilans].filter(([, b]) => b.version === py.version).map(([k, b]) => [k, b.bilan]));
  let faites = 0, absentes = 0, nouvelles = [];
  if (bilans.size) await publier(false);
  const {ok: historique, erreur} = await demande;
  if (erreur) throw erreur;
  const voulues = JSON.parse(py.appeler("choisir", historique)).reverse();
  nouvelles = voulues.filter(id => !bilans.has(cle(compte, id)));  // les plus récentes d'abord
  async function publier(fini) {
    const [etat, objectif] = JSON.parse(py.appeler("publier", `[${[...bilans.values()].join(",")}]`, garde.objectif)), json = JSON.stringify(etat);
    if (!encore()) return;
    prevenir();
    if (fini) await memoire("readwrite", async s => { s("divers").put(json, `etat-${compte}`); s("divers").put(JSON.stringify(objectif), `garde-${compte}`); });
    dire({etat, travail: fini ? "" : nouvelles.length ? `${faites} / ${nouvelles.length}` : "Je cherche tes nouvelles parties…", fini, absentes, lues: bilans.size});
  }
  if (bilans.size && !nouvelles.length) await publier(true);
  else dire({travail: nouvelles.length ? `0 / ${nouvelles.length}` : "", fini: !nouvelles.length, lues: 0});
  const attente = [...nouvelles];
  await Promise.all(Array.from({length: A_LA_FOIS}, async () => {
    for (let id; encore() && (id = attente.shift());) {
      try {
        const bilan = py.appeler("lire", await texte(`${API}/matches/${id}/metadata`), compte);
        bilans.set(cle(compte, id), bilan);
        await memoire("readwrite", async s => { s("bilans").put({version: py.version, bilan}, cle(compte, id)); });
      } catch (e) { absentes++; console.warn("partie laissée de côté", e.statut ?? e.message); }  // pas encore disponible : elle sera redemandée la prochaine fois
      faites++;
      if (faites === 3 || faites % 15 === 0 && faites < nouvelles.length) await publier(false);
      else dire({travail: `${faites} / ${nouvelles.length}`});
    }
  }));
  if (encore() && nouvelles.length) await publier(true);
}

self.onmessage = async ({data: {faire, compte, id, numero}}) => {
  try {
    if (faire === "lire") await lire(compte);
    if (faire === "detail") { const py = await demarrer(); await lues; postMessage({compte, numero, detail: JSON.parse(py.appeler("detail", id))}); }
    if (faire === "oublier") { tour++; repartir(); await memoire("readwrite", async s => { s("bilans").clear(); s("divers").clear(); }); }
  } catch (e) {
    console.warn(e);
    postMessage(faire === "detail" ? {compte, numero, detail: null, erreur: true} : {compte, travail: "", fini: true, erreur: !navigator.onLine ? "Pas de connexion : réessaie quand tu en as une." : e.statut ? "deadlock-api.com, d'où viennent les parties, n'a pas répondu. Réessaie dans un moment." : "L'analyse n'a pas pu démarrer. Réessaie dans un moment."});
  }
};
