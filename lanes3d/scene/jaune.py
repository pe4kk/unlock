# York : Docks. Cour en contrebas, pont ferroviaire, pile du pont suspendu, gare de fret, chantier, quai.
import commun as _c, bmesh, itertools
AMB.update(ambiance=(158,148,146),force_ambiance=1.25,soleil=(255,206,170),force_soleil=.5,angle_soleil=(48,-128),brume=(84,64,54),dist_brume=4900,brume_bleue=(74,82,104),dist_bleue=4200,expo=.73,contraste=1.0,saturation=.86)
J=G['J']; g=G['g']; hi,lo=260,132; QUAI=292; D=G['D']
# ================================================================== matières
from peint_jaune import peint as _peint,deplier
GENRES=('pierre','lisse','brique','bois','caisse','carton','sac','toile','metal','sol','massif','panneau')
def teinte(c,s=.80):
    """ramène les bruns vers le brun-gris mesuré sur les photos"""
    l=.3*c[0]+.59*c[1]+.11*c[2]; return tuple(min(255,(l+(v-l)*s)*(q if s<.79 else 1)) for v,q in zip(c,(1.03,1.03,.98)))
def b_(n,c,t,e=0,**k):
    """matière peinte du genre voulu ; seules les tôles ondulées gardent une texture"""
    return _peint(n,teinte(c,.74 if t in('bois','caisse') else .80),t,k.get('rug',.9),k.get('met',0),k.get('sale',.5),k.get('brut',False)) if t in GENRES else mat(n,teinte(c),k.pop('rug',.88),tex=t,ech=e,**k)
PIERRE=b_('pierre brune',(148,110,80),'pierre',460,force=.40,nor=.35,sale=.5)
PIERRE2=b_('pierre taillee',(158,114,80),'lisse',300,force=.5,sale=.5)
PIERREG=b_('pierre gris clair',(128,104,80),'lisse',300); BEIGE=b_('acier beige',(150,122,92),'lisse',300); TRAV=[b_(f'traverse{i}',c,'bois',200) for i,c in enumerate(((126,99,74),(110,86,64),(138,109,82)))]
MUR=b_('mur lisse',(140,100,72),'lisse',560,force=.32,nor=.3,sale=.45)
BRIQUE=b_('brique rouge',(140,86,62),'brique',270,force=.42,sale=.5); BRIQUE2=b_('brique brune',(122,91,70),'brique',270,force=.40,sale=.5); BRIQUED=b_('brique des docks',(118,72,50),'brique',270,force=.22,sale=.55); BRIQUES=b_('brique sombre',(80,60,50),'brique',270,force=.4,sale=.5)
BOIS=[b_(f'bois{i}',c,'bois',230,force=.55,nor=.4,sale=.55) for i,c in enumerate(((134,92,60),(120,80,52),(148,104,70),(108,72,48)))]
BOISF=[b_(f'boisf{i}',c,'bois',230,force=.5,nor=.4,sale=.5) for i,c in enumerate(((84,57,41),(72,49,37),(96,66,47)))]
CAIS=[b_(f'caisse{i}',c,'bois',260,force=.4,nor=.3,sale=.5) for i,c in enumerate(((150,102,64),(132,88,56),(166,116,74),(118,80,54)))]
CAISP=[b_(f'panneau de caisse{i}',c,'caisse') for i,c in enumerate(((158,106,64),(140,92,56),(172,120,76)))]
SAC=[b_(f'sac{i}',c,'sac',60,force=.35,nor=.25,brosse=.16,sale=.75,rug=.95) for i,c in enumerate(((164,121,82),(148,107,70),(176,133,92)))]
ACIER=b_('acier peint',(128,96,66),'metal',260,force=.3,nor=.12,rug=.62,sale=.55); ACIERF=b_('acier sombre',(98,76,58),'metal',260,force=.35,nor=.15,rug=.6,sale=.5); PYLONE=b_('acier du pylone',(106,73,52),'panneau',rug=.65,sale=.4)
FER=mat('fer',(44,38,36),.5,.5,brosse=.1,sale=.3); NOIR=mat('noir',(16,13,13),.8,brosse=0,sale=0); RAIL=mat('rail',(58,50,48),.35,.7,brosse=.1,sale=.3)
TOIT=b_('toit goudron',(84,83,89),'sol',420,force=.6,brosse=.07); TOLE=b_('tole',(156,134,112),'corrugated_iron',120,force=.5,rug=.6)
VERRE=mat('verre',(34,30,34),.18,brosse=.15,sale=0); LUM=verre_allume('lum',(240,176,108),.28); LUMF=verre_allume('lum faible',(220,150,86),.2)
LUMG_=verre_allume('lum verte',(168,190,92),.2); AMPOULE=mat('ampoule',(255,190,112),.4,0,3.4,brosse=0); LAMPE=mat('lampe allumee',(255,206,140),.4,0,3,brosse=0); LAMPEA=mat('lampe ambrée',(255,196,112),.4,0,3.2,brosse=0); PAPIER=mat('papier',(206,186,152),.9,brosse=.12); CLAIR=b_('pierre claire',(186,150,112),'lisse',260,force=.5,sale=.5)
PASSE=mat('lettres passées',(150,128,98),.8,brosse=.25); PANN=mat('panneau',(54,42,35),.7,brosse=.2); ECRIT=mat('lettres',(214,190,152),.7,brosse=.15); JAUNE=mat('plaque jaune',(206,150,52),.7,brosse=.2)
LAITON=mat('laiton',(186,130,60),.35,.8,brosse=.15); CHAUD=(1,.73,.46); CACHE=[]; HAUT=[]; CIEL=Lot()   # hauteurs qui couvriraient le terrain : cachées dans la vue de haut
FINI=Lot(); GROS=Lot()   # lots au bord adouci : planches et menuiseries, gros volumes
# rien n'est d'équerre dans le jeu : chaque boîte a des coins un peu déplacés, chaque caisse est légèrement voilée
_al,_voile,_poly0=random.Random(77),[None],Lot.poly
def _boite(s,m,o,u,v,w,a,b):
    e=[min(.04*abs(q-p),1.8) for p,q in zip(a,b)]; d=lambda i,bas=False:(-abs(_al.uniform(-1,1)) if bas else _al.uniform(-1,1))*e[i]
    P=[tuple(o[i]+u[i]*x_+v[i]*y_+w[i]*z_ for i in range(3)) for k in(0,1) for x,y in((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1])) for x_,y_,z_ in((x+d(0),y+d(1),(b if k else a)[2]+d(2,not k)),)]; s.poly(m,P,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def _poly(s,m,pts,faces): _poly0(s,m,[_voile[0](q) for q in pts] if _voile[0] else pts,faces)
Lot.boite,Lot.poly=_boite,_poly
def voile(amp=.055):
    """décorateur pour f(x,y,z,lx,ly,lz,rot) : les huit coins du volume bougent au hasard, tout ce qu'il contient suit"""
    def deco(f):
        def g_(x,y,z,lx,ly,lz,rot=0,*a,**k):
            c,s_=math.cos(math.radians(rot)),math.sin(math.radians(rot)); e=amp*min(lx,ly,lz); D=[[_al.uniform(-e,e),_al.uniform(-e,e),0 if i<4 else _al.uniform(-e,e*.6)] for i in range(8)]
            def T(q):
                dx,dy=q[0]-x,q[1]-y; u,v,t=(dx*c+dy*s_)/lx+.5,(dy*c-dx*s_)/ly+.5,(q[2]-z)/lz; W=[(1-u)*(1-v)*(1-t),u*(1-v)*(1-t),(1-u)*v*(1-t),u*v*(1-t),(1-u)*(1-v)*t,u*(1-v)*t,(1-u)*v*t,u*v*t]; d=[sum(w*D[i][j] for i,w in enumerate(W)) for j in range(3)]; return (q[0]+d[0]*c-d[1]*s_,q[1]+d[0]*s_+d[1]*c,q[2]+d[2])
            if _voile[0]: return f(x,y,z,lx,ly,lz,rot,*a,**k)
            _voile[0]=T
            try: return f(x,y,z,lx,ly,lz,rot,*a,**k)
            finally: _voile[0]=None
        return g_
    return deco
def rep(x,y,rot=0):
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot)); return (lambda a,b:(x+a*c-b*s,y+a*s+b*c)),(c,s,0),(-s,c,0)
def bt(m,x,y,z,lx,ly,lz,rot=0,lot=None,incl=0,axe=0):
    """boîte dans un lot (centre x,y, base z). incl : penche de incl degrés, autour de sa longueur (axe=0) ou de sa largeur (axe=1)"""
    _,u,v=rep(x,y,rot); w=(0,0,1)
    if incl:
        ci,si=math.cos(math.radians(incl)),math.sin(math.radians(incl)); u,v=Vector(u),Vector(v); q=Vector(w)
        if axe: u,w=u*ci+q*si,q*ci-u*si
        else: v,w=v*ci+q*si,q*ci-v*si
    (lot or FINI).boite(m,(x,y,z),u,v,w,(-lx/2,-ly/2,0),(lx/2,ly/2,lz))
def poutre(m,p,q,l,h,lot=None,haut=(0,0,1)):
    """barre de section l x h entre deux points de l'espace"""
    p,q=Vector(p),Vector(q); u=(q-p); n=u.length; u/=n; h_=Vector(haut); v=h_.cross(u)
    if v.length<.05: v=Vector((1,0,0)).cross(u)
    v.normalize(); w=u.cross(v); (lot or FINI).boite(m,p,u,v,w,(0,-l/2,-h/2),(n,l/2,h/2))
def rivets(m,p,q,n,r=3.2,nor=(0,-1,0)):
    """ligne de têtes de rivets : petites pyramides à 6 pans"""
    p,q,w=Vector(p),Vector(q),Vector(nor); u=(q-p).normalized(); v=w.cross(u)
    for i in range(n):
        c=p+(q-p)*((i+.5)/n); P=[tuple(c+(u*math.cos(k*1.0472)+v*math.sin(k*1.0472))*r) for k in range(6)]+[tuple(c+w*r*.7)]; L.poly(m,P,[(k,(k+1)%6,6) for k in range(6)])
def plaque(m,pts,ep,nor,lot=None):
    """polygone plat épaissi : pts dans l'espace, ep le long de nor"""
    k=len(pts); w=Vector(nor)*ep; V=[tuple(p) for p in pts]+[tuple(Vector(p)+w) for p in pts]; (lot or FINI).poly(m,V,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])
def tronc(m,z0,z1,b0,b1,lot=None):
    """volume entre deux contours de même nombre de points (mur en fruit, pied évasé, corniche)"""
    k=len(b0); (lot or GROS).poly(m,[(*p,z0) for p in b0]+[(*p,z1) for p in b1],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])
def elargi(b,d):
    """contour convexe (sens direct) décalé de d vers l'extérieur"""
    n=len(b); o=[]
    for i in range(n):
        p,a,c=Vector(b[i]),Vector(b[i-1]),Vector(b[(i+1)%n]); d1=(p-a).normalized(); d2=(c-p).normalized(); n1=Vector((d1.y,-d1.x)); n2=Vector((d2.y,-d2.x)); q=(n1+n2); q/=max(.2,1+n1.dot(n2)); o.append(tuple(p+q*d))
    return o
# ================================================================== lettres : police intégrée de Blender déformée, et cursive tracée ici
GRAS,ETROIT,GRAVE=(.022,.92,1.0),(.03,.62,1.05),(0,.9,1.25)   # graisse, largeur, interlettrage
def lettres(t,x,y,z,taille,m,rot=0,ep=.8,style=GRAS):
    o=texte(t,x,y,z,taille,m,rot,ep=ep); o.data.offset=style[0]*taille*K; o.scale=(style[1],1,1); o.data.space_character=style[2]; o.data.space_line=.85; return o
CURSIVE={'R':(.64,[(.18,1),(.12,.6),(.02,0)],[(-.06,.8),(.15,1.03),(.44,1.01),(.52,.78),(.36,.58),(.12,.52),(.3,.42),(.42,.1),(.58,0),(.72,.12)]),'e':(.42,[(-.02,.2),(.22,.27),(.34,.42),(.22,.53),(.07,.36),(.07,.12),(.2,0),(.42,.14)]),
    'd':(.58,[(.36,.42),(.2,.5),(.04,.28),(.08,.02),(.24,.06),(.38,.4),(.5,1.02),(.42,.3),(.43,.02),(.58,.12)]),' ':(.2,),'C':(.6,[(.56,.8),(.5,1.01),(.28,.98),(.05,.62),(.04,.22),(.24,0),(.48,.1),(.62,.3)]),
    'r':(.4,[(0,.1),(.1,.54),(.15,.4),(.33,.46),(.27,.2),(.3,.02),(.42,.12)]),'o':(.46,[(.24,.52),(.05,.32),(.07,.04),(.25,0),(.4,.24),(.24,.52),(.5,.42)]),'s':(.38,[(0,.12),(.22,.56),(.24,.38),(.33,.14),(.18,0),(.02,.06)],[(.3,.05),(.42,.14)])}
def cursive(t,x,y,z,taille,m,rot=0):
    """écriture liée au pinceau, pleins et déliés, paraphe dessous (enseigne Red Cross)"""
    l=sum(CURSIVE[c][0] for c in t); P,_,_=rep(x,y,rot); a=-l/2; S=[]
    for c in t: S+=[[(a+px,py) for px,py in q] for q in CURSIVE[c][1:]]; a+=CURSIVE[c][0]
    S.append([(-l*.42,-.24),(0,-.15),(l*.3,-.2),(l*.5,-.12)]); c=bpy.data.curves.new('cursive','CURVE'); c.dimensions='3D'; c.bevel_depth=.04*taille*K; c.bevel_resolution=1; c.resolution_u=8; c.materials.append(m)
    for q in S:
        s=c.splines.new('BEZIER'); s.bezier_points.add(len(q)-1)
        for i,(p,(u,w)) in enumerate(zip(s.bezier_points,q)): X_,Y_=P((u+.12*w)*taille,0); p.co=(X_*K,Y_*K,(z+(w-.45)*taille)*K); p.handle_left_type=p.handle_right_type='AUTO'; j=max(1,i); p.radius=1.25 if q[j][1]<q[j-1][1]-.1 else .7
    o=bpy.data.objects.new('cursive',c); bpy.context.scene.collection.objects.link(o); return o
# ================================================================== relief : bords francs autour de la cour
yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]]; GX,GY=xx*C-HX+8,HY-yy*C-8
def masque(p): M=np.zeros(g.shape,np.uint8); cv2.fillPoly(M,[np.int32([[(a+HX)/C*16-8,(HY-b)/C*16-8] for a,b in p])],1,shift=4); return M>0
COUR=[(-1130,470),(-1000,650),(-804,492),(-324,976),(-420,1092),(-420,1186),(752,1186),(752,530),(900,330),(860,-330),(800,-600),(800,-784),(-980,-784),(-1040,-520),(-1130,-330)]
m_=masque(COUR); g[m_&(g>lo-12)&(GX<560)]=lo; z_=m_&(GX>=560)&(g>lo); g[z_]=lo
g[(GX>-1290)&(GX<-1115)&(abs(GY)<480)]=QUAI; g[(GX<-1115)&(GX>-1300)&(GY>-1000)&(GY<800)&(g>200)]=QUAI
z_=(GX<-1030)&(GX>-1240)&(GY<-400)&(GY>-1000)&~m_; g[z_]=QUAI
g[(GY>1186)&(GY<1262)&(GX>-420)&(GX<-186)]=hi; g[(GY>1186)&(GY<1262)&(GX>100)&(GX<425)]=hi
for x0,x1,y0,y1,s in((-186,100,1062,1240,1),(428,760,1062,1240,1),(-336,-86,-950,-780,-1),(-965,-660,-950,-780,-1),(440,800,-950,-780,-1)):
    z_=(GX>x0)&(GX<x1)&(GY>y0-10)&(GY<y1+10); t=np.clip((GY-y0)/(y1-y0),0,1); t=t if s>0 else 1-t; g[z_]=(lo+t*(hi-lo)-22)[z_]
g[(GY<-784)&(GY>-860)&(GX>-86)&(GX<440)]=hi; g[(GY<-784)&(GY>-960)&(GX>-660)&(GX<-336)]=hi-8
g[(GX>-1110)&(GX<-890)&(GY>-1490)&(GY<-1280)]=hi   # trace de la charrette, modelée à part
g[(GY<=-1064)&(GY>-1200)&(GX>-1300)&(GX<-850)]=hi; g[(GY>-1064)&(GY<-1000)&(GX>-1300)&(GX<-975)]=QUAI; g[(GY<-952)&(GY>-1070)&(GX>=-975)&(GX<-850)]=hi   # marche franche au bord du quai
g[(GX>-1812)&(GX<-1290)&(GY>-2186)&(GY<-1790)]=hi; g[(GX>740)&(GX<1204)&(GY>1528)&(GY<1970)]=hi; g[(GX>-1960)&(GX<-1260)&(GY>-2300)&(GY<-1150)&(g>hi+2)]=hi
for x0,x1,y0,y1 in((-300,744,1290,2680),(-960,-100,-2540,-964)): g[(GX>x0)&(GX<x1)&(GY>y0)&(GY<y1)&(g>hi+8)&(g<hi+90)]=hi   # traces d'objets modelés à part
g[(GY>=-886)&(GY<-770)&(GX>-664)&(GX<-336)]=lo   # la proue de planches cache ce vide
# ================================================================== pièces de menuiserie
def planches(x0,x1,y0,y1,z,m,larg=26,sens='x',ep=7,jeu=3,sauf=None,desordre=1.2):
    """platelage : planches le long de x (ou y), teintes et niveaux un peu irréguliers"""
    a0,a1,b0,b1=(x0,x1,y0,y1) if sens=='x' else (y0,y1,x0,x1); b=b0
    while b<b1-4:
        l=min(larg*R.uniform(.85,1.2),b1-b); a=a0
        while a<a1-2:
            n=min(a1-a,R.uniform(170,330)); n=a1-a if a1-a-n<60 else n; cx,cy=a+n/2,b+l/2; px,py=(cx,cy) if sens=='x' else (cy,cx)
            if not(sauf and sauf(px,py)): bt(R.choice(m),px,py,z-ep+R.uniform(-desordre,desordre),n-jeu,l-jeu,ep,(0 if sens=='x' else 90)+R.uniform(-.25,.25))
            a+=n
        b+=l
def mur_bois(a,b,z0,z1,m=None,poteaux=190,cap=True,ph=31,creux=None):
    """mur de soutènement en bois, extérieur à droite de a->b : madriers horizontaux, poteaux, couronnement"""
    m=m or BOIS; l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); o=(a[0],a[1],z0); H=z1-z0; k=max(1,round(H/(ph*1.55))); B=lambda mm,p,q,lot=FINI:lot.boite(mm,o,u,(0,0,1),w,p,q)
    for i in range(k):
        x=0
        while x<l-1:
            n=min(l-x,R.uniform(260,460)); n=l-x if l-x-n<130 else n
            if not(creux and creux[0]<x+n/2<creux[1]): B(R.choice(m),(x+.6,i*H/k+.4,-6),(x+n-1,(i+1)*H/k-1.2,5+R.uniform(-.8,.8)))
            x+=n
    np_=max(1,round(l/poteaux))
    for i in range(np_+1):
        x=min(l-9,max(9,i*l/np_))
        if not(creux and creux[0]+4<x<creux[1]-4): B(R.choice(BOISF+m[:1]),(x-9,-4,0),(x+9,H-2,13))
    if cap: B(m[0],(-6,H-3,-16),(l+6,H+11,22)); B(m[1],(-3,H-15,0),(l+3,H-3,14)); B(m[-1],(0,0,0),(l,16,15))
def escalier(x0,x1,yb,yh,z0,z1,s=1,n=9,rampe=True,m=None,plein=False):
    """volées de marches montant de yb (bas) à yh (haut), planche à glisser au milieu, limons"""
    m=m or BOIS; dy=(yh-yb)/n; dz=(z1-z0)/n; xm=(x0+x1)/2; V=((x0,xm-21),(xm+21,x1)) if rampe else ((x0,x1),)
    for a,b in V:
        for i in range(n):
            y=yb+dy*(i+.5); z=z0+dz*(i+1); bt(R.choice(m),(a+b)/2,y,z-7,b-a-10,abs(dy)+7,7,R.uniform(-.4,.4)); bt(m[(i+1)%3],(a+b)/2,y+dy*.46,z-dz-4 if not plein else z-7,b-a-8,4,dz+(1 if not plein else 4)); (plein and i==0) and bt(m[1],(a+b)/2,y-dy*.40,z0-8,b-a-8,4,dz+3)
        for x in(a+3,b-3): poutre(m[1],(x,yb-dy*.4,z0+4),(x,yh,z1+3),7,24)
    if rampe:
        k=5; bt(m[2],xm,yh-dy*.2,z1-22,46,abs(dy)*1.5,34)   # tablette qui ferme le vide au sommet de la glissière
        for i in range(k): p,q=i/k,(i+1)/k-.012; poutre(R.choice(m[:3]),(xm,yb+(yh-yb)*p,z0+(z1-z0)*p+14),(xm,yb+(yh-yb)*q,z0+(z1-z0)*q+14),34,6)
        bt(m[2],xm,yb-dy*.22,z0-6,46,5,24+dz*.2)   # planche de pied, ferme le vide sous la glissière
        for x in(xm-20,xm+20): poutre(m[0],(x,yb-dy*.3,z0+12),(x,yh+dy*.1,z1+14),6,16)
def balustrade(a,b,z,m=None,h=66,pas=46):
    """garde-corps de pierre claire : frise continue d'anneaux percés d'un losange, petits losanges entre eux, dés à base évasée (J057, J104)"""
    m=m or PIERREG; l=math.dist(a,b); u=Vector(((b[0]-a[0])/l,(b[1]-a[1])/l,0)); w=Vector((u.y,-u.x,0)); o=Vector((a[0],a[1],z)); B=lambda p,q:FINI.boite(m,o,u,(0,0,1),w,p,q); np_=max(1,round(l/210)); e=l/np_; Zv=Vector((0,0,1))
    B((0,0,-8),(l,8,8)); B((-2,h-9,-11),(l+2,h,11)); B((0,h-13,-7),(l,h-9,7)); r=(h-21)/2; zc=8+r
    for i in range(np_+1): x=min(l-9,max(9,i*e)); B((x-10,0,-11),(x+10,h-1,11)); B((x-14,0,-14),(x+14,13,14))
    for i in range(np_):
        x0,x1=i*e+(20 if i==0 else 10),(i+1)*e-(20 if i==np_-1 else 10); n=max(1,round((x1-x0)/pas)); d=(x1-x0)/n; rx=min(d/2+1.5,r+3); k=20
        for j in range(n):
            c=o+u*(x0+(j+.5)*d)+Zv*zc; V=[]
            for q in range(k): t=2*math.pi*q/k; cs,sn=math.cos(t),math.sin(t); ri=.60/(abs(cs)**1.25+abs(sn)**1.25)**.8; V+=[tuple(c+u*(cs*rx*f)+Zv*(sn*r*f)+w*g_) for f,g_ in((1,-5),(1,5),(ri,5),(ri,-5))]
            L.poly(m,V,[(4*q+g_,4*q+(g_+1)%4,4*((q+1)%k)+(g_+1)%4,4*((q+1)%k)+g_) for q in range(k) for g_ in range(4)])
        for j in range(n+1):
            for s_ in(-1,1): c=o+u*(x0+j*d)+Zv*(zc+s_*r*.72); plaque(m,[c+u*p*6.5+Zv*q*7.5-w*4 for p,q in((-1,0),(0,-1),(1,0),(0,1))],8,w)
def borne(x,y,z,m=None,h=92,l=34,rot=0):
    """pilier de pierre coiffé d'un petit dôme pointu"""
    m=m or PIERREG; bt(m,x,y,z,l+6,l+6,12,rot); bt(m,x,y,z+8,l,l,h-14,rot); bt(m,x,y,z+h-7,l+6,l+6,7,rot); tour(x,y,z+h,[(l*.50,0),(l*.54,5),(l*.53,14),(l*.45,25),(l*.30,34),(l*.14,39),(4,42),(4,45),(1,49)],m,20)
# ================================================================== sacs de sable
_sac=[]
def _maille_sac(i):
    """sac de grain tassé : pavé très arrondi, bouts carrés cousus, ventre plat, plis qui partent des coutures, creux au milieu"""
    q=random.Random(i); n,k=26,20; V=[];F=[];U=[]; ph=[q.uniform(0,6.28) for _ in range(6)]; pli=[(q.uniform(-.55,.55),q.uniform(.05,.10),q.uniform(-.5,.5)) for _ in range(3)]; tw=q.uniform(-.10,.10)
    for a in range(n+1):
        t=a/n*2-1; x=math.copysign(abs(t)**.86,t); e=max(0,1-abs(x)**5.5); hh=.16+.84*e**.50; ll=.90+.10*e**.6-.05*math.exp(-(x/.35)**2)*math.sin(ph[4])
        for b in range(k):
            w=2*math.pi*b/k; c,s=math.cos(w),math.sin(w); y=math.copysign(abs(c)**.62,c); z=math.copysign(abs(s)**.74,s); z*=.86 if z<0 else 1.0; fr=max(0,(abs(x)-.55)/.45)
            r=1+.035*math.sin(3*w+ph[0]+2*x)+.05*fr*math.sin(7*w+ph[1])*(1-fr*.4)      # fronces vers les bouts
            for p,la,o in pli: r-=(la*.9)*math.exp(-((x-p-o*.25*c)/.055)**2)*(.35+.65*max(0,s+.25)); r+=la*.35*math.exp(-((x-p-o*.25*c-.10)/.07)**2)
            zz=z*hh*r-.10*math.exp(-(x/.5)**2)*(z>0)*(.5+.5*math.sin(ph[2])); V.append((x*(1+.02*math.sin(2*w+ph[3])),(y*ll*r)+tw*x,zz)); U.append((x*.5+.5,b/k))
    for a in range(n):
        for b in range(k): F.append((a*k+b,a*k+(b+1)%k,(a+1)*k+(b+1)%k,(a+1)*k+b))
    F+=[tuple(range(k))[::-1],tuple(range(n*k,(n+1)*k))]
    # couture de fermeture : ourlet plat dentelé au bout
    m0=len(V)
    for s_ in(-1,1):
        o=len(V); L_=9
        for g_ in range(L_+1): y=(g_/L_*2-1)*.86; d=.035+.012*(g_%2); [V.append((s_*(.985+e_*d),y+tw*s_,h+.03*math.sin(g_*1.3+ph[5]))) for e_,h in((0,.07),(1,.03),(1,-.03),(0,-.07))]
        for g_ in range(L_):
            for e_ in range(4): f=(o+g_*4+e_,o+g_*4+(e_+1)%4,o+g_*4+4+(e_+1)%4,o+g_*4+4+e_); F.append(f if s_>0 else f[::-1])
    me=bpy.data.meshes.new(f'sac{i}'); me.from_pydata([(a*K,b*K,c*K) for a,b,c in V],[],F); me.materials.append(SAC[i%3]); me.shade_smooth(); d=q.uniform(0,1)
    uv=me.uv_layers.new(name='m'); co=[V[l.vertex_index] for l in me.loops]; uv.data.foreach_set('uv',[z for x,y,c in co for z in(x*.36+d+c*.06,y*.22+c*.12+d*.37)]); [me.uv_layers.new(name=nm) for nm in('b0','b1')]; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def sac(x,y,z,rot=0,lx=58,ly=31,lz=15,rx=0,ry=0):
    if not _sac: _sac.extend(_maille_sac(i) for i in range(9))
    o=bpy.data.objects.new('sac',R.choice(_sac)); o.location=(x*K,y*K,(z+lz)*K); o.scale=(lx*.90,ly,lz*1.06); o.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rot+180*R.randrange(2))); bpy.context.scene.collection.objects.link(o); return o
def pile_sacs(x,y,z,lx,ly,h,rot=0,fruit=.5):
    """pile en fruit : chaque rang posé en travers du précédent, sacs débordants, quelques-uns glissés au pied"""
    n=max(1,round(h/22)); P,_,_=rep(x,y,rot)
    for e in range(n):
        t=1-fruit*(e/n)**1.2; a,b=lx*t,ly*t; tr=e%2; A,B_=(b,a) if tr else (a,b); na=max(1,round(A/92)); nb=max(1,round(B_/64))
        for i in range(na):
            for j in range(nb):
                u,v=((i+.5)/na-.5)*A,((j+.5)/nb-.5)*B_; u,v=(v,u) if tr else (u,v)
                if na>1 and nb>2 and 0<i<na-1 and 0<j<nb-1 and e<n-1: continue
                q=R.uniform(.88,1.14); sac(*P(u+R.uniform(-13,13),v+R.uniform(-9,9)),z+e*h/n-2,rot+(90 if tr else 0)+R.uniform(-15,15),A/na*.60*q,B_/nb*.62/q,h/n*R.uniform(.80,.98),R.uniform(-6,6),R.uniform(-6,6))
# ================================================================== caisses, balles, tonneaux
@voile(.055)
def caisse(x,y,z,lx,ly,lz,rot=0,m=None,cadre=True,diag=False,lot=None):
    """caisse à claire-voie : panneaux de planches, cadre en relief, couvercle débordant"""
    lot=lot or FINI; m=m if m is not None else R.choice(CAIS); P,u,v=rep(x,y,rot); bt(R.choice(CAISP),x,y,z,lx-6,ly-6,lz-3,rot,lot); c=max(6,min(13,min(lx,ly,lz)*.14)); f=R.choice(CAIS)
    bt(f,x,y,z+lz-5,lx+3,ly+3,5,rot,lot)
    for s_ in(-1,1):
        for (o,ax,la) in(((0,s_*(ly/2-3)),0,lx),((s_*(lx/2-3),0),1,ly)):
            q=P(*o); r=rot+90*ax
            if cadre:
                bt(f,*q,z,la,4,c,r,lot); bt(f,*q,z+lz-c-5,la,4,c,r,lot)
                for e in(-1,1): d=e*(la/2-c/2); bt(f,*P(o[0]+(0 if ax else d),o[1]+(d if ax else 0)),z,c,5,lz-4,r,lot)
        if diag:
            for ax in(0,1):
                la=(ly if ax else lx)/2-c; a,b=(P(-la,s_*(ly/2-1)),P(la,s_*(ly/2-1))) if not ax else (P(s_*(lx/2-1),-la),P(s_*(lx/2-1),la)); poutre(f,(*a,z+c),(*b,z+lz-c-4),4,c*.9,lot)
def balle(x,y,z,lx,ly,lz,rot=0):
    """ballot de toile bien plein, sanglé dans les deux sens"""
    m=b_('ballot',(156,112,64),'toile',sale=.7); q=boite(x,y,z,lx-2,ly-2,lz-1,m,rot,11); q.modifiers[0].segments=3; P,_,_=rep(x,y,rot); f=BOISF[2]
    for a in(-.27,.27): bt(f,*P(a*lx,0),z+1,3.4,ly+.8,lz-1.4,rot); bt(f,*P(0,a*ly),z+1,lx+.8,3.4,lz-1.4,rot)
    [bt(f,x,y,z+lz*q_,lx+.8,ly+.8,2.6,rot) for q_ in(.33,.68)]
def malle(x,y,z,lx,ly,lz,rot=0,m=None):
    """valise ou malle plate : coins de métal, sangles, poignée"""
    m=m or b_('malle',(140,98,66),'lisse',200); boite(x,y,z,lx,ly,lz,m,rot,4); P,_,_=rep(x,y,rot); f=BOISF[1]; bt(f,x,y,z+lz*.60,lx+1.5,ly+1.5,2.2,rot); [bt(f,*P(a*lx,0),z-.2,6,ly+1.8,lz+1,rot) for a in(-.3,.3)]
    [bt(BOISF[2],*P(a*(lx/2-4),b*(ly/2-4)),z+c,10,10,7,rot) for a in(-1,1) for b in(-1,1) for c in(-.6,lz-6.2)]; [bt(f,*P(0,b*(ly/2+2)),z+lz*.62,20,3,6,rot) for b in(-1,1)]
def rouleau(x,y,z,rot,r=13,l=24,m=None):
    """rouleau de papier couché, ouverture vers rot"""
    m=m or b_('papier rose',(196,150,130),'lisse',200); _,u,v=rep(x,y,rot); u,v=Vector(u),Vector(v); c=Vector((x,y,z+r)); k=16; V=[tuple(c+u*e+(v*math.cos(2*math.pi*j/k)+Vector((0,0,math.sin(2*math.pi*j/k))))*q) for q,e in((r,-l/2),(r,l/2),(r*.36,l/2),(r*.36,-l/2)) for j in range(k)]; L.poly(m,V,[(g_*k+j,g_*k+(j+1)%k,((g_+1)%4)*k+(j+1)%k,((g_+1)%4)*k+j) for g_ in range(4) for j in range(k)])
def pile_caisses(x,y,z,lx,ly,h,rot=0,balles=False,seme=0):
    """empilement irrégulier qui remplit la place mesurée"""
    q=random.Random(int(abs(x*7+y*3))+seme); P,_,_=rep(x,y,rot); n=max(1,round(h/62)); f=balle if balles else caisse
    for e in range(n):
        t=1-.24*e; a,b=lx*t,ly*t; na,nb=max(1,round(a/78)),max(1,round(b/78))
        for i in range(na):
            for j in range(nb):
                if e and q.random()<.22: continue
                f(*P(((i+.5)/na-.5)*a+q.uniform(-4,4),((j+.5)/nb-.5)*b+q.uniform(-4,4)),z+e*h/n,a/na-3,b/nb-3,h/n,rot+q.uniform(-5,5)*(1 if e else .4))
@voile(.055)
def carton(x,y,z,lx,ly,lz,rot=0):
    m=b_('carton',(150,104,62),'carton'); bt(m,x,y,z,lx,ly,lz,rot); bt(BOISF[2],x,y,z+lz-.4,lx*.98,3,1,rot,L); bt(PAPIER,*rep(x,y,rot)[0](lx*.1,-ly/2-.3),z+lz*.45,lx*.3,1,lz*.25,rot,L)
