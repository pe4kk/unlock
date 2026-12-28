# Mise en place : véhicules, mobilier, enseignes, sculptures, fonds de rue, éclairage. Positions relevées sur le plan (demi-tour : (x,y) -> (-x,-y)).
def deux(nom,x,y,rot=0,z=None,ech=1): poser(nom,x,y,z,rot,ech); poser(nom,-x,-y,z,rot+180,ech)
TX=(1.06,1.14,1.08); poser('taxi',-346,1980,hi,-90,TX); poser('taxi',346,-1980,hi,90,TX); poser('taxi',1410,-322,hi,1,TX); poser('taxi',-1410,322,hi,181,TX)
poser('camion court',228,118,lo,90); poser('camion',-228,-118,lo,-90)
poser('bus',-270,2682,hi,-90,(1.1,1.25,1.14)); poser('camion court',282,-2660,hi,90); poser('berline',725,2768,hi,27,1.15); poser('taxi',-725,-2768,hi,207,TX)
poser('chariot',505,1790,hi+6,-90); poser('chariot',-436,-1560,hi+6,90); poser('chariot',-428,-1418,hi+6,84); deux('benne',528,2245,0,hi+6); deux('cabine',525,1088,-90,hi+6); poser('cabine',430,-1275,hi+6,150); poser('kiosque taxi',-436,1245,hi+6,8,.74)
poser('boutique',-900,1158,hi+18,180,(1.03,.86,.86)); poser('boutique',892,-1160,hi+18,0,(1.03,.86,.86))
poser('monument nord',3,930,hi+14); poser('monument sud',-3,-928,hi+14); VUE['photo']+=[poser('gardien nord',0,1856,hi,-90,.9),poser('gardien sud',0,-1856,hi,90,.9)]
for s in(1,-1):
    P=lambda n,x,y,r=0,z=None: poser(n,s*x,s*y,hi+6 if z is None else z,r+(0 if s>0 else 180))
    poser('barriere',s*-214,s*1262,hi,9+(0 if s>0 else 180),.8); poser('barriere',s*-196,s*1212,hi,9+(0 if s>0 else 180),.8); [P('cone',x,y) for x,y in((-318,1290),(-90,1250),(-120,1300),(-250,1316))]
    for x,y,r in((432,880,180),(-432,900,0),(-424,2420,0),(1300,496,-90),(2100,496,-90),(-2100,496,-90)): P('crosse',x,y,r)
    for x in(690,1070): [P('candelabre',x,b*206,0,zt(x)+18) for b in(1,-1)]          # recalé sur HD, B054, B087 et B110
    for x,y,r in((-418,1040,180),(1040,494,90),(-1040,494,90)): P('feux',x,y,r)
    for x,y in((-420,2080),(1640,500),(-1420,500),(-420,1450)): P('borne',x,y)
    for x,y,r in((-470,2040,0),(520,1650,0),(-1130,520,0),(900,520,0)): P('poubelle',x,y,r)
    P('lettres',-466,2085,0); P('journal1',-466,2130,-90); P('journal2',-466,2162,-90); P('journal3',-466,2194,-90); P('journal2',516,1840,-90); P('journal1',516,1872,-90)
    for n,x,y,r in(('caisse',-536,2288,8),('caisse',-540,2362,-6),('caisse bois',-1224,1664,0),('caisse bois',-1144,1664,12),('caisse',-968,584,4),('caisse',1056,800,0),('caisse bois',1136,800,9),('caisse',-944,1584,5),('caisse bois',-864,1590,-8),('caisse',976,832,3),('caisse bois',500,700,12)): P(n,x,y,r,sol(s*x,s*y)+4)
    for x,y,r in((432,880,180),(-432,900,0),(-424,2420,0),(1300,496,-90),(2100,496,-90),(-2100,496,-90)): t=radians(r+(0 if s>0 else 180)); AIR.append((s*x+134*cos(t),s*y+134*sin(t),hi+408,(.22,.44,1),14,560,1)); AIR.append((s*x+134*cos(t),s*y+134*sin(t),hi+408,(.26,.5,1),1.1,240,0))
    for x in(690,1070): AIR+=[(s*x,b*206,zt(x)+294,(.6,.78,1),.8,360,0) for b in(1,-1)]
AIR+=[(-560,-590,1800,(1,.42,.12),5,900,0),(-424,-2320,1050,(1,.16,.5),4,700,0),(-430,-2010,700,(1,.2,.55),1,480,0),(500,2480,1080,(.3,.55,1),6,900,0),(-330,2308,780,(1,.2,.14),.7,420,0),(900,-560,1180,(1,.66,.34),3.4,800,0),(520,-1290,1180,(1,.66,.34),3.4,800,0),(560,640,1290,(.3,.62,1),1.8,820,0),(-800,1250,560,(1,.72,.4),1.6,420,0),(800,-1250,560,(1,.62,.34),2.4,480,0),(0,1000,520,(.25,.45,1),1.4,360,0),(-452,-3440,740,(1,.2,.16),2.6,520,0),(-330,-4300,1500,(1,.45,.14),14,2600,0),(950,6900,2600,(.12,.45,1),115,5200,0),(700,6800,4600,(.08,.4,1),230,6500,0),(0,0,500,(.8,1,.6),1.6,520,0)]
# rebuts, affiches collées, tableaux électriques au pied des murs
for x,y,r in((528,1885,20),(530,1695,200),(-530,2420,90),(1000,618,0),(-900,-614,0),(-508,-1120,40),(-446,-1868,10),(-500,-2450,0),(562,-1000,80),(566,-1890,0),(-1010,620,30),(1500,-610,0),(560,2380,30)): poser('sacs',x,y,hi+6,r)
for x,y,r in((526,1735,-90),(-532,2200,90),(1330,618,180),(-1260,-612,0),(560,-1735,-90),(566,-2010,-90),(1145,-606,170),(-660,1008,100),(-1340,618,200)): poser('cartons',x,y,hi+6,r)
for s in(1,-1): poser('sacs',s*522,s*-108,lo,30); poser('cartons',s*-520,s*96,lo,90*s); poser('sacs',s*-516,s*140,lo,0)
for n,x,y,z,r in((2,-547,-172,lo+104,90),(0,547,176,lo+104,-90),(3,-481,-1892,520,90),(3,-481,-2143,520,90),(1,-381,712,352,90),(1,381,-712,352,-90),(0,-381,-742,346,90),(2,381,760,356,-90),(1,-504,-1628,520,90),): poser('collage%d'%n,x,y,z,r)
for x,y,r in((538,1690,-90),(-560,2520,90),(1180,648,0),(-1180,-648,180),(576,-1985,-90),(-1180,652,0),(1240,-640,180),(-514,-1175,90)): poser('gaine',x,y,hi,r)

def tag(x,y,z):
    """barbouillage rouge sur un lambeau d'affiche bleu pâle, contre le parapet sud (B056)"""
    o=(x,y,z); pa=mm('lambeau',(132,146,160),.9,brosse=.5); rg_=mm('bombe rouge',(172,58,40),.8,brosse=.3); plaque(pa,[(-62,0),(58,2),(66,30),(50,44),(56,66),(20,58),(-8,72),(-30,60),(-58,66),(-50,38),(-68,22)],3,o,(-1,0,0),Z3,Y3)
    for p in([(-54,10),(-36,70),(-28,34),(-16,78),(-6,14)],[(-2,16),(10,74),(18,40),(28,82),(38,20)],[(-50,34),(44,46)]):
        for a,b in zip(p,p[1:]): l=math.dist(a,b); d=((a[1]-b[1])/l*3.4,(b[0]-a[0])/l*3.4); plaque(rg_,[(a[0]-d[0],a[1]-d[1]),(b[0]-d[0]*.8,b[1]-d[1]*.8),(b[0]+d[0]*.8,b[1]+d[1]*.8),(a[0]+d[0],a[1]+d[1])],5,o,(-1,0,0),Z3,Y3)
tag(-330,-182,zt(330)+18)
# gros pilier à bossages du porche, à droite de la boutique, et son jumeau (B028)
def pilier_bossage(s):
    m=peint('bossage',(166,140,112),'pierre',(210,900),aplats=.1,ecart=.06,trait=.1,coulures=.2) if s>0 else TERRA; m2=PLATRE if s>0 else TERRA
    def anneau(e,z0,z1,m):
        x0,x1,y0,y1=-1330,-1142,1046,1168; q=[(x0,y0),(x1+e,y0),(x1+e,y1-26+e*.4)]+[(x1+e-30+30*cos(t),y1-30+e+30*sin(t)) for t in(0,.4,.8,1.2,1.57)]+[(x0,y1+e)]; q=[q[0],q[1]]+q[3:]; prisme([(s*a,s*b) for a,b in q],[],z0,z1,m,m)
    for z0,z1,e in((388,424,22),(424,440,14),(440,452,18),(452,462,8)): anneau(e,z0,z1,m2)
    [anneau(0,462+k*47,462+k*47+43,m) for k in range(5)]; anneau(-5,462,697,m2)

# ------------------------------------------------ pilier d'entrée des ponts, kiosques et escaliers de métro
def pylone():
    m=peint('pile lisse',(134,116,104),None,aplats=.05,teinte=.06,usure=.9,fissures=0,coulures=.1,sale=.25); B(m,-34,-34,-60,34,34,24); B(m,-29,-29,24,29,29,430); [B(m,-29-e,-29-e,z0,29+e,29+e,z1) for z0,z1,e in((24,32,3),(300,308,3),(430,442,5),(442,452,11),(452,462,15))]; tour(0,0,462,[(46,0),(46,8),(33,14),(33,22),(23,28),(19,56),(23,60),(17,66),(8,118),(2,160)],ARDO,4,False,pi/4)      # pile carrée élancée, lisse, et sa flèche d'ardoise
piece('pylone',pylone)
def portique_metro():
    """escalier du métro : garde-corps de fonte verte et panneau SUBWAY ; descend vers -x, longueur 780, largeur 152"""
    v=mm('fonte verte',(46,86,70),.6); 
    for y in(-76,76):
        for i in range(27): B(v,i*28+8,y-2,0,i*28+11,y+2,52)
        B(v,0,y-4,50,760,y+4,58); B(v,0,y-3,8,760,y+3,13); [tour(x,y,0,[(8,0),(8,10),(5,14),(5,66),(8,70),(4,80)],v,8) for x in(0,250,500,760)]
    for y in(-76,76): tour(764,y,0,[(9,0),(9,12),(5,18),(5,160),(9,166),(9,172)],v,10); sphere(764,y,184,13,mat('globe vert',(150,220,180),.4,0,.4,brosse=0,sale=0),1,0,2)
    B(noir,758,-70,150,770,70,186); titre('SUBWAY',771,0,168,110,22,blanc,90,ep=1); lampe(764,0,140,6,(.8,1,.85),12)
piece('metro',portique_metro)
for s in(1,-1):
    for y in(222,-222): VUE['photo'].append(poser('pylone',s*1300,y,hi,0,1)); VUE['haut'].append(poser('pylone',s*1300,y,hi,0,(1,1,.3)))
    [poser('candelabre',s*2176,y,hi+56,0,1) for y in(200,-200)]; poser('metro',s*1040,s*304,hi,0 if s>0 else 180)
