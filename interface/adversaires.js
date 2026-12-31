// Les camps que prennent les Eternus, et ce que change chaque adversaire. Chiffres faits par des scripts à part (deadlock-api, décembre 2026).
// Dans ADVERSAIRES : cd = recharge de départ de clef ; degats = [balles, compétences, mêlée] en % avant 9 min ; mesures = points de victoire de plus ou de moins que d'habitude ; habitude et lane = combien de fois plus acheté contre lui.
// LIEUX_CAMPS : [x, y, genre, hauteur en mètres, deux camps superposés]. CAMPS : par moment, [camps par joueur, [lieu, joueurs sur 100]…]. AVANT_CAMP : [camp, wave, combat, trajet, base] en %, dans les 25 s d'avant.
const LIEUX_CAMPS = [[0.3457, 0.5586, "moyen", 7], [0.1667, 0.5595, "petit", 7], [0.869, 0.6064, "moyen", 7], [0.7202, 0.3266, "moyen", 24], [0.7932, 0.4552, "petit", 7], [0.1299, 0.4051, "moyen", 7], [0.2664, 0.5316, "moyen", -3], [0.2917, 0.381, "moyen", 7], [0.7083, 0.5893, "moyen", 7], [0.5893, 0.6622, "moyen", 10], [0.7649, 0.5804, "moyen", 24], [0.2351, 0.4226, "moyen", 24], [0.244, 0.6711, "moyen", 10], [0.7708, 0.3147, "moyen", 10], [0.7932, 0.3973, "moyen", 25], [0.2292, 0.6116, "moyen", 28], [0.4397, 0.4568, "petit", 10], [0.5655, 0.5461, "petit", 10], [0.6112, 0.6298, "gros", 10], [0.4107, 0.5402, "moyen", 7], [0.5908, 0.4613, "moyen", 7], [0.872, 0.7202, "moyen", 10], [0.3869, 0.381, "moyen", -1], [0.6771, 0.3278, "moyen", 11, 1]];
const CAMPS = {
  "hk-jaune": [[0.7, [1, 55]], [2.2, [1, 51], [6, 22], [15, 16], [12, 15], [11, 12]], [4.1, [1, 33], [17, 26], [6, 25], [0, 24], [15, 20]], [5.4, [17, 35], [8, 26], [0, 26], [1, 24], [6, 23]]],
  "hk-bleue": [[1.1, [17, 67], [16, 12]], [1.9, [17, 45], [19, 22], [0, 12]], [3.7, [17, 36], [0, 23], [8, 22], [18, 18], [6, 16]], [4.7, [17, 35], [8, 24], [0, 23], [18, 20], [9, 18]]],
  "hk-verte": [[0.4, [4, 30]], [2.1, [2, 41], [10, 32], [4, 21], [8, 19], [21, 14]], [3.9, [8, 31], [10, 30], [17, 27], [2, 20], [18, 18]], [5.3, [17, 34], [8, 27], [0, 26], [10, 22], [18, 21]]],
  "ar-jaune": [[0.3, [1, 24]], [2.1, [5, 43], [11, 33], [7, 19], [1, 16], [6, 14]], [3.8, [16, 27], [11, 27], [22, 24], [7, 23], [4, 18]], [5.2, [16, 38], [22, 31], [23, 31], [4, 23], [3, 20]]],
  "ar-bleue": [[1.1, [16, 66], [17, 13]], [1.9, [16, 48], [20, 21], [22, 12], [4, 9]], [3.6, [16, 34], [22, 23], [4, 21], [23, 20], [3, 15]], [5.0, [16, 38], [23, 30], [22, 27], [4, 25], [3, 22]]],
  "ar-verte": [[0.7, [4, 51]], [2.3, [4, 49], [14, 25], [13, 14], [10, 10], [23, 10]], [4.2, [4, 34], [23, 30], [3, 26], [16, 24], [14, 23]], [5.1, [16, 35], [23, 33], [22, 28], [4, 25], [3, 22]]],
};
const AVANT_CAMP = [[3, 26, 57, 11, 4], [26, 30, 24, 13, 7], [39, 24, 15, 14, 8], [41, 19, 16, 15, 9]];
const ADVERSAIRES = [
  {nom: "Abrams", clef: "Shoulder Charge", cd: 33, danger: "Shoulder Charge t'emporte, et te stun si tu finis contre un mur. De près, Siphon Life soigne Abrams sur ta vie.", fais: "Reste loin des murs et tire à distance.", degats: [43, 18, 40], fort: "Siphon Life", habitude: [["Rebuttal", 1.64]], lane: [["Rebuttal", 4.04], ["Healbane", 1.28]]},
  {nom: "Apollo", clef: "Flawless Advance", cd: 30, danger: "Flawless Advance enchaîne plusieurs fentes vers toi. Riposte renvoie tes compétences et ta mêlée.", fais: "Pendant Riposte, continue à tirer : seules les compétences et la mêlée sont renvoyées.", degats: [15, 78, 7], fort: "Flawless Advance", mesures: [["Debuff Reducer", 1.3]], habitude: [["Slowing Hex", 1.33]], lane: [["Slowing Hex", 2.33]]},
  {nom: "Baba", clef: "Baba's Brew", cd: 28, danger: "Baba's Brew change tout seul : un bouclier, un silence ou une brûlure. Granny Long Legs donne de la vitesse et un coup de pied qui repousse.", fais: "Sors de la zone de thé, surtout si tu comptes sur tes compétences.", degats: [14, 74, 12], fort: "Threadsap", habitude: [["Rebuttal", 1.74]]},
  {nom: "Bebop", clef: "Grapple Arm", cd: 23, danger: "Grapple Arm t'attrape de loin et te ramène, puis viennent Exploding Uppercut et Sticky Bomb.", fais: "Le bras attrape le premier personnage touché : garde des sbires ou un mur entre vous.", degats: [34, 41, 25], fort: "Sticky Bomb", habitude: [["Rescue Beam", 1.21]]},
  {nom: "Billy", clef: "Rising Ram", cd: 32, danger: "Rising Ram te percute et vous envoie en l'air. Bashdown attire ceux qui sont près, puis les soulève.", fais: "Garde de la distance : la mêlée fait une grande part de ses dégâts en lane.", degats: [39, 22, 40], fort: "Bashdown", habitude: [["Rebuttal", 1.83]], lane: [["Rebuttal", 5.15]]},
  {nom: "Calico", clef: "Leaping Slash", cd: 13, danger: "Gloom Bombs puis Leaping Slash : beaucoup de dégâts d'un coup, et Leaping Slash soigne Calico s'il touche un héros.", fais: "Sors des bombes avant qu'elles explosent. Tire sur Ava, sa forme de chat : cela lui enlève sa vitesse.", degats: [28, 34, 38], fort: "Leaping Slash", habitude: [["Rebuttal", 1.51]], lane: [["Rebuttal", 3.26]]},
  {nom: "Celeste", clef: "Dazzling Trick", cd: 38, danger: "Light Eater te marque : ses tirs te font plus mal et soignent Celeste. Radiant Daggers tombe du ciel après un court délai.", fais: "Casser son bouclier de près te rend muet un instant : finis-le de loin.", degats: [32, 56, 13], fort: "Radiant Daggers"},
  {nom: "Deadman Danny", clef: "Chimera Mk1", cd: 21, danger: "Strix Salvo pose des missiles au sol, qui explosent quand tu passes et te marquent. Jettison Fuel fait mal de près.", fais: "Ne traverse pas la ligne de missiles. Après un long vol, son jetpack surchauffe et redescend.", degats: [48, 50, 2], fort: "Strix Salvo", habitude: [["Knockdown", 1.37], ["Phantom Strike", 1.31]]},
  {nom: "Drifter", clef: "Stalker's Mark", cd: 26, danger: "Stalker's Mark te fait saigner, puis permet à Drifter d'apparaître derrière toi. Bloodscent augmente ses dégâts si tu es seul.", fais: "Reste près de ton allié de lane. Marqué, attends-toi à son arrivée dans ton dos.", degats: [39, 36, 24], fort: "Rend"},
  {nom: "Dynamo", clef: "Kinetic Pulse", cd: 26, danger: "Kinetic Pulse avance au sol et te soulève : tu es facile à toucher en l'air.", fais: "Rejuvenating Aurora soigne les deux adversaires : n'attaque pas un duo qui se soigne sans pouvoir finir.", degats: [44, 45, 11], fort: "Kinetic Pulse", habitude: [["Unstoppable", 1.4], ["Sharpshooter", 1.25], ["Long Range", 1.26]]},
  {nom: "Graves", clef: "Grasping Hands", cd: 34, danger: "Grasping Hands dresse une ligne de mains qui t'immobilise. Les Deadheads de Jar of Dead te tapent pendant ce temps.", fais: "Contourne la ligne au lieu de la traverser. Les sbires morts remplissent le bocal : attends-toi aux Deadheads après une grosse wave.", degats: [38, 50, 12], fort: "Jar of Dead"},
  {nom: "Grey Talon", clef: "Rain of Arrows", cd: 25, danger: "Charged Shot traverse tout, sbires compris. Rain of Arrows met Grey Talon en l'air, avec plus de dégâts.", fais: "Un mur te protège, pas les sbires. Approche : c'est un héros de longue portée.", degats: [40, 55, 4], fort: "Charged Shot", mesures: [["Debuff Reducer", -1.1]], habitude: [["Spellbreaker", 1.57], ["Phantom Strike", 1.24]], lane: [["Enchanter's Emblem", 1.25]]},
  {nom: "Haze", clef: "Sleep Dagger", cd: 30, danger: "Sleep Dagger t'endort. Puis chaque balle qui touche fait un peu plus mal que la précédente (Fixation).", fais: "Coupe la ligne de tir dès les premières balles. De près, tu vois Haze même invisible.", degats: [63, 29, 8], fort: "Fixation", mesures: [["Metal Skin", 2.3]], habitude: [["Plated Armor", 1.44], ["Rusted Barrel", 1.35]], lane: [["Rusted Barrel", 2.8]]},
  {nom: "Holliday", clef: "Crackshot", cd: 20, danger: "Powder Keg explose et te soulève. Crackshot ajoute des dégâts au headshot et te ralentit, même de loin.", fais: "Écarte-toi du tonneau tout de suite, ou tire dessus quand Holliday est à côté.", degats: [51, 39, 9], fort: "Powder Keg", habitude: [["Rescue Beam", 1.26]]},
  {nom: "Infernus", clef: "Flame Dash", cd: 38, danger: "Les balles d'Infernus te mettent en feu (Afterburn), et ses compétences prolongent la brûlure.", fais: "Évite les longs échanges : pars dès que tu brûles, et ne cours pas dans la traînée de Flame Dash.", degats: [33, 61, 6], fort: "Afterburn", habitude: [["Dispel Magic", 1.37], ["Plated Armor", 1.3]], lane: [["Rusted Barrel", 1.88]]},
  {nom: "Ivy", clef: "Stone Form", cd: 40, danger: "Stone Form tombe sur toi et te stun, puis soigne Ivy. Entangling Thorns te ralentit dans une zone.", fais: "Bouge quand Ivy est au-dessus de toi. Kudzu Connection demande de voir l'allié : sépare-les avec un mur.", degats: [52, 35, 13], fort: "Air Drop"},
  {nom: "Kelvin", clef: "Arctic Beam", cd: 29, danger: "Frost Grenade ralentit et fait mal. Arctic Beam ralentit de plus en plus, et fait plus mal si tu restes dedans.", fais: "Coupe la ligne de vue dès le début du rayon : Kelvin se déplace lentement en le tirant.", degats: [36, 52, 12], fort: "Frost Grenade"},
  {nom: "Lady Geist", clef: "Life Drain", cd: 34, danger: "Essence Bomb explose après un court délai. Malice te ralentit et augmente les dégâts que tu prends. Life Drain soigne Lady Geist sur toi.", fais: "Ses compétences lui coûtent de la vie : attaque juste après une bombe ratée. Un mur coupe Life Drain.", degats: [29, 63, 8], fort: "Essence Bomb", mesures: [["Debuff Reducer", 1.0], ["Metal Skin", -2.8]], habitude: [["Spellbreaker", 1.52]], lane: [["Enchanter's Emblem", 1.23], ["Healbane", 1.31]]},
  {nom: "Lash", clef: "Grapple", cd: 35, danger: "Lash prend de la hauteur avec Grapple, puis plonge avec Ground Strike. Flog soigne Lash quand il te touche.", fais: "Lève la tête, et écarte-toi au moment du plongeon. Sous un toit, Lash a moins de place.", degats: [36, 57, 7], fort: "Ground Strike", mesures: [["Spellbreaker", 1.1], ["Debuff Reducer", 1.0], ["Transcendent Cooldown", 0.9], ["Counterspell", 0.7], ["Arctic Blast", -1.0]], habitude: [["Knockdown", 1.28]]},
  {nom: "McGinnis", clef: "Spectral Wall", cd: 50, danger: "Les tourelles (Mini Turret) tirent seules. Spectral Wall coupe le passage en deux, souvent derrière toi.", fais: "N'attaque pas près d'une tourelle : détruis-la, ou attends qu'elle disparaisse.", degats: [44, 50, 6], fort: "Mini Turret", habitude: [["Witchmail", 1.25]]},
  {nom: "Mina", clef: "Sanguine Retreat", cd: 32, danger: "Rake fait plus mal quand il te manque de la vie. Les compétences remplissent Love Bites, une grosse morsure.", fais: "Reste haut en vie. Sanguine Retreat est sa fuite : attaque quand elle vient de servir.", degats: [20, 76, 4], fort: "Love Bites", mesures: [["Debuff Reducer", -1.0]], habitude: [["Slowing Hex", 1.31], ["Spellbreaker", 1.23]], lane: [["Slowing Hex", 2.5], ["Enchanter's Emblem", 1.23]]},
  {nom: "Mirage", clef: "Dust Devil", cd: 36, danger: "Les balles posent des marques (Djinn's Mark) : chaque marque ajoutée double les dégâts. Dust Devil te soulève.", fais: "Sors de sa vue avant que les marques s'accumulent. Fire Scarabs réduit tes dégâts : évite de te battre à ce moment.", degats: [41, 52, 7], fort: "Djinn's Mark", habitude: [["Dispel Magic", 1.32]]},
  {nom: "Mo & Krill", clef: "Burrow", cd: 40, danger: "Burrow approche sous terre et te soulève à la sortie. Scorn fait mal autour de lui et soigne Mo & Krill.", fais: "Tire sur le tas de terre : les dégâts ralentissent Burrow. Ensuite, recule plutôt que de rester au corps à corps.", degats: [24, 64, 12], fort: "Scorn", habitude: [["Indomitable", 1.21]], lane: [["Healbane", 1.47]]},
  {nom: "Nurse Harrow", clef: "Leech Therapy", cd: 30, danger: "Leech Therapy accroche des sangsues qui font mal dans la durée. Healing Needles soigne son allié.", fais: "Vise d'abord Nurse Harrow, sinon son allié est soigné pendant tout le trade.", degats: [39, 51, 9], fort: "Leech Therapy", habitude: [["Healbane", 1.2]], lane: [["Healbane", 1.86]]},
  {nom: "Paige", clef: "Captivating Read", cd: 30, danger: "Captivating Read ralentit une zone, puis immobilise ceux qui y sont encore. Bookwyrm envoie un dragon et laisse une trace en feu.", fais: "Sors de la zone avant l'explosion. Plot Armor protège son allié et augmente ses dégâts : attends la fin du bouclier.", degats: [63, 29, 8], fort: "Bookwyrm", habitude: [["Majestic Leap", 1.24]]},
  {nom: "Paradox", clef: "Kinetic Carbine", cd: 28, danger: "Pulse Grenade te ralentit et augmente les dégâts que tu prends. Kinetic Carbine te fige un instant avec un gros tir.", fais: "Sors de la grenade tout de suite. Ne tire pas à travers Time Wall : tes balles s'y arrêtent.", degats: [48, 42, 9], fort: "Kinetic Carbine", habitude: [["Spellbreaker", 1.62], ["Debuff Reducer", 1.21]]},
  {nom: "Pocket", clef: "Flying Cloak", cd: 26, danger: "Barrage te ralentit et fait monter ses dégâts à chaque tir qui touche. Flying Cloak permet d'arriver sur toi, et Enchanter's Satchel d'éviter ta réponse.", fais: "Écarte-toi de la valise avant la fin : elle explose autour d'elle.", degats: [32, 61, 7], fort: "Affliction", mesures: [["Plated Armor", -1.7], ["Metal Skin", -2.8]], habitude: [["Divine Barrier", 1.82], ["Spellbreaker", 1.33]], lane: [["Enchanter's Emblem", 1.21]]},
  {nom: "Rat King", clef: "Royal Pestments", cd: 22, danger: "Scrap Grenade explose plusieurs fois et ralentit. Les rats de Rat Swarm s'accrochent et baissent ta résistance aux balles.", fais: "Renvoie la grenade d'un coup de mêlée. Ne tire pas pendant Royal Pestments : son armure peut renvoyer tes balles.", degats: [68, 18, 14], fort: "Scrap Grenade", habitude: [["Plated Armor", 1.27], ["Bullet Resilience", 1.27]]},
  {nom: "Rem", clef: "Pillow Toss", cd: 25, danger: "Pillow Toss te repousse fort, et chaque lancer qui touche recharge ses autres compétences. Tag Along soigne l'allié.", fais: "Vise l'allié quand Tag Along vient de servir. Évite de rester au bord d'un toit, d'où l'oreiller te fait tomber.", degats: [54, 35, 10], fort: "Pillow Toss", lane: [["Healbane", 1.35]]},
  {nom: "Seven", clef: "Static Charge", cd: 42, danger: "Static Charge te stun après un court délai, avec tous ceux qui sont près de toi. Lightning Ball ralentit quand elle touche, et fait mal longtemps.", fais: "Chargé, éloigne-toi de ton allié et coupe la vue. Storm Cloud ne te touche pas derrière un mur.", degats: [50, 44, 6], fort: "Storm Cloud", mesures: [["Transcendent Cooldown", 1.1], ["Debuff Reducer", 1.0], ["Arctic Blast", -1.7]], habitude: [["Knockdown", 1.64], ["Witchmail", 1.21]]},
  {nom: "Shiv", clef: "Slice and Dice", cd: 16, danger: "Serrated Knives te fait saigner, plus fort à chaque couteau. Killing Blow achève une cible basse en vie.", fais: "Quand tu saignes beaucoup, arrête le trade. Bloodletting étale les dégâts : Shiv est plus blessé qu'il n'en a l'air.", degats: [40, 49, 12], fort: "Serrated Knives", habitude: [["Dispel Magic", 1.22]]},
  {nom: "Silver", clef: "Entangling Bola", cd: 23, danger: "Entangling Bola te ralentit et bloque ta stamina. Boot Kick te désarme. Puis Slam Fire recharge son arme d'un coup.", fais: "Garde tes distances tant que la bola est prête : sans dash, tu ne peux plus fuir.", degats: [60, 18, 22], fort: "Boot Kick", mesures: [["Metal Skin", 2.8]], habitude: [["Disarming Hex", 1.59], ["Rusted Barrel", 1.29], ["Bullet Resilience", 1.24]]},
  {nom: "Sinclair", clef: "Rabbit Hex", cd: 26, danger: "Vexing Bolt fait plus mal de loin. Rabbit Hex te change en lapin : tu cours vite, mais tu prends plus de dégâts.", fais: "Changé en lapin, cours te cacher. Surveille l'assistant : Sinclair peut échanger sa place avec lui.", degats: [29, 64, 7], fort: "Vexing Bolt", habitude: [["Spellbreaker", 1.37]]},
  {nom: "Solomon", clef: "Rook Battery", cd: 33, danger: "Rook Battery lance deux tours qui immobilisent et rebondissent sur les murs. Le fou de Setup Bishop reste au sol et menace ses diagonales.", fais: "Ne te bats pas près du fou. Évite les couloirs étroits, où les tours reviennent.", degats: [24, 73, 3], fort: "Setup Bishop", habitude: [["Spellbreaker", 1.31], ["Witchmail", 1.2]]},
  {nom: "The Doorman", clef: "Luggage Cart", cd: 30, danger: "Luggage Cart t'emporte sur son chemin. Call Bell explose après un court délai et gêne ta visée.", fais: "Écarte-toi de la ligne du chariot. Une porte près de toi peut servir à te surprendre : surveille-la.", degats: [46, 45, 9], fort: "Call Bell", habitude: [["Indomitable", 1.47], ["Cursed Relic", 1.2]]},
  {nom: "Venator", clef: "Gutshot", cd: 20, danger: "Gutshot te repousse, et te stun avec plus de dégâts si tu es près d'un mur. Hex-Lined Snap Trap t'immobilise.", fais: "Ne reste pas dos à un mur. Regarde le sol avant d'avancer : le piège se déclenche au premier passage.", degats: [76, 7, 17], fort: "Gutshot", habitude: [["Bullet Resilience", 1.35]]},
  {nom: "Victor", clef: "Jumpstart", cd: 30, danger: "Aura of Suffering fait de plus en plus mal si tu restes près de lui. Pain Battery se charge quand Victor prend des dégâts.", fais: "Tire de loin, hors de l'aura. Il se blesse avec ses propres compétences : attaque quand Jumpstart est fini.", degats: [36, 55, 10], fort: "Pain Battery", mesures: [["Debuff Reducer", -1.3], ["Crippling Headshot", -2.2]], habitude: [["Inhibitor", 1.61]], lane: [["Healbane", 1.6]]},
  {nom: "Vindicta", clef: "Flight", cd: 42, danger: "Flight met Vindicta en l'air, avec des balles plus fortes. Stake t'attache à un point. Assassinate fait plus mal sous la moitié de ta vie.", fais: "Blessé, reste derrière un mur : Assassinate porte très loin. Approche quand Flight est fini.", degats: [39, 57, 4], fort: "Assassinate", mesures: [["Phantom Strike", -2.3]], habitude: [["Knockdown", 1.88], ["Plated Armor", 1.25], ["Bullet Resilience", 1.27]]},
  {nom: "Violet", clef: "Still Life", cd: 35, danger: "Living Ink guide ses prochaines balles vers toi. Still Life te stun si Violet te garde en vue jusqu'au bout du portrait.", fais: "Coupe la vue dès que le portrait commence : un mur suffit. Ne traverse pas la peinture de Flow State, elle ralentit.", degats: [42, 53, 5], fort: "Living Ink"},
  {nom: "Viscous", clef: "Puddle Punch", cd: 24, danger: "Splatter laisse des flaques qui ralentissent. Puddle Punch fait surgir un poing qui te soulève. The Cube protège une cible des dégâts.", fais: "Puddle Punch peut se parer. Ne tire pas sur un cube : change de cible.", degats: [34, 50, 16], fort: "Splatter", habitude: [["Rebuttal", 1.78]], lane: [["Rebuttal", 3.73]]},
  {nom: "Vyper", clef: "Lethal Venom", cd: 28, danger: "Screwjab Dagger fait plus mal et ralentit plus à chaque dague. Lethal Venom explose après un délai, plus fort s'il te manque de la vie.", fais: "Arrête le trade après deux ou trois dagues. Vyper glisse vite et loin : ne la poursuis pas sans stamina.", degats: [50, 45, 5], fort: "Lethal Venom", habitude: [["Plated Armor", 1.36], ["Metal Skin", 1.8], ["Disarming Hex", 1.87]], lane: [["Rusted Barrel", 2.31]]},
  {nom: "Warden", clef: "Binding Word", cd: 34, danger: "Binding Word t'immobilise si tu ne t'éloignes pas assez vite de ta place. Alchemical Flask te ralentit et baisse tes dégâts d'arme.", fais: "Garde un dash pour Binding Word et pars tout de suite. Attends la fin du bouclier de Willpower pour attaquer.", degats: [57, 33, 9], fort: "Alchemical Flask"},
  {nom: "Wraith", clef: "Project Mind", cd: 50, danger: "Card Trick lance des cartes qui vont vers toi. Full Auto augmente sa cadence de tir. Project Mind sert à arriver ou à fuir.", fais: "Ses cartes viennent de ses tirs qui touchent : à couvert, il n'y en a pas. Attaque quand Project Mind vient de servir.", degats: [48, 47, 5], fort: "Card Trick", mesures: [["Arctic Blast", 1.4], ["Debuff Reducer", -1.3], ["Transcendent Cooldown", -1.6]], habitude: [["Disarming Hex", 1.2]]},
  {nom: "Yamato", clef: "Flying Slash", cd: 36, danger: "Power Slash se charge, puis frappe fort. Flying Slash t'accroche et amène Yamato sur toi. Crimson Slash soigne Yamato.", fais: "Recule ou passe derrière un mur pendant la charge de Power Slash. Tire avant qu'elle arrive au contact.", degats: [40, 38, 22], fort: "Power Slash"},
];
// À 9 min, écart de souls du duo quand mon héros (la ligne) a cet adversaire en face, en dizaines de souls, par rapport à sa moyenne. Même ordre que ci-dessus ; null : moins de 400 lanes.
const DUELS = {
  "Abrams": [null,-6,-15,-29,12,-18,29,-4,5,9,39,11,7,23,-26,43,74,66,12,44,-4,-16,-14,20,15,2,-78,38,20,-25,11,-49,37,-43,23,-55,21,-1,-17,-6,-23,-7,7,-9],
  "Apollo": [6,null,null,-21,26,-16,26,10,-4,-1,34,-6,2,6,-28,36,67,85,-3,33,-9,-15,-30,27,29,11,-66,9,21,-4,14,-26,4,-63,20,-46,25,-14,-37,-18,-10,2,15,-3],
  "Baba": [27,null,null,-21,27,-9,null,null,15,28,77,null,-20,11,-35,20,null,68,6,null,17,null,null,null,33,-24,-46,null,null,-19,9,-53,null,null,null,-56,null,-21,null,null,null,-8,null,null],
  "Bebop": [4,-30,-17,null,11,-22,16,12,10,7,59,9,-2,25,-34,31,67,63,6,44,-3,-16,-15,42,13,-6,-74,29,17,-20,8,-46,18,-50,15,-53,28,-1,-29,-8,-17,-5,7,-9],
  "Billy": [18,-23,-9,-32,null,-14,15,-5,-2,7,36,9,10,30,-31,46,55,67,23,35,1,-15,-7,25,16,8,-89,21,22,-27,10,-47,38,-43,12,-62,24,-2,-23,-8,-24,-8,24,-15],
  "Calico": [11,-18,-7,-36,10,null,18,-4,-4,17,37,8,3,24,-34,41,57,65,11,37,2,-7,-4,22,21,7,-68,37,15,-15,13,-50,28,-43,27,-61,15,-5,-29,-7,-31,-10,14,-17],
  "Celeste": [5,-19,2,-33,23,-17,null,-2,-9,17,65,-1,2,23,-28,43,67,57,1,55,-1,-3,-18,36,22,7,-72,20,8,-11,14,-34,17,-42,26,-51,10,-6,-24,-4,-24,3,22,-9],
  "Deadman Danny": [13,-31,null,-52,24,-20,24,null,-7,16,48,-23,5,11,-6,29,null,58,-5,48,-19,null,-3,56,44,15,-62,22,14,-10,13,-18,null,null,27,-34,31,-30,-43,-14,null,8,12,-19],
  "Drifter": [10,-8,-11,-47,21,-15,32,8,null,0,57,3,-2,16,-34,43,66,63,8,29,11,-11,-15,31,23,-2,-63,24,10,-18,9,-47,38,-26,26,-57,18,-1,-41,-5,-25,-11,9,-8],
  "Dynamo": [18,-1,-17,-31,24,-23,16,-9,16,null,61,0,-15,17,-21,40,58,63,7,30,-10,-10,-12,24,19,-9,-66,12,9,-21,7,-48,17,-47,21,-57,21,-25,-21,-9,-3,-12,2,-2],
  "Graves": [21,0,-26,-51,27,-11,3,-1,-9,-1,null,20,7,24,-14,49,59,62,1,41,4,6,-35,23,2,10,-68,5,19,-14,32,-23,29,-55,35,-42,24,2,-17,-9,-15,-30,13,-7],
  "Grey Talon": [12,2,null,-36,17,-17,29,19,8,25,36,null,-3,19,-22,55,56,68,6,25,9,-21,-3,31,27,-5,-36,30,-2,-25,9,-52,26,-26,21,-54,13,1,-39,1,-18,-2,14,-23],
  "Haze": [6,-16,22,-36,6,-24,19,-7,4,28,39,13,null,9,-22,53,82,66,5,36,3,-17,11,27,22,-4,-61,41,24,-8,14,-55,19,-29,11,-57,8,7,-34,5,-26,13,12,-24],
  "Holliday": [10,0,null,-43,6,-24,18,5,5,16,42,11,10,null,-12,42,61,67,1,32,16,-28,-12,29,34,3,-45,27,17,-17,12,-44,36,-13,22,-47,11,1,-21,1,-6,5,7,-18],
  "Infernus": [8,-16,5,-34,18,-17,18,-23,4,3,29,1,-9,1,null,39,69,62,2,44,-15,-24,16,27,15,-7,-55,31,9,-7,17,-64,19,-45,-6,-42,22,-8,-34,-9,-14,17,7,-16],
  "Ivy": [14,-5,11,-25,16,-18,19,7,3,18,41,-2,-9,21,-25,null,63,65,9,40,-8,-10,-12,29,23,-7,-64,29,15,-22,17,-44,30,-39,20,-63,20,-10,-21,3,-25,1,2,-16],
  "Kelvin": [8,-19,null,-37,25,-8,27,null,3,18,50,21,-13,25,-33,40,null,91,21,20,5,null,-3,45,23,7,-62,null,18,-27,17,-44,null,null,24,-58,2,-6,null,-6,-21,-9,17,-21],
  "Lady Geist": [14,-34,6,-34,17,-19,32,4,5,16,49,7,0,17,-26,44,47,null,7,47,-3,-11,-10,24,31,7,-63,16,14,-17,19,-39,22,-28,26,-47,11,-10,-26,-2,-17,-7,10,-20],
  "Lash": [9,-3,2,-36,1,-24,27,12,1,14,52,12,2,26,-25,43,56,67,null,33,7,-19,5,44,23,1,-54,30,19,-18,9,-55,29,-25,31,-57,20,-4,-23,4,-14,1,9,-26],
  "McGinnis": [4,-1,null,-46,19,-17,-2,-32,9,20,42,20,1,22,-37,41,78,55,11,null,-13,null,-13,22,20,-11,-66,12,7,-33,15,-56,44,null,15,-48,15,2,-36,-7,-10,-5,11,-6],
  "Mina": [19,-2,-16,-33,19,-21,25,18,-7,26,43,2,-2,6,-14,54,66,72,2,52,null,-17,-9,30,18,1,-49,26,1,-13,18,-48,20,-37,20,-56,11,-2,-30,-10,-23,2,2,-17],
  "Mirage": [17,-10,null,-36,15,-29,9,null,1,14,31,15,6,27,-16,44,null,62,18,-11,7,null,null,16,12,-13,-39,null,-12,-6,13,-49,null,null,null,-44,0,-14,-33,null,-29,0,19,-26],
  "Mo & Krill": [22,6,null,-28,19,-23,34,-21,11,22,76,-2,-16,29,-51,48,45,68,-2,49,8,null,null,34,22,6,-52,39,30,-29,2,-45,18,null,29,-47,25,-24,-42,-4,-35,4,-4,-10],
  "Nurse Harrow": [21,-13,null,-51,17,-15,12,-25,-1,20,50,6,1,17,-29,44,51,69,-8,42,0,-2,-17,null,29,8,-63,29,20,-15,17,-43,20,-47,14,-40,30,-9,-19,-3,-28,0,13,-27],
  "Paige": [19,-21,-8,-30,22,-21,17,-27,-1,16,65,2,-1,5,-25,43,64,55,5,36,5,-3,-7,20,null,-4,-65,14,15,-22,13,-34,10,-49,28,-48,18,-12,-32,-16,-15,-11,7,-22],
  "Paradox": [12,-24,25,-31,11,-26,16,-13,5,24,37,17,4,18,-23,53,58,61,8,48,2,0,-10,20,26,null,-55,26,7,-17,15,-46,30,-36,22,-49,15,8,-34,8,-29,-1,16,-19],
  "Pocket": [29,-10,-26,-27,43,-16,31,-9,2,19,51,-18,-2,2,-38,46,62,68,-2,40,-12,-35,-16,29,23,-6,null,21,18,-20,7,-42,17,-44,29,-41,5,-25,-20,-13,-17,4,12,-4],
  "Rat King": [3,-1,null,-40,23,-33,29,null,4,28,68,4,-15,20,-34,44,69,75,4,54,0,null,-7,24,31,1,-62,null,-6,-18,13,-46,38,null,36,-44,13,-8,-34,-4,-31,-5,10,-20],
  "Rem": [9,-21,null,-40,8,-20,26,-4,6,18,41,23,-9,18,-25,43,60,66,3,44,16,7,-22,19,20,8,-69,40,null,-24,21,-46,14,-39,20,-55,18,2,-18,-5,-22,-13,18,-25],
  "Seven": [19,-28,3,-37,25,-24,14,-10,0,15,41,16,-11,17,-43,47,78,64,6,50,-5,-23,4,24,24,-1,-62,24,20,null,15,-54,30,-38,18,-47,19,-7,-38,-4,-24,4,17,-22],
  "Shiv": [15,-15,5,-33,20,-20,20,-1,5,20,27,14,-1,20,-35,41,64,61,12,35,-3,-11,6,24,20,-1,-57,27,7,-21,null,-52,30,-33,29,-52,17,-8,-38,-2,-23,2,12,-17],
  "Silver": [15,-35,2,-40,16,-19,6,-34,0,15,21,15,6,15,-15,40,66,58,15,44,3,-11,-7,24,6,-1,-69,23,12,-13,17,null,20,-53,16,-46,19,3,-41,-16,-19,-9,15,-27],
  "Sinclair": [1,7,null,-30,5,-23,26,null,-11,20,43,6,7,4,-24,45,null,62,4,27,8,null,-20,26,36,-2,-52,5,21,-23,10,-45,null,null,33,-44,13,4,-42,0,-16,0,22,-8],
  "Solomon": [19,5,null,-23,32,-18,9,null,-5,22,56,-19,-5,-1,-22,35,null,51,-3,null,-3,null,null,23,34,3,-65,null,5,-13,10,-36,null,null,null,-44,null,-5,null,null,null,1,25,-16],
  "The Doorman": [12,-11,null,-30,29,-23,14,-5,-2,16,35,11,12,19,-2,46,50,57,-1,42,6,null,-17,38,15,2,-67,12,14,-15,6,-37,8,null,null,-42,7,-8,-25,-18,-29,2,4,-10],
  "Venator": [15,-21,9,-38,26,-13,20,-22,5,18,35,11,3,13,-42,54,73,60,11,31,4,-19,-11,15,16,-3,-74,17,16,-26,12,-55,13,-45,13,null,21,-9,-32,-12,-12,-16,17,-2],
  "Victor": [10,-21,null,-47,12,-19,24,-26,2,10,43,7,10,23,-34,43,59,72,6,36,10,11,-17,17,20,2,-46,27,17,-20,14,-47,27,null,30,-56,null,8,-51,-1,-25,-6,22,-22],
  "Vindicta": [11,-3,14,-41,16,-19,23,28,-1,36,41,6,-11,16,-26,50,68,73,8,30,1,-3,14,32,29,-10,-42,31,11,-16,18,-54,17,-30,26,-47,6,null,-38,-1,-14,1,7,-26],
  "Violet": [0,-8,null,-38,10,-19,16,-10,12,4,34,8,3,12,-24,32,42,61,1,31,3,-8,-2,18,22,5,-70,11,-2,-9,21,-36,29,null,16,-50,28,5,null,-10,-22,0,24,-13],
  "Viscous": [13,6,null,-35,19,-17,18,5,3,17,49,4,-9,10,-25,37,55,60,0,29,7,null,-10,18,31,-11,-53,18,15,-21,12,-37,20,null,35,-48,9,-6,-36,null,-17,6,2,-5],
  "Vyper": [16,-28,null,-42,20,-8,24,-26,6,-3,44,10,5,6,-37,50,63,64,2,26,5,-14,5,32,14,8,-60,40,17,-16,16,-49,17,null,28,-61,20,-10,-29,-10,null,-4,4,-21],
  "Warden": [19,-17,0,-33,24,-11,17,-12,12,26,76,12,-14,15,-48,43,72,73,6,39,-1,-10,-12,27,31,2,-68,30,26,-24,11,-39,23,-44,21,-38,25,-5,-34,-12,-19,null,7,-8],
  "Wraith": [18,-16,null,-34,6,-23,10,-5,4,23,44,6,-1,24,-26,51,67,68,10,36,11,-17,6,27,25,-3,-62,25,8,-25,12,-51,17,-55,29,-59,8,0,-45,5,-15,4,null,-21],
  "Yamato": [8,-28,-10,-43,17,-18,17,-3,-5,2,39,16,9,24,-30,45,67,70,18,29,4,4,-14,39,27,5,-73,28,23,-12,15,-37,12,-46,19,-66,27,8,-34,-18,-16,-7,16,null],
};
const ICONES_OBJETS = {"Arctic Blast": "items/spirit/arctic_blast", "Bullet Resilience": "items/vitality/bullet_resilience", "Counterspell": "items/vitality/counterspell", "Crippling Headshot": "items/weapon/crippling_headshot", "Cursed Relic": "items/spirit/curse", "Debuff Reducer": "items/vitality/debuff_reducer", "Disarming Hex": "items/spirit/disarming_hex", "Dispel Magic": "items/vitality/debuff_remover", "Divine Barrier": "items/vitality/divine_barrier", "Enchanter's Emblem": "items/vitality/enchanters_emblem", "Healbane": "items/vitality/healbane", "Indomitable": "items/vitality/indomitable", "Inhibitor": "items/vitality/inhibitor", "Knockdown": "items/spirit/knockdown", "Long Range": "items/weapon/long_range", "Majestic Leap": "items/vitality/majestic_leap", "Metal Skin": "items/vitality/metal_skin", "Phantom Strike": "items/vitality/phantom_strike", "Plated Armor": "items/vitality/plated_armor", "Rebuttal": "items/vitality/rebuttal", "Rescue Beam": "items/vitality/rescue_beam", "Rusted Barrel": "items/spirit/rusted_barrel", "Sharpshooter": "items/weapon/sharp_shooter", "Slowing Hex": "items/spirit/slowing_hex", "Spellbreaker": "items/vitality/spellbreaker", "Transcendent Cooldown": "items/spirit/transcendent_cooldown", "Unstoppable": "items/vitality/unstoppable", "Witchmail": "items/vitality/witchmail"};

