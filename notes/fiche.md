# La fiche du jeu

À lire avant chaque analyse, au moins le thème concerné. Écrit par `connaissances.py` : corriger `connaissances.json`, pas ce fichier.

Dernier patch lu : 2026-12-22. Raisons, limites et preuves : `connaissances.md`, en cherchant le nom entre crochets.
Tableaux : [héros](fiche/heros.md), [objets](fiche/objets.md), [lieux](fiche/lieux.md).

Un fait sans mention est sûr. Un avis ne prouve rien à lui seul, et une habitude mesurée n'est pas la preuve qu'elle fait gagner.

## Règles du jeu

### Minutages

- Les premiers camps de jungle apparaissent à 2:00. [camps-2-min]
- Les caisses apparaissent à 3:00. [caisses-3-min]
- Deux bridge buffs apparaissent à 5:00, un de chaque côté du mid, puis toutes les 5 minutes. [pont-5-min]
- Les Sinner's Sacrifice apparaissent à 8:00. [sinners-8-min]
- L'urne apparaît à 10:00 sur la lane jaune, puis toutes les 5 minutes en changeant de côté : jaune, verte, jaune. On la dépose de l'autre côté. [urne-10-min]
- Le premier Unstable Rift arrive vers 12:00, à une minute près. [rift-12-min]
- Les camps de jungle moyens apparaissent à 5:00. [camps-moyens-5-min]
- Une wave part toutes les 30 secondes en début de partie, la première à 0:00. [waves-30-s]
- Sous la mid lane, six grosses caisses et deux petites apparaissent à 10:00. [caisses-sous-mid]
- Un camp vidé revient en 4 min 40 s'il est moyen, en 5 min 20 s'il est gros. [camps-retour]
- Les gros camps de jungle apparaissent à 8:00. (probable) [gros-camps-8-min]

### Économie

