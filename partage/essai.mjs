// Essaie le service du partage sur une base en mémoire, sans rien envoyer : node partage/essai.mjs
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {DatabaseSync} from "node:sqlite";
import service from "./service.js";

// Les quelques gestes de D1 dont le service se sert, sur SQLite.
export function fausseBase() {
  const db = new DatabaseSync(":memory:");
  db.exec(readFileSync(new URL("schema.sql", import.meta.url), "utf-8"));
  const prepare = sql => ({
    valeurs: [], bind(...v) { return {...this, valeurs: v}; },
    async first() { return db.prepare(sql).get(...this.valeurs) ?? null; },
    async all() { return {results: db.prepare(sql).all(...this.valeurs)}; },
    async run() { return {meta: {changes: Number(db.prepare(sql).run(...this.valeurs).changes)}}; },
  });
  return {db, prepare, batch: async l => { for (const s of l) await s.run(); }};
}

const DB = fausseBase(), A = "0123456789ABCDEF", B = "ZZZZZZZZZZZZZZZZ";
const appel = async (methode, chemin, corps, code = A) => {
  const r = await service.fetch(new Request(`https://essai${chemin}`, {method: methode, headers: code ? {Authorization: `Bearer ${code}`} : {}, body: corps === undefined ? undefined : typeof corps === "string" ? corps : JSON.stringify(corps)}), {DB});
  return [r.status, r.status === 204 ? null : await r.json(), r.headers];
};
const avis = (v, le, reste = {}) => ({partie: "12", sujet: "nombre", avis: v, le, ...reste});

if (import.meta.main ?? process.argv[1]?.endsWith("essai.mjs")) {
  const [permis,, h] = await appel("OPTIONS", "/", undefined, "");
  assert.equal(permis, 204); assert.equal(h.get("Access-Control-Allow-Origin"), "https://pe4kk.github.io");
  for (const code of ["", "court", A.toLowerCase()]) assert.equal((await appel("GET", "/", undefined, code))[0], 401);
  assert.equal((await appel("GET", "/"))[0], 404, "un code inconnu n'ouvre rien");
  assert.equal((await appel("PUT", "/avis/12-nombre", avis(1, "2026-12-28T10:00:00.000Z")))[0], 404);
  assert.equal((await appel("POST", "/"))[0], 201);
  assert.deepEqual((await appel("GET", "/"))[1], {avis: {}, reglages: null});

  assert.deepEqual(await appel("PUT", "/avis/12-nombre", avis(-1, "2026-12-28T10:00:00.000Z", {raison: "faux"})).then(r => r.slice(0, 2)), [200, {garde: true}]);
  assert.deepEqual((await appel("PUT", "/avis/12-nombre", avis(1, "2026-12-28T09:00:00.000Z")))[1], {garde: false}, "un avis en retard ne remplace pas");
  await appel("PUT", "/avis/12-mort-souls20", {partie: "12", sujet: "mort-souls20", avis: 1, le: "2999-01-01T00:00:00.000Z"});
  assert.ok(DB.db.prepare("SELECT le FROM fiches WHERE nom = '12-mort-souls20'").get().le < "2999", "une horloge en avance ne bloque pas la suite");
  assert.equal((await appel("PUT", "/reglages", {police: "detective", langue: null}))[0], 200);
  const [, lu] = await appel("GET", "/");
  assert.equal(lu.avis["12-nombre"].raison, "faux"); assert.equal(lu.reglages.police, "detective");

  for (const [chemin, corps] of [["/avis/13-nombre", avis(1, "2026-12-28T10:00:00.000Z")], ["/avis/12-nombre", avis(5, "2026-12-28T10:00:00.000Z")], ["/avis/12-nombre", avis(1, "hier")],
    ["/avis/12-nombre", "pas du json"], ["/avis/12-nombre", "null"], ["/reglages", {pseudo: "x"}], ["/reglages", {police: {}}], ["/autre", {}]]) assert.equal((await appel("PUT", chemin, corps))[0], 400, chemin);
  assert.equal((await appel("PUT", "/avis/12-nombre", avis(1, "2026-12-28T11:00:00.000Z", {mot: "x".repeat(5000)})))[0], 413);

  // Un lien Steam personnalisé : Steam est remplacé par une réponse inventée.
  const vrai = globalThis.fetch; let demandee = "";
  const steam = (texte, statut = 200) => { globalThis.fetch = async u => { demandee = u; return new Response(texte, {status: statut}); }; };
  steam("<profile><steamID64>76561197960265729</steamID64></profile>");
  assert.deepEqual((await appel("GET", "/joueur/un_nom-1", undefined, "")).slice(0, 2), [200, {compte: 1}]);
  assert.equal(demandee, "https://steamcommunity.com/id/un_nom-1/?xml=1");
  steam("<response><error>introuvable</error></response>"); assert.equal((await appel("GET", "/joueur/personne", undefined, ""))[0], 404);
  steam("trop de demandes", 429); assert.equal((await appel("GET", "/joueur/personne", undefined, ""))[0], 502);
  globalThis.fetch = async () => { throw new Error("coupé"); }; assert.equal((await appel("GET", "/joueur/personne", undefined, ""))[0], 502);
  globalThis.fetch = vrai;
  for (const mauvais of ["a", "x/y", "a%2Fb", "x".repeat(33)]) assert.equal((await appel("GET", `/joueur/${mauvais}`, undefined, ""))[0], 401, "un nom impossible n'est pas demandé à Steam");

  await appel("POST", "/", undefined, B);
  assert.deepEqual((await appel("GET", "/", undefined, B))[1], {avis: {}, reglages: null}, "un espace ne voit pas l'autre");
  assert.ok(!JSON.stringify(DB.db.prepare("SELECT * FROM espaces").all()).includes(A), "le code n'est pas gardé");

  const remplir = DB.db.prepare("INSERT INTO fiches SELECT cle, ?, '{}', '2026' FROM espaces");
  for (let i = 0; i < 2000; i++) remplir.run(`x${i}`);
  assert.deepEqual((await appel("PUT", "/avis/99-seul", {...avis(1, "2026-12-28T10:00:00.000Z"), partie: "99", sujet: "seul"}))[1], {garde: false}, "un espace plein n'accepte plus de fiche");
  assert.deepEqual((await appel("PUT", "/avis/12-nombre", avis(0, "2026-12-28T12:00:00.000Z")))[1], {garde: true}, "mais une fiche existante change encore");

  assert.equal((await appel("DELETE", "/"))[0], 200);
  assert.equal((await appel("GET", "/"))[0], 404); assert.equal((await appel("GET", "/", undefined, B))[0], 200);
  assert.equal(DB.db.prepare("SELECT count(DISTINCT espace) AS n FROM fiches").get().n, 1);
  for (let i = 0; i < 300; i++) DB.db.prepare("INSERT INTO espaces VALUES (?, ?)").run(`e${i}`, new Date().toISOString());
  assert.equal((await appel("POST", "/", undefined, "1111111111111111"))[0], 429);
  console.log("Le service du partage : tout passe.");
}