def tonneau(x,y,z,r=24,h=66,couche=None,m=None):
    pr=[(r*.8,0),(r*.92,h*.18),(r,h*.42),(r,h*.58),(r*.92,h*.82),(r*.8,h),(r*.74,h),(r*.74,h-4)]; o=tour(x,y,z,pr,m or R.choice(BOIS),18); c=[tour(x,y,z,[(q+.4,a*h),(q+1.8,a*h+1),(q+1.8,a*h+5),(q+.4,a*h+6)],FER,18) for q,a in((r*.86,.06),(r*.965,.27),(r*.965,.66),(r*.86,.86))]
    if couche is not None:
        for p in [o]+c:
            me=p.data; Mx=Matrix.Translation(Vector((x,y,z+r))*K)@Matrix.Rotation(math.radians(couche),4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Translation(Vector((-x,-y,-z-h/2))*K); me.transform(Mx)
    return o
def planche(x,y,z,l,la=16,rot=0,incl=0): bt(R.choice(BOIS),x,y,z,l,la,5,rot,None,incl,1)
def palette(x,y,z,rot=0,l=88,p=70):
    P,_,_=rep(x,y,rot)
    for b in(-p/2+5,0,p/2-5): bt(BOISF[2],*P(0,b),z,l,8,9,rot)
    for i in range(6): bt(R.choice(BOIS),*P((i-2.5)*l/6,0),z+9,l/6-3,p,4,rot)
# ================================================================== la cour : murs de soutènement, escaliers, estrades
def estrade(sx,s):
    """avancée de bois en pointe entre deux escaliers ; s=1 : pointe vers le sud (nord de la cour)"""
    Q=[(-168,0),(0,-168),(168,0),(168,95),(-168,95)]; x0,y0=(sx,1146) if s>0 else (sx,-886); pt=[(x0+a,y0+b) if s>0 else (x0-a,y0-b) for a,b in Q]
    tronc(BOISF[0],lo-10,hi-6,pt,pt)
    for i in range(2): mur_bois(pt[i],pt[i+1],lo-4,hi-6,CAIS,116,False,30)
    for p in pt[:3]: bt(CAIS[1],*p,lo-6,20,20,hi-lo,45)
    e=elargi(pt,13); tronc(CAIS[0],hi-8,hi+2,elargi(pt,9),e,FINI); tronc(CAIS[2],hi+2,hi+7,e,e,FINI); return pt
estrade(255,1); estrade(-497,-1)
mur_bois((-324,980),(-416,1092),lo-6,hi); mur_bois((-416,1092),(-416,1186),lo-6,hi); mur_bois((-420,1184),(-186,1184),lo-6,hi); mur_bois((-186,1184),(-186,1262),lo-6,hi,cap=False); mur_bois((100,1262),(100,1140),lo-6,hi,cap=False); mur_bois((424,1140),(424,1262),lo-6,hi,cap=False)
escalier(-186,100,1052,1240,lo,hi); escalier(424,752,1052,1240,lo,hi)
mur_bois((752,1262),(752,522),lo-60,hi,CAIS,130); planches(752,792,524,1262,hi+10,BOIS,40,'y')
escalier(-338,-86,-766,-950,lo,hi,n=13,plein=True); escalier(-976,-660,-766,-950,lo,hi,n=13,plein=True); escalier(478,796,-766,-950,lo,hi,n=13,plein=True); mur_bois((474,-950),(474,-784),lo,hi,cap=False); mur_bois((800,-784),(800,-950),lo,hi,cap=False); mur_bois((800,-600),(800,-790),lo-60,hi,CAIS,130); mur_bois((856,-336),(800,-600),lo-60,hi,CAIS,130); mur_bois((752,524),(894,336),lo-60,hi,CAIS,130); mur_bois((-660,-950),(-660,-890),lo,hi,cap=False); mur_bois((-336,-890),(-336,-950),lo,hi,cap=False)
OUV=[(-1112,-330),(-1052,-560)]   # bouche noire du passage sous le quai
g[(GX>-1296)&(GX<-1050)&(GY>-524)&(GY<-318)&~masque([(-1066,-510),(-1121,-330),(-900,-330),(-900,-510)])]=lo   # le passage creusé sous le platelage
def ouverture(a,b,z0,h,pr=214):
    """passage boisé sous le quai : parois et fond de planches sombres, montants, linteau (J061, J074, J077)"""
    l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); o=(a[0],a[1],z0); B=lambda m,p,q:FINI.boite(m,o,u,(0,0,1),w,p,q)
    B(BOISF[1],(-8,0,-pr-8),(l+8,h+8,-pr)); B(BOISF[1],(-8,0,-pr),(0,h+8,0)); B(BOISF[1],(l,0,-pr),(l+8,h+8,0)); B(BOISF[0],(-8,h,-pr),(l+8,h+8,0)); [B(BOISF[2],(x_,0,-pr),(x_+12,h,-pr+7)) for x_ in range(20,int(l)-10,44)]; B(BOISF[0],(-14,0,-4),(4,h+16,20)); B(BOISF[0],(l-4,0,-4),(l+14,h+16,20)); B(BOIS[0],(-18,h,-4),(l+18,h+22,22)); B(BOIS[1],(l*.5-5,0,-20),(l*.5+5,h,-8))
W_=[(-1130,480),(-1130,-330),(-1050,-560),(-984,-784),(-984,-960)]
mur_bois((-1130,480),(-1130,112),lo-6,QUAI,CAIS); mur_bois((-1130,-112),(-1130,-300),lo-6,QUAI,CAIS); mur_bois((-1130,-300),(-1058,-536),lo-6,QUAI,CAIS,creux=(24,222)); ouverture((-1066,-510),(-1121,-330),lo,126); mur_bois((-1058,-536),(-984,-784),lo-6,QUAI,CAIS); mur_bois((-984,-784),(-968,-960),lo-6,QUAI,CAIS)
mur_bois((-1000,640),(-1130,480),lo-6,QUAI,CAIS)
planches(-1290,-1130,-1000,800,QUAI+4,BOIS,30,'x'); planches(-1130,-984,-960,-300,QUAI+4,BOIS,30,'x',sauf=lambda x,y:x>-1130+(-300-y)*.31-10 if y<-300 else True)
planches(-1130,-1000,480,800,QUAI+4,BOIS,30,'x',sauf=lambda x,y:x>-1146+(y-480)*.62)
L.poly(BOISF[1],[(a,b,QUAI+1) for a,b in((-1290,-1000),(-984,-1000),(-984,-784),(-1058,-536),(-1130,-300),(-1290,-300))],[(0,1,2,3,4,5)]); balustrade((-1066,-560),(-990,-800),QUAI+12); balustrade((-990,-800),(-976,-956),QUAI+12); balustrade((-420,1196),(-374,1196),hi+8,pas=46); balustrade((-238,1196),(-186,1196),hi+8,pas=52)
# muret de pierre à deux bornes, à gauche de l'escalier nord (J035, J037, J044)
bt(PIERREG,-306,1200,hi,108,22,92); bt(PIERREG,-306,1200,hi+90,112,30,9); borne(-356,1200,hi,h=132); borne(-256,1200,hi,h=132)
# plaques de quartier
def plaque_rue(t,x,y,z,l,h,rot,fond=None,enc=None,dos=6,taille=None):
    P,_,_=rep(x,y,rot); bt(fond or PANN,*P(0,dos/2),z-h/2,l,dos,h,rot); bt(FER,*P(0,dos/2+1),z-h/2-3,l+7,dos-1,h+6,rot); lettres(t,*P(0,-.8),z-1,taille or h*.6,enc or ECRIT,rot,.8,GRAVE if fond is None else GRAS)
GLY={'D':(.80,[(.14,0,.14,1,.15)],[(.0,0,.45),(0,1,.45)],(.14,.5,.56,.5)),'O':(.90,[],[],None),'W':(1.16,[(.16,1,.36,0,.16),(.36,0,.58,.86,.08),(.58,.86,.78,0,.16),(.78,0,.99,1,.08)],[(.02,1,.32),(.86,1,.28),(.46,1,.26)],None),'N':(.94,[(.16,0,.16,1,.08),(.16,1,.78,0,.17),(.78,0,.78,1,.08)],[(.02,0,.30),(.02,1,.2),(.64,1,.28)],None),'T':(.82,[(.41,0,.41,1,.16)],[(.27,0,.30),(.02,1,.78),(.02,.84,.05),(.75,.84,.05)],None)}
def capitales(t,x,y,z,l,h,m,rot=0):
    """petites capitales à empattements ; la première et le T de Town plus hauts ; l : longueur totale, z : pied"""
    H=[h*1.28 if i==0 else h for i in range(len(t))]; k=l/sum(GLY[c][0]*q for c,q in zip(t,H)); P,u,v=rep(x,y,rot); a=-l/2; X=lambda p,q:Vector((*P(p,0),z+q))
    for c,q in zip(t,H):
        w,F,E,arc=GLY[c]; e=k*q; n=Vector((-v[0],-v[1],0))
        for x0,y0,x1,y1,g_ in F: poutre(m,X(a+x0*e,y0*q),X(a+x1*e,y1*q),3,g_*e,None,n.cross((X(a+x1*e,y1*q)-X(a+x0*e,y0*q)).normalized()))
        for x0,y0,lg in E: bt(m,*P(a+(x0+lg/2)*e,0),z+y0*q-(0 if y0<.5 else q*.07),lg*e,3.4,q*.075,rot)
        cx_,rx,ry,t0,t1=(.42,.38,.5,0,2*math.pi) if c=='O' else (.20,.52,.5,-math.pi/2,math.pi/2) if c=='D' else (0,0,0,0,0)
        if rx:
            N_=20; Q=lambda t_,e_:X(a+(cx_+(rx+e_*abs(math.cos(t_))*.13-e_*.03)*math.cos(t_))*e,(.5+(ry-(0 if e_ else .07))*math.sin(t_))*q)
            for j in range(N_):
                A,B_2=t0+(t1-t0)*j/N_,t0+(t1-t0)*(j+1)/N_; ri=lambda t_:X(a+(cx_+(rx-.055-.11*abs(math.cos(t_)))*math.cos(t_))*e,(.5+(ry-.065)*math.sin(t_))*q); ro=lambda t_:X(a+(cx_+rx*math.cos(t_))*e,(.5+ry*math.sin(t_))*q); V=[p+n*s_ for s_ in(0,1.7) for p in(ro(A),ro(B_2),ri(B_2),ri(A))]; L.poly(m,[tuple(p) for p in V],[(4,5,6,7),(7,6,5,4),(0,1,5,4),(2,3,7,6)])
        a+=w*e
plaque_rue('UPTOWN',-262,1172,218,118,36,0); plaque_rue('',-6,-770,214,116,38,180,mat('plaque nuit',(30,34,40),.6,brosse=.2)); capitales('DOWNTOWN',-6,-766,204.5,94,14,ECRIT,180); [bt(ECRIT,-6,-763.4,214+q,106,1.2,1.2,180) for q in(-17,16)]; q=math.degrees(math.atan2(-224,66)); plaque_rue('YORK AVE',-1006,-676,222,130,36,q+180,JAUNE,PANN)
# ================================================================== le pont ferroviaire
X0,X1,Y0,Y1=-1230,452,-78,64
FONTEB=b_('caisson ocre',(178,156,114),'panneau',rug=.8,sale=.22); PILEP=b_('pile ocre',(157,134,98),'panneau',rug=.8,sale=.25)
def poutrelle(y,s):
    """poutre en I rivetée, face visible du côté s"""
    bt(FONTEB,(X0+X1)/2,y,336,X1-X0,6,70,lot=GROS); bt(FONTEB,(X0+X1)/2,y+s*6,402,X1-X0,34,6); bt(FONTEB,(X0+X1)/2,y+s*6,332,X1-X0,34,6); n=11
    for i in range(n+1):
        x=X0+6+i*(X1-X0-12)/n; bt(FONTEB,x,y+s*10,338,5,15,64); (i%2==0) and bt(FONTEB,x+76,y+s*4,338,90,2,64)
poutrelle(Y0,-1); poutrelle(Y1,1); bt(ACIERF,(X0+X1)/2,(Y0+Y1)/2,344,X1-X0,Y1-Y0-8,8,lot=GROS)
for i in range(16): bt(ACIERF,X0+50+i*110,(Y0+Y1)/2,334,10,Y1-Y0-8,30)
x=X0-40
while x<X1-14:
    r=R.random(); bt(R.choice(TRAV),x,-7+R.uniform(-13,13),406+R.uniform(-1,1.5),R.uniform(26,31),182+R.uniform(-18,18),11.5,R.uniform(-4,4),None,R.uniform(-1.5,1.5),1)
    for y in(-44,30): bt(RAIL,x,y,419,13,24,2.5); bt(FER,x+3,y-9,421,5,5,3); bt(FER,x-3,y+9,421,5,5,3)
    x+=34+R.uniform(-3,4)
for y in(-44,30): bt(RAIL,(X0-60+X1)/2,y,421,X1-X0+60,12,2.4); bt(RAIL,(X0-60+X1)/2,y,423,X1-X0+60,3.4,7); bt(RAIL,(X0-60+X1)/2,y,429.5,X1-X0+60,7,4)
def pile_acier(x,lx,ly,yc=-7):
    """pile en caisson lisse : goussets évasés en tête, cornières rivées, semelle (J027, J053, J077)"""
    ACIER=PILEP; z0,z1=lo-8,334; bt(PILEP,x,yc,z0,lx-22,ly-16,z1-z0,lot=GROS)
    for s_ in(-1,1):
        y=yc+s_*(ly/2-4)
        for e in(-1,1):
            xx_=x+e*(lx/2-6); bt(ACIER,xx_,y,z0,12,12,z1-z0); plaque(ACIER,[(x+e*(lx/2),y-2,z1),(x+e*(lx/2+44),y-2,z1),(x+e*(lx/2),y-2,z1-104)] if e>0 else [(x+e*(lx/2),y-2,z1-104),(x+e*(lx/2+44),y-2,z1),(x+e*(lx/2),y-2,z1)],5,(0,1,0)); poutre(ACIER,(x+e*(lx/2+46),y,z1-2),(x+e*(lx/2),y,z1-108),12,6)
        bt(ACIER,x,y+s_*2,z0,lx+14,10,16); bt(ACIER,x,y+s_*2,z1-9,lx+20,9,9); rivets(ACIER,(x-lx/2+6,y+s_*6,z0+20),(x-lx/2+6,y+s_*6,z1-10),14,2.4,(0,s_,0)); rivets(ACIER,(x+lx/2-6,y+s_*6,z0+20),(x+lx/2-6,y+s_*6,z1-10),14,2.4,(0,s_,0))
    for e in(-1,1): bt(ACIER,x+e*(lx/2-8),yc,z0,8,ly-10,z1-z0); bt(ACIER,x+e*(lx/2-2),yc,z0,6,10,z1-z0)
pile_acier(-505,116,150); pile_acier(20,128,150); pile_acier(-1040,150,150); bt(PILEP,-1160,-7,lo-8,130,216,QUAI-lo+8,lot=GROS)
for x in(-1010,-700,-330,0,300):   # nappe rasante sur chaque flanc du pont
    for s_ in(-1,1): spot(x,s_*330,470,x-20,s_*70,330,24,CHAUD,92,40)
# le pont s'appuie à l'est sur le socle de la grue : massif de pierre, bogie, cabine jaune, mât en treillis
def treillis(m,x,y,z0,z1,a,a1=None,pas=70,ep=6,lot=None):
    """mât carré en treillis, côté a en bas et a1 en haut"""
    a1=a1 or a; n=max(1,round((z1-z0)/pas)); f=lambda i:(a+(a1-a)*i/n)/2; Zz=lambda i:z0+(z1-z0)*i/n; C4=((-1,-1),(1,-1),(1,1),(-1,1))
    for c_ in C4: poutre(m,(x+c_[0]*f(0),y+c_[1]*f(0),z0),(x+c_[0]*f(n),y+c_[1]*f(n),z1),ep*1.4,ep*1.4,lot)
    for i in range(n):
        for k in range(4):
            p,q=C4[k],C4[(k+1)%4]; k1=(i+k)%2; A=(p,q) if k1 else (q,p); poutre(m,(x+A[0][0]*f(i),y+A[0][1]*f(i),Zz(i)),(x+A[1][0]*f(i+1),y+A[1][1]*f(i+1),Zz(i+1)),ep*.7,ep*.7,lot); poutre(m,(x+p[0]*f(i),y+p[1]*f(i),Zz(i)),(x+q[0]*f(i),y+q[1]*f(i),Zz(i)),ep*.7,ep*.7,lot)
MASSIF=b_('massif sombre',(98,76,60),'pierre',300,force=.4,nor=.3,sale=.6); CABJ2=_peint('cabine jaune 2',(150,110,58),'lisse',.85); CABJ=_peint('cabine jaune',(162,120,64),'lisse',.85)
def agrandi(f,x0,y0,z0,k=1.34,kz=1.26):
    """rejoue f en agrandissant tout ce qui dépasse z0, autour de (x0,y0)"""
    T=lambda p:(x0+(p[0]-x0)*k,y0+(p[1]-y0)*k,z0+(p[2]-z0)*kz) if p[2]>=z0-1 else tuple(p); o0,t0=_c.objet,_c.tube
    def ob(n,V,*a,**q): return o0(n,[T(v) for v in V],*a,**q)
    def tb(pts,*a,**q): return t0([T(p) for p in pts],*a,**q)
    global tube; _c.objet,_c.tube,tube,_voile[0]=ob,tb,tb,T
    try: f()
    finally: _c.objet,_c.tube,tube,_voile[0]=o0,t0,t0,None
def grue(x,y):
    bt(MASSIF,x+6,y,lo-90,118,134,330,lot=GROS); bt(MASSIF,x+6,y,lo-10,140,156,30,lot=GROS); bt(MASSIF,x+6,y,lo+200,134,150,16); bt(ACIERF,x,y,lo+216,150,160,48,lot=GROS); [bt(ACIER,x+a,y+s_*82,lo+216,9,8,52) for a in(-68,-23,23,68) for s_ in(-1,1)]; bt(ACIER,x,y,394,164,172,10); bt(BOIS[1],x,y,403,158,164,6)
    M=mat('machine',(40,36,36),.5,.4,brosse=.15,sale=.3); LAI=mat('laiton terni',(140,98,52),.45,.6,brosse=.2)
    for y_ in(-37,37): bt(RAIL,x,y+y_,409,164,8,14)
    for a in(-46,46):   # bogies : flancs bombés, roues, ressorts
        for s_ in(-1,1):
            q=[(x+a-40,426),(x+a-30,446),(x+a+30,446),(x+a+40,426),(x+a+22,420),(x+a+12,430),(x+a-12,430),(x+a-22,420)]; plaque(M,[(p,y+s_*52,h) for p,h in q],6*s_,(0,1,0)); [bt(M,x+a+d,y+s_*54,438,8,8,14) for d in(-8,0,8)]
            for d in(-24,24): tour(x+a+d,y+s_*37,423,[(15,-1),(15,1)],M,4); L.poly(FER,[(x+a+d+14*math.cos(t*.5236),y+s_*37+e,437+14*math.sin(t*.5236)) for e in(-5,5) for t in range(12)],[tuple(range(12)),tuple(range(23,11,-1))]+[(t,(t+1)%12,12+(t+1)%12,12+t) for t in range(12)])
    # châssis à deux gradins, tampons
    bt(ACIERF,x,y,450,176,150,24,lot=GROS); bt(ACIER,x,y,474,186,164,12); bt(ACIERF,x,y,486,160,140,14,lot=GROS); bt(ACIER,x,y,500,170,154,8); [bt(M,x+s_*92,y+d,456,12,16,16) for s_ in(-1,1) for d in(-50,50)]; rivets(ACIER,(x-82,y-76,462),(x+82,y-76,462),14,2.4,(0,-1,0)); rivets(ACIER,(x+82,y+76,462),(x-82,y+76,462),14,2.4,(0,1,0)); rivets(ACIER,(x-89,y+70,462),(x-89,y-70,462),12,2.4,(-1,0,0))
    z=508; h=206
    for s_ in(-1,1):   # flancs de planches jaunes, fenêtre haute à deux vantaux
        for i in range(9): bt(CABJ if i%3 else CABJ2,x-62+i*15.6,y+s_*70,z,14.6,7,h+R.uniform(-1,1))
        bt(BOISF[1],x-10,y+s_*74.5,z+74,46,3,98); bt(VERRE,x-10,y+s_*76.4,z+80,34,1.5,86); [bt(BOIS[1],x-10+d,y+s_*77,z+78,4,2.4,90) for d in(-18,0,18)]; [bt(BOIS[1],x-10,y+s_*77,z+q,42,2.4,5) for q in(76,120,164)]
        for q in(4,196): bt(BOIS[0],x,y+s_*75,z+q,144,6,9)
    [bt(BOIS[0],x+a*68,y+b*70,z,11,11,h) for a in(-1,1) for b in(-1,1)]; [bt(BOIS[i%4],x+68,y-62+i*15.6,z,7,14.6,h) for i in range(9)]
    bt(NOIR,x+20,y,z,6,132,h)   # chambre des machines, ouverte vers l'ouest : chaudière, treuils, engrenages, colonnes
    tour(x-12,y+34,z,[(26,0),(26,120),(20,132),(9,140),(9,h)],M,18); [tour(x-12,y+34,z+q,[(27,0),(27,4)],LAI,18) for q in(16,60,104)]
    for d in(-46,-18): bt(M,x-34,y+d,z,16,12,h); bt(ACIERF,x-44,y+d,z,5,20,h-10)
    for d,zz,rr in((-32,70,32),(-32,140,20)): V=[(x-46+e,y+d+rr*(1 if t%2 else .88)*math.cos(t*math.pi/16),z+zz+rr*(1 if t%2 else .88)*math.sin(t*math.pi/16)) for e in(0,7) for t in range(32)]; FINI.poly(LAI if rr<25 else M,V,[tuple(range(31,-1,-1)),tuple(range(32,64))]+[(t,(t+1)%32,32+(t+1)%32,32+t) for t in range(32)])
    poutre(M,(x-30,y-60,z+30),(x-30,y+4,z+30),26,26); bt(M,x-58,y,z,14,136,26); bt(LAI,x-66,y,z+44,3,136,4); [bt(M,x-66,y+d,z+24,3,3,22) for d in(-60,-20,20,60)]
    # toit à croupe débordant, cheminée
    TC=b_('toit cabine',(70,66,66),'worn_corrugated_iron',120,force=.45); e=[(x-94,y-96),(x+94,y-96),(x+94,y+96),(x-94,y+96)]; tronc(BOISF[0],z+h-2,z+h+9,e,e,FINI); tronc(BOISF[0],z+h-14,z+h-2,elargi(e,-10),elargi(e,-10),FINI); tronc(TC,z+h+9,z+h+44,elargi(e,3),elargi(e,-34),FINI); tronc(TC,z+h+44,z+h+58,elargi(e,-34),elargi(e,-72),FINI)
    tour(x+30,y-34,z+h+40,[(14,0),(14,8),(11,10),(11,196),(15,200),(15,209),(9,211)],M,14)
    lampe(x-72,y-10,z+210,8,CHAUD,10); spot(x-90,y+290,z+330,x-10,y+90,z+110,38,CHAUD,64,14); spot(x-60,y-300,z+330,x-10,y-90,z+110,24,CHAUD,64,14)
    treillis(M,x-112,y+18,430,760,46,44,46,7); treillis(M,x-112,y+18,760,1700,44,38,60,7,lot=CIEL); [CACHE.append(tube([(x-138,y+18+d,470),(x-136,y+18+d,1690)],1.6,NOIR)) for d in(-14,0,14)]; bt(ACIERF,x-112,y+18,408,64,70,24)
    for i in range(18): p,q=i/18,(i+1)/18; a,b=(x-112-120*p,y+18+660*p,1120+420*p),(x-112-120*q,y+18+660*q,1120+420*q); [poutre(FER,(a[0]+d,a[1],a[2]+h),(b[0]+d,b[1],b[2]+h),6,6,CIEL) for d,h in((-16,0),(16,0),(0,30))]; poutre(FER,(a[0]-16,a[1],a[2]),(b[0],b[1],b[2]+30),4,4,CIEL); poutre(FER,(a[0]+16,a[1],a[2]),(b[0],b[1],b[2]+30),4,4,CIEL)
    HO=lambda o:CACHE.append(o)
    HO(tube([(x-112,y+18,1690),(x-230,y+670,1545)],2.5,NOIR)); HO(tube([(x-230,y+670,1540),(x-230,y+670,1110)],2,NOIR)); HO(tour(x-230,y+670,1068,[(4,0),(14,6),(16,24),(9,42)],FER,12))
