// Le service du partage entre appareils (Cloudflare Workers, base D1 « DB »). Il ne reçoit rien d'un joueur qui n'a pas activé le partage.
// Le code du joueur arrive dans l'en-tête Authorization ; la base n'en garde que l'empreinte.
//   GET /joueur/<nom>  sans code : le numéro du joueur dont le profil Steam est à l'adresse /id/<nom>. Rien n'est gardé dans la base.
//   POST /  ouvre un espace     GET /  lit tout     PUT /avis/<partie>-<sujet> et PUT /reglages  écrivent     DELETE /  efface tout
const SITE = "https://pe4kk.github.io", CODE = /^[0-9A-HJKMNP-TV-Z]{16}$/;
const PAR_JOUR = 300, PAR_ESPACE = 2000, TAILLE = 4000;  // des plafonds larges pour un joueur, petits pour qui voudrait remplir la base
const REGLAGES = ["police", "couleurs", "langue", "tri"];

const entetes = {"Access-Control-Allow-Origin": SITE, "Vary": "Origin", "Cache-Control": "no-store"};
const repondre = (statut, corps = {}) => Response.json(corps, {status: statut, headers: entetes});

async function empreinte(code) {
  const octets = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`unlock:${code}`));
  return [...new Uint8Array(octets)].map(o => o.toString(16).padStart(2, "0")).join("");
}

// Ce qui est écrit : une fiche d'avis complète, ou les quatre réglages. Tout le reste est refusé.
function fiche(chemin, f) {
  if (!f || typeof f !== "object" || Array.isArray(f)) return null;
  const maintenant = new Date().toISOString();
  if (chemin === "/reglages") return Object.entries(f).every(([k, v]) => REGLAGES.includes(k) && (v === null || typeof v === "string")) ? {nom: "reglages", le: maintenant} : null;
  const [, nom, partie, sujet] = /^\/avis\/((\d{1,12})-([a-z0-9_-]{1,40}))$/.exec(chemin) ?? [];
  if (!nom || f.partie !== partie || f.sujet !== sujet || ![-1, 0, 1].includes(f.avis)) return null;
  if (typeof f.le !== "string" || !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(f.le)) return null;
  return {nom, le: f.le < maintenant ? f.le : maintenant};  // une horloge en avance ne bloque pas les avis suivants
}

// L'adresse personnalisée d'un profil Steam ne contient pas son numéro, et Steam ne le dit pas à une autre page : le service le lit pour elle.
async function joueur(nom) {
  let r;
  try { r = await fetch(`https://steamcommunity.com/id/${nom}/?xml=1`, {signal: AbortSignal.timeout(8000), cf: {cacheTtlByStatus: {"200-299": 86400, "300-599": 0}, cacheEverything: true}}); } catch { return repondre(502); }
  const texte = r.ok ? await r.text() : "", numero = /<steamID64>(7656\d{13})<\/steamID64>/.exec(texte)?.[1];
  if (numero) return repondre(200, {compte: Number(BigInt(numero) - 76561197960265728n)});
  return repondre(/<error>/.test(texte) ? 404 : 502);  // 404 : Steam a répondu que ce profil n'existe pas
}

export default {
  async fetch(demande, {DB}) {
    const {pathname} = new URL(demande.url), {method} = demande;
    if (method === "OPTIONS") return new Response(null, {status: 204, headers: {...entetes, "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE", "Access-Control-Allow-Headers": "Authorization, Content-Type", "Access-Control-Max-Age": "86400"}});
    const nom = /^\/joueur\/([\w-]{2,32})$/.exec(pathname)?.[1];
    if (method === "GET" && nom) return joueur(nom);
    const code = /^Bearer (\S+)$/.exec(demande.headers.get("Authorization") ?? "")?.[1] ?? "";
    if (!CODE.test(code)) return repondre(401);
    const cle = await empreinte(code), maintenant = new Date().toISOString();

    if (method === "POST" && pathname === "/") {
      const {n} = await DB.prepare("SELECT count(*) AS n FROM espaces WHERE cree >= ?").bind(maintenant.slice(0, 10)).first();
      if (n >= PAR_JOUR) return repondre(429);
      await DB.prepare("INSERT INTO espaces (cle, cree) VALUES (?, ?) ON CONFLICT DO NOTHING").bind(cle, maintenant).run();
      return repondre(201);
    }
    if (!await DB.prepare("SELECT 1 AS la FROM espaces WHERE cle = ?").bind(cle).first()) return repondre(404);

    if (method === "GET" && pathname === "/") {
      const {results} = await DB.prepare("SELECT nom, contenu FROM fiches WHERE espace = ? ORDER BY nom").bind(cle).all(), avis = {};
      let reglages = null;
      for (const {nom, contenu} of results) if (nom === "reglages") reglages = JSON.parse(contenu); else avis[nom] = JSON.parse(contenu);
      return repondre(200, {avis, reglages});
    }
    if (method === "PUT") {
      const texte = await demande.text();
      if (texte.length > TAILLE) return repondre(413);
      let f; try { f = JSON.parse(texte); } catch { return repondre(400); }
      const place = fiche(pathname, f);
      if (!place) return repondre(400);
      // Un avis parti en retard d'un appareil hors ligne ne remplace pas un avis plus récent.
      const {meta} = await DB.prepare(`INSERT INTO fiches (espace, nom, contenu, le)
        SELECT ?1, ?2, ?3, ?4 WHERE (SELECT count(*) FROM fiches WHERE espace = ?1) < ?5 OR EXISTS (SELECT 1 FROM fiches WHERE espace = ?1 AND nom = ?2)
        ON CONFLICT (espace, nom) DO UPDATE SET contenu = excluded.contenu, le = excluded.le WHERE excluded.le >= fiches.le`)
        .bind(cle, place.nom, JSON.stringify(f), place.le, PAR_ESPACE).run();
      return repondre(200, {garde: meta.changes > 0});
    }
    if (method === "DELETE" && pathname === "/") {
      await DB.batch([DB.prepare("DELETE FROM fiches WHERE espace = ?").bind(cle), DB.prepare("DELETE FROM espaces WHERE cle = ?").bind(cle)]);
      return repondre(200);
    }
    return repondre(405);
  },
};
