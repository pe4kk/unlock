# Écrire un conseil complet

Chaque conseil de `notes/regles/*.json` a, en plus du texte, ces champs. Aucun ne demande de code.

- `groupe` : l'intertitre sous lequel il est rangé dans l'onglet. Réutilise ceux qui existent.
- `niveau` : `general` (la base, vraie presque tout le temps), `intermediaire` (minutages, lecture de la lane, choix selon la
  situation) ou `avance` (anticiper l'adversaire, freeze, dive, voler ses ressources, enchaîner deux idées). Reste sévère sur `avance`.
- `phase` (facultatif) : quand il sert, parmi `lane` (avant 9 min), `mid` (de 9 à 20 min) et `late` (après). Rien : toute la partie. Tout l'onglet
  Lane, et les groupes « Lane » et « Après la lane », sont rangés tout seuls. Le lecteur s'en sert pour filtrer les conseils.
- `quand` (facultatif) : les morts auxquelles il répond. La liste des faits est dans `FAITS`, en haut de `moteur.py`.
- `corrige` (facultatif, conseils de héros) : les mesures que ce conseil améliore vraiment, parmi celles de `pour`. Sous « à 9 min, 192 souls de caisses », la page ne donne un conseil
  de héros que s'il l'écrit ici ; sinon le conseil général parle. Exemple : `["caisses9"]` pour « Aligner les sbires, puis courir aux caisses à 3 minutes ».
- `schema` : le dessin. Il doit montrer ce que dit le texte, et rien de plus.

- `certitude` : `"mesure"` si le conseil cite des chiffres de vraies parties. Sinon ne mets rien : Unlock compte les auteurs des sources
  (« Plusieurs sources » ou « Une source »). Deux vidéos du même joueur comptent pour une.
- `revu` : le dernier patch avec lequel il a été relu, écrit par `python3 patchs.py --relu <jour>`.
- `anciens` : ses titres d'avant. Un titre change ou deux conseils fusionnent ? Garde l'ancien titre ici : les reviews déjà faites retrouvent le conseil.

## Le ton

- Le titre dit l'action, simplement : « Les caisses de 3 à 6 minutes ». Pas de question, d'ordre sec, de formule ni d'accroche.
- Jamais « question ? réponse » (« Combat gagné ? Prends une structure ») : écrire « Après un combat gagné, prends une structure ». Vrai aussi pour les reviews, l'accueil et la pop-up ; un test le vérifie.
- Le texte dit quand, quoi faire et ce que ça rapporte. Pas de leçon (« sache que », « ne cherche jamais »), pas de phrase de fin qui résume.
- Une condition de la source reste écrite : rôle, minute, avance, héros.
- Une règle du jeu que tout le monde connaît n'est pas un conseil : elle va dans `notes/connaissances.json`.
- Avant d'écrire un conseil, chercher s'il existe déjà : compléter celui-là plutôt qu'en ajouter un voisin.
- Un conseil retiré ou fusionné entre dans `notes/conseils-retires.json`, avec la raison.

## Après un patch

`python3 patchs.py` liste les conseils que les nouvelles lignes de patch concernent, depuis leur dernière relecture. Les lire, corriger,
puis `python3 patchs.py --relu <jour du patch>`. Un conseil est listé si un grand changement vise son sujet, ou si une phrase donne un chiffre du même genre ; pas s'il cite le mot en passant.
Les petits changements s'additionnent depuis la date de la vidéo : trois baisses de 10 % finissent par signaler le conseil.
À la fin, la liste « Reliées à aucun conseil » montre ce que l'outil n'a pas su relier : la parcourir aussi.
« dit encore 200 » signale un ancien chiffre, à vérifier : ce peut être un autre 200.

## Les sources

Dans `sources`, ajoute `quoi` à chaque passage : ce qu'on y voit, en deux à cinq mots, sans majuscule ni point
(`{"titre": …, "video": …, "seconde": 520, "quoi": "un part, l'autre tient"}`). La page l'affiche à côté du minutage.

Écris comme un joueur parle : ne traduis pas les mots que tout le monde dit en anglais. On écrit side lane (pas « lane de
côté »), mid lane ou « au mid », wave, push, freeze, trade, dive, ult, cooldown, stamina, parry, headshot, zipline, shop,
healing bat, early, mid et late game. On garde en français ce qui se dit en français : sbires, caisses, souls, camps, toit, soin.

Chaque texte affiché a aussi son anglais dans `interface/anglais/conseils.json` : `python3 traduction.py` donne la liste de ce qui manque, titres et légendes compris.

`python3 regles.py` refuse un conseil mal écrit. Un test refuse un conseil sans schéma ni groupe.

## quand

```json
"quand": [{"chez_eux": true, "allies": [0, 0], "ennemis": [2, null]}, {"tueur": ["Ivy"], "minute": [8, null]}]
```

Chaque accolade est un cas où tout doit être vrai ; un seul cas suffit. Nombre : `[minimum, maximum]`, `null` = sans
limite. Le conseil le plus utile est celui qui corrige l'erreur principale (`pour`) et décrit précisément la situation.
Sans fait mesurable (une parade ratée, par exemple), n'écris pas `quand`.

Quand le replay est lu, on sait aussi quels sorts ont servi avant la mort :

```json
"quand": [{"pret": ["Rain of Arrows"]}, {"lance": {"Flight": [10, 18]}}, {"subi": ["Slowing Hex"], "sans": ["Dispel Magic"]}]
```

- `pret` : pas lancé depuis plus longtemps que sa recharge de base, alors que tu étais touché depuis au moins 2,5 s. Pour une sortie ou une défense qui n'a pas servi.
- `lance` : lancé tant de secondes avant la mort. Pour un sort mal choisi à ce moment (sauter seul sur trois ennemis, tomber à la fin d'un vol).
- `subi` : un ennemi proche venait de l'utiliser. `objets`, `sans` : les objets que tu avais, ou pas.

Un sort lancé peu avant une mort ne prouve pas qu'il a été gâché : « garder Flame Dash » n'est donc pas relié (22 % des morts d'Infernus à haut rang, 30 % plus bas).
On ne sait pas non plus si un stun empêchait de lancer le sort : la review dit le fait, sans reproche. Vérifié sur 94 parties et 7 478 morts (31 décembre 2026).

## schema

| `type` | Pour montrer | Champs |
|---|---|---|
| `scenes` | où se placer, où aller | `scenes` : une ou deux scènes, trois pour un avant / après |
| `suite` | un enchaînement | `etapes` : `[image, titre, précision, touche]`, 3 ou 4. `image` peut être une petite scène : `{"photo": …, "pions": …, "fleches": …}`, pions en taille 1.5. `scenes` peut s'ajouter dessous |
| `frise` | des horaires | `fin` (minutes), `bandes` : `[de, à, nom]`, `moments` : `[minute, image, texte]` |
| `duel` | un rapport de force | `scenes` : `{ton, legende, nous: [[héros, vie %]], eux: […]}` ; `"toi"` pour le joueur |
| `choix` | quel objet acheter | `lignes` : `[image, problème, objet, réponse]` |
| `paliers` | un build | `colonnes` : `[nom, [objets], texte]` |
| `jauge` | l'endurance, les charges | `scenes` : `{ton, legende, total, plein, qui}` ; `qui` : un héros ennemi |

Une image est le nom anglais exact d'un objet, d'une compétence ou d'un héros, ou un mot de `JEU` dans
`interface/schemas.js` (`sbire`, `orbe`, `guardian`, `walker`, `shrine`, `patron`, `rejuvenator`, `urne`…).

### Une scène

`ton` vaut `mal` ou `bien` (toujours dans cet ordre), `legende` tient en une phrase courte. Celle de `mal` décrit la
faute (« Tu avances alors que 4 ennemis ont disparu »), jamais le bon geste : lue vite, elle dirait le contraire.

Avec `vue: [x, y, largeur]`, c'est la vraie carte du jeu, de 0 à 1. Ta base est en bas, la leur en haut. Repères :

| | lane jaune | lane bleue | lane verte |
|---|---|---|---|
| Ton Walker | 0.21, 0.72 | 0.44, 0.66 | 0.76, 0.74 |
| Ton Guardian | 0.12, 0.59 | 0.50, 0.58 | 0.83, 0.59 |
| Leur Guardian | 0.17, 0.41 | 0.50, 0.42 | 0.88, 0.41 |
| Leur Walker | 0.25, 0.27 | 0.56, 0.34 | 0.80, 0.28 |

Patrons : 0.44, 0.87 (toi) et 0.56, 0.13 (eux). `calques` : `lanes`, `structures` (par défaut), `camps`, `caisses`,
`boutiques`, `soins`, `bonus`, `urne`.

Pour un principe de lane ou de combat, prends plutôt le **plan de lane** : `lane` (`verte`, `bleue` ou `jaune`), la lane vue
de haut d'un Guardian à l'autre, avec les têtes et les sbires dessus. Tout se place en %, `[0, 0]` en haut à gauche, y
compris le rayon d'une zone et les `barres`. `zoom` et `autour: [x, y]` serrent le cadre, `petit: true` le raccourcit.

| | verte | bleue | jaune |
|---|---|---|---|
| Le milieu de la rue, y = 75 / 60 / 45 / 30 | 50 / 52 / 60 / 63 | 53 / 51 / 48 / 48 | 37 / 40 / 47 / 50 |
| Ton Guardian, le leur | 45, 94 · 66, 9 | 50, 90 · 50, 10 | 32, 91 · 55, 6 |
| Pour se cacher | l'édifice ouvert 66, 71 | derrière le bâtiment 74, 82 | dans le bâtiment 54, 75 |

Avec `petit: true`, chaque héros est une figurine neutre en 3D, son portrait au-dessus. Le dessin choisit sa pose : elle court si une flèche de son camp part d'elle, tire si c'est un `tir`, glisse si la légende dit « slide », et sinon regarde l'adversaire le plus proche. Pour l'imposer, 8e valeur du pion : `repos`, `course`, `tir`, `slide`, `sort` ou `mort`.

Le fond est la vraie lane refaite en 3D (`interface/lane-*.webp`, voir `lanes3d/LISEZMOI.md`), à la même échelle que la carte : un pion en % tombe au bon endroit.

Réglage habituel : `{"lane": "verte", "petit": true, "zoom": 1.35, "autour": [56, 53]}`, soit x de 19 à 93 et y de 26 à 80.

`vrai: {"photo": …, "legende": …}`, à côté de `scenes`, ajoute dessous le même cas en vraie image, sans rien dessus.

Sans `vue`, la scène mesure 100 sur 70. Préfère une vraie image du jeu : `photo` vaut un nom de `PHOTOS`, dans
`interface/schemas.js` (`pont`, `toit`, `égouts`, `vague`, `couloir`, `angle`, `avenue`, `poussee`…, deux conseils au plus par photo). Jamais de pion ni
de flèche sur une photo : la 2D sur la 3D ne se lit pas (un test le refuse). Un cercle ou un mot suffit. Pour en ajouter une, choisis une des trois vues que YouTube sert pour
chaque vidéo (`maxres1` à `maxres3`), avec sa chaîne, et cadre-la sans webcam ni minimap. Elle doit montrer la carte
d'après « City Never Sleeps » (29 septembre 2026) : sur la minimap de l'image entière, un disque sombre rempli de carrés gris, et souvent le nom du quartier. Un disque uni ou une lane du milieu en zigzag : ancienne carte, à refuser. L'image reste chez YouTube, elle
n'est jamais copiée dans le dépôt, et sa source s'affiche toute seule sous le schéma. Ces noms marchent aussi comme images
d'une `suite`, d'un `choix` ou d'une `frise`. `"mort Haze"` éteint le portrait d'un héros.

Sur la carte, `tombees` : `[[x, y]]` barre une structure déjà détruite. Sans photo, `decor` : `rue` (par défaut), `facade` (vue de côté), `dessus` ou `fosse` (celle du Mid Boss, vue de haut).

- `pions` : `["toi" | "allie" | "ennemi" | "sbires" | "sbires_e" | "sbire_e" | "?" | "image", x, y, nom, taille, vie, mort, pose]` (`vie` en % ajoute une barre). `"depart"` montre où tu étais avant de bouger
- `fleches` : `["toi" | "allie" | "ennemi", x1, y1, x2, y2, …]`. Trait plein : on se déplace. `"tir toi"`, en pointillé :
  on tire ou on lance une compétence
- `zones` : `[ton, x, y, rayon, nom]`, `murs` : `[x, y, largeur, hauteur, nom]`, `barres` : `[x1, y1, x2, y2, nom]`
- `numeros` : `[x, y, n]`, `textes` : `[x, y, texte, ton]`

Une flèche s'arrête avant sa cible. Cinq ou six pions au plus. Regarde toujours le résultat avant de publier.

## film : le conseil étape par étape

Seulement quand l'ordre des gestes compte. `film`, à côté de `scenes` ou `etapes`, ajoute au-dessus une scène qui se joue, avec ses étapes écrites à côté. Il ne montre que ce que disent le conseil et ses sources ; la page précise que l'exemple est inventé.

```json
"film": {"lane": "verte", "zoom": 1.35, "autour": [56, 53],
 "acteurs": {"toi": ["toi"], "haze": ["ennemi", "Haze"], "nous": ["sbires"], "eux": ["sbires_e"]},
 "versions": [{"ton": "mal", …}, {"ton": "bien", "depart": {"toi": [46, 73], "haze": [65, 30]}, "etapes": [
  {"dit": "Tire d'abord sur ses sbires, pas sur elle.", "tirs": [["toi", "eux"]], "vie": {"eux": 0}}]}]}
```

- Le cadre est celui d'une scène : `lane` (en %), ou `vue` (la carte, de 0 à 1) avec `tombees` et `calques`.
- `acteurs` : un nom à toi, puis `toi`, `allie`, `ennemi`, `sbires`, `sbires_e`, `cible` (la barre de vie d'une structure ; `["cible", "allie"]` pour la tienne) ou `["image", "orbe"]` (un objet, qui disparaît à 0 de vie).
- `versions` : une `bien` obligatoire, une `mal` si l'erreur se montre. Deux à six étapes, une phrase chacune, `duree` de 4 secondes par défaut.
- Dans une étape : `va` (le trajet, `[x, y, x, y…]`), `saut` (un Swap, ou quelqu'un qui arrive), `vie` (en % à la fin ; 0 = mort), `tirs` : `[de, vers, début, fin]` (de 0 à 1), `gestes` (une pose : `sort`, `slide`…), et pour cette étape seulement `zones`, `barres`, `textes`.
- Laisse la place du portrait au-dessus et de « TOI » dessous.