agrandi(lambda:grue(508,-7),508,-7,410)
# ================================================================== la pile du pont suspendu : massif de pierre en fruit, pylône d'acier, tablier
PIERREM=b_('pierre du massif',(140,102,75),'massif',sale=.45); PIERREC=b_('moulure du massif',(160,114,80),'panneau',sale=.45); NICHE=_peint('fond de niche',(34,24,18),'lisse',.95); MASSIF=NICHE; PIL=[(-804,492),(-324,976),(-684,1324),(-1156,836)]; ZC=512
def pan(m,B0,B1,z0,z1,i,porte=None,cintre=False,fl=None,niche=False):
    """face i du massif, en fruit ; porte=(début, fin, z bas, z haut) : ouverture rectangulaire sous un arc aveugle"""
    p,q,r,s=[Vector((*v,z)) for v,z in((B0[i],z0),(B0[(i+1)%4],z0),(B1[(i+1)%4],z1),(B1[i],z1))]; f=lambda a,z:(lambda t:(p+(q-p)*a)*(1-t)+(s+(r-s)*a)*t)((z-z0)/(z1-z0)); quad=lambda a,b,c,d:GROS.poly(m,[tuple(f(a,c)),tuple(f(b,c)),tuple(f(b,d)),tuple(f(a,d))],[(0,1,2,3)])
    if not porte: quad(0,1,z0,z1); return f
    a,b,c,d=porte; quad(0,a,z0,z1); quad(b,1,z0,z1); quad(a,b,d,z1); 
    if c>z0: quad(a,b,z0,c)
    n=(q-p).cross(s-p).normalized(); L_=(q-p).length; h=(b-a)*L_; PR=92 if niche else 60; PIERRE2=PIERREC
    for e,g_ in((a,1),(b,-1)): GROS.poly(m,[tuple(f(e,c)),tuple(f(e,d)),tuple(f(e,d)-n*PR),tuple(f(e,c)-n*PR)],[(0,1,2,3)])
    GROS.poly(m,[tuple(f(a,d)),tuple(f(b,d)),tuple(f(b,d)-n*PR),tuple(f(a,d)-n*PR)],[(0,1,2,3)])
    # jambages, linteau, archivolte
    u=(q-p).normalized(); up=(f(.5,z1)-f(.5,z0)).normalized(); o=f((a+b)/2,c); B=lambda mm,x0,x1,y0,y1,e,lot=FINI:lot.boite(mm,o,u,up,n,(x0,y0,-3),(x1,y1,e)); H=d-c; k=11; R1,R2,ry=h/2+4,h/2+24,.62; P=[(math.cos(math.pi*j/k),math.sin(math.pi*j/k)*ry) for j in range(k+1)]; fl=fl or h/2; hj=H-fl if cintre else H; niche or (B(PIERRE2,-h/2-18,-h/2,0,hj,8),B(PIERRE2,h/2,h/2+18,0,hj,8))
    if not cintre: B(PIERRE2,-h/2-28,h/2+28,H,H+13,12)
    for j in range(0 if cintre else k):
        V=[o+u*(P[jj][0]*rr)+up*(H+13+P[jj][1]*rr)+n*e for e in(-2,10) for jj,rr in((j,R1),(j+1,R1),(j+1,R2),(j,R2))]; FINI.poly(PIERRE2,[tuple(v) for v in V],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    if cintre:   # remplissage au-dessus de l'arc (plein cintre ou anse de panier de flèche fl), voûte, archivolte
        E=lambda t,rr,e,base=H-fl:o+u*(math.cos(t)*(h/2+rr))+up*(base+math.sin(t)*(fl+rr))+n*e
        for j in range(k):
            t0,t1=math.pi*j/k,math.pi*(j+1)/k; V=[o+u*(math.cos(t)*h/2)+up*(H if hb else H-fl+math.sin(t)*fl) for t,hb in((t0,1),(t1,1),(t1,0),(t0,0))]; GROS.poly(m,[tuple(v) for v in V],[(0,1,2,3)]); GROS.poly(m,[tuple(E(t0,0,0)),tuple(E(t0,0,-PR)),tuple(E(t1,0,-PR)),tuple(E(t1,0,0))],[(0,1,2,3)])
            for r0,r1,e in(() if niche else ((0,16,7),)):
                V=[E(t,rr,ee) for ee in(-2,e) for t,rr in((t0,r0),(t1,r0),(t1,r1),(t0,r1))]; FINI.poly(PIERRE2,[tuple(v) for v in V],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        if niche:   # encadrement lisse d'un seul tenant, sourcil fin, fond noir et deux planches en travers (J055, J063, J072)
            N_=14; arc=lambda rr,e:[E(math.pi*j/N_,rr,e) for j in range(N_+1)]; Z0=lambda x_,e:o+u*x_+n*e
            for r0,r1,e in((0,27,9),(27,34,15)):
                C_=lambda e_:[Z0(h/2+r1,e_)]+arc(r1,e_)+[Z0(-h/2-r1,e_),Z0(-h/2-r0,e_)]+arc(r0,e_)[::-1]+[Z0(h/2+r0,e_)]; V=[tuple(v) for v in C_(-3)+C_(e)]; k_=len(V)//2; FINI.poly(PIERREC,V,[tuple(range(k_,2*k_))]+[(j,(j+1)%k_,k_+(j+1)%k_,k_+j) for j in range(k_)])
            B(NICHE,-h/2-2,h/2+2,0,H+2,-PR+6); [B(NICHE,-h/2+3+j*22,-h/2+23+j*22,0,H*.60+(j%3)*9,-PR+12+(j%2)*3) for j in range(int(h/22))]
            for y0,y1,g_ in((.30,.42,-5),(.64,.58,6)): poutre(BOISF[1],o-u*(h/2+2)+up*H*y0-n*(PR*.55),o+u*(h/2+2)+up*H*y1-n*(PR*.55-g_),7,22,None,n)
        return f
    B(PIERRE2,-11,11,H+13+R1*ry-4,H+13+R2*ry+10,16); return f
B1=elargi(PIL,-26); lon=lambda i:math.dist(PIL[i],PIL[(i+1)%4])
pan(PIERREM,PIL,B1,lo-6,434,0,(.525-92/lon(0),.525+92/lon(0),lo-6,lo+188),True,38,niche=True); pan(PIERREM,PIL,B1,lo-6,434,1); pan(PIERREM,PIL,B1,lo-6,434,2,(.5-56/lon(2),.5+56/lon(2),hi-4,402),True); pan(PIERREM,PIL,B1,lo-6,434,3,(.38,.55,QUAI-2,QUAI+116),True)
tronc(PIERREC,424,436,elargi(B1,8),elargi(B1,8),FINI); tronc(PIERREM,440,478,elargi(B1,2),elargi(B1,3)); tronc(PIERREC,478,494,elargi(B1,8),elargi(B1,30),FINI); tronc(PIERREC,494,ZC,elargi(B1,36),elargi(B1,38),FINI)
bi=elargi(B1,-4); tronc(PIERREC,ZC,556,elargi(B1,18),elargi(B1,-52)); tronc(PIERREC,556,574,elargi(B1,-50),elargi(B1,-54),FINI)
PLAF=[(-900,640),(-480,1000),(-684,1190),(-1040,850)]; tronc(BOISF[0],420,428,PLAF,PLAF)
for e,tr in J['bats']:
    if dedans(-1000,850,e) or dedans(-560,1000,e): prisme([(a+(-740-a)*.06,b+(908-b)*.06) for a,b in e],[],lo-20,420,PIERREM,PIERREM)
AX=Vector((*(Vector(PIL[0])-Vector(PIL[3])).normalized(),0)); LAT=Vector((-AX.y,AX.x,0)); CP=Vector((-742,907,0)); ZT=1700
TOURP=b_('pierre de la tour',(204,158,106),'lisse',500); LONG=b_('longeron clair',(168,150,130),'lisse',300); PLANT=[b_(f'planche du tablier{i}',c,'bois',230) for i,c in enumerate(((132,106,84),(112,90,74),(150,116,82)))]; CABLE=b_('cable orange',(150,98,50),'metal',300)
def pylone():
    """tour d'acier sur tout le massif : larges tôles d'angle évasées au pied, treillis en X en retrait sur fond sombre, consoles, tablier, deux fûts pleins (J020, J031, J086, J118, J126)"""
    rp=math.degrees(math.atan2(AX.y,AX.x)); zs=(574,596,612,640,690,760,900,1150,1400,ZT); rt=(46,48,62,76,88,97,104,112,118,122); Q=[elargi(B1,-e) for e in rt]; C=lambda i,k:Vector((*Q[k][i%4],zs[k])); WB=62
    n4=lambda V,lot=GROS,m=PYLONE:lot.poly(m,[tuple(v) for v in V],[(0,1,2,3)])
    def F(i,z): k=max(j for j in range(len(zs)-1) if zs[j]<=z+.01); t=(z-zs[k])/(zs[k+1]-zs[k]); return C(i,k)*(1-t)+C(i,k+1)*t
    for i in range(4):
        u=(C(i+1,5)-C(i,5)).normalized(); n=u.cross(Vector((0,0,1))); lot=CIEL
        for k in range(len(zs)-1):
            p0,q0,p1,q1=C(i,k),C(i+1,k),C(i,k+1),C(i+1,k+1); lk=GROS if zs[k+1]<520 else CIEL
            if zs[k+1]<=690: n4((p0,q0,q1,p1),lk); continue
            n4((p0,p0+u*WB,p1+u*WB,p1),lk); n4((q0-u*WB,q0,q1,q1-u*WB),lk); r_=n*-44
            n4((p0+u*WB,p0+u*WB+r_,p1+u*WB+r_,p1+u*WB),lk); n4((q0-u*WB+r_,q0-u*WB,q1-u*WB,q1-u*WB+r_),lk); (k%3==0) and n4((p0+u*WB+r_,p0+u*(WB+8)+r_,p1+u*(WB+8)+r_,p1+u*WB+r_),lk,ACIERF)
            for e in(7,WB-7): poutre(PYLONE,p0+u*e+n*2,p1+u*e+n*2,14,9,lk,n); poutre(PYLONE,q0-u*e+n*2,q1-u*e+n*2,14,9,lk,n)
        [n4((C(i,4)+u*WB,C(i+1,4)-u*WB,C(i+1,4)-u*WB-n*44,C(i,4)+u*WB-n*44),lot)]; poutre(PYLONE,F(i,684)+u*60+n*3,F(i+1,684)-u*60+n*3,14,9,lot,n)
        NZ=(700,1040,1375,ZT-60)
        for k in range(3):   # une grande croix rivée par panneau
            z0,z1=NZ[k],NZ[k+1]; a0,b0,a1,b1_=[F(j,z)+u*s_*(WB+4)-n*20 for j,z,s_ in((i,z0,1),(i+1,z0,-1),(i,z1,1),(i+1,z1,-1))]
            for p,q,e in((a0,b1_,5),(b0,a1,-5)): poutre(PYLONE,p+n*e,q+n*e,34,12,lot,n); poutre(ACIERF,p+n*(e+7),q+n*(e+7),12,2,lot,n)
            c=(a0+a1+b0+b1_)/4; plaque(PYLONE,[c+n*12+u*a+Vector((0,0,b)) for a,b in((-34,-34),(34,-34),(34,34),(-34,34))],5,n,lot); poutre(PYLONE,F(i,z1)+u*WB-n*10,F(i+1,z1)-u*WB-n*10,34,26,lot,n)
            if not k: [rivets(PYLONE,p+(q-p)*t0+n*14,p+(q-p)*(t0+.10)+n*14,3,4,n) for p,q in((a0,b1_),(b0,a1)) for t0 in(.06,.36,.54,.84)]
        n4((F(i,ZT-60),F(i+1,ZT-60),F(i+1,ZT),F(i,ZT)),lot)
        for s_,p in((1,F(i,ZT-4)),(-1,F(i+1,ZT-4))):   # consoles courbes portant le tablier
            if abs(n.dot(AX))>.7: V=[p+u*s_*36]+[p+u*s_*36+n*(150*(1-math.sin(t)))+Vector((0,0,-190*(1-math.cos(t)))) for t in [g_*math.pi/12 for g_ in range(7)]]; plaque(PYLONE,V if s_>0 else V[::-1],26,u*s_,lot)
    top=[F(i,ZT) for i in range(4)]; tronc(PYLONE,ZT-26,ZT+2,elargi([tuple(v)[:2] for v in top],22),elargi([tuple(v)[:2] for v in top],26),CIEL)
    # tour de pierre claire posée sur la charpente : deux piles, ogive, corniche (vue de dessus du jeu, J086, J126)
    ZH,YB,YO,ZN,ZA=2640,196,112,2190,2420; o_=CP; pt=lambda a,b,z:tuple(CP+AX*a+LAT*b+Vector((0,0,z))); A=100
    def bloc(m,a0,a1,b0,b1,z0,z1,e0=0,e1=0): k=lambda e,z:[pt(a0-e,b0-e,z),pt(a1+e,b0-e,z),pt(a1+e,b1+e,z),pt(a0-e,b1+e,z)]; CIEL.poly(m,k(e0,z0)+k(e1,z1),[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    ogive=[(YO*math.cos(t)**1.0,ZN+(ZA-ZN)*math.sin(t)**.86) for t in [i*math.pi/20 for i in range(11)]]
    for s_ in(-1,1):
        b0,b1=sorted((s_*YO,s_*YB)); bloc(TOURP,-A,A,b0,b1,ZT,ZN); bloc(TOURP,-A,A,b0,b1,ZT,ZT+90,30,2)
        for (p0,z0),(p1,z1) in zip(ogive,ogive[1:]):
            V=[pt(a_,s_*b_,z) for a_ in(-A,A) for b_,z in((p0,z0),(YB,z0),(YB,z1),(p1,z1))]; CIEL.poly(TOURP,V,[(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2)])
            for f_ in(-1,1): poutre(TOURP,pt(f_*(A+4),s_*(p0+9),z0),pt(f_*(A+4),s_*(p1+9),z1+3),18,20,CIEL,tuple(AX))
        for f_ in(-1,1): bloc(TOURP,*sorted((f_*A,f_*(A+14))),*sorted((s_*(YB-34),s_*YB)),ZT+80,ZH-90); bloc(TOURP,*sorted((f_*A,f_*(A+9))),*sorted((s_*YO,s_*(YO+18))),ZT+60,ZN)
    bloc(TOURP,-A,A,-YB,YB,ZA,ZH-60); bloc(TOURP,-A,A,-YB,YB,ZH-100,ZH-60,14,26); bloc(TOURP,-A,A,-YB,YB,ZH-60,ZH,34,40); bloc(TOIT,-A,A,-YB,YB,ZH,ZH+8,30,30)
    ORANGE=(1,.50,.17)
    for f_ in(1,-1): spot(*pt(f_*420,0,ZT-20),*pt(f_*A,0,ZH-400),1500,ORANGE,84,30)
    for f_ in(1,-1): spot(*pt(0,f_*540,ZT-120),*pt(0,f_*YB,ZH-420),1700,ORANGE,78,30)
    P0,P1=-640,650; r=math.degrees(math.atan2(AX.y,AX.x)); T=lambda a,b,z:CP+AX*a+LAT*b+Vector((0,0,z)); q_=random.Random(9); cable=lambda a:ZT+150+(ZH-190-ZT-150)*(1-min(1,max(0,abs(a)-A)/900))**2
    for b,a0,a1 in((-164,-1180,900),(-60,-690,760),(60,-660,840),(164,-720,1010)): poutre(LONG,T(a0,b,ZT+6),T(a1,b,ZT+6),20,54,CIEL); poutre(LONG,T(a0,b,ZT-18),T(a1,b,ZT-18),34,8,CIEL); poutre(LONG,T(a0,b,ZT+32),T(a1,b,ZT+32),34,8,CIEL)
    a=P0
    while a<P1:   # planches d'un seul tenant, larges ou étroites, quelques vides
        l_=q_.choice((34,40,46,62,96)); bord=max(0,(a-P1+330)/330,(P0+260-a)/260)
        if abs(a)<A+40 or q_.random()>.16+.24*bord: q=T(a+l_/2,q_.uniform(-6,6)-(20 if q_.random()<.3*bord else 0),ZT+36); bt(q_.choice(PLANT),q.x,q.y,q.z,l_-3,q_.uniform(338,362),10,r+(q_.uniform(-3,3) if bord>.2 else q_.uniform(-.6,.6)),CIEL)
        a+=l_+q_.choice((3,3,8,16 if bord>.2 else 3))
    for b in(-182,182):   # câbles et suspentes peints
        for d in(-1,1): CACHE.append(tube([T(d*(A+x_),b,cable(d*(A+x_))) for x_ in [i*(1080 if d<0 else 880)/16 for i in range(17)]],7,CABLE))
        for i in range(-15,13):
            a=i*68
            if abs(a)>A+30: poutre(CABLE,T(a,b,ZT+20),T(a,b,cable(a)),5.5,5.5,CIEL)
pylone()
# ================================================================== lumières
BRAS=mat('fonte',(40,36,36),.5,.4,brosse=.1,sale=.2); NL=[0]
def cone(x,y,z,p=26,angle=112,r=15,m=None):
    """abat-jour de tôle tourné vers le bas, ampoule et cône de lumière"""
    tour(x,y,z,[(r,0),(r*.96,3),(r*.45,r*.7),(r*.22,r*.95),(r*.2,r*1.3),(0.1,r*1.35)],m or BRAS,14); tour(x,y,z-3,[(.1,0),(r*.4,2),(r*.5,5),(r*.3,9)],AMPOULE,10); NL[0]+=1
    if p: spot(x,y,z-5,x,y,z-200,p,CHAUD,angle,9)
def applique(x,y,z,rot,p=26,l=30,**k):
    """lampe sur bras contre un mur ; rot = direction vers laquelle elle s'avance"""
    P,_,_=rep(x,y,rot); bt(BRAS,*P(1.5,0),z+14,3,12,16,rot); tube([(*P(0,0),z+24),(*P(l*.4,0),z+34),(*P(l*.85,0),z+32),(*P(l,0),z+20)],1.7,BRAS); cone(*P(l,0),z,p,**k)
def suspendue(x,y,z,h,p=26,**k): tube([(x,y,z+18),(x,y,z+h)],1,NOIR); cone(x,y,z,p,**k)
def lampadaire(x,y,z,rot=0,h=230,p=60,l=46):
    tour(x,y,z,[(13,0),(13,8),(9,14),(7,34),(4.4,44),(3.6,h-20),(5,h-16),(3,h)],BRAS,12); P,_,_=rep(x,y,rot); tube([(x,y,z+h-6),(*P(l*.35,0),z+h+20),(*P(l*.8,0),z+h+18),(*P(l,0),z+h)],2.2,BRAS); cone(*P(l,0),z+h-22,p,124,19)
# ================================================================== immeubles
class dans_ciel:
    """tout ce qui est construit ici disparaît de la vue de haut (étages posés sur un passage)"""
    def __enter__(s): global L; s.l=_c.L; _c.L=L=CIEL; s.o=set(bpy.data.objects)
    def __exit__(s,*a): global L; _c.L=L=s.l; CACHE.extend(o for o in bpy.data.objects if o not in s.o)
FONCE=mat('menuiserie',(62,46,38),.6,brosse=.15); CORN=b_('corniche',(150,110,78),'lisse',260,force=.45,sale=.5)
S=lambda mur,**k:{**dict(mur=mur,toit=TOIT,pierre=CORN,verre=VERRE,lumiere=LUM,menuiserie=FONCE,allume=.07,denticules=False,soubassement=22),**k}
B_=[e for e,_ in J['bats']]; M_=[e for e,_ in J['murs']]
rect=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def bandeaux(poly,zs,m=None,s=8,h=12):
    """bandeaux filants autour d'un bâtiment"""
    m=m or CORN; b=poly if aire(poly)>0 else poly[::-1]
    for i in range(len(b)):
        p,q=b[i],b[(i+1)%len(b)]; l=math.dist(p,q)
        if l<40: continue
        r=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); w=((q[1]-p[1])/l,-(q[0]-p[0])/l)
        for z in zs: bt(m,(p[0]+q[0])/2+w[0]*s/2,(p[1]+q[1])/2+w[1]*s/2,z,l+s*2,s,h,r,L)
def ceinture(poly,z,h,d,m=None,lot=None):
    """corniche continue d'un seul tenant, sans recouvrement aux angles"""
    b=poly if aire(poly)>0 else poly[::-1]; c=elargi(b,d); tronc(m or CORN,z,z+h,c,c,lot or CIEL)
def etages(ext,z0,zt,s):
    """niveaux supérieurs seuls : murs, toit et fenêtres au-dessus de z0"""
    s={**STYLE,**s}; ext=ext if aire(ext)>0 else ext[::-1]; prisme(ext,[],z0,zt,s['mur'],s['toit'],para=26,mrebord=s['pierre'])
    for i in range(len(ext)):
        if math.dist(ext[i],ext[(i+1)%len(ext)])>60: arete(ext[i],ext[(i+1)%len(ext)],z0,zt,s)
    coins(ext,zt,s)
def coins(ext,zt,s):
    """dés d'angle : couvrent le croisement des corniches, qui rendait noir"""
    c,h=s['corniche'],s['hcorn']; n=len(ext)
    if c:
        for i in range(n):
            a,p,q=ext[i-1],ext[i],ext[(i+1)%n]
            if max(math.dist(a,p),math.dist(p,q))<=60: continue
            c=s['corniche']*(1 if abs((p[0]-a[0])*(q[0]-p[0])+(p[1]-a[1])*(q[1]-p[1]))<.15*math.dist(a,p)*math.dist(p,q) else .55); t=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); L.boite(s['pierre'],(p[0],p[1],zt-h*.45-1),*rep(0,0,t)[1:],(0,0,1),(-c-1.2-i*.3,-c-1.2-i*.3,-i*.3),(c+1.2,c+1.2,h*.45+8.5+i*.8)); L.boite(s['pierre'],(p[0],p[1],zt-h-1),*rep(0,0,t)[1:],(0,0,1),(-c*.62-1.2,-c*.62-1.2,0),(c*.62+1.2,c*.62+1.2,h*.55-i*.3))
_immeuble=immeuble
def immeuble(ext,trous,z0,zt,s,**k): _immeuble(ext,trous,z0,zt,s,**k); coins(ext,zt,{**STYLE,**s})
# -- York Radio, à l'est de la cour : bas plein éclairé d'en haut, corniche, travées de deux fenêtres
RAD=B_[9]; immeuble(RAD,[],lo,960,S(MUR,rez=900,rezchaussee='',etage=2000,soubassement=0))
RAD=RAD if aire(RAD)>0 else RAD[::-1]
def baies_triples(a,b,z0,zt,ne,pas=150,lot=None):
    """façade de bureaux : piles de pierre, fenêtres à trois vantaux et imposte, allèges en creux"""
    lot=lot or CIEL; l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); o=(a[0],a[1],z0); B=lambda m,p,q:lot.boite(m,o,u,(0,0,1),w,p,q); n=max(1,round((l-40)/pas)); d=(l-40)/n; e=(zt-z0)/ne
    for i in range(n+1): B(MUR,(20+i*d-19,0,0),(20+i*d+19,zt-z0,13)); B(PIERRE2,(20+i*d-23,zt-z0-26,0),(20+i*d+23,zt-z0,18))
    for k in range(ne):
        y=k*e; B(MUR,(0,y,0),(l,y+e*.20,7)); B(PIERRE2,(0,y+e*.20,0),(l,y+e*.20+8,15))
        for i in range(n):
            x0,x1=20+i*d+19,20+(i+1)*d-19; y0,y1=y+e*.20+8,y+e; q=(x1-x0)/3
            for j in range(3): B(LUM if R.random()<.04 else VERRE,(x0+j*q,y0,-1),(x0+(j+1)*q,y1,1.5)); B(FONCE,(x0+j*q,(y0+y1)/2-2,0),(x0+(j+1)*q,(y0+y1)/2+2,3))
            for j in(0,3): B(FONCE,(x0+j*q-3,y0,0),(x0+j*q+3,y1,5))
            B(MUR,(x0,y1-9,0),(x1,y1,6))
with dans_ciel():
    prisme(RAD,[],960,1760,MUR,TOIT,para=30,mrebord=CORN); [ceinture(RAD,z,h,d,m) for z,h,d,m in((1660,22,20,PIERRE2),(1688,24,34,PIERRE),(1716,26,50,PIERRE2),(1746,16,40,PIERRE2))]
    for i in range(len(RAD)):
        p,q=RAD[i],RAD[(i+1)%len(RAD)]
        if math.dist(p,q)>200 and not(abs(p[0]-790)<4 and abs(q[0]-790)<4): baies_triples(p,q,484,1660,7)
    for y in(700,1010): bt(PIERRE,786,y,960,8,26,700,0,GROS)   # chaînes plates du pignon
    ceinture(RAD,458,22,28,PIERRE2); ceinture(RAD,440,18,15,PIERRE2); ceinture(RAD,258,46,12,PIERRE)
# porte sombre et affiche encadrée au bout nord-ouest (J005, J035, J037, J045)
bt(NOIR,789,1350,hi,6,66,122); bt(PIERRE2,786,1350,hi+122,14,88,12); [bt(PIERRE2,787,1350+s*39,hi,10,12,122) for s in(-1,1)]; bt(FONCE,787,1215,hi+22,7,66,104); bt(b_('affiche rouge',(130,62,44),'lisse',200,force=.6,sale=.4),783,1215,hi+30,3,54,88); bt(CLAIR,781.6,1213,hi+48,1.5,20,50)
# -- immeubles de brique du sud, du nord et de l'est
BRIQUEO=b_('brique orangée',(150,92,60),'brique',270,force=.36,sale=.5); PAND=b_('panneau peint',(162,102,68),'lisse',420)
def immeuble_docks(e,zb,zc,zt):
    """rez-de-chaussée de brique à pilastres coiffés de pierre, étage de planches contreventé d'acier, brique au-dessus"""
    e=e if aire(e)>0 else e[::-1]; prisme(e,[],lo-60,zb,BRIQUEO,TOIT); f=elargi(e,9); prisme(f,[],zb,zc,PAND,TOIT); prisme(f,[],zc,zt,PAND,TOIT); tronc(BOISF[0],zc-14,zc+4,elargi(e,64),elargi(e,64),CIEL); tronc(BOISF[0],zt-10,zt+14,elargi(e,48),elargi(e,54),CIEL)
    for i in range(len(e)):
        p,q=e[i],e[(i+1)%len(e)]; l=math.dist(p,q)
        if l<100: continue
        ro=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); P,_,_=rep(*p,ro); n=max(1,round(l/290)); d=l/n; mi=lambda m,a,b,z,lx,ly,lz:bt(m,*P(a,b),z,lx,ly,lz,ro)
        for k in range(n+1):
            a=min(l-21,max(21,k*d)); mi(BRIQUEO,a,-8,hi,42,18,zb-hi-26); mi(CLAIR,a,-9,hi,50,24,20); mi(CLAIR,a,-10,zb-66,52,26,10); mi(CLAIR,a,-12,zb-56,58,32,12); mi(ACIERF,a,-16,zb,22,16,zt-zb)
        for z,h in((zb-26,34),(zc-26,34),((zc+zt)/2,26),(zt-40,30)): mi(ACIERF,l/2,-14,z,l+30,16,h)
        for z in(zc+26,zc+48): mi(FER,l/2,-58,z,l+110,3,3)
        for k in range(int(l/40)): mi(FER,k*40+20,-58,zc,3,3,50)
        for k in range(n):
            a,b=(k*d+16,(k+1)*d-16)[::1 if k%2 else -1]; poutre(ACIERF,(*P(a,-19),zb+10),(*P(b,-19),zc-20),7,24); poutre(ACIERF,(*P(b,-19),zc+20),(*P(a,-19),(zc+zt)/2),7,22); (k%2==0) and [mi(FONCE if j else VERRE,(k+.5)*d+(j-3)*(d-70)/6 if j else (k+.5)*d,-6-(2 if j else 0),(zc+zt)/2+40,5 if j else d-60,5,(zt-zc)/2-110) for j in range(6)]
            if k%2: mi(VERRE,(k+.5)*d,-1,hi+60,d-70,4,zb-hi-150); [mi(FONCE,(k+.5)*d+(j-2)*(d-70)/4,-3,hi+60,4,6,zb-hi-150) for j in range(5)]; [mi(FONCE,(k+.5)*d,-3,hi+60+j*(zb-hi-150)/3,d-66,6,4) for j in range(4)]; mi(CLAIR,(k+.5)*d,-5,hi+48,d-56,14,11)
immeuble_docks(B_[3],500,790,1420)
immeuble(B_[2],[],hi,1480,S(BRIQUE,etage=158,rez=200,fen=(52,96),travee=112,rezchaussee='vitrines',croisillon=(2,3),pilastres=2,lumiere=LUMF))
immeuble(B_[1],[],hi,1130,S(BRIQUE2,etage=150,rez=180,fen=(56,92),travee=118,croisillon=(3,3)))
immeuble(B_[6],[],hi,588,S(BRIQUE,etage=140,rez=170,fen=(46,84),travee=100,arc=True,rezchaussee='fenetres'))
immeuble(B_[10],[],hi,580,S(PIERRE2,etage=140,rez=180,travee=140,fen=(86,86),croisillon=(4,3)))
immeuble(B_[15],[],hi,644,S(BRIQUES,etage=150,rez=190,travee=120,fen=(64,96),croisillon=(3,4),arc=True,rezchaussee='arcades'))
immeuble(B_[13],[],hi,560,S(BRIQUES,corniche=14)); immeuble(B_[14],[],hi,644,S(BRIQUES))
with dans_ciel():   # étages hauts vus depuis la cour (J039, J053)
    e6=B_[6] if aire(B_[6])>0 else B_[6][::-1]; etages(e6,588,1500,S(BRIQUES,rez=30,rezchaussee='',etage=150,travee=118,fen=(60,98),croisillon=(3,4),lumiere=LUMG_,allume=.10,soubassement=0)); ceinture(e6,980,16,12)
    e10=B_[10] if aire(B_[10])>0 else B_[10][::-1]; etages(e10,580,1420,S(PIERRE2,rez=30,rezchaussee='',etage=150,travee=130,fen=(84,104),croisillon=(4,3),soubassement=0)); ceinture(e10,1020,18,14)
for i in(1,2): prisme(M_[i],[],lo-60,hi+232,BRIQUE,CORN)
prisme(M_[3],[],lo-60,hi+232,BRIQUE2,CORN)
ACIDE=mat('acide',(84,104,46),.6,0,.10,brosse=.6); COULE=b_('enduit coulé',(112,100,86),'panneau',sale=.7); BANNE=b_('banne ocre',(136,80,30),'lisse'); TAG=mat('lettres au mur',(26,38,27),.9,0,.0,brosse=.6); NUIT=mat('creux',(30,24,22),.95,brosse=0,sale=0); RUINE=b_('mur de ruine',(58,27,21),'caisse'); RUINE2=b_('brique de ruine',(50,25,20),'brique')
def nappe(f,larg,h,gouttes,m,e=20,n=90,k=16,base=.18):
    """matière épaisse qui a coulé : f(t,z,e) donne le point du mur, gouttes = [(place, demi-largeur, longueur)…], bouts ronds, bord gonflé"""
    bas=[]
    for i in range(n+1): t=i/n; bas.append(max([base*h*(1+.25*math.sin(t*9)+.15*math.sin(t*23))]+[l*h*math.sqrt(1-((t-c)/w)**2)**.7 for c,w,l in gouttes if abs(t-c)<w]))
    V=[]
    for i in range(n+1):
        g_=min(abs(bas[i]-bas[max(0,i-1)]),60)+min(abs(bas[i]-bas[min(n,i+1)]),60)
        for q in range(k+1): s_=q/k; ep=e*(.80+.20*math.sin(i*.31+q*.22))*max(0,1-s_**7)**.5*(1+.5*s_)/(1+g_*.012); V.append(tuple(f(i/n,h-bas[i]*s_,3+ep if q<k else -2)))
    o=objet('nappe',V,[(i*(k+1)+q,(i+1)*(k+1)+q,(i+1)*(k+1)+q+1,i*(k+1)+q+1) for i in range(n) for q in range(k)],m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); return o
def ruine():
    """immeuble gluant (J096, silhouette dans J039 et J069) : tour étroite, tordue et penchée au nord, nappes d'enduit fondu à lueur acide, dalle de toit arrachée, pan effondré en pente au sud, boutique à banne ocre au pied"""
    q=random.Random(4); zb=hi+192; zt=880; X0,X1_,Y0_,Y1_=1902,2330,-945,-598; Zv=Vector((0,0,1)); H=zt-zb
    def pt(a,b,z):   # a : 0 ouest à 1 est ; b : 0 sud à 1 nord ; le corps se tord, s'évase et penche en montant
        t=(z-zb)/H; x,y=(a-.5)*(X1_-X0),(b-.5)*(Y1_-Y0_); k=.97+.13*t*t; r_=math.radians(-2+9*t); x,y=x*k,y*k; ven=16*math.sin(math.pi*max(0,min(1,t)))*math.cos(b*5); return Vector(((X0+X1_)/2+x*math.cos(r_)-y*math.sin(r_)-34*t-ven,(Y0_+Y1_)/2+x*math.sin(r_)+y*math.cos(r_)+44*t*t,z+26*t*(b-.5)*1.7))
    faces=((lambda u,z:pt(0,1-u,z),Vector((-1,0,0)),Y1_-Y0_),(lambda u,z:pt(u,0,z),Vector((0,-1,0)),X1_-X0),(lambda u,z:pt(1,u,z),Vector((1,0,0)),Y1_-Y0_),(lambda u,z:pt(1-u,1,z),Vector((0,1,0)),X1_-X0))
    for i_,(f,w,l) in enumerate(faces):
        N1,N2=8,7; g=[[f(i/N1,zb+H*k/N2) for i in range(N1+1)] for k in range(N2+1)]
        for k in range(N2):
            for i in range(N1): CIEL.poly(RUINE if i_ else RUINE2,[tuple(v) for v in(g[k][i],g[k][i+1],g[k+1][i+1],g[k+1][i])],[(0,1,2,3)])
        F=lambda t,z,e,f=f,w=w:f(t,zb+z)+w*e
        for t,z,on in((.22,.30,1),(.22,.72,1),(.62,.70,1),(.62,.34,0),(.86,.52,0)):   # fenêtres étroites, quelques-unes noyées de vert
            c=f(t,zb+H*z); u=(f(t+.02,zb+H*z)-c).normalized(); [plaque(m_,[c+w*e+u*a+Zv*b for a,b in((-s,-s*1.5),(s,-s*1.5),(s*1.05,s*1.5),(-s*.95,s*1.6))],4,w,CIEL) for m_,e,s in((BOISF[1],1,31),(ACIDE if on else NUIT,4,24))]
        for t in(0,1): [poutre(BOISF[1],f(t,zb+H*k/6)+w*2,f(t,zb+H*(k+1)/6)+w*2,18,20,CIEL,tuple(w)) for k in range(6)]
        gt=[((.03,.06,.97),(.12,.035,.52),(.37,.07,.92),(.47,.04,.60),(.53,.03,.34),(.78,.08,.80),(.88,.04,.55),(.97,.07,.98)),((.1,.12,.75),(.45,.10,.90),(.92,.12,.8))][min(1,i_)]
        CACHE.append(nappe(F,l,H+4,gt,COULE,17,base=.13)); [CACHE.append(nappe(lambda t,z,e,F=F,c=c,s_=s_:F(c+(t-.5)*s_,z,e+7),l,H*.98,((.32,.36,d),(.78,.26,d*.6)),COULE,11,40,14,.10)) for c,s_,d in((.86,.22,.42),)]
        for t,z,p in((.25,.62,5),(.62,.86,3),(.24,.26,4),(.97,.45,4)): lampe(*(f(t,zb+H*z)+w*30),p*(.26 if i_<2 else .2),(.86,1,.30),12)
    # dalle de toit arrachée, débordante, lisière acide par-dessous
    T=[pt(a,b,zt) for a,b in((-.08,-.10),(-.10,.18),(-.05,.45),(-.12,.74),(-.09,1.10),(.3,1.06),(.62,1.12),(1.08,1.08),(1.05,.5),(1.1,-.08),(.6,-.05),(.25,-.12))]; T=[v+Zv*q.uniform(-6,14) for v in T]; CIEL.poly(BOISF[1],[tuple(v) for v in T]+[tuple(v+Zv*34) for v in T],[tuple(range(12)),tuple(range(23,11,-1))]+[(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)]); [poutre(BOISF[i%3],T[i]+Zv*q.uniform(14,40),T[(i+1)%12]+Zv*q.uniform(10,44),30,q.uniform(18,34),CIEL) for i in range(12)]
    for i in range(7): p=pt(-.02+q.uniform(0,1),q.uniform(0,1),zt)+Zv*30; poutre(BOISF[i%3],p,p+Vector((q.uniform(-70,40),q.uniform(-50,50),q.uniform(20,80))),12,9,CIEL)
    # pan effondré : lames déchirées dont la crête descend jusqu'au trottoir
    n=11
    for i in range(n):
        y0,y1=-945-i*31,-945-(i+1)*31; h=lambda y:zt-60-(-945-y)**1.12*1.02+(0 if y>-960 else q.uniform(-34,30)); za,zb_=h(y0),h(y1); x=X0-12+i*.6+q.uniform(-4,4); plaque(RUINE2 if i%4==1 else RUINE,[(x,y0,hi),(x,y1-3,hi),(x,y1-3,max(hi+30,zb_)),(x,(y0+y1)/2,max(hi+36,(za+zb_)/2+q.uniform(-26,34))),(x,y0,max(hi+40,za))],-24,(-1,0,0),CIEL)
        if i in(1,2,4): poutre(ACIDE,(x-14,y1,max(hi+36,zb_)),(x-14,y1-5,max(hi+20,zb_-90)),7,9,CIEL)
        if i%3==0: poutre(BOISF[0],(x-16,y0,max(hi+40,za)-20),(x-20,y1-70,max(hi+20,zb_-120)),12,16,CIEL)
    Fp=lambda t,z,e:Vector((X0-22-e,-945-t*330,hi+z)); CACHE.append(nappe(lambda t,z,e:Vector((X0-20-e,-935-t*200,hi+z-t*t*170-t*110)),200,560,((.12,.13,.72),(.36,.09,.45),(.60,.12,.55),(.85,.1,.30)),COULE,18,50,14,.16))
    for c,g_ in((-1010,((-30,20),(-26,96),(4,110),(26,92),(30,24),(0,6),(-30,20))),(-1086,((-24,16),(-30,60),(-14,100),(20,104),(30,64),(18,18),(-24,16))),(-1160,((-26,12),(-26,92),(2,52),(28,96),(28,10)))): [poutre(TAG,(X0-34,c+a[0],hi+a[1]),(X0-34,c+b_[0],hi+b_[1]),2,9) for a,b_ in zip(g_,g_[1:])]   # grandes lettres peintes au mur, luisantes ; dessin supposé
    lampe(X0-60,-1130,hi+20,7,(.25,1,.45),20); spot(1540,-560,hi+760,1902,-800,hi+470,70,(.92,.88,.70),64,60)   # lueur pâle sur les coulures claires (J096)
    # boutique : soubassement, vitrine d'angle à affiches, porte, bandeau, banne écrite
    yc,l=(Y0_+Y1_)/2+4,Y1_-Y0_+18; xf=X0-6; BP=BOISF; bt(BP[1],xf+16,yc,hi,40,l,30); bt(NOIR,xf+30,yc,hi+20,10,l-10,172); VI=mat('vitrine allumée',(120,116,100),.35,0,.12,brosse=.6); bt(VI,xf+4,yc-62,hi+40,5,206,146); CREME_=mat('papier passé',(150,132,108),.9,brosse=.3); AF=mat('affiche de vitrine',(130,52,40),.8,brosse=.4)
    [bt(CREME_,xf-1,yc-62+(i-1.5)*46,hi+92,2,38,78) for i in range(4)]; [bt(AF,xf-3,yc-62+(i-1.5)*46,hi+104+(i%2)*18,2,28,34) for i in range(4)]; [bt(BP[0],xf-2,yc-62+a,hi+28,10,9,172) for a in(-104,-35,35,104)]; bt(BP[0],xf-2,yc-62,hi+186,10,216,10); bt(BP[0],xf-2,yc-62,hi+30,12,216,10)
    bt(LUMF,xf+8,yc+118,hi+8,4,64,150); bt(BP[2],xf+4,yc+118,hi,5,54,92); [bt(BP[0],xf-2,yc+118+a,hi,12,10,190) for a in(-38,38)]; CACHE.append(sphere(xf-22,yc+66,hi+150,9,LAMPE)); lampe(xf-40,yc+66,hi+150,16,CHAUD,10); lampe(xf-70,yc-60,hi+120,7,(1,.92,.74),40)
    with dans_ciel():
        P,_,_=rep(xf,yc,-90); k=9; S_=[(math.sin(i/k*math.pi/2)*96,-(1-math.cos(i/k*math.pi/2))*74) for i in range(k+1)]; Lb=l/2+16; za=zb+34; V=[(*P(s_*Lb,-a),za+c_) for a,c_ in S_ for s_ in(-1,1)]; o=objet('banne',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],BANNE); o.data.shade_smooth()
        for s_ in(-1,1): CIEL.poly(BANNE,[(*P(s_*Lb,0),za)]+[(*P(s_*Lb,-a),za+c_) for a,c_ in S_]+[(*P(s_*Lb,0),za-74)],[tuple(range(k+3)) if s_>0 else tuple(range(k+2,-1,-1))])
        bt(BANNE,*P(0,-97),za-104,2*Lb,5,32,-90,CIEL); bt(mat('galon bleu',(48,62,92),.8,brosse=.2),*P(0,-98),za-110,2*Lb+4,6,11,-90,CIEL); lettres('MEATS  PRODUCE',*P(0,-101.5),za-86,14,mat('écrit de banne',(150,84,40),.9,brosse=.4),-90,.2,GRAS)
        bt(BP[1],*P(0,-6),za,l+20,26,60,-90,CIEL); bt(BANNE,*P(0,-20),za+58,l+44,40,12,-90,CIEL); bt(BP[0],*P(0,-22),za-2,l+30,30,9,-90,CIEL); bt(PANN,*P(-70,-22),za+12,150,5,42,-90,CIEL); lettres('GROCERY',*P(-70,-26),za+33,25,mat('écrit usé',(84,68,52),.9,brosse=.5),-90,.3,GRAVE)
    # au pied : caisses, gravats, planches, le reste de l'emprise en murs bas éboulés
    pile_caisses(1862,-706,hi,54,54,96,8); caisse(1850,-960,hi,60,46,40,30); [planche(1800+i*13,-890-i*22,hi+4+i*3,150,17,64+i*9,q.uniform(-4,5)) for i in range(6)]
    for i in range(30): x,y=1760+q.uniform(-60,130),-900-abs(q.gauss(0,170)); s_=q.uniform(9,34); bt((BRIQUES,PIERRE,RUINE2)[i%3],x,y,hi-4,s_*1.5,s_,s_*.7,q.uniform(0,180),None,q.uniform(-20,20))
    for (ax,ay),(bx,by),n in(((2330,-556),(2690,-556),5),((2690,-556),(2690,-1288),7),((2690,-1288),(1960,-1288),8)):
        P,_,w=rep(ax,ay,math.degrees(math.atan2(by-ay,bx-ax))); d=math.dist((ax,ay),(bx,by))/n; Z_=[zb+q.uniform(20,190) for _ in range(n+1)]; [plaque(RUINE2,[(*P(i*d,0),zb),(*P((i+1)*d,0),zb),(*P((i+1)*d,0),Z_[i+1]),(*P((i+.5)*d,0),(Z_[i]+Z_[i+1])/2+q.uniform(-60,30)),(*P(i*d,0),Z_[i])],26,(w[0],w[1],0),CIEL) for i in range(n)]
