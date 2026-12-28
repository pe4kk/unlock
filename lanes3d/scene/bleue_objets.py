# Objets de Broadway, modélisés ici un par un. Repère local : posé en z=0, l'avant vers +x (véhicules) ou vers -y (kiosques, enseignes).
SER='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'; SCR='/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf'
P_=lambda c,s=1:[(x,z) for x,z in c]
def mm(nom,c,rug=.6,met=0,**k): return mat(nom,c,rug,met,**{'brosse':.18,**k})
phare2=mm('optique eteinte',(96,94,92),.25); jaune,noir,blanc=mm('jaune taxi',(230,174,46),.42),mm('noir laque',(26,25,32),.4),mm('blanc casse',(206,198,178)); chrome=mm('chrome',(186,188,196),.28,.55); jante=mat('enjoliveur',(186,186,188),.4,0,.02,brosse=0,sale=0); pneu=mm('pneu',(24,23,28),.9); rouge_=mm('rouge',(158,46,38),.8); phare0=mat('phare eteint',(206,204,190),.25,0,.08,brosse=0,sale=0); phare=mat('phare',(206,190,120),.3,0,.16,brosse=0,sale=0); phare1=mat('phare coeur',(255,246,206),.3,0,.9,brosse=0,sale=0); feu=mat('feu rouge',(170,36,28),.3,0,.12,brosse=0,sale=0); vitre_=mat('vitre auto',(40,50,66),.12,brosse=.1,sale=0)
vert_=mm('vert fonce',(48,78,62)); cone_=mm('orange cone',(206,84,40)); lampion=mat('lanterne',(226,234,242),.4,0,.5,brosse=0,sale=0); ampoule=mat('ampoule',(255,214,130),.4,0,1.6,brosse=0,sale=0); bleute=mat('lampe bleue',(190,216,255),.4,0,4,brosse=0,sale=0)
def profil(c,y0,y1,m,b=5,seg=2):
    """silhouette (x,z) épaissie entre y0 et y1, arêtes arrondies"""
    n=len(c); c=c if aire(c)>0 else c[::-1]; o=objet('pf',[(x,y,z) for y in(y0,y1) for x,z in c],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[((i+1)%n,i,n+i,n+(i+1)%n) for i in range(n)],m)
    if b: q=o.modifiers.new('b','BEVEL'); q.width=b*K; q.segments=seg; q.limit_method='ANGLE'; q.angle_limit=radians(35)
    return o
def couche(r,l,x,y,z,m,ax='y',cote=20,r2=None):
    """cylindre couché, d'axe x ou y"""
    r2=r2 or r; P=[]; 
    for d,rr in((-l/2,r),(l/2,r2)): P+=[(x+rr*cos(2*pi*i/cote),y+d,z+rr*sin(2*pi*i/cote)) if ax=='y' else (x+d,y+rr*cos(2*pi*i/cote),z+rr*sin(2*pi*i/cote)) for i in range(cote)]
    o=objet('cc',P,[(i,(i+1)%cote,cote+(i+1)%cote,cote+i) for i in range(cote)]+[tuple(range(cote-1,-1,-1)),tuple(range(cote,2*cote))],m)
    for f in o.data.polygons[:cote]: f.use_smooth=True
    return o
def roue(x,y,r,l,m=blanc): couche(r,l,x,y,r,pneu); couche(r*.7,l+2,x,y,r,m); couche(r*.56,l+3,x,y,r,noir); couche(r*.5,l+6,x,y,r,zinc,r2=r*.4); [couche(r*.05,l+9,x+r*.32*cos(k*1.047),y,r+r*.32*sin(k*1.047),fer,cote=6) for k in range(6)]; couche(r*.17,l+12,x,y,r,zinc)
def coque(st,m,ex=4,cote=28):
    """carrosserie bombée : sections en superellipse le long de x ; st = [(x, y centre, demi-largeur, bas, haut)]"""
    V=[]; sg=lambda t:math.copysign(abs(t)**(2/ex),t)
    for x,y,w,z0,z1 in st: V+=[(x,y+w*sg(cos(2*pi*k/cote)),(z0+z1)/2+(z1-z0)/2*sg(sin(2*pi*k/cote))) for k in range(cote)]
    n=len(st); return objet('coque',V,[(j*cote+k,j*cote+(k+1)%cote,(j+1)*cote+(k+1)%cote,(j+1)*cote+k) for j in range(n-1) for k in range(cote)]+[tuple(range(cote))[::-1],tuple(range((n-1)*cote,n*cote))],m,lisse=True)
