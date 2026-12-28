# La version téléphone

La vraie page d'Unlock, avec un accueil, une barre en bas de l'écran et une partie rejouée mort par mort. C'est une photo : rien n'y est en direct.

- `construire.py --public` : la page publique, <https://pe4kk.github.io/unlock/>. Elle réécrit `index.html` et `public.json`, sans aucune partie réelle ni image du jeu. À relancer après chaque changement des conseils, puis à envoyer sur `main`.
- `exemple.py` invente la partie montrée en entier au visiteur, et écrit `partie-exemple.json` et `exemple-resume.json`. À relancer quand l'analyse change.
- `exemple.json` : les morts inventées de la démonstration de la fenêtre.
- `construire.py <données> <sortie>` prépare tous les fichiers. `<données>` contient `etat.json`, `direct.json` et `popup.webp`. Ce sont des parties réelles : jamais dans le dépôt.
  `parties.json` (facultatif) : le détail des parties plus anciennes que les dix de `etat.json`, `{numéro: partie}`, rangé en un fichier par partie, `partie/<numéro>.json`, lu quand on l'ouvre.
- `<données>/heros-violet.webp` et `heros-paradox.webp` (facultatifs) : une planche de poses par héros, rangée comme `interface/figurines-*.webp`
  (6 poses, 8 directions, cadre 1,5 au lieu de 1,24). Elles remplacent la figurine neutre dans les schémas de la page privée, et `heros.js` les déclare.
  Ce sont des images du jeu : jamais dans le dépôt ni sur la page publique. Si `<données>` a disparu, elles se reprennent dans la page privée, comme `etat.json`.
- Les conseils sont relus dans `notes/regles` à chaque construction.
- Le carnet : la page publique lit directement `notes/carnet.json` et `notes/videos/` dans le dépôt. La page privée en reçoit
  une copie, `carnet.json` et `carnet/<id>.json`, à renvoyer quand des vidéos ont été regardées.
- L'anglais : `interface/langue.js` lit `interface/anglais/*.json` et `notes/anglais/<id>.json`. La page privée en reçoit une copie, `anglais/` et `carnet/<id>.en.json`, à renvoyer avec le reste.
- `journal.json` : ce qui a été fait, jour par jour. Le plus récent en premier.
  `nouveaux` : les derniers conseils ajoutés, montrés en haut de l'accueil (quatre au plus, `[titre exact du conseil, précision courte]`). À remplacer chaque jour.
- Pour une mise à jour, seuls les fichiers modifiés sont à renvoyer : souvent `etat.json`, `journal.json`, `images.json` et les nouvelles images.
- `partage.js` : le partage entre appareils, page publique seulement. Éteint tant que `service` est vide ou que le joueur ne l'active pas.
  Le service est dans `partage/` : `service.js` (Cloudflare Workers) et `schema.sql` (base D1, liée sous le nom `DB`). `node partage/essai.mjs` l'essaie sans rien envoyer.
- `<sortie>` doit être dans le dossier de travail de la session (`/home/user/random-stuff/deadlock-coach/donnees/telephone/site`, jamais envoyé sur GitHub), sinon l'envoi de la page privée est refusé.
