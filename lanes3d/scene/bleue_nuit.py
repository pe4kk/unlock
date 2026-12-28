# La vue du dessus, de nuit : lune froide, réverbères bleutés, vitrines et porches chauds qui débordent sur le trottoir, néons vus par la tranche.
# Rien ici ne se voit depuis la rue (tout est « seulement haut »). Réglages généraux dans AMB et _lumiere (bleue.py).
AMBRE,MIEL,CREME_,ORANGE,ROSE_,BLEU_,VERTN=(1,.62,.28),(1,.72,.38),(1,.84,.6),(1,.46,.16),(1,.2,.55),(.45,.66,1),(.25,1,.72)
def nappe(x,y,z,u,w,l,p,c,larg=50,pente=1.1):
    """lumière de vitrine : rectangle posé contre un mur, tourné vers le trottoir ; u le long du mur, w vers la rue"""
    q=bpy.data.lights.new('nappe','AREA'); q.shape='RECTANGLE'; q.size=l*K; q.size_y=larg*K; q.energy=p; q.color=c; q.spread=radians(150); o=bpy.data.objects.new('nappe',q); X=Vector((*u[:2],0)); Z=-Vector((w[0]*pente,w[1]*pente,-1)).normalized(); Y=Z.cross(X); M=Matrix((X,Y,Z)).transposed().to_4x4(); M.translation=Vector((x*K,y*K,z*K)); o.matrix_world=M; o.visible_camera=False; bpy.context.scene.collection.objects.link(o); return o
