// Tes parties sur la page publique : tu donnes ton pseudo Steam une fois, l'analyse se fait dans ton téléphone (atelier.js) et y reste.
const chezToi = {compte: null, etat: null, travail: "", erreur: "", fini: false, lues: 0};
{
  const CLE = "unlock-joueur", API = "https://api.deadlock-api.com/v1", attentes = new Map();
  let atelier = null, numero = 0, derniere = 0, premier = null;
  chezToi.pret = new Promise(ok => { premier = ok; setTimeout(ok, 4000); });
  try { chezToi.compte = JSON.parse(localStorage.getItem(CLE)); } catch { /* rien de gardé */ }
  if (!chezToi.compte?.id) chezToi.compte = null;

  function parler(message) {
    if (!atelier) {
      atelier = new Worker(`telephone/atelier.js?v=${document.documentElement.dataset.version}`, {type: "module"});
      atelier.onmessage = ({data}) => {
        if (data.numero) { attentes.get(data.numero)?.(data); attentes.delete(data.numero); return; }
        if (data.compte !== chezToi.compte?.id) return;
        if (data.etat) chezToi.etat = data.etat;
        for (const k of ["travail", "fini", "lues"]) if (k in data) chezToi[k] = data[k];
        chezToi.erreur = data.erreur ?? "";
        premier();
        (data.etat || !chezToi.etat?.parties.length ? actualiser() : Promise.resolve()).then(etatDuCompte);
      };
      atelier.onerror = () => { chezToi.erreur = "Ce navigateur ne sait pas faire l'analyse. Essaie avec Safari ou Chrome à jour."; chezToi.travail = ""; premier(); actualiser().then(etatDuCompte); };
    }
    atelier.postMessage(message);
  }
  chezToi.lire = () => { derniere = Date.now(); chezToi.fini = false; chezToi.erreur = ""; chezToi.travail ||= "Préparation de l'analyse…"; parler({faire: "lire", compte: chezToi.compte.id}); };
  chezToi.detail = id => new Promise((ok, non) => { attentes.set(++numero, d => d.erreur ? non(new Error("analyse")) : ok(d.detail)); parler({faire: "detail", id: Number(id), compte: chezToi.compte.id, numero}); });
  // Ce qui s'ajoute à l'état public. Sans partie encore lue, la page montre une barre d'avancement.
  chezToi.completer = d => ({...d, ...(chezToi.etat ?? {}), message: chezToi.etat?.parties.length ? "" : /\//.test(chezToi.travail) ? chezToi.travail : "", direct: {message: "", partie: null, morts: []}});

  function choisir(joueur) {
    chezToi.compte = joueur; chezToi.etat = null; chezToi.lues = 0; demo = 0;
    try { localStorage.setItem(CLE, JSON.stringify(joueur)); } catch { /* le navigateur oubliera : tant pis */ }
    chezToi.lire(); actualiser().then(() => { ouvrir("parties"); scrollTo({top: 0, behavior: "instant"}); });
  }
  function oublier() {
    parler({faire: "oublier"});
    try { localStorage.removeItem(CLE); } catch { /* rien à effacer */ }
    Object.assign(chezToi, {compte: null, etat: null, travail: "", erreur: "", lues: 0}); demo = 1;
    actualiser().then(() => { ouvrir("parties"); scrollTo({top: 0, behavior: "instant"}); });
  }
  const demander = async u => { const r = await vraiFetch(`${API}${u}`); if (!r.ok) throw new Error(r.status); return r.json(); };
  // Un pseudo, l'adresse d'un profil Steam, ou un numéro de compte.
  async function trouver(saisie) {
    const long = /\b(7656\d{13})\b/.exec(saisie)?.[1], court = /^\d{5,10}$/.test(saisie) ? Number(saisie) : null;
    if (long || court) return demander(`/players/steam?account_ids=${court ?? Number(BigInt(long) - 76561197960265728n)}`);
    const nom = /\/id\/([^/?#]+)/.exec(saisie)?.[1] ?? saisie, pareil = j => j.personaname?.toLowerCase() === nom.toLowerCase();
    return (await demander(`/players/steam-search?search_query=${encodeURIComponent(nom)}`)).sort((a, b) => pareil(b) - pareil(a)).slice(0, 8);
  }
  function formulaire() {
    const champ = Object.assign(el("input", ""), {id: "pseudo", type: "search", placeholder: "Ton pseudo Steam", autocomplete: "off", autocapitalize: "off", spellcheck: false, enterKeyHint: "search"});
    champ.setAttribute("aria-label", "Ton pseudo Steam");
    const dit = el("p", "note", "Tu peux aussi coller l'adresse de ton profil Steam."), liste = el("div", "joueurs"), f = el("form", "pseudo", champ, Object.assign(bouton("principal", null, "Chercher"), {type: "submit"}));
    dit.setAttribute("role", "status");
    f.onsubmit = async e => {
      e.preventDefault();
      const saisie = champ.value.trim();
      if (saisie.length < 2) return;
      champ.blur(); dit.textContent = "Je cherche…"; liste.replaceChildren();
      try {
        const joueurs = await trouver(saisie);
        dit.textContent = joueurs.length ? "Lequel es-tu ?" : "Personne avec ce pseudo. Colle plutôt l'adresse de ton profil Steam.";
        liste.replaceChildren(...joueurs.map(j => bouton("joueur", () => choisir({id: j.account_id, nom: j.personaname}), Object.assign(el("img", ""), {src: j.avatarmedium, alt: "", width: 48, height: 48}), el("span", "", j.personaname))));
      } catch { dit.textContent = "La recherche n'a pas répondu. Réessaie dans un moment."; }
    };
    return el("section", "tuile large", el("h2", "grand", "Vois tes propres parties"), el("p", "", "Donne ton pseudo Steam une seule fois. Unlock lit tes 100 dernières parties et te dit lesquelles revoir."), f, dit, liste,
      el("p", "note", "L'analyse se fait dans ton téléphone et y reste. La première fois, elle télécharge environ 30 Mo : le Wi-Fi est préférable."));
  }
  // La ligne en haut de l'onglet : qui, où en est la lecture, et de quoi changer.
  function etatDuCompte() {
    document.getElementById("compte")?.remove();
    if (ouvert !== "parties") return;
    const {compte, travail, erreur, etat, fini} = chezToi, b = compte ? el("section", "compte", el("p", "", el("b", "", compte.nom), el("small", "", erreur || (travail ? /\//.test(travail) ? `Lecture des parties : ${travail}` : travail : fini && !etat?.parties.length ? "Aucune partie normale trouvée pour ce compte." : "À jour"))),
      el("div", "", Object.assign(bouton("second", () => { chezToi.lire(); etatDuCompte(); }, "Actualiser"), {disabled: Boolean(travail)}), bouton("second", oublier, "Changer de compte"))) : formulaire();
    b.id = "compte"; ($("demo") ?? $("direct")).before(b);
    document.body.classList.toggle("exemple", !compte);
    document.body.classList.toggle("sans-partie", Boolean(compte && !etat?.parties.length && (erreur || fini)));
  }
  chezToi.montrer = etatDuCompte;
  if (chezToi.compte) addEventListener("DOMContentLoaded", chezToi.lire);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && chezToi.compte && !chezToi.travail && Date.now() - derniere > 5 * 60e3) chezToi.lire(); });
}