def taxi():
    """Checker : longue caisse aux flancs plats, capot large et plat au ras des ailes, calandre d'un phare à l'autre, optiques noires encastrées, damier sur toute la longueur ; avant = +x, longueur 290"""
    coque([(-152,0,42,34,56),(-149,0,48,25,62),(-138,0,50.5,20,65.5),(-100,0,51,18,66.5),(-60,0,51,18,66.5),(50,0,51,18,66.5),(100,0,50.5,19,64),(126,0,50,21,61.5),(137,0,49,23,60),(141,0,47,26,57.5)],jaune,9,44)
    coque([(46,0,38,40,69),(56,0,38,40,71),(90,0,36,40,69.5),(120,0,33,38,66),(136,0,30,38,62),(140,0,27,40,58)],jaune,7,36); coque([(-152,0,34,36,60),(-147,0,37,34,66),(-124,0,39,34,70),(-92,0,39,34,71),(-78,0,37,34,69)],jaune,7,36); B(noir,-118,-41,12,118,41,30)
    for s in(1,-1):
        for x in(-88,90): couche(22.5,9,x,s*48.4,20.5,noir); roue(x,s*46,18.5,13,pneu); [couche(r_,e_,x,s*46,18.5,m_) for r_,e_,m_ in((13.4,14,jante),(11.8,14.6,zinc),(10.6,15.6,jante),(5.6,17.6,zinc),(4.4,19,chrome))]
        n=66; dx=276/n                 # damier à petits carreaux, qui suit le flanc
        for i in range(n):
            x=-144+i*dx; y=float(np.interp(x,[-144,-136,-60,60,126,136],[49,51.4,52,52,51.3,50])); z0=float(np.interp(x,[-144,60,134],[50.5,50.5,45]))
            for j in(0,1): B(noir if (i+j)%2 else blanc,x,min(s*(y-6),s*y),z0+j*dx,x+dx,max(s*(y-6),s*y),z0+(j+1)*dx)
            for z in(-1.6,2*dx): B(noir,x,min(s*(y-6),s*(y+.2)),z0+z,x+dx,max(s*(y-6),s*(y+.2)),z0+z+1.6)
        titre('TAXI',20,s*51.6,37,33,14,noir,0 if s<0 else 180,'Black',1); B(noir,4,min(s*51,s*52.2),26.6,36,max(s*51,s*52.2),28.8)
        for x in(46,-4,-52): B(noir,x-.4,min(s*50,s*51.6),20,x+.4,max(s*50,s*51.6),65)
        for x in(4,-44): B(chrome,x,min(s*51,s*54),45,x+10,max(s*51,s*54),47)
        profil([(50,67),(56,67),(58,75),(48,75)],min(s*50,s*58),max(s*50,s*58),noir,1.5)
        for P in([(46,67),(22,90),(17,90),(17,67)],[(11,67),(11,91),(-33,91),(-33,67)],[(-39,67),(-39,90),(-58,88),(-74,76),(-79,67)]):
            c=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)); profil([(c[0]+(x-c[0])*1.1,c[1]+(z-c[1])*1.13) for x,z in P],min(s*38,s*43.4),max(s*38,s*43.4),noir,1); profil(P,min(s*38,s*44),max(s*38,s*44),vitre_,.5)
        couche(8.6,12,137,s*41,50,noir,'x',20,9.4); couche(7,3,142.6,s*41,50,fer,'x'); couche(5.6,2,144,s*41,50,phare2,'x'); couche(4.2,3,142,s*41,36,mat('clignotant',(196,120,54),.4,0,.08,brosse=0,sale=0),'x')      # optique noire en casquette
        couche(5,5,-153,s*41,54,feu,'x'); B(chrome,-154,min(s*36,s*46),42,-150,max(s*36,s*46),47)
    profil([(-86,64),(-68,90),(-54,95),(16,95),(30,91),(58,65)],-41,41,noir,6,3); coque([(-72,0,30,87,91),(-66,0,40,86,95),(-48,0,43.5,86,99),(-10,0,44.5,86,101),(14,0,43.5,86,99),(28,0,40,86,95),(36,0,30,87,91)],noir,4); coque([(-64,0,30,91,96.6),(-56,0,40,91,101),(-20,0,42.6,91,103.4),(10,0,41,91,102),(26,0,31,91,97)],jaune,4)
    for s in(1,-1): [profil([(x,65),(x+5,65),(x+5,92),(x,92)],min(s*40,s*44.6),max(s*40,s*44.6),jaune,1) for x in(12,-38)]
    L.poly(vitre_,[(58,-38,67),(58,38,67),(33,35,90),(33,-35,90)],[(0,1,2,3)]); L.poly(vitre_,[(-86.5,-36,68),(-86.5,36,68),(-70,34,89),(-70,-34,89)],[(3,2,1,0)]); L.boite(noir,(58,0,67),(0,1,0),(-.73,0,.68),(.68,0,.73),(-1.2,0,0),(1.2,33,1)); profil([(134,60),(141,60),(143,64),(130,65)],-7,7,noir,2); B(chrome,96,-1,69,134,1,70.6)
    for x,s in((145,1),(-157,-1)): coque([(x-4,0,51,18,29),(x-1,0,55,16.5,30.5),(x+2,0,55,16.5,30.5),(x+4,0,51,18,29)],chrome,7); [profil([(x+s*2,13),(x+s*8,15),(x+s*8,34),(x+s*2,37)],y-3,y+3,chrome,1.4) for y in(-27,27)]; B(zinc,min(x-s*8,x),-46,30,max(x-s*8,x),46,33)
    # calandre large et basse, d'une optique à l'autre
    P=lambda e,x:[(x,(29+e)*math.copysign(abs(cos(t))**.5,cos(t)),46+(8.6+e)*math.copysign(abs(sin(t))**.62,sin(t))) for t in [2*pi*k/28 for k in range(28)]]; L.poly(chrome,P(2.2,143)+P(2.2,134),[tuple(range(28))]+[(k,(k+1)%28,28+(k+1)%28,28+k) for k in range(28)]); L.poly(noir,P(-.4,143.5),[tuple(range(28))]); [B(chrome,143.4,-27*(1-(z/10)**4)**.5,46+z-.5,144.6,27*(1-(z/10)**4)**.5,46+z+.5) for z in(-5.6,-2.8,0,2.8,5.6)]; B(blanc,-157,-13,38,-151,13,48)
    # panneau en dièdre à bouts noirs, gyrophare, petite lampe TAXI
    B(fer,-58,-16,101,16,16,105); p=mm('panneau',(150,154,168),.6); Q=[(x,y,z) for x in(-62,18) for y,z in((-21,105),(21,105),(4,136),(-4,136))]; L.poly(p,[Q[i] for i in(0,3,7,4,1,2,6,5)],[(0,3,2,1),(4,5,6,7),(1,2,6,5)]); L.poly(noir,Q,[(0,1,2,3),(7,6,5,4)]); [B(noir,min(a,a+6),min(b*21.6,b*4),104,max(a,a+6),max(b*21.6,b*4),105.6) for a in(-62,12) for b in(1,-1)]
    cyl(26,-19,99,3,6,fer); sphere(26,-19,107,4.6,mat('gyrophare',(150,56,34),.4,0,.08,brosse=0,sale=0),1,0,2); profil([(20,100),(23,112),(31,112),(34,100)],-14,16,blanc,3); titre('TAXI',34.5,1,106,24,7,noir,90,ep=.5)
piece('taxi',taxi)
def camion(cab,remorque,x0):
    """vieux tracteur à long capot et remorque en tôle ondulée ; avant = +x, repère au milieu de la remorque (425 de long), le tracteur dépasse de 220"""
    L.vider(); av=set(bpy.data.objects)
    ch=noir; sombre=False; B(ch,x0+70,-34,36,430,34,52)
    for s in(1,-1):
        for x in((-84 if x0<-150 else -30),(-30 if x0<-150 else 24),236,286): roue(x,s*46,27,24,ch if sombre else zinc)
        roue(390,s*46,26,17,ch if sombre else blanc)
        profil([(344,34),(347,54),(362,72),(390,80),(416,72),(432,52),(434,40),(422,42),(410,56),(390,61),(370,55),(360,34)],min(s*33,s*64),max(s*33,s*64),cab,7,3); profil([(302,32),(302,40),(348,40),(356,32)],min(s*40,s*64),max(s*40,s*64),cab,2); B(remorque if sombre else zinc,150,min(s*30,s*62),40,200,max(s*30,s*62),62)
        couche(19,62,322,s*48,46,chrome if not sombre else zinc,'x'); [couche(20,4,x,s*48,46,fer,'x') for x in(302,342)]
        cyl(232,s*52,62,6,170,chrome if not sombre else fer,cote=12); cyl(232,s*52,140,9,60,zinc,cote=12)
        couche(10,16,424,s*50,92,cab,'x',22,13); couche(12,4,432,s*50,92,cab,'x'); couche(10,4,433.5,s*50,92,chrome,'x'); couche(8.6,4.6,433.6,s*50,92,phare,'x'); couche(5.2,5,433.8,s*50,92,phare1,'x'); couche(7.5,6,434,s*44,60,cab,'x'); couche(6,4,436,s*44,60,chrome,'x'); couche(5,4.5,436.2,s*44,60,phare,'x'); couche(2.8,5,436.4,s*44,60,phare1,'x')
        B(chrome,300,min(s*62,s*80),146,303,max(s*62,s*80),149); B(noir,299,min(s*72,s*84),122,303,max(s*72,s*84),160)
    profil([(236,48),(236,188),(248,204),(294,204),(308,190),(318,124),(318,48)],-59,59,cab,8,3); profil([(306,48),(306,120),(316,126),(420,122),(430,112),(432,48)],-33,33,cab,8,3)
    L.poly(vitre_,[(318.8,-51,128),(318.8,51,128),(310.4,48,183),(310.4,-48,183)],[(0,1,2,3)]); [L.poly(cab,[(319.4+d,y-e,124),(319.4+d,y+e,124),(310.6+d,y*.94+e,188),(310.6+d,y*.94-e,188)],[(0,1,2,3)]) for y,e,d in((-52,4,2),(0,3,2),(52,4,2))]; L.boite(cab,(319,0,124),Y3,Z3,X3,(-56,-3,-2),(56,4,3)); L.boite(cab,(311,0,184),Y3,Z3,X3,(-53,-1,-2),(53,5,3)); profil([(254,128),(254,182),(292,182),(302,128)],-60.5,60.5,vitre_,1); profil([(300,192),(334,182),(334,187),(300,199)],-57,57,cab,1)          # cabine large, pare-brise en deux glaces à montants (B061, B069)
    L.poly(cab,[(x,a,z) for x in(424,441) for a,z in((-33,50),(33,50),(33,124),(0,135),(-33,124))],[(4,3,2,1,0),(5,6,7,8,9)]+[(k,(k+1)%5,5+(k+1)%5,5+k) for k in range(5)]); L.poly(noir,[(441.6,a,z) for a,z in((-28,56),(28,56),(28,119),(0,129),(-28,119))],[(0,1,2,3,4)])
    for y in range(-24,25,8): B(zinc,441,y-1.8,56,446,y+1.8,126-abs(y)*.32)
    B(chrome,432,-64,32,443,64,49); B(chrome,440,-60,36,447,60,45); [B(chrome,430,s*40-5,46,446,s*40+5,58) for s in(1,-1)]
    for y in(-30,-15,0,15,30): sphere(284,y*1.3,206,4.5,mm('feu orange',(150,92,48),.5),1,0,1)
    L.vider()
    for o in bpy.data.objects:                   # le tracteur est dessiné à sa place d'origine puis avancé contre la remorque
        if o not in av: o.location.x-=122*K
    x1,h0,h1,sombre=96,74,244,False
    B(remorque,x0,-60,h0,x1,60,h1); B(zinc,x0-3,-63,h0-10,x1+3,63,h0+4); B(zinc,x0-3,-63,h1-8,x1+3,63,h1+3)
    for i in range(int((x1-x0)/15)):
        for s in(1,-1): B(remorque,x0+i*15+3,min(s*59,s*65),h0+4,x0+i*15+10,max(s*59,s*65),h1-8)
    for i in range(14):
        for s in(1,-1): B(rouge_ if i%2 else blanc,x0+i*(x1-x0)/14,min(s*63,s*65.5),h0-9,x0+(i+1)*(x1-x0)/14,max(s*63,s*65.5),h0-1)
    for y in range(-54,55,12): B(remorque,x1,y-2,h0+6,x1+5,y+2,h1-10)
    for y in(-30,30): B(remorque,x0-5,y-28,h0+4,x0,y+28,h1-10); B(fer,x0-8,y-2,h0+6,x0-4,y+2,h1-14); B(chrome,x0-9,y-14,130,x0-4,y+2,134)
