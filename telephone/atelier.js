// L'analyse des parties, dans le téléphone : le même code Python que sur le PC, à part de la page pour ne pas la bloquer.
// Rien n'est envoyé : les parties viennent de deadlock-api.com, et les bilans restent dans la mémoire de ce navigateur.
const VERSION = new URL(self.location).searchParams.get("v") ?? "", RACINE = new URL("../", self.location);
const PYODIDE = ["https://cdn.jsdelivr.net/npm/pyodide@314.0.8/", "https://unpkg.com/pyodide@314.0.8/"];
const MODULES = ["communs.py", "achats.py", "analyse.py", "moteur.py", "recit.py", "pertinence.py", "decisions.py", "relecture.py", "replay.py", "notes/meilleurs.json", "notes/achats.json"];
const API = "https://api.deadlock-api.com/v1", A_LA_FOIS = 3, PANNES = 4, DETAILS = 30;  // PANNES : autant d'échecs de suite, et le service est en panne
const COLLE = `
import collections, json, sys
sys.path.insert(0, "/unlock")
import analyse, relecture, replay
REPLAYS = {}
def preparer(public, atelier):
    global REGLES, IMAGES, NOMS
    p, a = json.loads(public), json.loads(atelier)
    REGLES, NOMS = p["onglets"], {int(k): v for k, v in a["noms"].items()}
    IMAGES = {**p["images"], "terrain": p["terrain"], "classes": a["classes"], "recharges": a["recharges"]}
    return analyse.VERSION
def choisir(historique):
    return json.dumps(relecture.a_analyser(json.loads(historique)))
def lire(texte, compte):
    return json.dumps(analyse.analyser(json.loads(texte), compte, NOMS))
def publier(bilans, garde, voulu=None):
    global BILANS
    l = sorted(json.loads(bilans), key=lambda b: b["date"])
    BILANS = {b["id"]: b | REPLAYS.get(b["id"], {}) for b in l}
    l = list(BILANS.values())
    comptees = [b for b in l if b["comptee"]]
    objectif, dernier = json.loads(garde)
    suivis = [h for h, _ in collections.Counter(b["heros"] for b in l[-20:]).most_common(2)]
    if comptees:
        objectif, dernier = analyse.mettre_a_jour(comptees, objectif, dernier, voulu)
    return json.dumps([{**relecture.parties(l, REGLES, IMAGES, suivis, objectif, dernier), "attendus": suivis}, [objectif, dernier]])
def suivre(garde, axe):
    return publier(json.dumps(list(BILANS.values())), garde, axe)
def detail(numero):
    b = BILANS.get(numero)
    return json.dumps(b and relecture.relire(b, REGLES, IMAGES, (), BILANS.values()))
def demander_replay(numero, maintenant):
    b = BILANS.get(numero)
    return json.dumps(replay.demande(b)) if b and replay.a_lire(b, maintenant) else ""
def lire_replay(numero, fichiers):
    """Le bilan complété, à garder."""
    b = BILANS[numero]
    REPLAYS[numero] = replay.completer(b, [f.to_bytes() for f in fichiers], NOMS, IMAGES["classes"], IMAGES["recharges"])
    b |= REPLAYS[numero]
    return json.dumps(b)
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
const texte = async (u, signal) => { const r = await fetch(u, {signal}); if (!r.ok) throw Object.assign(new Error(`${r.status}`), {statut: r.status}); return r.text(); };
// Ce que répond deadlock-api.com. En panne, il peut se taire au lieu de refuser : on n'attend pas plus d'une minute.
const duService = chemin => texte(`${API}${chemin}`, AbortSignal.timeout(60e3)).catch(e => { throw Object.assign(new Error(e.message), {statut: e.statut, panne: !e.statut || e.statut === 429 || e.statut >= 500}); });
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
// Relu à chaque fois : le joueur a pu choisir un autre point pendant la lecture.
const objectifGarde = compte => memoire("readonly", async s => await promesse(s("divers").get(`garde-${compte}`)) ?? "[null, null]");
const garder = (compte, etat, objectif) => memoire("readwrite", async s => { s("divers").put(JSON.stringify(etat), `etat-${compte}`); s("divers").put(JSON.stringify(objectif), `garde-${compte}`); });
async function lire(compte) {
  const moi = ++tour, encore = () => moi === tour, dire = m => encore() && postMessage({compte, ...m});
  const deja = await memoire("readonly", async s => promesse(s("divers").get(`etat-${compte}`)));
  if (deja) { const e = JSON.parse(deja); dire({etat: e.tendances ? e : {...e, objectif: null, dernier: null}}); }  // gardé avant les suivis sur 20 parties
  dire({travail: "Préparation de l'analyse…"});
  const demande = duService(`/players/${compte}/match-history`).then(ok => ({ok}), erreur => ({erreur})), py = await demarrer();
  const gardes = await memoire("readonly", async s => { const [c, v] = await Promise.all([promesse(s("bilans").getAllKeys(duCompte(compte))), promesse(s("bilans").getAll(duCompte(compte)))]); return new Map(c.map((k, i) => [k, v[i]])); });
  const bilans = new Map([...gardes].filter(([, b]) => b.version === py.version).map(([k, b]) => [k, b.bilan]));
  let faites = 0, absentes = 0, nouvelles = [], pannes = 0, panne = null;
  if (bilans.size) await publier(false);
  const {ok: historique, erreur} = await demande;
  if (erreur) throw erreur;
  const voulues = JSON.parse(py.appeler("choisir", historique)).reverse();
  nouvelles = voulues.filter(id => !bilans.has(cle(compte, id)));  // les plus récentes d'abord
  async function publier(fini) {
    const [etat, objectif] = JSON.parse(py.appeler("publier", `[${[...bilans.values()].join(",")}]`, await objectifGarde(compte)));
    if (!encore()) return;
    prevenir();
    if (panne && deja && (JSON.parse(deja).toutes?.length ?? 0) > bilans.size) return;  // service tombé en route : ce qui était gardé en dit plus
    if (fini) await garder(compte, etat, objectif);
    dire({etat, travail: fini ? "" : nouvelles.length ? `${faites} / ${nouvelles.length}` : "Je cherche tes nouvelles parties…", fini, absentes, lues: bilans.size});
  }
  if (bilans.size && !nouvelles.length) await publier(true);
  else dire({travail: nouvelles.length ? `0 / ${nouvelles.length}` : "", fini: !nouvelles.length, lues: 0});
  const attente = [...nouvelles];
  await Promise.all(Array.from({length: A_LA_FOIS}, async () => {
    for (let id; encore() && !panne && (id = attente.shift());) {
      try {
        const bilan = py.appeler("lire", await duService(`/matches/${id}/metadata`), compte);
        pannes = 0;
        bilans.set(cle(compte, id), bilan);
        await memoire("readwrite", async s => { s("bilans").put({version: py.version, bilan}, cle(compte, id)); });
      } catch (e) {
        if (e.panne && ++pannes >= PANNES) panne = e;
        absentes++; console.warn("partie laissée de côté", e.statut ?? e.message);  // pas encore disponible : elle sera redemandée la prochaine fois
      }
      faites++;
      if (faites === 3 || faites % 15 === 0 && faites < nouvelles.length) await publier(false);
      else dire({travail: `${faites} / ${nouvelles.length}`});
    }
  }));
  if (encore() && nouvelles.length) await publier(true);
  if (panne) throw panne;
}

// Le détail des parties déjà ouvertes, gardé pour les jours où l'analyse ne peut pas démarrer : trente au plus, les plus récentes.
const cleDuDetail = (compte, id) => `detail-${cle(compte, String(id).padStart(12, "0"))}`;
const garderLeDetail = (compte, id, d) => memoire("readwrite", async s => {
  s("divers").put(JSON.stringify(d), cleDuDetail(compte, id));
  const cles = await promesse(s("divers").getAllKeys(IDBKeyRange.bound("detail-", "detail-~")));
  for (const c of cles.slice(0, -DETAILS)) s("divers").delete(c);
}).catch(() => { /* plus de place : le détail se refait */ });
const detailGarde = (compte, id) => memoire("readonly", async s => JSON.parse(await promesse(s("divers").get(cleDuDetail(compte, id))) ?? "null")).catch(() => null);
async function detail(compte, id) {
  try {
    const py = await demarrer(); await lues;
    const d = JSON.parse(py.appeler("detail", id));
    if (d) { garderLeDetail(compte, id, d); return d; }
  } catch (e) { const d = await detailGarde(compte, id); if (d) return d; throw e; }
  return detailGarde(compte, id);
}

// Le replay d'une partie, lu par deadlock-api.com à la demande : on n'envoie que le numéro de la partie. Quelques minutes d'attente, puis le bilan complété est gardé.
const attendre = ms => new Promise(ok => { setTimeout(ok, ms); });
async function lireReplay(compte, id) {
  const py = await demarrer(); await lues;
  const demande = py.appeler("demander_replay", id, Date.now() / 1000);
  if (!demande) return false;
  let r = await fetch(`${API}/matches/demo/query`, {method: "POST", headers: {"Content-Type": "application/json"}, body: demande});
  if (!r.ok) return false;  // effacé, ou pas encore là : les explications d'avant restent
  let suivi = await r.json();
  for (let n = 0; n < 60 && !suivi.result_urls && suivi.status !== "failed"; n++) {
    if (n) await attendre(n < 6 ? 5000 : 15000);  // déjà lu, il dit « done » sans donner les fichiers : on demande une fois tout de suite
    r = await fetch(`${API}/matches/demo/query/${suivi.job_id}`);
    if (r.ok) suivi = {...suivi, ...await r.json()};
  }
  if (!suivi.result_urls) return false;
  const bilan = py.appeler("lire_replay", id, await Promise.all(suivi.result_urls.map(async u => { const f = await fetch(u); if (!f.ok) throw new Error(f.status); return new Uint8Array(await f.arrayBuffer()); })));
  await memoire("readwrite", async s => { s("bilans").put({version: py.version, bilan}, cle(compte, id)); });
  return true;
}

self.onmessage = async ({data: {faire, compte, id, numero, axe}}) => {
  try {
    if (faire === "lire") await lire(compte);
    if (faire === "detail") postMessage({compte, numero, detail: await detail(compte, id)});
    if (faire === "replay") { const py = await demarrer(), lu = await lireReplay(compte, id); postMessage({compte, numero, detail: lu ? JSON.parse(py.appeler("detail", id)) : null}); }
    if (faire === "suivre") { const py = await demarrer(); await lues; const [etat, objectif] = JSON.parse(py.appeler("suivre", await objectifGarde(compte), axe)); await garder(compte, etat, objectif); postMessage({compte, etat}); }
    if (faire === "oublier") { tour++; repartir(); await memoire("readwrite", async s => { s("bilans").clear(); s("divers").clear(); }); }
  } catch (e) {
    console.warn(e);
    if (faire === "lire") prevenir();  // une partie qui attendait les bilans n'attend plus
    postMessage(faire === "detail" || faire === "replay" ? {compte, numero, detail: null, erreur: true} : {compte, travail: "", fini: true, retenter: true, erreur: !navigator.onLine ? "Pas de connexion. Tes nouvelles parties arriveront à son retour."
      : e.panne ? "deadlock-api.com, d'où viennent les parties, est en panne. Unlock réessaie tout seul." : e.statut ? "deadlock-api.com, d'où viennent les parties, refuse de répondre. Réessaie plus tard." : "L'outil qui analyse les parties n'a pas pu se charger. Unlock réessaie tout seul."});
  }
};
