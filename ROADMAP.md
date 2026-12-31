# Feuille de route d'Unlock

## Fait

- Analyse automatique de chaque partie, profil, un point suivi sur 20 parties et tendances.
- Un bilan de dix lignes par partie : le tournant sur la mini-map, le point fort, deux choses à travailler (`recit.py`).
- Pop-up à chaque mort, environ 35 secondes après.
- 125 conseils tirés de vidéos (158 avant la fusion des doublons, trace dans `notes/conseils-retires.json`), chacun avec un schéma sur la vraie carte ou avec de vraies images du jeu.
- Pour chaque mort : l'endroit, qui était autour, la cause principale, le conseil qui y répond.
- Après la partie : ce qui a fait mal, d'où viennent les souls, courbe comparée aux coéquipiers, avance de l'équipe.
- Page Violet : ses compétences, tes chiffres avec Violet, deux conseils tirés d’un guide vidéo, un enchaînement à essayer et trois conseils généraux.
- Un moteur commun au direct et à l'après-partie. Une nouvelle vidéo ajoute des conseils et des situations sans
  toucher au code.

- En français ou en anglais, au choix dans les Paramètres.
- Installation en un seul fichier, sans clé, essayée sur un vrai Windows à chaque changement ; réglages dans la page.

## 0. L'ordre choisi, d'après trois joueurs inventés (un débutant, un moyen, un très bon)

Ils ont tout essayé le 28 décembre. Leurs bugs sont corrigés ; voici ce qu'ils demandent encore, dans l'ordre :
1. **Une vraie partie sur le PC** : la pop-up n'a encore jamais servi dans un match.
2. **Après la partie, une seule consigne : fait**, avec « Utile » et « Pas d'accord ». L'avis reste dans le navigateur : rien n'est envoyé sans l'accord du joueur.
   Dans les Paramètres du site public, il peut activer le partage entre ses appareils (`telephone/partage.js`, service dans `partage/`) : ses avis et ses réglages le suivent. Ses avis n'y sont pas relus pour l'instant ; s'ils le sont un jour, le dire d'abord dans les Paramètres.
   Sur la page privée seulement, l'avis et sa raison (« C'est faux », « Je le sais déjà »…) partent dans la base de la page (`telephone/avis.js`), relue pour corriger le choix.
   La partie suivante dit si la consigne a été tenue, quand les données peuvent le vérifier (se soigner, ne pas rester seul chez eux, prendre une structure).
   Reste : les mêmes boutons sur chaque conseil.
3. **Te comparer au même héros, à ton niveau**, au lieu de tes coéquipiers : un support ne frappe pas les structures comme un carry.
4. **Une vraie page pour plus de héros** : quand se battre, premiers objets, à quoi sert chaque compétence.
5. **Des chances plus claires** : « à 2 contre 1, 4 % de chances » ne se comprend pas sans explication.
6. Ensuite : des images de l'avertissement de Windows et du réglage Steam, la durée de la pop-up dans les Paramètres, le partage.
   Les achats sont dans la page d'une partie depuis le 31 décembre (`achats.py`).

Refusé pour l'instant : demander une clé Gemini aux joueurs. En Europe, les conditions connues de Google imposent la version payante pour une application
proposée au public, et la clé d'un joueur n'a pas à servir au projet.

## 1. Tout de suite, sans rien faire

- **Regarder les vidéos en attente**, une fois par jour : siège des Walkers et gain de lane par average, guide Violet
  de Paz, puis macro. Chaque passage ajoute des conseils, leurs schémas et les situations auxquelles ils répondent.
- **Compléter la page Violet** : passer de deux conseils à une vraie série dès que ses guides sont vus.

## 2. Au retour devant le PC

- **Vérifier en vraie partie** que la pop-up s'affiche bien, au bon endroit et à la bonne taille.
- **Pop-up en deux temps** : la mort apparaît dans le journal du jeu ? Alors une première pop-up immédiate, puis
  l'explication 35 secondes plus tard. Il faut un fichier `console.log` d'une partie jouée avec `-condebug`.
- **Régler le nombre de pop-ups** selon le ressenti : toutes les morts, ou seulement les erreurs nettes.

## 3. Ensuite