def kiosque_metro(s):
    """bâti noir vitré contre la culée du pont, entrée du couloir du métro"""
    x0,x1=sorted((s*470,s*566)); y0,y1=sorted((s*-70,s*150)); f=s*470; o=(0,0,lo); B(noir,x0,y0,lo,x1,y1,lo+16); B(noir,x0-6,y0-6,lo+176,x1+6,y1+6,lo+206); B(fer,x0-12,y0-12,lo+206,x1+12,y1+12,lo+214)
    for y in(y0,(y0*2+y1)/3,(y0+2*y1)/3,y1): B(noir,min(f,f+s*12),y-7,lo,max(f,f+s*12),y+7,lo+180)
    for y in(y0,y1): B(noir,x0,y-4,lo,x1,y+4,lo+180); B(verre2,x0+20,y-6,lo+60,x1-20,y+6,lo+150); [B(noir,x,y-8,lo+56,x+4,y+8,lo+152) for x in(x0+18,(x0+x1)/2,x1-22)]
    for v_,a,b in((pale,y0,(y0*2+y1)/3),(pale,(y0*2+y1)/3,(y0+2*y1)/3),(chaude,(y0+2*y1)/3,y1)): B(v_,min(f+s*3,f+s*6),a+10,lo+44,max(f+s*3,f+s*6),b-10,lo+160); B(noir,min(f,f+s*9),a,lo+100,max(f,f+s*9),b,lo+105)
    u=(-.345*s,-.939*s,0); w=(u[1],-u[0],0); c=(f-s*24,s*118,lo+216); L.boite(noir,c,u,Z3,w,(-92,-34,-20),(112,30,0)); titre('SUBWAY',c[0]+w[0]*4+u[0]*6,c[1]+w[1]*4+u[1]*6,lo+221,170,34,ivoire,-110+(0 if s>0 else 180),'ExtraBold',5); B(noir,min(f-s*8,f),y0+4,lo+180,max(f-s*8,f),y1-4,lo+204); titre('TIMES SQ - 42 ST',f-s*9,(y0+y1)/2,lo+192,150,11,blanc,-90*s,ep=.6)
    lampe(f+s*60,(y0+y1)/2,lo+150,34,(1,.86,.6),20); lampe(f-s*70,(y0+y1)/2,lo+150,20,(1,.8,.5),20); lampe(s*800,s*40,lo+90,90,(1,.8,.5),20)
kiosque_metro(1); kiosque_metro(-1)
# affiches et graffitis sur les culées
image('avis',-548,-170,lo+110,60,72,90,.1); image('affiche1',-548,120,lo+100,80,112,90,.1); image('affiche2',548,-150,lo+100,80,112,-90,.1); image('affiche1',548,190,lo+110,60,84,-90,.1)
# ------------------------------------------------ marquises des deux grandes arches
laitf=mm('bronze clair',(112,96,70),.5,.4); PLATRE=mat('platre clair',(202,168,130),.9,tex='concrete_wall_006',ech=300,force=.4,brosse=.25)
PORC=mat('pierre du porche',(84,92,86),.88,tex='concrete_wall_006',usure=.6); PORCC=mat('pierre du porche moulures',(102,110,102),.88,tex='concrete_wall_006',usure=.7)
def marquise(s):
    """porche de pierre sombre : large ouverture à coins arrondis, auvent mince en sourcil, croissant noir à lames, tirants (B004, B030, B108)"""
    X=lambda x:s*x+(0 if s>0 else -92); f=-548 if s>0 else -532; k=48; Y=lambda t:s*(1351+362*t); g=lambda t:718+62*max(0,1-abs(t/.84)**3)**.85
    def bb(m,x0,x1,y0,y1,z0,z1): B(m,min(X(x0),X(x1)),min(s*y0,s*y1),z0,max(X(x0),X(x1)),max(s*y0,s*y1),z1)
    def tire(m,x0,x1,d0,d1,h=g):       # moulure qui suit la courbe du sourcil
        for i in range(k):
            a,b=-1+2*i/k,-1+2*(i+1)/k; P=[(X(x),Y(t),h(t)+d) for t in(a,b) for x,d in((x0,d0),(x1,d0),(x1,d1),(x0,d1))]; L.poly(m,P,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+([(0,1,2,3)] if i==0 else [])+([(4,5,6,7)] if i==k-1 else []))
    # sourcil mince (45 de haut), plat au milieu, qui retombe sur deux épaulements ; dessous, croissant noir à lames, puis linteau
    tire(PORC,-672,f+4,0,20); tire(PORC,f-30,f+12,-2,9); tire(PORCC,f-30,f+24,9,20); tire(PORC,f-34,f+36,20,36); tire(PORCC,f-40,f+28,36,45)
    lame=mat('lames du porche',(20,20,22),.6,brosse=.1)
    for i in range(k):
        a,b=-1+2*i/k,-1+2*(i+1)/k
        if abs(a)<.86 and abs(b)<.86: L.poly(lame,[(X(f-20),Y(a),712),(X(f-20),Y(b),712),(X(f-20),Y(b),g(b)+4),(X(f-20),Y(a),g(a)+4)],[(0,1,2,3)])
    for j in range(14): t=-.76+1.52*j/13; bb(fer,f-20,f-6,1351+362*t-3,1351+362*t+3,712,g(t)+2)
    tire(fer,f-12,f-5,-34,-29,lambda t:max(g(t),748)); bb(PORC,f-34,f-2,1000,1702,686,712); bb(PORCC,f-34,f+5,994,1708,704,714); bb(PORC,-700,f-30,1001,1701,690,704)
    for y in(1000,1702): bb(PORC,f-60,f+8,y-26,y+26,690,722); bb(PORCC,f-64,f+14,y-32,y+32,714,724)
    for y in(1018,1684): bb(PORCC,-676,f-8,y-15,y+15,650,692); bb(PORC,-676,-606,y-17,y+17,600,652); tube([(X(f-14),s*y,g((y-1351)/362)+30),(X(-690),s*y,930)],3.2,fer)      # consoles et tirants
    arche(min(s*1050,s*1652),max(s*1050,s*1652),hi,556,704,PORC,X(-650),64,s,PORCC,.44,k=40,ex=3.6,lm=.035)          # grande ouverture presque rectangulaire
    for y0,y1 in((992,1050),(1652,1710)): bb(PORC,-714,-650,y0,y1,hi,704); [bb(PORCC,-716,-644,y0,y1,z,z+5) for z in range(int(hi)+44,690,50)]
    # intérieur du hall : arcs doubleaux, lanternes, lumière dorée
    [bb(PORC if s<0 else PLATRE,x-14,x+14,y-(0 if y<1300 else 12),y+(12 if y<1300 else 0),hi,700) for x in(-900,-1160) for y in(1052,1650)]
    for x in(-740,-900,-1150,-1330): lampe(X(x),s*1351,630,60 if s>0 else 84,(1,.87,.72) if s>0 else (1,.72,.5),30)
    for y in(1070,1632): pass
seulement('photo',marquise,1); seulement('photo',marquise,-1); pilier_bossage(1); pilier_bossage(-1)
# ------------------------------------------------ entrées d'angle à fronton (Oracle au nord-est, Astral au sud-ouest) et leurs statues
def entree(m,m2):
    """repère : façade vers -y, milieu de l'ouverture à l'origine"""
    for x in(-70,70): B(m,x-24,-34,0,x+24,30,18); tour(x,-10,18,[(18,0),(19,6),(15,10),(14,60),(12.5,146),(16,150),(20,158)],m2,16); B(m,x-22,-32,176,x+22,20,190)
    B(m,-110,-34,190,110,30,214); B(m2,-118,-42,214,118,30,226); L.poly(m2,[(a,y,z) for y in(-42,20) for a,z in((-118,226),(118,226),(0,272))],[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2)]); B(m,-160,-6,0,-94,60,300); B(m,94,-6,0,160,60,300); B(m,-160,-6,226,160,60,312); B(m2,-170,-18,300,170,60,320)
    B(BOISN['mur'],-46,20,0,46,28,190); B(mat('interieur orange',(214,120,52),.8,emi=.5),-42,17,4,42,20,182); [B(menu,-42,14,z,42,18,z+4) for z in(52,64,150)]; B(menu,-52,-30,0,-44,18,184); B(BOISN['mur'],44,-60,0,49,18,184); B(m,-120,-66,-6,120,-34,6)
    lampe(0,-150,150,22,(1,.8,.6),20); lampe(0,-40,60,16,(1,.62,.32),16)
piece('entree oracle',lambda:entree(ORA['mur'],ORA['pierre'])); piece('entree astral',lambda:entree(BRUN['mur'],BRUN['pierre']))
def drape(m):
    """figure taillée à facettes : tête penchée entre les mains, coudes écartés, buste drapé pris dans le mur (B058)"""
    def barre(a,b,ra,rb,n=5):          # membre taillé : prisme effilé à n pans
        d=Vector(b)-Vector(a); u=d.cross(Vector((0,1,.2))).normalized(); w=d.cross(u).normalized(); P=[tuple(Vector(p)+u*r*cos(2*pi*k/n)+w*r*sin(2*pi*k/n)) for p,r in((a,ra),(b,rb)) for k in range(n)]; L.poly(m,P,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))])
    def bloc(z0,z1,l0,l1,y0,y1): L.poly(m,[(-l0,20,z0),(l0,20,z0),(l0*.7,y0,z0),(-l0*.7,y0,z0),(-l1,20,z1),(l1,20,z1),(l1*.7,y1,z1),(-l1*.7,y1,z1)],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(2,1,5,6),(0,3,7,4),(1,0,4,5)])
    bloc(12,64,58,44,-34,-26); bloc(64,104,44,66,-26,-12); bloc(104,124,66,30,-12,-20)          # drapé, buste, épaules
    for x in(-30,-10,12,32): barre((x,-34,12),(x*.5,-24,84),7,3,4)
    bloc(110,138,20,30,-48,-68); bloc(138,170,30,18,-68,-42); barre((0,-64,146),(0,-76,122),5,8,4)          # tête penchée en avant, nez
    for s_ in(1,-1): barre((s_*56,-6,112),(s_*74,-36,56),15,11); barre((s_*74,-36,54),(s_*22,-62,118),11,7.5); barre((s_*24,-60,112),(s_*17,-58,140),10,6,4); barre((s_*20,-56,150),(s_*26,-30,128),9,7,4)
    B(m,-80,-34,-10,80,30,12)