gc=mm('gris camion',(124,124,130),.8); toleB=mm('tole ivoire',(164,166,148),.8)
piece('camion',lambda:camion(gc,toleB,-180)); piece('camion court',lambda:camion(gc,toleB,-128))
def bus():
    """autocar des années 40 : vert presque noir, museau plat, calandre large et sombre, quatre phares, gros pare-chocs chromé"""
    c1,c2=mm('bus',(50,82,82),.42),mm('bus bas',(30,44,44),.45); profil([(-300,26),(-306,150),(-290,186),(-250,204),(230,204),(280,196),(302,164),(306,96),(304,26)],-62,62,c1,14,4); B(c2,-301,-64,26,301,64,78); B(chrome,-303,-65,78,300,65,81)
    for s in(1,-1):
        for x in(-190,200): roue(x,s*55,28,20,zinc)
        for i in range(11): x=-262+i*46; B(verre2 if i%4 else pale,x-19,min(s*60,s*63.5),106,x+19,max(s*60,s*63.5),160); B(c1,x-22,min(s*62,s*65),102,x+22,max(s*62,s*65),105)
        L.poly(vitre_,[(306,s*4,112),(306,s*52,112),(299,s*50,164),(299,s*4,164)],[(0,1,2,3) if s>0 else (3,2,1,0)]); B(noir,300,s*28-1.4,112,307,s*28+1.4,164)
        for y in(34,50): couche(9.4,7,305,s*y,68,chrome,'x'); couche(7.4,7,307,s*y,68,phare0,'x')
        tube([(306,s*8,118),(309,s*24,134),(309,s*40,146)],1,noir)
    B(noir,303,-58,82,308,58,106); [B(c2,307,-56,z,310,56,z+2.4) for z in range(84,106,5)]; B(noir,303,-24,46,308,24,80); [B(zinc,307,-23,z,309.4,23,z+2) for z in range(49,80,6)]
    profil([(306,30),(316,32),(318,42),(314,52),(306,52)],-66,66,chrome,3); B(noir,290,-30,172,303,30,192); titre('BROADWAY',303.6,0,182,50,11,ivoire,90,ep=.5)
    for y in(-40,-20,20,40): sphere(262,y,203,3,zinc,1,0,1)
piece('bus',bus)
def berline():
    c=mm('auto bleue',(92,104,122),.4)
    for s in(1,-1):
        for x in(-72,76): roue(x,s*40,18,15)
        a,b=sorted((s*34,s*50)); profil([(44,18),(52,42),(72,52),(94,50),(110,38),(114,22),(98,22),(90,36),(72,40),(58,32),(54,18)],a,b,c,6,3); profil([(-108,20),(-104,40),(-88,50),(-68,50),(-50,38),(-44,18),(-54,18),(-62,34),(-78,40),(-92,34),(-98,20)],a,b,c,6,3)
    profil([(-122,18),(-126,36),(-112,56),(-70,62),(44,62),(108,54),(118,40),(116,18)],-38,38,c,10,3); profil([(-86,58),(-62,84),(-40,90),(8,90),(24,84),(42,58)],-35,35,c,9,3); profil([(-60,62),(-46,82),(-22,84),(-22,62)],-36,36,vitre_,1); profil([(-17,62),(-17,84),(6,84),(28,62)],-36,36,vitre_,1); L.poly(vitre_,[(42,-29,62),(42,29,62),(25,26,85),(25,-26,85)],[(0,1,2,3)])
    couche(6,84,118,0,24,chrome,'y',10); couche(6,84,-126,0,24,chrome,'y',10)
    for s in(1,-1): couche(8,8,112,s*38,44,phare0,'x')
    for z in range(28,52,5): B(chrome,116,-18,z,120,18,z+2)