EST=[(1906,-1288),(2244,-1288),(2460,-1288),(2690,-1288),(2690,-556),(2460,-556),(2244,-556),(1906,-556)]
with dans_ciel(): ruine(); etages(rect(-596,-304,1640,2560),hi+232,760,S(BRIQUE2,rez=20,rezchaussee='',bandeau=False,etage=150,travee=112,fen=(54,92),soubassement=0,arc=True))
# -- Dock Authority : rez-de-chaussée ouvert, étages de brique à petites fenêtres cintrées, quai de levage au nord
for e in(M_[0],B_[5]): prisme(e,[],lo-60,hi+212,BRIQUED,CORN)
DA=rect(-84,472,-1494,-784); DAH=rect(-84,872,-1494,-784)
ZD=1430
with dans_ciel(): prisme(DAH,[],hi+208,ZD,BRIQUED,TOIT,para=26,mrebord=CORN)
TDA=set(bpy.data.objects); prisme(DA,[],hi+214,hi+262,BRIQUED,TOIT,para=20,mrebord=CORN); [boite(x,y,hi+242,l,p,h,m) for x,y,l,p,h,m in((60,-1290,110,70,16,VERRE),(330,-960,70,110,16,VERRE),(330,-1360,44,38,40,TOLE),(40,-930,40,40,34,TOLE))]; HAUT.extend(o for o in bpy.data.objects if o not in TDA)   # toit ramené bas, pour la seule vue de haut
def fenetre(a,z,rot,l=40,h=58,arc=True,on=False,m=None,lot=None):
    """petite fenêtre d'entrepôt : encadrement, appui, arc, croisée. a : pied du mur, rot : direction extérieure"""
    lot=lot or CIEL; m=m or CORN; P,u,v=rep(*a,rot+90); w=(-v[0],-v[1],0); u=(-u[0],-u[1],0); o=(*a,z); w=(math.cos(math.radians(rot)),math.sin(math.radians(rot)),0); u=(-w[1],w[0],0); B=lambda mm,p,q:lot.boite(mm,o,u,(0,0,1),w,p,q); V=LUM if on else VERRE
    B(V,(-l/2,0,-2),(l/2,h,1)); B(m,(-l/2-9,-9,0),(l/2+9,0,8)); B(m,(-l/2-6,0,0),(-l/2,h,5)); B(m,(l/2,0,0),(l/2+6,h,5)); B(FONCE,(-1.6,0,0),(1.6,h+(l*.4 if arc else 0),3)); B(FONCE,(-l/2,h*.5-1.5,0),(l/2,h*.5+1.5,3))
    if arc:
        k=8; pt=lambda r,t,e:tuple(o[i]+u[i]*r*math.cos(t)+(0,0,1)[i]*(h+r*.9*math.sin(t))+w[i]*e for i in range(3)); T=[math.pi*i/k for i in range(k+1)]; lot.poly(V,[pt(l/2,t,1) for t in T],[tuple(range(k+1))])
        for i in range(k): lot.poly(m,[pt(r,t,e) for e in(0,6) for r,t in((l/2,T[i]),(l/2,T[i+1]),(l/2+8,T[i+1]),(l/2+8,T[i]))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    else: B(m,(-l/2-8,h,0),(l/2+8,h+9,8))
RD=lambda:R.random()<.14
fenetre((-84,-1010),730,180,60,40); fenetre((-84,-1370),960,180,88,70,m=BRIQUED)
for k,z in enumerate((560,700,857,1014,1171,1290)):   # petites fenêtres cintrées, presque toutes sur la travée de droite (J001, J002, J039)
    if k: [fenetre((x,-784),z,90,38,52,on=RD()) for x in(-30,108)]
    if k in(4,5): fenetre((760,-784),z,90,38,52,on=RD())
    for i in range(6): i%3!=1 and fenetre((-40+i*96,-1494),z,-90,on=RD())
    for i in range(6): y=-1420+i*114; i%3!=1 and k>2 and fenetre((872,y),z,0,34,50,on=RD())
# rez-de-chaussée au sud : fente vitrée près de l'angle, large baie sombre à croisillons (J125) ; largeur estimée à l'œil
for a,r in(((-84,-1442),180),((-20,-1494),-90)): fenetre(a,hi+64,r,34,128,arc=False,lot=GROS)
bt(NOIR,210,-1497,hi+30,236,6,172); [bt(FONCE,210+s_*122,-1500,hi+22,14,14,190) for s_ in(-1,1)]; bt(FONCE,210,-1500,hi+200,258,16,14); bt(FONCE,210,-1502,hi+20,262,20,12); [poutre(FONCE,(110+i*50,-1501,hi+32),(110+i*50,-1501,hi+200),5,5) for i in range(5)]; [poutre(FONCE,(94,-1501,hi+z),(326,-1501,hi+z),5,5) for z in(78,120,162)]
with dans_ciel():
    for z,h,d,m in((ZD-22,24,40,CORN),(ZD-46,24,26,BRIQUE2),(ZD-120,12,9,CORN),(938,16,7,BRIQUE2),(452,16,30,BOISF[0]),(468,34,20,BOISF[0]),(502,10,24,CORN)): ceinture(DAH,z,h,d,m)
    for i in range(40): bt(CORN,-72+i*24,-774,ZD-74,12,22,30,0,L); bt(CORN,-72+i*24,-1504,ZD-74,12,22,30,0,L)
    for i in range(29): bt(CORN,-94,-1484+i*24,ZD-74,22,12,30,0,L); bt(CORN,882,-1484+i*24,ZD-74,22,12,30,0,L)
    for x in(-78,866): bt(BRIQUED,x,-782,480,26,10,ZD-560,0,GROS)   # piles d'angle peu saillantes
for x,z1 in((184,1390),(194,1390)): CACHE.append(cyl(x,-776,520,4.5,z1-520,FER,cote=8))
with dans_ciel(): [bt(FER,189,-778,z,30,6,6,0,L) for z in range(560,1390,130)]
# pied de mur en lambris, tablette au niveau de la rue (J084, J088)
mur_bois((474,-782),(-86,-782),lo-8,hi-12,BOIS,140,False,26)
bt(BOIS[2],194,-772,hi-14,584,34,9); bt(BOISF[2],194,-774,hi-26,570,24,12); bt(BOIS[0],-90,-840,hi-14,16,150,9)
bt(BRIQUED,194,-780,hi-8,560,10,60,0,GROS)
ROUIL=b_('peinture rouillée',(150,66,38),'metal',300,force=.5,sale=.6)
def porte_quai(x,y,z,l,h,rot,lot=None):
    """grande baie de chargement éclairée, vantaux de bois écartés, rail et poutre de levage"""
    lot=lot or CIEL; w=(math.cos(math.radians(rot)),math.sin(math.radians(rot)),0); u=(-w[1],w[0],0); o=(x,y,z); B=lambda m,p,q:lot.boite(m,o,u,(0,0,1),w,p,q); f=mat('fond de baie',(96,74,60),.9,0,.05,brosse=.3)
    B(f,(-l/2,0,-3),(l/2,h,1.5)); B(NOIR,(-l/2,h*.72,0),(l/2,h,2)); B(CORN,(-l/2-12,h,0),(l/2+12,h+14,12)); B(CORN,(-l/2-14,-14,0),(l/2+14,0,22))
    for s_ in(-1,1):
        a=s_*(l/2+l*.27); B(BOISF[2],(a-l*.27,-4,4),(a+l*.27,h+2,10))
        for i in range(5): B(BOISF[0],(a-l*.27+i*l*.108,-4,10),(a-l*.27+i*l*.108+l*.09,h+2,12))
        for q in(10,h*.5,h-12): B(BOISF[1],(a-l*.27,q-6,12),(a+l*.27,q+6,15))
        poutre(BOISF[1],[o[i]+u[i]*(a-l*.24)+(0,0,12)[i]+w[i]*14 for i in range(3)],[o[i]+u[i]*(a+l*.24)+(0,0,h*.5)[i]+w[i]*14 for i in range(3)],4,10,lot)
    B(FER,(-l*1.1,h+6,14),(l*1.1,h+12,20)); B(FER,(-7,h+54,0),(7,h+70,96)); q=[o[i]+w[i]*84+(0,0,h+54)[i] for i in range(3)]; CACHE.append(tube([q,(q[0],q[1],z+h*.35)],1.6,NOIR)); CACHE.append(tour(q[0],q[1],z+h*.35-18,[(3,0),(9,5),(9,14),(4,20)],FER,10)); spot(x+w[0]*60,y+w[1]*60,z+h+20,x,y,z+h*.3,30,CHAUD,90)
porte_quai(395,-784,790,170,280,90)
with dans_ciel(): bt(ROUIL,395,-780,1190,470,8,90,0,L); [bt(ROUIL,395+a,-780,1190+b,w_,8,h_,0,L) for a,b,w_,h_ in((-150,-30,90,34),(70,-20,150,24),(170,86,90,30),(-60,88,190,20))]; bt(LAMPE,395,-770,1092,150,6,7,0,CIEL); bt(BRAS,395,-772,1099,166,10,9,0,CIEL); bt(BOISF[1],395,-740,772,370,96,14,0,CIEL); [poutre(BOISF[0],(395+a,-784,690),(395+a,-700,770),12,14,CIEL) for a in(-150,0,150)]
# -- Harbor Freight Station : halle sur colonnes à l'ouest de la rue sud
HF=[(-2784,-760),(-1600,-760),(-1600,-1010),(-1262,-1010),(-1262,-1160),(-1600,-1160),(-1600,-1500),(-1810,-1500),(-1810,-2180),(-1666,-2180),(-1666,-2556),(-2784,-2556)]
prisme(HF,[],lo-60,520,BRIQUE2,TOIT); prisme(B_[4],[],lo-60,500,BRIQUE2,TOIT); immeuble(B_[0],[],hi,524,S(BRIQUE2,rezchaussee='arcades',etage=130,rez=200))
HFH=[(-2300,-1010),(-1302,-1010),(-1302,-2300),(-2300,-2300)][::-1]
GARE=b_('mur de la gare',(98,84,64),'lisse',300,force=.45,sale=.5); MENEAU=b_('meneaux',(172,134,82),'panneau',sale=.25); VITREG=mat('vitre de la gare',(62,62,68),.25,0,.05,brosse=.35,sale=0)
def verriere(x,y0,y1,z0,z1,lot=None,pas=44,rangs=2):
    """bandeau vitré à petits carreaux face à l'est"""
    lot=lot or CIEL; yc,l=(y0+y1)/2,y1-y0; n=max(1,round(l/pas)); bt(VITREG,x,yc,z0,4,l,z1-z0,0,lot)
    for i in range(n+1): g_=i%4==0; bt(MENEAU,x+(5 if g_ else 3),y0+l*i/n,z0,7 if g_ else 4,6 if g_ else 2.2,z1-z0,0,lot)
    for k in range(rangs+1): g_=k in(0,rangs); bt(MENEAU,x+(6 if g_ else 3),yc,z0+(z1-z0)*k/rangs-2,8 if g_ else 4,l+8,6 if g_ else 2.4,0,lot)
    for i in range(n):
        if R.random()<.05: bt(LUMF,x+.6,y0+l*(i+.5)/n,z0+(z1-z0)*R.randrange(rangs)/rangs,4,l/n,(z1-z0)/rangs,0,lot)
with dans_ciel():
    etages(HFH,520,1010,S(GARE,rezchaussee='',rez=20,etage=2000,soubassement=0,bandeau=False,corniche=40,hcorn=40))
    for z0,z1 in((640,772),(816,948)): verriere(-1300,-1400,-1034,z0,z1); bt(CORN,-1296,-1217,z0-26,22,390,12,0,CIEL); bt(CORN,-1296,-1217,z1+10,26,390,14,0,CIEL)
    TG=b_('ardoise de la gare',(118,62,46),'worn_corrugated_iron',170,force=.4,sale=.5); q0,q1=elargi(HFH if aire(HFH)>0 else HFH[::-1],34),elargi(HFH if aire(HFH)>0 else HFH[::-1],-330); tronc(CORN,1006,1024,q0,q0,CIEL); tronc(TG,1024,1330,q0,q1,CIEL); tronc(CORN,1330,1350,elargi(q1,14),elargi(q1,14),CIEL); tronc(TG,1350,1400,q1,elargi(q1,-60),CIEL)
    for y in range(-2220,-1040,196):   # lucarnes de la gare
        bt(GARE,-1330,y,1030,110,92,120,0,CIEL); bt(VERRE,-1273,y,1050,4,64,76,0,CIEL); [bt(MENEAU,-1271,y+a,1050,5,5,76,0,CIEL) for a in(-32,0,32)]; [bt(MENEAU,-1271,y,1050+h,5,68,5,0,CIEL) for h in(0,38,72)]; CIEL.poly(TG,[(-1262,y-58,1148),(-1262,y+58,1148),(-1262,y,1192),(-1480,y-58,1148),(-1480,y+58,1148),(-1480,y,1192)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)])
    for y in(-1900,-1300): bt(BRIQUE2,-1600,y,1300,130,70,210,0,CIEL); bt(CORN,-1600,y,1500,146,86,14,0,CIEL)
    q=[(-1302,-2292),(-1228,-2220),(-1228,-1500),(-1302,-1428)]; tronc(GARE,618,640,q,q,CIEL); tronc(CORN,632,650,elargi(q,5),elargi(q,8),CIEL); tronc(CORN,952,974,elargi(q,6),elargi(q,16),CIEL); tronc(GARE,974,1006,q,elargi(q,-20),CIEL); tronc(CORN,790,804,elargi(q,5),elargi(q,5),CIEL)
    for z0,z1 in((650,790),(804,952)):
        verriere(-1231,-2214,-1506,z0,z1,pas=40)
        for s_,y in((-1,-2220),(1,-1500)): plaque(VITREG,[(-1228,y,z0),(-1302,y+s_*72,z0),(-1302,y+s_*72,z1),(-1228,y,z1)],-3,(.7,s_*.71,0),CIEL); [poutre(MENEAU,(-1228-74*t,y+s_*72*t,z0),(-1228-74*t,y+s_*72*t,z1),5,5,CIEL) for t in(0,.33,.66,1)]; [poutre(MENEAU,(-1228,y,z0+(z1-z0)*k/4),(-1302,y+s_*72,z0+(z1-z0)*k/4),3,3,CIEL) for k in range(0,5,2)]
    for i in range(17):   # grandes consoles en quart de cercle
        y=-2214+i*44.25; A=[(-1302+72*math.sin(t),530+100*(1-math.cos(t))) for t in [k*math.pi/16 for k in range(9)]]; V=[(a_,y+e,c_) for e in(-4.5,4.5) for a_,c_ in A+[(-1302,630)]]; n=len(A)+1; CIEL.poly(CORN,V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,(k+1)%n,n+(k+1)%n,n+k)[::-1] for k in range(n)])
immeuble([(-2784,-760),(-1600,-760),(-1600,-1010),(-2784,-1010)][::-1],[],hi,700,S(BRIQUE2,rez=190,etage=170,travee=130,fen=(70,110),arc=True,croisillon=(3,4),rezchaussee='arcades'))
VF=b_('fonte verte',(84,74,56),'metal',260,force=.3,nor=.15,rug=.6,sale=.5)
def halle(y0,y1,nom):
    """entablement sur colonnes de fonte, arcs en éventail, frise peinte"""
    x=-1302; n=max(2,round((y1-y0)/170)); m=VF
    for i in range(n+1):
        y=y0+(y1-y0)*i/n; tour(x,y,hi-2,[(22,0),(22,12),(18,18),(15,22),(14.5,150),(17,154),(15,158),(18,166),(24,174),(24,182)],VF,14)
        for s_ in(-1,1):
            if 0<=i+s_<=n:
                for k in range(6): t0,t1=k*math.pi/12,(k+1)*math.pi/12; f=lambda t:(x,y+s_*(10+62*(1-math.cos(t))),hi+118+62*math.sin(t)); poutre(m,f(t0),f(t1),7,7)
                poutre(m,(x,y+s_*10,hi+150),(x,y+s_*40,hi+178),4,5)
    yc,l=(y0+y1)/2,y1-y0
    with dans_ciel(): bt(BOISF[0],x,yc,hi+180,24,l+10,16,0,L); bt(GARE,x+4,yc,hi+196,22,l+10,62,0,L); bt(CORN,x+8,yc,hi+256,40,l+16,12,0,L); bt(CORN,x+6,yc,hi+192,32,l+12,7,0,L); bt(BOISF[1],-1456,yc,hi+226,320,l,12,0,L); CACHE.append(lettres(nom,x+20,yc,hi+225,62,mat('lettres de la gare',(150,136,112),.9,brosse=.25),90,1.5,(.004,.95,1.12)))
    VG=b_('metal vert sombre',(146,112,82),'panneau',240,force=.35,nor=.3,sale=.5); PB=b_('porte claire',(206,186,150),'bois',240,force=.3,nor=.2,sale=.5); d=(y1-y0)/n
    for i in range(n):   # façade fermée en retrait : vantaux, porte claire, imposte ; travées 1, 2 et 5 ouvertes et éclairées
        y=y0+(i+.5)*d; ou=i in(2,5); bt(VG,x-12,y,hi+128,10,d,54,0,FINI); [bt(LUMF if (i*3+k)%11==0 else VERRE,x-6,y+(k-1.5)*d*.2,hi+134,3,d*.17,38) for k in range(4)]; bt(VG,x-8,y,hi+120,18,d,9); ou or lampe(x+120,y,hi+150,11,CHAUD,40)
        if ou: lampe(x-70,y,hi+150,40 if i in(2,5) else 10,(1,.84,.62),20); [bt(VG,x-26,y+s_*d*.38,hi,7,d*.22,120) for s_ in(-1,1)]; continue
        for k in range(4): bt(PB if i==4 and k in(1,2) else VG,x-12,y+(k-1.5)*d*.235,hi,8,d*.225,120); bt(BOISF[2],x-7,y+(k-1.5)*d*.235,hi+14,4,d*.15,36); bt(BOISF[2] if not(i==4 and k in(1,2)) else VERRE,x-7,y+(k-1.5)*d*.235,hi+60,4,d*.15,48)
        bt(PIERRE2,x-8,y,hi-2,30,d-24,8)
    for i in range(int((y1-y0)/24)): bt(CORN,x+14,y0+12+i*24,hi+249,12,9,8)
halle(-2282,-1166,'HARBOR FREIGHT STATION')
# -- garage du nord-est : boutique dans l'alcôve, étage au-dessus
for e in(B_[11],B_[12]): prisme(e,[],lo-40,512,MUR,CORN)
GA=[(746,1530),(1202,1530),(1202,1966),(746,1966)]
with dans_ciel(): etages(GA,500,932,S(MUR,rez=20,rezchaussee='',bandeau=False,etage=400,travee=800,soubassement=0,allume=0)); etages(B_[12],500,932,S(BRIQUE,rez=20,rezchaussee='',bandeau=False,etage=170,travee=130,fen=(64,100),croisillon=(3,3),soubassement=0))
NOR=rect(788,1330,2012,2420)
with dans_ciel():   # tour sombre à nervures verticales, montant hors du cadre (J018, J037, J104)
    q=random.Random(8); NT=b_('nervure de tour',(74,62,54),'metal',300); PT=b_('pile de tour',(112,98,90),'lisse',400); FB=verre_allume('fenetre blanche',(214,212,204),.26); FN=mat('vitre de tour',(40,42,52),.4,brosse=.1,sale=0)
    for ax,la in((1,408),(0,542)):
        w_=lambda t,e,z,l,ep,h,m:bt(m,788-e,2012+t,z,ep,l,h,0,L) if ax else bt(m,788+t,2012-e,z,l,ep,h,0,L)
        for i in range(int(la/20.4)): w_(10+i*20.4,9,520,10,26 if i%3 else 40,440,NT)
        n=round(la/68); d=la/n; w_(la/2,14,950,la+30,60,34,PIERRE2)
        for i in range(n+1): w_(min(la-9,max(9,i*d)),15,984,24 if i%2 else 34,30,2216,PT)
        for i in range(n):
            w_((i+.5)*d,8,984,d-24,16,2216,NT)
            for k in range(23): z=1000+k*94; [w_((i+.5)*d+s_*11,17,z,17,4,54,FB if q.random()<.10+.32*min(1,k/12) else FN) for s_ in(-1,1)]
with dans_ciel(): etages(NOR,hi+226,3200,S(b_('tour sombre',(66,54,48),'lisse',400),rez=700,rezchaussee='',etage=230,travee=170,fen=(80,150),croisillon=(3,4),soubassement=0,corniche=40,hcorn=50,allume=0)); ceinture(NOR,hi+226,28,20,PIERRE2); ceinture(NOR,hi+254,14,11,PIERRE)
for x,y in((806,2404),(1060,2404),(1312,2404),(1312,2210),(806,2210)): bt(PIERRE2,x,y,hi,44,44,24); bt(MUR,x,y,hi+20,34,34,200,0,GROS); bt(PIERRE2,x,y,hi+200,46,46,28)
# -- nord-ouest : grand entrepôt sombre au bord du quai
SOMBRE=b_('mur sombre',(58,46,42),'brique',280,force=.5,sale=.4); NO=rect(-2784,-1500,760,2560); NOS=S(SOMBRE,pierre=b_('corniche sombre',(66,52,46),'lisse',260,force=.4),rez=220,etage=240,travee=150,fen=(84,112),croisillon=(4,4),rezchaussee='arcades',allume=0); immeuble(NO,[],hi,900,NOS)
HAUTE=b_('mur des hauteurs',(76,58,48),'lisse',600); HSTY=S(HAUTE,pierre=b_('corniche des hauteurs',(84,64,52),'lisse',400),rez=60,rezchaussee='',etage=250,travee=210,fen=(84,120),croisillon=(3,4),soubassement=0,corniche=30,hcorn=40,allume=.03,lumiere=LUMF)
with dans_ciel():
    for e_,z0_,z1_ in((rect(-2784,-1500,760,2560),900,2900),(rect(-1116,-560,1720,2560),644,2700),(rect(-440,-160,-2280,-1880),1420,2300),(rect(190,960,-2500,-1890),1480,2500),(rect(-20,810,-1430,-850),1430,2100),(rect(2700,3500,-2300,-560),20,1450)): etages(e_,z0_,z1_,HSTY)
# ================================================================== sol, lointain
DM=np.load(f'{ICI}/jaune_masques.npz'); terrain([(DM['cour'][:,:]/255.,'brown_mud_03',300,.35),(None,'asphalt_02',240,.28)])
cv2.imwrite(f'{TEX}/masque_jaune_eau.png',DM['eau']); m_=bpy.data.materials['sol']; N=_c._N(m_); t=N.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{TEX}/masque_jaune_eau.png',check_existing=True); t.image.colorspace_settings.name='Non-Color'; N.ln(N.n('ShaderNodeUVMap').outputs[0],t.inputs[0]); b=N.t.nodes['Principled BSDF']; N.ln(N.math('SUBTRACT',.9,N.math('MULTIPLY',t.outputs[0],.42)),b.inputs['Roughness'])   # flaques : sol luisant
l_=b.inputs['Base Color'].links[0].from_socket; SOLK=N.n('ShaderNodeVectorMath'); SOLK.operation='MULTIPLY'; SOLK.inputs[1].default_value=(1,1,1); N.ln(l_,SOLK.inputs[0]); N.ln(SOLK.outputs[0],b.inputs['Base Color'])   # assombrit le sol dans la seule vue de haut
SOLV=b_('chaussée lointaine',(92,76,64),'sol')
for x0,y0,x1,y1 in((-2392,2360,9000,9000),(2680,-9000,9000,2360),(-2392,-9000,2680,-2360)): CACHE.append(objet('lointain',[(x0,y0,hi-3),(x1,y0,hi-3),(x1,y1,hi-3),(x0,y1,hi-3)],[(0,1,2,3)],SOLV))   # la chaussée continue au-delà du relevé
# ================================================================== brume : brune dans la rue du sud et la cour, bleue vers la Bourse, la ville et le port
_et,_pas=_c.etalonner,lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
_prof=[None]; _alpha=[None]
class _Os:
    """Blender range la profondeur dans une partie séparée du fichier EXR, que commun.rendre ne lit pas : on la relève avant l'effacement"""
    def __getattr__(s,n): return getattr(os,n)
    def remove(s,f):
        import OpenEXR; c=[(k,np.array(v.pixels).astype(np.float32)) for p in OpenEXR.File(f).parts for k,v in p.channels.items()]; _prof[0]=next((v for k,v in c if 'Depth' in k),None); _alpha[0]=next((v[...,3] for k,v in c if 'ombined' in k and v.ndim==3 and v.shape[2]>3),None); os.remove(f)
_c.os=_Os()
def contraster(I,c0=(0,14,34,56,78,102,130,170,215,255),c1=(0,11,30,55,85,118,153,190,224,255)):
    """courbe relevée sur les percentiles de clarté photo / maquette : ombres un peu plus creuses, zones éclairées plus vives ; la teinte ne bouge pas"""
    J=I.astype(np.float32); l=J.max(2); J=J*(np.interp(l,c0,c1)/np.maximum(l,1))[...,None]; l=J.max(2,keepdims=True); return np.clip(J+np.float32((18,12.5,9))*np.clip(1-l/52,0,1),0,255).astype(np.uint8)   # noirs relevés en brun, sous 50 seulement
def etalonner_jaune(I,Z,haut):
    # pou : poussière claire au ras du sol, au fond des deux rues
    Z=_prof[0] if Z is None else Z
    if haut or Z is None: return _et(I,None,haut)
    Z=Z if Z.ndim==2 else Z[...,0]
    o=_c._l['c']; h,w=Z.shape; f=o.data.lens/36*w; M=np.array(o.rotation_euler.to_matrix()); u,v=np.meshgrid((np.arange(w)+.5-w/2)/f,-(np.arange(h)+.5-h/2)/f); d=np.clip(Z,0,400)/K
    x=o.location[0]/K+d*(M[0,0]*u+M[0,1]*v-M[0,2]); y=o.location[1]/K+d*(M[1,0]*u+M[1,1]*v-M[1,2]); z=o.location[2]/K+d*(M[2,0]*u+M[2,1]*v-M[2,2]); b=np.maximum(np.maximum(_pas(y,1500,2900),_pas(x,1300,2600)),np.maximum(_pas(-x,1700,3200),_pas(-x,1150,1900)*_pas(y,500,1100)))*(1-_pas(-y,900,2000)*_pas(-x,-3000,-1000)*(x>-2200))
    f=((1-np.exp(-(np.maximum(d-600,0)/AMB['dist_brume'])**1.25))*(1-b)+np.minimum(.62,(1-np.exp(-(np.maximum(d-800,0)/AMB['dist_bleue'])**1.1))*(.62+.38*np.exp(-np.maximum(z-500,0)/900)))*b)*.9; f=np.where(Z>1500,0,f*(1-.6*_pas(-x,1500,2900))*(1-.78*_pas(y,4300,4600)*_pas(-y,-6200,-5400))); pou=np.maximum(_pas(y,1500,2600)*_pas(-abs(x-300),-1300,-500),_pas(-y,1500,2500)*_pas(-abs(x+850),-1100,-400))*np.exp(-np.maximum(z-262,0)/420)*_pas(d,500,1500)*.34*(Z<1500); f=(f+(1-f)*pou)[...,None]; b=b[...,None]; bl=_pas(d,2600,4600)[...,None]*b; q=np.float32(lin(AMB['brume']))*(1-b)+lineaire(np.float32((70,62,60)))*(b-bl)+lineaire(np.float32(AMB['brume_bleue']))*bl
    fl=lambda v:(lambda r_:r_ if r_.ndim==3 else r_[...,None])(cv2.GaussianBlur(np.float32(v),(0,0),.8*w/800)); q=fl(q*f); f=fl(f)   # bords adoucis : la passe de profondeur est crénelée
    ray=np.stack([M[0,0]*u+M[0,1]*v-M[0,2],M[1,0]*u+M[1,1]*v-M[1,2],M[2,0]*u+M[2,1]*v-M[2,2]],-1); ray/=np.linalg.norm(ray,axis=-1,keepdims=True); A_=np.clip(_alpha[0],0,1)[...,None]; q=q*A_; I=I*(1-f)+q+(1-A_)*lineaire(ciel(ray)); g=AMB['dist_brume']; AMB['dist_brume']=0; I=_et((I*np.float32((.97,1.03,1.01))).astype(np.float32),Z,haut); AMB['dist_brume']=g; return contraster(I)
_toile_ciel=cv2.imread(f'{ICI}/jaune_peint_ciel.png')[:,:,::-1].astype(np.float32)
def ciel(d):
    """ciel peint (peint_jaune.toile_ciel) vu dans la direction d ; couleurs affichées"""
    h,l=_toile_ciel.shape[:2]; el=np.degrees(np.arcsin(np.clip(d[...,2],-1,1))); az=np.degrees(np.arctan2(d[...,1],d[...,0]))%360; T=np.concatenate([_toile_ciel,_toile_ciel[:,:2]],1)
    C_=cv2.remap(T,np.float32(az/360*l),np.float32(np.clip((90-el)/90,0,1)*(h-1)),cv2.INTER_LINEAR)
    w=(_pas(-d[...,1],.35,.85)*.7)[...,None]; return (C_*(1-w)+w*np.float32((104,82,78))*(C_.mean(-1,keepdims=True)/70)).astype(np.float32)   # couchant brun-mauve au bout de la rue sud (J098, J106)
_courbe=np.linspace(0,1,2048)**2*2; _rendu=lambda x:np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
def lineaire(c): return np.interp(c/255.,_rendu(_courbe*2**AMB['expo']),_courbe).astype(np.float32)   # couleur affichée -> lumière avant étalonnage
_c.etalonner=etalonner_jaune
# ================================================================== vue de haut : on retire les étages posés sur des passages
def finir():
    for m in bpy.data.materials:   # les lampes éclairent, pas les vitres : rendu plus rapide et sans grain
        m.cycles.emission_sampling='NONE'
        for q in m.node_tree.nodes if m.node_tree else (): 
            if q.type=='AMBIENT_OCCLUSION': q.samples=1
    n=set(bpy.data.objects); CIEL.vider(); CACHE.extend(o for o in bpy.data.objects if o not in n); n=set(bpy.data.objects); CIEL2.vider(); HAUT.extend(o for o in bpy.data.objects if o not in n); FINI.vider(1.6); GROS.vider(3.5); _c.L.vider(); deplier()
    L_=_c.lumiere
    def lum(haut):
        L_(haut); _c._l['s'].angle=.5; _c._l['s'].color=lin(LUNE if haut else AMB['soleil']); _c._l['w'].inputs[0].default_value=lin((124,138,184) if haut else AMB['ambiance'])+[1]; bpy.context.scene.render.film_transparent=not haut
        for o in CACHE: o.hide_render=haut
        for o in HAUT: o.hide_render=not haut
        SOLK.inputs[1].default_value=(.80,.80,.85) if haut else (1,1,1); tasser(haut)
    _c.lumiere=lum
_tas,_tasse={},[False]
def tasser(oui):
    """vue de haut : les étages des immeubles du sud, qui penchent vers la rue en perspective, sont ramenés au quart ; tout est rendu ensuite"""
    if oui==_tasse[0]: return
    _tasse[0]=oui
    if not oui:
        for me,co in _tas.items(): bpy.data.meshes[me].vertices.foreach_set('co',co); bpy.data.meshes[me].update()
        _tas.clear(); return
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render or o.data.name in _tas or o.name.startswith('sol'): continue
        n=len(o.data.vertices); co=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',co); q=co.reshape(-1,3).copy(); w=q/K+np.array(o.location)/K; m=(w[:,0]>-620)&(w[:,1]<-1480)&(w[:,2]>500)
        if m.any(): _tas[o.data.name]=co; q[m,2]-=(w[m,2]-500)*.75*K; o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
# ================================================================== nord : charpente d'entrepôt, passage verdâtre, garage et sa boutique, plaque du gardien
VERT=mat('lueur verte',(70,190,150),.8,0,.9,brosse=.3)
def plateforme(x0,x1,y0,y1,z,garde='s',m=ACIERF,lot=None):
    """étage de charpente : rives, solives, plancher, garde-corps"""
    lot=lot or CIEL; xc,yc,lx,ly=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0; bt(BOISF[1],xc,yc,z-6,lx,ly,8,0,lot)
    for y in(y0,y1): bt(m,xc,y,z-22,lx+14,10,22,0,lot)
    for x in(x0,x1): bt(m,x,yc,z-22,10,ly,22,0,lot)
    for i in range(int(lx/38)): bt(BOISF[i%3],x0+20+i*38,yc,z-16,9,ly,10,0,lot)
    for c in garde:
        y={'s':y0,'n':y1}.get(c); x={'o':x0,'e':x1}.get(c); l=lx if y is not None else ly; n=max(1,int(l/62))
        for h in(26,48): bt(m,xc if x is None else x,yc if y is None else y,z+h,l if y is not None else 4,4 if y is not None else l,4,0,lot)
        for i in range(n+1): bt(m,x if x is not None else x0+lx*i/n,y if y is not None else y0+ly*i/n,z,5,5,52,0,lot)
def charpente(x0,x1,y0,y1,zs,nx=2,gardes='se',lot=None):
    """bâtiment ouvert en charpente : poteaux, écharpes, étages"""
    lot=lot or CIEL
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        for y in(y0,y1): bt(ACIERF if i%2 else BOISF[0],x,y,hi if zs[0]<520 else zs[0],15,15,zs[-1]-(hi if zs[0]<520 else zs[0]),0,FINI if zs[-1]<520 else lot)
    for k,z in enumerate(zs[:-1]):
        plateforme(x0,x1,y0,y1,z,gardes,lot=lot)
        for i in range(nx):
            if (i*3+k*2)%4!=1: [bt(BOISF[(i+q)%3] if k%2 else BOIS[(i+q)%4],x0+(x1-x0)*(i+.5)/nx,y1-6,z+4+q*(zs[k+1]-z-30)/5,(x1-x0)/nx-14,6,(zs[k+1]-z-30)/5-2,0,lot) for q in range(5 if (i+k)%2 else 3)]
            a,b=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx
            if (i+k)%2: poutre(BOISF[0],(a,y0,z+8),(b,y0,zs[k+1]-20),8,10,lot)
            else: poutre(BOISF[0],(b,y0,z+8),(a,y0,zs[k+1]-20),8,10,lot)
charpente(-800,-330,1560,1655,(500,650,810,985),4)
with dans_ciel():
    bt(BRIQUES,-565,1668,480,490,20,560,0,L)
    for x,z in((-700,560),(-520,700),(-400,560),(-640,860)): bt(LUMF,x,1656,z,66,3,60,0,L); bt(FONCE,x,1654,z+28,66,3,4,0,L); bt(FONCE,x,1654,z,4,3,60,0,L)
    toitp=[(-830,1540),(-300,1540),(-300,1690),(-830,1690)]; tronc(TOIT,985,996,toitp,toitp,CIEL); tronc(TOIT,996,1050,toitp,[(-830,1640),(-300,1640),(-300,1690),(-830,1690)],CIEL)
BACHE=b_('bache moutarde',(150,112,52),'lisse',300)
def bache(x0,x1,y,z0,z1,g_=1):
    """toile tendue entre deux poteaux, plis et ventre"""
    n,k=18,10; V=[(x0+(x1-x0)*i/n,y-10-26*math.sin(math.pi*j/k)*math.sin(math.pi*i/n)-7*math.sin(i*1.7+j*.5*g_),z1-(z1-z0)*j/k*(1-.22*math.sin(math.pi*i/n*(1+g_*.3)))-16*math.sin(math.pi*i/n)) for j in range(k+1) for i in range(n+1)]
    o=objet('bache',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)],BACHE); o.data.shade_smooth(); CACHE.append(o)
bache(-790,-668,1550,655,800); bache(-560,-440,1550,820,975,2); bache(-440,-335,1552,520,640,1.5)
ORG=b_('grue orange',(190,124,58),'metal',300); treillis(ORG,-1240,2760,20,1900,130,110,130,14,CIEL)
for i in range(16):
    p_=[Vector((-1240+34*t,2760+52*t,1850+100*t)) for t in(i,i+1)]
    for a_ in(-1,1): poutre(ORG,p_[0]+Vector((a_*34,0,0)),p_[1]+Vector((a_*34,0,0)),12,12,CIEL)
    poutre(ORG,p_[0]+Vector((0,-30,60)),p_[1]+Vector((0,-30,60)),12,12,CIEL); poutre(ORG,p_[0]+Vector((-34,0,0)),p_[1]+Vector((34,0,0)),7,7,CIEL); poutre(ORG,p_[0]+Vector((34,0,0)),p_[1]+Vector((0,-30,60)),7,7,CIEL)
# grand panneau peint sur la façade est de l'entrepôt (J018, J037, J044)
with dans_ciel():
    bt(BOIS[1],-290,1900,540,10,380,390,0,CIEL); [bt(BOISF[0],-284,1900+a,530,12,14,410,0,CIEL) for a in(-192,-64,64,192)]; [bt(BOISF[0],-284,1900,z,12,396,14,0,CIEL) for z in(530,730,926)]
