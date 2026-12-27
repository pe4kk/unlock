// L'onglet « Nouveautés » et la partie rejouée. Il vient après les scripts d'Unlock et réutilise leurs éléments.
{
  const rubriquesDuPC = rubriques, conseilsDuPC = conseils, ouvrirDuPC = ouvrir, dessiner = actualiser;
  rubriques = () => [{nom: "nouveautes", titre: "Nouveautés"}, ...rubriquesDuPC().filter(o => !PUBLIQUE || !o.attendu).map(o => PUBLIQUE && o.nom === "parties" ? {...o, titre: "Exemple"} : o)];
  conseils = (d, o) => o.nom === "nouveautes" ? page(d) : conseilsDuPC(d, o);
  ouvrir = nom => { ouvrirDuPC(nom); barreDeDemo(); barreDuBas(); };

  const date = j => { const d = new Date(`${j}T12:00:00`), s = d.toLocaleDateString("fr-FR", {weekday: "long", day: "numeric", month: "long"}); return s[0].toUpperCase() + s.slice(1); };
  const regle = titre => etat.onglets.flatMap(o => o.regles.map(r => ({o, r}))).find(x => x.r.titre === titre);
  const dehors = (adresse, ...contenu) => { const a = el("a", "", ...contenu); a.href = adresse; a.target = "_blank"; a.rel = "noopener"; return a; };

  // La partie la plus parlante : celle où la même cause de mort revient le plus.
  function exemple() {
    return etat.parties.map(p => ({p, r: p.comptee && revient(p.morts)})).filter(x => x.r?.conseil).sort((a, b) => b.r.n - a.r.n)[0];
  }
  function ouvrirPartie(id) {
    aller("parties");
    const d = [...document.querySelectorAll("details.rangee")].find(e => e.dataset.id === String(id));
    if (d) { d.open = true; d.remplir(); }
    (d ?? $("derniere")).scrollIntoView({block: "start", behavior: "instant"});
  }
  async function rejouer(n) {
    demo = n || Number(PUBLIQUE); retour = null;
    await dessiner();
    aller(n ? "parties" : "nouveautes"); enHaut(0);
    if (n) $("suivante")?.focus({preventScroll: true});
  }
  function barreDeDemo() {
    $("demo")?.remove();
    if (demo) { $("message").textContent = PUBLIQUE && ouvert !== "parties" ? "" : "Démonstration"; }
    if (!demo || ouvert !== "parties") return;
    const total = rejouee.morts.length, b = el("section", "demo", el("p", "", el("b", "", `Mort ${demo} sur ${total}. `), PUBLIQUE ? "Une partie inventée, pour montrer ce qu'Unlock affiche." : "C'est une de tes vraies parties, rejouée comme si tu y étais."),
      el("div", "", demo < total ? Object.assign(bouton("principal", () => rejouer(demo + 1), "Mort suivante"), {id: "suivante"}) : Object.assign(bouton("principal", () => rejouer(1), "Revoir du début"), {id: "suivante"}),
        bouton("second", () => rejouer(0), PUBLIQUE ? "Accueil" : "Quitter")));
    b.id = "demo"; $("direct").before(b);
  }

  const carte = (dessin, titre, texte, action) => bouton("aller", action, dessin, el("span", "", el("b", "", titre), el("small", "", texte)));
  function versRegle(titre, texte) {
    const x = regle(titre);
    if (!x) return null;
    const lien = versConseil(x.o.nom, titre);
    return carte(apercu(x.r.schema, contexte(x.o.heros ? x.o.titre : monHeros(), x.r.icones)), titre, texte, lien.onclick);
  }
  function videos(d) {
    const v = new Map();
    for (const r of d.onglets.flatMap(o => o.regles)) for (const id of new Set(r.sources.map(s => s.video))) {
      const s = r.sources.find(s => s.video === id), e = v.get(id) ?? {titre: s.titre, n: 0}; e.n++; v.set(id, e);
    }
    return [...v].sort((a, b) => b[1].n - a[1].n);
  }

  const replie = (id, titre, ...contenu) => { const p = plier(id, titre, ...contenu); p.classList.add("projet"); return p; };
  const points = liste => liste.map(([gras, suite]) => el("li", "", el("b", "", `${gras} : `), suite));
  function page(d) {
    const j = d.journal, n = d.onglets.reduce((n, o) => n + o.regles.length, 0), vues = videos(d), x = exemple(), heros = monHeros();
    const boutons = PUBLIQUE ? [bouton("principal", () => { aller("lane"); enHaut(0); }, "Conseils de lane"), bouton("second", () => rejouer(1), "Voir un exemple de partie")]
      : [bouton("principal", () => aller("parties"), "Voir mes parties"), bouton("second", () => rejouer(1), "Revoir une partie, mort par mort")];
    const tete = el("header", "bandeau heros accroche", image(d.images.fonds?.[heros], null, "fond"), image(d.images.cartes?.[heros], null, "affiche"),
      el("div", "", el("h1", "", j.titre), el("p", "", `${n} conseils illustrés, tirés de ${vues.length} vidéos.${PUBLIQUE ? "" : ` ${d.nombre} de tes parties analysées.`}`), el("div", "choix", ...boutons)));
    const erreurs = x && carte(portrait(x.p.heros, 84), `${x.r.n} morts sur ${x.p.morts.length} ${x.r.mot}`, `Ta partie de ${jour(x.p)}, expliquée mort par mort`, () => { ouvrirPartie(x.p.id); });
    const cartes = liste => liste.map(([titre, texte]) => versRegle(titre, texte)).filter(Boolean), nouveaux = cartes(j.nouveaux ?? []);
    return [tete,
      ...(erreurs ? [el("h2", "", "Dans tes parties"), el("div", "cartes", erreurs)] : []),
      ...(nouveaux.length ? [el("h2", "", "Nouveaux conseils"), el("div", "cartes", ...nouveaux)] : []),
      el("h2", "", "Pour bien commencer"), el("div", "cartes", ...cartes(j.a_voir)),
      el("h2", "", "Le projet"),
      ...(PUBLIQUE ? [] : [replie("popup", "La fenêtre à chaque mort", el("section", "popup", Object.assign(el("img", ""), {src: "popup.webp", width: 430, height: 265, alt: "Exemple de fenêtre : tué par Nurse Harrow, seul contre 2 chez eux, avec le conseil et la carte"}), el("p", "", j.popup)))]),
      replie("journal", "Ce qui a changé", ...j.jours.map(q => el("section", "journee", el("h3", "", date(q.jour)), el("p", "note", q.resume), el("ul", "", ...points(q.points))))),
      replie("vues", `Les ${vues.length} vidéos regardées`, el("section", "vues", ...vues.map(([id, v]) => dehors(`https://www.youtube.com/watch?v=${encodeURIComponent(id)}`, image(`https://i.ytimg.com/vi/${encodeURIComponent(id)}/mqdefault.jpg`, null, ""), el("span", "", el("b", "", v.titre), el("small", "", pluriel(v.n, "conseil"))))),
        el("p", "note", `${d.file ?? j.file} autres vidéos attendent, la lane et la macro d'abord. Unlock en regarde chaque jour.`))),
      replie("pc", "Installer Unlock sur le PC", el("ol", "retour-pc", ...points(j.retour))),
      replie("suite", "Ce qui arrive ensuite", el("ul", "", ...points(j.suite))),
      replie("notes", "Les notes des deux critiques", el("section", "notes", ...j.notes.map(([qui, avant, apres]) => { const i = el("i", "toi"), a = el("em", ""); i.style.width = `${apres * 10}%`; a.style.left = `${avant * 10}%`;
        return el("div", "", el("h4", "", qui), el("div", "", el("span", "piste", i, a), el("b", "", `${apres.toLocaleString("fr-FR")} / 10`)), el("small", "", `au départ : ${avant.toLocaleString("fr-FR", {minimumFractionDigits: 1})}`)); }), el("p", "note", j.reserve)))];
  }

  // La barre du bas, sous le pouce. Les héros partagent un bouton : on passe de l'un à l'autre en haut de leur page.
  const DESSINS = {nouveautes: "M4 11 12 4l8 7v9h-5v-6H9v6H4z", parties: "M5 4h14v16H5zM9 9h6M9 13h6", lane: "M9 21 11 3M15 21 13 3M4 21h16", macro: "M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14",
    combat: "M4 4l12 12M20 4 8 16M14 18l4-4M6 14l4 4M17 17l3 3M7 17l-3 3", heros: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-5 4-7 8-7s8 2 8 7", recherche: "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15.500 15.500 21 21"};
  const dessin = nom => { const s = trait("svg", {viewBox: "0 0 24 24", "aria-hidden": "true"}); s.append(trait("path", {d: DESSINS[nom]})); return s; };
  const bas = el("nav", ""); bas.id = "bas"; bas.setAttribute("aria-label", "Rubriques"); document.body.append(bas);
  const loupe = bouton("", () => { retour = null; aller("recherche"); enHaut(0); $("champ")?.focus(); }, dessin("recherche"));
  loupe.id = "loupe"; loupe.setAttribute("aria-label", "Chercher un conseil"); $("message").after(loupe);
  let dernierHeros = null;
  function barreDuBas() {
    const noms = rubriques(), heros = noms.filter(o => o.heros), ici = noms.find(o => o.nom === ouvert);
    if (ici?.heros) dernierHeros = ouvert;
    const vers = [["nouveautes", "Accueil"], ...(PUBLIQUE ? [] : [["parties", "Parties"]]), ["lane", "Lane"], ["macro", "Macro"], ["combat", "Combats"]].filter(([n]) => noms.some(o => o.nom === n));
    if (heros.length) vers.push(["heros", "Héros"]);
    const actif = ici?.heros ? "heros" : PUBLIQUE && ouvert === "parties" ? "nouveautes" : ouvert;
    bas.replaceChildren(...vers.map(([nom, titre]) => {
      const b = bouton("", () => { retour = null; aller(nom === "heros" ? dernierHeros ?? heros[0].nom : nom); enHaut(0); }, dessin(nom), titre);
      b.dataset.nom = nom; if (nom === actif) b.setAttribute("aria-current", "page");
      return b;
    }));
    loupe.toggleAttribute("aria-current", ouvert === "recherche");
    if (ici?.heros && heros.length > 1) $("conseils").prepend(el("nav", "bascule", ...heros.map(o => {
      const b = bouton("", () => { retour = null; aller(o.nom); enHaut(0); }, portrait(o.titre, 30), o.titre);
      if (o.nom === ouvert) b.setAttribute("aria-current", "page");
      return b;
    })));
  }
  $("logo").onclick = e => { e.preventDefault(); retour = null; aller("nouveautes"); enHaut(0); };
  $("retour").onclick = () => { const vers = retour?.ouvert; revenir(); history.replaceState(null, "", `#/${encodeURIComponent(vers)}`); };
  $("retour").firstElementChild.textContent = "← Retour";
  document.body.classList.add("telephone");
  if (PUBLIQUE) document.body.classList.add("publique");
  pret();
}
