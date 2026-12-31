# Unlock : règles de travail

Coach gratuit pour Deadlock. Le code, les commits et les textes d'origine sont en français ; le joueur choisit français ou anglais dans les Paramètres. Lire ensuite, selon la tâche :
`README.md` (et `README.en.md`), `ROADMAP.md`, `notes/SCHEMAS.md` (écrire un conseil), `telephone/LISEZMOI.md` (les pages en ligne), `lanes3d/LISEZMOI.md` (les lanes en 3D).

## Parler à l'utilisateur
En français, simplement et court : il ne code pas. Dire la vraie note, ce qui rate et ce qui n'a pas été essayé.

## Dépôt public
- Jamais dedans : clé, e-mail, nom, identifiant de compte (le sien ou celui d'un autre), vraie partie, modèle du jeu. `donnees/` reste hors de git.
- Avant chaque commit, relire le diff et y chercher `AQ\.Ab8|AIza[0-9A-Za-z_-]{20}|privaterelay`.
- Garder « Projet de fan, sans lien avec Valve ». Pas de code GPL, pas d'API de StatLocker, pas de vidéo téléchargée.
- Aucune pull request sans demande.

## Code
- Python 3.11, bibliothèque standard seulement, et JavaScript sans outil. `analyse.py`, `relecture.py`, `recit.py`, `decisions.py`, `pertinence.py`, `moteur.py`, `communs.py` et `replay.py` tournent aussi dans le navigateur.
- `interface/` sert à la fois au PC, à la page publique et à une page privée. `interface/pc.js` : le PC seulement.
- Un calcul de `analyse.py` change ? Augmenter `VERSION` : les parties sont alors refaites.
- Un seul compte par sujet : les combats perdus sans toi viennent toujours de `recit.sans_toi`.
- Les `.bat` gardent leurs fins de ligne Windows.

## Deux langues
- Écris chaque texte en français dans le code ou les conseils, comme avant. Puis `python3 traduction.py` liste ceux qui n'ont pas d'anglais :
  remplis `interface/anglais/conseils.json`, `page.json` ou `journal.json`. `{}` en français, `{1}`, `{2}`… en anglais pour ce qui change.
- Un test échoue tant qu'il en manque un. Un conseil modifié est un nouveau texte : retire aussi l'ancienne ligne.
- Ne compose pas une phrase avec des bouts trop courts : l'ordre des mots change en anglais. Mieux vaut une phrase entière avec `{}`.
- `interface/langue.js` et `langue.py` font la même chose, l'un pour la page, l'autre pour la pop-up et l'installateur : change les deux.
- Les notes des vidéos : `nuage.py` les traduit après chaque passage. S'il en reste : `python3 traduction.py --carnet`.

## Vérifier, puis envoyer
1. `python3 -m unittest`
2. `python3 telephone/construire.py --public` après tout changement de l'interface, des conseils ou de l'analyse.
3. Regarder une vraie capture (Playwright), à 390 px et sur grand écran, en français et en anglais (`locale: "fr-FR"` ou `"en-GB"`).
4. Après l'envoi, « Essai Windows » (GitHub Actions) refait toute l'installation sur un vrai Windows : `gh api repos/{owner}/{repo}/actions/runs`.

Les étapes 1 et 2, l'anglais et la recherche de secrets en une commande : `python3 passage.py fin`. Pour envoyer sur `main` en plus : `python3 passage.py envoyer <fichier du message>`.

## Juger une partie
- Une scène mal jugée, signalée par un joueur et vérifiée, entre dans `test_scenes.py`, reconstruite avec des valeurs inventées.
- Les repères viennent de joueurs reconnus ou du plus haut niveau. Les matchs entre équipes pros ne servent qu'à la mécanique.
- Avant toute analyse, lire `notes/fiche.md`, au moins le thème concerné (règles d'un côté, habitudes et avis de l'autre), et les tableaux de `notes/fiche/`. Après un patch : `python3 fiche.py`.
- Ce qu'on sait du jeu, avec ses preuves : `notes/connaissances.json` (à lire : `.md`). À compléter à chaque fait vérifié, puis `python3 connaissances.py`. Une note de Helium y entre comme « probable » ; pour devenir « sûre », il lui faut une autre preuve : vérifier par les sous-titres, puis les chiffres publics. Seuls les faits « sûrs » partent dans la demande faite à Gemini.
- Une note prise par les sous-titres se relit avant d'entrer sur le site : rouvrir le passage exact, une minute avant et après. Chercher la négation, le mot mal transcrit, pour qui et quand le conseil vaut (rôle, avance, minute), de quelle équipe et de quel patch il parle, et ce que nous avons ajouté nous-mêmes. Un doute que l'image peut trancher : la regarder. Un doute qui reste : pas de conseil.
- Nouveau patch : `python3 patchs.py` donne les conseils à relire (`notes/SCHEMAS.md`, « Après un patch »). Le ton des conseils y est aussi.
- Une habitude ne devient un conseil que vue dans plusieurs parties. Une statistique n'est pas une preuve : le dire.
- Corrélation n'est pas cause. Comparer à situation égale : rang des adversaires et de l'allié de lane, héros joués, et si possible le même joueur avec lui-même. Mesurer le choix avant le résultat : on peut monter sur le pont parce qu'on gagne déjà.
- Un vrai doute sur le jeu, surtout quand la réponse n'est pas un simple fait : le demander à l'utilisateur plutôt que se tromper.
- Une winrate ne se donne jamais seule. La comparer à sa référence : même héros, même rang, même période, et pour un objet, les autres objets du même prix achetés au même moment (il gagne 60 % quand la référence est à 70 % ? il fait du tort). Donner le nombre de parties, préférer les grands nombres. Avec peu de parties, le rang, les adversaires et le duo de lane pèsent trop : ne pas conclure.