const SEUIL_DUEL = 25;  // en dizaines de souls : en dessous, le hasard d'un duo à l'autre suffit à l'expliquer
const POSITION = Object.fromEntries(ADVERSAIRES.map((a, i) => [a.nom, i])), HAUTEUR = h => h >= 20 ? "en hauteur" : h < 0 ? "sous la rue" : "";
const objetVu = (nom, ...suite) => el("li", "", image(ICONES_OBJETS[nom] ? `${BASE}${ICONES_OBJETS[nom]}.webp` : null, 34, "objet") ?? "", el("div", "", el("b", "", nom), " ", ...suite));
const plusOuMoins = n => `${n > 0 ? "+" : "−"}${Math.abs(n).toLocaleString(LOCALE, {minimumFractionDigits: 1})}`;
const unRang = (nom, i, valeurs, choisi, choisir) => {  // une rangée de boutons, dont un est choisi ; le clavier reste dessus
  const g = el("div", "ranger", ...valeurs.map(([v, titre]) => { const b = bouton("", () => choisir(v, i), titre); b.setAttribute("aria-pressed", v === choisi); return b; }));
  g.setAttribute("role", "group"); g.setAttribute("aria-label", nom); return g;
};

// ---------------------------------------------------------------- la carte des camps, dans Macro, Farm