for t_,z_ in(('CRAFT',640),('PAINTS',830)): CACHE.append(lettres(t_,-279,1900,z_,120,mat('lettres effacées',(122,84,58),.9,brosse=.3),90,.6,(.02,.72,1.05)))
# le passage éclairé de vert (J035, J044, J045)
bt(NOIR,-700,1900,hi,196,6,216); bt(VERT,-700,1892,hi+4,150,4,190); lampe(-700,1800,hi+130,55,(.25,1,.72),60); lampe(-700,1610,hi+150,12,(.25,1,.72),40)
for x in(-800,-600): bt(BOIS[0],x,1640,hi,20,24,236)
bt(BOIS[1],-700,1640,hi+216,224,26,26); bt(BOIS[2],-700,1634,hi+242,240,34,8)
def fut(x,y,z0,z1,a,n=None):
    """cage de monte-charge en treillis avec sa cabine"""
    treillis(ACIERF,x,y,z0,z1,a,a,110,9,CIEL); bt(BOISF[0],x,y,z0+(z1-z0)*.42,a-20,a-20,120,0,CIEL)
fut(-330,1980,hi,1500,120); fut(-300,2330,hi,1700,140)
for x,y,h,r in((-292,1720,1150,9),(-288,1766,1150,7),(-284,2060,1300,11),(778,2120,1500,10),(778,2160,1500,7)): CACHE.append(cyl(x,y,hi,r,h,ACIERF,cote=10)); 
@voile(.055)
def conteneur(x,y,z,lx,ly,lz,rot=0,mot='DRAFT'):
    """grande caisse de transport au nom peint"""
    caisse(x,y,z,lx,ly,lz,rot,CAIS[1],True,True); P,_,_=rep(x,y,rot); lettres(mot,*P(0,-ly/2-4),z+lz*.55,lz*.3,ECRIT,rot,.4,ETROIT)
PLAQ=b_('contreplaqué',(186,142,98),'carton',300,force=.35,nor=.1,sale=.5)
for x,y,l,h,r_,i_ in((-372,1532,104,212,0,8),(-318,1522,92,176,6,10),(-286,1690,96,228,-90,8),(-282,1796,112,104,-90,9)): bt(PLAQ,x,y,hi,l,7,h,r_,None,-i_); bt(BOISF[2],x,y-(4 if not r_ else 0),hi+h*.5,l,3,8,r_,None,-i_)   # grands panneaux adossés (J018, J037)
for a in((-236,1650,0,70,60,74,4),(-232,1652,74,56,50,46,-8),(-240,1730,0,60,58,58,10),(-438,1500,0,62,52,60,-6),(-376,1486,0,54,48,40,12)): carton(a[0],a[1],hi+a[2],a[3],a[4],a[5],a[6])
def diable(x,y,z,rot):
    """diable de magasinier appuyé"""
    P,_,_=rep(x,y,rot); [poutre(FER,(*P(s*16,0),z+10),(*P(s*14,24),z+118),4,4) for s in(-1,1)]; [poutre(FER,(*P(-15,24*k),z+10+108*k),(*P(15,24*k),z+10+108*k),3,3) for k in(.2,.45,.7,1)]; bt(FER,*P(0,-10),z+4,36,22,3,rot); [roue(*P(s*21,2),z,11,rot,5,NOIR,5) for s in(-1,1)]
PANG=b_('grand panneau brun',(156,106,72),'panneau',sale=.35); bt(PANG,-440,1540,hi+186,204,9,300,2,None,-7); bt(PANG,-306,1712,hi+196,220,9,300,92,None,-6); bt(b_('plaque claire',(168,138,104),'panneau',sale=.3),-214,1598,hi,90,7,170,-78,None,-11)   # grands panneaux de l'entrepôt (J035, J037)
conteneur(-457,1600,hi,164,72,86); bt(PLAQ,-256,1850,hi,96,150,98,4); bt(PLAQ,-262,1838,hi+98,82,112,72,-5); bt(BOISF[2],-207,1853,hi+58,3,150,5,4); bt(PLAQ,-196,1756,hi,70,58,54,18); pile_caisses(-252,1980,hi,90,90,150,8); conteneur(-262,2380,hi,150,110,110,90)
# garage : grande baie, enseigne au-dessus, wagon-boutique dans l'alcôve
def baie_garage():
    x=746; y0,y1,z1=1584,1892,hi+242
    with dans_ciel(): bt(MUR,x+10,1932,z1-6,22,70,40,0,L)
    bt(MUR,x+8,1554,hi-10,26,48,268,0,GROS); bt(MUR,x+8,1932,hi-10,26,70,268,0,GROS)
    for y in(y0-6,y1+6): bt(MUR,x-3,y,hi,18,26,z1-hi); bt(PIERRE2,x-6,y,hi,26,34,22)
    with dans_ciel(): bt(ACIERF,x-6,(y0+y1)/2,z1-4,22,y1-y0+60,24,0,L); bt(MUR,x+6,1748,z1+18,24,436,260,0,GROS); bandeaux([(x-6,1530),(x+30,1530),(x+30,1966),(x-6,1966)],(z1+36,z1+262),CORN,14,14)
    # lampes au-dessus de la réclame
    z=z1+146
    for y in(1610,1760): CACHE.append(tube([(x-8,y,z+66),(x-30,y,z+92),(x-52,y,z+86)],1.6,BRAS)); spot(x-54,y,z+84,x-8,y,z-20,12,CHAUD,95)
    # enseigne orange sur cadre, au coin nord (J012, J018, J037), lanternes en tube grillagé
    ORA=mat('peinture orange',(150,86,46),.85,0,.05,brosse=.3)
    with dans_ciel():   # cadre évasé : plus haut vers le sud (J016, J018, J026, J055)
        for z0,z1 in((600,640),(735,792),(860,940)): poutre(FER,(x-26,2300,z0),(x-26,1990,z1-60 if z0<650 else z1),4,5,CIEL)
        for i in range(8): y=1995+i*43; poutre(FER,(x-24,y,580+i*2),(x-24,y,935-i*11),3,4,CIEL)
        for y in(2010,2140,2280): poutre(FER,(x+42,y,900),(x-26,y,880),4,4,CIEL); poutre(FER,(x+42,y,640),(x-26,y,640),4,4,CIEL)
    for i,t in enumerate('FAIRFAX'): CACHE.append(lettres(t,x-32,2300-i*42,742+i*5,92+i*10,ORA,-90,3,(.03,.62,1.05)))
    for x,y,z in((746,1950,470),(788,2060,420),(788,2130,560),(788,2250,430),(788,2360,540)):
        with dans_ciel(): bt(BRAS,x+10,y,z+50,60,5,5,0,CIEL)
        CACHE.extend([tour(x-22,y,z,[(12,0),(16,6),(16,16),(12,18),(12,104),(16,106),(16,116),(6,126)],BRAS,12),tour(x-22,y,z+18,[(12.6,0),(12.6,86)],LUMF,12)]+[cyl(x-22+13.4*math.cos(t),y+13.4*math.sin(t),z+16,1.2,90,BRAS,cote=5) for t in [k*math.pi/3 for k in range(6)]])
baie_garage()
VERT2=mat('lueur vert pâle',(150,196,140),.8,0,.55,brosse=.3); CREME=mat('volet clair',(128,109,82),.85,brosse=.3)
def reclame3(x,y,z,l,h,rot,ciel=True):
    """panneau sombre « Red Cross COLA » entre deux volets clairs, cadre de bois"""
    P,_,_=rep(x,y,rot); lot=CIEL if ciel else None; B=lambda m,a,b,zz,lx,ly,lz:bt(m,*P(a,b),zz,lx,ly,lz,rot,lot); ga,gd=-l*.40,l*.355; T=[]
    B(PANN,0,4,z,l,7,h); B(CREME,-l*.42,0,z+5,l*.14,5,h-10); B(CREME,l*.36,0,z+5,l*.26,5,h-10)
    for a,lx in((0,l+16),): [B(BOISF[0],a,1,z+q,lx,12,9) for q in(-6,h-3)]
    for a in(-l/2-3,-l*.345,l*.225,l/2+3): B(BOISF[0],a,1,z-4,8,12,h+8)
    c=-l*.06; T+=[cursive('Red Cross',*P(c,-3),z+h*.56,h*.46,PASSE,rot),lettres('COLA',*P(c+l*.12,-3),z+h*.15,h*.18,PASSE,rot,.12,(.02,1,1.6)),lettres('DRINK',*P(c-l*.17,-3),z+h*.88,h*.12,PASSE,rot,.12,GRAS),lettres('FROZEN\nPARTS',*P(l*.36,-3.6),z+h*.62,h*.2,ENCRE,rot,.1,ETROIT)]
    T+=[lettres(t,*P(-l*.42,-3.6),z+h*q,h*.085,ENCRE,rot,.1,ETROIT) for t,q in(('SAUCES',.82),('CANDY',.64),('PROTEIN',.46),('PARTS',.28))]
    if ciel: CACHE.extend(T)
ENCRE=mat('encre passée',(84,62,46),.9,brosse=.2)
ROU=mat('tole rouge brun',(124,58,40),.6,.2,brosse=.25); 
def roue(x,y,z,r,rot=0,ep=8,m=None,rayons=10):
    """roue à rayons, axe horizontal ; rot = direction de l'axe"""
    m=m or BOISF[0]; P,u,v=rep(x,y,rot); u,v=Vector(u),Vector(v); c=Vector((x,y,z+r)); k=22; Z=Vector((0,0,1)); d=lambda t:v*math.cos(t)+Z*math.sin(t)
    for i in range(k):
        t0,t1=2*math.pi*i/k,2*math.pi*(i+1)/k; V=[tuple(c+d(t)*q+u*e) for e in(-ep/2,ep/2) for t,q in((t0,r*.84),(t1,r*.84),(t1,r),(t0,r))]; FINI.poly(m,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)]); V=[tuple(c+d(t)*q+u*e) for e in(-ep/2-.8,ep/2+.8) for t,q in((t0,r-.5),(t1,r-.5),(t1,r+1.6),(t0,r+1.6))]; L.poly(FER,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)])
    for i in range(rayons): t=2*math.pi*i/rayons; poutre(m,c+d(t)*r*.12,c+d(t)*r*.86,ep*.6,ep*.7,None,u)
    poutre(FER,c-u*ep,c+u*ep,r*.32,r*.32,None,Z)
def boutique(x,y,z,rot):
    """Curiosity Shop : wagon-locomotive sur rails ; plateau de planches, chaudière verticale à droite du comptoir, cabine à toit bombé, enseigne dorée à ampoules sur le toit, étoile, flèche de néon vert. rot : côté du comptoir"""
    P,u,v=rep(x,y,rot+90); L0,la=316,116; r=rot+90; B=lambda m,a,b,h,l,p,e,lot=None:bt(m,*P(a,b),z+h,l,p,e,r,lot); T=mat('tole de wagon',(50,46,46),.5,.3,brosse=.25); TB=mat('toit de wagon',(58,64,78),.55,.2,brosse=.25); CH=b_('chaudiere',(84,68,52),'metal',180,force=.3,nor=.15,rug=.45,sale=.5); OCRE=b_('bois ocre',(176,120,52),'bois',200,force=.3,nor=.2,sale=.45); PL=mat('enseigne rouge sombre',(84,50,28),.7,brosse=.3); DORE=mat('lettres dorées',(240,176,86),.4,.2,.55,brosse=.1); AMP=mat('ampoules',(255,206,120),.4,0,3.2,brosse=0); NEON=mat('neon vert',(60,255,150),.4,0,2.6,brosse=0); RG=mat('toile rouge',(150,52,30),.8,brosse=.25)
    bulle=lambda q,s_=2.6,m=AMP:L.poly(m,[(q[0]+dx*s_,q[1]+dy*s_,q[2]+dz*s_) for dx,dy,dz in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    for s in(-1,1): B(RAIL,0,s*36,0,L0+16,7,7); B(FER,0,s*30,26,L0-10,12,14)   # voie, longerons, bogies à ressorts
    for i in range(8): B(BOISF[i%3],-L0/2+8+i*43,0,-3,18,112,5)
    for a in(-104,104):
        for d in(-27,27): roue(*P(a+d,0),z+5,15,r+90,86,FER,0); [roue(*P(a+d,s*36),z+5,16,r+90,9,FER,6) for s in(-1,1)]
        for s in(-1,1): B(T,a,s*46,14,78,9,12); [B(FER,a+d,s*47,24,9,10,12) for d in(-20,-8,8,20)]; B(T,a,s*46,34,40,12,6)
    for i in range(15): B(BOIS[i%4],-L0/2+(i+.5)*L0/15,0,40,L0/15-1.4,la,7)
    B(BOISF[0],0,-la/2-2,34,L0+4,6,12); B(BOISF[0],0,la/2+2,34,L0+4,6,12); [B(BOISF[0],s*(L0/2+2),0,34,7,la+8,13) for s in(-1,1)]
    # chaudière : viroles rivetées, couvercle, cheminée, tuyau
    q=P(L0/2-52,0); tour(*q,z+47,[(38,0),(38,6),(40,8),(40,12),(37,14),(37.5,44),(39,46),(39,50),(37.5,52),(36.5,84),(39,86),(39,90),(30,97),(16,103),(13,107)],CH,28); tour(*q,z+152,[(13,0),(13,14),(20,17),(20,22),(12,25),(12,32),(17,35),(15,40),(3,42)],CH,16); [tour(*q,z+47+h,[(40,0),(40,1.4),(37,2)],LAITON,28) for h in(13,51,93)]
    for h in(24,60,78): [bulle((q[0]+38*math.cos(t),q[1]+38*math.sin(t),z+47+h),1.7,CH) for t in [k*math.pi/12 for k in range(24)]]
    p=P(L0/2-14,-34); tube([(*p,z+48),(*p,z+132),(*P(L0/2-24,-24),z+146),(*P(L0/2-38,-12),z+150)],4.5,CH); B(FER,L0/2-52,-44,72,22,5,24); tour(*P(L0/2-52,-44),z+104,[(7,0),(7,3)],LAITON,12)
    # cabine : soubassement ocre, montants cannelés, comptoir, fond garni d'étagères
    c0,c1=-L0/2+6,L0/2-104; cm,cl=(c0+c1)/2,c1-c0; f=-la/2+4
    B(OCRE,cm,f,47,cl,7,42); [B(BOISF[1],c0+4+i*(cl-8)/5,f-3,47,5,4,42) for i in range(6)]; B(OCRE,cm,la/2-6,47,cl,7,112); [B(OCRE,s,0,47,7,la-10,40) for s in(c0+3,c1-3)]; B(LAITON,cm,f-6,88,cl+6,16,5); B(BOIS[2],cm,f+10,86,cl-8,34,4)
    for a,b in((c0+6,f+2),(c1-6,f+2),(c0+6,la/2-8),(c1-6,la/2-8)): B(T,a,b,47,13,13,114); [B(FER,a+d,b-7,50,2.4,2,108) for d in(-4,0,4)]
    B(RG,c1-3,0,146,5,la-26,16); B(RG,c0+3,0,146,5,la-26,16); B(T,cm,f,150,cl,9,12)
    for h in(84,112,138): B(BOIS[1],cm-8,la/2-18,h-2,cl-34,20,3)
    q_=random.Random(5)
    for i in range(9):
        for h in(85,113): B((BOIS[1],SAC[0],LAITON,ROU,PAPIER)[q_.randrange(5)],c0+24+i*(cl-56)/8,la/2-20,h,q_.uniform(9,15),12,q_.uniform(12,23))
    tour(*P(cm-34,8),z+90,[(11,0),(13,10),(11,30),(6,36),(8,42)],LAITON,14); B(ROU,cm+8,6,90,30,22,20)
    # toit bombé débordant, auvent du comptoir
    k=10; w=la/2+9; pr=[w*math.cos(math.pi*i/k) for i in range(k+1)]; ph=[160+36*math.sin(math.pi*i/k)**.8 for i in range(k+1)]; a0,a1=c0-14,c1+16
    for i in range(k):
        g_=[(*P(a,b),z+h) for a in(a0,a1) for b,h in((pr[i],ph[i]),(pr[i+1],ph[i+1]))]; FINI.poly(TB,[g_[0],g_[1],g_[3],g_[2]]+[(a,b,c-5) for a,b,c in(g_[0],g_[1],g_[3],g_[2])],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(2,6,7,3),(1,5,6,2),(3,7,4,0)])
    for a in(a0+3,a1-3): FINI.poly(T,[(*P(a,b*.98),z+h-2) for b,h in zip(pr,ph)],[tuple(range(k+1))]); FINI.poly(T,[(*P(a,b*.98),z+h-2) for b,h in zip(pr,ph)],[tuple(range(k,-1,-1))])
    plaque(OCRE,[(*P(c0-8,f-2),z+163),(*P(c1+8,f-2),z+163),(*P(c1+8,f-34),z+151),(*P(c0-8,f-34),z+151)],4,(0,0,1)); [poutre(BOISF[0],(*P(c0-8+i*(cl+16)/8,f-2),z+164),(*P(c0-8+i*(cl+16)/8,f-35),z+152),4,5) for i in range(9)]
    # enseigne : plaque penchée au bord supérieur en arc, lettres dorées, ampoules sur le pourtour
    n=12; sl=cl+22; ha=lambda t:52+20*math.sin(math.pi*t); s0=cm-sl/2-8; U=Vector(v)*-1; av=lambda h:-la/2-4-h*.10; V=[(*P(s0+sl*i/n,av(h)),z+168+h) for h_ in(0,1) for i in range(n+1) for h in((ha(i/n) if h_ else 0),)]; plaque(PL,[V[i] for i in range(n+1)]+[V[2*n+1-i] for i in range(n+1)],-6,tuple(U)); bord=[(s0+sl*i/n,ha(i/n)) for i in range(n+1)]
    for i in range(n): poutre(LAITON,(*P(bord[i][0],av(bord[i][1])-3),z+168+bord[i][1]),(*P(bord[i+1][0],av(bord[i+1][1])-3),z+168+bord[i+1][1]),5,6)
    for i in range(2*n+1): t=i/(2*n); bulle((*P(s0+sl*t,av(ha(t))-8),z+168+ha(t)))
    for i in range(5): [bulle((*P(s0+a,av(i*13)-8),z+174+i*12)) for a in(2,sl-2)]
    lettres('THE',*P(cm-10,-la/2-17),z+168+58,13,DORE,r,1.2,GRAVE); lettres('CURIOSITY',*P(cm-8,-la/2-15),z+168+37,29,DORE,r,1.6,(.012,.84,1.02)); lettres('SHOP',*P(cm-8,-la/2-13),z+168+12,15,DORE,r,1.2,GRAVE)
    for a in(c0+30,c1-30): poutre(FER,(*P(a,-la/2-4),z+190),(*P(a,4),z+194),4,4)
    # triangle étoilé et flèche de néon
    t_=[P(c1-46,f-9),P(c1-10,f-9),P(c1-28,f-9)]; tri=[(*t_[0],z+146),(*t_[1],z+146),(*t_[2],z+104)]; plaque(PAPIER,tri,-4,tuple(U)); [[bulle(tuple(Vector(tri[i]).lerp(Vector(tri[(i+1)%3]),j/6)+U*4),1.7) for j in range(6)] for i in range(3)]; o=Vector((*P(c1-28,f-14),z+133)); FINI.poly(RG,[tuple(o+Vector(u)*(8*(1 if i%2==0 else .42)*math.sin(i*math.pi/5))+Vector((0,0,8*(1 if i%2==0 else .42)*math.cos(i*math.pi/5)))) for i in range(10)],[tuple(range(10)),tuple(range(9,-1,-1))])
    N_=lambda a,h:(*P(c0-6+a,f-15),z+h); [tube([N_(a,h) for a,h in q],1.5,NEON) for q in(((-20,148),(-20,112),(-2,112)),((-10,148),(-10,122),(-2,122)),((-20,148),(-10,148)),((-2,122),(-2,128),(12,117),(-2,106),(-2,112)))]
    lampe(*P(cm,-4),z+136,20,CHAUD,14); lampe(*P(cm,-la/2-70),z+190,14,CHAUD,26); lampe(*P(c0-16,-la/2-30),z+120,6,(.2,1,.5),14)
boutique(918,1668,hi,90); boutique(-1487,-1872,hi+4,-90)
# garage du nord : murs clairs, plafonnier (J018, J044) ; garage du sud : mur brun-jaune, renfoncement de parpaings verdâtres sous un tube (J108)
GC=b_('enduit du garage',(188,156,118),'pierre',420,force=.25,nor=.2,sale=.4); bt(GC,1194,1860,hi-6,14,212,246,0,GROS); bt(GC,980,1960,hi-6,440,10,246,0,GROS); bt(GC,930,1597,hi-6,270,10,246,0,GROS); bt(GC,1057,1676,hi-6,10,160,246,0,GROS); bt(GC,1130,1759,hi-6,140,10,246,0,GROS)
with dans_ciel(): bt(GC,975,1776,494,450,372,8,0,L)
for x,y,p in((880,1850,40),(1080,1870,24)): tour(x,y,478,[(6,16),(26,12),(30,4),(22,-4),(0.1,-8)],LUM,18); lampe(x,y,456,p,CHAUD,34)
GS=b_('enduit brun jaune',(182,116,54),'lisse',420,force=.25,nor=.15,sale=.4); PV=b_('parpaings verts',(158,166,134),'pierre',300,force=.4,nor=.3,sale=.4)
bt(GS,-1664,-1890,hi-6,12,200,252,0,GROS); bt(GS,-1490,-1794,hi-6,360,10,252,0,GROS); bt(PV,-1800,-2085,hi-6,12,200,252,0,GROS); bt(GS,-1735,-1986,hi-6,130,12,252,0,GROS); bt(GS,-1735,-2176,hi-6,130,12,252,0,GROS); bt(BOISF[1],-1664,-2080,hi+206,16,190,40); [bt(BOISF[1],-1664,y,hi,16,14,210) for y in(-1996,-2168)]
bt(FER,-1770,-2082,hi+196,22,150,10); [bt(mat('tube',(232,255,214),.4,0,2.2,brosse=0),-1770,-2082+(i-1.5)*36,hi+192,12,30,5) for i in range(4)]; lampe(-1752,-2082,hi+176,30,(.86,1,.72),40); lampe(-1440,-2060,hi+220,30,(1,.66,.34),40)
# plaque du gardien : cadre de bois, caillebotis d'acier à losanges, tôles sombres
def plaque_gardien(x,y,lx=300,ly=300,rot=0,MAIL=mat('grillage brun',(74,56,42),.7,.3,brosse=.15,sale=.4),ACIER=b_('acier de la plaque',(100,76,56),'metal',200,force=.4,nor=.2,rug=.7,sale=.6)):
    P,u,v=rep(x,y,rot); bt(NOIR,x,y,hi-4,lx,ly,7,rot,L); nx,ny=2,3; dx,dy=lx/nx,ly/ny
    for i in range(nx+1): bt(ACIER,*P(-lx/2+i*dx,0),hi,11,ly+12,8,rot); rivets(ACIER,(*P(-lx/2+i*dx,-ly/2),hi+8),(*P(-lx/2+i*dx,ly/2),hi+8),20,2,(0,0,1))
    for j in range(ny+1): bt(ACIER,*P(0,-ly/2+j*dy),hi,lx+15,11,8.5,rot)
    for i in range(nx):
        for j in range(ny):
            cx_,cy_=-lx/2+(i+.5)*dx,-ly/2+(j+.5)*dy; a,b=dx/2-8,dy/2-8
            for (p,q) in(((cx_-a,cy_-b),(cx_+a,cy_+b)),((cx_-a,cy_+b),(cx_+a,cy_-b))): poutre(ACIER,(*P(*p),hi+5),(*P(*q),hi+4.5),6.5,6)
            bt(ACIER,*P(cx_,cy_),hi+1,19,19,8,rot+45); n=13
            for k in range(-n,n+1):   # losanges du caillebotis
                for s in(1,-1):
                    c=k*a*2/n; xa,xb=max(-a,c-b),min(a,c+b)
                    if xb-xa>4: poutre(MAIL,(*P(cx_+xa,cy_+s*(xa-c)),hi+3),(*P(cx_+xb,cy_+s*(xb-c)),hi+3),1.7,2.2,L)
    for s in(-1,1): bt(BOIS[1],*P(s*(lx/2+26),0),hi-3,34,ly+84,9,rot); bt(BOIS[3],*P(0,s*(ly/2+26)),hi-3,lx+18,34,9.4,rot)
plaque_gardien(325,1985,300,330)
tour(-352,1046,hi,[(20,0),(20,10),(14,18),(11,50),(8,120),(6,430)],BRAS,14); CACHE.extend([tour(-352,1046,hi+428,[(6,0),(13,8),(13,14),(8,18)],BRAS,14),sphere(-352,1046,hi+458,14,mat('globe',(226,204,168),.4,0,.5,brosse=0)),lampe(-352,1046,hi+500,60,(1,.82,.6),20)])
def charrette(x,y,z,rot,l=200,la=80,incl=0,m=None,r=34,bras=.66):
    """charrette à bras : plateau de planches bordé, deux grandes roues, brancards"""
    m=m or CAIS; P,u,v=rep(x,y,rot); si,ci=math.sin(math.radians(incl)),math.cos(math.radians(incl)); Z=lambda a,b,h:(*P(a*ci-h*si,b),z+r+8+a*si+h*ci)
    for i in range(6): b=(i-2.5)*la/6; poutre(m[i%4],Z(-l*.44,b,4),Z(l*.44,b,4),la/6-2,5)
    for b in(-la/2,la/2): poutre(BOISF[2],Z(-l*.46,b,-4),Z(l*bras,b*(.8 if bras>.6 else 1),-4),7,10); poutre(m[0],Z(-l*.44,b,14),Z(l*.44,b,14),4,16)
    for a in(-l*.44,l*.44): poutre(m[1],Z(a,-la/2,10),Z(a,la/2,10),5,14)
    for a in(-l*.3,0,l*.3): poutre(BOISF[1],Z(a,-la/2,-4),Z(a,la/2,-4),8,7)
    for b in(-la/2-11,la/2+11): roue(*P(-l*.05,b),z,r,rot+90,7)
    poutre(FER,(*P(-l*.05,-la/2-16),z+r),(*P(-l*.05,la/2+16),z+r),6,6); poutre(BOISF[0],Z(l*.40,-la*.3,-4),(*P(l*.40*ci,-la*.3),z),6,6)
[bt(BOIS[i%4],-300,1486+i*26,hi,14,24.5,470+R.uniform(-14,14),0,GROS if i<0 else CIEL) for i in range(8)]; [bt(BOISF[0],-290,1577,hi+z_,12,214,18,0,CIEL) for z_ in(110,270,430)]
for y_ in(1476,1678): bt(BOISF[1],-288,y_,hi-4,24,24,640,0,CIEL); poutre(BOISF[0],(-196,y_,hi),(-286,y_,hi+300),18,20,CIEL)   # haut contrefort de bois (J005)
poutre(BOISF[2],(-284,1476,hi+480),(-284,1678,hi+630),12,16,CIEL); diable(-196,1690,hi,-60); charrette(262,1500,hi,-60,300,116,-22.5,r=46,bras=.47); caisse(352,1338,hi,104,62,40,-34,CAIS[0]); caisse(420,1378,hi,70,56,34,-12,CAIS[2]); charrette(-999,-1385,hi,-28,220,92,-17,r=42,bras=.5)
# ================================================================== objets de la cour (places relevées sur la carte des hauteurs)
PLAQS=b_('contreplaqué sombre',(178,120,82),'carton',240); PLAQF=b_('contreplaqué des caisses',(184,128,78),'carton',240,force=.35,nor=.1,sale=.55)
def fragile(x,y,z,lx,ly,lz,rot=0):
    """grande caisse au marquage peint, lisible de face et de dos"""
    P,_,_=rep(x,y,rot); t='FRAGILE\nHANDLE WITH CARE'; bt(PLAQF,x,y,z+3,lx-9,ly-9,lz-6,rot); [plaque(PLAQF,[(*P(a,b),z+c) for a,b,c in q],3,w_) for q,w_ in(([(-lx/2+3,-ly/2+5.5,4),(lx/2-3,-ly/2+5.5,4),(lx/2-3,-ly/2+5.5,lz-4),(-lx/2+3,-ly/2+5.5,lz-4)],(*(-c for c in rep(0,0,rot)[2][:2]),0)),([(-lx/2+5.5,ly/2-3,4),(-lx/2+5.5,-ly/2+3,4),(-lx/2+5.5,-ly/2+3,lz-4),(-lx/2+5.5,ly/2-3,lz-4)],(*(-c for c in rep(0,0,rot)[1][:2]),0)))]; [bt(CAIS[2],*P(a,b),z,c,d,h,rot) for a,b,c,d,h in((0,0,lx,ly,7),*[(i*(lx/2-3),j*(ly/2-3),7,7,lz) for i in(-1,1) for j in(-1,1)])]; bt(CAIS[2],x,y,z+lz-7,lx+2,ly+2,7,rot)   # panneaux lisses (J022, J023)
    E=mat('pochoir',(140,95,58),.95,brosse=.6,sale=0)
    for o in(lettres(t,*P(0,-ly/2+2.2),z+lz*.68,lz*.12,E,rot,0,ETROIT),lettres(t,*P(-lx/2+2.2,0),z+lz*.68,lz*.12,E,rot-90,0,ETROIT)): o.visible_shadow=False   # peint : pas d'ombre portée
pile_sacs(262,1176,hi+7,176,150,134,4,.62); caisse(100,1012,lo,62,44,36,24); sac(356,960,lo,-22,56,40,15); sac(150,975,lo,60,46,30,12)      # sur l'estrade nord et à son pied (J044, J045)
pile_sacs(158,342,lo,196,96,136,3,.5); pile_sacs(-752,-312,lo,150,146,160,0,.5); sac(-800,-410,lo,35); sac(228,280,lo,70)
for a,b,h,lx,ly,r_ in((-44,-40,0,82,74,3),(42,-40,0,80,72,-4),(-42,38,0,84,74,-2),(44,38,0,78,74,5),(-38,-34,50,80,72,-5),(42,-32,50,76,70,4),(-34,38,50,82,72,2),(42,40,50,76,70,-3),(-30,2,100,76,96,4),(44,0,100,70,92,-3)): balle(*rep(-722,336,24)[0](a,b),lo+h,lx,ly,51,24+r_)
bt(CAIS[2],-722,336,lo+151,128,104,20,20,GROS); [bt(CAIS[3],*rep(-722,336,20)[0](a,0),lo+170.5,6,106,2,20) for a in(-58,58)]
balle(-622,-318,lo,96,104,92,4); tonneau(-690,-420,lo,24,68)
bt(PLAQS,-124,640,lo+3,110,98,106,6,GROS); [bt(CAIS[3],*rep(-124,640,6)[0](a,b),lo+c,d,e,f,6) for a,b,c,d,e,f in((0,0,0,118,104,9),(0,0,103,118,104,9),(-54,-47,0,10,10,112),(54,-47,0,10,10,112),(-54,47,0,10,10,112),(54,47,0,10,10,112))]
carton(-148,644,lo+112,66,84,46,4); caisse(-92,636,lo+112,44,70,36,8,CAIS[2]); malle(-140,640,lo+158,62,48,22,-14,b_('malle claire',(150,110,74),'lisse',200)); sac(-112,716,lo+26,92,42,27,12,0,46); carton(-40,610,lo,52,60,84,10);  carton(-40,672,lo,46,44,40,30)
caisse(424,640,lo,104,104,126,45); caisse(500,585,lo,72,72,74,52); carton(424,640,lo+126,54,40,26,60); caisse(560,650,lo,56,60,50,20)
caisse(150,-318,lo,112,104,118,-4,None,True); carton(132,-306,lo+118,58,44,40,24); carton(182,-344,lo+118,42,36,24,-20); caisse(52,-392,lo,50,46,40,30)
caisse(-366,-522,lo,88,68,72,4,CAIS[0]); fragile(-362,-446,lo,84,74,84,-6); caisse(-366,-500,lo+84,66,60,54,12,CAIS[1],True,True)
caisse(-300,-560,lo,46,42,38,24)
for x,y,r in((-930,250,20),(-885,-140,70),(330,-620,10),(640,420,40),(700,760,0),(-560,560,48)): tonneau(x,y,lo,R.uniform(21,25),R.uniform(58,68))
tonneau(-893,-175,lo); tonneau(604,470,lo,22,60,30); planche(-240,330,lo+2,150,20,32); planche(-600,-520,lo+2,170,18,-14); planche(330,-140,lo+2,140,22,64); planche(-60,-560,lo+2,120,18,8); planche(520,300,lo+3,150,20,110)
for x,y in((-980,330),(-990,372),(-1010,350)):   # pneus et rouleaux contre le mur ouest (J039)
    tour(x,y,lo,[(24,0),(30,4),(31,10),(24,17),(15,17),(14,9),(15,0)],NOIR,18)
def tas(x,y,r,h,m,z,n=26,plat=1):
    """tas de gravats : bosse irrégulière et pierres"""
    o=sphere(x,y,z-h*.15,r,m,h/r*1.1,.10,3); 
    for i in range(n): a,q=R.uniform(0,6.28),r*R.uniform(.7,1.25); s=R.uniform(4,13); bt(PIERRE if i%2 else BRIQUE,x+q*math.cos(a),y+q*math.sin(a),z-2,s*1.6,s,s*.8,R.uniform(0,180))
# barrières basses et traverses au sol (J077, J083)
for x,y,r in((-640,-560,8),(560,-420,-30)): bt(BOIS[0],x,y,lo+22,120,7,14,r); [bt(BOISF[0],*rep(x,y,r)[0](s*46,0),lo,9,26,30,r) for s in(-1,1)]
# ================================================================== cabane au cœur sur l'estrade sud, caisses et tonneaux derrière elle
def cabane(x,y,z,rot):
    P,u,v=rep(x,y,rot); w=112; d=100; h=184; m=[b_(f'cabane{i}',c,'bois',260,force=.4,nor=.3,sale=.5) for i,c in enumerate(((150,100,72),(144,95,68),(154,104,76),(147,98,70)))]
    for i in range(6): a=(i-2.5)*w/6; bt(m[i%4],*P(a,d/2),z,w/6-1.5,6,h+16,rot); 
    for i in range(6):
        a=(i-2.5)*w/6
        if abs(a)>30: bt(m[i%3],*P(a,-d/2),z,w/6-1.5,6,h,rot)
        for s in(-1,1): bt(m[(i+1)%4],*P(s*w/2,(i-2.5)*d/6),z,6,d/6-1.5,h+(i+.5)*16/6,rot)
    bt(CAIS[2],*P(0,-d/2-2),z+4,58,5,126,rot); bt(m[1],*P(0,-d/2),z+130,64,6,16,rot)
    for q in(24,104): bt(CAIS[3],*P(0,-d/2-5),z+q,56,3,9,rot)
    bt(FER,*P(22,-d/2-7),z+64,4,5,14,rot)
    o=Vector((*P(0,-d/2-5.2),z+92)); u=Vector(u); H=[(16*math.sin(t)**3*.75,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*.75) for t in [2*math.pi*i/24 for i in range(24)]]; FINI.poly(NOIR,[tuple(o+u*a+Vector((0,0,b))) for a,b in H],[tuple(range(24))])
    T=TOLE
    for i in range(9): a=(i-4)*13; poutre(T,(*P(a,-d/2-16),z+h+2+(i%2)*2.4),(*P(a,d/2+16),z+h+24+(i%2)*2.4),13.2,4)
cabane(-500,-888,hi+7,8)
for a,b,h,q in((44,-74,0,-70),(72,-72,0,-80),(58,-70,23,-60),(98,-64,0,-20),(86,-92,0,-110)): rouleau(*rep(-500,-888,8)[0](a,b),hi+7+h,8+q)
carton(-572,-790,hi+7,82,70,62,10); carton(-488,-776,hi+7,72,60,54,-8); carton(-420,-800,hi+7,58,62,76,14); carton(-560,-786,hi+69,62,54,46,24); carton(-478,-778,hi+61,54,48,40,-16); 
for i in range(13): poutre(TOLE,(-590+i*14.6,-862,hi+186+i%2*2.4),(-594+i*14.6,-752,hi+138+i%2*2.4),14.8,4)
for x in(-584,-420): bt(BOIS[1],x,-762,hi,8,8,140)
bt(BOIS[1],-502,-762,hi+128,180,7,9); [bt(CAIS[i%4],-586+i*21,-838,hi+7,20,6,150) for i in range(9)]
for a in(0,1,2): tour(-452,-835+a*2,hi+7+a*12,[(8,0),(9,2),(9,10),(8,12),(3,12)],PAPIER,12)
lampe(-500,-690,hi+150,7,CHAUD,20); sac(-560,-1010,hi,20); sac(-440,-990,hi,-30)
# panneau de réclame sur la balustrade ouest (J057, J079)
def reclame(x,y,z,l,h,rot,lignes,fond=None,cad=None):
    P,u,v=rep(x,y,rot); bt(fond or PANN,*P(0,3),z,l,6,h,rot); [bt(cad or BOISF[0],*P(0,1),z+k,l+10,10,7,rot) for k in(-4,h-3)]; [bt(cad or BOISF[0],*P(s*(l/2+2),1),z-4,7,10,h+8,rot) for s in(-1,1)]
    for t,hh,ta,st,a in lignes: cursive(t,*P(a,-1.2),z+h*hh,ta,ECRIT,rot) if st is None else lettres(t,*P(a,-1.2),z+h*hh,ta,ECRIT,rot,.6,st)
RC=[('DRINK',.86,14,GRAS,-66),('Red Cross',.54,42,None,0),('COLA',.13,18,GRAS,56)]
reclame(-990,-884,QUAI+74,232,92,116,RC); 
for y in(-960,-810): bt(BOISF[0],-1016,y,QUAI,9,9,80)
# panneaux du mur nord de Dock Authority (J042, J010)
reclame3(160,-771,334,400,112,180,False)
def affiche(x,y,z,l,h,rot,t,c,enc=None):
    """affiche de papier, gros titre et bloc d'illustration"""
    P,_,_=rep(x,y,rot); m=mat(f'aff{c}',c,.9,brosse=.3); bt(PAPIER,*P(0,1),z,l,2,h,rot,L); bt(m,*P(0,.4),z+h*.10,l*.84,2,h*.52,rot,L); lettres(t,*P(0,-1),z+h*.79,h*.12,enc or PANN,rot,.3,ETROIT)
fenetre((-58,-785),322,90,34,46,arc=False,lot=FINI); fenetre((424,-785),322,90,34,46,arc=False,lot=FINI)

reclame3(738,1690,610,350,104,-90)
# ================================================================== quai ouest : grandes caisses, ballots, camion, grue de quai
fragile(-1016,410,QUAI+4,128,118,128,-46); fragile(-1006,392,QUAI+132,96,92,84,-30); fragile(-1128,560,QUAI+4,112,104,108,-46); caisse(-1190,470,QUAI+4,80,72,74,12); caisse(-1194,540,QUAI+4,70,70,54,-20)
fragile(-1190,-330,QUAI+4,110,104,104,8); caisse(-1206,-430,QUAI+4,84,80,80,-10); caisse(-1200,-330,QUAI+108,72,64,58,22); balle(-1120,-640,QUAI+4,86,72,62,20); balle(-1160,-720,QUAI+4,84,70,60,-12); balle(-1140,-680,QUAI+64,80,66,52,34)
for x,y,r in((-1400,360,0),(-1450,322,0),(-1410,300,0),(-1330,-520,0),(-1376,-548,0),(-1700,520,0),(-1750,-420,0),(-1700,-460,0)): tonneau(x,y,QUAI,R.uniform(22,26),R.uniform(60,70))
tonneau(-1350,250,QUAI,24,66,20); pile_caisses(-1547,-68,QUAI,60,56,48); pile_caisses(-1820,560,QUAI,190,150,170); pile_caisses(-2040,-520,QUAI,200,160,190,12); pile_caisses(-1600,640,QUAI,170,110,120,-6); pile_caisses(-1560,-620,QUAI,150,110,130,10,True); pile_caisses(-2100,430,QUAI,160,200,150,4,True); pile_caisses(-1900,-160,QUAI,120,90,70,30,True)
pile_caisses(-2344,664,QUAI,50,50,40); palette(-1500,480,QUAI,20); palette(-1660,-300,QUAI,-14); palette(-1656,-296,QUAI+13,-8); planches(-2380,-1290,-760,760,QUAI+2,BOISF,46,'y',7,5)
for y in range(-720,761,160): bt(BOISF[0],-2388,y,60,30,30,QUAI-30); tour(-2350,y+70,QUAI+2,[(13,0),(11,6),(9,22),(15,28),(15,34),(8,38)],FER,12)
bt(BOISF[0],-1136,-1066,hi-10,324,18,QUAI-hi+16); bt(BOISF[0],-976,-1012,hi-10,18,120,QUAI-hi+16); bt(BOIS[1],-2376,0,QUAI-14,22,1520,24); pile_caisses(-901,843,232,84,110,124,45); pile_caisses(-690,1046,236,112,76,44,20); 
def camion(x,y,z,rot,charge=True,k=1.25):
    """camion des années 40 : capot haut à arête, calandre verticale, pare-brise en deux glaces, ailes et phares ronds, caisse à clins plus haute que la cabine ; avant vers rot"""
    P,u,v=rep(x,y,rot); T=b_('tole rouillée',(98,70,48),'metal',220,force=.45,nor=.12,rug=.6,sale=.5); N2=b_('aile rouillée',(90,64,45),'metal',220,force=.45,rug=.6,sale=.5); GR=mat('calandre',(82,62,48),.5,.4,brosse=.2)
    PHARE=mat('phare éteint',(120,104,82),.35,.2,brosse=.1,sale=.3); kl=k*1.48; Q=lambda a,b:P(a*k,b*kl); B=lambda m,a,b,h,l,p,e,lot=None:bt(m,*Q(a,b),z+h*k,l*k,p*kl,e*k,rot,lot)
    def loft(m,sec,e=.55,n=20):
        # sections (a, demi-largeur, bas, haut) au contour arrondi
        V=[]; c_=lambda t,p:math.copysign(abs(t)**p,t)
        for a,w,z0,z1 in sec:
            for j in range(n): t=2*math.pi*j/n; V.append((*Q(a,w*c_(math.cos(t),e)),z+((z0+z1)/2+(z1-z0)/2*c_(math.sin(t),e))*k))
        me=objet('coque',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)[::-1] for i in range(len(sec)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(sec)-1)*n,len(sec)*n))[::-1]],m); me.data.shade_smooth(); return me
    def coque(m,sec): [ (lambda A,C_:FINI.poly(m,[(*Q(A[0],b*A[1]),z+h*k) for b,h in((-1,A[2]),(1,A[2]),(1,A[3]),(-1,A[3]))]+[(*Q(C_[0],b*C_[1]),z+h*k) for b,h in((-1,C_[2]),(1,C_[2]),(1,C_[3]),(-1,C_[3]))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]))(sec[i],sec[i+1]) for i in range(len(sec)-1)]
    B(NOIR,-30,0,22,270,40,12); coque(T,[(8,40,34,98),(54,38,34,98)]); loft(T,[(4,37,70,124),(8,40,60,131),(22,41,60,135),(40,39,60,133),(50,36,60,118),(55,34,60,100)],.30); loft(T,[(52,38,34,103),(70,37,34,103),(92,35.5,34,102),(108,33.5,34,100),(115,32,34,97),(117.5,29,37,92)],.24); poutre(T,(*Q(54,0),z+103.5*k),(*Q(114,0),z+99*k),4*k,3*k)
    for s in(-1,1): p=[(*Q(55.4,s*2.5),z+103*k),(*Q(54.4,s*30),z+103*k),(*Q(49.4,s*28),z+122*k),(*Q(50.4,s*2.5),z+122*k)]; plaque(NOIR,p,1.5,(u[0]*.9,u[1]*.9,.4)); B(VERRE,30,s*37.6,98,20,1.6,24); B(T,30,s*38.6,34,1.6,1.6,62); B(LAITON,38,s*39,84,8,2,2)
    B(GR,116.5,0,36,4,44,52); [B(T,118.6,(i-6)*2.35,36,2.4,.8,52) for i in range(13)]; [B(FER,118.3,0,40+i*9,1.4,29,2) for i in range(6)]; B(T,119,0,35,3,3.4,56); [B(T,118.6,s*15.6,35,3,2.6,55) for s in(-1,1)]; B(T,118.6,0,88,3,33,3); PC=b_('pare-chocs',(106,90,74),'metal',220); B(PC,125,0,21,7,96,12); B(PC,121,0,20,6,60,17); [B(GR,120,s*26,24,12,6,10) for s in(-1,1)]
    for s in(-1,1):   # ailes en arc, phares, marchepied
        V=[];F=[]; n1,n2=14,8   # aile en goutte, bombée en travers
        for i in range(n1+1):
            t=math.pi*(i/n1*1.12-.06)
            for j in range(n2+1): u_=math.pi*j/n2; r_=32+7*math.sin(u_)**.6; V.append((*Q(86+r_*1.12*math.cos(t),s*(37-15*math.cos(u_))),z+(20+r_*math.sin(t))*k))
        for i in range(n1):
            for j in range(n2): q_=i*(n2+1)+j; f=(q_,q_+1,q_+n2+2,q_+n2+1); F.append(f if s>0 else f[::-1])
        objet('aile',V,F,N2).data.shade_smooth()
        B(N2,28,s*43,22,64,14,5); c=Vector((*Q(111,s*37),z+56*k)); U=Vector(u); W=Vector((0,0,1)); vv=Vector(v)
        for (r0,e0),(r1,e1),m in(((3,-12),(7,-3),T),((7,-3),(7.6,3),T),((7.6,3),(6.4,4),N2),((6.4,3.4),(.1,3.6),PHARE)): V=[tuple(c+U*e_*k+(vv*math.cos(t)+W*math.sin(t))*r_*k) for r_,e_ in((r0,e0),(r1,e1)) for t in [j*math.pi/8 for j in range(16)]]; FINI.poly(m,V,[(j,(j+1)%16,16+(j+1)%16,16+j) for j in range(16)]+[(16+j,16+(j+1)%16,(j+1)%16,j) for j in range(16)])
    for a,b in((86,-37),(86,37),(-104,-37),(-104,37)): roue(*Q(a,b),z,24*k,rot+90,14*k,NOIR,6)
    B(BOIS[1],-84,0,44,174,92,7)
    if charge:   # caisse à clins sur ossature, porte à l'arrière
        B(BOISF[2],-84,0,50,168,86,144)
        for i in range(9): B(BOISF[i%3],-84,0,52+i*16,171,90,14.6)
        [B(BOIS[1],a,b,48,7,7,150) for a in(-168,-84,1) for b in(-46,46)]; B(BOISF[1],-84,0,195,180,98,7); B(BOIS[1],-84,0,202,164,84,3)
