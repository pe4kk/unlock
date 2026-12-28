# Unlock : règles de travail

Coach gratuit pour Deadlock. Tout est en français : l'application, le code, les commits. Lire ensuite, selon la tâche :
`README.md`, `ROADMAP.md`, `notes/SCHEMAS.md` (écrire un conseil), `telephone/LISEZMOI.md` (les pages en ligne), `lanes3d/LISEZMOI.md` (les lanes en 3D).

## Parler à l'utilisateur
En français, simplement et court : il ne code pas. Dire la vraie note, ce qui rate et ce qui n'a pas été essayé.

## Dépôt public
- Jamais dedans : clé, e-mail, nom, identifiant de compte (le sien ou celui d'un autre), vraie partie, modèle du jeu. `donnees/` reste hors de git.
- Avant chaque commit, relire le diff et y chercher `AQ\.Ab8|AIza[0-9A-Za-z_-]{20}|privaterelay`.
- Garder « Projet de fan, sans lien avec Valve ». Pas de code GPL, pas d'API de StatLocker, pas de vidéo téléchargée.
- Aucune pull request sans demande.

## Code
- Python 3.11, bibliothèque standard seulement, et JavaScript sans outil. `analyse.py`, `relecture.py`, `recit.py`, `decisions.py`, `pertinence.py`, `moteur.py` et `communs.py` tournent aussi dans le navigateur.
- `interface/` sert à la fois au PC, à la page publique et à une page privée. `interface/pc.js` : le PC seulement.
- Un calcul de `analyse.py` change ? Augmenter `VERSION` : les parties sont alors refaites.
- Un seul compte par sujet : les combats perdus sans toi viennent toujours de `recit.sans_toi`.
- Les `.bat` gardent leurs fins de ligne Windows.

## Vérifier, puis envoyer
1. `python3 -m unittest`
2. `python3 telephone/construire.py --public` après tout changement de l'interface, des conseils ou de l'analyse.
3. Regarder une vraie capture (Playwright), à 390 px et sur grand écran.
4. Après l'envoi, « Essai Windows » (GitHub Actions) refait toute l'installation sur un vrai Windows : `gh api repos/{owner}/{repo}/actions/runs`.

## Juger une partie
- Les repères viennent de joueurs reconnus ou du plus haut niveau. Les matchs entre équipes pros ne servent qu'à la mécanique.
- Une habitude ne devient un conseil que vue dans plusieurs parties. Une statistique n'est pas une preuve : le dire.
