// Page privée seulement : tes avis sur les consignes partent aussi dans la base de cette page, où Claude les lit pour corriger le choix.
// La page publique et le PC n'ont pas ce script : rien n'y est envoyé. Une fiche par partie et par sujet, `avis` à 0 quand tu annules.
{
  const RAISONS = [["faux", "C'est faux"], ["evitable", "Je ne pouvais pas faire autrement"], ["secondaire", "Pas le plus important"], ["connu", "Je le sais déjà"], ["flou", "Pas clair"]];
  const CLE = "unlock-avis-a-envoyer";  // {fiche: contenu} : ce qui n'est pas encore arrivé, gardé pour la prochaine visite
  const attente = {}, fiches = {};
  try { Object.assign(attente, JSON.parse(localStorage.getItem(CLE)) ?? {}); } catch { /* rien en attente */ }
  const retenir = () => { try { localStorage.setItem(CLE, JSON.stringify(attente)); } catch { /* il reste la page ouverte */ } };
  const nomDe = (partie, sujet) => `${partie}-${sujet}`;
  let base = null, etatEnvoi = "", question = null, envoi = null;

  const ouverture = window.claude?.use ? window.claude.use("db").catch(() => null) : Promise.resolve(null);
  const redessiner = () => { for (const b of document.querySelectorAll(".pourquoi-non")) b.replaceWith(suiteAvis.demande(b.partie)); };
  const dire = t => { etatEnvoi = t; for (const e of document.querySelectorAll(".envoi")) e.textContent = t; };

  // Une fiche à la fois, et la dernière version seulement : un avis changé pendant l'envoi repart après.
  async function envoyer() {
    if (envoi) return envoi;
    return envoi = (async () => {
      base = await ouverture;
      if (!base) { if (Object.keys(attente).length) dire("Pas encore envoyé : gardé sur cet appareil."); return; }
      for (let nom; (nom = Object.keys(attente)[0]);) {
        const f = attente[nom];
        try { await base.doc(`avis/${nom}`).set(f); } catch { dire("Pas encore envoyé. Nouvel essai à ta prochaine visite."); return; }
        fiches[nom] = f;
        if (attente[nom] === f) { delete attente[nom]; retenir(); }
      }
      dire("Envoyé à Claude.");
    })().finally(() => { envoi = null; });
  }
  function poster(nom, f) { attente[nom] = f; retenir(); dire("Envoi…"); envoyer(); }

  // Tes avis donnés sur un autre appareil reviennent ; ceux d'avant ce script partent.
  async function rattraper() {
    base = await ouverture;
    if (!base) return;
    let lu;
    try { lu = await base.collection("avis").limit(1000).get(); } catch { return; }
    let change = false;
    for (const d of lu.docs) {
      const f = d.data(); fiches[d.id] = f;
      if (attente[d.id] || !f?.partie || !f.sujet) continue;
      if ((AVIS[f.partie]?.[f.sujet] ?? 0) === (f.avis || 0)) continue;
      const a = AVIS[f.partie] ??= {}; change = true;
      if (f.avis) a[f.sujet] = f.avis; else delete a[f.sujet];
      if (!Object.keys(a).length) delete AVIS[f.partie];
    }
    if (!lu.metadata.fromCache) for (const [partie, a] of Object.entries(AVIS)) for (const [sujet, avis] of Object.entries(a)) {
      const nom = nomDe(partie, sujet);
      if (!fiches[nom] && !attente[nom]) attente[nom] = {partie, sujet, avis, le: new Date().toISOString()};
    }
    retenir();
    if (change) { garderAvis(); for (const b of document.querySelectorAll(".consigne")) b.replaceWith(consigne(b.partie)); }
    if (Object.keys(attente).length) envoyer();
  }

  suiteAvis = {
    juge(p, c, avis) {
      const nom = nomDe(p.id, c.sujet), rang = (p.essentiel?.consignes ?? []).map(x => x.sujet);
      const f = {partie: String(p.id), sujet: c.sujet, avis, le: new Date().toISOString(), heros: p.heros ?? "", de: c.de ?? "", mesure: c.mesure ?? "", phrase: c.phrase ?? "", parties: c.parties ?? [], candidats: rang};
      const q = p.choix?.[c.choix]; if (q) f.choix = {genre: q.genre, heure: q.heure, titre: q.titre};
      question = avis < 0 ? {nom, partie: String(p.id), f, mot: ""} : null;
      poster(nom, f);
    },
    // Juste après un refus : pourquoi ? Un toucher suffit, les mots sont en plus.
    demande(p) {
      const bloc = el("div", "pourquoi-non"), q = question; bloc.partie = p;
      if (q?.partie !== String(p.id)) return bloc;
      const donner = (raison, mot) => { q.f = {...q.f, raison, mot, le: new Date().toISOString()}; poster(q.nom, q.f); redessiner(); };
      const choix = el("div", "raisons", ...RAISONS.map(([k, t]) => {
        const b = bouton("", () => { donner(q.f.raison === k ? "" : k, q.f.mot ?? ""); [...document.querySelectorAll(`.raisons [data-raison=${k}]`)].find(x => x.offsetParent)?.focus({preventScroll: true}); }, t);
        b.dataset.raison = k; b.setAttribute("aria-pressed", q.f.raison === k); return b; }));
      choix.setAttribute("role", "group"); choix.setAttribute("aria-label", "Pourquoi tu n'es pas d'accord");
      const champ = Object.assign(el("input"), {type: "text", maxLength: 300, value: q.mot, placeholder: "Avec tes mots, si tu veux", enterKeyHint: "send"});
      champ.setAttribute("aria-label", "Avec tes mots"); champ.oninput = () => { q.mot = champ.value; };
      const formulaire = el("form", "", champ, Object.assign(el("button", "", "Envoyer"), {type: "submit"}));
      formulaire.onsubmit = e => { e.preventDefault(); if (champ.value.trim()) { donner(q.f.raison ?? "", champ.value.trim()); } };
      const statut = el("p", "envoi", etatEnvoi); statut.setAttribute("role", "status");
      bloc.append(el("p", "demande", `Pourquoi pas « ${q.f.phrase || "cette consigne"} » ?`), choix, formulaire, statut);
      return bloc;
    },
  };
  rattraper();
}
