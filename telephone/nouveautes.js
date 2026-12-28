// L'accueil et la partie rejouée. Il vient après les scripts d'Unlock et réutilise leurs éléments.
{
  const rubriquesDuPC = rubriques, conseilsDuPC = conseils, ouvrirDuPC = ouvrir, dessiner = actualiser;
  rubriques = () => [{nom: "nouveautes", titre: "Accueil"}, ...rubriquesDuPC().filter(o => !PUBLIQUE || !o.attendu || chezToi.etat)];
  conseils = (d, o) => o.nom === "nouveautes" ? page(d) : conseilsDuPC(d, o);
  ouvrir = nom => { ouvrirDuPC(nom); barreDeDemo(); if (PUBLIQUE) chezToi.montrer(); barreDuBas(); };
  const inconnueDuPC = adresseInconnue;
  adresseInconnue = nom => PUBLIQUE && !aSoi() && idPartie(nom) ? "Pour voir une partie, donne d'abord ton pseudo Steam dans « Parties ». Chacun ne voit que les siennes." : inconnueDuPC(nom);

  const date = j => { const d = new Date(`${j}T12:00:00`), s = d.toLocaleDateString("fr-FR", {weekday: "long", day: "numeric", month: "long"}); return s[0].toUpperCase() + s.slice(1); };
  const regle = titre => etat.onglets.flatMap(o => o.regles.map(r => ({o, r}))).find(x => x.r.titre === titre);

  async function rejouer(n) {
    demo = n; retour = null;
    await dessiner();
    aller(n ? "parties" : "nouveautes"); enHaut(0);
    if (n) $("suivante")?.focus({preventScroll: true});
  }
  function barreDeDemo() {
    $("demo")?.remove();
    if (demo && ouvert === "parties") $("message").textContent = "Démonstration";
    if (!demo || ouvert !== "parties") return;
    const total = rejouee.morts.length, b = el("section", "demo", el("p", "", el("b", "", `Mort ${demo} sur ${total}. `), PUBLIQUE ? "Ce que la fenêtre dit pendant une partie. Exemple inventé." : "Ce que la fenêtre dit pendant une partie, sur une de tes vraies parties."),
      el("div", "", demo < total ? Object.assign(bouton("principal", () => rejouer(demo + 1), "Mort suivante"), {id: "suivante"}) : Object.assign(bouton("principal", () => rejouer(1), "Revoir du début"), {id: "suivante"}),
        bouton("second", () => rejouer(0), "Quitter")));
    b.id = "demo"; $("direct").before(b);
  }

  const carte = (dessin, titre, texte, action) => bouton("aller", action, dessin, el("span", "", el("b", "", titre), el("small", "", texte)));
  function versRegle(titre, texte) {
    const x = regle(titre);
    if (!x) return null;
    const lien = versConseil(x.o.nom, titre);
    return carte(apercu(x.r.schema, contexte(x.o.heros ? x.o.titre : monHeros(), x.r.icones)), titre, texte, lien.onclick);
  }
  function versCarnet() {
    const texte = "Ce que l'IA a noté dans les vidéos, au moment exact", c = carte(dessin("carnet"), "Le carnet de notes", texte, () => { retour = null; aller("carnet"); enHaut(0); });
    chargerListe().then(l => { c.querySelector("small").textContent = `${total(l)} notes, au moment exact de la vidéo`; }, () => { /* le texte suffit */ });
    c.classList.add("vers-carnet");
    return c;
  }

  const replie = (id, titre, ...contenu) => { const p = plier(id, titre, ...contenu); p.classList.add("projet"); return p; };
  const points = liste => liste.map(([gras, suite]) => el("li", "", el("b", "", `${gras} : `), suite));
  function page(d) {
    const j = d.journal, n = d.onglets.reduce((n, o) => n + o.regles.length, 0), vues = new Set(d.onglets.flatMap(o => o.regles.flatMap(r => r.sources.map(s => s.video)))), heros = monHeros(), p = d.parties[0], ma = aSoi() && p;
    const fond = [image(d.images.fonds?.[heros], null, "fond"), image(d.images.cartes?.[heros], null, "affiche")];
    // D'abord quoi faire maintenant. Le visiteur, lui, voit à quoi sert la page.
    const tete = ma ? el("header", "bandeau heros accroche", ...fond, el("div", "", ...objectif(d)))
      : el("header", "bandeau heros accroche", ...fond, el("div", "", el("h1", "", j.titre), el("p", "", `Le coach gratuit pour Deadlock : il t'explique tes morts et quoi faire la prochaine fois. ${n} conseils illustrés, tirés de ${vues.size} vidéos. `), el("div", "choix", bouton("principal", () => { aller("parties"); enHaut(0); }, "Voir mes parties"), exemple() ? bouton("second", () => { retour = null; aller(`partie-${exemple()}`); enHaut(0); }, "Voir un exemple") : null),
        aSoi() ? null : el("p", "ou", "Donne ton pseudo Steam dans « Parties » : l'analyse se fait sur ton appareil, et personne d'autre ne la voit.")));
    const derniere = ma && derniereEnLigne(d) || ma && carte(portrait(p.heros, 84), `${p.heros}, ${p.victoire ? "victoire" : "défaite"}, ${jour(p)}`, p.essentiel?.phrase ? `La prochaine fois : ${p.essentiel.phrase[0].toLowerCase()}${p.essentiel.phrase.slice(1)}` : p.recit?.titre ?? "Voir ce qu'elle t'apprend", () => { retour = null; aller(`partie-${p.id}`); enHaut(0); });
    const cartes = liste => liste.map(([titre, texte]) => versRegle(titre, texte)).filter(Boolean), nouveaux = cartes((ma ? j.nouveaux : j.a_voir) ?? []).slice(0, 3), [recent, ...avant] = j.jours;
    return [tete,
      ...(derniere ? [el("h2", "", "Ta dernière partie"), derniere] : []),
      ...(nouveaux.length ? [el("h2", "", ma ? "Trois conseils récents" : "Pour bien commencer"), el("div", "cartes", ...nouveaux)] : []),
      el("h2", "", "Aller plus loin"), el("div", "cartes", versCarnet()),
      replie("pc", "Unlock sur PC (en test)", el("p", "", "Elle ajoute une explication après chaque mort, pendant la partie. L'installation est essayée sur un vrai Windows à chaque changement, mais la pop-up n'a pas encore servi dans une vraie partie."),
        el("ol", "retour-pc", ...points(PUBLIQUE ? j.installation : j.retour)),
        ...(PUBLIQUE ? [el("p", "", Object.assign(el("a", "installer", "Télécharger l'installateur"), {href: "installer.bat", download: "installer.bat"})), el("p", "note", j.avertissement)] : []),
        ...(PUBLIQUE ? [] : [el("section", "popup", Object.assign(el("img", ""), {src: "popup.webp", width: 430, height: 265, alt: "Exemple de fenêtre : tué par Nurse Harrow, seul contre 2 chez eux, avec le conseil et la carte"}), el("p", "", j.popup))]),
        el("p", "", bouton("second", () => rejouer(1), "Voir une démonstration"))),
      replie("journal", "Ce qui a changé", el("section", "journee", el("h3", "", date(recent.jour)), el("p", "note", recent.resume), el("ul", "", ...points(recent.points.slice(0, 3)))),
        avant.length || recent.points.length > 3 ? plier("journal-avant", "Tout l'historique", ...[{...recent, points: recent.points.slice(3)}, ...avant].filter(q => q.points.length).map(q => el("section", "journee", el("h3", "", date(q.jour)), el("ul", "", ...points(q.points))))) : null),
      replie("suite", "Ce qui arrive ensuite", el("ul", "", ...points(j.suite)))];
  }
  // La partie inventée que la page publique montre en entier.
  const exemple = () => PUBLIQUE && !aSoi() && etat.toutes?.[0]?.id;

  // La barre du bas, sous le pouce. Les héros partagent un bouton : on passe de l'un à l'autre en haut de leur page.
  const DESSINS = {nouveautes: "M4 11 12 4l8 7v9h-5v-6H9v6H4z", parties: "M5 4h14v16H5zM9 9h6M9 13h6", lane: "M9 21 11 3M15 21 13 3M4 21h16", macro: "M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14",
    combat: "M4 4l12 12M20 4 8 16M14 18l4-4M6 14l4 4M17 17l3 3M7 17l-3 3", heros: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-5 4-7 8-7s8 2 8 7", carnet: "M6 3h13v18H6zM6 3v18M3 7h3M3 12h3M3 17h3M10 8h6M10 12h6"};
  const dessin = nom => { const s = trait("svg", {viewBox: "0 0 24 24", "aria-hidden": "true"}); s.append(trait("path", {d: DESSINS[nom]})); return s; };
  const bas = el("nav", ""); bas.id = "bas"; bas.setAttribute("aria-label", "Rubriques"); document.body.append(bas);
  function barreDuBas() {
    const noms = rubriques(), heros = noms.filter(o => o.heros), ici = noms.find(o => o.nom === (siFarm(ouvert) ?? ouvert));
    const vers = [["nouveautes", "Accueil"], ["parties", "Parties"], ["lane", "Lane"], ["macro", "Macro"], ["combat", "Combats"]].filter(([n]) => noms.some(o => o.nom === n));
    if (heros.length) vers.push(["heros", "Héros"]);
    const actif = ici?.heros ? "heros" : /^carnet/.test(ouvert) ? "nouveautes" : idPartie(ouvert) ? "parties" : siFarm(ouvert) ?? ouvert;
    bas.replaceChildren(...vers.map(([nom, titre]) => {
      const b = bouton("", () => { retour = null; aller(nom === "heros" ? versHeros(heros) : nom); enHaut(0); }, dessin(nom), titre);
      b.dataset.nom = nom; if (nom === actif) b.setAttribute("aria-current", "page");
      return b;
    }));
  }
  $("logo").onclick = e => { e.preventDefault(); retour = null; aller("nouveautes"); enHaut(0); };
  $("retour").onclick = () => { if (retourSurPlace()) return; const vers = retour?.ouvert; revenir(); history.replaceState(null, "", `#/${encodeURIComponent(vers)}`); };
  document.body.classList.add("telephone");
  if (PUBLIQUE) document.body.classList.add("publique");
  pret();
}
