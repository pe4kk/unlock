// Tes parties sur la page publique : tu donnes ton pseudo Steam une fois, l'analyse se fait dans ton téléphone (atelier.js) et y reste.
const chezToi = {compte: null, etat: null, travail: "", erreur: "", fini: false, lues: 0};
{
  const CLE = "unlock-joueur", API = "https://api.deadlock-api.com/v1", attentes = new Map();
  let atelier = null, numero = 0, derniere = 0, premier = null;
  chezToi.pret = new Promise(ok => { premier = ok; setTimeout(ok, 4000); });
  try { chezToi.compte = JSON.parse(localStorage.getItem(CLE)); } catch { /* rien de gardé */ }
  if (!chezToi.compte?.id) chezToi.compte = null;

  // Une panne : trois nouveaux essais, de plus en plus espacés, puis à la prochaine visite. Tout ce qui est déjà lu reste affiché.
  const DELAIS = [1, 5, 20];  // minutes
  let essais = 0, prochain = 0;
  function retenter() {
    clearTimeout(prochain);
    if (essais < DELAIS.length) prochain = setTimeout(() => { if (chezToi.compte && !chezToi.travail) chezToi.lire(); }, DELAIS[essais++] * 60e3);
  }
  addEventListener("online", () => { if (chezToi.compte && chezToi.erreur && !chezToi.travail) chezToi.lire(); });

  function parler(message) {
    if (!atelier) {
      atelier = new Worker(`telephone/atelier.js?v=${document.documentElement.dataset.version}`, {type: "module"});
      atelier.onmessage = ({data}) => {
        if (data.numero) { attentes.get(data.numero)?.(data); attentes.delete(data.numero); return; }
        if (data.compte !== chezToi.compte?.id) return;
        if (data.etat) chezToi.etat = data.etat;
        for (const k of ["travail", "fini", "lues"]) if (k in data) chezToi[k] = data[k];
        chezToi.erreur = data.erreur ?? "";
        if (data.retenter) retenter(); else if (data.fini) essais = 0;
        premier();
        (data.etat || !chezToi.etat?.parties.length ? actualiser() : Promise.resolve()).then(etatDuCompte);
      };
      atelier.onerror = () => { chezToi.erreur = "Ce navigateur ne sait pas faire l'analyse. Essaie avec Safari ou Chrome à jour."; chezToi.travail = ""; premier(); actualiser().then(etatDuCompte); };
    }
    atelier.postMessage(message);
  }
  chezToi.lire = () => { clearTimeout(prochain); derniere = Date.now(); chezToi.fini = false; chezToi.erreur = ""; chezToi.travail ||= "Préparation de l'analyse…"; parler({faire: "lire", compte: chezToi.compte.id}); };
  chezToi.detail = id => new Promise((ok, non) => { attentes.set(++numero, d => d.erreur ? non(new Error("analyse")) : ok(d.detail)); parler({faire: "detail", id: Number(id), compte: chezToi.compte.id, numero}); });
  // Ce que seul le replay sait, demandé quand on ouvre la partie. null : rien de plus à dire.
  window.lireLeReplay = id => chezToi.compte ? new Promise((ok, non) => { attentes.set(++numero, d => d.erreur ? non(new Error("replay")) : ok(d.detail)); parler({faire: "replay", id: Number(id), compte: chezToi.compte.id, numero}); }) : null;
  // Le point que le joueur choisit de suivre sur ses 20 prochaines parties.
  window.suivreUnPoint = axe => { if (chezToi.compte) parler({faire: "suivre", compte: chezToi.compte.id, axe}); };
  // Ce qui s'ajoute à l'état public. Sans partie encore lue, la page montre une barre d'avancement.
  chezToi.completer = d => ({...d, toutes: [], attente: "Je lis tes parties. Tu peux déjà voir ces conseils.", ...(chezToi.etat ?? {}), message: chezToi.etat?.parties.length ? "" : /\//.test(chezToi.travail) ? chezToi.travail : "", direct: {message: "", partie: null, morts: []}});

  function choisir(joueur) {
    chezToi.compte = joueur; chezToi.etat = null; chezToi.lues = 0; demo = 0;
    try { localStorage.setItem(CLE, JSON.stringify(joueur)); } catch { /* le navigateur oubliera : tant pis */ }
    chezToi.lire(); actualiser().then(() => { aller("parties"); scrollTo({top: 0, behavior: "instant"}); });
  }
  function oublier() {
    parler({faire: "oublier"});
    oublierAvis();
    try { localStorage.removeItem(CLE); } catch { /* rien à effacer */ }
    Object.assign(chezToi, {compte: null, etat: null, travail: "", erreur: "", lues: 0}); demo = 0;
    actualiser().then(() => { ouvrir("parties"); scrollTo({top: 0, behavior: "instant"}); });
  }
  const demander = async u => { const r = await vraiFetch(`${API}${u}`); if (r.status === 404) return []; if (!r.ok) throw new Error(r.status); return r.json(); };
  // Un lien personnalisé, /id/<nom> : notre service demande à Steam quel joueur c'est (partage/service.js). Aucun joueur s'il ne sait pas : on cherche alors ce nom comme un pseudo.
  async function parLienPersonnalise(nom) {
    try {
      const r = await vraiFetch(`${PARTAGE.service}/joueur/${nom}`);
      return r.ok ? await demander(`/players/steam?account_ids=${(await r.json()).compte}`) : [];
    } catch { return []; }
  }
  // Un pseudo, l'adresse d'un profil Steam, ou un numéro de compte.
  async function trouver(saisie) {
    const long = /\b(7656\d{13})\b/.exec(saisie)?.[1], court = /^\d{5,10}$/.test(saisie) ? Number(saisie) : null;
    if (long || court) return demander(`/players/steam?account_ids=${court ?? Number(BigInt(long) - 76561197960265728n)}`);
    const perso = /\/id\/([\w-]{2,32})/.exec(saisie)?.[1], exact = perso ? await parLienPersonnalise(perso) : [];
    if (exact.length) return exact;
    const nom = perso ?? saisie, bas = nom.toLowerCase();
    const pareil = j => j.profileurl?.toLowerCase().split("/id/")[1]?.replace("/", "") === bas && nom !== saisie ? 2 : j.personaname?.toLowerCase() === bas ? 1 : 0;
    // Sans ce 0, le service cache ceux qui ont joué moins de 5 parties en 30 jours. Il renvoie 100 joueurs, les plus actifs d'abord.
    return (await demander(`/players/steam-search?min_matches_played_last_30d=0&search_query=${encodeURIComponent(nom)}`)).sort((a, b) => pareil(b) - pareil(a));
  }
  // L'icône du rang de chaque joueur trouvé, à droite de son nom, avec sa division dessinée dessus. Elle vient de deadlock-api.com ; si elle manque, le rang est écrit. Il arrive après la liste ; s'il manque, la liste marche quand même.
  const RANGS = ["", "Initiate", "Seeker", "Acolyte", "Sentinel", "Mystic", "Ritualist", "Emissary", "Oracle", "Phantom", "Ascendant", "Eternus"];
  function iconeDuRang(rang, division) {
    const nom = `${RANGS[rang]} ${division}`, i = Object.assign(el("img", ""), {alt: nom, title: nom, width: 52, height: 52});
    i.onerror = () => i.replaceWith(nom);
    i.src = `${API}/assets/ranks/${rang}/${division}/image?format=webp`;
    return i;
  }
  async function mettreLesRangs(cases) {
    try {
      for (const {account_id, rank, subrank} of await demander(`/players/rank?account_ids=${[...cases.keys()].join(",")}`))
        cases.get(account_id)?.append(RANGS[rank] ? iconeDuRang(rank, subrank) : rank === 0 ? "Sans rang" : "");
    } catch { /* pas de rang : le nom et l'image suffisent */ }
  }
  // Huit joueurs à la fois : pour un pseudo courant, le bon peut être loin.
  function ajouterDesJoueurs(liste, joueurs) {
    const rangs = new Map(joueurs.slice(0, 8).map(j => [j.account_id, el("small", "rang-joueur")])), suite = joueurs.slice(8);
    const lignes = joueurs.slice(0, 8).map(j => bouton("joueur", () => choisir({id: j.account_id, nom: j.personaname}), Object.assign(el("img", ""), {src: j.avatarmedium, alt: "", width: 48, height: 48}), el("span", "", j.personaname), rangs.get(j.account_id)));
    liste.append(...lignes);
    if (suite.length) { const plus = bouton("second", () => { plus.remove(); ajouterDesJoueurs(liste, suite)?.focus({preventScroll: true}); }, "Voir plus de joueurs"); liste.append(plus); }
    if (lignes.length) mettreLesRangs(rangs);
    return lignes[0];
  }
  // Le champ du pseudo, ce qu'il répond et les joueurs trouvés : sur l'accueil et dans « Parties ».
  chezToi.champs = () => {
    const champ = Object.assign(el("input", ""), {id: "pseudo", type: "search", placeholder: "Pseudo Steam", autocomplete: "off", autocapitalize: "off", spellcheck: false, enterKeyHint: "search"});
    champ.setAttribute("aria-label", "Ton pseudo Steam");
    const dit = el("p", "note", "Tu peux aussi coller l'adresse de ton profil Steam."), liste = el("div", "joueurs"), f = el("form", "pseudo", champ, Object.assign(bouton("principal", null, "Chercher"), {type: "submit"}));
    dit.setAttribute("role", "status");
    f.onsubmit = async e => {
      e.preventDefault();
      const saisie = champ.value.trim();
      liste.replaceChildren();
      if (saisie.length < 2) { dit.textContent = "Écris au moins 2 lettres."; return; }
      champ.blur(); dit.textContent = "Je cherche…";
      try {
        const joueurs = await trouver(saisie);
        dit.textContent = joueurs.length ? "Lequel es-tu ?" : "Personne avec ce pseudo. Vérifie les lettres, ou colle l'adresse de ton profil Steam.";
        ajouterDesJoueurs(liste, joueurs);
      } catch (e) { dit.textContent = navigator.onLine === false || e instanceof TypeError ? "Pas de connexion. Vérifie ton Internet, puis réessaie." : "Le service qui cherche les joueurs est en panne. Ce n'est pas ton pseudo : réessaie dans un moment."; }
    };
    return [f, dit, liste];
  };
  function formulaire() {
    return el("section", "tuile large", el("h2", "grand", "Vois tes propres parties"), el("p", "", "Donne ton pseudo Steam une seule fois. Unlock lit tes 100 dernières parties et te dit lesquelles revoir."), ...chezToi.champs(),
      el("p", "note", "L'analyse se fait sur ton appareil et y reste. La première fois, elle télécharge environ 30 Mo : le Wi-Fi est préférable."),
      etat.toutes?.length ? el("div", "exemple-complet", el("h3", "", "Voir un exemple complet"), el("p", "", "Une partie inventée, avec le résumé, les choix sur la carte, les scènes à rejouer et les morts expliquées."), bouton("second", () => { retour = null; aller(`partie-${etat.toutes[0].id}`); enHaut(0); }, "Ouvrir l'exemple")) : null);
  }
  // La ligne en haut de l'onglet : qui, où en est la lecture, et de quoi changer.
  function etatDuCompte() {
    document.getElementById("compte")?.remove();
    document.body.classList.toggle("exemple", !chezToi.compte);
    if (ouvert !== "parties" || demo) return;
    const {compte, travail, erreur, etat, fini} = chezToi, b = compte ? el("section", "compte", el("p", "", el("b", "", compte.nom), el("small", "", erreur ? etat?.parties.length ? `${erreur} Tes parties déjà lues restent là.` : erreur : (travail ? /\//.test(travail) ? `Lecture des parties : ${travail}` : travail : fini && !etat?.parties.length ? "Aucune partie normale trouvée pour ce compte." : "À jour"))),
      el("div", "", Object.assign(bouton("second", () => { chezToi.lire(); etatDuCompte(); }, "Actualiser"), {disabled: Boolean(travail)}), bouton("second", oublier, "Changer de compte"))) : formulaire();
    b.id = "compte"; ($("demo") ?? $("direct")).before(b);
    document.body.classList.toggle("sans-partie", Boolean(compte && !etat?.parties.length && (erreur || fini)));
  }
  chezToi.montrer = etatDuCompte;
  if (chezToi.compte) addEventListener("DOMContentLoaded", chezToi.lire);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && chezToi.compte && !chezToi.travail && Date.now() - derniere > 5 * 60e3) chezToi.lire(); });
}