def fondre(f,m,vox=1.9,tours=5):
    """réunit les pièces construites par f en un seul volume lissé, comme une pierre taillée"""
    L.vider(); av=set(bpy.data.objects); f(); L.vider(); new=[o for o in bpy.data.objects if o not in av]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[]; F_=[]
    for o in new:
        e=o.evaluated_get(dg); me=e.to_mesh(); k=len(V); V+=[tuple(v/K for v in o.matrix_world@q.co) for q in me.vertices]; F_+=[tuple(k+i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    for o in new: bpy.data.objects.remove(o)
    o=objet('fondu',V,F_,m); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox*K; q.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=tours; return o
def gargouille(m):
    """figure accroupie : genoux très écartés, pieds joints, un bras replié devant le torse, les deux poings serrés sur deux colonnettes, tête ronde penchée à grosses mèches ; hauteur 110 (HD)"""
    def corps():
        S_=lambda x,y,z,r_,sz=1:sphere(x,y,z,r_,m,sz,0,3); S_(0,-4,22,19,.8); S_(0,-9,38,17,1.1); S_(0,-13,56,20,.85); S_(-9,-26,59,8,.8); S_(9,-26,59,8,.8); S_(0,-20,74,8)
        for s_ in(1,-1):
            membre((s_*10,-6,20),(s_*45,-30,40),[(0,13),(.4,13.5),(.8,10),(1,8.6)],m); S_(s_*45,-30,40,9.4); membre((s_*45,-30,40),(s_*21,-24,6),[(0,9),(.3,10),(.7,6.6),(1,5.4)],m); S_(s_*20,-26,5,6.4,.8); membre((s_*20,-26,5),(s_*28,-46,2),[(0,6),(.6,6.4),(1,4.4)],m)
            S_(s_*20,-13,67,9.4); S_(s_*30,-26,79,6.8,1.1)
        membre((-20,-13,67),(-37,-20,50),[(0,8),(.5,8.4),(1,6.6)],m); S_(-37,-20,50,7); membre((-37,-20,50),(-30,-26,78),[(0,6.6),(.35,7),(1,4.4)],m)          # bras gauche de l'image : coude bas, poing haut
        membre((20,-13,67),(35,-22,47),[(0,8),(.5,8.4),(1,6.6)],m); S_(35,-22,47,7); membre((35,-22,47),(30,-26,78),[(0,6.6),(.35,7),(1,4.4)],m); membre((35,-24,47),(2,-32,46),[(0,6),(.5,6),(1,4)],m)
        S_(0,-28,87,12.5,1.15); S_(0,-37,82,5.4,1.3); S_(0,-36,78,6.4,.7); membre((-7,-37,90),(7,-37,90),[(0,2.6),(.5,3.2),(1,2.6)],m); S_(0,-40,85,3.2,1.3)
        for x,y,z,q in((-12,-24,95,8),(12,-24,95,8),(0,-24,101,10),(-17,-23,86,7.4),(17,-23,86,7.4),(-18,-24,76,6),(18,-24,76,6),(-8,-32,99,6),(8,-32,99,6),(-21,-22,68,4.6),(21,-22,68,4.6)): S_(x,y,z,q)
    B(m,-58,-46,-12,58,20,0); B(m,-64,-52,-18,64,20,-12); fondre(corps,m,1.7,4)
    for s_ in(1,-1): tour(s_*30,-26,0,[(5.4,0),(5.4,4),(3.6,7),(3.4,60),(3.4,118),(5.6,122),(5.6,128)],m,14); [tube([(s_*30+4.4*cos(t),-31+q*3.6,76+q*1.2) for t in(0,1,2,3.1)],2.2,m) for q in range(0,1)]
marbre=mat('marbre gris',(186,170,158),.8,brosse=.25,sale=.7)
piece('gargouille',lambda:gargouille(marbre)); piece('drapee oracle',lambda:drape(ORA['pierre'])); piece('drapee astral',lambda:drape(BRUN['pierre']))
poser('entree oracle',650,738,hi,-47); poser('entree astral',-650,-738,hi,133); image('libellule',806,2470,1550,400,672,207,.5,46,noir); VUE['photo']+=[poser('drapee oracle',640,728,hi+318,-47,1.12),poser('drapee astral',-640,-728,hi+318,133,1.12)]; [spot(sg*560,sg*640,hi+250,sg*640,sg*728,hi+420,110,(1,.8,.6),80,14) for sg in(1,-1)]
# ------------------------------------------------ le visage de l'Oracle, le pan coupé (d'est en ouest : normale vers le sud-ouest)
def visage():
    """œil géant sculpté : globe en amande sous une paupière lourde, grosse poche en croissant, plis de peau à droite et dessous ; relief calculé sur une grille (u,v)"""
    N_=110; M_=110; V=[];F_=[]; g=lambda x,s:math.exp(-(x/s)**2); haut_=lambda u:10+30*max(0,1-((u+14)/82)**2)**.8; bas_=lambda u:10-17*max(0,1-((u+14)/82)**2)**.9
    def h(u,v):
        r=((u+12)/108)**2+((v-4)/84)**2; z=56*max(0,1-r)**.45; H=haut_(u); B_=bas_(u); dans=B_<v<H and abs(u+14)<82
        if dans: z=z-15+4*g(v-12,14)                                                                       # globe en retrait
        else:
            if v>=H: z+=(15*g(v-H-5,7)-7*g(v-H-20,6))*g(max(0,abs(u+14)-78),12)+10*g(v-H-32,12)*g(u+14,90)                             # paupière du haut, son pli, l'arcade
            else: z+=9*g(v-B_+4,5)*g(max(0,abs(u+14)-78),12)+17*g(v-B_+34,24)*g(u+10,84)                # bord et poche du bas
        z+=20*g(u-88,9)*g(v-6,30)+10*g(u-104-.15*v,8)*g(v-4,34)
        a_=atan2(v-4,u-66); r_=hypot(u-66,v-4)
        if abs(a_)<1.35: z+=36*g(r_-46,36)*(.62+.38*cos(a_*7.5))*min(1,(1.35-abs(a_))*3)                     # patte d'oie : plis en éventail au coin de l'œil, jusqu'à l'angle du mur
        z+=54*g(v-64-26*(1-((u+10)/120)**2),17)*g(u+10,105)-9*g(v-44-22*(1-((u+10)/115)**2),7)*g(u+10,85)      # arcade sourcilière, creux de l'orbite dessous
        if v<-30:                                                                                                     # joue : grands plis tombants qui se perdent dans le mur, bord déchiré
            b_=atan2(u-4,-(v-60)); bord_=1-(min(0,v+52)/(108+7*cos(b_*11)))**2-((u-4)/132)**2; z+=min(1,(-30-v)/22)*min(1,max(0,(r-.55)/.6))*58*max(0,bord_)**1.15*(.8+.2*cos(b_*13+.6+.02*v))
        return z
    for j in range(M_+1):
        for i in range(N_+1): u=-138+296*i/N_; v=-172+292*j/M_; V.append((u,-h(u,v),v))
    for j in range(M_):
        for i in range(N_): k=j*(N_+1)+i; F_.append((k,k+1,k+N_+2,k+N_+1))
    objet('visage',V,F_,mat('visage',(104,114,122),.75,brosse=.2,sale=.75),lisse=True)
    om=mat('pli paupiere',(34,46,56),.8,brosse=0); tube([(u,-h(u,haut_(u)+1)-.5,haut_(u)+.5) for u in range(-94,68,6)],3,om); tube([(u,-h(u,haut_(u)+21)+1,haut_(u)+21) for u in range(-92,70,6)],2,om); tube([(u,-h(u,bas_(u)-1)+.5,bas_(u)-1) for u in range(-88,62,6)],1.4,om)
    for m,r,e in((mat('iris',(38,56,72),.6,brosse=.3),23,1.2),(mat('pupille',(10,14,20),.5,brosse=0),10,2.2)):
        P=[(-10+r*cos(2*pi*k/32),13+r*sin(2*pi*k/32)) for k in range(32)]; P=[(u,min(haut_(u)-1,max(bas_(u)+1,v))) for u,v in P]; c=(-10,-h(-10,13)-e,13); L.poly(m,[(u,-h(u,v)-e,v) for u,v in P]+[c],[(k,(k+1)%32,32) for k in range(32)])
piece('visage',visage)
nx,ny=-.685,-.729; mxo,myo=671,758; RO=-43.2          # pan coupé nord-est : milieu, normale
def pan(d,z,e=16): u=(cos(radians(RO)),sin(radians(RO))); return mxo+u[0]*d+nx*e,myo+u[1]*d+ny*e,z
def hautes_enseignes():
    ljn=mat('lettres oracle',(214,188,130),.7,emi=.07,brosse=.12,sale=0); poser('visage',*pan(0,1290,8),RO,1.06); gothique('The New',*pan(-6,1672),58,ljn,RO,4); gothique('York',*pan(6,1604),58,ljn,RO,4); gothique('Oracle',*pan(0,1470),112,ljn,RO,4)
    # au sud-ouest : JAZZ RECORDS sur le pan coupé, la cariatide dessous, ZAP SODA sur la façade nord
    q=lambda d,z,e=30:(-pan(d,z,e)[0],-pan(d,z,e)[1],z); image('jazz',*q(-72,1800,92),276,1060,RO+180,.62,8,noir)
    u=(-cos(radians(RO)),-sin(radians(RO)),0); w=(-nx,-ny,0); c=q(-72,1800,60); L.boite(noir,c,u,Z3,w,(-150,-546,-60),(150,546,26)); og=neon((255,150,60),2.2); P=lambda a,b:tuple(c[k]+u[k]*a+w[k]*30+Z3[k]*(b+546) for k in range(3))        # caisson et charpente de néon en triangle
    for e in(0,14): tube([P(-120+e*1.6,8+e),P(120-e*1.6,8+e),P(0,300-e*2.4),P(-120+e*1.6,8+e)],3.4,og)
    [tube([P(-a,b),P(a,b)],3,og) for a,b in((78,100),(44,184))]; [tube([P(a,8),P(a,100 if abs(a)>40 else 184)],3,og) for a in(-76,-38,0,38,76)]; tube([P(-26,300),P(26,300)],3,og); lampe(*P(0,130),60,(1,.6,.3),40)
    poser('gargouille',*q(-66,966,44),RO+180,2.55); c=(*q(-66,0,0)[:2],0); NI=peint('niche',(176,150,130),taille=(200,90),joints='pierre',trait=.25); L.boite(NI,c,u,Z3,w,(-150,925,14),(150,1275,20))
    for a in(-142,142): L.boite(TOURB['pierre'],c,u,Z3,w,(a-22,925,10),(a+22,1290,96)); L.boite(TOURB['pierre'],c,u,Z3,w,(a-28,925,8),(a+28,950,104))
    for zb_,zh,e_ in((925,944,128),(908,925,116),(888,908,96),(862,888,74)): L.boite(BRUN['pierre'],c,u,Z3,w,(-176+(944-zh)*.5,zb_,0),(176-(944-zh)*.5,zh,e_))
    spot(*q(-66,960,240),*q(-66,1110,40),95,(1,.84,.7),80,16);  image('zap',-818,-616,1430,212,722,180,.55,8)
    # SALT & CHALK, deux fois : pan coupé nord-ouest et façade ouest
    ble=mat('lettres sel',(232,198,116),.7,emi=.1,brosse=.12,sale=0); br=mm('ombre lettres',(60,36,30)); ro=mat('rouge sel',(206,72,46),.6,emi=.5,brosse=.1,sale=0)
    for x,y,r,E_ in((1130,-634,180,1.2),(584,-1290,-90,1.24)):
        u=(cos(radians(r)),sin(radians(r))); w=(u[1],-u[0]); a=lambda d,e=6:(x+u[0]*d+w[0]*e,y+u[1]*d+w[1]*e)
        for t,z,l,h in(('SALT&',1252,250*E_,138),('CHALK',1104,236*E_,142)): titre(t,*a(0,22),z,l,h,ble,r,'Black',14,br,5)
        for d in(1,-1): p,q_=(d*230,1400),(d*14,900); L_=math.dist(p,q_); v=((q_[0]-p[0])/L_,(q_[1]-p[1])/L_); L.boite(bois,(*a(p[0],4),p[1]),(u[0]*v[0],u[1]*v[0],v[1]),(*w,0),(-u[0]*v[1],-u[1]*v[1],v[0]),(0,0,-13),(L_,16,13))      # potence en V
        titre('RITUAL',*a(-68*E_,24),1008,96*E_,38,ro,r,'ExtraBold',7,br,3); titre('SUPPLIES',*a(52*E_,24),1008,130*E_,38,ro,r,'ExtraBold',7,br,3)
        for d,z,R_ in((-152*E_,1240,44),(156*E_,1276,54),(4,926,46)):
            c=a(d,10); U=(*u,0); W=(*w,0); n=24; plaque(br,[(R_*cos(2*pi*k/n),R_*sin(2*pi*k/n)) for k in range(n)],8,(*c,z),U,Z3,W); tube([(c[0]+U[0]*R_*cos(2*pi*k/n)+W[0]*9,c[1]+U[1]*R_*cos(2*pi*k/n)+W[1]*9,z+R_*sin(2*pi*k/n)) for k in range(n+1)],3,ro)
            f=[(R_*.6*(1 if k%2==0 else .42)*cos(pi/2+pi*k/5),R_*.6*(1 if k%2==0 else .42)*sin(pi/2+pi*k/5)) for k in range(10)] if d==4 else ([(-14,12),(14,12),(0,-14)] if d>0 else None)
            if f: plaque(ble,f,10,(*c,z),U,Z3,W)
            else: [plaque(ble,[(p+4.4*cos(pi*k/4),q_+4.4*sin(pi*k/4)) for k in range(8)],10,(*c,z),U,Z3,W) for p,q_ in((0,14),(-7,2),(7,2),(-13,-10),(0,-10),(13,-10))]
    # hôtel : BARONNE HOTEL en néon vert sur le toit
    v=neon((70,190,158),.5); 
    for t,z,l in(('BARONNE',1926,400),('HOTEL',1796,300)): o_=titre(t,-1090,672,z,l,104,v,0,'Medium',0); o_.data.fill_mode='NONE'; o_.data.extrude=0; o_.data.bevel_depth=.028; o_.data.bevel_resolution=1
    [B(fer,x,676,1604,x+7,684,2000) for x in(-1290,-1090,-892)]; [B(fer,-1300,677,z,-880,682,z+5) for z in(1732,1862,1994)]; [tube([(x,680,1960),(x,760,1610)],3,fer) for x in(-1287,-1087,-889)]; [lampe(x,600,1860,9,(.3,1,.8),40) for x in(-1200,-980)]; AIR.append((-1090,660,1860,(.2,1,.75),1.0,520,0))
    # bannières du mur ouest, tournées vers le sud : CACAO FAIRY, RED BEE, la robe ; œil violet
    image('cacao',-440,-1000,1430,250,142,48,.3,6); image('redbee',-440,-1000,1262,262,174,48,.3,6); image('robe',-300,-905,1280,96,376,48,.3,6); [tube([(-530,y,z),(-440,-1006,z),(-300,-914,z)],4,fer) for z in(1172,1352,1504) for y in(-1060,)]
    vi=neon((236,90,255),1.8); f=lambda a,b:(-478+a*1.2*.36,-1590+a*1.2*.93,1010+b*1.2); B(fer,-508,-1600,960,-504,-1580,1070); tube([f(44*cos(t),20*sin(t)) for t in [pi*k/12 for k in range(25)]],5,vi); tube([f(13*cos(t),13*sin(t)) for t in [pi*k/8 for k in range(17)]],3,vi); tube([f(-46+i*9.2,30+14*sin(pi*i/10)) for i in range(11)],5,vi); tube([f(-4,-20),f(0,-46),f(6,-20)],4,vi); lampe(-440,-1590,1010,12,(.85,.3,1),20)
    # nord : CATALYST, Cassandra ; est : SANGUINE
    r=neon((255,70,50),.9); b=mm('fond enseigne',(40,24,28)); ol=mm('auvent olive',(78,82,56),.85); L.poly(ol,[(-560,2150,716),(-560,2470,716),(-352,2470,650),(-352,2150,650),(-560,2150,704),(-560,2470,704),(-352,2470,622),(-352,2150,622)],[(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2),(2,6,7,3)]); [tube([(-356,y,640),(-548,y,560)],2.4,fer) for y in(2160,2460)]; B(b,-352,2134,734,-342,2482,826)          # marquise de cinéma au-dessus du trottoir
    o_=titre('CATALYST',-338,2308,780,300,60,mat('creme neon',(250,214,186),.4,0,.9,brosse=0,sale=0),90,'Medium',0); o_.data.fill_mode='NONE'; o_.data.extrude=0; o_.data.bevel_depth=.02; o_.data.bevel_resolution=1; [tube([(-337,2146-d,744-d*.6),(-337,2470+d,744-d*.6),(-337,2470+d,816+d*.6),(-337,2146-d,816+d*.6),(-337,2146-d,744-d*.6)],2,r) for d in(0,8)]; lampe(-270,2308,740,4,(1,.3,.2),24)
    [B(fer,x,2137,738,x+3,2140,824) for x in(-540,-350)]; [lampe(-450,y,600,5,(1,.7,.42),12) for y in(2220,2400)]
    j=neon((236,196,110),.6); bl=neon((70,150,245),.8); ble_=neon((150,200,250),.5); x0=500; zs=1318; z1,z0=zs+62,zs-7*78-54; B(b,x0-46,2474,z0,x0+46,2488,z1+20)
    for y,r_ in((2472,0),(2490,180)): [titre(c,x0,y,zs-i*78,54 if c!='I' else 14,64,j,r_,'Black',3) for i,c in enumerate('SANGUINE')]
    for y in(2470,2492):
        for e,n_ in((0,bl),(9,ble_)): tube([(x0-50-e,y,z0+20),(x0-50-e,y,z1-8),(x0-40,y,z1+16)],2.4,n_); tube([(x0+50+e,y,z0+20),(x0+50+e,y,z1-8),(x0+40,y,z1+16)],2.4,n_)
        for a_ in(-2,-1,0,1,2): tube([(x0+a_*9-4,y,z0+18),(x0+a_*17-5,y,z0-44+abs(a_)*13),(x0+a_*17,y,z0-62+abs(a_)*13),(x0+a_*17+5,y,z0-44+abs(a_)*13),(x0+a_*9+4,y,z0+18)],3,ble_)          # pied : cinq lames serrées en éventail (B037, B039)
        for sg,zb_ in((1,z1+14),):       # trois trapèzes emboîtés, de plus en plus larges et bas (HD)
            for a0,a1,h in((21,45,146),(33,69,112),(43,88,88)): (a0,a1,h)=(a0,a1,h) if sg>0 else (a0*.9,a0*1.15,h*.62); T_=[(-a0,0),(-a1,h),(a1,h),(a0,0)]; tube([(x0+a_,y,zb_+sg*b_) for a_,b_ in T_+T_[:1]],3.4,ble_)
            if y==2470 and sg>0: plaque(b,[(x0-43,zb_),(x0-88,zb_+sg*86),(x0-69,zb_+sg*86),(x0-69,zb_+sg*110),(x0-45,zb_+sg*110),(x0-45,zb_+sg*144),(x0+45,zb_+sg*144),(x0+45,zb_+sg*110),(x0+69,zb_+sg*110),(x0+69,zb_+sg*86),(x0+88,zb_+sg*86),(x0+43,zb_)],6,(0,2484,0),X3,Z3,(0,-1,0))
    [B(fer,x0+46,2476,z,566,2484,z+8) for z in(z0+80,z1-40)]; lampe(x0-10,2410,1080,30,(.5,.7,1),40); lampe(x0-10,2540,1080,40,(.5,.7,1),40)
    # sud : THE SUCCUBUS, LOLO NOIR, fiole
    m=neon((255,80,190),1.8); x0=-424; je=neon((232,200,120),.55); ro_=neon((255,54,74),.85)          # enseigne pendante, étranglée entre THE et SUCCUBUS, flammes rouges au sommet, pied en treillis
    g_=[(790,20),(800,38),(818,46),(930,46),(946,40),(955,31),(964,40),(980,46),(1106,46),(1122,38),(1131,27),(1140,38),(1156,46),(1272,46),(1290,38),(1302,20)]; C_=[(-a,z) for z,a in g_]+[(a,z) for z,a in g_[::-1]]+[(-20,790)]; vi_=neon((190,90,255),1.6)
    for y in(-2334,-2308): tube([(x0+a,y,z) for a,z in C_],3,m); tube([(x0+a*1.22,y,z+(-6 if z<800 else 0)) for a,z in C_],2.4,vi_); [tube([(x0+a*.55,y,1306),(x0+a*1.02,y,1380+40*(3-abs(a)/16)*.6),(x0+a*1.1,y,1400+44*(3-abs(a)/16)),(x0+a*.8+6,y,1350),(x0+a*.6+7,y,1306)],1.8,ro_) for a in(-48,-32,-16,0.1,16,32,48)]
    plaque(b,[p for p in C_[:-1]][::-1],22,(x0,-2310,0),X3,Z3,(0,-1,0)); [titre(c,x0,y,1270-i*39.5-(18 if i>2 else 0),42 if c!='I' else 10,34,je,r,'Medium',2.5) for y,r in((-2333,0),(-2309,180)) for i,c in enumerate('THESUCCUBUS')]
    [tube([(x0+a,-2321,790),(x0+c,-2321,690)],4,fer) for a in(-46,0,46) for c in(-46,0,46)]; [tube([(-478,-2321,z),(x0,-2321,z)],5,fer) for z in(690,790,1130,1290)]
    sg_=neon((255,62,84),2.1); xs=-496; [tube([(xs,-2010+R_*cos(t),950+R_*sin(t)) for t in [2*pi*k/40 for k in range(41)]],3.6,sg_) for R_ in(120,131)]; [tube([(xs,-2010+a*1.7*e,950+c*1.7*e) for a,c in((-13,70/e),(-13,24),(-52,-36),(52,-36),(13,24),(13,70/e))],3.4,sg_) for e in(1,.86)]; [tube([(xs,-2010+46*cos(t),922+h_*sin(t)) for t in [2*pi*k/24 for k in range(25)]],3.2,sg_) for h_ in(26,)]; lampe(-440,-2010,900,16,(1,.2,.34),30)          # sigle du club : cercle barré, devant le fond de l'arche (B124, B128)
    titre('LOLO NOIR',-508,-1700,860,180,44,neon((255,120,220),1.8),90,CAL,4)
    # MIDAS au loin, enseignes sur les toits
seulement('photo',hautes_enseignes)
# ------------------------------------------------ enseignes à hauteur de rue
ljn=mat('lettres oracle',(214,188,130),.7,emi=.07,brosse=.12,sale=0); seulement('photo',lambda:([gothique(t,534,1410+d,z,k,ljn,-90,1.8) for t,d,z,k in(('The New',8,838,29),('York',-6,809,29),('Oracle',0,762,49))], [gothique(t,1090+d,620,z,k,ljn,0,1.8) for t,d,z,k in(('The New',-8,908,35),('York',5,872,35),('Oracle',0,814,59))]))      # au-dessus du toit coupé : leur ombre s'y lisait en vue de haut
titre('SUBWAY',538,2022,646,186,40,mat('lettres subway',(196,178,134),.8,brosse=.12,sale=0),-90,'Bold',4,noir,3); B(noir,536,1936,584,546,2108,618); titre('TIMES SQ-42 ST STATION',534,2022,601,156,15,blanc,-90,'SemiBold',.6); B(peint('fond du portail',(168,140,108),None,aplats=.06),640,1925,hi,652,2118,574); [B(BOISN['pierre'],540,y-9,hi,650,y+9,574) for y in(1926,2118)]; lampe(585,2022,556,46,(1,.84,.62),10); lampe(500,2022,520,14,(1,.84,.62),16); lampe(470,2022,520,3,(1,.84,.6),14)
rose=neon((255,84,130),1.15); 
for t,y,z,l,h in(('Night',-2040,690,124,54),('Club',-1992,640,104,48)): o_=titre(t,-468,y,z,l,h,rose,90,SCR,1.6); o_.data.shear=.26; o_.data.offset=-.006; o_.rotation_euler[1]=0
[tube([(-468,-1948,612),(-468,-2052,609)],1.4,rose) for q in(0,)]
seulement('photo',lambda:[lampe(x,-2010,z,p,(1,.24,.75),30) for x,z,p in((-620,500,20),(-900,430,80),(-1300,330,80),)])      # du dessus, une version calmée est dans bleue_nuit.py
def astral():
    """enseigne en écriture liée, d'un seul trait de pinceau, inclinée vers le haut (B090, B109)"""
    T=[([(-4,4),(4,2),(14,20),(28,46),(40,63),(43,44),(42,18),(45,3),(52,6),(62,20),(66,27),(65,16),(72,7),(64,1),(57,4)],1),([(-14,20),(4,29),(30,24),(52,29)],.7),([(72,7),(82,14),(93,40),(96,54),(92,32),(90,10),(96,2),(106,12),(111,27),(115,21),(123,24),(122,9),(128,2),(136,10)],.95),([(80,37),(94,40),(112,45)],.7),([(154,22),(144,26),(135,14),(140,3),(150,8),(155,24),(153,8),(159,2),(168,12),(180,42),(181,62),(174,60),(172,32),(175,8),(183,2),(198,14)],.95)]
    c,s=cos(.2),sin(.2); or_=mm('or astral',(206,140,84),.4,.3,emi=.1); om=mm('bois sculpte ombre',(70,44,32),.8)
    for P,e in T:
        Q=[P[0]]+P+[P[-1]]; R_=[]
        for i in range(1,len(Q)-2):
            for t in(0,.2,.4,.6,.8): R_.append(tuple(.5*(2*Q[i][k]+(Q[i+1][k]-Q[i-1][k])*t+(2*Q[i-1][k]-5*Q[i][k]+4*Q[i+1][k]-Q[i+2][k])*t*t+(3*Q[i][k]-Q[i-1][k]-3*Q[i+1][k]+Q[i+2][k])*t**3) for k in(0,1)))
        R_.append(P[-1]); W_=[e*(1.25 if a[1]>b[1] else .8) for a,b in zip(R_,R_[1:])]; W_=[W_[0]]+W_
        for x,m,r_ in((-470,or_,4.4),(-476,om,5.2),(-482,om,5.2),(-488,om,5)): tube([(x,-1318+((a-96)*c-(b-26)*s)*.92,690+((a-96)*s+(b-26)*c)*.92) for a,b in R_],r_,m,W_)
astral(); lampe(-600,-1318,540,46,(1,.72,.4),24); lampe(-460,-1318,560,16,(1,.7,.4),14); [lampe(x,-1340,560,70,(1,.7,.4),30) for x in(-800,-1100)]
[lampe(x,1420,530,150,(1,.6,.3),30) for x in(700,960,1260)]
image('leech',-484,-1170,560,70,150,90,.12,4,menu); image('invisible',-508,-1540,556,50,98,90,.08,4,menu); image('leech',-516,-1085,560,72,150,90,.12,4,menu)
[(image(n,x,2108,584,96,176,0,.05,6,menu),lampe(x,2096,690,7,(1,.74,.46),8)) for n,x in(('affiche2',-655),('affiche1',-775))]
# échafaudage DRUG STORE, au bout de la rue est
dv=mm('drug store',(52,96,82),.6); B(dv,1960,-640,560,2460,-600,640); titre('DRUG STORE',2210,-598,600,420,52,creme,180,'Black',5); [B(fer,x-4,-636,hi,x+4,-628,560) for x in range(1970,2460,80)]; lampe(2200,-540,540,70,(1,.8,.5),20)
# ------------------------------------------------ détails de façade : escaliers de secours, tuyaux, câbles, climatiseurs, tuyaux de descente
def secours(n=4):
    """escalier de secours en fer, façade vers -y"""
    for k in range(n):
        z=k*124; B(fer,-80,-52,z,80,-2,z+4); [B(fer,-80+i*16,-52,z+4,-78.6+i*16,-50.6,z+40) for i in range(11)]; B(fer,-80,-53,z+38,80,-50,z+42); [B(fer,x,-52,z+38,x+2,-2,z+42) for x in(-80,78)]
        if k<n-1: s=1 if k%2 else -1; [tube([(s*54,y,z+4),(-s*46,y,z+128)],1.8,fer) for y in(-46,-26)]; [B(fer,s*54-s*i*10-4,-46,z+4+i*12,s*54-s*i*10+4,-26,z+6+i*12) for i in range(10)]
        [tube([(x,-50,z),(x,-2,z-30)],1.6,fer) for x in(-78,78)]
piece('secours',secours)
def details():
    for x,y,r in((620,-2420,-90),(-516,-1690,90),(566,2230-3000,0),(1100,-2134,180),(1560,630,0),(-1700,-640,180)):
        if (x,y)!=(566,-770): poser('secours',x,y,760,r)
    q=random.Random(9)
    for x,y0,y1,z in((-300,1180,-1180,0),): pass
    for y,z0,z1 in((1980,860,820),(-2260,880,930)): tube([(-560 if y<0 else -690,y,z0)]+[((-560 if y<0 else -690)*(1-t)+566*t,y+20*sin(t*3),z0+(z1-z0)*t-120*4*t*(1-t)*.35) for t in [k/12 for k in range(1,12)]]+[(566,y,z1)],1.1,fer)
seulement('photo',details)
for x,y,z1 in((546,1700,690),(546,1880,690),(-546,-1600,690),(-546,-1860,690),(-674,1660,690),(570,-1660,690),(570,-1930,690),(-546,2150,690)): s=-1 if x>0 else 1; tube([(x+s*8,y,hi),(x+s*8,y,z1)],4,fer); [tour(x+s*8,y,z,[(6,0),(6,5)],fer,8) for z in range(int(hi)+40,int(z1),90)]
# ------------------------------------------------ fonds de rue
def fonds():
    vu=dict(vitre=None)
    def tourF(P,z,S,on=.2,pas=88,fin=None,**k): ilot(P,hi,[F(26,t='plein'),F(150,fw=80,fh=116,pas=pas*1.2,on=.6),CO(22,18)]+[F(122,fw=46,fh=80,pas=pas,on=on,**k)]*z+(fin or [CO(54,46)]),S)
    # nord : immeuble à l'affiche Cassandra, immeuble rouge, gare à dôme bleu
    tourF([(-900,3220),(-500,3220),(-130,3500),(-420,3820),(-900,3720)],4,dict(mur=mat('brun cassandra',(110,82,72),.9,tex='concrete_wall_006'),pierre=mat('brun cassandra taille',(138,108,94),.88,tex='concrete_wall_006')),.5,pil=2,fin=[CO(26,20),F(230,t='arc',fw=66,fh=190,pas=104,on=1.0,croix=(2,3)),CO(66,60,mod=34)]); tourF([(-350,4200),(280,4200),(280,4700),(-350,4700)],7,ROUGE); tourF([(380,4200),(690,4200),(690,4700),(380,4700)],8,ROUGE,.5)
    r=degrees(atan2(280,370)); image('cassandra',-279,3350,1130,230,430,r,.55,8); image('immortal',-279,3350,822,210,146,r,.4,8)
    ilot([(-2000,3300),(-1000,3300),(-1000,4200),(-2000,4200)],hi,[F(150),F(118,pas=90),F(118,pas=90),F(118,pas=90)]*4,SOMBRE); ilot([(1800,2900),(2700,2600),(2900,3700),(1900,3700)],hi,[F(150),F(118,pas=90),F(118,pas=90)]*4+[CO(50,40)],GRIS)
    for k,(x,y,l,z,S) in enumerate(((-1500,5200,520,26,GRIS),(-780,5600,480,31,GRIS),(-150,6000,420,38,GRIS),(330,5700,380,27,TOURB),(-1150,3400,300,20,SOMBRE),(2300,4300,600,20,GRIS),(-420,7600,520,48,GRIS),(150,8200,420,40,GRIS),(-1200,7400,460,40,GRIS))): ilot([(x-l/2,y),(x+l/2,y),(x+l/2,y+l),(x-l/2,y+l)],hi,[F(150,t='plein')]+[F(128,fw=44,fh=88,pas=100,on=.16,orne=0,pil=2)]*z+[CO(60,50)],S)
    for k,(x,y,l,z,S) in enumerate(((1500,-3500,520,20,GRIS),(820,-4700,500,17,SOMBRE),(300,-5600,520,24,ROUGE),(-350,-5900,480,20,SOMBRE),(-2200,-4600,600,20,GRIS))): ilot([(x-l/2,y-l),(x+l/2,y-l),(x+l/2,y),(x-l/2,y)],hi,[F(150,t='plein')]+[F(128,fw=44,fh=88,pas=100,on=.1,orne=0)]*z+[CO(60,50)],S)
    # rotonde géante baignée de bleu : tambour percé d'arcades, coupole à nervures, lanternon
    ga=mat('gare',(62,104,168),.9,tex='concrete_wall_006',ech=400,force=.4,brosse=.25,emi=.3); bv=mat('verriere bleue',(96,170,255),.4,0,1.1,brosse=.1,sale=0); cx,cy,R_=950,6934,1080; n=26
    tour(cx,cy,hi,[(R_,0),(R_,2160),(R_+40,2180),(R_+40,2230)],ga,52); tour(cx,cy,3380-360,[(R_+10,0),(R_+66,20),(R_+66,60),(R_+30,80)],ga,52); tour(cx,cy,3380,[(R_+20,0),(R_-10,40)]+[((R_-10)*cos(t),40+620*sin(t)) for t in(.12,.3,.5,.7,.9,1.1,1.3)]+[(190,650),(190,760),(214,780),(120,900),(30,960),(6,1120)],ga,52)
    for k in range(n):
        t=2*pi*k/n; u=(-sin(t),cos(t),0); w=(cos(t),sin(t),0); o=(cx+w[0]*(R_-4),cy+w[1]*(R_-4),2560); plaque(bv,[(-88,0),(88,0)]+[(88*cos(a),300+88*sin(a)) for a in [pi*q/8 for q in range(9)]],30,o,u,Z3,w); L.boite(ga,(cx+w[0]*R_,cy+w[1]*R_,2540),tuple(u[q]*cos(pi/n)+w[q]*sin(pi/n) for q in range(3)),Z3,w,(-24+R_*sin(pi/n),0,-60),(24+R_*sin(pi/n),480,30)); [L.boite(noir,o,u,Z3,w,(d-4,0,28),(d+4,380,34)) for d in(-30,30)]
        tube([(cx+w[0]*(R_-6)*cos(a),cy+w[1]*(R_-6)*cos(a),3420+626*sin(a)) for a in(.05,.3,.6,.9,1.2)],16,ga)
    spot(420,5400,2400,900,6400,3300,9000,(.36,.62,1),110,200); tourF([(560,4760),(1500,4760),(1500,5300),(560,5300)],14,ROUGE,.45,pas=96); tour(860,4900,2340,[(96,0),(96,190),(4,280)],bois,18); [B(fer,860+a*70-6,4900+b*70-6,2140,860+a*70+6,4900+b*70+6,2350) for a in(1,-1) for b in(1,-1)]
    # le petit restaurant CROWLEY'S en wagon (nord), son jumeau au sud
    poser_diner(1,"CROWLEY'S")
    # sud : BOLT, HEX JAZZ, affiches, lueur orangée entre deux tours reliées par un pont
    fonte=dict(mur=mat('fonte noire',(44,42,46),.6,brosse=.3),pierre=mat('fonte noire moulures',(60,56,58),.55,brosse=.3)); P_=[(-20,-3500),(480,-3240),(900,-3240),(900,-3800),(-20,-3800)]
    z=ilot(P_,hi,[F(20,t='plein'),F(156,fw=150,fh=140,pas=178,y0=8,on=.9,croix=(4,2),cad=9,store=.5,marge=20,orne=0,vitre=VITR),F(20,t='plein'),F(96,fw=150,fh=70,pas=178,y0=10,on=1.6,croix=(3,1),cad=8,store=0,segment=1,orne=0,marge=20,vitre=VITR),CO(30,30)],fonte,para=0); ilot(P_,z,[F(124,fw=46,fh=84,pas=84,on=.3,pil=2,orne=0)]*9+[CO(60,60,mod=34)],ROUGE)
    ilot([(-600,-3640),(-600,-4250),(-150,-4250),(-150,-3640)],hi,[F(230,t='plein'),CO(16,14)]+[F(196,fw=52,fh=132,pas=92,on=.55,pil=2)]*4+[CO(90,80,mod=30)],ROUGE); boutique_angle()
    a=degrees(atan2(260,500)); image('hexbleu',96,-3440+20,1486,156,560,a+180,.7,8); image('vicious',192,-3386+20,1022,330,330,a+180,.6,8); q=mm('ivoire enseigne',(178,172,160),.6,emi=.28); x0=-330
    ov=mat('ovale bolt',(118,130,138),.7,emi=.3,brosse=.2,sale=0); plaque(noir,[(x0+206*cos(t),1652+104*sin(t)) for t in [2*pi*k/40 for k in range(40)]],8,(0,-3680,0),X3,Z3,Y3); plaque(ov,[(x0+196*cos(t),1652+94*sin(t)) for t in [2*pi*k/40 for k in range(40)]],8,(0,-3672,0),X3,Z3,Y3); plaque(noir,[(x0+44+a*1.5,1662+c*1.5) for a,c in((-14,-34),(2,-4),(-10,-2),(12,34),(6,8),(16,8))],6,(0,-3644,0),X3,Z3,Y3); titre('BOLT',x0,-3640,1660,300,176,q,180,'Bold',10,noir,5); titre('IMPORTED ELIXIRS',x0,-3636,1566,310,34,q,180,'Black',6); [tube([(x,-3694,1500),(x,-3660,1740)],5,fer) for x in range(-520,-130,78)]; spot(x0,-3480,1460,x0,-3650,1640,120,(1,.8,.55),80,20)
    # grand mur monumental éclairé d'orange, fente vitrée au milieu, gradins sombres au sommet
    om=lueur('mur orange',(222,98,26),(-200,1400),1500,.42); om2=lueur('mur orange moulures',(228,108,36),(-200,1400),1500,.46); VS=vitrail('vitrail du sud',.2,(226,170,96),(96,72,52)); B(om,-1000,-4900,hi,-470,-4620,2900); B(om,-100,-4900,hi,360,-4620,2900); B(om,-470,-4900,2700,-100,-4620,2900)
    for x0,x1,e in((-620,-470,34),(-100,40,34),(-1000,-900,20),(260,360,20)): B(om2,x0,-4620,hi,x1,-4620+e,2620); B(om2,x0-14,-4620,2620,x1+14,-4600+e,2690)
    B(om2,-1010,-4620,2690,370,-4560,2740); B(om2,-1010,-4620,2830,370,-4530,2900); B(VS,-470,-4690,1000,-100,-4680,2700); [B(noir,-470+k*52.8,-4684,1000,-460+k*52.8,-4672,2700) for k in range(8)]; [B(noir,-470,-4684,z,-100,-4670,z+9) for z in range(1000,2700,118)]; B(noir,-360,-4690,1000,-250,-4664,1720)
    for k,(e,h) in enumerate(((120,120),(300,260))): B(om2,-1040+e,-4940,2900,400-e,-4700,2900+h)
    for x,l,z in((-1330,560,30),(760,520,32)): ilot([(x-l/2,-5300),(x+l/2,-5300),(x+l/2,-4760),(x-l/2,-4760)],hi,[F(150,t='plein')]+[F(130,fw=46,fh=92,pas=100,on=.14,orne=0,pil=2)]*z+[CO(70,56)],SOMBRE)
    lampe(-120,-4380,900,700,(1,.5,.18),120)
    # abri de trottoir en travaux, le long du camion
    vt=mm('palissade verte',(58,86,70),.8); B(vt,420,-2960,hi+176,560,-2560,hi+206); [B(vt,424,y,hi,434,y+10,hi+176) for y in range(-2950,-2560,96)]; B(vt,420,-2960,hi+206,428,-2560,hi+262); [tube([(429,y,hi+4),(429,y+96,hi+172)],2,fer) for y in(-2950,-2758)]
    # devanture bleue SCBS BAR, au pied de l'angle sud-ouest
    tl=mm('toile blanche',(206,200,188),.9); u=(-.891,-.454,0); w=(.454,-.891,0); o=(-805,-2466,hi)
    titre('SCBS BAR',-805+w[0]*8,-2466+w[1]*8,672,230,44,ivoire,degrees(atan2(u[1],u[0])),'Bold',5); [plaque(tl,[(-62,0),(62,0),(62,-8)]+[(62-q*24.8/2,-8-(16 if q%2 else 4)) for q in range(11)]+[(-62,-8)],70,tuple(o[k]+u[k]*c+w[k]*4+Z3[k]*236 for k in range(3)),u,Z3,w) for c in(-176,0,176)]
    ilot([(-2700,-3000),(-1800,-3000),(-1800,-3800),(-2700,-3800)],hi,[F(150),F(118,pas=90),F(118,pas=90)]*4+[CO(50,40)],SOMBRE)
def boutique_angle():
    """boutique basse au pied de l'immeuble BOLT : devanture sombre, grandes vitres claires, enseigne rose ; conduits et pagode accrochés plus haut"""
    d=BOISN['mur']; m=BOISN['pierre']; B(d,-640,-3660,hi,-60,-3540,590); B(m,-652,-3660,584,-50,-3524,606); B(m,-640,-3546,540,-60,-3532,556)
    for i,x in enumerate((-600,-500,-300,-200)): B(chaude,x,-3541,hi+44,x+70,-3537,540); [B(menu,x+q,-3540,hi+44,x+q+4,-3533,540) for q in(0,22,44,66)]; B(menu,x,-3540,480,x+70,-3533,485)
    B(m,-410,-3541,hi,-330,-3536,540); B(pale,-398,-3538,hi+60,-342,-3534,520); B(noir,-590,-3560,606,-316,-3534,820); titre("DELICATESSEN",-452,-3528,752,250,64,neon((255,70,60),1.8),180,'Bold',3); [tube([(-584,-3530,z),(-322,-3530,z)],2.4,neon((255,70,60),1.8)) for z in(708,796)]; lampe(-452,-3470,740,22,(1,.25,.2),30); lampe(-330,-3440,520,60,(1,.6,.4),20); lampe(-560,-3440,480,40,(1,.7,.4),20)
    for z in(1000,1040): tube([(-604,-3700,z),(-680,-3700,z+6),(-760,-3700,z-10),(-800,-3700,z-60)],12,laiton)
    for k,(l,z) in enumerate(((90,1080),(66,1124),(40,1164))): L.poly(fer,[(-700+a*l*f,-3700+b*l*f,z+q) for f,q in((1,8),(1,0),(.35,30)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,9,8),(1,2,10,9),(2,3,11,10),(3,0,8,11),(7,6,5,4)]); B(fer,-700-l*.4,-3700-l*.4,z-22,-700+l*.4,-3700+l*.4,z+2)
    tour(-700,-3700,1190,[(6,0),(2,50)],fer,8); lampe(-700,-3600,1010,60,(1,.5,.18),30)
def poser_diner(s,t):
    def d():
        c=mm('diner',(150,152,156),.35,.5); r=mm('diner rouge',(120,44,42),.5); B(r,-380,-90,0,380,90,44); B(c,-380,-92,44,380,92,56); B(menu,-376,-88,56,376,88,128); [B(verre2 if i%3 else pale,-370+i*62,-91,60,-316+i*62,-87,124) for i in range(12)]; [B(froide,-370+i*62,87,60,-316+i*62,91,124) for i in range(12)]; B(c,-384,-96,128,384,96,140); n=8
        for i in range(n): a,b=pi*i/n,pi*(i+1)/n; L.poly(c,[(x,94*cos(v),140+44*sin(v)) for x in(-384,384) for v in(a,b)],[(0,1,3,2)])
        for x in(-384,384): L.poly(c,[(x,94*cos(pi*i/n),140+44*sin(pi*i/n)) for i in range(n+1)],[tuple(range(n+1))])
        [tube([(-384,y,134),(384,y,134)],2.4,neon((255,80,70),1.3)) for y in(-98,98)]; titre(t,150,-100,196,190,42,creme,0,'Black',4); B(noir,50,-96,170,250,-90,222); lampe(0,-160,110,14,(.9,.86,.8),20)
    piece('diner'+t,d); poser('diner'+t,s*350,s*3690,hi,(27 if s>0 else 207))
seulement('photo',fonds)
# ------------------------------------------------ à l'ouest le grand pont suspendu, à l'est l'arbre mort et le quartier rouge
def grande_pile():
    """à l'ouest (la rue s'y resserre en canyon, B056), la pile de brique du grand pont, deux ogives, et ses câbles qui viennent vers la ville"""
    m=peint('pile du pont',(120,104,102),'brique',(120,40),ecart=.06,trait=.25,sale=0,fissures=0,usure=0); c=mat('cable du pont',(22,17,26),.9,brosse=0,sale=0); x=-6400; cy=330; [B(m,x-130,cy+a,0,x+130,cy+b,3050) for a,b in((-520,-390),(-70,70),(390,520))]
    for a in(-230,230): arche(cy+a-160,cy+a+160,1750,2250,2760,m,x+130,260,1,None,1.35); arche(cy+a-160,cy+a+160,0,700,1000,m,x+130,260,1,None,1.0); B(m,x-130,cy+a-160,1000,x+130,cy+a+160,1120)
    B(m,x-150,cy-540,2740,x+150,cy+540,2800); B(m,x-170,cy-560,3030,x+170,cy+560,3110); B(m,x-120,cy-480,3110,x+120,cy+480,3190); [B(m,x-160,cy+a-30,0,x+160,cy+a+30,2980) for a in(-455,0,455)]
    for y in(cy-420,cy+420):
        P=[(x+2600*t,y+(y-cy)*.9*t,3040-2300*(1-(1-t)**2)) for t in [k/16 for k in range(17)]]; tube(P,17,c); tube([(x-2600*t,y,3040-2300*(1-(1-t)**2)) for t in [k/16 for k in range(17)]],17,c); [tube([p,(p[0],p[1],620)],5,c) for p in P[1:12]]
    for k,(x,y,l,h) in enumerate(((-3900,-1150,520,2100),(-4700,-1050,460,2900),(-7600,-700,420,3300),(-5400,1250,520,3000),(-3800,1250,560,1900),(-8200,1100,600,3000))): ilot([(x-l/2,y-l/2),(x+l/2,y-l/2),(x+l/2,y+l/2),(x-l/2,y+l/2)],hi,[F(150,t='plein')]+[F(134,fw=46,fh=92,pas=100,on=.07,orne=0,pil=2)]*int((h-520)/134)+[CO(60,50)],(GRIS,TOURB)[k%2])
def lointains():
    grande_pile(); ilot([(-3100,1600),(-2790,1600),(-2790,2600),(-3100,2600)],hi,[F(150,fw=70,pas=110,on=.5)]+[F(118,pas=92,on=.3)]*9+[CO(50,40)],SOMBRE); lampe(-1500,2040,520,220,(.62,.2,1),40); lampe(-1000,2050,560,110,(.6,.24,.95),30)
    a=mat('pont suspendu',(66,58,76),.9,brosse=.2,sale=0); ca_=mat('cables sombres',(16,12,20),.9,brosse=0,sale=0); x0=-5200
    for y in(-900,1500):
        for d in(-90,90): B(a,x0-50,y+d-34,0,x0+50,y+d+34,1700)
        [B(a,x0-40,y-120,z,x0+40,y+120,z+50) for z in(700,1100,1500,1680)]
    ca=lambda y:1690-980*(1-((y-300)/1200)**2); P=[(x0,y,ca(y)) for y in range(-900,1501,100)]; [tube([(p[0]+d,*p[1:]) for p in P],17,ca_) for d in(-40,40)]; [tube([(p[0],p[1],p[2]),(p[0],p[1],640)],7,ca_) for p in P]; B(a,x0-60,-3500,600,x0+60,3500,650); tube([(x0,-900,1690),(x0,-3300,640)],17,ca_); tube([(x0,1500,1690),(x0,3400,640)],17,ca_)
    for i in range(60): B(a,x0-55,-3500+i*116,650,x0-50,-3490+i*116,720)
    for s in(1,-1):
        for k,(x,w,z,S) in enumerate(((2300,420,8 if s<0 else 2,ROUGE),(2900,500,13 if s<0 else 3,SOMBRE),(3600,560,17 if s<0 else 5,TOURB if s<0 else GRIS),(4400,620,21 if s<0 else 8,SOMBRE))):
            for t in(1,-1):
                if s>0 and t>0 and k==0: continue             # place du mur rouge (bout_est)
                if x<2784 and s*t!=0 and any(dedans(s*(x+w/2),t*(700+100),c) for c in COQUE): continue
                y0=(560,470,420,380)[k] if s<0 else 640+k*20; ilot([(s*x,t*y0),(s*(x+w),t*y0),(s*(x+w),t*(y0+600)),(s*x,t*(y0+600))],hi,[F(150,fw=70,pas=110,on=.5)]+[F(118,pas=92,on=.35)]*z+[CO(50,40)],S,lambda a,b:abs(a[1])>1100 and abs(b[1])>1100)
    e=mm('ecorce',(46,38,42),.95); q=random.Random(12)
    def branche(p,d,r,n):
        o=[p]; 
        for _ in range(4): d=(d[0]+q.uniform(-.3,.3),d[1]+q.uniform(-.3,.3),d[2]+q.uniform(-.1,.2)); l=r*9; p=tuple(a+b*l for a,b in zip(p,d)); o.append(p)
        tube(o,r,e,[1,.9,.8,.7,.6])
        if n: [branche(o[k],(d[0]+q.uniform(-1,1),d[1]+q.uniform(-1,1),d[2]*.6+q.uniform(0,.5)),r*.58,n-1) for k in(2,3,4)]
    branche((3000,60,hi),(0,0,1),21,4)
    m=mm('treillis rouge',(96,52,52)); [tube([(-4300,-300+i*60,900),(-4300,-300+i*60,1500)],5,m) for i in range(6)]; [tube([(-4300,-300,900+i*100),(-4300,0,900+i*100)],5,m) for i in range(7)]
    chaut=mat('silhouettes',(58,56,80),1,brosse=0,sale=0); horizon(chaut,mat('fenetres loin',(255,190,120),.5,0,.8,brosse=0,sale=0),64,6500,11000)
    for x,y in((-4300,900),(-4700,-1300),(4300,1100),(5200,-900)): tour(x,y,1500,[(110,0),(110,190),(4,270)],SOMBRE['mur'],14); [B(fer,x+a*80-6,y+b*80-6,1100,x+a*80+6,y+b*80+6,1500) for a in(1,-1) for b in(1,-1)]
seulement('photo',lointains)
def bout_est():
    """extrémité est, côté nord (B066) : grand mur rouge lisse à soubassement et corniche, quai de livraison éclairé d'une applique, étages de pierre au-dessus ; urne sur son piédestal au bord du terre-plein"""
    m=peint('mur rouge lisse',(134,82,68),None,aplats=.05,teinte=.1,usure=.9,fissures=0,coulures=.06,sale=.22,pied=(hi,hi+430,.74,1.08)); m2=peint('mur rouge moulures',(142,92,78),None,aplats=.05,fissures=0,coulures=.05); y=640; x0,x1,xa,xb=1836,2790,2250,2516; zh=664
    B(m,x0,y,hi-40,xa,y+60,826); B(m,xb,y,hi-40,x1,y+60,826); B(m,xa,y,zh,xb,y+60,826); [B(m2,a,y-10,hi-6,b,y+4,hi+34) for a,b in((x0,xa-14),(xb+14,x1))]; B(m2,x0-6,y-14,790,x1,y+4,806); B(m2,x0-6,y-24,806,x1,y+4,830)
    som=peint('quai sombre',(112,62,46),None,aplats=.06,fissures=0,coulures=.1)          # quai : renfoncement, porte à lames, applique
    B(som,xa,y+150,hi-10,xb,y+160,zh+20); B(som,xa-12,y+50,hi-10,xa,y+160,zh+20); B(som,xb,y+50,hi-10,xb+12,y+160,zh+20); B(som,xa,y+50,zh,xb,y+160,zh+12); B(beton,xa,y+4,hi-10,xb,y+158,hi+5); [B(noir_,xa+30,y+148,z,xb-30,y+151,z+2) for z in range(int(hi)+30,int(zh)-30,24)]
    B(laiton,(xa+xb)/2-5,y+138,560,(xa+xb)/2+5,y+150,584); sphere((xa+xb)/2,y+136,586,6,ampoule,1.2,0,2); lampe((xa+xb)/2,y+118,584,16,(1,.6,.34),8); lampe((xa+xb)/2,y-150,560,60,(1,.72,.56),40)
    ilot([(x0,y+16),(x1,y+16),(x1,y+640),(x0,y+640)],830,[F(26,t='plein'),F(150,fw=66,fh=112,pas=132,on=.35,croix=(2,2)),BD,F(150,fw=66,fh=112,pas=132,on=.3,croix=(2,2)),F(150,fw=66,fh=112,pas=132,on=.2,croix=(2,2)),CO(54,48,mod=34)],GRIS)
    for a,b in((x0+60,x0+190),): B(caisse_g,a,y-70,hi+6,a+64,y-18,hi+58); B(caisse_g,a+70,y-64,hi+6,b,y-20,hi+50)
    c=peint('pierre urne',(150,140,132),None,aplats=.05,fissures=0,coulures=.06); x,y=2676,96; B(c,x-46,y-46,hi-40,x+46,y+46,hi+16); B(c,x-36,y-36,hi+16,x+36,y+36,hi+112); B(c,x-44,y-44,hi+112,x+44,y+44,hi+126); tour(x,y,hi+126,[(26,0),(26,6),(14,14),(11,24),(18,32),(38,44),(50,64),(53,84),(48,92),(58,98),(60,104),(50,106)],c,28)
    B(c,x-20,y-420,hi-30,x+20,y-46,hi+58); B(CREPIC,x-26,y-420,hi+58,x+26,y-46,hi+70)          # muret du terre-plein
caisse_g=mm('caisse grise',(120,116,110),.8); seulement('photo',bout_est)
# ------------------------------------------------ vus du dessus : toits habillés à la hauteur mesurée
SUR_TOIT=[]
def toits():
    q=random.Random(21); al=mm('gaine',(96,100,112),.6,.2)
    for i,(e,_) in enumerate(J['bats']):
        x0,x1,y0,y1=bbox(e); n=int((x1-x0)*(y1-y0)/60000)
        for _ in range(n*3):
            x,y=q.uniform(x0,x1),q.uniform(y0,y1)
            if not all(dedans(x+a,y+b,e) for a in(-60,60) for b in(-60,60)): continue
            if any(a<x<c and b<y<d for a,b,c,d in COUVERTS) or any(hypot(x-a,y-b)<150 for a,b in SUR_TOIT): continue
            SUR_TOIT.append((x,y)); t=q.random()
            if t<.3: B(al,x-28,y-20,704,x+28,y+20,736); cyl(x,y,736,14,5,fer)
            elif t<.45: tour(x,y,704,[(38,0),(38,8),(36,60),(40,64),(3,92)],bois,16)
            elif t<.6: B(ROUGE['mur'],x-16,y-16,704,x+16,y+16,760); B(GRIS['pierre'],x-20,y-20,756,x+20,y+20,764)
            elif t<.8: B(menu,x-34,y-24,704,x+34,y+24,712); B(chaude if q.random()<.6 else verre,x-28,y-18,712,x+28,y+18,716)
            else: tube([(x-50,y,714),(x+50,y,714),(x+50,y+40,714)],5,al)
seulement('haut',toits)
# ------------------------------------------------ éclairage des façades et de la rue
def succube():
    """façade monumentale de pierre rose : grande arche à claveaux, faisceaux de pilastres, frise à denticules, porte violette"""
    P=mat('pierre rose',(150,84,104),.88,tex='concrete_wall_006',usure=.6); C=mat('pierre rose moulures',(176,106,124),.88,tex='concrete_wall_006',usure=.7); D=mat('pierre rose joints',(138,76,96),.9,tex='sandstone_blocks_05',taille=(120,52)); f=-484; y0,y1=-2350,-1690; c=-2010; r=165
    arche(c-r,c+r,700,1040,1330,P,f,60,1); B(D,f-60,y0,hi,f,-2190,700); B(D,f-60,-1840,hi,f,y1,700); B(P,f-60,y0,700,f,c-r,1330); B(P,f-60,c+r,700,f,y1,1330); B(mat('fond du sigle',(66,30,46),.85,brosse=.3),f-66,c-r-4,700,f-26,c+r+4,1230)
    for i in range(15):                # claveaux
        a,b=pi*(i+.06)/15,pi*(i+.94)/15; q=lambda t,R_,d:(f+d,c+R_*cos(t),1040+R_*sin(t)); L.poly(C,[q(t,R_,d) for d in(-4,16) for t,R_ in((a,r-6),(b,r-6),(b,r+58),(a,r+58))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    B(C,f-4,c-r-58,1018,f+20,c-r+6,1040); B(C,f-4,c+r-6,1018,f+20,c+r+58,1040); B(C,f-10,c-20,1186,f+30,c+20,1276)
    for y in(-2330,-2276,-2222,-1826,-1772,-1718):      # pilastres cannelés, bases et chapiteaux à degrés
        B(P,f-4,y-20,hi,f+30,y+20,1300); [B(C,f+28,y+d-3,470,f+35,y+d+3,1220) for d in(-11,0,11)]
        for z,h,o in((hi,40,14),(428,14,8),(1230,14,7),(1256,18,12),(1282,22,18)): B(C,f-4,y-20-o*.6,z,f+30+o,y+20+o*.6,z+h)
    B(C,f-20,y0-10,1304,f+44,y1+10,1330); B(P,f-20,y0,1330,f+30,y1,1400); [B(C,f+28,y,1340,f+48,y+26,1392) for y in range(y0+6,y1-20,46)]
    for z,h,o in((1400,14,52),(1414,20,66),(1434,12,80)): B(C,f-40,y0-o*.4,z,f+o,y1+o*.4,z+h)
    n=BOISN['mur']; B(n,f-30,-2190,600,f+12,-1840,772); B(n,f-30,-2190,hi,f,-2076,600); B(n,f-30,-1944,hi,f,-1840,600); B(C,f-6,-2196,770,f+24,-1834,786); B(BOISN['pierre'],f-2,-2190,598,f+17,-1840,606); [B(BOISN['pierre'],f-2,y,hi+30,f+5,y+70,588) for y in(-2178,-1928)]; B(mat('porte violette',(96,50,120),.8,emi=.09),f-190,-2076,hi,f-184,-1944,600); [B(P,f-190,y-6,hi,f,y+6,600) for y in(-2080,-1940)]; [B(n,f-184,y-26,hi,f-176,y+26,560) for y in(-2043,-1977)]; [B(C,f-4,y-8,hi,f+8,y+8,600) for y in(-2072,-1948)]; [B(C,f-178,c-62,z,f-175,c+62,z+4) for z in(420,440,556)]; lampe(f-90,c,560,34,(.72,.3,1),16)
    for y in(-2300,-2100,-1920,-1740): spot(f+150,y,430,f,y,960,300,(1,.24,.6),66,30)
    lampe(f+40,c,500,40,(.75,.3,1),30); lampe(f-10,c,1080,40,(1,.25,.45),30); spot(f+190,-2200,1000,f,-2100,1380,150,(1,.3,.7),95,30)
seulement('photo',succube)
def coin_affiches():
    """entre THE SUCCUBUS et le bout sud : devanture noire, colonne d'affiches de spectacle, présentoir, potelets à corde"""
    n=BOISN['mur']; m=BOISN['pierre']; x=-508; B(n,-560,-2560,hi,x,-2356,690); B(m,-560,-2566,676,x+14,-2350,700); [B(m,x-2,y-7,hi,x+8,y+7,676) for y in(-2556,-2460,-2362)]; B(m,x-2,-2556,hi+36,x+6,-2362,hi+44)
    for k,(y,z,nom) in enumerate(((-2528,620,'affiche2'),(-2492,628,'avis'),(-2530,560,'moji'),(-2490,566,'affiche1'),(-2528,500,'avis'),(-2491,500,'leech'),(-2430,600,'wushu'),(-2392,612,'affiche2'),(-2412,540,'invisible'))): image(nom,x+1,y,z,31,48,90,.1,3,PAPIER)
    lampe(x+70,-2460,650,26,(1,.72,.46),20); [tour(x+44,y,hi+6,[(10,0),(10,3),(2,5),(2,42),(4,45),(0.5,48)],laiton,10) for y in(-2550,-2480,-2410)]; [tube([(x+44,y+70*t,hi+46-34*t*(1-t)*1.6) for t in [k/8 for k in range(9)]],1.8,mm('cordon',(120,34,40))) for y in(-2550,-2480)]
seulement('photo',coin_affiches)
def lumieres():
    spot(-280,1500,1500,-722,1410,1930,1700,(.74,.84,1),70,40); spot(-300,820,1300,-800,776,1700,500,(.74,.84,1),70,40); spot(560,3100,1100,800,2480,1700,1100,(.86,.9,1),120,60); spot(470,2330,1000,560,2420,1650,420,(.5,.8,1),100,30); spot(-560,1900,1500,-860,1360,1950,700,(.74,.84,1),90,40)     # pignon blanc et coupole de l'hôtel, immeuble de l'affiche à la libellule
    for x,y,z,p in((-640,900,1650,80),(-640,1700,1650,80),(-655,1410,1660,60),(-900,600,1650,70),(-1240,600,1650,60)): lampe(x,y,z,p,(.92,.95,.9),26)          # pied du toit blanc éclairé d'en bas
    for x,y,p in((1840,-560,46),(1650,-545,36),(-1840,560,30)): lampe(x,y,560,p,(1,.74,.6),40)          # lueur rougeâtre du bout est (B083)
    for y in range(700,1950,110): spot(-470,y,890 if 1000<y<1700 else 740,-690,y,1130,200,(.92,.95,.84),100,26)          # hôtel : lumière froide verdâtre
    for y in(700,840,980,1720,1860): spot(-520,y,396,-690,y,600,40,(.9,.95,.88),110,20)
    for x in(-760,-920,-1080,-1240): spot(x,540,396,x,652,600,60,(.9,.95,.88),110,20)
    for x in range(-1400,-700,140): spot(x,560,752,x,652,1080,190,(.92,.95,.84),95,26)
    for x,y,tx,ty in((820,-560,900,-690),(700,-660,790,-800),(560,-800,640,-950),(500,-1020,592,-1020)): spot(x,y,760,tx,ty,1160,420,(1,.76,.50),105,40)
    for x,p in((1050,460),(1180,380),(1360,150),(1540,150)): spot(x,-530,740,x,-640,1160,p,(1,.76,.50) if x<1250 else (1,.7,.5),105,40)
    for d,z,p in((-60,1010,900),(60,1010,900)): a=pan(d,z,230); b=pan(d*.2,1290,0); spot(*a,*b,p*.6,(.36,.72,1),84,30)                                   # visage : lumière bleue
    a=pan(0,1780,260); spot(*a,*pan(0,2000,0),900,(.35,.68,1),100,30); a=pan(0,1420,300); spot(*a,*pan(0,1560,0),500,(1,.86,.6),70,24)
    for y in(1000,1200,1400,1600): spot(430,y,900,556,y,1500,300,(.36,.6,1),90,30)
    for x in(860,1080): spot(x,470,900,x,648,1450,420,(.34,.6,1),95,40)          # face sud de l'Oracle, bleutée (B054)
    for y in(-1000,-1240,-1440): spot(-400,y,740,-530,y,1150,130,(1,.7,.5),95,26)
    for y in(-1140,-1360,-1560,-1760,-1900): spot(440,y,890 if y>-1700 else 740,592,y,1240,440,(1,.76,.52),110,44)
    for y in(-2200,-2400,-2600,-2850): spot(430,y,430,634,y,700,420,(.32,.5,1),110,30); spot(420,y,970,600,y,1330,520,(.52,.68,1),110,30)          # sud-est : pied des colonnes baigné de bleu
    for x,y in((480,-1250),(480,-1500),(480,-1800),(880,-560),(1200,-540)): spot(x,y,430,x+(130 if x<500 else 0),y+(0 if x<500 else -90),720,150,(.6,.66,1),110,30)      # pied de Salt & Chalk
    for y in(2250,2450,2700): spot(-430,y,740,-560,y,1100,260,(.8,.8,1),95,26); lampe(-430,y,560,110,(1,.62,.46),24)
    for x,p in((-200,3000),(150,3000),(530,2400)): spot(x*.6,3560,640,x,4200,1000,p*.7,(1,.62,.46),90,40)          # bout nord : brique rouge éclairée, dôme bleu
    spot(-700,1950,640,-720,2120,560,260,(1,.66,.5),110,24); spot(-420,3950,500,-600,3500,900,700,(1,.7,.5),90,30)
    for y in(1700,2000,2250): spot(430,y,740,560,y,1150,100,(.9,.8,.8),95,26)
    spot(250,3150,620,720,2450,900,2600,(.5,.66,1),100,60); spot(420,2900,560,900,2560,700,1200,(.5,.66,1),110,50)          # bas de l'immeuble à la libellule, baigné de bleu (HD)
    spot(-60,3200,1000,-300,3355,1100,900,(1,.8,.6),80,24); q=lambda d,z,e:(-pan(d,z,e)[0],-pan(d,z,e)[1],z); spot(*q(0,1200,330),*q(0,1540,0),900,(1,.8,.55),90,24); spot(*q(0,980,200),*q(0,1080,0),200,(1,.9,.8),90,20); spot(-960,-420,1000,-960,-640,1360,600,(.8,.9,1),90,24); spot(-360,-1700,1000,-400,-1440,1250,600,(1,.9,.8),90,24)
    for s in(1,-1):
        for y in(1500,1760,2300): lampe(s*470,s*y,470,9,(1,.7,.46),26); lampe(-s*500,s*y,470,9,(1,.7,.46),26)
        for x in(700,900,1300,1600,2000): lampe(s*x,s*560,470,14,(1,.7,.46),26); lampe(-s*x,s*560,470,14,(1,.74,.54),26)
        spot(-s*380,s*1351,430,-s*560,s*1351,760,260,(1,.9,.76),115,34)          # façade des porches
        for x in(-420,-140,140,420): spot(x,s*520,500,x,s*212,640,150,(1,.9,.72),90,30)             # faces du pont
        for x in(1420,1700,1980): spot(x*s,-s*430,560,x*s,-s*212,520,34,(1,.9,.8),110,24)                  # rampes crépies, éclairées chaud côté rue
        lampe(s*1135,0,540,60,(1,.8,.62),20); lampe(-s*1135,0,540,60,(1,.8,.62),20)
        for y in(-120,60): lampe(s*90,s*y,480,17,(.88,1,.66),40); lampe(-s*350,s*y,480,17,(.88,1,.66),40)
seulement('photo',lumieres)
# lueur ronde derrière les nuages, plein sud, entre les deux tours (B022) ; assez loin pour échapper à la brume
def lune():
    """grande lune voilée : disque sans bord net, mangé par des bancs de brume"""
    m=_mat0('lueur du sud',(246,190,88),.9,0,.46,brosse=0,sale=0); N=commun._N(m); b=N.t.nodes['Principled BSDF']; f=N.n('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value=.5; t=N.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.011; t.inputs['Detail'].default_value=4; p=N.n('ShaderNodeMapping'); p.inputs['Scale'].default_value=(1,1,3); N.ln(N.n('ShaderNodeNewGeometry').outputs['Position'],p.inputs[0]); N.ln(p.outputs[0],t.inputs['Vector'])
    v=N.math('SUBTRACT',1.0,f.outputs['Facing']); v=N.math('MULTIPLY',v,N.math('MULTIPLY_ADD',t.outputs[0],1.3,.15),clamp=True); N.ln(N.math('POWER',v,2.6,clamp=True),b.inputs['Alpha']); sphere(237-16130,2414-153470,96000,23500,m,1,0,4)
seulement('photo',lune)