let monCamp = null;  // [équipe, lane, moment]
const MOMENTS_CAMPS = ["2 à 5 min", "5 à 9 min", "9 à 15 min", "15 à 25 min"];
function carteDesCamps() {
  monCamp ??= [etat.parties?.[0]?.sud === false ? "ar" : "hk", "jaune", 1];
  const bloc = el("div", ""), dessiner = () => {
    const [equipe, lane, i] = monCamp, [combien, ...places] = CAMPS[`${equipe}-${lane}`][i], lieux = places.map(([k, part]) => [...LIEUX_CAMPS[k].slice(0, 4), LIEUX_CAMPS[k][4], part]);
    const choisir = (v, rang) => { monCamp[rang] = v; dessiner(); bloc.querySelectorAll(".ranger")[rang].querySelector("[aria-pressed=true]").focus({preventScroll: true}); };
    const [camp, wave, combat] = AVANT_CAMP[i], avant = [["un autre camp", camp], ["une wave", wave], ["un combat", combat]].sort((a, b) => b[1] - a[1]);
    bloc.replaceChildren(el("div", "choix-route", unRang("Ton équipe", 0, Object.entries(EQUIPES), equipe, choisir), unRang("Ta lane de départ", 1, Object.entries(COTES), lane, choisir)),
      unRang("Moment de la partie", 2, MOMENTS_CAMPS.map((m, j) => [j, m]), i, choisir),
      el("section", "tuile bats-route", carteDeRoute({legende: "Les camps les plus pris, sur la carte", vue: cadre([[.12, .3], [.88, .75], ...lieux], .1), hauteur: 340, calques: ["structures"], numeros: lieux.map((l, j) => [l[0], l[1], j + 1])}, equipe),
        el("div", "", el("ol", "camps-pris", ...lieux.map(([, , genre, haut, deux, part], j) => el("li", "", el("b", "", `${j + 1}. ${{petit: "Petit camp", moyen: "Camp moyen", gros: "Gros camp"}[genre]}`), HAUTEUR(haut) ? el("span", "", ", ", HAUTEUR(haut)) : null, el("p", "note", `Pris par ${part} joueurs sur 100.`, " ", deux ? "Deux camps l'un au-dessus de l'autre, comptés ensemble." : "")))),
          el("p", "", `Sur cette période, un joueur prend ${combien.toLocaleString(LOCALE)} camps en moyenne.`), el("p", "", `Juste avant : ${avant[0][0]} (${avant[0][1]} %), ${avant[1][0]} (${avant[1][1]} %) ou ${avant[2][0]} (${avant[2][1]} %).`))));
    bloc.querySelectorAll(".ranger")[2].classList.add("tranches");
  };
  dessiner();
  return el("section", "", Object.assign(el("h2", "", "La carte des camps"), {id: "camps"}), el("p", "", "Les camps que prennent le plus les Eternus, selon leur lane de départ. Ta base est en bas."), bloc,
    el("p", "note", "Petits camps à 2:00, moyens à 5:00, gros à 8:00. Un camp vidé revient en 1 min 25, 4 min 40 ou 5 min 20."),
    el("p", "note", "450 parties d'Eternus, du 1er au 29 décembre 2026, tous héros confondus. C'est ce qu'ils font, pas la preuve que ces camps font gagner."));
}