- **Entraîner le jugement d'Unlock.** Chaque critère passe un examen avant de servir de reproche : les meilleurs joueurs font-ils
  vraiment moins souvent cette « erreur » ? On le choisit sur une moitié des parties, on le vérifie sur l'autre, et on le retire s'il échoue.
  Commencé pour les morts : « en infériorité » a échoué (plus fréquent chez les meilleurs) et a été remplacé. La nouvelle règle passe
  de peu sur 297 parties neuves (+10 % de morts évitables chez les moins bien classés). Reste à faire : l'améliorer.
  Examen passé aussi pour le reste, sur 363 parties. Caisses et jungle : les meilleurs en prennent presque deux fois plus à 9 min, mais à souls
  égales, cela n'explique pas une victoire. Combats manqués : même les meilleurs en manquent près d'un sur trois, donc un seul n'est plus reproché.
  Examen des déplacements et du rythme, sur 680 parties à douze joueurs. La vitesse et les slides séparent nettement les niveaux, mais entre
  deux équipes de même niveau ils ne disent pas qui gagne : ils sont montrés, pas reprochés. À avance égale, deux choses comptent :
  prendre une structure dans les 90 s après un combat gagné (cote x1,5 [1,2-2,0]) et jouer dans la moitié ennemie de 7 à 15 min (x1,26 [1,02-1,57]).
  Reste à faire : mesurer cette conversion partie par partie, et ce que font les meilleurs quand ils sont derrière.
  Puis comparer ses verdicts à l'avis du joueur sur ses propres morts, et à celui des coachs dans les vidéos d'analyse.
  Enfin, apprendre des meilleurs ce qu'ils font dans la même situation, au lieu d'écrire les règles à la main.
- **Une seule consigne en direct** : la page de la partie en cours donne jusqu'à trois ordres à la fois (reculer, acheter,
  frapper une structure). À vérifier en vraie partie, puis garder le plus utile et replier le reste.
- **Des concepts expliqués en 3D** : les trois lanes existent en 3D, de nuit (`lanes3d/`) et se filment aussi à hauteur de rue. Premier essai :
  « un sur le pont, un dessous ». Ensuite : de vrais personnages à la place des pantins, puis hauteur, angles de tir, murs et healing bats.
- **Des photos toutes récentes** : vérifiées à la minimap, elles montrent la carte « City Never Sleeps ». Il manque une image récente
  du Mid Boss et du bonus du pont.
- **Fiche par adversaire** : avant ou pendant la lane, quoi craindre de Haze, Seven ou Ivy, et quel objet y répond.
- **Bilan de lane à 9 minutes** : souls, sbires et morts face à tes deux adversaires directs, en une pop-up.
- **Achats** : signaler un objet qui manque face aux dégâts vraiment reçus dans la partie.
- **Comparer aux meilleurs** : tes chiffres de Paradox et Violet face à ceux des joueurs les mieux classés.
- **Étudier average** : ses vidéos YouTube (chaîne AVG) et les matchs de Cloud9 en tournoi sont dans la file. Pour ses
  streams Twitch, dans l'ordre : lui demander de les exporter sur YouTube (en public, Gemini ne lit rien d'autre) ;
  sinon, un dossier où déposer un extrait enregistré à la main, qu'Unlock ferait regarder. Pas de robot qui télécharge
  Twitch : ses conditions l'interdisent, et un seul stream userait plusieurs jours de quota gratuit.
  Avec son profil Steam, s'il est d'accord, Unlock pourrait aussi étudier ses parties automatiquement.
- **Étudier Lomein à l'image** : ses parties de Paradox sont suivies action par action, même sans commentaire. Quand
  plusieurs parties seront vues, garder ce qu'il refait à chaque fois : minute de départ de lane, trajets, ordre d'achat,
  moment d'entrée en combat. Une action vue une seule fois ne devient pas un conseil.
- **Mesurer les progrès** : une courbe de ton point faible semaine après semaine.

## 4. Plus ambitieux

- **Une vraie application Overwolf** : mort, vie et objets sans délai. Il faut l'accord d'Overwolf, et les positions
  resteraient en retard.
- **Revoir ses propres vidéos** : enregistrer ses morts avec la carte graphique et les faire commenter par Gemini, qui
  verrait la visée et les compétences ratées, invisibles dans les données.

## Ce qu'Unlock ne fera pas

- Montrer la position actuelle des ennemis, lire la mémoire du jeu ou le modifier.
- Coûter de l'argent.