- Un coup de poing sur un Sinner's Sacrifice te coûte 80 dégâts, plus 1 % de ta vie maximale. [sinner-80]
- Les souls des camps et des caisses tombent si tu meurs trop tôt. [souls-fraiches]
- Plus il y a de joueurs sur un kill, moins il rapporte : 125 % de sa valeur seul, 115 % en tout à deux, 85 % à trois, 50 % à six. [partage-kill]
- Une créature rapporte 43 souls dans un petit camp, 85 dans un moyen et 189 dans un gros, plus 1,5 % par minute. [camps-souls]
- Un sbire rapporte tout à un joueur seul, 54 % à chacun à deux, 36 % à chacun à trois. (probable) [sbires-partage]
- Un Guardian vaut 1 375 souls, un Walker 3 675, un Guardian de base 1 000 et un Shrine 2 000. (probable) [objectifs-souls]
- Les points de capacité arrivent à des souls fixes, comptées sur la richesse totale : le 8e à 6 600 (un sort au maximum), le 11e à 9 000 (un sort au maximum et deux améliorations d'un autre). [points-capacite]
- Un kill sans aide rapporte 125 % des souls ; la part de chacun baisse quand on est plus nombreux. (probable) [kill-seul-125]

### Lane

- Un soin volant (Healing Snack) rend 14 % de la vie maximale et revient en 2 minutes. [healing-bat]
- Une orbe de souls reste 18 secondes au sol en début de partie. [orbes-18-s]

### Farm

- Une grosse caisse (Tough Crate) rapporte le double d'une petite, et revient 2 min 45 après. [grosse-caisse-double]
- Les statues dorées donnent un petit bonus permanent, plus gros à partir de 10 puis de 30 minutes. [statues-permanentes]

### Objectifs

- Quand la première barre de vie du Patron tombe, ses défenseurs déjà morts reviennent 20 s plus tôt, mais jamais moins de 10 s après la fin de cette barre. Ceux qui meurent ensuite attendent le temps normal. [patron-midboss]
- Le Mid Boss mort laisse tomber trois cristaux de Rejuvenator, qui touchent le sol 6,5 secondes après. Chacun se casse d'un seul coup de mêlée chargé. [rejuvenator-trois]
- À partir de 10:00, les sbires font de plus en plus de dégâts aux structures : jusqu'à 25 % de plus à 30:00, sauf sur le Patron. (probable) [sbires-objectifs-10-min]
- Près d'un objectif qui tombe, 40 % de ses souls se partagent entre les joueurs présents, au lieu de 25 % avant le 29/11. [objectif-part-du-tueur]
- Une équipe commence avec 9 emplacements d'objets par joueur. Chaque Walker ennemi détruit en ajoute un à tous, jusqu'à 12 avec trois Walkers. [emplacements-walkers]
- Le Mid Boss revient 7 minutes après sa mort. [mid-boss-7-min]
- Un Rejuvenator dure 3 minutes et donne plus de vie aux sbires : 70 % avec un, 100 % avec deux, 130 % avec trois. (probable) [rejuvenator-3-min]
- Le Patron a deux barres de 12 000 points de vie, qui grandissent avec le temps. Il se soigne de 120 par seconde après 20 secondes sans être attaqué. (probable) [patron-vie]
- Le coup de pied du Walker revient toutes les 7 secondes et bloque environ 2 secondes ceux qui sont tout près. (probable) [walker-coup-de-pied]
- Sur sa deuxième barre de vie, le Patron prend 50 % de dégâts en moins si un défenseur est dans la fosse, et aucun dégât s'ils sont deux ou plus. (probable) [patron-defenseurs]
- Depuis le 30 novembre 2026, l'équipe en retard n'a plus de résistance en plus au Rift. [rift-sans-resistance]
- En portant l'Urn, on ne peut pas parer. (probable) [urn-pas-de-parade]
- Le Rift s'ouvre sur la lane jaune ou la verte : si l'heure est passée et qu'il n'est pas sur l'une, il est sur l'autre. (probable) [rift-jaune-ou-verte]

### Macro

- Après 10 minutes, un joueur plus riche que la moyenne de l'équipe ennemie met plus longtemps à revenir quand il meurt. [retour-plus-riche]
- Un héros repéré reste affiché 2 secondes sur la minimap ennemie après avoir disparu de la vue. (probable) [minimap-deux-secondes]
- Une wave gardée loin empêche la zipline ennemie d'avancer vers le milieu de la carte. (probable) [wave-zipline]

### Héros

- Drifter a la plus forte régénération de vie de départ : 3,5. [drifter-regen]
- L'ult de Seven (Storm Cloud) ne blesse pas un ennemi hors de sa vue. (probable) [seven-ult-vue]
- Time Wall de Paradox arrête les tirs ennemis et rend les tirs alliés plus rapides et plus forts ; les ennemis, eux, passent, ralentis. (probable) [time-wall-effet]
- Les sbires de mêlée cassent la peinture de Violet (Living Ink) qui leur barre la route : cinq coups, environ 6 secondes. (probable) [violet-peinture-sbires]
- Paradox court 25 % plus vite pendant qu'elle charge Kinetic Carbine, et plus encore avec la deuxième amélioration et du spirit. [carbine-vitesse]
- Vyper : un ennemi pétrifié par Petrifying Bola ne prend presque aucun dégât, mais Lethal Venom continue d'agir. (probable) [vyper-statue]
- Apollo : Riposte se déclenche sur les compétences, les objets et les mêlées, plus sur les balles. [apollo-riposte-declencheurs]
- Apollo : la cible de Itani Lo Sahn prend 70 % de dégâts en moins pendant l'ult. (probable) [apollo-ult-protege]
- Wraith : les cartes viennent d'un paquet qui contient deux cartes de chaque couleur, et les jokers sont tirés à part. (probable) [wraith-cartes-paquet]
- Wraith : le 26 novembre 2026, elle a perdu de la vitesse, et ses cartes viennent 20 % moins vite. [wraith-nerf-novembre]
- Viscous : The Cube arrête les balles et les projectiles, pas les effets de zone. (probable) [viscous-cube-zones]
- Lady Geist : depuis le 26 novembre 2026, Essence Bomb lui coûte 50 % de ses dégâts et met 0,8 seconde à exploser. [geist-bombe-novembre]
- Yamato : Power Slash fait 30 %, 50 % ou 100 % de ses dégâts selon la charge, sans palier entre eux. [yamato-power-slash-paliers]
- Yamato : depuis le 30 octobre 2026, son ult met 160 secondes à revenir au départ, 130 au deuxième point. [yamato-ult-160]
- McGinnis : ses tourelles visent en priorité le héros sur qui McGinnis tire. (probable) [mcginnis-tourelles-cible]
- Kelvin : les ults de Dynamo, Seven, Rem et Paige touchent à l'intérieur de son dôme. (probable) [kelvin-dome-traverse]
- Kelvin : depuis le 29 novembre 2026, Arctic Beam commence à 25 % de sa force et arrive au maximum en 2,5 secondes. [kelvin-rayon-novembre]
- Sinclair : depuis le 26 novembre 2026, Vexing Bolt n'est plus réduit contre les objectifs. [sinclair-bolt-objectifs]
- Sinclair : une ult copiée se lance dans les 9 secondes, donne 60 % de sa recharge et utilise les points de Sinclair. [sinclair-copie-regles]
- Victor : Aura of Suffering continue pendant Ethereal Shift. [victor-aura-ethereal]
- The Doorman : une porte reste ouverte au moins 8 secondes avant de pouvoir être fermée. [doorman-porte-8s]
- Graves : pendant un dash en l'air, elle tire sans consommer de balles. [graves-dash-air-balles]
- Graves : depuis le 26 novembre 2026, les ghouls font 25 % de dégâts en moins aux objectifs. (probable) [graves-ghouls-objectifs]
- Graves : la pierre tombale est toujours visible sur la minimap ennemie, et deux gros coups de poing la cassent. (probable) [graves-pierre-minimap]
- Deadman Danny : sous Slowing Hex ou Silence Wave, il ne peut plus plonger et explose en l'air, étourdi. [danny-slowing-hex]
- Deadman Danny : au deuxième point de Chimera Mk1, toucher un héros le soigne au lieu de lui coûter 10 % de sa vie. [danny-chimera-deux-points]
- Rem : chaque Pillow Toss qui touche enlève 5 secondes à la recharge des autres sorts, une fois par lancer. [rem-oreiller-recharge]
- Rem : un Lil Helper reste 50 secondes sur un sbire et 8 secondes sur un héros. [rem-helpers-duree]
- Rat King : avec Royal Pestments au troisième point, aucun coup ne dépasse 250 dégâts tant que l'armure tient. [ratking-250]
- Nurse Harrow perd 25 % de ses leeches à chaque mort. [harrow-leeches-mort]
- Nurse Harrow : depuis le 30 octobre 2026, Lurking Terrors au maximum réduit les dégâts de moitié au lieu de les annuler. [harrow-ult-moitie]
- Baba : depuis le 26 novembre 2026, une parade pendant Granny Long Legs l'étourdit comme les autres héros. (probable) [baba-parade]
- Baba : depuis le 29 novembre 2026, elle peut donner des coups de poing pendant Feed The Birds. (probable) [baba-ult-poing]
- Paradox : Pulse Grenade ne fait que la moitié de ses dégâts aux objectifs. (probable) [paradox-bombe-objectifs]
- Paradox : au troisième point, Paradoxical Swap prend tous les ennemis proches de la cible ; un lancer alternatif n'en prend qu'un. [paradox-swap-seul]
- Mirage : Traveler est annulé par les dégâts, un stun, une immobilisation ou Slowing Hex ; au troisième point, les dégâts ne l'annulent plus. [mirage-traveler-annule]
- Haze : chaque point de spirit ajoute une demi-balle au chargeur. [haze-spirit-balles]
- Depuis le 29 novembre 2026, les dégâts de tir de base ont augmenté de 4 %, sauf pour Haze, Holliday, Venator, Vindicta, Warden, Wraith, Vyper, Kelvin, Lady Geist, Abrams et Rat King. [tir-base-plus-4]
- Nurse Harrow commence la partie sans aucune récupération de vie, la seule dans ce cas ; les autres ont au moins 1. [nurse-harrow-sans-recuperation]
- Violet : Abstract Landscape s'arrête si elle meurt, même avec le Rejuvenator. [violet-ult-mort]
- Violet : on ne peut pas utiliser ses objets actifs pendant Still Life. (probable) [violet-still-life-objets]

### Objets

- Fortitude rend 2,25 % de la vie maximale par seconde après 10 secondes sans dégât. [fortitude]
- Du 22 au 25 décembre 2026, le Broker donnait des objets gratuits en partie normale et classée, à 7, 14, 21 et 28 minutes. (probable) [broker-fetes]
- Dispel Magic retire la Sticky Bomb de Bebop posée sur soi, comme la marque de Drifter. [dispel-sticky-bomb]
- McGinnis : Healing Tempo accélère aussi les tourelles placées dans son soin. (probable) [mcginnis-healing-tempo]
- Recharging Rush rend une charge à chaque compétence à charges après 200 dégâts de tir en 3,5 secondes, toutes les 25 secondes. [holliday-recharging-rush]

## Vu dans les parties

### Économie

- Après 9 min, les Eternus gardent un peu moins de souls sans les dépenser que les Emissary et Oracle (14 % de leur richesse contre 16) et en perdent moins à chaque mort (238 contre 285). (probable) [souls-non-depensees]

### Lane

- À 9 min, les duos qui affrontent Pocket, Venator ou Silver ont le plus de retard ; ceux qui affrontent Kelvin ou Lady Geist ont le plus d'avance. (probable) [duels-de-lane]
- Grey Talon : sa lane est difficile contre Warden, Rem et Billy. (probable) [grey-talon-lanes]
- Environ 90 % des morts en lane causées par un joueur d'une autre lane arrivent après 5:00, et près de 4 sur 10 viennent d'un joueur passé près d'un bonus du pont la minute d'avant. (probable) [lane-ganks-apres-5min]
- Morts par lane : environ 1,3 à bas rang, 1,65 en Eternus, 1 entre équipes pros. L'écart vient des joueurs qui arrivent d'une autre lane. (probable) [lane-morts-par-rang]
- En lane, un combat sans son allié va avec six fois plus de risque de mourir face à un ennemi de plus, et dépasser sa wave avec trois fois plus. (probable) [lane-seul-ou-trop-loin]
- En Eternus, chaque mort en lane va avec environ 600 souls de moins à 9 minutes. (probable) [lane-prix-mort]
- L'équipe qui gagne la phase de lane gagne environ 60 % des parties, 65 % en Eternus. (probable) [lane-gagnee-victoire]

### Farm

- Au mid, la boucle de caisses derrière son Guardian rapporte environ 200 souls en 12 secondes avant 10 minutes. (probable) [boucle-mid]
- De 3 à 10 minutes, Hidden King prend plus de caisses chez l'ennemi qu'Archmother : 17 % de ses souls de caisses contre 11 %. (probable) [vol-de-caisses]
- Les Eternus prennent d'abord le petit camp de leur lane : de 2 à 5 min, un joueur de mid sur trois ne le prend pas, contre 45 à 76 % sur les side lanes. De 5 à 9 min, ils prennent environ 2 camps, surtout après une wave. (probable) [camps-eternus]

### Objectifs

- L'équipe qui n'a pas tué le Mid Boss prend quand même 17 % des Rejuvenators, et moins souvent quand ses joueurs sont morts. (probable) [rejuvenator-vole]

### Macro

- Se battre à moins nombreux est courant, même au plus haut niveau : ce n'est pas une erreur en soi. (probable) [a-moins-nombreux]
- Temps de retour après une mort : environ 8 s à 5 min, 18 s à 10, 39 s à 20 et 70 s à 30. [temps-retour]
- Après une wave, un camp ou un combat, les Violet Eternus font les mêmes choix que les Emissary et Oracle, mais elles vont plus vite. (déduit) [decisions-simples]
- Farmer ou pousser n'est pas un choix de style : les très bons poussent la wave, prennent un camp tout près, puis reviennent à la wave suivante. (probable) [wave-puis-camp]
- Accroupi pressé juste après un dash au sol donne presque toujours un slide ; à la marche, environ un appui sur trois ne donne rien. (probable) [slide-vitesse]
- Les Violet Eternus, comme les Emissary et Oracle, slident après environ 85 % de leurs dash au sol ; les Eternus sautent plus souvent pendant leurs dash. (déduit) [slide-eternus]
- Avancer seul chez l'ennemi est aussi fréquent chez les Eternus que chez les débutants, mais ils y restent moins longtemps et avec un allié moins loin. (probable) [seul-chez-eux-duree]
- Un combat contre des ennemis au moins 25 % plus riches se perd presque toujours, à tous les niveaux, même à nombre et à vies égaux. (probable) [combat-plus-riches]
- Rejoindre un combat à 40-90 m, déjà commencé par la mort d'un allié, ne rapporte en moyenne ni kill ni souls de plus que ne pas y aller, même quand il est jouable. (probable) [combat-proche-rejoindre]
- L'équipe qui prend le premier Walker de la partie gagne 67 % du temps si c'est celui du mid, 61 % si c'est un autre. (probable) [macro-walker-du-mid]
- À très haut niveau, quand il reste un seul Walker à l'ennemi, l'équipe qui prend le Rejuvenator fait tomber ce Walker dans 66 % des cas pendant le bonus, et un Shrine dans 54 %. (probable) [rejuvenator-ce-qui-tombe]

### Héros

- Haze et Venator mettent plus de la moitié de leurs souls d'objets dans l'arme (53 %) ; Paradox 36 % et Violet 14 %, qui en met 59 % dans le spirit. (probable) [heros-arme-spirit]
- Haze : la plupart des très bons joueurs montent Sleep Dagger au maximum avant Fixation. (probable) [haze-dagger-max]
- Lash se joue de deux façons à très haut rang : à l'arme ou au spirit. (probable) [lash-deux-builds]
- Shiv : Serrated Knives se monte au maximum en premier, puis c'est son moment le plus fort. (probable) [shiv-couteaux-max]
- Seven : Power Surge se monte au maximum en premier. (probable) [seven-power-surge-max]
- Silver : Lycan Curse se monte au maximum en premier. (probable) [silver-lycan-curse-max]
- Infernus : aucun ordre de compétences ne s'impose après le premier point dans Afterburn. (contesté) [infernus-ordre-competences]
- Mina : Rake se monte au maximum en premier. (probable) [mina-rake-max]
- Mina : ceux qui gagnent le plus prennent plus de camps chez l'ennemi et rentrent moins à la base. (probable) [mina-camps-ennemis]
- Violet : autour de Still Life, les Eternus lancent Living Ink avant et après. Flow State avant puis après Still Life ne se voit presque jamais. (probable) [violet-enchainement]
- Pocket : les parties où Barrage est monté au maximum en premier sont plus souvent gagnées que celles avec Flying Cloak. (probable) [pocket-barrage-max]
- Mo & Krill : ceux qui gagnent le plus meurent moins et restent dans les combats qui s'enchaînent. (probable) [mo-krill-moins-de-morts]
- L'ordre des sorts dépend du build : toujours dire pour quel build il vaut. (probable) [ordre-sorts-build]
- Violet : à très haut rang, 76 % débloquent Living Ink en premier, 16 % Still Life. (probable) [violet-premier-sort]
- Paradox : à très haut rang, presque tous débloquent Pulse Grenade, puis Kinetic Carbine, puis Time Wall (97 %). [paradox-ordre-sorts]

### Objets

- Melee Lifesteal est un objet courant sur Drifter (80 %), pas sur Infernus (0 %). [drifter-melee-lifesteal]
- Kinetic Dash est un objet courant sur Nurse Harrow (85 %), rare sur Haze (5 %) et jamais acheté sur Paradox. [kdash-harrow]
- Armor Piercer n'est presque jamais acheté sur Paradox (0,2 %) ; il l'est parfois sur Haze (11 %). [paradox-armor-piercer]
- Objets très achetés sur Paradox : Battle Vest, Restorative Shot, Tankbuster, High-Velocity Rounds, Sharpshooter, Long Range, Express Shot. [paradox-base]
- Sur Violet, Spirit Resilience est l'objet de défense adapté le plus acheté parmi Spirit Resilience, Counterspell, Dispel Magic et Metal Skin ; Counterspell monte contre Lash, Dispel Magic contre Infernus et Shiv. (probable) [violet-counters]
- Haze : Bullet Resist Shredder fait un peu mieux que les autres objets à 1600 achetés au même moment. (probable) [haze-bullet-resist-shredder]
- Shiv : Radiant Regeneration n'est plus un bon achat depuis le patch du 30 octobre 2026. (probable) [shiv-radiant-regeneration]
- Shiv : Close Quarters puis Battle Vest est le début d'arme le plus courant chez les spécialistes. (probable) [shiv-close-quarters]
- Vindicta : Titanic Magazine gagne un peu plus que les objets du même prix. (probable) [vindicta-titanic-magazine]
- Abrams : Superior Duration gagne plus que les objets du même prix. (probable) [abrams-superior-duration]
- Warden : Spiritual Overflow gagne un peu plus que les objets à 6 400 achetés au même moment. (probable) [warden-spiritual-overflow]
- Venator : Berserker gagne plus que les objets du même prix. (probable) [venator-berserker]
- Peu d'objets changent vraiment de valeur selon l'ennemi : 24 couples nets sur 6 459. Metal Skin gagne 2 à 3 points contre Haze et Silver, et en perd autant contre Pocket et Lady Geist ; Debuff Reducer gagne 1 point contre Lash, Seven, Apollo et Lady Geist, et en perd 1 contre Wraith, Mina, Victor et Grey Talon. (probable) [objets-selon-ennemi]
- Vyper : les spécialistes prennent Stamina Mastery deux fois plus souvent. (probable) [vyper-stamina-mastery]
- Bebop : à très haut rang, presque personne n'achète le spirit de base, et ces objets gagnent moins. (probable) [bebop-pas-spirit]
- Abrams : Berserker gagne plus que les objets du même prix. (probable) [abrams-berserker]
- Haze : ceux qui achètent Extra Spirit gagnent un peu plus que ceux qui prennent un autre objet du même prix au même moment. (probable) [haze-extra-spirit]
- Haze : ceux qui achètent Silencer gagnent plus que ceux qui prennent un autre objet du même prix au même moment. (probable) [haze-silencer]

## Avis de bons joueurs et déductions

### Lane

- Frapper les sbires à la mêlée coûte souvent de la vie : on s'approche et l'ennemi répond. (probable) [melee-sbires]
- Au mid, un joueur sur le pont et un dessous pendant les deux premières minutes. (probable) [mid-pont]
- Pousser la wave dès qu'elle arrive laisse ensuite le choix : caisses, structure, combat ou camp ennemi. (probable) [wave-des-son-arrivee]
- En lane, deux mêlées légères de suite passent souvent avant que l'adversaire pense à parer. (probable) [deux-melees-legeres]

### Objectifs

- Très en retard, on peut laisser le premier Rift et prendre un Walker de l'autre côté ; le deuxième, presque jamais. (probable, à revérifier) [premier-rift]

### Macro

- À moins de 40 % de vie et hors de danger, mieux vaut rentrer à la base que repartir se battre. (probable) [vie-basse-rentrer]
- Une fois la wave poussée, prendre le choix le plus agressif qui reste possible : le Guardian ou les caisses ennemies plutôt que son propre côté. (probable) [option-agressive]
- Avec un Rejuvenator, attaquer la base peut être plus facile que de prendre le dernier Walker. (probable) [base-ou-dernier-walker]
- Un carry gagne plus à pousser les lanes de côté qu'à se battre au milieu, jusqu'à 18 à 25 min. (probable) [carry-lanes-de-cote]
- Après être allé aider une autre lane, revenir vite à deux joueurs par lane. (probable) [macro-revenir-2-2-2]
- La wave du mid décide si on peut entrer dans la jungle ennemie : poussée vers eux, on peut ; poussée vers soi, non. (probable) [macro-wave-du-mid]
- En avance mais avec le risque de se faire voler le Rejuvenator, on peut commencer le Mid Boss pour attirer l'ennemi, puis sortir de la fosse et attaquer le premier qui arrive. (probable) [mid-boss-appat]
- Guardian perdu : le Sinner's Sacrifice et les camps les plus proches de l'ennemi sont à prendre en premier, car ce sont ceux qu'il vient voler. (probable) [side-lane-souls-seul]
- Paradox pousse mal une side lane seule : elle est facile à tuer et a besoin d'au moins un allié. (probable) [paradox-side-lane]

### Héros

- Silver est très forte en lane. (probable, à revérifier) [silver-lane]
- Billy est faible en début de lane quand l'ennemi le tient à distance : il peine à venir jusqu'à la wave. (probable) [billy-lane]
- Venator : le Guardian ne compterait pas comme un mur pour le stun de Gutshot. (contesté) [venator-guardian-mur]
- Venator : les joueurs ne sont pas d'accord sur Hex-Lined Snap Trap. (contesté) [venator-piege]
- Yamato : les bons joueurs ne sont pas d'accord sur le build Power Slash. (contesté) [yamato-build]
- Holliday : astro préfère le build spirit depuis les baisses de novembre, Lomein joue presque toujours le build de tir. (contesté) [holliday-spirit-ou-tir]
- The Doorman : chariot puis porte, ou porte puis chariot, les avis diffèrent. (contesté) [doorman-chariot-ou-porte]
- Rem en build de tir : les avis diffèrent. (contesté) [rem-tir]
- Contre Rat King : ne pas lui tirer dessus pendant que son armure est active. (probable) [ratking-ne-pas-tirer]
- Solomon a du mal contre les héros qui volent, comme Mina, Grey Talon ou Celeste. (probable) [solomon-heros-volants]
- Mirage pèse surtout au début et au milieu de partie : Dispel Magic enlève ses marques et ses scarabées. (probable) [mirage-dispel]

### Objets

- En fin de partie, Paradox peut passer aux bombes avec Escalating Exposure et Echo Shard ensemble. (probable) [paradox-bombes]
- Warp Stone donne à Paradox la fuite qui lui manque. (probable) [paradox-warp-stone]
- Metal Skin aide Paradox contre une équipe qui fait surtout des dégâts d'arme. (probable, à revérifier) [metal-skin]
- Haze : Active Reload est conseillé par Parzelion, mais ceux qui l'achètent gagnent un peu moins. (contesté) [haze-active-reload]
- Lash en build spirit : Magic Carpet fait mieux que Boundless Spirit. (probable) [lash-magic-carpet]
- Shiv : pour se soigner en lane, Restorative Shot plutôt que Mystic Regeneration. (probable) [shiv-soin-lane]
- Haze : Ricochet acheté tôt sert à farmer, pas à chercher des kills. (probable) [haze-ricochet]
- Haze en avance peut retarder ses objets verts, et souvent se passer de Fortitude. (probable) [haze-objets-verts-tard]
- Lash en build spirit : Spirit Burn passe avant Boundless Spirit. (probable) [lash-spirit-burn]
- Lash : Rapid Recharge est déconseillé en build spirit par AShires, mais ceux qui l'achètent gagnent plus. (contesté) [lash-rapid-recharge]
- Shiv : Enduring Speed tôt, puis Juggernaut, pour qui se déplace surtout à pied. (probable) [shiv-enduring-speed]
- Silver : Bullet Resist Shredder passe avant Slowing Hex dans la plupart des parties. (probable) [silver-bullet-resist-shredder]
- Seven : Indomitable est un bon achat à 6 400 contre les stuns. (probable) [seven-indomitable]
- Billy : Slowing Hex est aimé par Adam, mais ne ressort pas dans les chiffres. (contesté) [billy-slowing-hex]
- Cultist Sacrifice sur Seven et Billy : conseillé par les spécialistes, les chiffres se contredisent. (contesté) [cultist-sacrifice-seven-billy]
- Vindicta : Rapid Recharge reste dans la plupart des builds, mais Cashcoryy l'a testé sans et les chiffres sont mauvais. (contesté) [vindicta-rapid-recharge]
- Drifter : Spirit Snatch est le palier de Tinjus, mais les chiffres sont mauvais. (contesté) [drifter-spirit-snatch]
- Venator : Cultist Sacrifice est pris par presque tous, mais les mesures se contredisent. (contesté) [venator-cultist-sacrifice]
- Dynamo : acheter Refresher très tôt n'est pas soutenu par les chiffres. (contesté) [dynamo-refresher]
- Vyper : les meilleurs ne sont pas d'accord sur Mercurial Magnum. (contesté) [vyper-mercurial-magnum]
- Paige : Vortex Web est aimé des guides, mais ses chiffres sont mauvais. (contesté) [paige-vortex-web]
- Mo & Krill : Quicksilver Reload est pris par 9 joueurs sur 10, mais ses chiffres se contredisent. (contesté) [mo-krill-quicksilver]
- Pocket : Cultist Sacrifice est pris par presque tous, mais ses chiffres sont mauvais. (contesté) [pocket-cultist-sacrifice]
- Abrams : trois guides mettent Hunter's Aura parmi ses meilleurs objets, mais ses chiffres sont un peu en dessous. (contesté) [abrams-hunters-aura]
- Vindicta : Cashcoryy fait un build autour de Spirit Burn, mais les chiffres se contredisent. (contesté) [vindicta-spirit-burn]
- Wraith : Capacitor est aimé des joueurs, mais ses chiffres sont mauvais. (contesté) [wraith-capacitor]
- Viscous : Rescue Beam est conseillé pour aider l'équipe, mais ses chiffres sont mauvais. (contesté) [viscous-rescue-beam]
- Celeste : Spellslinger est dans le build de pinnkpawz (2e en Amérique), mais les mesures se contredisent. (contesté) [celeste-spellslinger]
- Celeste : elle devient forte vers 4 800 souls d'objets spirit, avec Light Eater au maximum. (probable) [celeste-vert-d-abord]
- Ivy : Capacitor est pris par des spécialistes, mais ses chiffres sont mauvais. (contesté) [ivy-capacitor]
- Ivy : Healing Nova est conseillé avec Kudzu Connection, mais ses chiffres sont mauvais. (contesté) [ivy-healing-nova]
- Ivy : Vortex Web est aimé pour garder les ennemis dans les ronces, mais ses chiffres se contredisent. (contesté) [ivy-vortex-web]
- Grey Talon : Boundless Spirit est pris dans 7 parties sur 10, mais il perd face aux objets du même prix. (contesté) [grey-talon-boundless]
- Lady Geist : Mystic Reverb est pris dans 3 parties sur 4, mais il perd face aux objets du même prix. (contesté) [geist-mystic-reverb]
- Lady Geist : Arcane Surge est conseillé tôt, mais ses chiffres sont mauvais. (contesté) [geist-arcane-surge]
- Lady Geist : Warp Stone sert à s'approcher pour Soul Exchange ou à fuir, mais les mesures ne sont pas d'accord à très haut rang. (contesté) [geist-warp-stone]
- Yamato : Berserker a de très bons chiffres avec un build de tir et de mêlée. (probable) [yamato-berserker]
- Yamato : Refresher après l'ult est aimé des spécialistes, mais les mesures se contredisent. (contesté) [yamato-refresher]
- McGinnis : Titanic Magazine tôt en lane est aimé de deux spécialistes, mais ses chiffres sont mauvais. (contesté) [mcginnis-titanic]
- Holliday : Slowing Hex, Counterspell, Sharpshooter et Stamina Mastery sont conseillés, mais leurs chiffres sont mauvais ou nuls. (contesté) [holliday-objets-contestes]
- Kelvin : Slowing Hex, Escalating Exposure, Suppressor et Trophy Collector sont conseillés, mais leurs chiffres sont mauvais ou nuls. (contesté) [kelvin-objets-contestes]
- Sinclair : Rapid Recharge est conseillé par les spécialistes, mais ses chiffres sont mauvais. (contesté) [sinclair-objets-contestes]
- Victor : Infuser est aimé de plusieurs joueurs, mais ses chiffres sont mauvais. (contesté) [victor-infuser]
- The Doorman : Vortex Web, Slowing Hex et Fortitude sont conseillés, mais leurs chiffres sont mauvais ou nuls. (contesté) [doorman-objets-contestes]
- Graves : Echo Shard et Capacitor sont conseillés, mais leurs chiffres sont mauvais. (contesté) [graves-objets-contestes]
- Deadman Danny : Toxic Bullets divise les spécialistes. (contesté) [danny-toxic-bullets]
- Rem : Cursed Relic est conseillé, mais ses chiffres sont mauvais. (contesté) [rem-objets-contestes]
- Rat King : Cultist Sacrifice est conseillé par Paz, mais ses chiffres sont mauvais. (contesté) [ratking-objets-contestes]
- Solomon : Superior Cooldown et Guardian Ward sont conseillés, sans que les chiffres le montrent. (contesté) [solomon-objets-contestes]
- Nurse Harrow : Titanic Magazine et Toxic Bullets sont conseillés, mais leurs chiffres sont un peu mauvais. (contesté) [harrow-objets-contestes]
- Baba : Rapid Recharge est conseillé par Metro et Paz, mais ses chiffres sont mauvais. (contesté) [baba-objets-contestes]
- Mirage : Mystic Regeneration, Ricochet et Enchanter's Emblem sont conseillés, sans que les chiffres le montrent. (contesté) [mirage-objets-contestes]
- Haze : Capacitor est très conseillé après Sleep Dagger, mais ceux qui l'achètent gagnent moins. (contesté) [haze-capacitor]
- En avance, acheter plutôt de la défense ; en retard, plutôt des dégâts. (probable) [defense-quand-devant]
- Violet : Arctic Blast est très aimé de Paz, mais ceux qui l'achètent gagnent moins. (contesté) [violet-arctic-blast]