piece('berline',berline)
# ------------------------------------------------ éclairage public
def lanterne():
    """poteau noir ouvragé, lanterne évasée blanche à quatre pans"""
    tour(0,0,0,[(16,0),(16,8),(11,14),(9,30),(12,34),(7,42),(5,60),(4.4,150),(7,154),(4,160),(4,196),(9,201),(5,206),(5,212)],fer,12); 
    L.poly(lampion,[(x*a,y*a,z) for z,a in((214,8),(246,15)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): tube([(x*8.4,y*8.4,212),(x*16,y*16,247)],1.2,fer)
    cyl(0,0,247,20,4,fer,18,4,pi/4); tour(0,0,251,[(18,0),(11,10),(8,26),(4,34),(.6,60)],fer,8); lampe(0,0,232,1.4,(.9,.94,1),12)
piece('lanterne',lanterne)
def candelabre():
    """grand lampadaire du pont : pilier de pierre, fût torsadé, lanterne à couronne de pointes"""
    B(RAMPE,-30,-30,-90,30,30,34); B(PONTC,-38,-38,34,38,38,44); B(PONTC,-34,-34,-6,34,34,4)
    tour(0,0,44,[(21,0),(21,12),(14,20),(12,40),(16,46),(10,56),(8,190),(13,196),(8,202),(15,210),(6,214)],fer,12)
    L.poly(lampion,[(x*a,y*a,z) for z,a in((256,9),(292,17)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): tube([(x*9.4,y*9.4,254),(x*18,y*18,294),(x*21,y*21,303)],1.6,fer); tube([(x*9,y*9,256),(x*18,-y*0+y*18,292)],1.4,fer)
    cyl(0,0,293,24,5,fer,20,4,pi/4); tour(0,0,298,[(24,0),(16,12),(12,34),(6,46),(4,60),(.6,104)],fer,8); lampe(0,0,276,1.6,(.88,.94,1),13)
piece('candelabre',candelabre)
def crosse():
    """grand lampadaire à crosse, tête plate à lumière bleue ; la crosse part vers +x"""
    tour(0,0,0,[(15,0),(15,10),(9,18),(7,60),(9,64),(5.5,70),(4,330)],fer,10); tube([(0,0,325),(2,0,352),(10,0,378),(26,0,398),(50,0,410),(80,0,415),(118,0,414)],3.4,fer); tube([(0,0,300),(14,0,330),(30,0,352),(44,0,404)],1.6,fer)
    profil([(104,412),(110,420),(150,422),(162,414),(158,408),(106,406)],-11,11,fer,3); B(bleute,116,-6,404.6,152,6,406.6); spot(134,0,402,134,0,0,170,(.62,.78,1),120,12); lampe(134,0,392,8,(.62,.78,1),10)
piece('crosse',crosse)
def globes():
    tour(0,0,0,[(26,0),(26,26),(20,32),(16,60),(18,66),(10,74),(7,90),(6,210),(9,214),(5,222),(5,262)],fer,12)
    for a in range(4): t=a*pi/2+pi/4; tube([(0,0,200),(16*cos(t),16*sin(t),196),(30*cos(t),30*sin(t),206),(30*cos(t),30*sin(t),216)],2.2,fer); sphere(30*cos(t),30*sin(t),226,10,lampion,1,0,2)
    sphere(0,0,274,13,lampion,1.1,0,2); cyl(0,0,288,5,12,fer,0.5,8); lampe(0,0,300,40,(1,.9,.74),16)
piece('globes',globes)
# ------------------------------------------------ mobilier de rue
def feux():
    tour(0,0,0,[(12,0),(12,8),(6,14),(4,20),(4,210)],fer,10); B(fer,-9,-12,150,9,0,206)
    for i,m in enumerate((rouge_,mat('feu ambre',(255,150,40),.4,0,5,brosse=0,sale=0),vert_)): couche(6,4,0,-13,194-i*17,m,'y',14)
    B(fer,-24,-6,120,-2,4,146); B(mat('bonhomme',(255,226,196),.5,0,2.4,brosse=0,sale=0),-16,-7.5,132,-11,-5.8,140); [tube([(-13,-7,z0),(x,-7,z1)],1.1,mat('bonhomme',(255,226,196))) for x,z0,z1 in((-18,132,124),(-9,132,124),(-19,138,133),(-7,138,133))]; sphere(-13.5,-7,142.5,2,mat('bonhomme',(255,226,196)),1,0,1); titre('ONE WAY',14,-3,176,34,9,blanc,0,ep=1.4,dos=noir,bord=3)
piece('feux',feux)
def borne(): 
    m=mm('fonte rouge',(128,46,38),.6); tour(0,0,0,[(13,0),(13,4),(9,6),(9,30),(12,32),(12,36),(9,40),(6,46),(3,48),(3,51)],m,14); couche(5,30,0,0,24,m,'x',10); couche(6.5,6,0,-10,22,m,'y',10)
piece('borne',borne)
def poubelle():
    tour(0,0,0,[(17,0),(18,4),(15,10),(17,46),(20,50),(20,54),(15,58),(13,66),(6,72)],vert_,16)
    for i in range(16): a=2*pi*i/16; tube([(16*cos(a),16*sin(a),10),(19*cos(a),19*sin(a),48)],1.2,fer)
piece('poubelle',poubelle)
def boite_lettres():
    m=mm('rouge sombre',(112,34,38),.5); profil([(-14,14),(-14,52),(-9,62),(0,66),(9,62),(14,52),(14,14)],-13,13,m,2); [B(m,x-3,y-3,0,x+3,y+3,14) for x in(-11,11) for y in(-10,10)]; B(noir,14,-9,46,15.5,9,50); titre('US MAIL',14.6,0,34,20,6,blanc,90,ep=.6)
piece('lettres',boite_lettres)
def journaux(c):
    m=mm('journal%s'%(c,),c,.6); B(m,-13,-12,14,13,12,52); B(vitre_,-10,-13,28,10,-11.5,48); B(blanc,-8,-13.3,30,8,-12.6,42); [B(fer,x-2,y-2,0,x+2,y+2,14) for x in(-10,10) for y in(-9,9)]; titre('NEWS',0,-12.6,20,18,6,blanc,0,ep=.5)
for n,c in(('journal1',(50,84,120)),('journal2',(150,60,44)),('journal3',(176,140,56))): piece(n,lambda c=c:journaux(c))
def cone(): B(noir,-13,-13,0,13,13,4); tour(0,0,4,[(11,0),(8,14)],cone_,14); tour(0,0,18,[(8,0),(6,10)],blanc,14); tour(0,0,28,[(6,0),(4.4,8)],cone_,14); tour(0,0,36,[(4.4,0),(3.2,7)],blanc,14); tour(0,0,43,[(3.2,0),(2.4,6),(1,7)],cone_,14)
piece('cone',cone)
def barriere():
    """empilement bas de grosses planches rayées, sur deux rangs"""
    for y0,zs,d in((-14,(6,32,58),0),(16,(4,30),14)):
        for n_,z in enumerate(zs):
            for i in range(7): x=-92+d+i*26+(n_%2)*5; L.poly(rouge_ if (i+n_)%2 else blanc,[(x+a,y0+b,z+c) for b in(-7,7) for a,c in((0,0),(26,0),(26+(0 if i==6 else 14),23),(0 if i==0 else 14,23))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)])
        for x in(-66+d,66+d): B(bois,x-6,y0-13,0,x+6,y0-7,84 if y0<0 else 60); B(bois,x-6,y0+7,0,x+6,y0+13,84 if y0<0 else 60); B(bois,x-8,y0-26,0,x+8,y0+26,6)
    for x in(-66,66): cyl(x,-14,82,6,5,fer); sphere(x,-14,94,7.5,feu,1,0,2)
piece('barriere',barriere)
def caisse(c1=(150,58,44)):
    m=mm('caisse%s'%(c1,),c1,.85,brosse=.35); B(m,-26,-26,2,26,26,50)
    for z in(0,46): [B(bois,-29,y0,z,29,y1,z+8) for y0,y1 in((-29,-24),(24,29))]; [B(bois,x0,-29,z,x1,29,z+8) for x0,x1 in((-29,-24),(24,29))]
    [B(bois,x-4,y-4,0,x+4,y+4,54) for x in(-26,26) for y in(-26,26)]; [L.poly(bois,[(-26*s,-28*s,8),(-18*s,-28*s,8),(26*s,-28*s,46),(18*s,-28*s,46)],[(0,1,2,3)]) for s in(1,-1)]
piece('caisse',caisse); piece('caisse bois',lambda:caisse((132,96,62)))
def sacs():
    m=mm('sac poubelle',(40,42,48),.45,brosse=.3); q=random.Random(3)
    for x,y,r in((0,0,20),(30,-6,17),(-26,4,16),(10,-26,14),(4,2,15)): z=r*.72 if (x,y)!=(4,2) else 40; sphere(x,y,z,r,m,.82,.09,3); tour(x+2,y,z+r*.74,[(4,0),(2.4,5),(6,10),(1,12)],m,7)
piece('sacs',sacs)
def cartons():
    m,m2=mm('carton',(150,112,74),.9,brosse=.35),mm('carton sombre',(116,84,58),.9,brosse=.35)
    for x,y,z,a,b,c,r,k in((0,0,0,44,36,30,8,m),(46,4,0,34,34,24,-12,m2),(6,2,30,34,28,22,-6,m2),(-36,-16,0,26,30,18,30,m)):
        boite(x,y,z,a,b,c,k,r,1.5); L.boite(k,(x,y,z+c),(cos(radians(r)),sin(radians(r)),0),(-sin(radians(r)),cos(radians(r)),0),Z3,(-a/2,-b*.8,-1),(a/2,-b/2,1)); L.boite(blanc,(x,y,z),(cos(radians(r)),sin(radians(r)),0),(-sin(radians(r)),cos(radians(r)),0),Z3,(-a*.2,-b/2-.6,c*.3),(a*.15,-b/2-.2,c*.7))
piece('cartons',cartons)
def collage(n,m,graine):
    """petites affiches collées sans soin sur un mur, face vers -y, centrées"""
    q=random.Random(graine)
    for i in range(n):
        for j in range(m):
            if q.random()<.14: continue
            image(q.choice(('affiche1','affiche2','avis','leech','moji','wushu','invisible','avis')),(i-(n-1)/2)*40+q.uniform(-4,4),0,(j-(m-1)/2)*52+q.uniform(-5,5),q.uniform(30,37),q.uniform(42,50),0,.03,1.6+.5*((i+j)%2),PAPIER)
PAPIER=mm('papier',(150,144,130),.9); [piece('collage%d'%k,lambda n=n,m=m,k=k:collage(n,m,k)) for k,(n,m) in enumerate(((3,2),(2,3),(4,2),(2,2)))]
def gaine():
    """tableau électrique, conduits et bouche d'aération sur un mur"""
    B(zinc,-18,-12,60,18,0,112); B(fer,-15,-13,64,15,-12,108); [tube([(x,-5,112),(x,-5,190+x),(x+30,-5,204+x),(x+30,-5,290)],2.4,zinc) for x in(-8,6)]; B(fer,44,-5,30,84,0,60); [B(zinc,46,-7,33+i*5,82,-5,35+i*5) for i in range(5)]
piece('gaine',gaine)
def benne(): m=mm('benne',(54,84,76),.7,brosse=.35); profil([(-44,8),(-48,60),(48,74),(44,8)],-80,80,m,3); [B(m,-50,y-3,10,50,y+3,60) for y in range(-70,71,28)]; B(fer,-50,-82,58,-46,82,64); L.poly(mm('couvercle',(40,52,52)),[(-50,-80,62),(-50,80,62),(50,80,78),(50,-80,78),(-50,-80,66),(-50,80,66),(50,80,82),(50,-80,82)],[(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); [cyl(x,y,0,7,8,pneu) for x in(-34,34) for y in(-66,66)]
piece('benne',benne)
def chariot():
    """marchand de hot-dogs : caisse grise, roues, parasol jaune et bleu"""
    B(mm('tole de chariot',(92,90,92),.55,.3,brosse=.3),-46,-24,22,46,24,66); B(chrome,-48,-26,64,48,26,69); B(chrome,-20,-18,69,36,18,82); [roue(x,s*26,15,6,zinc) for x in(-28,28) for s in(1,-1)]; B(chrome,-46,-25.4,26,46,-24,28)
    cyl(-30,0,60,2.4,108,fer); n=12; j,bl=mm('toile jaune',(212,164,50)),mm('toile bleue',(48,82,140))
    for i in range(n): a,b=2*pi*i/n,2*pi*(i+1)/n; p=lambda t,r,z:(-14+r*cos(t),r*sin(t),z); L.poly(j if i%2 else bl,[p(a,4,176),p(b,4,176),p(b,42,164),p(a,42,164),p(b,66,142),p(a,66,142),p(b,66,133),p(a,66,133)],[(0,1,2,3),(3,2,4,5),(5,4,6,7)])
    cyl(42,-10,69,7,20,chrome); cyl(26,0,82,6,6,rouge_); [cyl(-36+i*9,14,69,3,12,m) for i,m in enumerate((rouge_,jaune,blanc))]
piece('chariot',chariot)
def cabine():
    """cabine téléphonique en bois sombre et bandeau bleu TELEPHONE ; ouverture vers -y"""
    m=mm('cabine',(80,72,62),.75,brosse=.3); B(m,-33,-33,0,33,33,6)
    for x in(-30,30): [B(m,x-4,y-4,0,x+4,y+4,196) for y in(-30,30)]
    B(m,-34,-34,176,34,34,202); B(m,-38,-38,202,38,38,210); B(m,-28,-28,210,28,28,216)
    for s in(1,-1): B(vitre_,min(s*29,s*31),-26,50,max(s*29,s*31),26,176); B(m,min(s*28,s*32),-26,6,max(s*28,s*32),26,50); [B(m,min(s*27,s*33),-26,z,max(s*27,s*33),26,z+5) for z in(88,130)]
    B(m,-28,28,6,28,32,176); B(noir,-13,18,96,13,28,136); couche(5,4,0,16,118,chrome,'y',12); tube([(-9,16,126),(-15,14,110),(-9,16,96)],2.4,noir); B(m,-18,6,82,18,28,87); lampe(0,-4,168,9,(.8,.9,1),8); B(lampion,-10,-10,173,10,10,176)
    for r in(0,90,180,270): c,s=cos(radians(r)),sin(radians(r)); B(mm('email bleu',(44,74,150)),*[v for v in(min(-29*abs(c)+34.5*s,29*abs(c)+34.5*s,34.2*s),min(-29*abs(s)-34.5*c,29*abs(s)-34.5*c,-34.2*c),179,max(-29*abs(c)+36*s,29*abs(c)+36*s),max(-29*abs(s)-36*c,29*abs(s)-36*c),199)]); titre('TELEPHONE',36.4*s,-36.4*c,189,50,11,blanc,r,ep=.6)
piece('cabine',cabine)
def kiosque_taxi():
    m=mm('kiosque',(120,88,60),.75,brosse=.3); B(m,-42,-42,0,42,42,10); B(m,-37,-37,10,37,37,46)
    for x in(-35,35): [B(m,x-5,y-5,10,x+5,y+5,166) for y in(-35,35)]
    for r in range(4):
        c,s=cos(r*pi/2),sin(r*pi/2); u,w=(c,s,0),(s,-c,0); o=(0,0,0); L.boite(noir,o,u,Z3,w,(-30,46,30),(30,150,32)); [L.boite(fer,o,u,Z3,w,(x-1.4,46,32),(x+1.4,150,36)) for x in range(-24,25,12)]; [L.boite(fer,o,u,Z3,w,(-30,z,32),(30,z+3,37)) for z in(80,114)]; L.boite(m,o,u,Z3,w,(-26,16,37),(26,42,40)); L.boite(m,o,u,Z3,w,(-44,150,34),(44,176,46)); titre('TAXI',46.5*s,-46.5*c,163,36,14,creme,degrees(atan2(s,c)),ep=1)
        for i in range(7): sphere(*(u[k]*(-42+i*14)+w[k]*50 for k in(0,1)),180,3.6,ampoule,1,0,1)
    B(m,-50,-50,176,50,50,184); t=mm('zinc bleu',(74,92,122),.6); L.poly(t,[(a*54,b*54,184) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(a*20,b*20,212) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,236)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)]); sphere(0,0,240,6,laiton,1,0,1); lampe(0,0,140,14,(1,.75,.45),10); lampe(0,-64,150,12,(1,.72,.4),10)
piece('kiosque taxi',kiosque_taxi)
def boutique():
    """la Curiosity Shop : wagon sur bogies, comptoir vert sauge, auvent rouge, grande enseigne à ampoules, flèche verte, cuve en étain. Façade vers -y, longueur 380"""
    sauge=mm('sauge',(120,116,92),.7,brosse=.3); toile=mm('auvent rouge mat',(150,46,40),.8,brosse=.3); fonte=mm('fonte de bogie',(88,80,72),.7,.2,brosse=.3); pl=mm('planches',(120,92,68),.85,brosse=.4); int_=mm('fond boutique',(150,104,64),.8)
    B(pl,-206,-92,34,236,64,42); [B(pl,-206+i*17,-93+(i%3),42,-191+i*17,-60,45) for i in range(26)]; B(fer,-196,-64,20,226,50,34); [couche(14,8,x,y,15,fer) for x in(-150,-110,90,130) for y in(-54,46)]; [B(pl,-60,-86-(k+1)*22,-22,40,-86-k*22,34-k*13) for k in range(4)]
    x0,x1=-150,112; B(sauge,x0,-52,45,x1,54,98); B(pl,x0-8,-66,98,x1+8,-46,104); [B(mm('sauge clair',(138,132,106),.7,brosse=.3),x0+6+i*64,-55,51,x0+62+i*64,-51,94) for i in range(4)]; [B(sauge,x0+11+i*64,-55.6,56,x0+57+i*64,-54.6,89) for i in range(4)]
    B(int_,x0,48,98,x1,54,190); [B(sauge,x-5,y-5,98,x+5,y+5,192) for x in(x0+4,x1-4) for y in(-46,50)]; [B(pl,x0+4,30,z,x1-4,50,z+4) for z in(124,152)]
    q=random.Random(8)
    for z in(128,156):
        for i in range(15):
            x=x0+14+i*17+q.uniform(-4,4); c=q.choice(((70,84,60),(96,60,34),(84,72,52)))
            if q.random()<.35: continue
            tour(x,40,z,[(5,0),(5,12),(2,16),(2,20)],mm('bocal%s'%(c,),c,.3),8)
    fo=mm('fourneau',(74,62,52),.5,.3,brosse=.4); tour(-58,8,98,[(28,0),(28,4),(26,6),(27,40),(26,74),(28,76),(28,80),(20,86)],fo,20); [tour(-58,8,z,[(27.6,0),(29,1),(29,4),(27.6,5)],laiton,20) for z in(110,136,164)]; B(fo,-70,-22,116,-46,-18,134); B(laiton,-68,-23,142,-48,-20,158)
    pe=mm('buste',(206,158,126)); tour(-4,-14,98,[(10,0),(10,4),(6,7),(15,16),(14,22),(6,27),(5,31)],pe,16); sphere(-4,-16,138,9.6,pe,1.22,0,3); sphere(-4,-26,136,2,pe,1.5,0,1); B(rouge_,-7,-25.4,130,-1,-24.6,131.6); [sphere(-4+a,-24.6,140,1.5,noir,.8,0,1) for a in(-3.8,3.8)]; tb=mm('turban',(186,70,112)); sphere(-4,-13,150,12.5,tb,.72,0,3); [tube([(-4+12.4*cos(t),-13+12.4*sin(t),147+5*sin(t+q)) for t in [2*pi*k/16 for k in range(17)]],2.4,tb) for q in(0,2.6)]; sphere(-4,-25,153,2.6,laiton,1,0,1); tube([(-4,-22,156),(0,-20,166),(6,-18,170)],1.4,tb)
    B(laiton,62,-30,98,92,-6,122); L.poly(laiton,[(62,-30,122),(92,-30,122),(92,-6,140),(62,-6,140),(62,-6,122),(92,-6,122)],[(0,1,2,3),(0,3,4),(1,5,2)]); [B(ivoire,64+i*5.6,-31,108,67+i*5.6,-29,112) for i in range(5)]
    n=10   # toit de tôle bombé, auvent rouge et ses néons
    for i in range(n): a,b=pi*i/n,pi*(i+1)/n; L.poly(zinc,[(x,-4+74*cos(t),190+34*sin(t)) for x in(x0-22,x1+22) for t in(a,b)],[(0,1,3,2)])
    for x in(x0-18,x1+18): L.poly(zinc,[(x,-4+74*cos(pi*i/n),190+34*sin(pi*i/n)) for i in range(n+1)],[tuple(range(n+1))])
    L.poly(toile,[(x0-20,-70,196),(x1+20,-70,196),(x1+20,-108,170),(x0-20,-108,170)],[(0,1,2,3),(3,2,1,0)]); [tube([(x0-20,-109+k*9,170+k*6),(x1+20,-109+k*9,170+k*6)],2.2,mm('liteau rouge',(196,74,60),.7,emi=.12)) for k in(0,1.4,2.8)]; [tube([(x,-106,171),(x,-52,150)],2,fer) for x in(x0,x1)]
    # enseigne trapèze
    en=mm('enseigne or',(136,90,48),.6,emi=.07); eb=mm('enseigne liseré',(204,140,66),.6,emi=.16); cad=[(-126,0),(86,0),(112,62),(46,71),(-20,75),(-86,71),(-152,62)]; plaque(eb,[(-20+(x+20)*1.035,z*1.06-2) for x,z in cad],7,(0,-66,206),X3,Z3,(0,-1,0)); plaque(en,cad,9.4,(0,-66,206),X3,Z3,(0,-1,0)); [tube([(x,-60,206),(x,-40,250),(x,-10,222)],2,fer) for x in(-110,70)]; [titre(c,-20+(k-4)*21.6+(3 if k>7 else 0),-76.4,247+11*cos((k-4)*.36),20 if c!='I' else 9,31,mm('lettres or',(240,176,84),.5,emi=.42),(4-k)*0.0,SER,3,bois,2) for k,c in enumerate('CURIOSITY')]; titre('SHOP',-20,-76.4,222,58,17,mm('lettres or',(232,176,92),.5,emi=.16),0,SER,4,bois,2)
    for i in range(18):
        t=i/18*4; k=int(t); f=t-k; q0=[(-154,206),(114,206),(138,268),(-20,288),(-178,268)]; q0=[(-131,206),(91,206),(117,269),(-157,269)]; a,b=q0[k],q0[(k+1)%4]; sphere(a[0]+(b[0]-a[0])*f,-78,a[1]+(b[1]-a[1])*f,3.2,ampoule,1,0,1)
    v=neon((70,255,170),3); tube([(-200,-84,200),(-180,-84,200),(-179,-84,176),(-175,-84,158),(-168,-84,149),(-160,-84,146),(-160,-84,160),(-132,-84,136),(-160,-84,112),(-160,-84,126),(-174,-84,127),(-187,-84,134),(-196,-84,150),(-200,-84,172),(-200,-84,200)],2.4,v); plaque(vert_,[(-198,198),(-198,172),(-194,150),(-185,136),(-174,129),(-160,128),(-160,144),(-168,147),(-176,157),(-181,176),(-182,198)],3,(0,-79,0),X3,Z3,(0,-1,0)); B(noir,-190,-85,129,-150,-83,143.5); titre('COME ON IN',-174,-87,136,38,7,mat('blanc neon2',(236,255,240),.4,0,.35,brosse=0,sale=0),0,'Medium',.6); L.poly(noir,[(-159,-84.5,153),(-139,-84.5,136),(-159,-84.5,119)],[(0,2,1)])
    plaque(mm('triangle',(176,176,160),.6),[(60,170),(106,170),(83,128)],5,(0,-112,0),X3,Z3,(0,-1,0)); [sphere(60+46*t if k==0 else (106-23*t if k==1 else 83-23*t),-118,170 if k==0 else (170-42*t if k==1 else 128+42*t),1.9,ampoule,1,0,1) for k in range(3) for t in(0,.2,.4,.6,.8)]; plaque(rouge_,[(83+r*cos(pi/2+pi*i/5),156+r*sin(pi/2+pi*i/5)) for i in range(10) for r in(8 if i%2==0 else 3.2,)],2,(0,-117,0),X3,Z3,(0,-1,0))
    ro=mm('wagon rouge',(112,40,36),.8); B(ro,x0-12,-56,45,x0-6,56,196); [B(mm('wagon joints',(66,24,26)),x0-13,y,45,x0-11,y+1.6,196) for y in range(-50,52,14)]; L.poly(noir,[(x0-13.6,22*cos(t),(150 if k else 150)+22*sin(t)) for k,t in enumerate([pi*q/8 for q in range(9)])]+[(x0-13.6,-22,50),(x0-13.6,22,50)],[tuple(range(11))])      # bout du wagon, vu depuis la rue
    for x in(-130,90):               # bogies à ressorts
        B(fonte,x-48,-74,2,x+48,-64,14); [tour(x+d,-76,-8+q_*6,[(7,0),(9,2),(9,4),(7,6)],fonte,10) for d in(-14,14) for q_ in range(6)]; [couche(17,8,x+d,-70,-4,fonte) for d in(-36,36)]; [couche(7,11,x+d,-71,-4,zinc) for d in(-36,36)]; B(fonte,x-20,-78,-14,x+20,-66,-8)
    # cuve en étain, tuyau, tonneaux
    et=mm('etain',(112,106,98),.5,.35,brosse=.35); tour(168,-4,34,[(52,0),(52,108),(50,112),(40,126),(22,134),(8,136),(8,150),(12,152)],et,26); [tour(168,-4,34+z,[(52,0),(54.5,2),(54.5,6),(52,8)],et,26) for z in(4,52,98)]; tube([(168,-60,60),(196,-64,60),(214,-52,64),(222,-30,80),(222,-20,176),(216,-10,186),(190,-4,190),(172,-4,188)],7,et); B(pl,112,-70,26,226,60,34)
    lampe(-20,-46,180,60,(1,.76,.46),14); lampe(-20,-120,214,8,(1,.76,.42),20); lampe(-176,-100,160,10,(.3,1,.66),10)
piece('boutique',boutique)
# ------------------------------------------------ monuments sur les îlots
def sigle(m,o,r,u,w,fig='tri'):
    n=30; P=lambda a,b,d:tuple(o[i]+u[i]*a+Z3[i]*b+w[i]*d for i in range(3)); tube([P(r*cos(2*pi*i/n),r*sin(2*pi*i/n),2) for i in range(n+1)],max(1.4,r*.045),m)
    pts=[pi/2+2*pi*k/(3 if fig=='tri' else 5)*(1 if fig=='tri' else 2) for k in range(4 if fig=='tri' else 6)]; tube([P(r*.98*cos(t),r*.98*sin(t),2) for t in pts],max(1.2,r*.04),m)
    if fig=='tri': tube([P(r*.98*cos(t),r*.98*sin(t),2) for t in [-pi/2+2*pi*k/3 for k in range(4)]],max(1.2,r*.03),m); tube([P(r*.4*cos(2*pi*i/14),r*.4*sin(2*pi*i/14),2) for i in range(15)],1.4,m)
def bougies(P,m=None):
    cire=mat('cire',(232,190,160),.7,emi=.22,brosse=.1,sale=0); fl=mat('flamme',(255,180,90),.4,0,3,brosse=0,sale=0); q=random.Random(5)
    for x,y,z in P: h=q.uniform(10,30); r=q.uniform(2.4,4); cyl(x,y,z,r,h,cire,r*.86,8); tour(x,y,z+h,[(.6,0),(1.8,3),(1,7),(.2,10)],fl,6)
def socle(m,m2,h):
    """piédestal carré mouluré de hauteur h, sur deux marches"""
    tour(0,0,0,[(76,0),(76,12),(66,14),(66,26),(58,28)],m,4,False,pi/4); tour(0,0,28,[(56,0),(56,8),(48,13),(47,h-54),(52,h-50),(61,h-42),(61,h-32),(52,h-28)],m2,4,False,pi/4)
    for r in range(4): t=r*pi/2; u,w=(cos(t),sin(t),0),(sin(t),-cos(t),0); L.boite(m,(0,0,0),u,Z3,w,(-25,46,32),(25,h-34,36))
def monument_nord():
    a,b=mm('pierre bleue',(74,88,122),.8,tex='concrete_wall_006',ech=160),mm('pierre bleue sombre',(58,68,98),.8,tex='concrete_wall_006',ech=160); socle(b,a,186); n=neon((70,140,255),2.6)
    tour(0,0,186,[(36,0),(36,8),(27,14),(23,130),(27,136),(20,142),(12,172),(14,177),(7,184),(3,214),(0.6,226)],a,4,False,pi/4)
    for r in range(4): t=r*pi/2; u,w=(cos(t),sin(t),0),(sin(t),-cos(t),0); sigle(n,tuple(w[i]*36+Z3[i]*100 for i in range(3)),22,u,w,'pen')
    bougies([(x,y,186) for x,y in((-30,-30),(-24,-32),(32,-28),(33,-20),(-32,28),(28,32),(20,-33))]); [lampe(x,y,z,p,(.3,.5,1),16) for x,y,z,p in((0,-84,130,34),(0,84,130,34),(56,-20,220,18),(-56,20,220,18))]
piece('monument nord',monument_nord)
def monument_sud():
    a,b=mm('pierre brune',(104,108,116),.85,tex='concrete_wall_006',ech=160),mm('pierre brune sombre',(78,82,92),.85,tex='concrete_wall_006',ech=160); r_=mm('totem',(140,58,34),.75,.1,brosse=.45); r2=mm('totem sombre',(90,40,30),.8,brosse=.4); socle(b,a,96); n=mat('sigle orange',(214,104,44),.4,.2,.4,brosse=0,sale=0)
    B(r_,-22,-18,96,22,18,322); [B(r2,x-5,-22,96,x+5,22,330) for x in(-22,22)]; [B(r2,-28,-24,z,28,24,z+11) for z in(120,170,220,268,318)]; [couche(9,54,0,0,z,r2,'x',10) for z in(146,196,244)]; [couche(4,60,0,0,z,laiton,'x',8) for z in(146,196,244)]
    B(r_,-14,-13,330,14,13,372); [B(r2,-19,-17,z,19,17,z+7) for z in(332,366)]; [tube([(s*27,-20,300),(s*40,-24,250),(s*27,-22,190)],2.4,bois) for s in(1,-1)]; [couche(16,8,s*26,0,214,r2,'x',14) for s in(1,-1)]
    u=(1,0,0); o=(-13,-30,318); P=lambda a,b:tuple(o[i]+u[i]*a+Z3[i]*b for i in range(3))
    tube([P(44*cos(2*pi*i/32),44*sin(2*pi*i/32)) for i in range(33)],2.3,n); [tube([P(*p) for p in l_],2,n) for l_ in([(-36,-24),(8,38)],[(36,-24),(-8,38)],[(-43,-10),(43,-10)],[(-36,-24),(0,-44),(36,-24)],[(-38,-16),(0,-26),(38,-16)])]      # cercle, triangle aux branches croisées, arcs du bas
    tube([(-6+21*cos(2*pi*i/20),-28,212+21*sin(2*pi*i/20)) for i in range(21)],2.6,r_)
    q=random.Random(6); [tube([(sx*(20+q.uniform(0,10)),sy*(16+q.uniform(0,8)),96),(sx*(16+q.uniform(-4,16)),sy*(16+q.uniform(-2,12)),190+q.uniform(-20,20)),(sx*(18+q.uniform(-8,10)),sy*(14+q.uniform(-6,8)),330+q.uniform(-30,40))],q.uniform(3,6),r2 if q.random()<.6 else r_,[1.1,.9,.6]) for sx in(1,-1) for sy in(1,-1) for _ in(0,1)]; [L.boite(fer,(0,0,z),(cos(t),0,sin(t)),(-sin(t),0,cos(t)),Y3,(-34,-5,-24-k),(34,5,-20-k)) for k,(z,t) in enumerate(((150,.4),(262,-.35),(300,.25)))]
    for k,(x,y) in enumerate(((-34,-34),(34,-34),(-34,34),(34,34))): sphere(x,y,104,9,ivoire,1.1,0,2); B(noir,x-5,y-9.4,102,x-1,y-7,106); B(noir,x+1,y-9.4,102,x+5,y-7,106)
    q=random.Random(2); bougies([(q.uniform(-44,44),s*q.uniform(28,44),96) for s in(1,-1) for _ in range(12)]+[(s*42,q.uniform(-28,28),96) for s in(1,-1) for _ in range(5)]+[(q.uniform(-52,52),s*q.uniform(48,54),26) for s in(1,-1) for _ in range(6)])
    for i in range(9): t=i*.7; tube([(12*cos(t),10*sin(t),368),(20*cos(t+.4),17*sin(t+.4),388),(14*cos(t+.9),12*sin(t+.9),404+(i%3)*8)],1.6,r2,[1,.8,.2])      # couronne d'épines
    for y in(-60,60): lampe(0,y,140,17,(1,.5,.2),14); lampe(0,y,330,9,(1,.55,.24),18)
piece('monument sud',monument_sud)
def membre(p,q,pr,m,cote=18):
    """pièce tournée le long d'un axe quelconque : pr = [(avancement 0-1, rayon)]"""
    p,q=Vector(p),Vector(q); d=q-p; w=d.normalized(); u=w.orthogonal().normalized(); v=w.cross(u); V=[]; F_=[]
    for t,r in pr: V+=[tuple(p+d*t+(u*cos(2*pi*k/cote)+v*sin(2*pi*k/cote))*r) for k in range(cote)]
    for j in range(len(pr)-1): F_+=[(j*cote+k,j*cote+(k+1)%cote,(j+1)*cote+(k+1)%cote,(j+1)*cote+k) for k in range(cote)]
    F_+=[tuple(range(cote))[::-1],tuple(range(len(V)-cote,len(V)))]; return objet('membre',V,F_,m,lisse=True)
def gardien(c1,c2,texte_):
    """grand pantin de bois articulé, torse en boule, tête en passoire cloutée ; regarde vers +x, hauteur 300"""
    a,b=mm('pantin%s'%(c1,),c1,.6,brosse=.35),mm('pantin fonce%s'%(c2,),c2,.65,brosse=.3); S_=lambda p,r,sz=1,m=a:sphere(*p,r,m,sz,0,3); bague=lambda p,q,t,r,m=b:membre(p,q,[(t-.05,r*.8),(t-.04,r),(t+.04,r),(t+.05,r*.8)],m)
    for s,av in((1,16),(-1,-22)):                                  # jambes écartées, l'une en avant
        h,g_,c=(0,s*21,146),(av*.6,s*36,84),(av*.7,s*42,14); S_(h,19,1,b); membre(h,g_,[(0,10),(.06,17),(.14,19),(.18,23),(.5,27),(.78,29),(.8,26),(.84,24),(.9,18),(1,14)],a); bague(h,g_,.2,25); bague(h,g_,.8,31); S_(g_,16,1,b); membre(g_,c,[(0,12),(.1,19),(.14,21),(.36,23.5),(.62,19),(.82,14),(.86,18),(.96,18),(1,15)],a); bague(g_,c,.16,23); bague(g_,c,.88,20)
        profil([(-18,0),(-20,10),(-6,20),(14,17),(32,7),(32,0)],s*39-15,s*39+15,b,5,3)
        e,k,m=(0,s*62,238),(-8 if s>0 else 10,s*84,186),(20 if s>0 else 26,s*90,136); S_((0,s*56,238),28,1,a); bague((0,0,226),e,.62,34); membre(e,k,[(0,18),(.3,21),(.7,19),(1,13)],a); bague(e,k,.62,22); S_(k,15,1,b); membre(k,m,[(0,12),(.25,17),(.6,20),(.85,16),(1,14)],a); bague(k,m,.8,20); S_((m[0]+4,m[1]+s*3,m[2]-8),17,.95,b); [membre((m[0]+8+q*6,m[1]+s*2,m[2]-14),(m[0]+14+q*6,m[1]-s*2,m[2]-34),[(0,5),(.8,5),(1,3)],b,8) for q in(-1,0,1)]
    p,q=(38,100,0),(24,92,176); membre(p,q,[(0,7),(.04,8),(.06,5),(.45,5),(.47,8),(.52,8),(.54,5),(.93,6),(.95,10),(1,8)],b,12)          # canne tournée, main gauche
    S_((0,0,146),21,.85,a); tour(0,0,154,[(22,0),(34,6),(36,12),(30,17),(20,20),(18,30)],b,26); [tour(0,0,z,[(19,0),(21.5,1.5),(21.5,3.5),(19,5)],a,24) for z in(172,178)]; tour(0,0,172,[(18,0),(24,12),(42,26),(55,42),(58,56),(54,70),(40,84),(24,92)],a,30,ex=.9); [tour(0,0,z,[(r,0),(r+2.4,1),(r+2.4,4),(r,5)],b,30,ex=.9) for z,r in((196,43),(250,45))]
    for k in range(7): t=2*pi*k/7+.3; sphere(51*cos(t),56*sin(t),232,3.6,b,1,0,1)
    tour(4,0,260,[(18,0),(38,5),(47,12),(50,16),(50,20),(46,24),(38,33),(24,41),(8,46),(4,50),(4,56),(.5,60)],b,28)
    for r,z,n in((47,285,20),(41.5,292,18),(33,299,14)):
        for i in range(n): t=2*pi*(i+(n%4)*.25)/n; sphere(4+r*cos(t),r*sin(t),z,2.1,ivoire,1,0,1)
    m=mat('ecriture',(255,190,70),.5,0,.7,brosse=0,sale=0)          # inscription gravée qui luit, enroulée autour du torse
    for i,(t,r,z) in enumerate(texte_):
        for k,c in enumerate(t):
            q=(k-(len(t)-1)/2)*7.2/r
            if c!=' ': titre(c,r*.9*cos(q),r*sin(q),z,6,8.4,m,degrees(q)+90,'Black',1.4)
T_=(('ANIMA PRIMA VIGILAT',57.5,232),('NOLI TANGERE LIMEN',57,221),('HIC MANEBO OPTIME',54,210))
piece('gardien nord',lambda:gardien((58,68,122),(44,52,96),T_)); piece('gardien sud',lambda:gardien((88,56,52),(62,42,42),T_))
