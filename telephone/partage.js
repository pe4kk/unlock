// Page publique seulement : le partage entre tes appareils. Éteint au départ : rien ne part tant que tu ne l'actives pas dans les Paramètres.
// Un code tiré au hasard ouvre ton espace dans le service (partage/service.js) ; avis.js s'en sert comme de la base de la page privée.
const PARTAGE = {service: "https://unlock-partage.powder-ski.workers.dev", code: "", ouvrir: null};
{
  const CLE = "unlock-partage", LETTRES = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  const garder = code => { try { if (code) localStorage.setItem(CLE, code); else localStorage.removeItem(CLE); return (localStorage.getItem(CLE) ?? "") === code; } catch { return false; } };
  if (PARTAGE.service) try { PARTAGE.code = localStorage.getItem(CLE) ?? ""; } catch { /* pas de mémoire : pas de partage */ }
  const tirer = () => [...crypto.getRandomValues(new Uint8Array(16))].map(o => LETTRES[o & 31]).join("");
  // Un code recopié à la main : les tirets et les espaces ne comptent pas, O vaut 0, I et L valent 1.
  const lireCode = t => { const c = t.toUpperCase().replace(/[\s-]/g, "").replace(/O/g, "0").replace(/[IL]/g, "1"); return c.length === 16 && [...c].every(x => LETTRES.includes(x)) ? c : ""; };
  const joli = code => code.match(/.{4}/g).join("-");

  async function appeler(methode, chemin = "/", corps, code = PARTAGE.code) {
    const r = await fetch(PARTAGE.service + chemin, {method: methode, headers: {Authorization: `Bearer ${code}`}, body: corps && JSON.stringify(corps), signal: AbortSignal.timeout(15000)});
    if (!r.ok) throw Object.assign(new Error(`partage ${r.status}`), {statut: r.status});
    return r.json();
  }

  // Les mêmes gestes que la base de la page privée : doc().set(), et des lectures qui reviennent à chaque retour sur la page.
  let ecritures = 0, enCours = 0, lecture = null;
  const suivis = [];
  async function lire() {
    if (lecture) return lecture;
    return lecture = (async () => {
      let lu, avant;
      do { avant = ecritures; lu = await appeler("GET"); } while (avant !== ecritures && !enCours);
      if (enCours) return;  // la fin de l'écriture relira
      for (const s of suivis) s.recevoir(lu);
    })().catch(e => { if (e.statut === 404) garder(""); for (const s of suivis) s.perdue(e); }).finally(() => { lecture = null; });
  }
  const ecrire = async (chemin, f) => {
    enCours++; ecritures++;
    try { await appeler("PUT", chemin, f); }
    catch (e) { if (e.statut !== 400 && e.statut !== 413) throw e; }  // refusée pour de bon : elle ne doit pas bloquer les suivantes
    finally { ecritures++; if (!--enCours) setTimeout(lire); }
  };
  const suivre = (recevoir, perdue) => { suivis.push({recevoir, perdue}); setTimeout(lire); };
  const metadata = {fromCache: false, hasPendingWrites: false};
  const base = {
    doc: nom => ({
      set: f => ecrire(nom === "reglages/page" ? "/reglages" : `/${nom}`, f),
      onSnapshot: (dire, perdue) => suivre(lu => dire({metadata, data: () => lu.reglages ?? undefined}), perdue),
    }),
    collection: () => ({limit: () => ({onSnapshot: (dire, perdue) => suivre(lu => dire({metadata, docs: Object.entries(lu.avis).map(([id, f]) => ({id, data: () => f}))}), perdue)})}),
  };
  PARTAGE.ouvrir = async () => base;
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && suivis.length) lire(); });

  const panne = e => e.statut === 404 ? "Ce code n'existe pas. Vérifie chaque lettre." : e.statut === 429 ? "Trop de nouveaux partages aujourd'hui. Réessaie demain." : "Le service de partage ne répond pas. Réessaie dans un moment.";
  function section() {
    const statut = el("p", "note"); statut.setAttribute("role", "status");
    const essayer = async (b, geste) => { b.disabled = true; statut.textContent = "Un instant…"; try { await geste(); } catch (e) { statut.textContent = panne(e); b.disabled = false; } };
    const activer = code => { if (garder(code)) location.reload(); else statut.textContent = "Ce navigateur refuse de garder le code : le partage ne peut pas marcher ici."; };
    const titre = el("h3", "", "Partage entre tes appareils");
    if (!PARTAGE.code) {
      const champ = Object.assign(el("input"), {type: "text", id: "code-partage", placeholder: "Code de partage", autocomplete: "off", autocapitalize: "characters", spellcheck: false});
      champ.setAttribute("aria-label", "Code de partage");
      const entrer = Object.assign(el("button", "second", "Utiliser ce code"), {type: "submit"}), f = el("form", "", champ, entrer);
      f.onsubmit = e => {
        e.preventDefault(); const code = lireCode(champ.value);
        if (!code) { statut.textContent = "Le code a 16 lettres et chiffres."; return; }
        essayer(entrer, async () => { await appeler("GET", "/", undefined, code); activer(code); });
      };
      const b = bouton("principal", () => essayer(b, async () => { const code = tirer(); await appeler("POST", "/", undefined, code); activer(code); }), "Activer le partage");
      return el("section", "partage", titre, el("p", "", "Tes avis et tes réglages te suivent sur tous tes appareils. Claude lit aussi tes avis, pour améliorer les consignes."),
        el("p", "note", "Ce qui part : tes avis et tes raisons, avec la consigne, le héros et les numéros des parties, et tes réglages. Jamais ton pseudo."),
        b, el("p", "", "Déjà activé sur un autre appareil ? Entre son code ici."), f, statut);
    }
    const copier = bouton("second", async () => { try { await navigator.clipboard.writeText(joli(PARTAGE.code)); statut.textContent = "Code copié."; } catch { statut.textContent = "Copie impossible : recopie le code à la main."; } }, "Copier le code");
    let sur = false;
    const effacer = bouton("second", () => {
      if (!sur) { sur = true; effacer.textContent = "Oui, tout effacer"; statut.textContent = "Tes avis seront effacés du service, et le partage s'arrêtera sur tous tes appareils. Ceux déjà gardés sur chaque appareil y restent."; return; }
      essayer(effacer, async () => { try { await appeler("DELETE"); } catch (e) { if (e.statut !== 404) throw e; } garder(""); location.reload(); });
    }, "Effacer du service");
    return el("section", "partage", titre, el("p", "", "Le partage est activé. Sur ton autre appareil, ouvre ce site, puis Paramètres, et entre ce code :"),
      Object.assign(el("p", "code", joli(PARTAGE.code)), {translate: false}), copier,
      el("p", "note", "Garde ce code pour toi : il donne accès à tes avis."),
      bouton("second", () => { garder(""); location.reload(); }, "Arrêter sur cet appareil"), effacer, statut);
  }
  if (PARTAGE.service) addEventListener("DOMContentLoaded", () => document.getElementById("parametres")?.append(section()));
}
