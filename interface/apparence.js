// Les Paramètres : la police et les couleurs, retenues sur cet appareil. Ce script est lu avant la page, pour ne pas la montrer un instant avec l'autre visuel.
{
  const REGLAGES = {
    police: {titre: "Police", choix: [["detective", "Détective", '"Special Elite"'], ["theatre", "Théâtre", "Limelight"], ["origine", "D'origine", '"Barlow Condensed"']]},
    couleurs: {titre: "Couleurs", choix: [["theatre", "Théâtre", ["#1d0c11", "#31151c", "#ecc27a", "#fbeedd"]], ["minuit", "Minuit et cuivre", ["#0e1320", "#1a2236", "#dba070", "#eceef4"]], ["detective", "Détective", ["#d8ccb1", "#ebe2cc", "#951d1d", "#1d1812"]], ["origine", "D'origine", ["#0f1618", "#192225", "#e8b64c", "#f0eadc"]]]},
  };
  // Des visuels tout faits : une police et des couleurs qui vont ensemble. Le premier est celui de départ.
  const VISUELS = [["Détective et Théâtre", "detective", "theatre"], ["Détective et Minuit", "detective", "minuit"], ["Détective", "detective", "detective"], ["Théâtre", "theatre", "theatre"], ["D'origine", "origine", "origine"]];
  const racine = document.documentElement;
  const memoire = (cle, valeur) => { try { return valeur === undefined ? localStorage.getItem(cle) : localStorage.setItem(cle, valeur); } catch { return null; } };
  function appliquer(quoi, valeur) {
    const {choix} = REGLAGES[quoi];
    racine.dataset[quoi] = choix.some(c => c[0] === valeur) ? valeur : choix[0][0];  // le premier de la liste est celui de départ
    const barre = document.querySelector("meta[name=theme-color]");
    if (barre) barre.content = getComputedStyle(racine).getPropertyValue("--creux").trim() || barre.content;
  }
  const relire = () => { for (const quoi in REGLAGES) appliquer(quoi, memoire(`unlock-${quoi}`)); };
  relire();
  let cocher = () => {};
  addEventListener("storage", () => { relire(); cocher(); });

  const creer = (balise, reste = {}, ...dedans) => { const e = Object.assign(document.createElement(balise), reste); e.append(...dedans); return e; };
  function installer() {
    const fermer = creer("button", {type: "button", textContent: "×"}); fermer.setAttribute("aria-label", "Fermer");
    const fenetre = creer("dialog", {id: "parametres"}, creer("header", {}, creer("h2", {id: "titre-parametres", textContent: "Paramètres"}), fermer));
    fenetre.setAttribute("aria-labelledby", "titre-parametres");
    cocher = () => {
      for (const r of fenetre.querySelectorAll("input[type=radio]:not([name=langue])")) r.checked = r.name === "visuel" ? VISUELS[r.value][1] === racine.dataset.police && VISUELS[r.value][2] === racine.dataset.couleurs : racine.dataset[r.name] === r.value;
    };
    const couleurs = id => creer("i", {}, ...REGLAGES.couleurs.choix.find(c => c[0] === id)[2].map(c => { const b = creer("b"); b.style.background = c; return b; }));
    // Toujours écrit dans les deux langues : on doit pouvoir le trouver sans comprendre le reste.
    fenetre.append(creer("fieldset", {id: "choix-langue"}, creer("legend", {textContent: "Langue · Language", translate: false}), ...Object.entries(LANGUES).map(([id, nom]) => {
      const rond = creer("input", {type: "radio", name: "langue", id: `langue-${id}`, value: id, checked: id === LANGUE});
      rond.onchange = () => changerDeLangue(id);
      return creer("label", {}, rond, creer("span", {textContent: nom, translate: false, lang: id}));
    })));
    fenetre.append(creer("fieldset", {}, creer("legend", {textContent: "Visuel"}), ...VISUELS.map(([nom, police, teinte], n) => {
      const rond = creer("input", {type: "radio", name: "visuel", id: `visuel-${n}`, value: n}), texte = creer("span", {textContent: nom});
      texte.style.fontFamily = REGLAGES.police.choix.find(c => c[0] === police)[2];
      rond.onchange = () => { for (const [quoi, id] of [["police", police], ["couleurs", teinte]]) { appliquer(quoi, id); memoire(`unlock-${quoi}`, id); } cocher(); };
      return creer("label", {}, rond, texte, couleurs(teinte));
    })));
    const melange = creer("details", {}, creer("summary", {textContent: "Mélanger soi-même"}));
    for (const [quoi, {titre, choix}] of Object.entries(REGLAGES)) {
      melange.append(creer("fieldset", {}, creer("legend", {textContent: titre}), ...choix.map(([id, nom, montre]) => {
        const texte = creer("span", {textContent: nom}), rond = creer("input", {type: "radio", name: quoi, id: `${quoi}-${id}`, value: id});
        rond.onchange = () => { appliquer(quoi, id); memoire(`unlock-${quoi}`, id); cocher(); };
        if (quoi === "police") texte.style.fontFamily = montre;
        return creer("label", {}, rond, texte, ...(quoi === "couleurs" ? [couleurs(id)] : []));
      })));
    }
    fenetre.append(melange); cocher();
    fenetre.append(creer("p", {className: "note", textContent: "Ton choix est retenu sur cet appareil."}));
    fermer.onclick = () => fenetre.close();
    fenetre.onclick = e => { if (e.target === fenetre) { const r = fenetre.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) fenetre.close(); } };
    const bouton = creer("button", {id: "reglages", type: "button", onclick: () => fenetre.showModal()});
    bouton.setAttribute("aria-label", "Paramètres"); bouton.title = "Paramètres";
    bouton.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></svg>';
    document.querySelector("#barre>div").append(bouton); document.body.append(fenetre);
  }
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", installer); else installer();
}