// ---------------------------------------------------------------- les adversaires, dans Lane

let jeJoue = null, enFace = null, leurEquipe = [], vueAdversaires = "lane";
const signes = nom => ADVERSAIRES[POSITION[nom]];
function grille(choisis, choisir) {
  return el("div", "grille-heros", ...ADVERSAIRES.map(({nom}) => { const b = bouton("", () => choisir(nom), portrait(nom, 44) ?? "", el("span", "", nom)); b.setAttribute("aria-pressed", choisis.includes(nom)); b.dataset.heros = nom; return b; }));
}
function duelDeLane(heros, contre) {
  const v = DUELS[heros]?.[POSITION[contre]];
  if (heros === contre) return el("p", "", "Le même héros en face : aucun écart à attendre.");
  if (v == null) return el("p", "", el("b", "", `${heros} contre ${contre} : `), "pas assez de lanes pour le dire.");
  const verdict = v <= -SEUIL_DUEL ? "plus difficile que d'habitude." : v >= SEUIL_DUEL ? "plus facile que d'habitude." : "comme d'habitude.";
  return el("p", "", el("b", "", `${heros} contre ${contre} : `), verdict, " ", v <= -SEUIL_DUEL ? `À 9 min, le duo a en moyenne ${nombre(-v * 10)} souls de moins que face aux autres.` : v >= SEUIL_DUEL ? `À 9 min, le duo a en moyenne ${nombre(v * 10)} souls de plus que face aux autres.` : "");
}
function ficheDeLane(nom) {
  const a = signes(nom), [balles, sorts, melee] = a.degats, noms = [["des balles", balles], ["des compétences", sorts], ["de la mêlée", melee]].sort((x, y) => y[1] - x[1]);
  const conseils = etat.onglets.filter(o => !o.heros).flatMap(o => o.regles.filter(r => `${r.titre} ${r.quoi_faire} ${r.erreur ?? ""} ${JSON.stringify(r.quand ?? "")}`.includes(nom)).map(r => versConseil(o.nom, r.titre))).slice(0, 3);
  const achats = [...(a.lane ?? []).map(([o, n]) => objetVu(o, `En lane, acheté ${n.toLocaleString(LOCALE)} fois plus souvent contre ${nom}.`)),
    ...(a.mesures ?? []).map(([o, n]) => objetVu(o, n > 0 ? `Fait mieux que d'habitude contre ${nom}.` : `Fait moins bien que d'habitude contre ${nom}.`, " ", el("span", "note", `${plusOuMoins(n)} points de victoire`)))].slice(0, 3);
  // Le duel dépend du héros que tu joues : le tien au départ, un autre au choix.
  jeJoue ??= monHeros() in DUELS ? monHeros() : ADVERSAIRES[0].nom;
  const choix = el("select", "", ...ADVERSAIRES.map(({nom: h}) => Object.assign(el("option", "", h), {value: h, selected: h === jeJoue}))), duel = el("div", "", duelDeLane(jeJoue, nom));
  choix.onchange = () => { jeJoue = choix.value; duel.replaceChildren(duelDeLane(jeJoue, nom)); };
  const f = el("section", "tuile fiche-lane", el("header", "", portrait(nom, 44) ?? "", el("h2", "", nom)),
    el("h3", "", "Son danger"), el("p", "", ...riche(a.danger)), el("p", "note", `En lane, ses dégâts viennent ${noms[0][0]} (${noms[0][1]} %), ${noms[1][0]} (${noms[1][1]} %) et ${noms[2][0]} (${noms[2][1]} %).`),
    el("h3", "", "Quoi faire"), el("p", "", ...riche(a.fais)), el("h3", "", "Quand avancer"), el("p", "", `${a.clef} vient de servir : tu as environ ${a.cd} secondes avant la prochaine fois.`),
    el("h3", "", "Quoi acheter"), achats.length ? el("ul", "objets-contre", ...achats) : el("p", "", "Aucun objet ne ressort contre ce héros. Garde ton build habituel."),
    el("h3", "", "Le duel"), el("label", "", "Tu joues ", choix), duel, conseils.length ? el("div", "liens-route", el("h3", "", "Les conseils qui en parlent"), ...conseils) : null);
  return f;
}
function contreLeurEquipe(noms) {
  const T = {};
  for (const nom of noms) for (const [o, n] of signes(nom).mesures ?? []) (T[o] ??= []).push([nom, n]);
  const somme = l => l.reduce((t, [, n]) => t + n, 0), liste = Object.entries(T).sort((a, b) => somme(b[1]) - somme(a[1])), H = {};
  for (const nom of noms) for (const [o] of signes(nom).habitude ?? []) if (!T[o]) (H[o] ??= []).push(nom);
  const lignes = l => el("ul", "objets-contre", ...l.map(([o, contre]) => objetVu(o, el("span", "", ...contre.map(([nom, n]) => el("span", `face ${n > 0 ? "mieux" : "pire"}`, portrait(nom, 24) ?? "", `${nom} ${plusOuMoins(n)}`))))));
  const mieux = liste.filter(([, l]) => somme(l) > 0), moins = liste.filter(([, l]) => somme(l) <= 0), souvent = Object.entries(H).sort((a, b) => b[1].length - a[1].length).slice(0, 6);
  return el("section", "tuile fiche-lane", el("h2", "", "Tes objets contre cette équipe"), el("p", "note", "Comparé à ce que l'objet fait contre les autres héros. Ce n'est pas toujours le meilleur achat."),
    el("h3", "", "Font mieux que d'habitude"), mieux.length ? lignes(mieux) : el("p", "", "Aucun effet net contre ces héros. Garde ton build habituel."),
    ...(moins.length ? [el("h3", "", "Font moins bien que d'habitude"), lignes(moins)] : []),
    ...(souvent.length ? [el("h3", "", "Souvent achetés contre eux"), el("p", "note", "Une habitude des joueurs. Aucun gain n'est prouvé."), el("ul", "objets-contre", ...souvent.map(([o, contre]) => objetVu(o, el("span", "", ...contre.map(nom => el("span", "face", portrait(nom, 24) ?? "", nom))))))] : []));
}
function pageAdversaires(o) {
  const contenu = el("div", ""), dessiner = focus => {
    const equipe = vueAdversaires === "equipe";
    const choisir = nom => {
      if (!equipe) { enFace = nom; dessiner(); contenu.querySelector(".fiche-lane").scrollIntoView({block: "start", behavior: "instant"}); return; }
      leurEquipe = leurEquipe.includes(nom) ? leurEquipe.filter(n => n !== nom) : [...leurEquipe, nom].slice(-6);
      dessiner(nom);
    };
    contenu.replaceChildren(unRang("Ce que tu veux préparer", 0, [["lane", "Ma lane"], ["equipe", "Leur équipe"]], vueAdversaires, v => { vueAdversaires = v; dessiner(); contenu.querySelector(".ranger [aria-pressed=true]").focus({preventScroll: true}); }),
      el("p", "", equipe ? "Choisis jusqu'à six ennemis : la page dit quels objets font mieux ou moins bien contre eux." : "Choisis le héros d'en face : son danger, quand avancer et quoi acheter."),
      ...(equipe ? [grille(leurEquipe, choisir), leurEquipe.length ? contreLeurEquipe(leurEquipe) : null] : [enFace ? ficheDeLane(enFace) : null, enFace ? el("h2", "", "Un autre adversaire") : null, grille(enFace ? [enFace] : [], choisir)]).filter(Boolean));
    if (focus) contenu.querySelector(`[data-heros="${CSS.escape(focus)}"]`)?.focus({preventScroll: true});
  };
  dessiner();
  return [bandeau({...o, titre: "Adversaires", sous: "Qui tu as en face, et ce que ça change."}), versRoutes("lane-adversaires"), contenu,
    rubrique("adversaires-limites", "D'où viennent ces chiffres", 0, el("ul", "", el("li", "", "Le danger et quoi faire : d'après les descriptions du jeu. Personne ne les a encore relus en jouant."),
      el("li", "", "Le délai avant la prochaine fois : la recharge de départ, sans objet ni amélioration."), el("li", "", "Les dégâts en lane : 800 parties de décembre 2026, avant 9 min, contre les deux joueurs d'en face."),
      el("li", "", "Les objets : parties d'Emissary à Eternus, du 1er au 30 décembre 2026, sans les jours où le Broker donnait des objets. Un objet est comparé aux autres du même prix sur le même héros, contre cet ennemi puis contre tous."),
      el("li", "", "Sur 6 459 couples objet et ennemi, 24 seulement montrent un écart net. Il est petit, au plus 3 points de victoire, et ne prouve pas la cause."), el("li", "", "« Mieux que d'habitude » ne veut pas dire « meilleur achat » : contre Haze, Metal Skin gagne encore moins que les autres objets du même prix."),
      el("li", "", "Aucun objet acheté avant 9 min ne montre d'écart net : en lane, la page donne seulement les habitudes d'achat."), el("li", "", "Le duel : les souls des deux joueurs du duo. Ton allié compte autant que toi.")))].filter(Boolean);
}
