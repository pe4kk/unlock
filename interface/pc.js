// Les Paramètres propres au PC : « Tout est prêt ? », la pop-up, tes héros, mettre à jour et arrêter. La page en ligne ne charge pas ce fichier.
// Le replay se lit en arrière-plan : on redemande jusqu'à ce qu'il soit prêt.
window.lireLeReplay = async id => {
  for (let n = 0; n < 70; n++) {
    const r = await fetch(`/replay/${id}.json`), d = r.ok ? await r.json() : null;
    if (d !== "lecture") return d;
    await new Promise(ok => { setTimeout(ok, n < 6 ? 5000 : 15000); });
  }
  return null;
};
addEventListener("DOMContentLoaded", () => {  // après apparence.js, qui crée la fenêtre des Paramètres
  const fenetre = $("parametres"), zone = el("div", ""), annonce = el("p", "note"), rappel = el("section", "tuile large");
  zone.id = "pc"; annonce.setAttribute("role", "status"); rappel.id = "a-regler"; rappel.hidden = true;
  fenetre.querySelector("header").after(zone, annonce);
  fenetre.querySelector("header + div + p").after(el("h3", "", "Apparence"));
  $("parties").prepend(rappel);

  async function envoyer(demande) {
    const r = await fetch("/action", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(demande)});
    if (!r.ok) throw new Error(r.status);
    return (await r.json()).ok;
  }
  window.suivreUnPoint = axe => envoyer({action: "suivre", axe}).then(() => setTimeout(actualiser, 800), () => { /* la page dit déjà qu'Unlock est arrêté */ });
  const dire = texte => { annonce.textContent = texte; };
  // Un seul essai à la fois, et une réponse claire dans tous les cas.
  const faire = (demande, bien, mal = "Unlock ne répond pas. Relance-le depuis le bureau.") => async e => {
    const b = e?.currentTarget?.tagName === "BUTTON" ? e.currentTarget : null;
    if (b) b.disabled = true;
    dire("Un instant…");
    try { dire(await envoyer(typeof demande === "function" ? demande() : demande) ? bien : mal); } catch { dire("Unlock ne répond pas. Relance-le depuis le bureau."); }
    if (b) b.disabled = false;
  };
  const regler = choix => faire({action: "regler", choix}, "C'est enregistré.")();

  const SIGNES = {ok: ["✓", "Prêt"], faire: ["!", "À faire"], voir: ["?", "À vérifier"]};
  function etape(c) {
    const [signe, mot] = SIGNES[c.etat], s = el("b", "signe", signe), texte = el("div", "", el("b", "", c.nom), el("p", "", c.texte)), suite = el("div", "choix");
    s.setAttribute("role", "img"); s.setAttribute("aria-label", mot);
    if (c.copier) suite.append(bouton("second", async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText(c.copier); b.textContent = "Copié"; } catch { b.textContent = `À écrire : ${c.copier}`; } }, `Copier ${c.copier}`));
    if (c.lien) suite.append(Object.assign(el("a", "bouton", "Ouvrir dans Steam"), {href: c.lien}));
    if (suite.childElementCount) texte.append(suite);
    return el("li", c.etat, s, texte);
  }
  function choisirHeros(d) {
    const liste = [0, 1, 2].map(n => {
      const s = el("select", ""); s.setAttribute("aria-label", `Héros ${n + 1}`);
      s.append(new Option("Aucun", ""), ...[...new Set([...d.connus, ...d.reglages.heros])].sort().map(h => new Option(h, h)));
      s.value = d.reglages.heros[n] ?? "";
      s.onchange = () => {
        const h = liste.map(x => x.value).filter(Boolean), refus = !h.length ? "Garde au moins un héros." : new Set(h).size < h.length ? `${s.value} est déjà choisi.` : "";
        if (refus) { s.value = d.reglages.heros[n] ?? ""; dire(refus); return; }
        d.reglages.heros = h; liste.forEach((x, i) => { x.value = h[i] ?? ""; });  // pas de trou entre deux héros
        regler({heros: h});
      };
      return s;
    });
    return liste;
  }
  function dessiner(d) {
    const popup = Object.assign(el("input", ""), {type: "checkbox", id: "popup-active", checked: d.reglages.popup !== false}), cote = el("select", "");
    if ((d.reglages.langue ?? "fr") !== LANGUE) envoyer({action: "regler", choix: {langue: LANGUE}}).catch(() => { /* au prochain passage */ });  // la pop-up parle comme la page
    popup.onchange = () => regler({popup: popup.checked});
    cote.setAttribute("aria-label", "Côté de l'écran"); cote.append(new Option("À droite de l'écran", "droite"), new Option("À gauche de l'écran", "gauche"));
    cote.value = d.reglages.cote ?? "droite"; cote.onchange = () => regler({cote: cote.value});
    const reste = d.controles.filter(c => c.etat === "faire").length, prets = d.controles.filter(c => c.etat === "ok");
    zone.replaceChildren(
      el("h3", "", reste ? `Tout est prêt ? Il reste ${reste > 1 ? `${reste} réglages` : "un réglage"}` : "Tout est prêt"),
      el("ul", "etapes", ...d.controles.filter(c => c.etat !== "ok").map(etape), ...(prets.length ? [etape({etat: "ok", nom: "Déjà bon", texte: prets.map(c => c.nom).join(", ")})] : [])),
      el("h3", "", "Pendant la partie"),
      el("label", "", popup, el("span", "", "Une pop-up à chaque mort")), cote,
      bouton("second", faire({action: "tester"}, "La pop-up est à l'écran pour 10 secondes.", "La pop-up n'a pas pu s'afficher. Le détail est dans donnees\\journal.txt."), "Tester la pop-up"),
      el("p", "note", "Sans pop-up, Unlock analyse quand même tes parties une fois finies."),
      el("h3", "", "Tes héros"), el("div", "trois", ...choisirHeros(d)),
      el("details", "", el("summary", "", "Ce qu'Unlock lit et envoie"),
        el("ul", "", ...["Il lit le journal du jeu, le cache web récent de Steam (pour trouver tes parties finies), tes options de lancement et ton numéro de compte Steam.",
          "Il ne modifie pas le jeu et ne lit pas sa mémoire.",
          "Il envoie à deadlock-api.com, un service de la communauté, ton numéro de compte et les numéros de tes parties, avec leur code de téléchargement. Rien d'autre sur toi.",
          "Valve n'a rien publié, à notre connaissance, sur ce genre d'outil pour Deadlock. Unlock est un projet de fan, sans lien avec Valve : personne ne peut te garantir qu'il est autorisé."].map(t => el("li", "", t)))),
      el("h3", "", "Unlock"),
      el("div", "choix", bouton("second", faire({action: "maj"}, "La mise à jour s'ouvre dans une fenêtre noire. Unlock redémarre à la fin."), "Mettre à jour"),
        bouton("second", faire({action: "arreter"}, "Unlock est arrêté. Il revient avec l'icône du bureau, ou au prochain démarrage de Windows."), "Arrêter Unlock")));
    const urgent = d.controles.find(c => c.etat === "faire" && !c.copier);  // pour -condebug, la page a déjà son pas à pas
    rappel.hidden = !urgent || Boolean(etat.direct?.partie) || Boolean(idPartie(ouvert));
    rappel.replaceChildren(el("p", "", el("b", "or", "Avant ta prochaine partie : "), urgent?.texte ?? ""),
      bouton("principal", () => $("reglages").click(), "Voir ce qu'il reste à faire"));
  }
  let recu = "";
  async function relire() {
    try {
      const d = await (await fetch("/pc.json")).json(), neuf = JSON.stringify([d, ouvert, Boolean(etat.direct?.partie)]);
      if (neuf !== recu && !zone.contains(document.activeElement)) { recu = neuf; dessiner(d); }  // ne pas effacer ce que le joueur est en train de régler
    } catch { /* la page dit déjà qu'Unlock est arrêté */ }
  }
  $("reglages").addEventListener("click", () => { dire(""); recu = ""; relire(); });
  relire(); setInterval(relire, 10000);
});