def nuit():
    q=random.Random(17); murs=[e for e,_ in J['bats']]; TEINTE={'oracle':(MIEL,CREME_),'sel':(MIEL,AMBRE),'hotel':(CREME_,(.94,.95,.72)),'brun':(ORANGE,AMBRE),'club':(ROSE_,AMBRE,AMBRE),'brique':(AMBRE,ORANGE),'nu':(AMBRE,),'goth':(CREME_,AMBRE)}
    bande_=[mat('vitrine de nuit %d'%k,c,.5,0,e,brosse=0,sale=0) for k,(c,e) in enumerate((((255,196,112),1.5),((255,168,84),1.2),((255,220,170),1.3)))]
    for i,e in enumerate(murs):                      # vitrines : une travée sur deux environ, irrégulières
        e=e if aire(e)>0 else e[::-1]
        for a,b in zip(e,e[1:]+e[:1]):
            l,u,w=repere(a,b)
            if l<120: continue
            n=max(1,round(l/230)); s=l/n
            for k in range(n):
                t=(k+.5)*s; x,y=a[0]+u[0]*t,a[1]+u[1]*t; X_,Y_=x+w[0]*70,y+w[1]*70
                if abs(X_)>2690 or abs(Y_)>2400 or any(dedans(X_,Y_,m) for m in murs) or interieur(X_,Y_): continue
                rue=abs(X_)<640 or abs(Y_)<720; r=q.random()
                if r>(.74 if rue else .42): continue
                c=q.choice(TEINTE[NOM[i]]); f=q.uniform(.55,1)*(1 if rue else .55); L_=s*q.uniform(.45,.8); nappe(x+w[0]*10,y+w[1]*10,hi+118,u,w,L_,34*f*L_/150,c)
                L.boite(q.choice(bande_),(x,y,hi),u,w,Z3,(-L_/2,0,40),(L_/2,17,150))
    # réverbères : crosses bleutées de la rue, lanternes tièdes du pont, sortie du passage souterrain
    for s in(1,-1):
        for x,y,r in((432,880,180),(-432,900,0),(-424,2420,0),(1300,496,-90),(2100,496,-90),(-2100,496,-90)): t=radians(r+(0 if s>0 else 180)); X_,Y_=s*x+134*cos(t),s*y+134*sin(t); _spot0(X_,Y_,hi+396,X_,Y_,0,150 if abs(y)>600 else 105,(.5,.7,1),118,24)
        for x in(690,1070): [_spot0(s*x,b*150,zt(x)+300,s*x*.99,b*60,zt(x),105,(1,.82,.56),118,24) for b in(1,-1)]
        [_spot0(s*230,b*150,zt(230)+300,s*230,b*50,zt(230),60,(1,.84,.62),118,24) for b in(1,-1)]          # le milieu du tablier, sans trou bleu entre les lanternes
        for x in(1480,1830,2020,2176): [_spot0(s*x,b*120,zt(x)+330,s*x,b*50,zt(x),{1830:80,2020:44}.get(x,90),(1,.84,.6),120,24) for b in(1,-1)]
        for m_,y0,y1,d_ in((pave,-134,134,.6),(bordure,134,192,10.6),(bordure,150,192,20.6),(bordure,-192,-134,10.6),(bordure,-192,-150,20.6)): bande(m_,*sorted((s*2138,s*2838)),y0,y1,lambda x:hi-20,lambda x:zt(x)+d_)      # la chaussée et les trottoirs du pont continuent, sans couture, jusqu'au bord du plan
        [_spot0(s*2560,b*110,hi+330,s*2560,b*20,hi,44,(1,.84,.6),130,30) for b in(1,-1)]
        for x in(-250,250): _spot0(x,s*170,500,x*1.1,s*560,lo,150,(.86,1,.62),110,40)
        for x in(-1040,1040): _lampe0(x*s,494*s,hi+190,7,(1,.4,.2),10)
        _lampe0(s*418*-1,s*1040,hi+190,7,(.4,1,.5),10); _spot0(0,s*1500,900,0,s*1500,hi,130,(.62,.76,1),100,60); _spot0(0,s*2150,900,0,s*2150,hi,110,(.62,.76,1),100,60)
    # néons vus par la tranche, avec leur reflet sur la chaussée
    def trait(a,b,c,p,e=3.0,r=5,z=722,d=(0,0)): tube([(*a,z),(*b,z)],r,mat('trait neon %s'%(c,),tuple(int(255*v) for v in c),.4,0,e,brosse=0,sale=0)); p and _lampe0((a[0]+b[0])/2+d[0],(a[1]+b[1])/2+d[1],hi+210,p,c,30)
    trait((-470,-2321),(-378,-2321),ROSE_,60,d=(40,60)); trait((-536,-2120),(-536,-1900),ROSE_,26,1.4,4,d=(70,0)); trait((454,2480),(546,2480),(.32,.6,1),60,d=(-60,-60))
    for d in(0,): tube([(-556+d,2138+d,734),(-342-d,2138+d,734),(-342-d,2482-d,734),(-556+d,2482-d,734),(-556+d,2138+d,734)],3.4,mat('trait neon rouge',(255,62,44),.4,0,2.2,brosse=0,sale=0))
    am=mat('ampoules',(255,206,130),.4,0,2.6,brosse=0,sale=0); [sphere(-332,2150+j*39,726,4,am,1,0,1) for j in range(9)]; B(ARDO,-560,2134,690,-338,2486,731); _lampe0(-280,2308,hi+230,55,(1,.3,.18),30)
    trait((-1300,676),(-880,676),VERTN,40,1.8,4,d=(0,-60)); trait((-740,-560),(-520,-790),ORANGE,70,2.4,7,d=(60,60)); trait((-925,-612),(-712,-612),(.5,.74,1),34,2,6,d=(0,60)); trait((1010,-630),(1250,-630),MIEL,46,1.6,6,d=(0,60)); trait((584,-1410),(584,-1170),MIEL,46,1.6,6,d=(-60,0)); trait((590,820),(760,662),(.32,.66,1),60,1.8,5,d=(-50,-60))
    for x in(-1300,-900,-620): _lampe0(x,-2010,330,(5,9,11)[(x>-1000)+(x>-700)],(1,.34,.62),40)
    for x in(-1150,-760): _lampe0(x,-1960,420,34,AMBRE,30)
    # halls et cours où l'on joue : lanternes tièdes, et la lueur violette de la ruelle de l'hôtel (B030)
    for x,y,p,c in((-900,1290,46,CREME_),(-1250,1330,34,MIEL),(900,-1300,40,ORANGE),(1240,-1330,34,MIEL),(-900,-1290,50,ORANGE),(-1300,-1250,34,AMBRE),(-1700,2060,34,(.62,.3,1)),(1640,1250,30,AMBRE),(2060,1330,22,MIEL),(1640,-1500,30,AMBRE),(2150,-1700,24,MIEL),(-1700,-1280,28,AMBRE),(-2050,-1300,22,AMBRE),(1150,2300,26,MIEL)):
        if sol(x,y)<hi+60: _lampe0(x,y,hi+190,p,c,24)
    # murets de pierre au bord des cours en contrebas
    for k_,(z_,_,P_) in enumerate(FOSSES):
        for c_ in P_:
            p_=[(i*C-HX+8,HY-j*C-8) for i,j in c_]
            if k_==2 or k_==1 and not (p_[0][0]<0<p_[0][1]): continue
            for j_,(a,b) in enumerate(zip(p_,p_[1:]+p_[:1])):
                if max(abs(a[1]),abs(b[1]))>2540 and abs(a[1]-b[1])<40 or math.dist(a,b)<20: continue
                if any(dedans((a[0]+b[0])/2,(a[1]+b[1])/2,m) for m in murs): continue
                l,u,w=repere(a,b); h_=(hi,320,lo)[k_]+.6*j_; L.boite(PONT,(*a,h_),u,w,Z3,(-20,-20,-90),(l+20,20,16)); L.boite(PONTC,(*a,h_),u,w,Z3,(-24,-24,16),(l+24,24,24))
    # cours du fond : lanternes sur pied, caisses et bennes, pour qu'elles ne restent pas vides
    for x,y,c in((-2060,1700,AMBRE),(-1960,2220,MIEL),(-2540,1980,AMBRE),(2440,-1640,AMBRE),(1980,-1560,MIEL),(1700,-2280,AMBRE),(2480,-2240,MIEL),(1660,1330,AMBRE)): poser('candelabre',x,y); _lampe0(x+30,y-20,sol(x,y)+230,60,c,30)
    for n_,x,y,r in(('benne',-1860,1720,20),('caisse bois',-2140,1790,10),('caisse bois',-2080,1850,40),('caisse',-2200,1720,0),('benne',-2560,2260,90),('caisse bois',-1840,2330,15),('caisse',-1900,2370,50),('benne',2360,-1900,0),('caisse bois',2560,-1560,20),('caisse bois',2500,-1500,50),('caisse',2110,-1480,10),('caisse bois',1900,-2100,0),('caisse',1960,-2160,30),('benne',1720,-1760,80)): poser(n_,x,y,None,r,1.25)
    # toits : verrières éclairées, édicules, réservoirs, conduits ; les couvertures ajoutées ne restent pas nues
    al=mm('gaine',(96,100,112),.6,.2); vr=mat('verriere de nuit',(255,184,104),.5,0,.25,brosse=0,sale=0); vf=mat('verriere froide',(120,160,220),.4,0,.14,brosse=0,sale=0)
    def libre(x,y,r,P): return all(dedans(x+a*r,y+b*r,P) for a in(-1,1) for b in(-1,1))
    vs=mat('verriere eteinte',(52,62,82),.35,0,0,brosse=0,sale=0); vd=mat('verriere faible',(200,140,86),.5,0,.09,brosse=0,sale=0); serie=[0]
    for s in(1,-1): t=radians(-47 if s>0 else 133); prisme([(s*650+a*cos(t)-b*sin(t),s*738+a*sin(t)+b*cos(t)) for a,b in((-176,-46),(176,-46),(176,74),(-176,74))],[],690,713,(ORA if s>0 else BRUN)['mur'],TOITS[1],para=7,mrebord=REBORD)      # toit simple sur les entrées d'angle
    def verriere(x,y,l,h,m,z=706):
        k=serie[0]; serie[0]+=1; nx,ny,p=((4,2,30),(2,2,30),(6,1,26),(3,3,24),(2,1,34),(5,2,22),(3,1,36))[k%7]; r=random.Random(k+3)          # formats variés, carreaux inégaux, une verrière sur trois éteinte
        l,h=nx*p/2,ny*p/2; B(menu,x-l-5,y-h-5,z-4,x+l+5,y+h+5,z+12)
        for i in range(nx):
            for j in range(ny): B(vs if k%3==2 or r.random()<.22 else vd if r.random()<.35 else m,x-l+i*p+2,y-h+j*p+2,z,x-l+(i+1)*p-2,y-h+(j+1)*p-2,z+16)
    TT=[([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]) for x0,y0,x1,y1 in COUVERTS]
    for P in TT+murs:
        x0,x1,y0,y1=bbox(P); pris=[p for p in SUR_TOIT if not P in TT]; neuf=P in TT; z=738 if neuf else 704
        for _ in range(int((x1-x0)*(y1-y0)/(26000 if neuf else 30000))+1):
            x,y=q.uniform(x0,x1),q.uniform(y0,y1); t=q.random()
            if not libre(x,y,88,P) or any(hypot(x-a,y-b)<170 for a,b in pris) or not neuf and any(a-60<x<c+60 and b-60<y<d+60 for a,b,c,d in COUVERTS): continue
            pris.append((x,y))
            if t<.48: verriere(x,y,62,40,vr if q.random()<.7 else vf,z+2)
            elif t<.66: B(ROUGE['mur'],x-52,y-40,z,x+52,y+40,z+86); B(GRIS['pierre'],x-58,y-46,z+84,x+58,y+46,z+93); B(bande_[0],x-14,y-44,z+2,x+14,y-40,z+66); _lampe0(x,y-70,z+56,5,AMBRE,12)
            elif t<.8 and neuf: tour(x,y,z,[(52,0),(52,10),(49,76),(54,82),(4,120)],bois,16)
            else: B(al,x-60,y-10,z,x+60,y+10,z+26); B(al,x+36,y-46,z,x+60,y+10,z+26); cyl(x-40,y,z+26,22,12,fer)
seulement('haut',nuit)