def portique(y,x0,x1,z1=1240):
    """mur de pierre percé d'une arche au bout du quai, colonne et marches (J013)"""
    a0,a1=x0+202,x0+344; w0=a0-x0; zc=hi+190; r_=(a1-a0)/2; xm=(a0+a1)/2; bt(PIERRE,x0+w0/2,y,hi-10,w0,70,zc-hi+10,0,GROS); bt(PIERRE,(a1+x1)/2,y,hi-10,x1-a1,70,zc-hi+10,0,GROS)
    for i in range(10):
        t0,t1=math.pi*i/10,math.pi*(i+1)/10; p=[(xm+r_*math.cos(t),zc+r_*math.sin(t)) for t in(t0,t1)]; V=[(p[0][0],p[0][1]),(p[1][0],p[1][1]),(p[1][0],zc+r_+30),(p[0][0],zc+r_+30)]; CIEL.poly(PIERRE,[(a,y+e,c) for e in(-35,35) for a,c in V],[(0,1,2,3),(7,6,5,4),(0,4,5,1)])
        q=[(xm+(r_+k)*math.cos(t),zc+(r_+k)*math.sin(t)) for k,t in((0,t0),(0,t1),(24,t1),(24,t0))]; CIEL.poly(PIERRE2,[(a,y+e,c) for e in(35,44) for a,c in q],[(7,6,5,4),(4,5,6,7),(0,4,5,1),(2,6,7,3)])
    for a in(x0+w0/2,(a1+x1)/2): bt(PIERRE,a,y,zc,w0 if a<a0 else x1-a1,70,r_+30,0,CIEL)
    bt(PIERRE,(x0+x1)/2,y,zc+r_+30,x1-x0,70,60,0,CIEL); bt(HAUTE,(x0+x1)/2,y+20,zc+r_+82,x1-x0+6,90,2620-zc-r_,0,CIEL); [bt(VERRE,(x0+x1)/2+a_,y-27,z_,84,5,120,0,CIEL) for a_ in(-105,105) for z_ in range(1330,2500,250)]; bt(PIERRE2,(x0+x1)/2,y,zc+r_+60,x1-x0,96,22,0,CIEL); bt(PIERRE2,(x0+x1)/2,y,z1,x1-x0+20,104,26,0,CIEL)
    for i in range(7): [bt(PIERRE2,a+s_*(8 if i%2 else 2),y,hi+i*27,34,80,24,0,GROS) for a,s_ in((a0-14,-1),(a1+14,1))]
    tour(x0+60,y+64,hi-4,[(40,0),(40,22),(33,26),(34,34),(27,40),(24,200),(30,206),(30,214),(38,224),(38,236)],PIERRE2,20); [bt(PIERRE2,xm,y+50+i*26,hi-4,150,30,34-i*11) for i in range(3)]
portique(800,-1496,-1126); caisse(-1262,690,QUAI+4,90,80,96,8); caisse(-1258,692,QUAI+100,78,66,60,-6); lampe(-1205,700,hi+190,80,CHAUD,30)
bt(MUR,-1493,1240,hi-6,14,520,700,0,GROS); bt(CORN,-1484,1240,hi+330,20,520,22); PILR=b_('pierre rosée',(158,108,86),'lisse'); [bt(PILR,-1452,1012,hi-4+z_,l_,l_,h_,0,GROS) for z_,l_,h_ in((0,112,34),(34,96,26),(60,84,16),(76,70,560))]; [bt(PIERRE2,-1444,1090+i*30,hi-4,130,34,40-i*13) for i in range(3)]   # mur d'enduit, pilastre et marches (J013)
camion(-1300,960,hi,90,k=1.34); suspendue(-1330,900,hi+440,120,0); spot(-1320,1010,hi+470,-1320,836,hi+430,95,CHAUD,140,40); lampe(-1190,1130,hi+190,14,CHAUD,40); spot(-1330,1420,hi+420,-1480,1120,hi+40,80,CHAUD,105,40); spot(-1130,1240,hi+380,-1420,1060,hi,75,CHAUD,80,30); camion(518,-1728,hi,180)
# ================================================================== rue sud : piliers, bornes jaunes, objets devant la gare
CREMEB=b_('brique pâle',(158,116,80),'brique',sale=.4); CREMEP=b_('pierre crème',(196,166,120),'panneau',sale=.4)
def pilier(x,y,z,l=44,h=150,rot=0): bt(CREMEP,x,y,z,l+16,l+16,20,rot,GROS); bt(CREMEB,x,y,z+20,l,l,h-40,rot,GROS); bt(CREMEP,x,y,z+h-30,l+10,l+10,12,rot,GROS); bt(CREMEP,x,y,z+h-19,l+28,l+28,19,rot,GROS)
def _vieux(x,y,z,l,h,rot): e=[rep(x,y,rot)[0](a*(l/2+9),b*(l/2+9)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; tronc(CLAIR,z+h-12,z+h+6,e,[(x+(a-x)*.35,y+(b-y)*.35) for a,b in e],FINI)
def bitte(x,y,z):
    """borne jaune : fût à peine conique, sommet plat, deux bagues fines"""
    J_=b_('ocre sali',(176,122,40),'metal'); tour(x,y,z,[(17,0),(17,4),(14.2,5),(13.2,60),(14.1,60.6),(14.1,63),(13.2,63.6),(13,70),(13.9,70.6),(13.9,73),(13,73.6),(12.8,82),(12,83.4),(.1,83.5)],J_,22)
for p in((-540,-1960),(-540,-2150)): bitte(*p,hi)
def panneau(x,y,z,l,h,rot):
    """vantail plein dans son cadre (J101)"""
    P,_,_=rep(x,y,rot); bt(CAIS[3],x,y,z+4,l-6,6,h-8,rot); [bt(BOISF[1],*P(s_*(l/2-5),0),z,10,14,h,rot) for s_ in(-1,1)]; [bt(BOISF[1],x,y,z+q,l-14,13,11,rot) for q in(0,h*.5,h-11)]
def vantail(x,y,z,l,h,rot):
    """grand vantail plat et mince dans son cadre, seul au milieu de la rue (J101, J106)"""
    P,_,_=rep(x,y,rot); m,c=b_('vantail',(124,96,74),'carton'),b_('cadre du vantail',(146,106,74),'carton'); bt(m,x,y,z+4,l-10,5,h-8,rot); [bt(c,*P(s_*(l/2-5),0),z,10,10,h,rot) for s_ in(-1,1)]; [bt(c,x,y,z+q,l-20,9,10,rot) for q in(2,h-10)]; [bt(c,*P(s_*l*.36,0),z,9,46,8,rot) for s_ in(-1,1)]
def pan_planches(x,y,z,l,h,rot,m=None,ferr=True):
    """grand vantail de planches verticales sur ses traverses"""
    m=m or CAIS; P,_,_=rep(x,y,rot); n=round(l/19)
    for i in range(n): bt(m[i*5%4],*P((i-(n-1)/2)*l/n,0),z,l/n-1.2,7,h+R.uniform(-3,3),rot)
    for q in(.12,.5,.86): bt(BOISF[2],*P(0,-6),z+h*q,l,5,14,rot)
    if ferr: poutre(BOISF[2],(*P(-l*.45,-6.5),z+h*.15),(*P(l*.45,-6.5),z+h*.85),5,12)
def mur_panneaux(x,y,z,l,h,rot,m,n=4):
    """grand mur de plaques lisses et inégales à joints fins, bandeau bas, corniche de pierre (J111, J118, J126)"""
    P,_,_=rep(x,y,rot); bt(b_('joint des plaques',(112,86,54),'panneau',sale=0),*P(0,2),z,l,14,h,rot,GROS)
    for z0,z1,C_ in((26,.60*h-1,(-.5,-.24,.10,.32,.5)),(.60*h,h-10,(-.5,-.36,-.06,.21,.5))):
        for i,(a,b) in enumerate(zip(C_,C_[1:])): plaque(m,[(*P(c*l+e,-5),z+q) for c,q,e in((a,z0,.2),(b,z0,-.2),(b,z1,-.2),(a,z1,.2))],3+(i*2+(z0>26))%3*.7,(*(-v_ for v_ in rep(0,0,rot)[2][:2]),0))
    bt(m,*P(0,-7),z,l,10,24,rot)
    bt(CLAIR,*P(0,-4),z+h-8,l+14,30,12,rot); bt(CLAIR,*P(0,-6),z+h+4,l+26,40,12,rot)
PCL=b_('panneau clair',(150,117,76),'panneau',sale=.4); mur_panneaux(-500,-2012,hi,354,300,-90,PCL); pilier(-492,-1812,hi,58,340); pilier(-590,-1790,hi,84,158)
# bout du mur à panneaux (J126) : gros pilastre penché, puis réserve sombre sous un auvent, rouleaux de toile rouges et verts sur des rayons
tronc(PCL,hi,hi+300,rect(-546,-486,-2242,-2192),rect(-530,-486,-2238,-2196),GROS); bt(CLAIR,-514,-2217,hi,78,64,18); bt(BOISF[1],-512,-2217,hi+300,120,80,34); bt(NOIR,-436,-2290,hi,10,110,300); bt(BOISF[0],-470,-2344,hi,90,12,300); bt(BOISF[1],-500,-2290,hi+262,150,130,16); bt(BOISF[0],-572,-2290,hi+236,12,130,40)
ROUL=[b_(f'rouleau{i}',c,'toile') for i,c in enumerate(((112,38,28),(52,78,46),(136,96,40),(84,34,30)))]
for k in range(4):
    bt(BOISF[1],-470,-2290,hi+20+k*54,66,100,6)
    for j in range(4): u_=R.uniform(0,1); tube([(-496+j*17,-2336+u_*6,hi+36+k*54+(j%2)*6),(-494+j*17,-2250-u_*8,hi+36+k*54+(j%2)*6)],8.6,ROUL[(j+k*3)%4])
pan_planches(-1246,-1090,hi,150,232,90); panneau(-563,-1259,hi,70,176,150); vantail(-868,-1480,hi,110,210,24); tonneau(-944,-1452,hi); tonneau(-986,-1488,hi,23,64); tonneau(-962,-1468,hi+66,22,60)
pan_planches(-93,-1010,hi+3,74,172,-93); pan_planches(-97,-1282,hi+3,74,172,-84); lampe(20,-1159,hi+150,90,CHAUD,24); pile_sacs(70,-1160,hi,120,150,90,0,.4)
bt(BOIS[1],-84,-1159,hi+176,26,160,36); bt(NOIR,-83,-930,hi+62,5,34,104); bt(BOISF[1],-85,-930,hi+54,6,48,8); bt(BOISF[1],-85,-930,hi+166,6,48,8); bt(BOISF[0],-94,-940,hi,20,300,16); applique(-90,-1159,hi+206,180,60,30)
for a in((-30,-1180,0),(-24,-1130,0),(-30,-1156,1)): sac(a[0],a[1],hi+2+a[2]*26,90,50,30,15)
charrette(-1210,-1500,hi,64,180,76,8); pile_caisses(-1190,-1290,hi,96,90,120,6); tonneau(-1130,-1300,hi); tonneau(-1210,-1690,hi); tonneau(-1160,-1712,hi,22,60); pile_caisses(-1225,-2380,hi,90,110,130,-8); pile_caisses(-1420,-1330,hi,120,120,150); pile_caisses(-1500,-1560,hi,160,80,110,0,True)
for x,y,r in((-866,-1150,38),(-760,-1560,24),(-700,-2140,-8)): [planche(*rep(x,y,r)[0](0,i*17),hi+1,150+i%2*14,15,r) for i in range(5)]
pile_caisses(-1200,-2410,hi,90,170,120); pile_caisses(-180,-1700,hi,90,80,100,15); tonneau(-96,-1660,hi); tonneau(-60,-1700,hi); pile_caisses(477,-826,hi,110,84,88); palette(560,-1300,hi,15); pile_caisses(560,-1220,hi,90,90,110,10)
# annexe de bois contre l'immeuble du sud-est (z 580), tremplin
with dans_ciel(): prisme(rect(968,1272,-796,-644),[],hi+190,580,BRIQUE2,TOIT,para=16,mrebord=CORN); [fenetre((x,-644),hi+226,90,l=54,h=54,arc=False,on=x>1100) for x in(1030,1120,1210)]
for x in(980,1260): 
    for y in(-656,-784): bt(BOIS[0],x,y,hi,20,20,192)
bt(BOIS[1],1120,-654,hi+176,304,16,20)
with dans_ciel():
    [fenetre((x,-784),hi+300,90,l=66,h=84,arc=True,on=False) for x in(600,700,800)]
    bt(BOISF[0],673,-786,hi+196,402,18,34,0,CIEL); bt(FER,673,-774,hi+214,400,6,6,0,CIEL); bt(BOISF[1],673,-1140,hi+206,398,700,8,0,CIEL)
bt(LAMPE,673,-800,hi+190,380,3,3,0,CIEL); bt(VERT2,560,-1143,hi+20,86,4,150); [bt(BOISF[0],560+s_*48,-1140,hi,12,12,176) for s_ in(-1,1)]; bt(BOISF[0],560,-1140,hi+172,112,12,12)
lampe(673,-880,hi+165,46,CHAUD,40); lampe(560,-1090,hi+100,18,(.6,1,.66),20)
tour(1199,-704,hi+2,[(70,0),(70,10),(62,16),(56,16),(54,10)],LAITON,28)
# ================================================================== chantier de l'est : fosse, étais, engins
for x,y,r,h in((1094,430,110,70),(1240,390,80,56),(1640,360,120,150),(980,-330,90,60),(1960,250,130,110),(2380,210,170,170)): tas(x,y,r,h,b_('terre',(104,74,50),'brown_mud_03',160,force=.6,sale=.6),min(sol(x+r,y),sol(x-r,y),sol(x,y+r),sol(x,y-r)))
for x,y,r in((844,394,30),(938,432,58),(1560,150,40),(1640,-120,10),(1300,100,-20),(1200,-120,60)): pile_caisses(x,y,sol(x,y),56,46,46,r)
def etai(x0,x1,y,z0,z1):
    for i in range(int(abs(x1-x0)/90)+1): x=x0+i*90; bt(BOISF[0],x,y,z0-40,13,13,z1-z0+60); poutre(BOIS[1],(x,y,z1-10),(x+70,y-80,z0-10),9,9)
    for i in range(int((z1-z0)/30)): bt(BOIS[i%4],(x0+x1)/2,y+6,z0+i*30,abs(x1-x0),6,27)
# terrasse au bord du chantier : balustrade à anneaux entre deux piliers à dôme, muret plein à la suite ; place déduite de J097 (caméra à 90 unités près)
bt(PIERREC,1255,-442,hi-60,290,26,64); balustrade((1118,-442),(1393,-442),hi+4,PIERREC,74,55); [borne(x,-442,hi,PIERREC,168,46) for x in(1106,1405)]; bt(PIERREC,1520,-442,hi-60,190,24,160); bt(PIERREC,1520,-442,hi+98,200,34,10)
etai(900,1700,505,60,hi-6); mur_bois((2450,-300),(1500,-330),40,hi-4,BOISF,120)
for x,y,h in((1500,40,560),(2150,-40,700)): treillis(ACIERF,x,y,40,40+h,70,70,80,7)
for i in range(6): poutre(ACIERF,(1500+130*i,40-13*i,600+i*2),(1630+130*i,27-13*i,602+i*2),12,16)
bt(BOIS[1],1825,40,596,760,60,8,-6)
# ================================================================== lointain : temple de la Bourse, tours gothiques, port
SOCLE=b_('socle du temple',(150,148,118),'lisse',500,force=.35,sale=.45); SOCLE2=b_('panneau du temple',(128,130,102),'lisse',500,force=.3,sale=.5); BAIE=mat('baie du temple',(66,54,44),.5,brosse=.3,sale=0); TEMPLE=b_('pierre du temple',(206,182,128),'lisse',500,force=.3,sale=.45); SIL=mat('silhouette',(34,32,40),.95,brosse=.15,sale=0); SIL2=mat('silhouette pale',(76,74,88),.95,brosse=.1,sale=0)
VILLE=[mat(f'ville{i}',c,.92,brosse=.28,sale=.3) for i,c in enumerate(((116,100,90),(96,86,82),(130,110,92),(92,94,104),(112,78,62)))]; VITRE=mat('vitre lointaine',(38,38,46),.3,brosse=.2,sale=0); LUMV=verre_allume('fenetre lointaine',(236,196,146),.16); LUMB=verre_allume('fenetre froide',(150,160,170),.08); LUMG=verre_allume('fenetre verte',(170,196,96),.16)
BL=lambda m,x,y,z,lx,ly,lz,rot=0:bt(m,x,y,z,lx,ly,lz,rot,CIEL)
def temple(x0,y,p=291,z0=262):
    """la Bourse : portique de six colonnes corinthiennes entre deux ailes à pilastre, soubassement lisse gris-vert, balcon, entablement gravé, fronton raide. x0 : axe du pilastre gauche, p : entraxe ; Y et p tirés du rapport des largeurs entre J018 et J037"""
    n=7; l=n*p; xc=x0+l/2; zb,hc=795,int(p*2.92); ze=zb+hc; X_=lambda i:x0+i*p; d=lambda i:0 if i in(0,n) else -70   # portique en avancée
    BL(SOCLE,xc,y+330,z0-60,l+150,560,zb-z0+60); BL(SOCLE,xc,y+290,z0-60,5.5*p,620,zb-z0+60); BL(BAIE,xc,y+320,zb,l-20,300,hc); BL(TEMPLE,xc,y+330,ze-10,l+40,560,40)
    for a,la,pr in((xc,l+190,44),(xc,5.5*p+50,-30)): BL(SOCLE,a,y+pr+4,z0,la-20,40,90); BL(SOCLE,a,y+pr,zb-52,la,60,18); BL(TEMPLE,a,y+pr,zb-34,la+16,70,34)
    for i in range(n):   # panneaux lisses du soubassement, portes basses au centre
        a=X_(i)+p/2; e=26 if i in(0,n-1) else -46
        if i in(2,3,4): BL(BAIE,a,y+e,z0,p*.62,10,300); [BL(SOCLE2,a+s*p*.36,y+e-6,z0,26,20,320) for s in(-1,1)]; BL(SOCLE2,a,y+e-6,z0+300,p*.82,22,30); BL(LUMV,a,y+e-6,z0+210,p*.5,4,70)
        else: BL(SOCLE2,a,y+e,z0+110,p*.72,8,zb-z0-210)
    BL(TEMPLE,xc,y-120,zb-56,p*3.1,110,26); BL(TEMPLE,xc,y-168,zb-30,p*3.1,12,60); [BL(SOCLE,xc+(j-1.5)*p,y-100,zb-110,30,80,56) for j in range(4)]   # balcon
    for i in range(5): BL(SOCLE,xc,y-110-i*34,z0-14,p*4.6+i*40,60,14+(4-i)*13)
    R0=.205*p
    for i in range(n+1):   # colonnes rondes, chapiteaux à deux rangs de feuilles et volutes
        cx_,cy_=X_(i),y+24+d(i); BL(TEMPLE,cx_,cy_,zb,2.5*R0,2.5*R0,26); BL(TEMPLE,cx_,cy_,ze-24,2.7*R0,2.7*R0,24)
        if i in(0,n): BL(TEMPLE,cx_,cy_+10,zb+26,2*R0,2*R0,hc-150); BL(TEMPLE,cx_,cy_+10,ze-134,2.25*R0,2.25*R0,16)
        k=24; q=R0; pr=[(q*1.2,26),(q*1.24,40),(q*1.06,54),(q,66),(q,hc*.36),(q*.87,hc-150),(q*1.0,hc-144),(q*1.0,hc-132),(q*.88,hc-126),(q*1.16,hc-88),(q*.96,hc-84),(q*1.24,hc-52),(q*1.05,hc-48),(q*1.42,hc-24)]; V=[]
        for r_,h in pr:
            for j in range(k): c=1 if h<hc-124 else (1.08 if j%4<2 else .92); V.append((cx_+r_*c*math.cos(2*math.pi*j/k),cy_+r_*c*math.sin(2*math.pi*j/k),zb+h))
        fa=[(j*k+a,j*k+(a+1)%k,(j+1)*k+(a+1)%k,(j+1)*k+a) for j in range(len(pr)-1) for a in range(k)]; CIEL.poly(TEMPLE,V,fa if i not in(0,n) else fa[7*k:])
        for sx in(-1,1): CACHE.append(cyl(cx_+sx*q*1.12,cy_-q*.95,ze-40,q*.27,30,TEMPLE,cote=10))
    for i in range(n): a=X_(i)+p/2; BL(FONCE,a,y+150,zb+hc*.5,p,14,16); [BL(FONCE,a+s*p*.17,y+152,zb,10,10,hc) for s in(-1,1)]
    def entab(xa,xb,av):
        for h,e,dd in((0,60,0),(60,10,10),(70,104,2),(174,18,16),(192,22,48),(214,30,74)): BL(TEMPLE,(xa+xb)/2,y+150-av/2-dd/2,ze+h,xb-xa+dd*2,330+av+dd,e)
        q=int((xb-xa)/46); [BL(TEMPLE,xa+(i+.5)*(xb-xa)/q,y-av-28,ze+178,22,26,16) for i in range(q)]
    entab(x0-.34*p,x0+l+.34*p,0); xa,xb=X_(1)-.36*p,X_(6)+.36*p; entab(xa,xb,72); zf=ze+244; w=(xb-xa)/2+74; hf=1.62*p; yf=y-84
    BL(TEMPLE,xc,y+230,zf,l+150,320,40); BL(SOCLE2,xc,y+260,zf+40,l,300,90)
    CIEL.poly(TEMPLE,[(xc-w+60,yf+20,zf),(xc+w-60,yf+20,zf),(xc,yf+20,zf+hf-50),(xc-w+60,y+300,zf),(xc+w-60,y+300,zf),(xc,y+300,zf+hf-50)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)])
    for s in(-1,1):   # rampants à trois ressauts
        for e_,la,h_,dz in((-50,120,34,30),(-30,100,30,0),(-12,80,30,-32)): poutre(TEMPLE,(xc+s*w,yf+e_+40,zf+10+dz),(xc+s*4,yf+e_+40,zf+hf+dz),la,h_,CIEL,(0,0,1))
    for i in range(11):   # figures du tympan
        a=(i-5)*p*.44; hh=(1-abs(a)/w)*hf*.55-20
        if hh>40: BL(TEMPLE,xc+a,yf+6,zf+4,46,30,hh*.72); BL(TEMPLE,xc+a+(i%2)*14,yf+4,zf+4+hh*.72,26,24,32); poutre(TEMPLE,(xc+a-30,yf+2,zf+hh*.6),(xc+a+34,yf+2,zf+hh*(.35+.1*(i%3))),14,14,CIEL)
    CACHE.append(lettres('NEW YORK STOCK EXCHANGE',xc,y-92,ze+122,92,mat('gravure',(44,35,27),.9,brosse=0),0,1,(.006,.96,1.10)))
    for i in range(n+1): spot(X_(i),y-560,zb+160,X_(i),y+30+d(i),zb+hc*.46,1050,(1,.82,.50),62,20)
    for s in(-1,0,1): spot(xc+s*700,y-800,zb+320,xc+s*500,y,zf+140,1600,(1,.83,.52),74,30)
    for a in(X_(2)-20,X_(5)+20): CACHE.extend([cyl(a,y-250,z0,16,150,BRAS,r2=10,cote=10),cyl(a,y-250,z0,30,40,SOCLE,cote=10),sphere(a,y-250,z0+182,34,LAMPE)]); lampe(a,y-290,z0+186,90,(1,.86,.62),30)   # réverbères à globe
temple(690,4650)
def immeuble_loin(x,y,lx,ly,tiers,m=0,pas=92,et=112,lum=.05,rot=0,vert=.0,ner=True,graine=0):
    """façade de pierre au loin : travées régulières entre pilastres, fenêtres jumelées, allèges, corniches ; tiers = [(échelle, sommet)…]"""
    q=random.Random(int(x*3+y*7)+graine); m=VILLE[m]; z0=20
    for f,z1 in tiers:
        a,b=lx*f,ly*f; P,u,v=rep(x,y,rot); BL(m,x,y,z0,a,b,z1-z0,rot); BL(m,x,y,z1-34,a+34,b+34,20,rot); BL(m,x,y,z1-14,a+54,b+54,22,rot); BL(m,x,y,z1+8,a+10,b+10,34,rot)
        for ax,s,la,pr in((0,-1,a,b),(0,1,a,b),(1,-1,b,a),(1,1,b,a)):
            w=(s*v[0],s*v[1]) if not ax else (s*u[0],s*u[1]); t=u if not ax else v; c=(x+w[0]*pr/2,y+w[1]*pr/2)
            if c[0]*w[0]+c[1]*w[1]>0: continue   # face tournée vers l'extérieur de la carte
            n=max(2,round((la-30)/pas)); d=(la-30)/n; Q=lambda o,z,l,h,mm,e:CIEL.poly(mm,[(c[0]+t[0]*(o+i)+w[0]*e,c[1]+t[1]*(o+i)+w[1]*e,z+j) for i,j in((-l/2,0),(l/2,0),(l/2,h),(-l/2,h))],[(0,1,2,3) if (t[0]*w[1]-t[1]*w[0])<0 else (3,2,1,0)]); r_=math.degrees(math.atan2(t[1],t[0]))
            if ner: [BL(m,c[0]+t[0]*(-la/2+15+i*d)+w[0]*5,c[1]+t[1]*(-la/2+15+i*d)+w[1]*5,z0,d*(.30 if i%2 else .22),14 if i%2 else 22,z1-z0-34,r_) for i in range(n+1)]
            base=max(z0,300); ne=max(1,int((z1-60-base)/et)); e_=(z1-60-base)/ne
            for k in range(ne):
                z=base+k*e_
                if k%6==5: BL(m,c[0]+w[0]*6,c[1]+w[1]*6,z-16,la,26,14,r_)
                for i in range(n):
                    o=-la/2+15+(i+.5)*d; L1=q.random()<lum; g_=(LUMG if q.random()<vert else LUMV if q.random()<.7 else LUMB) if L1 else VITRE
                    for s2 in(-1,1): Q(o+s2*d*.165,z+e_*.2,d*.27,e_*.62,g_,2)
                    Q(o,z+e_*.14,d*.66,e_*.05,m,9)
        z0=z1
def fleche_go(x,y,z,l,h,m=SIL2): CIEL.poly(m,[(x+a*l/2,y+b*l/2,z) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x,y,z+h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
def cathedrale(x,y,h,m,l=560,feu=True):
    """tour gothique bleutée au bout de la rue de l'est : contreforts, pinacles, lanterne éclairée (J084, J087)"""
    z=20
    for f,t in((1,.46),(.72,.72),(.46,.88)):
        a=l*f; z1=h*t; BL(m,x,y,z,a,a,z1-z)
        for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): BL(m,x+i*a/2,y+j*a/2,z,a*.17,a*.17,z1-z+40); fleche_go(x+i*a/2,y+j*a/2,z1+40,a*.2,h*.085,m)
        for i in(-.25,0,.25): BL(m,x-a/2,y+i*a,z,26,a*.05,z1-z+10); fleche_go(x-a/2,y+i*a,z1+10,a*.07,h*.035,m)
        for k in range(int((z1-z)/300)):
            for i in(-.125,.125,-.36,.36): BL(LUMB if (k+int(i*8))%3 else VITRE,x-a/2-3,y+i*a,z+80+k*300,6,a*.09,190)
        z=z1
    fleche_go(x,y,z,l*.40,h*.24,m)
    if feu: BL(LUMV,x-l*.23,y,h*.76,6,l*.2,h*.08); BL(LUMV,x-l*.36,y,h*.60,6,l*.14,h*.05)
# nord : tours à nervures à gauche de la Bourse, trouée bleue, grand immeuble quadrillé derrière elle (J018, J037, J044, J065)
def gaine(x,y,lx,ly,z0,z1,g,m=None):
    """haute gaine sombre : 0 nervures, 1 panneaux et cadres, 2 cage ouverte entre poteaux, 3 colonnes serrées"""
    m=m or (NERV,GAINE,NERV,GAINE)[g]; w=lx/2; ys=y-ly/2
    if g!=2: BL(m,x,y,z0,lx,ly,z1-z0)
    if g==0: [BL(NERV2,x-w+(i+.5)*lx/max(2,round(lx/34)),ys-8,z0,11,20,z1-z0) for i in range(max(2,round(lx/34)))]; [BL(NERV,x,ys-3,z,lx+8,14,16) for z in range(int(z0)+260,int(z1),420)]
    if g==1:
        [BL(NERV2,x+s*(w-8),ys-6,z0,18,18,z1-z0) for s in(-1,1)]
        for i,z in enumerate(range(int(z0),int(z1)-150,170)): BL(NERV2,x,ys-5,z,lx,14,13); BL((GAINE2,NERV,GAINE,GAINE2)[i%4],x,ys-2,z+22,lx-44,8,138)
    if g==2:
        [BL(NERV2,x+i*(w-9),y+j*(ly/2-9),z0,18,18,z1-z0) for i in(-1,1) for j in(-1,1)]
        for i,z in enumerate(range(int(z0),int(z1)-150,190)): BL(NERV2,x,ys+9,z,lx,14,14); BL(NERV2,x,y,z+4,lx-10,ly-10,8); poutre(NERV2,(x-w+10,ys+8,z+(0 if i%2 else 185)),(x+w-10,ys+8,z+(185 if i%2 else 0)),8,9,CIEL); (i%3==1) and BL(GAINE2,x,y+20,z+14,lx*.7,ly*.6,140)
    if g==3: [CACHE.append(cyl(x-w+(i+.5)*lx/k,ys-14,z0,lx/k*.34,z1-z0,NERV2 if i%2 else GAINE,cote=10)) for k in(max(2,round(lx/52)),) for i in range(k)]
    for s in(-1,1): BL(m,x+s*(w+4),y,z0+(z1-z0)*.62,10,ly*.5,22)
NERV=b_('fer sombre',(60,54,50),'metal',300); NERV2=b_('nervure',(82,72,62),'metal',300); GAINE=b_('gaine brune',(88,68,54),'lisse',300); GAINE2=b_('panneau de gaine',(112,84,66),'lisse',300)
for a in((-720,1790,150,120,hi,1750,1),(-560,1850,120,110,hi+400,2100,0),(-430,1790,110,110,hi+400,1900,2),(-640,2080,160,140,hi,2500,3),(-470,2150,150,130,hi,2350,1),(-560,2480,170,150,hi,2600,0),(-400,2500,130,130,hi,2900,1),(-262,2520,120,120,hi,2500,2),(-262,2660,130,60,hi,2700,3),(-128,2540,112,130,hi,1500,1),(-128,2600,100,90,1500,3000,2),(-14,2640,92,110,hi,2650,3),(92,2700,104,120,hi,1250,2),(92,2740,96,90,1250,3100,1),(30,2820,60,60,hi,2900,0),(-60,2960,520,80,hi,3300,0)): gaine(*a)
for z in(640,1010,1390):   # passerelles entre les cages, garde-corps, conduites
    BL(NERV2,-120,2470,z,560,60,14); [BL(NERV2,-120,2442,z+q,560,4,5) for q in(26,52)]; [BL(NERV2,-390+i*60,2442,z,4,4,54) for i in range(10)]
for x,r_ in((-196,13),(-176,7),(42,11),(150,16)): CACHE.append(cyl(x,2480,hi,r_,2400,GAINE,cote=10))
for x,y,z,tx,ty,tz,p in((-128,2300,900,-128,2560,1300,120),(92,2480,560,92,2680,900,90),(-262,2360,400,-262,2540,620,70),(-560,1700,900,-640,1790,1300,200)): spot(x,y,z,tx,ty,tz,p,(1,.80,.60),90,20)
for x,y,z in((-330,2440,820),(-196,2440,1120),(-70,2480,640),(40,2540,1240)): BL(LUMF,x,y,z,16,5,46)
immeuble_loin(-1500,3300,900,700,((1,1700),(.75,2300)),1); immeuble_loin(1750,6000,2500,700,((1,3500),(.45,4300)),1,150,170,.22); immeuble_loin(-300,5600,1100,700,((1,4300),(.7,5600)),0,110,140,.30); immeuble_loin(2700,3300,800,1000,((1,2100),(.7,2700)),1)
# est : la rue file entre deux rangs d'immeubles jusqu'à la cathédrale (J053, J071, J084, J087)
immeuble_loin(3420,1120,1000,1100,((1,1500),(.8,1850)),2); immeuble_loin(4650,1500,900,1300,((1,1900),(.7,2600)),0); immeuble_loin(3500,-1200,1100,1150,((1,1150),(.7,1500)),1,100,112,.16,0,.9); immeuble_loin(4800,-1500,1000,1200,((1,1700),(.7,2300)),3); immeuble_loin(5150,160,500,1300,((1,820),),2,84,130,.35)
cathedrale(6700,-60,4100,VILLE[3],820); immeuble_loin(6300,1500,900,900,((1,3000),(.78,4300),(.5,5200)),3,96,150,.05); BL(VILLE[3],5700,-760,20,400,760,560); immeuble_loin(6400,-1900,1000,900,((1,2600),(.7,3400)),3,110,140); immeuble_loin(3400,-2700,1100,900,((1,1400),(.7,1900)),1)
# sud : brique et pierre dans la brume brune, église au toit raide (J001, J106)
immeuble_loin(-2100,-3500,1200,800,((1,1200),),1); immeuble_loin(350,-3300,1300,700,((1,1500),(.7,1900)),4); immeuble_loin(1800,-3300,1200,800,((1,1500),(.7,2100)),1); immeuble_loin(-500,-5200,1100,800,((1,2300),(.7,3000)),1,110,140); immeuble_loin(900,-5200,900,800,((1,2600),(.7,3400)),3,110,140)
def eglise(x,y,h,m=SIL2,rot=0,l=1100,la=460):
    """nef au toit raide, clocher à flèche"""
    P,_,_=rep(x,y,rot); z=h*.26; BL(m,x,y,20,l,la,z,rot); q=[(*P(a,b),c) for a,b,c in((-l/2-20,-la/2-20,z),(l/2+20,-la/2-20,z),(l/2+20,la/2+20,z),(-l/2-20,la/2+20,z),(-l/2-20,0,z+la*.95),(l/2+20,0,z+la*.95))]; CIEL.poly(m,q,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)]); t=la*.5; p=P(-l/2,0); BL(m,*p,20,t,t,h*.58,rot); fleche_go(*p,h*.58,t*1.05,h*.42,m)
    for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): r_=P(-l/2+i*t/2,j*t/2); fleche_go(*r_,h*.58,t*.24,h*.12,m)
    for i in range(6): r_=P(-l/2+140+i*l/7,-la/2); BL(m,*r_,20,34,50,z,rot); fleche_go(*P(-l/2+140+i*l/7,-la/2-14),z,40,120,m)
    for i in range(5): BL(LUMV if i%2 else VITRE,*P(-l/2+220+i*l/7,-la/2-3),120,60,6,z*.5,rot)
