// Tes avis sur les consignes partent aussi dans une base, et retrouvent tes autres appareils avec tes réglages.
// Page privée : la base de la page, où Claude les lit pour corriger le choix. Page publique : le service de partage.js, seulement si tu as activé le partage ; sinon ce script ne fait rien.
// Le PC n'a pas ce script. Une fiche par partie et par sujet, `avis` à 0 quand tu annules.
const partage = typeof PARTAGE === "undefined" ? null : PARTAGE;
if (!partage || partage.code) {
  const RAISONS = [["faux", "C'est faux"], ["evitable", "Je ne pouvais pas faire autrement"], ["secondaire", "Pas le plus important"], ["connu", "Je le sais déjà"], ["flou", "Pas clair"]];
  const CLE = "unlock-avis-a-envoyer";  // {fiche: contenu} : ce qui n'est pas encore arrivé, gardé pour la prochaine visite
  const attente = {}, fiches = {};
  try { Object.assign(attente, JSON.parse(localStorage.getItem(CLE)) ?? {}); } catch { /* rien en attente */ }
  const retenir = () => { try { localStorage.setItem(CLE, JSON.stringify(attente)); } catch { /* il reste la page ouverte */ } };
  const nomDe = (partie, sujet) => `${partie}-${sujet}`;
  const RECUE = partage ? "Partagé avec tes appareils." : "Envoyé à Claude.", RELIEE = "Tes avis te suivent sur tous tes appareils.", SEULE = "Page pas reliée : tes avis restent sur cet appareil pour l'instant.";
  let base = null, etatEnvoi = "", question = null, envoi = null;

  const ouverture = partage ? partage.ouvrir() : window.claude?.use ? window.claude.use("db").catch(() => null) : Promise.resolve(null);
  const redessiner = () => { for (const b of document.querySelectorAll(".pourquoi-non")) b.replaceWith(suiteAvis.demande(b.partie)); };
  const dire = t => { etatEnvoi = t; for (const e of document.querySelectorAll(".envoi")) e.textContent = t; };

  // Une fiche à la fois, et la dernière version seulement : un avis changé pendant l'envoi repart après.
  async function envoyer() {
    if (envoi) return envoi;
    return envoi = (async () => {
      base = await ouverture;
      if (!base) { dire("Pas encore envoyé : gardé sur cet appareil."); return; }
      for (let nom; (nom = Object.keys(attente)[0]);) {
        const f = attente[nom];
        try { await base.doc(`avis/${nom}`).set(f); } catch { dire("Pas encore envoyé. Nouvel essai à ta prochaine visite."); return; }
        fiches[nom] = f;
        if (attente[nom] === f) { delete attente[nom]; retenir(); }
      }
      dire(RECUE);
    })().finally(() => { envoi = null; });
  }
  function poster(nom, f) { attente[nom] = f; retenir(); dire("Envoi…"); envoyer(); }

  // Tes avis donnés sur un autre appareil arrivent, même page ouverte ; ceux de cet appareil que la base n'a pas partent.
  function recevoir(lu) {
    const parties = new Set();
    for (const d of lu.docs) {
      const f = d.data(); fiches[d.id] = f;
      if (attente[d.id] || !f?.partie || !f.sujet) continue;
      if (f.sujet === "question") {
        if ((REPONSES[f.partie] ?? "") === (f.reponse ?? "")) continue;
        if (f.reponse) REPONSES[f.partie] = f.reponse; else delete REPONSES[f.partie];
        parties.add(String(f.partie)); continue;
      }
      if ((AVIS[f.partie]?.[f.sujet] ?? 0) === (f.avis || 0)) continue;
      const a = AVIS[f.partie] ??= {}; parties.add(String(f.partie));
      if (f.avis) a[f.sujet] = f.avis; else delete a[f.sujet];
      if (!Object.keys(a).length) delete AVIS[f.partie];
    }
    if (parties.size) { garderAvis(); garderReponses(); for (const b of document.querySelectorAll(".consigne")) if (parties.has(b.dataset.partie)) b.replaceWith(consigne(b.partie)); }
    if (lu.metadata.fromCache) return;  // une copie peut être en retard : ne rien en conclure
    for (const [partie, a] of Object.entries(AVIS)) for (const [sujet, avis] of Object.entries(a)) {
      const nom = nomDe(partie, sujet);
      if (!fiches[nom] && !attente[nom]) attente[nom] = {partie, sujet, avis, le: new Date().toISOString()};
    }
    retenir();
    if (Object.keys(attente).length) envoyer(); else if (etatEnvoi !== RECUE) dire(RELIEE);
  }

  // Tes réglages : la police, les couleurs, la langue et le tri des parties. `vus` : ce que cet appareil et la base avaient en commun.
  // Changé ici depuis : il part. Changé ailleurs : il arrive.
  const REGLAGES = ["police", "couleurs", "langue", "tri"], VUS = "unlock-reglages-vus";
  const local = k => { try { return localStorage.getItem(`unlock-${k}`); } catch { return null; } };
  const ecrire = (k, v) => { try { localStorage.setItem(k, v); return localStorage.getItem(k) === v; } catch { return false; } };
  let distants = null, reglage = null;
  async function reglages() {
    if (!distants || reglage) return;
    let vus = {}; try { vus = JSON.parse(localStorage.getItem(VUS)) ?? {}; } catch { /* premier passage */ }
    const neufs = {...distants}; let part = false, autreLangue = false;
    for (const k of REGLAGES) {
      const ici = local(k), la = distants[k] ?? null;
      if (ici === la) continue;
      if (ici !== null && (la === null || k in vus && ici !== vus[k])) { neufs[k] = ici; part = true; }
      else if (la !== null && ecrire(`unlock-${k}`, la)) {
        if (k === "langue") autreLangue = la !== LANGUE;
        if (k === "tri") { try { Object.assign(TRI, JSON.parse(la)); } catch { /* tri illisible */ } if ($("avant").childElementCount) $("avant").replaceChildren(...toutes()); }
      }
    }
    dispatchEvent(new Event("storage"));  // apparence.js reprend la police et les couleurs
    if (part) {
      reglage = base.doc("reglages/page").set(neufs);
      try { await reglage; distants = neufs; } catch { reglage = null; return; }  // il repartira à la prochaine visite
      reglage = null;
    }
    ecrire(VUS, JSON.stringify(Object.fromEntries(REGLAGES.map(k => [k, distants[k] ?? null]))));
    if (autreLangue) location.reload();  // toute la page est à réécrire, et la langue est déjà gardée : une seule fois
    else if (part) reglages();  // changé encore pendant l'envoi
  }
  for (const quoi of ["change", "click"]) addEventListener(quoi, () => setTimeout(reglages));

  async function relier() {
    const lent = setTimeout(() => dire(SEULE), 10000);
    const perdue = () => { clearTimeout(lent); dire(SEULE); };
    base = await ouverture;
    if (!base) return perdue();
    base.collection("avis").limit(1000).onSnapshot(lu => { if (!lu.metadata.fromCache) clearTimeout(lent); recevoir(lu); }, perdue);
    base.doc("reglages/page").onSnapshot(s => {
      if (s.metadata.fromCache || s.metadata.hasPendingWrites) return;
      distants = {...s.data()}; reglages();
      const note = document.querySelector("#parametres .note"); if (note) note.textContent = "Ton choix te suit sur tous tes appareils.";
    }, () => { distants = null; });
  }

  suiteAvis = {
    juge(p, c, avis) {
      const nom = nomDe(p.id, c.sujet), rang = (p.essentiel?.consignes ?? []).map(x => x.sujet);
      const f = {partie: String(p.id), sujet: c.sujet, avis, le: new Date().toISOString(), heros: p.heros ?? "", de: c.de ?? "", mesure: c.mesure ?? "", phrase: c.phrase ?? "", parties: c.parties ?? [], candidats: rang};
      const q = p.choix?.[c.choix]; if (q) f.choix = {genre: q.genre, heure: q.heure, titre: q.titre};
      question = avis < 0 ? {nom, partie: String(p.id), f, mot: ""} : null;
      poster(nom, f);
    },
    // Ta réponse à la question d'une partie : une fiche comme les autres, sans avis.
    repond(p, c, reponse) {
      poster(nomDe(p.id, "question"), {partie: String(p.id), sujet: "question", avis: 0, reponse, le: new Date().toISOString(), heros: p.heros ?? "", choix: {genre: c.genre, heure: c.heure, titre: c.titre}});
    },
    // Juste après un refus : pourquoi ? Un toucher suffit, les mots sont en plus.
    demande(p) {
      const bloc = el("div", "pourquoi-non"), q = question; bloc.partie = p;
      const statut = el("p", "envoi", etatEnvoi); statut.setAttribute("role", "status");
      if (q?.partie !== String(p.id)) { bloc.classList.add("calme"); bloc.append(statut); return bloc; }
      const donner = (raison, mot) => { q.f = {...q.f, raison, mot, le: new Date().toISOString()}; poster(q.nom, q.f); redessiner(); };
      const choix = el("div", "raisons", ...RAISONS.map(([k, t]) => {
        const b = bouton("", () => { donner(q.f.raison === k ? "" : k, q.f.mot ?? ""); [...document.querySelectorAll(`.raisons [data-raison=${k}]`)].find(x => x.offsetParent)?.focus({preventScroll: true}); }, t);
        b.dataset.raison = k; b.setAttribute("aria-pressed", q.f.raison === k); return b; }));
      choix.setAttribute("role", "group"); choix.setAttribute("aria-label", "Pourquoi tu n'es pas d'accord");
      const champ = Object.assign(el("input"), {type: "text", maxLength: 300, value: q.mot, placeholder: "Avec tes mots, si tu veux", enterKeyHint: "send"});
      champ.setAttribute("aria-label", "Avec tes mots"); champ.oninput = () => { q.mot = champ.value; };
      const formulaire = el("form", "", champ, Object.assign(el("button", "", "Envoyer"), {type: "submit"}));
      formulaire.onsubmit = e => { e.preventDefault(); if (champ.value.trim()) { donner(q.f.raison ?? "", champ.value.trim()); } };
      bloc.append(el("p", "demande", `Pourquoi pas « ${q.f.phrase || "cette consigne"} » ?`), choix, formulaire, statut);
      return bloc;
    },
  };
  relier();
}
