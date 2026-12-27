# Les trois lanes en 3D

Vraie carte « City Never Sleeps » (29 septembre 2026), refaite dans Blender à partir de mesures, pas à l'œil.

- **Relief** : 2,9 millions de positions relevées dans des matchs publics de fin décembre 2026 (API de la communauté).
  La hauteur la plus fréquente à un endroit est le sol ; ce qui dépasse est un objet, un pont ou un toit.
- **Murs et bâtiments** : le plan de la minimap du jeu. **Caisses, statues, ziplines** : les positions exactes de l'API.
- **Couleurs et objets** : des images de vidéos de la nouvelle carte, vérifiées une par une à leur minimap.
- **Simplifié** : hauteur des toits où personne ne monte, fenêtres, petits décors. Aucun fichier du jeu n'est utilisé.

`scene.py` suffit pour refaire une image (`pip install bpy opencv-python-headless`, Python 3.13) :

    python scene.py verte 1800 36 lane.png                                  # vue de haut, celle des schémas
    PANTINS="95,-330,252,120,167,123,216" python scene.py bleue 1200 40 pont.png "300,-930,790,0,-190,545,27"

`PANTINS` pose des personnages : `x,y,z,angle,rouge,vert,bleu`, séparés par `;`. Les distances sont celles du jeu, depuis le centre de la lane.
La vue de haut couvre 5376 × 4736 unités : `VUE3D` dans `interface/schemas.js` en dépend.
`1_positions.py`, `2_relief.py` et `3_plan.py` gardent la trace des mesures : à refaire seulement si Valve change la carte.

**Les figurines** (`figurines.py`, puis `interface/figurines-*.webp`) : un pion neutre, sans visage, entièrement dessiné par ce code. 6 poses, 8 directions, 3 couleurs :

    python figurines.py brut/ && python figurines.py brut/ --planches ../interface