eglise(-1560,-4800,3300,mat('silhouette brune',(60,50,48),.95,brosse=.15,sale=0),20)
# port : eau, coques, mâts, grues, entrepôts bas à toits rouges, collines, statue
EAU=mat('eau',(44,48,62),.12,.1,brosse=.15,sale=0); objet('eau',[(-14000,-9000,40),(-2392,-9000,40),(-2392,9000,40),(-14000,9000,40)],[(0,1,2,3)],EAU)
ROUGE=mat('toit rouge',(110,48,38),.9,brosse=.3,sale=0)
def voilier(x,y,rot,h=1700,m=None):
    """grand voilier à quai, en silhouette : coque relevée, trois mâts inclinés, vergues, haubans, voiles ferlées (J086, J090)"""
    m=m or SIL; P,_,_=rep(x,y,rot); l=h*.95; f=lambda a,b,z:(*P(a*l,b*l),z); C5=lambda k:[P(a*l,b*l*k) for a,b in((-.52,-.05),(-.30,-.085),(.25,-.085),(.55,0),(.25,.085),(-.30,.085),(-.52,.05))]; tronc(m,30,190,C5(.8),C5(1),CIEL); tronc(m,190,250,C5(1),C5(1.06),CIEL); poutre(m,f(.50,0,240),f(.86,0,430),16,16,CIEL)
    for a,g_ in((-.30,.82),(-.02,1.),(.27,.9)):
        s0,s1=Vector(f(a,0,240)),Vector(f(a-.05,0,h*g_)); poutre(m,s0,s0.lerp(s1,.55),30,30,CIEL); poutre(m,s0.lerp(s1,.5),s1,17,17,CIEL)
        for t,w,r_ in((.40,.21,4),(.62,.165,-5),(.82,.11,3)):
            c=s0.lerp(s1,t); q=[Vector((*P(0,s*w*l),0))-Vector((*P(0,0),0)) for s in(-1,1)]; up=Vector((0,0,w*l*math.sin(math.radians(r_)))); poutre(m,c+q[0]-up,c+q[1]+up,13,13,CIEL); poutre(m,c+q[0]*.9-up+Vector((0,0,-14)),c+q[1]*.9+up+Vector((0,0,-14)),24,20,CIEL)
            for s in q: poutre(m,c+s*.95+(up if s is q[1] else -up),c+(s1-s0)*.17,3.4,3.4,CIEL)
        for s in(-1,1): [poutre(m,f(a+d,s*.085,240),s0.lerp(s1,.60 if d else .97),4,4,CIEL) for d in(-.05,0,.05)]; [poutre(m,Vector(f(a-.05,s*.085,240)).lerp(s0.lerp(s1,.60),k/8),Vector(f(a+.05,s*.085,240)).lerp(s0.lerp(s1,.60),k/8),2.6,2.6,CIEL) for k in range(1,7)]
        poutre(m,s1,f(a+.34,0,300),3.4,3.4,CIEL)
def navire(x,y,rot,l=1500,m=None):
    m=m or SIL; P,_,_=rep(x,y,rot); b0=[P(a*l,b*l) for a,b in((-.5,-.05),(.40,-.06),(.54,0),(.40,.06),(-.5,.05))]; b1=[P(a*l,b*l) for a,b in((-.52,-.075),(.42,-.08),(.60,0),(.42,.08),(-.52,.075))]; tronc(m,30,330,b0,b1,CIEL); bt(m,*P(-.32*l,0),330,l*.2,l*.10,150,rot,CIEL); bt(m,*P(-.32*l,0),480,l*.13,l*.08,60,rot,CIEL)
    for i in range(6): bt(LUMV,*P(-.40*l+i*l*.032,-l*.052),380,14,4,22,rot,CIEL)
    CACHE.append(tour(*P(-.22*l,0),330,[(48,0),(44,330),(50,336),(50,350)],m,14))
    for a in(-.02,.18,.34):
        p=P(a*l,0); CACHE.append(tour(*p,330,[(13,0),(6,820)],m,8)); bt(m,*p,960,8,l*.10,8,rot,CIEL)
        for s in(-1,1): poutre(m,(*p,1120),(*P(a*l+s*l*.12,0),340),3,3,CIEL); poutre(m,(*p,1120),(*P(a*l,s*l*.07),340),3,3,CIEL); poutre(m,(*p,420),(*P(a*l+.10*l,s*.03*l),860),9,9,CIEL)
voilier(-3020,960,100,1900); voilier(-2820,-330,78,1500); voilier(-3300,-2050,60,1700,SIL2); navire(-3900,2100,60,2000,SIL2)
def grue_quai(x,y,rot,h=900,m=None):
    m=m or SIL; treillis(m,x,y,40,h,120,70,100,10,CIEL); P,_,_=rep(x,y,rot); bt(m,x,y,h,170,120,110,rot,CIEL)
    for s in(-20,20): poutre(m,(*P(40,s),h+40),(*P(720,s*.3),h+560),12,12,CIEL)
    for i in range(9): poutre(m,(*P(40+i*75,-20+i*2),h+40+i*57),(*P(40+(i+1)*75,20-i*2),h+40+(i+1)*57),6,6,CIEL)
    poutre(m,(*P(720,0),h+560),(*P(-60,0),h+190),4,4,CIEL); poutre(m,(*P(716,0),h+556),(*P(716,0),h+120),4,4,CIEL)
grue_quai(-2640,-1210,125,1250); grue_quai(-2700,1350,150,1300); grue_quai(-3900,-1500,20,1700,SIL2); grue_quai(-4200,300,160,1800,SIL2)
ROC=mat('masse sombre',(46,40,44),1,brosse=0,sale=0)
for x,y,r_,h_ in((-6300,-1450,1000,3000),):   # masse arrondie et bosselée, loin derrière le port : relèvements croisés de J020, J031, J043 et J090 : sa nature n'est pas lisible, forme seule
    o=tour(x,y,20,[(r_*a,h_*b) for a,b in((1.25,0),(1.2,.2),(1.12,.4),(1.06,.55),(.98,.68),(.88,.78),(.74,.87),(.56,.94),(.34,.98),(.01,1))],ROC,26); CACHE.append(o)
    for v_ in o.data.vertices: t=math.atan2(v_.co.y,v_.co.x); k_=1+.08*math.sin(3*t+1)+.05*math.sin(5*t+v_.co.z*.25)+R.uniform(-.015,.015); v_.co.x*=k_; v_.co.y*=k_*1.1
# tour à statue, loin derrière la gare (J031, J043)
for w_,z0_,z1_ in((620,20,1500),(470,1500,2050),(300,2050,2420),(180,2420,2620)): BL(SIL2,-4700,-2270,z0_,w_,w_,z1_-z0_,20)
CACHE.append(tour(-4700,-2270,2620,[(80,0),(95,120),(62,300),(78,400),(40,470),(44,540),(.1,600)],SIL2,12)); CIEL.boite(SIL2,(-4700,-2270,2620),(1,0,0),(0,1,0),(0,0,1),(-30,60,360),(30,110,760))
eglise(-1950,-2900,2950,mat('silhouette de l\'église',(50,44,48),.95,brosse=.15,sale=0),8,900,420)
for i,(x,y,r,h) in enumerate(((-5600,-300,900,760),(-5200,-1500,760,620),(-6400,1300,1200,900),(-7200,-900,1500,1000))): CACHE.append(sphere(x,y,20,r,SIL2 if i>1 else SIL,h/r,.05,4))
for i in range(12):
    y=-2600+i*430; x=-5000-(i*977%700); h=200+(i*61%170); BL(SIL if i%2 else ACIERF,x,y,30,520,340,h); CIEL.poly(ROUGE,[(x-280,y-190,30+h),(x+280,y-190,30+h),(x+280,y+190,30+h),(x-280,y+190,30+h),(x-280,y,h+170),(x+280,y,h+170)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)])
    for k in range(5): BL(LUMV,x+264,y-140+k*70,30+h*.45,6,26,44)
def fleche(x,y,l,h,m): BL(m,x,y,30,l,l,h*.45); CIEL.poly(m,[(x+a*l*.42,y+b*l*.42,h*.45+30) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x,y,h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
for a in((-6100,-2300,260,2100),(-5700,-3000,340,1700),(-6600,-500,240,2300),(-6000,2600,320,1900),(-4600,-3400,400,1800),(-3300,-3700,420,1700)): fleche(*a,SIL2)
def statue(x,y,h=1500):
    """statue au flambeau sur son haut socle, en silhouette"""
    m=SIL2; k=h/1500; BL(m,x,y,20,420*k,420*k,h*.22); BL(m,x,y,h*.22,250*k,250*k,h*.20); CACHE.append(tour(x,y,h*.42,[(q*k,h*z) for q,z in((92,0),(84,.18),(70,.30),(56,.38),(24,.42),(30,.46),(26,.50),(.1,.53))],m,14)); poutre(m,(x,y+50*k,h*.80),(x,y+100*k,h*1.02),32*k,32*k,CIEL); CACHE.append(tour(x,y+102*k,h*1.0,[(12*k,0),(32*k,16*k),(20*k,34*k),(26*k,60*k),(.1,110*k)],m,8)); [poutre(m,(x,y,h*.93),(x,y+56*k*math.sin(t),h*.93+56*k*math.cos(t)),8*k,8*k,CIEL) for t in(-1.2,-.8,-.4,0,.4,.8,1.2)]
statue(-5700,-3500,5300)
def hangar_port(x,y,l,p,zm,zf,rot):
    """long hangar sombre, grand comble, rive éclairée de rouge, flèches de faîtage"""
    P,_,_=rep(x,y,rot); BL(SIL3,x,y,20,l,p,zm-20,rot); q=[(*P(a,b),z) for a,b,z in((-l/2-60,-p/2-50,zm),(l/2+60,-p/2-50,zm),(l/2+60,p/2+50,zm),(-l/2-60,p/2+50,zm),(-l/2+80,0,zf),(l/2-80,0,zf))]; CIEL.poly(SIL3,q,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)])
    for b in(-1,1): poutre(RIVE,q[0 if b<0 else 3],q[1 if b<0 else 2],26,46,CIEL)
    for i in range(int(l/260)): a=-l/2+150+i*260; [BL(LUMV if (i+int(b))%3==0 else SIL,*P(a,b*(p/2+3)),zm*.42,90,6,zm*.24,rot) for b in(-1,1)]; [BL(SIL3,*P(a,b*p*.27),zm+(zf-zm)*.30,110,90,150,rot) for b in(-1,1)]
    for a in(-.32,.30): fleche_go(*P(a*l,0),zf-40,120,520,SIL3); BL(SIL3,*P(a*l,0),zf-160,130,130,150,rot)
SIL3=mat('hangar du port',(58,44,42),.95,brosse=.2,sale=0); RIVE=mat('rive rouge',(105,55,40),.9,0,.03,brosse=.3)
hangar_port(-2950,-2250,2300,760,1500,2300,52); hangar_port(-4500,-1300,1700,700,1250,1900,75); hangar_port(-3900,1250,1700,560,760,1200,95)
ORA2=mat('gaine orange',(200,96,40),.7,brosse=.2)
# ================================================================== fond de la rue sud : entrepôts de brique et de bois, coursives, passage ouvert (J057, J098, J106)
def entrepot_bois(x,y,lx,ly,zs,brique=250,avance=70,lot=None):
    """bas de brique, étages de planches entre poteaux et écharpes, coursives à garde-corps, toit à deux pans ; face au nord"""
    lot=lot or CIEL; yf=y+ly/2; zb=hi+brique; bt(BRIQUE2,x,y,20,lx,ly,zb-20,0,lot); bt(CLAIR,x,y,zb,lx+20,ly+20,16,0,lot); n=max(2,round(lx/150)); d=lx/n
    for i in range(n+1): a=x-lx/2+i*d; bt(BRIQUE2,a,yf+8,hi,34,18,brique,0,lot); bt(CLAIR,a,yf+8,zb-26,44,26,14,0,lot); bt(BOISF[0],a,yf+3,zb,18,16,zs[-1]-zb,0,lot); bt(BOISF[0],a,yf+avance,zb,14,14,zs[-1]-zb-40,0,lot)
    z=zb+16
    for k,z1 in enumerate(zs):
        bt(BOISF[1],x,y,z,lx-8,ly-8,z1-z,0,lot); bt(BOISF[0],x,yf+avance/2,z-6,lx+20,avance+14,12,0,lot); bt(BOIS[1],x,yf+avance,z+44,lx,6,8,0,lot); bt(BOIS[1],x,yf+avance,z+22,lx,5,5,0,lot)
        for i in range(n):
            a=x-lx/2+(i+.5)*d; q=round((z1-z)/30)
            if (i+k)%3: [bt(BOIS[(i+j)%4],a,yf-2,z+j*30,d-20,8,27,0,lot) for j in range(q)]
            else: bt(LUM if (i+k)%2 else VERRE,a,yf-3,z+50,d-50,6,(z1-z)*.5,0,lot); [bt(BOISF[2],a+(j-1.5)*(d-50)/3,yf,z+50,6,8,(z1-z)*.5,0,lot) for j in range(4)]; [bt(BOISF[2],a,yf,z+50+h*(z1-z)*.5,d-44,8,7,0,lot) for h in(0,.5,1)]
            c=1 if (i+k)%2 else -1; poutre(BOISF[0],(a-c*d*.46,yf+8,z+8),(a+c*d*.46,yf+8,z1-14),7,14,lot); poutre(BOISF[0],(a-d*.45,yf+avance,z1-60),(a-d*.2,yf+avance,z1-14),8,9,lot)
        z=z1
    w=lx/2+40; lot.poly(TOIT,[(x-w,yf+avance+20,z),(x+w,yf+avance+20,z),(x+w,y,z+ly*.42),(x-w,y,z+ly*.42),(x+w,y-ly/2,z),(x-w,y-ly/2,z)],[(0,1,2,3),(3,2,4,5)]); [lot.poly(BOISF[1],[(x+s*(w-30),yf,z),(x+s*(w-30),y,z+ly*.38),(x+s*(w-30),y-ly/2,z)],[(0,1,2) if s>0 else (2,1,0)]) for s in(-1,1)]
def projecteur(x,y,z,tx,ty,tz,p=260,lot=None):
    """projecteur carré d'entrepôt, vitre ambrée tournée vers la rue"""
    u=Vector((tx-x,ty-y,tz-z)).normalized(); poutre(BRAS,Vector((x,y,z))-u*26,Vector((x,y,z)),52,36,lot or CIEL); poutre(LAMPEA,Vector((x,y,z)),Vector((x,y,z))+u*2.5,42,27,lot or CIEL); spot(x+u.x*8,y+u.y*8,z+u.z*8,tx,ty,tz,p,CHAUD,100,12)
def halle_bois(x,y,lx,ly,zm,zf,nb=4,porte=0,q=0):
    """halle de bois à pignon tourné vers la rue : grands panneaux entre poteaux et écharpes, rive débordante, porte sombre"""
    yf=y+ly/2; w=lx/2; W=[PANB[(q+i)%3] for i in range(3)]; BL(W[0],x,y,20,lx,ly,zm-20); CIEL.poly(W[1],[(x-w,yf,zm),(x+w,yf,zm),(x,yf,zf),(x-w,y-ly/2,zm),(x+w,y-ly/2,zm),(x,y-ly/2,zf)],[(1,0,2),(3,4,5)])
    for s_ in(-1,1): CIEL.poly(TOIT,[(x+s_*(w+50),yf+90,zm-(zf-zm)*50/w),(x,yf+90,zf+14),(x,y-ly/2,zf+14),(x+s_*(w+50),y-ly/2,zm-(zf-zm)*50/w)],[(0,1,2,3) if s_>0 else (3,2,1,0)]); poutre(BOISF[0],(x+s_*(w+50),yf+84,zm-(zf-zm)*50/w-14),(x,yf+84,zf),16,30,CIEL)
    d=lx/nb; hz=lambda a:zm+(zf-zm)*(1-abs(a-x)/w)
    for i in range(nb+1): a=x-w+i*d; BL(BOISF[1],a,yf+10,hi,24,24,hz(min(x+w-2,max(x-w+2,a)))-hi-10)
    zs=[hi+230+(zm-hi-230)*k/2 for k in range(3)]
    for k,z in enumerate(zs): BL(BOISF[1],x,yf+9,z-12,lx,18,26)
    for i in range(nb):
        a,b_x=x-w+i*d+12,x-w+(i+1)*d-12
        for k in range(2):
            BL(W[(i*2+k)%3],(a+b_x)/2,yf+2,zs[k]+14,d-24,6,zs[k+1]-zs[k]-26)
            if (i+k)%2==0: p,g_=(a,b_x) if i<nb/2 else (b_x,a); poutre(BOISF[1],(p,yf+12,zs[k]+14),(g_,yf+12,zs[k+1]-12),10,20,CIEL)
        p,g_=(a,b_x) if i<nb/2 else (b_x,a); poutre(BOISF[1],(p,yf+12,zm+12),(g_,yf+12,hz(g_)-26),10,18,CIEL)
    if porte: BL(NOIR,x+porte[0],yf+5,hi,porte[1],8,porte[2]); [BL(CLAIR,x+porte[0]+s_*(porte[1]/2+8),yf+10,hi,20,22,porte[2]+10) for s_ in(-1,1)]; BL(BOISF[0],x+porte[0],yf+12,hi+porte[2],porte[1]+50,26,26)
PANB=[b_(f'panneau de halle{i}',c,'lisse',300) for i,c in enumerate(((100,74,59),(88,65,52),(112,84,66)))]
halle_bois(-610,-3360,420,560,820,1240,3,(-60,170,170)); halle_bois(-1660,-2960,640,560,980,1330,3,(60,160,150),1); halle_bois(-250,-2860,560,460,1120,1420,3,0,2)
for a in((-330,-3900,520,420,2500,0),(-1800,-3700,620,420,2300,2)): BL(PANB[a[5]],*a[:2],20,*a[2:4],a[4]-20); [BL(BOISF[1],a[0]-a[2]/2+i*a[2]/5,a[1]+a[3]/2+6,20,26,16,a[4]-20) for i in range(6)]; [BL(BOISF[1],a[0],a[1]+a[3]/2+6,z,a[2],16,26) for z in range(500,a[4],420)]
for i in range(4): BL(BOISF[i%2],-1270+i*16,-2690+i*22,hi+330+i*3,340,18,14)   # auvent
BL(PANB[2],-560,-2590,hi+380,150,120,110); BL(LUMF,-560,-2528,hi+410,60,4,56); [BL(FONCE,-560+k*20,-2526,hi+410,4,4,56) for k in(-1,0,1)]
projecteur(-690,-2640,860,-960,-2150,hi,420)
BL(ACIERF,-1040,-2780,730,640,76,14); [BL(BOIS[1],-1040,-2780+s_*36,790,640,5,6) for s_ in(-1,1)]; [poutre(ACIERF,(-1350+i*80,-2742,734),(-1270+i*80,-2742,790) if i%2 else (-1350+i*80,-2742,790),6,8,CIEL) for i in range(8)]; [poutre(ACIERF,(-1350+i*80,-2742,790),(-1270+i*80,-2742,734),5,7,CIEL) for i in range(0,8,2)]; [BL(ACIERF,a_,-2780,20,16,60,712) for a_ in(-1330,-750)]
poutre(PANB[1],(-1420,-2700,hi+70),(-1010,-2700,770),92,120,CIEL); poutre(TOIT,(-1430,-2700,hi+142),(-1000,-2700,842),116,14,CIEL); [poutre(BOISF[0],(-1410+i*82,-2652,hi+36+i*92),(-1410+i*82,-2652,hi+142+i*92),10,8,CIEL) for i in range(6)]
fumee_=mat('cheminée lointaine',(52,44,46),.95,brosse=.15,sale=0); CACHE.append(tour(-1010,-6200,20,[(150,0),(110,2600),(135,2620),(135,2700),(105,2710)],fumee_,16)); [fleche(*a,fumee_) for a in((-1330,-6900,420,3400),(-760,-7200,360,3000),(-1130,-8200,520,4300))]
with dans_ciel(): lampe(-1010,-2700,430,30,CHAUD,60); lampe(-900,-2560,900,60,(1,.72,.5),200)
# ================================================================== menus débris : éclats de planches, gravats, papiers, cordages, le long des murs et autour des piles (J005, J018, J083, J098)
def debris(x0,x1,y0,y1,n,z=None,sauf=lambda x,y:False):
    q=random.Random(int(x0*3+y0*7)); k=0; n=round(n*.5)
    while k<n:
        k+=1; x,y=q.uniform(x0,x1),q.uniform(y0,y1); h=sol(x,y) if z is None else z; t=q.random(); r_=q.uniform(0,180)
        if sauf(x,y) or max(abs(sol(x+a,y+b)-h) for a,b in((18,0),(-18,0),(0,18),(0,-18)))>6: continue
        if t<.34: bt(q.choice(BOISF),x,y,h+.5,q.uniform(26,80),q.uniform(7,15),q.uniform(2.5,4.5),r_,None,q.uniform(-1.5,3),1)
        elif t<.72:
            for _ in range(q.randrange(2,6)): e=q.uniform(3,10); bt(q.choice((PIERRE,BRIQUE,MUR,BOISF[0])),x+q.gauss(0,16),y+q.gauss(0,16),h-1,e*1.5,e,e*.8,q.uniform(0,180),None,q.uniform(-14,14))
        elif t<.86: bt(SALI,x,y,h+.8,q.uniform(12,20),q.uniform(9,14),.5,r_,None,q.uniform(-2,3))
        elif t<.0: tube([(x+(15+i*.25)*math.cos(i*.5),y+(15+i*.25)*math.sin(i*.5),h+2+i*.12) for i in range(26)],1.9,CORDE)
        elif t<.94: [bt(q.choice(BOIS+BOISF),x+q.uniform(-10,10),y+q.uniform(-10,10),h+j*4,q.uniform(50,110),q.uniform(9,16),4,r_+q.uniform(-22,22)) for j in range(q.randrange(2,5))]
        
