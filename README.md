<img src="interface/logo.svg" width="140" alt="Logo d'Unlock : un œil dont la pupille est une serrure">

# Unlock

[Read this in English](README.en.md)

Un coach gratuit pour Deadlock, qui tourne à côté du jeu. Il analyse tes parties tout seul, trouve ton point
faible, te fixe un objectif et apprend des vidéos YouTube. La suite prévue est dans [ROADMAP.md](ROADMAP.md).

**À voir en ligne, même sur téléphone : <https://pe4kk.github.io/unlock/>**
Donne-y ton pseudo Steam : tes parties sont analysées dans ton navigateur, et y restent. Ton pseudo ne sert qu'à demander tes parties à deadlock-api.com. Si tu colles un lien Steam personnalisé (`/id/nom`), un service en ligne (Cloudflare) demande à Steam à quel joueur il correspond, sans rien garder à ton sujet.
Seulement si tu actives le partage dans les Paramètres, tes avis sur les consignes, tes réponses aux questions et tes réglages passent par un service en ligne (Cloudflare) pour te suivre sur tes appareils.

## Installation (Windows)

Le site suffit pour revoir tes parties. L'installation ajoute les explications **pendant** la partie. Elle est en test.

1. Télécharge [installer.bat](https://pe4kk.github.io/unlock/installer.bat), un seul petit fichier.
2. Double-clique dessus. S'il te manque Python, un logiciel gratuit, il te propose de l'installer.
3. La page s'ouvre. Dans les Paramètres, en haut à droite, « Tout est prêt ? » dit ce qu'il reste à régler.

Windows peut afficher un avertissement, car ce fichier n'est pas signé : c'est normal pour un petit projet de fan, et tout
le code est lisible ici. Si Windows refuse de l'ouvrir, ne baisse pas ta sécurité : sers-toi du site.

Unlock démarre ensuite avec Windows, sans fenêtre. L'icône « Unlock » du bureau ouvre la page. Les Paramètres permettent de
choisir tes héros, de couper la pop-up, de mettre à jour et d'arrêter Unlock. Le menu Démarrer permet de le désinstaller.

Tout est dans `C:\Users\<toi>\DeadlockCoach` : `programme` est remplacé à chaque mise à jour,
`donnees` (réglages, historique) ne l'est jamais. En cas de souci : `donnees\journal.txt`.

## Pendant la partie : une pop-up à chaque mort

Elle dit ce qui n'allait pas entre ta mort précédente et celle-ci : seul chez eux, beaucoup de souls
non dépensées, déjà peu de vie, farm trop lent, trop loin des combats de ton équipe. Deux réglages, une seule fois :

1. Steam > clic droit sur Deadlock > Propriétés > Options de lancement : écris `-condebug`. Le jeu tient
   alors un journal, où Unlock lit le numéro de ta partie.
2. Dans Deadlock, options vidéo : choisis « fenêtré sans bordure ». Une pop-up ne s'affiche pas
   par-dessus le vrai plein écran.

À savoir :

- La pop-up arrive **environ 35 secondes après la mort** : c'est le retard de la diffusion spectateur. En
  début de partie tu auras déjà réapparu ; en fin de partie tu seras encore mort.
- Elle ne prend jamais la souris ni le clavier, et disparaît seule. Pour la couper ou la déplacer :
  les Paramètres.
- **Toutes les parties ne sont pas diffusées** : le 31 décembre 2026, 9 sur 14 l'étaient, parfois après une minute d'attente. Sans
  diffusion, aucune pop-up ; la partie est analysée après coup, comme d'habitude.
- Elle ne parle que de ce qui t'est déjà arrivé, jamais de la position actuelle des ennemis. Valve n'a pas
  publié de règle sur ce genre d'outil pour Deadlock (vérifié le 31 décembre 2026), et son accord Steam lui laisse le droit de sanctionner
  ce qui donne un avantage injuste. Personne ne peut promettre un risque nul : à toi de voir, surtout en partie classée.

## Ce qu'il fait

- **Parties** : récupère ton historique, puis chaque nouvelle partie. Si l'une manque au bout de
  10 minutes, ouvre-la dans ton historique dans Deadlock.
- **Profil** : te compare à tes coéquipiers des mêmes parties, ce qui neutralise les victoires et
  les défaites. « Point faible » ou « point fort » veut dire que l'écart est net et régulier.
- **Revue** : pour chaque partie, dit ce qui a vraiment manqué et renvoie au conseil qui y répond.
- **Morts** : où, à combien contre combien, qui était autour, et la cause principale. Clique sur une mort pour zoomer.
- **Souls et dégâts** : d'où viennent tes souls, et quelles armes ou compétences t'ont fait le plus mal.
- **Onglets** : bien laner, macro, combats et tes héros. Tes 3 priorités d'abord, chaque conseil avec son schéma.
- **Défaites** : montre le moment où l'avance de souls a le plus chuté, et ce qui s'est passé.
- **Objectif** : un seul, sur 5 parties, calculé d'après tes habitudes.
- **Vidéos** : Gemini les regarde dans le cloud, sans ton PC, et prend des notes détaillées. Claude
  les trie et rédige les règles, que ton PC télécharge tout seul.
- **Français ou anglais** : la langue se choisit dans les Paramètres. Les notes des vidéos sont traduites par une IA.
- **Carnet** : toutes les notes de chaque vidéo, dans l'ordre ou par thème. Chacune ouvre la vidéo au bon moment.

## Les vidéos, sans le PC

Une tâche planifiée réveille Claude une fois par jour. `python3 passage.py debut` regarde les vidéos (`nuage.py`) et prépare
un dossier ; Claude le relit et met à jour les règles ; `python3 passage.py envoyer` vérifie tout et envoie :

- `notes/videos/<id>.json` : tout ce que Gemini a noté dans une vidéo, avec le déroulé minute par minute ;
- `notes/carnet.json` : la liste des vidéos regardées, écrite toute seule ;
- `notes/regles/` : les conseils par onglet (`lane`, `macro`, `combat`, puis un par héros). Les `.json`
  sont rédigés à la main et lus par la page du coach ; `python3 regles.py` en fait des `.md`, à lire
  sur téléphone. [notes/SCHEMAS.md](notes/SCHEMAS.md) explique comment dessiner un schéma et relier un conseil
  aux morts mesurées dans les parties (`moteur.py` fait le choix).

Une vidéo notée avant le déroulé a moins de notes. `python3 nuage.py --relire <id>` la revoit et remplace ses notes,
morceau par morceau, seulement si les nouvelles sont au moins aussi nombreuses.

La clé Gemini du projet est enregistrée dans les secrets réseau de l'environnement cloud, jamais dans ce dépôt.
Unlock ne demande aucune clé aux joueurs : ton PC télécharge seulement les conseils déjà rédigés.

## Limites

- Les données ne montrent ni la visée, ni les compétences utilisées : un Swap raté ne se voit pas.
- Les positions sont recalées, mais restent fausses de plus de 35 m dans environ 2 à 3 % des cas (9 614 positions vérifiées).
- Un même geste n'a pas la même valeur pour tous les héros : Unlock te compare à tes coéquipiers en tenant compte des héros joués, pas encore au même héros à ton niveau.
- L'IA peut se tromper sur une vidéo : ouvre le lien avant d'adopter une règle.

## Vie privée et sécurité

- Le coach ne modifie pas le jeu et ne lit pas sa mémoire. Il lit le journal du jeu, la diffusion
  spectateur, le cache web récent de Steam (toutes les 30 secondes, pour trouver tes parties finies), tes options de
  lancement et ton numéro de compte Steam.
- Unlock est un projet de fan, sans lien avec Valve. Son logo s'inspire de celui de Deadlock.
- Sur la page en ligne, le code Python tourne dans le navigateur avec [Pyodide](https://pyodide.org) (licence MPL 2.0).
- Les images viennent de deadlock-api.com et appartiennent à Valve. Les polices sont libres : Barlow, Limelight, Outfit, IBM Plex Sans et Trocchi (licence OFL).
- Les parties viennent de <https://deadlock-api.com>, un service communautaire indépendant de
  Valve : il reçoit l'identifiant de ton compte Steam, ceux de tes parties et leur code de téléchargement. Elles y sont publiques.
- « Mettre à jour » télécharge et exécute le code de ce dépôt GitHub : protège ton compte GitHub
  avec la double authentification.

## Pour ceux qui codent

`config.toml` : vidéos et chaînes suivies par le projet, valeurs de départ. Une mise à jour le remplace ; les choix du
joueur sont dans `donnees\reglages.json`.
Tests : `py -m unittest`. À chaque changement, `.github/essai.py` refait tout le parcours sur un vrai Windows, avec un Steam
et un Deadlock factices : installation, pop-up, mise à jour, désinstallation.
