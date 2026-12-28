# Les trois lanes en 3D

Vraie carte « City Never Sleeps » (29 septembre 2026), refaite dans Blender à partir de mesures, pas à l'œil.

- **Relief** : 2,9 millions de positions relevées dans des matchs publics de fin décembre 2026 (API de la communauté).
  La hauteur la plus fréquente à un endroit est le sol ; ce qui dépasse est un objet, un pont ou un toit.
- **Murs et bâtiments** : le plan de la minimap du jeu. **Caisses, statues, ziplines** : les positions exactes de l'API.
- **Couleurs et objets** : des images de vidéos de la nouvelle carte, vérifiées une par une à leur minimap.
- **Simplifié** : hauteur des toits où personne ne monte, fenêtres, petits décors. Aucun fichier du jeu n'est utilisé.

Le code est dans `scene/` : une lane = un fichier (`verte.py` Greenwich, `bleue.py` Broadway, `jaune.py` York), plus `commun.py` (matières, lumière, caméra).
Rien d'autre à télécharger : `pip install bpy opencv-python-headless` (Python 3.13). Les sols et les matières peintes ne sont pas gardés ici, on les redessine d'abord :

    cd scene
    python affiches_bleue.py && python sol_bleue.py && python peint_jaune.py && python sol_jaune.py && python sol_verte.py
    python rendre.py verte sortie --vues haut --larg 1800 --ech 32     # vue de haut, celle des schémas
    python pont_bleue.py pont.png 1200 40                               # les deux pantins au pont de Broadway

Les distances sont celles du jeu, depuis le centre de la lane. La vue de haut couvre 5376 × 4736 unités : `VUE3D` dans `interface/schemas.js` en dépend.
`1_positions.py`, `2_relief.py` et `3_plan.py` gardent la trace des mesures : à refaire seulement si Valve change la carte.

**Images de départ** : seulement des textures CC0 de Poly Haven (polyhaven.com), téléchargées au premier rendu : `asphalt_02`, `bark_willow`, `brown_mud_03`,
`brown_planks_03`, `concrete_floor_worn_001`, `corrugated_iron`, `leafy_grass`, `worn_corrugated_iron`. Affiches, enseignes, pierre, brique et bois sont dessinés par le code.
Les photos du jeu ont servi à comparer, jamais de texture. Aucun modèle 3D importé.

**Les figurines** (`figurines.py`, puis `interface/figurines-*.webp`) : un pion neutre, sans visage, entièrement dessiné par ce code. 6 poses, 8 directions, 3 couleurs :

    python figurines.py brut/ && python figurines.py brut/ --planches ../interface

**Les Guardians** (`scene/gardien.py`) : le même colosse à York, à Greenwich et dans les schémas ; Broadway garde le sien, en bois. Tous à leurs places officielles. La vue de haut est rendue sans eux :
les schémas posent le leur (`python gardiens.py ../interface`), aux couleurs de ton camp, et le barrent quand il est tombé.