SALI=mat('papier au sol',(150,132,106),.95,brosse=.3); CORDE=b_('corde',(112,88,60),'toile')
for a in((-1100,-960,100,450,16),(-900,-800,120,440,10),(-320,740,1010,1130,20),(660,745,560,1120,22),(780,850,-560,300,18),(-960,-880,-740,-120,14),(-60,470,-770,-700,16),(100,430,-690,-560,12),(-620,-240,-120,-90,10),(180,460,120,420,8),(-740,-420,560,720,8)): debris(*a)
for a in((-290,-150,1300,2300,30),(60,460,1290,1760,26),(560,730,1300,2500,24),(-280,740,2150,2650,26),(-1290,-1180,-2300,-1180,26),(-900,-570,-1900,-1060,20),(-560,-490,-2300,-1700,10),(-470,-110,-1790,-1100,24),(-1280,-1140,-1000,780,30),(-1900,-1340,-700,740,40),(-1480,-1130,820,1300,16),(500,1180,-1480,-960,26)): debris(*a)
# ================================================================== toits et façades : cheminées, verrières, citernes, descentes d'eau
def cheminee(x,y,z,l=46,p=30,h=80):
    """souche de brique et ses deux mitrons"""
    bt(BRIQUE2,x,y,z-4,l,p,h); bt(CORN,x,y,z+h-10,l+8,p+8,8); [tour(x+(i-.5)*l*.45,y,z+h-3,[(7,0),(6,14),(8,16),(8,20)],BRIQUE,10) for i in(0,1)]
def lanterneau(x,y,z,l,p,rot=0):
    """verrière de toit à deux pans"""
    P,_,_=rep(x,y,rot); bt(CORN,x,y,z-2,l,p,16,rot)
    for s in(-1,1): plaque(VERRE,[(*P(-l/2+4,s*p*.44),z+14),(*P(l/2-4,s*p*.44),z+14),(*P(l/2-4,0),z+42),(*P(-l/2+4,0),z+42)],2,(0,0,1)); [poutre(FONCE,(*P(-l/2+4+(l-8)*i/6,s*p*.44),z+17),(*P(-l/2+4+(l-8)*i/6,0),z+45),4,4) for i in range(7)]
    poutre(FONCE,(*P(-l/2,0),z+45),(*P(l/2,0),z+45),6,6)
def citerne(x,y,z,r=58,h=110,lot=None):
    """réservoir d'eau en bois sur quatre pieds"""
    for a in range(4): bt(ACIERF,x+r*.62*(1 if a%2 else -1),y+r*.62*(1 if a>1 else -1),z-4,9,9,84,0,lot)
    bt(ACIERF,x,y,z+76,r*1.6,r*1.6,8,0,lot); tour(x,y,z+84,[(r,0),(r*.96,h)],BOIS[1],22); [tour(x,y,z+84+q*h,[(r+.6,0),(r+2,1),(r+2,5),(r+.6,6)],FER,22) for q in(.08,.35,.62,.9)]; tour(x,y,z+84+h,[(r+8,0),(r+8,4),(r*.5,30),(7,50),(7,60),(.1,62)],b_('cuivre rouillé',(140,66,44),'metal'),22); poutre(FER,(x-r*.62,y-r*.62,z),(x+r*.62,y-r*.62,z+76),4,4,lot); poutre(FER,(x+r*.62,y-r*.62,z),(x+r*.62,y+r*.62,z+76),4,4,lot)
def extracteur(x,y,z): tour(x,y,z-2,[(11,0),(11,30),(20,34),(20,48),(12,58),(.1,62)],TOLE,12)
RT=lambda z:z-26
def gaine_toit(p,r=22,z=0,m=None):
    """grosse gaine de ventilation coudée, à colliers (vue de dessus)"""
    m=m or TOLE; q=[(a,b,z+r+4+(c if len(t)>2 else 0)) for t in p for a,b,c in((*t,0)[:3],)]; tube(q,r,m); [sphere(*v,r*1.12,m) for v in q[1:-1]]
    for a,b in zip(q,q[1:]):
        a,b=Vector(a),Vector(b); n=max(1,int((b-a).length/90))
        for i in range(n+1): c=a.lerp(b,i/n); w=(b-a).normalized(); poutre(m,c-w*4,c+w*4,r*1.9,r*1.9)
def fumee(x,y,z,h=150,r=24): bt(CORN,x,y,z-3,r*2.8,r*2.8,16); tour(x,y,z+12,[(r,0),(r*.92,h*.5),(r*.86,h-26),(r*1.12,h-22),(r*1.12,h-12),(r*.9,h-8),(r*.9,h),(r*.66,h),(r*.66,h-14)],ACIERF,16)
for a in((-2650,2350,874),(-2650,2200,874),(-2500,2420,874),(-1700,1800,874),(1420,640,934),(-1400,-2400,498),(-2650,-840,674),(660,-2100,1218),(1090,-1010,562)): fumee(*a)
for p,z in(([(-1600,1000),(-1600,1360),(-1840,1360),(-1840,1500)],874),([(1300,1160),(1640,1160),(1640,1020)],934),([(-2050,-900),(-2050,-840),(-1740,-840)],674),([(400,-2000),(780,-2000),(780,-2180)],1218),([(1010,-1180),(1010,-1420)],562),([(2160,900),(2160,1080),(2400,1080)],554),([(-1980,-1700),(-1980,-2100),(-1880,-2100)],494)): gaine_toit(p,20,z)
def _toit_docks():
    av=set(bpy.data.objects); n=len(FINI.d); citerne(372,-1010,hi+236,60,104,CIEL2); [bt(ACIERF,372+a,-1010,hi+236,14,170,12,0,CIEL2) for a in(-50,50)]; [bt(ACIERF,372,-1010+a,hi+246,170,14,12,0,CIEL2) for a in(-50,50)]; bt(TOIT,190,-1290,hi+236,180,140,74,0,CIEL2); bt(CORN,190,-1290,hi+308,196,156,9,0,CIEL2); bt(BOISF[1],190,-1217,hi+238,40,4,58,0,CIEL2); HAUT.extend(o for o in bpy.data.objects if o not in av)
CIEL2=Lot(); _toit_docks()
for x,y,z in((-1700,1100,900),(-2300,1900,900),(1000,1200,960),(1600,700,960),(2300,700,580),(1000,-1420,588),(-1900,-880,700),(-2500,-880,700),(300,-2080,1244),(-240,-2230,1260),(2150,1200,580)): cheminee(x,y,RT(z))
for x,y,z,l,p,r_ in((-2100,1300,900,300,130,0),(-2100,1700,900,300,130,0),(1280,760,960,260,120,0),(2260,1000,580,200,110,90),(1080,-1130,588,200,100,90),(-2200,-880,700,300,100,0),(600,-2200,1244,240,110,0),(1000,960,960,150,90,90)): lanterneau(x,y,RT(z),l,p,r_)
citerne(1520,900,RT(960)); citerne(-1720,2200,RT(900)); citerne(1130,-1360,RT(588),46,84)
for x,y,z in((900,700,960),(1180,1000,960),(-1650,900,900),(-1650,1500,900),(-1990,2300,900),(2400,1250,580),(960,-1250,588),(450,-1980,1244),(-1700,-860,700),(-180,-1900,1260)): extracteur(x,y,RT(z))
with dans_ciel():
    for y in(-2230,-1500,-1200): lanterneau(-1800,y,984,260,110,90)
    extracteur(60,-900,ZD-26); extracteur(330,-1300,ZD-26); citerne(740,-1330,ZD-26); boite(330,-1260,ZD-26,240,210,80,TOIT); boite(30,-1420,ZD-26,130,90,30,NOIR)
    bt(BOIS[1],872,1948,890,13,13,330); [bt(BOIS[1],872,1948,z,110,7,9,20) for z in(1150,1110)]; [bt(CORN,*rep(872,1948,20)[0](a,0),z+9,5,5,9,20) for a in(-48,-26,26,48) for z in(1150,1110)]; tube([(872,1941,900),(868,1938,1000),(873,1940,1100)],1.5,ORA2)
def descente(x,y,z0,z1,rot):
    """descente d'eau en fonte et ses colliers"""
    P,_,_=rep(x,y,rot); q=P(7,0); (CACHE.append if z1>1000 else (lambda o:o))(cyl(*q,z0,5,z1-z0,FER,cote=8)); [bt(FER,*q,z,14,14,5,rot) for z in range(int(z0)+20,int(min(z1,900)),150)]
for a in((790,1348,hi,930,180),(872,-1010,hi,560,180),(-474,-2300,hi,1200,180),(-136,-1840,hi,1200,0),(172,-1850,hi,1200,90),(982,-1850,hi,1200,90),(-802,1700,hi,620,0),(-84,-1066,hi,880,180),(1750,532,hi,930,-90),(2030,528,hi,560,-90)): descente(*a)
# fils électriques au-dessus des rues
for a,b,f in(((-474,-1900,720),(-1300,-1940,700),60),((-474,-2200,760),(-1300,-2230,720),70),((746,1960,860),(-304,1980,800),80),((746,1900,840),(-304,1900,780),90),((-84,-1480,760),(-1300,-1500,740),110)): CACHE.append(tube([tuple(p+(q-p)*t/14-(f*4*(t/14)*(1-t/14) if i==2 else 0) for i,(p,q) in enumerate(zip(a,b))) for t in range(15)],1.3,NOIR))
# ================================================================== éclairage : lampes visibles et leurs nappes
FX=[]
def rasante(x,y,z,rot,p=60,l=70,angle=95,vise=260,cone=True):
    """réflecteur au bout d'une potence, qui lave un mur de haut en bas"""
    P,_,_=rep(x,y,rot); poutre(BRAS,(x,y,z),(*P(l,0),z+10),4,4,CIEL if z>520 else None); a=P(l,0); o=[tour(*a,z-8,[(15,0),(13,6),(5,16),(3,22)],BRAS,12),tour(*a,z-11,[(.1,0),(7,3),(6,6)],AMPOULE,10)]
    if z>520: CACHE.extend(o)
    s_=spot(*a,z-12,*P(l*.25,0),z-vise,p*1.15,CHAUD,min(165,angle*1.4),22); s_.data.spot_blend=1
    if cone: FX.append(((*a,z-10),(*P(l*.55,0),z-vise*1.15),14,vise*.60))
rasante(790,1190,940,180,240,80,74,420); spot(560,820,1240,790,860,760,1000,(1,.68,.40),78,40); spot(1200,440,900,1180,532,560,120,CHAUD,90,12)
with dans_ciel():   # cônes à mi-hauteur sur ces murs sombres
    for i,a in enumerate(((-2350,758,930,-90),(-1640,758,900,-90),(-980,1718,1080,-90),(2698,-900,900,180))): rasante(*a,200,80,100,420,cone=i%2==1)
for x,z in((40,980),(640,960),(40,680)): rasante(x,-784,z,90,300,60,95,330,cone=z==680)
for a in((-860,-1420,980,-800,-1520,hi,520,75),(-930,-1500,720,-470,-1480,470,420,80),(-860,-1760,1240,-474,-2060,820,900,85),(-420,-1380,1300,-300,-1830,900,500,80),(-1010,-2060,760,-470,-1960,430,150,75),(-900,-2700,980,-820,-3250,380,650,80),(-700,-900,860,-430,-1180,520,220,70)): spot(*a[:7],CHAUD,a[7],26)   # nappes de la rue sud (J098, J106, J118)
rasante(-84,-1180,800,180,120,70,95,300)
for a in range(4):   # sur la corniche de la pile, tournées vers le bas du massif et vers le pylône
    p,q=Vector(B1[a]),Vector(B1[(a+1)%4]); n=(q-p).normalized(); r=math.degrees(math.atan2(-n.x,n.y)); c=(p+q)/2
    m_=c+n*(190 if a==0 else 0); o=rep(*m_,r)[0]; rasante(*o(38,0),ZC-14,r,40,60,125,150,cone=a%2==1)
    spot(*rep(*c,r)[0](56,0),1150,c.x*.9+CP.x*.1,c.y*.9+CP.y*.1,ZC+20,250,CHAUD,76,14); spot(*rep(*c,r)[0](30,0),ZC+30,c.x*.9+CP.x*.1,c.y*.9+CP.y*.1,ZC+420,60,CHAUD,80,12); bt(BRAS,*rep(*c,r)[0](24,0),ZC+4,26,18,22,r); bt(LAMPE,*rep(*c,r)[0](22,0),ZC+26,18,12,2,r)
    for s,f in((p,1),(q,-1)): spot(*rep(*(s+n*f*110),r)[0](20,0),ZC+30,s.x*.8+CP.x*.2,s.y*.8+CP.y*.2,ZC+300,36,CHAUD,70,12)
for x in(-900,-600,-340): suspendue(x,-7,308,24,34)
for x,y,r in((-1100,-900,0),(-1240,-1880,0),(-640,-2300,180),(-1380,560,0),(-1400,-560,0),(-2200,240,0),(-2200,-300,0),(-900,1700,-90),(100,2300,180),(640,-1180,0),(640,-900,180)): lampadaire(x,y,sol(x,y),r)
for y in(-1960,-2180): applique(-490,y,hi+345,180,34)
applique(-330,-1826,hi+190,90,34)
for x in(300,700): applique(x,-1850,hi+206,90,34)
for x in(980,): applique(x,-1508,hi+176,-90,26)
for y in(-960,-1300): applique(872,y,hi+182,180,34)
for y,p_ in((1760,12),(2170,40)): applique(-304,y,hi+206,0,p_)
applique(-960,1644,hi+200,-90,34)
applique(746,1920,hi+190,180,40); applique(746,1546,hi+200,180,34); applique(790,1390,hi+190,180,30)
applique(40,-1494,hi+180,-90,30)
for a in((-60,-1000),(200,-960),(330,-1320),(60,-1330)): suspendue(*a,hi+150,60,46)
lampe(-1222,-460,lo+84,26,(.55,.76,1),20); spot(-690,900,410,-700,860,lo,60,CHAUD,110,14)
spot(260,1700,1150,260,1760,hi,480,(1,.70,.44),110,60)
# lueurs vertes du quartier au sud-est, bleues au nord (J096, J004, J086)
for x,y,z,p,c in((1560,-1960,420,150,(.6,1,.42)),(1790,-1000,360,60,(.6,1,.42)),(300,3300,900,300,(.80,.80,.92)),(700,3000,1000,120,(.72,.76,1)),(-1900,1000,1300,1200,(.5,.62,1))):
    with dans_ciel(): lampe(x,y,z,p,c,120)
# faisceaux dans la brume du soir : cônes translucides sous les réflecteurs
def matiere_faisceau():
    # faces vues du dehors seulement : pas de voile quand la caméra est dans le cône
    m=bpy.data.materials.new('faisceau'); m.use_nodes=True; N=_c._N(m); t=N.t; t.nodes.remove(t.nodes['Principled BSDF']); a=N.n('ShaderNodeBsdfTransparent'); e=N.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.62,.36,1); e.inputs[1].default_value=1.1; x=N.n('ShaderNodeMixShader'); f=N.n('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; v=N.n('ShaderNodeVertexColor'); v.layer_name='force'; g=N.math('MULTIPLY',N.math('POWER',N.math('SUBTRACT',1.0,f.outputs[1]),3.4),v.outputs[0])
    lp=N.n('ShaderNodeLightPath'); ge=N.n('ShaderNodeNewGeometry'); N.ln(N.math('MULTIPLY',N.math('MULTIPLY',N.math('MULTIPLY',g,.075),lp.outputs[0]),N.math('SUBTRACT',1.0,ge.outputs[6])),x.inputs[0]); N.ln(a.outputs[0],x.inputs[1]); N.ln(e.outputs[0],x.inputs[2]); N.ln(x.outputs[0],t.nodes['Material Output'].inputs[0]); return m
FAIS=matiere_faisceau(); RAIS=FAIS.copy(); RAIS.name='rai bleu'; [(setattr(q.inputs[0],'default_value',(.74,.78,.90,1)),setattr(q.inputs[1],'default_value',.55)) for q in RAIS.node_tree.nodes if q.type=='EMISSION']; [setattr(q.inputs[1],'default_value',5.5) for q in RAIS.node_tree.nodes if q.type=='MATH' and q.operation=='POWER']
def faisceau(p,q,r0,r1,m=None):
    """cône ouvert de p vers q, dense en haut et éteint en bas"""
    p,q=Vector(p),Vector(q); w=(q-p).normalized(); u=w.cross(Vector((.3,1,.1))).normalized(); v=w.cross(u); n,k=28,10; V=[tuple(p+(q-p)*(j/k)+(u*math.cos(6.2832*i/n)+v*math.sin(6.2832*i/n))*(r0+(r1-r0)*j/k)) for j in range(k+1) for i in range(n)]
    o=objet('faisceau',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)],m or FAIS); o.data.shade_smooth(); c=o.data.color_attributes.new('force','FLOAT_COLOR','POINT'); c.data.foreach_set('color',[z for j in range(k+1) for i in range(n) for z in(((1-j/k)**1.6 if m is not RAIS else min(1,j/k*2.6)*(1-j/k)**.8*1.3),)*3+(1,)]); CACHE.append(o)
    for a in('visible_shadow','visible_diffuse','visible_glossy'): setattr(o,a,False)
for a in FX: faisceau(*a)
for x,y,dx,r_ in((330,2500,-60,90),(520,2750,-90,130),(640,2150,-50,60),(900,3000,-120,150),(120,2350,-70,70),(-60,2250,-60,50)): faisceau((x,y,2100),(x+dx,y-120,hi),r_*.75,r_*1.5,RAIS)
# ================================================================== statues dorées : positions exactes des données publiques de la carte (repère de la lane)
OR_ST=mat('statue doree',(235,180,90),.45,.3,.6,brosse=.2,sale=0)
def vase(x,y,z): tour(x,y,z,[(9,0),(10,4),(5,8),(6,12),(11,20),(12,27),(9,33),(6,36),(8,39),(8,42)],OR_ST,16)
for a in((-1473,-2256,256),(-1105,-224,291.7),(-1105,224,290.7),(-206,2178,270.4),(303,0,407.3),(1023,1144,256),(1119,-1904,256),(2171,-2304,256),(2207,2368,256),(2279,-912,256),(2583,2040,256),(2511,1152,573.9)): vase(*a)
for y in(-224,224): bt(BOIS[1],-1112,y,278,60,34,13)   # console de bois sous les deux statues du quai (supposée : le bord du quai est 25 unités trop à l'ouest)
STAT_H=((1487,-2040,260),(1935,-1136,493),(2015,1488,260),(2415,-832,260))
# ================================================================== la nuit vue de haut : lune froide sur les toits, flaques chaudes dans les rues (yellowlane.jpg)
AMB.update(expo_haut=1.18,soleil_haut=.62,ambiance_haut=.17); LUNE=(172,186,216)
NU=Lot(); avant=set(bpy.data.objects); AMBRE=(1,.60,.26); ACIDE=(.62,1,.30); BLEUTE=(.55,.72,1)
def lueur(nom,c,e): m=mat(nom,c,.5,0,e,brosse=0,sale=0); return m
OR_=lueur('nuit ambre',(255,152,66),.9); OR2=lueur('nuit ambre doux',(255,180,100),1.0); OR3=lueur('nuit verriere',(255,150,62),.5); OR4=lueur('nuit verriere sourde',(230,120,50),.22); VE_=lueur('nuit verte',(170,255,120),1.8); BL_=lueur('nuit bleue',(130,160,200),.05); EAUN=mat('eau de nuit',(24,36,44),.12,.1,brosse=.25,sale=0)
PIEDN=mat('poteau de nuit',(46,42,46),.6,.3,brosse=.1,sale=0)
def reverbere(x,y,p=95,c=AMBRE,m=OR_,h=185,mat_=False):
    """flaque sous un lampadaire, et le point brillant de sa lampe ; mat_ : poteau à deux bras et à deux têtes, pour les flaques loin des murs"""
    if mat_:
        z=sol(x,y); r=(int(x*7+y)%4)*45; bt(PIEDN,x,y,z,30,30,9,r,NU); bt(PIEDN,x,y,z,9,9,262,r,NU); bt(PIEDN,x,y,z+258,96,6,7,r,NU); P=rep(x,y,r)[0]; [(bt(PIEDN,*P(s*50,0),z+258,24,18,6,r,NU),bt(OR_,*P(s*50,0),z+265,11,9,2,r,NU)) for s in(-1,1)]; m=None
    z=sol(x,y); d=bpy.data.lights.new('r','AREA'); d.shape='DISK'; d.size=.3; large=mat_ and x>900; d.spread=math.radians(158 if large else 125); d.energy=p*(.54 if large else .27); d.color=c; o=bpy.data.objects.new('r',d); o.location=(x*K,y*K,(z+h)*K); bpy.context.scene.collection.objects.link(o); q=[(x+7*math.cos(t*.785),y+7*math.sin(t*.785),z+268) for t in range(8)]; m and NU.poly(m,q,[tuple(range(8))])
def vitrine(x,y,rot,l=110,p=55,c=AMBRE,m=OR2,z=None,av=9):
    """fenêtre éclairée au pied d'un mur : filet lumineux et lumière qui déborde sur le trottoir ; rot = vers la rue"""
    P,_,_=rep(x,y,rot); z=sol(*P(40,0)) if z is None else z; bt(m,*P(av/2,0),z+96,av,l,3,rot,NU); d=bpy.data.lights.new('v','AREA'); d.shape='RECTANGLE'; d.size=l*K; d.size_y=60*K; d.energy=p*.62; d.color=c; o=bpy.data.objects.new('v',d); a=P(av+6,0); b=P(av+130,0); o.location=(a[0]*K,a[1]*K,(z+92)*K); o.rotation_euler=(Vector((*b,z))-Vector((*a,z+92))).to_track_quat('-Z','X').to_euler(); bpy.context.scene.collection.objects.link(o)
# les lampadaires des rues, ceux du chantier et des coins sombres
for a in((-1054,-900),(-1194,-1880),(-686,-2300),(-1334,560),(-1354,-560),(-2154,240),(-2154,-300),(-900,1654),(146,2300),(594,-1180),(686,-900)): reverbere(*a)
for a in((-560,1500,110),(-160,1900,80),(640,1560,90),(1130,300,80),(1760,330,90),(2380,-200,110),(1500,-575,80),(1420,-980,110),(1800,-1620,100),(600,-1530,100),(60,-1660,70),(1890,1360,90),(1560,1560,90),(1900,2240,90),(2440,2240,60),(-1420,1420,70),(-1420,2150,70),(2380,-1500,110),(1250,-1700,70),(2330,-2060,120),(1900,-1460,80)): reverbere(*a,mat_=True)
for a in((560,1230,80),(-80,1190,60),(330,420,95),(-250,-420,95),(330,-420,80),(-560,430,60),(-620,-1240,90)): reverbere(*a,m=None)   # la cour et l'axe de la tyrolienne : nappe seule, pas de poteau
reverbere(2620,300,110,m=None,h=560)   # haute et large : éclaire la rue et le chantier en contrebas sans coupure
# fenêtres et vitrines au pied des murs
for x,y,r,l,p in((790,760,180,120,40),(790,1010,180,120,40),(1050,532,-90,130,45),(1330,532,-90,130,45),(1610,532,-90,130,45),(1758,800,0,110,45),(1758,1130,0,110,30),
    (2024,760,180,110,45),(2024,1040,180,110,35),(2516,900,0,110,35),(1080,-788,90,110,40),(1274,-980,0,110,45),(1274,-1260,0,110,35),(872,-1060,180,90,30),(872,-1330,180,90,40),(1060,-1508,-90,120,45),
    (472,-1180,0,90,30),(-84,-1160,180,90,45),(-84,-1370,180,90,35),(80,-1494,-90,120,45),(330,-1494,-90,120,45),(300,-1850,90,120,60),(560,-1850,90,120,40),(840,-1850,90,120,60),(158,-2150,180,100,30),
    (1180,-1870,90,120,50),(1430,-1870,90,120,35),(-136,-2060,0,90,30),(-300,-1826,90,110,55),(-474,-2000,180,100,50),(-474,-2200,180,100,40),(746,1640,180,120,60),(746,1840,180,120,60),
    (-304,1760,0,100,45),(-304,2060,0,100,45),(-304,2330,0,100,30),(-900,1644,-90,120,50),(-1116,1900,180,110,35),(-1116,2250,180,110,45),(-1500,1000,0,110,45),(-1500,1500,0,110,30),(-1500,1950,0,110,45),(-1500,2350,0,110,30),
    (-2300,760,-90,130,45),(-1950,760,-90,130,45),(-2300,-760,90,120,40),(-1900,-760,90,120,40)): vitrine(x,y,r,l,p)
for i in range(7): vitrine(-1300,-2282+(i+.5)*159.4,0,110,70 if i in(1,2,5) else 26,z=hi)   # quais de la gare
vitrine(1560,-1880,90,190,120,ACIDE,VE_)   # épicerie verte, lueurs acides du sud-est, reflet bleu de la Bourse au nord
for a in((1540,-1740,130,ACIDE),(2070,-900,90,ACIDE),(700,-1290,55,ACIDE),(400,2440,70,BLEUTE),(120,2060,50,BLEUTE)): reverbere(*a,None)
# verrières éclairées de l'intérieur
for x,y,z,l,p,r_,m in((-2100,1300,874,300,130,0,OR3),(-2100,1700,874,300,130,0,OR4),(1280,760,934,260,120,0,OR3),(2260,1000,554,200,110,90,OR4),(1080,-1130,562,200,100,90,OR3),(-2200,-880,674,300,100,0,OR4),(600,-2200,1218,240,110,0,OR3)):
    P=rep(x,y,r_)[0]
    for s in(-1,1):
        for i in range(6):
            a,b=-l/2+4+(l-8)*(i+.12)/6,-l/2+4+(l-8)*(i+.88)/6; NU.poly(m if (i*7+int(x)+s*3)%5>1 else OR4,[(*P(a,s*p*.42),z+18),(*P(b,s*p*.42),z+18),(*P(b,s*3),z+45),(*P(a,s*3),z+45)],[(0,1,2,3)])
# grands toits : lés de goudron, rustines, édicules à lampe, pour ne pas laisser d'aplat
LE=mat('joint de goudron',(58,60,70),.8,brosse=.15,sale=0); RUST=[mat(f'rustine{i}',c,.95,brosse=.12,sale=0) for i,c in enumerate(((62,63,72),(98,98,106),(74,74,84)))]; q_=random.Random(12)
def toit_detaille(x0,x1,y0,y1,z,n=10,sauf=lambda x,y:False):
    for x in range(int(x0)+150,int(x1)-40,170): [bt(LE,x+q_.uniform(-3,3),(a+b)/2,z,5,b-a-6,2.5,0,NU) for a,b in zip(range(int(y0),int(y1),300),range(int(y0)+300,int(y1)+300,300)) if b<=y1+8]
    for _ in range(n):
        x,y=q_.uniform(x0+120,x1-120),q_.uniform(y0+120,y1-120)
        if not sauf(x,y): bt(q_.choice(RUST),x,y,z,q_.uniform(60,170),q_.uniform(50,130),1.5,q_.choice((0,0,90,4)),NU)
def edicule(x,y,z,rot):
    """sortie de toit : petite cabane, porte et lampe"""
    P=rep(x,y,rot)[0]; bt(RUST[2],x,y,z,120,96,90,rot,NU); bt(LE,x,y,z+90,134,110,7,rot,NU); bt(OR2,*P(66,0),z+84,10,30,4,rot,NU); spot(*P(80,0),z+110,*P(120,0),z,60,AMBRE,120,12)
toit_detaille(-2770,-1520,780,2540,874,16); toit_detaille(-2770,-1830,-2540,-1020,520,14); toit_detaille(-1800,-1620,-1480,-1030,520,3); toit_detaille(-2770,-1620,-990,-780,674,3); toit_detaille(820,1730,560,880,934,4); toit_detaille(2050,2490,560,1500,554,4); toit_detaille(-60,450,-1470,-810,hi+242,4); toit_detaille(900,1240,-1480,-820,562,3)
edicule(-1760,1980,874,180); edicule(-2420,1080,874,0); edicule(-2420,-1500,520,0); edicule(-2050,-2300,520,90)
objet('eau de nuit',[(-2784,-1000,294),(-2392,-1000,294),(-2392,800,294),(-2784,800,294)],[(0,1,2,3)],EAUN)
for i in range(26): x,y=q_.uniform(-2760,-2440),q_.uniform(-740,740); bt(OR4 if i%3 else BL_,x,y,294.5,q_.uniform(16,60),3,.5,0,NU)   # reflets sur l'eau
# le massif vu en coupe : quatre pieds d'acier du pylône, traverses et grande croix, sur une dalle sourde
DAL=b_('dalle de la pile',(112,82,60),'panneau',sale=.3); ACN=b_('acier de nuit',(92,60,40),'panneau',sale=.2); ACC=mat('chant d\'acier',(176,112,62),.7,brosse=.2,sale=0); OMB=mat('ombre portée',(26,20,20),1,brosse=0,sale=0)
tronc(DAL,ZC+1,558,elargi(B1,37),elargi(B1,-49),NU); tronc(DAL,558,577,elargi(B1,-48),elargi(B1,-53),NU); PN=[Vector((*p,0)) for p in elargi(B1,-112)]; rN=math.degrees(math.atan2(AX.y,AX.x)); NZ=lambda p,z:(p.x,p.y,z)
tronc(OMB,577,578.5,elargi(B1,-128),elargi(B1,-128),NU)
for i in range(4):
    p,q=PN[i],PN[(i+1)%4]; bt(ACC,p.x,p.y,577,122,122,8,rN,NU); bt(ACN,p.x,p.y,585,112,112,8,rN,NU); [bt(OMB,*rep(p.x,p.y,rN)[0](a,0),593,14,96,1,rN,NU) for a in(-22,22)]; [bt(ACC,*rep(p.x,p.y,rN)[0](a,b),593,9,9,5,rN,NU) for a in(-46,46) for b in(-44,-15,15,44)]
    w=(q-p).normalized(); poutre(ACN,NZ(p+w*56,600),NZ(q-w*56,600),36,20,NU); v=Vector((-w.y,w.x,0)); [poutre(ACC,NZ(p+w*56+v*s*17,611),NZ(q-w*56+v*s*17,611),4,4,NU) for s in(-1,1)]
for i in(0,1):
    p,q=PN[i],PN[i+2]; w=(q-p).normalized(); v=Vector((-w.y,w.x,0)); poutre(ACN,NZ(p+w*66,612+i*4),NZ(q-w*66,612+i*4),34,16,NU); [poutre(ACC,NZ(p+w*66+v*s*16,621+i*4),NZ(q-w*66+v*s*16,621+i*4),4,3,NU) for s in(-1,1)]
bt(ACC,CP.x,CP.y,624,84,84,6,rN,NU); bt(ACN,CP.x,CP.y,628,74,74,6,rN,NU)
# le pont : traverses brun chaud, rails, rives claires, liseré d'ombre au sol
TRN=[mat(f'traverse de nuit{i}',c,.9,0,.05,brosse=.25,sale=0) for i,c in enumerate(((148,112,76),(133,100,68),(161,124,86)))]; RIN=mat('rive de nuit',(192,156,106),.8,0,.10,brosse=.2,sale=0)
bt(OMB,(X0+X1)/2,-7,419,X1-X0+50,150,1,0,NU); x=X0-30
while x<X1-6: bt(q_.choice(TRN),x,-7+q_.uniform(-5,5),420,23,184+q_.uniform(-10,10),7,q_.uniform(-2,2),NU); x+=35
for y in(-44,30): bt(OMB,(X0+X1)/2,y,428,X1-X0+60,11,6,0,NU); bt(RIN,(X0+X1)/2,y,434.5,X1-X0+60,3,1,0,NU)
for y in(Y0-19,Y1+19): bt(RIN,(X0+X1)/2,y,424,X1-X0,8,10,0,NU)
for y in(Y0-36,Y1+36): bt(OMB,(X0+X1+110)/2,y,lo+3,X1-X0-110,26,1.5,0,NU)
# immeuble du sud : tôle bleue à joints, deux tuyaux fins, bâches claires déchirées (image officielle)
TBL=mat('tole bleue',(38,54,72),.6,.2,brosse=.25,sale=0); TBJ=mat('joint de tole',(70,90,108),.5,.2,brosse=.1,sale=0); BAC=[mat(f'bache claire{i}',c,.95,brosse=.2,sale=0) for i,c in enumerate(((168,164,160),(142,142,146)))]
bt(TBL,-305,-2069,1422,306,450,3,0,NU); [bt(TBJ,-452+i*42,-2069,1425,4,450,8,0,NU) for i in range(8)]; bt(TBJ,-305,-2069,1425,306,4,3,0,NU)
for x,y in((-400,-1960),(-226,-2010)): NU.poly(OMB,[(x+13*math.cos(t*.785),y+13*math.sin(t*.785),1530) for t in range(8)],[tuple(range(8))]); bt(TBJ,x,y,1426,34,34,90,20,NU)
for i,q in enumerate((((-440,-2090),(-372,-2076),(-356,-2130),(-384,-2182),(-410,-2150),(-446,-2168)),((-340,-2128),(-268,-2100),(-250,-2160),(-226,-2204),(-300,-2226),(-318,-2190),(-352,-2196)),((-236,-1890),(-180,-1880),(-176,-1930),(-214,-1950)))): NU.poly(BAC[i%2],[(*p,1440+i*4) for p in q],[tuple(range(len(q)))[::-1]])
# cour du nord-est : dépôt sobre, supposé (aucune photo) : caisses contre les murs, deux lampes
for a in((1420,1800,96,84,70,6),(1430,1716,70,66,50,-8),(1500,1808,64,60,46,14),(2130,1790,110,90,84,4),(2140,1700,74,70,56,-12),(2050,1800,60,56,44,20),(1980,1290,90,80,60,10),(1890,1270,60,60,44,-14)): bt(CAIS[int(a[0])%4],a[0],a[1],sol(a[0],a[1]),*a[2:5],a[5],NU); bt(CAIS[2],a[0],a[1],sol(a[0],a[1])+a[4],a[2]*.92,7,4,a[5],NU)
for a in STAT_H: vase(*a)   # toits absents de la maquette : posées sur ce qui se voit d'en haut
NU.vider()
HAUT.extend(o for o in bpy.data.objects if o not in avant)
# ================================================================== gardiens (J004, J005, J010 au nord ; J109, J110, J115, J126 au sud) : cachés vus de haut, où la page pose les siens
exec(compile(open(f'{ICI}/gardien.py').read(),'gardien.py','exec')); from peint_verte import peint as _peint_fonte
_fonte=lambda nom,c:_peint_fonte(nom,c,rug=.6,met=.1,usure=.5,rayon=2.5,touche=40,coulures=0,pied=0,brosse=.04)
CACHE.extend(gardien(318,2012,hi+8,-90,_fonte('fonte anthracite',(104,112,112)),(150,190,176))); CACHE.extend(gardien(-913,-1922,sol(-913,-1922),90,_fonte('fonte rouille',(176,92,46)),(255,176,70)))
# ================================================================== tyrolienne : trait fin à hauteur d'homme, ruban lisible vu de haut
o=tyrolienne(); HAUT.append(o); c=o.copy(); c.data=o.data.copy(); c.data.bevel_depth=.62*K; c.data.materials.clear(); c.data.materials.append(mat('fil',(255,136,74),.5,0,1.5,brosse=0)); [setattr(p,'radius',q_) for s in c.data.splines for p,q_ in zip(s.points,[R.uniform(.35,1.7) for _ in s.points])]; bpy.context.scene.collection.objects.link(c); CACHE.append(c)
finir()
