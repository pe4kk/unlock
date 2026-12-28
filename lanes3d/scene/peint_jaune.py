"""Matières peintes de York, sans aucune image extérieure : toiles dessinées ici à grands coups de brosse, posées par des coordonnées propres à chaque face.
    python peint_jaune.py          dessine jaune_peint_<genre>.png (environ 20 s)
    peint(nom,c,genre)             matière : couleur moyenne c x toile du genre, liseré clair usé le long des arêtes, pied sali, coulures sous les bords hauts
    deplier()                      à appeler quand toute la scène est construite : écrit sur chaque face trois jeux de coordonnées
        m  : position sur la toile (unités du jeu) ; le fil du bois suit la longueur de la pièce, briques et assises restent de niveau
        b0 : distances aux bords gauche et bas ; b1 : distances aux bords droit et haut
Une toile code un facteur : 128 = couleur inchangée."""
import cv2,math,os,numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)); N0=1024
#          toile, taille d'un motif (u, v), liseré, salissure du pied, coulures, force de la toile
GENRE=dict(massif=('massif',(640,640),.30,.45,.36,.85),panneau=('panneau',(620,620),.26,.36,.16,.8),pierre=('pierre',(600,600),.48,.52,.42,.85),lisse=('enduit',(620,620),.50,.42,.34,.75),brique=('brique',(268,268),.38,.45,.34,.62),bois=('bois',(420,190),.50,.22,.0,.40),caisse=('caisse',(230,184),.55,.25,.0,.72),
    carton=('carton',(260,260),.75,.16,.0,1.),sac=('sac',(1,1),.0,.0,.0,1.),toile=('sac',(170,170),.35,.2,.0,1.),metal=('metal',(380,380),.55,.32,.42,.9),sol=('goudron',(700,700),.35,.0,.0,1.),tole=('metal',(300,300),.5,.2,.4,1.))
# ------------------------------------------------------------------ toiles
class Toile:
    """toile carrée qui se répète sans couture ; valeurs en clarté perçue, 1 = inchangé ; t = dérive de teinte (positif : plus chaud)"""
    def __init__(s,g,n=N0): s.n=n; s.v=np.ones((n,n),np.float32); s.t=np.zeros((n,n),np.float32); s.r=np.random.default_rng(g)
    def bruit(s,k,oct=3,kx=None):
        o=np.zeros((s.n,s.n),np.float32); a=1.
        for i in range(oct):
            q=s.r.random((k*2**i,(kx or k)*2**i)).astype(np.float32); q=np.pad(q,2,mode='wrap'); e=s.n/(k*2**i); ex=s.n/((kx or k)*2**i); y,x=np.mgrid[0:s.n,0:s.n].astype(np.float32); o+=a*cv2.remap(q,x/ex+2,y/e+2,cv2.INTER_CUBIC); a*=.5
        o-=o.mean(); return o/(o.std()+1e-6)
    def pose(s,forme,val,teinte=0,doux=0,c=(0,0),r=0):
        """pose un aplat (polygone) avec répétition aux bords ; val ajoute à la clarté"""
        for dx in((0,) if r<=c[0]<s.n-r else (-s.n,0,s.n)):
            for dy in((0,) if r<=c[1]<s.n-r else (-s.n,0,s.n)):
                p=forme+np.float32((dx,dy)); a=np.maximum(np.floor(p.min(0)).astype(int)-2,0); b=np.minimum(np.ceil(p.max(0)).astype(int)+3,s.n)
                if (b<=a).any(): continue
                m=np.zeros((b[1]-a[1],b[0]-a[0]),np.uint8); cv2.fillPoly(m,[np.int32((p-a)*16)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255; s.v[a[1]:b[1],a[0]:b[0]]+=m*val; s.t[a[1]:b[1],a[0]:b[0]]+=m*teinte
    def touches(s,n,l,h,force,ang=0,da=12,teinte=.0,ou=None,opac=.72,poils=.35):
        """n coups de brosse couvrants : chaque coup prend la valeur moyenne de ce qu'il recouvre, décalée ; bouts effilés, stries de poils, bord un peu plus chargé"""
        r=s.r; k=64; P=[]
        for _ in range(24):   # modèles de coup dans un carré k x 2k : contour déchiré, stries dans la longueur
            y,x=np.mgrid[0:k,0:2*k].astype(np.float32); x=x/(2*k-1)*2-1; y=y/(k-1)*2-1; st=np.interp(np.arange(k),np.linspace(0,k-1,14),r.normal(0,1,14))[:,None]*np.ones((1,2*k),np.float32); q=np.interp(np.arange(k),np.linspace(0,k-1,9),r.uniform(0,.45,9))[:,None]; q2=np.interp(np.arange(k),np.linspace(0,k-1,7),r.uniform(0,.22,7))[:,None]
            y_=y+r.uniform(-.18,.18)*(1-x*x)*1.2; la=.86-.16*np.abs(x)**3+.05*np.sin(x*5+r.uniform(0,6)); m=np.clip((la-np.abs(y_))/.13,0,1)*np.clip((1-q-x)/.16,0,1)*np.clip((x+1-q2)/.08,0,1); P.append((np.float32(m),np.float32(st*poils+.35*np.clip((np.abs(y_)-la+.30)/.3,0,1)*m)))
        for _ in range(n):
            c=r.uniform(0,s.n,2)
            if ou is not None and r.random()>ou[int(c[1]),int(c[0])]: continue
            L_=l*r.uniform(.5,1.5); H_=h*r.uniform(.55,1.4); a=ang+r.uniform(-da,da)+(180 if r.random()<.5 else 0); ra=int(max(L_,H_)*.72)+2; m,st=P[r.integers(24)]; ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a)); fx,fy=2*k/L_,k/H_
            M=np.float32([[ca*fx,sa*fx,k-(ca+sa)*ra*fx],[-sa*fy,ca*fy,k/2-(ca-sa)*ra*fy]]); f=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP; m=cv2.warpAffine(m,M,(2*ra+1,2*ra+1),flags=f); st=cv2.warpAffine(st,M,(2*ra+1,2*ra+1),flags=f); I=np.ix_((int(c[1])+np.arange(-ra,ra+1))%s.n,(int(c[0])+np.arange(-ra,ra+1))%s.n); S_=m.sum()+1e-6; d=r.normal(0,force); w=m*opac
            for A,dd,q in((s.v,d,force*st),(s.t,r.normal(0,teinte),0)): B=A[I]; A[I]=B+w*((B*m).sum()/S_+dd+q-B)
    def trait(s,p,ep,val,teinte=0): p=np.float32(p); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; e=np.float32(ep)*s.r.uniform(.4,1.3,len(p))/2; q=np.stack([-d[:,1],d[:,0]],1)*e[:,None]; s.pose(np.float32(np.concatenate([p+q,(p-q)[::-1]])),val,teinte,c=p.mean(0),r=float(np.ptp(p,0).max()+np.max(ep)))
    def fini(s,nom,bas=.45,haut=1.6):
        v=np.clip(s.v,bas,haut); v/=v.mean(); lin=v**2.2; lin/=lin.mean(); t=np.clip(s.t,-.5,.5); I=np.stack([lin*(1+t*.55),lin*(1+t*.05),lin*(1-t*.65)],-1); cv2.imwrite(f'{ICI}/jaune_peint_{nom}.png',(np.clip(I/2,0,1)*255).astype(np.uint8)[:,:,::-1])
def _seuil(b,a,d=.10): return np.clip((b-a)/d,0,1)
def _fissures(s,n,pas=17,ep=5.5):
    """fissures anguleuses, larges au départ et fines au bout, lèvre claire du côté éclairé"""
    for _ in range(n):
        p=[s.r.uniform(0,s.n,2)]; a=s.r.uniform(0,6.28); k=s.r.integers(6,12)
        for i in range(k): b=a+s.r.normal(0,.62); p.append(p[-1]+pas*s.r.uniform(.4,1.7)*np.array([math.cos(b),math.sin(b)]))
        e=np.linspace(ep,1.2,k+1); s.trait(np.array(p)+(1.6,3.0),e*.8,.10); s.trait(p,e,-.24)
def _epaufrures(s,n,t0=8,t1=30):
    """éclats : creux sombre aux bords francs, lèvre basse claire"""
    for _ in range(n):
        c=s.r.uniform(0,s.n,2); t=s.r.uniform(t0,t1); m=s.r.integers(5,8); A=np.sort(s.r.uniform(0,6.28,m)); R_=t*s.r.uniform(.45,1,m); q=np.stack([np.cos(A)*R_*1.5,np.sin(A)*R_*.75],1); s.pose(np.float32(c+q+(1.5,3)),.10,c=c,r=t*2); s.pose(np.float32(c+q),-.13,.02,c=c,r=t*2)
def toile_enduit(nom='enduit',g=1,casse=1):
    s=Toile(g); s.v+=.10*s.bruit(2,2)*.6; s.t+=.05*s.bruit(2,2); s.touches(260,330,120,.075,-6,40,.06,poils=.16); s.touches(420,170,60,.060,-10,55,.05,poils=.18); m=_seuil(s.bruit(5,4),1.05,.12); s.v+=m*.10; s.t-=m*.04; m=_seuil(s.bruit(4,4),1.15,.10); s.v-=m*.13*casse; s.t+=m*.05   # plaques écaillées claires, taches brunes
    s.touches(520,90,26,.060,4,50,.05,opac=.6); s.touches(260,40,10,.095,0,60,.04,opac=.7); _epaufrures(s,int(16*casse)); _fissures(s,int(7*casse)); s.fini(nom)
def toile_panneau(): toile_enduit('panneau',21,0)   # enduit lisse, sans éclat ni fissure
def toile_massif(): toile_pierre('massif',.35)   # grands blocs à peine lisibles (J055, J063)
def toile_pierre(nom='pierre',net=1):
    s=Toile(2); s.v+=.05*s.bruit(2,2); y=0; H=[r_*s.n for r_ in (.118,.098,.112,.092,.122,.104,.110,.128,.116)]; H=[h*s.n/sum(H) for h in H]; Bl=[]
    for h in H:
        x=s.r.uniform(0,140); fin=x+s.n; X=[x]
        while X[-1]<fin-270: X.append(X[-1]+s.r.uniform(130,290))
        X.append(fin); Bl+=[(x0,x1,y,h) for x0,x1 in zip(X,X[1:])]; y+=h
    for x0,x1,y,h in Bl:   # ton propre à chaque bloc
        c=((x0+x1)/2%s.n,y+h/2); d=c[0]-(x0+x1)/2; s.pose(np.float32([(x0+d,y),(x1+d,y),(x1+d,y+h),(x0+d,y+h)]),s.r.normal(0,.055),s.r.normal(0,.05),c=c,r=300)
    s.touches(300,190,70,.050,0,35,.04,opac=.5); m=_seuil(s.bruit(4,4),1.2,.12); s.v-=m*.12; s.touches(700,90,24,.060,0,40,.04,opac=.55); s.touches(300,36,9,.09,0,50,.03); _epaufrures(s,int(12*net),8,22)
    for x0,x1,y,h in Bl:
            c=((x0+x1)/2%s.n,y+h/2); d=c[0]-(x0+x1)/2; e=lambda k:s.r.uniform(-k,k); n=7; tx=np.linspace(x0+d+3,x1+d-3,n)
            if s.r.random()<.50: s.trait([(a,y+5+s.r.uniform(-1.4,1.4)) for a in tx],5.5,.11*net)                  # arête haute qui prend la lumière
            if s.r.random()<.62: s.trait([(a,y+h-2+s.r.uniform(-1.6,1.6)) for a in tx],6,-.22*net)               # joint d'ombre, interrompu
            if s.r.random()<.50: s.trait([(x1+d+s.r.uniform(-1.5,1.5),b) for b in np.linspace(y+3,y+h-3,5)],5.4,-.19*net); s.trait([(x1+d+5+s.r.uniform(-1,1),b) for b in np.linspace(y+7,y+h-9,5)],3.6,.08*net)
            if s.r.random()<.45*(net==1): a,b=((x0+d+3,y+4),1) if s.r.random()<.5 else ((x1+d-3,y+4),-1); a=np.float32(a); t=s.r.uniform(14,38); s.pose(np.float32([a,a+(b*t,e(3)),a+(b*t*.55,t*.35),a+(b*t*.3,t*.62),a+(0,t*s.r.uniform(.5,.9))]),-.18,.03,c=c,r=300); s.trait([a+(b*t,e(2)+2),a+(b*t*.55,t*.35+3),a+(b*t*.3,t*.62+3)],3.4,.13)   # coin épaufré et sa lèvre
    _fissures(s,4 if net==1 else 1); s.fini(nom)
def toile_brique():
    s=Toile(3,2048); voir=s.bruit(4,3); R_,B=52,18; h,l=s.n/R_,s.n/B; gros=s.bruit(5,3); pal=s.bruit(7,3); s.v-=.30
    for j in range(R_):
        dec=(j%2)*l/2+s.r.uniform(-6,6)
        for i in range(B):
            c=np.array(((i+.5)*l+dec,(j+.5)*h)); cw=(int(c[0])%s.n,int(c[1])%s.n); e=lambda k:s.r.uniform(-k,k); w,k_=l/2-3.4+e(3),h/2-3.2+e(1.6); p=np.float32([c+(-w+e(2.5),-k_+e(2)),c+(e(9),-k_+e(1.5)),c+(w+e(2.5),-k_+e(2)),c+(w+e(2.5),k_+e(2)),c+(e(9),k_+e(1.5)),c+(-w+e(2.5),k_+e(2))])
            z=s.r.random(); v,t=(s.r.normal(0,.07),s.r.normal(.10,.10)); v,t=(v-.24,t-.14) if z<.13 else (v+.20,t+.10) if z<.24 else (v-.10,t+.16) if z<.45 else (v,t); v+=.06*float(gros[cw[1],cw[0]]); cc=(c[0]%s.n,c[1]%s.n)
            if pal[cw[1],cw[0]]>1.75 and s.r.random()<.7: v+=.22; t-=.28   # reste d'enduit
            s.pose(p+np.float32(cc-c),.32+v,t,c=cc,r=l)
            if s.r.random()<.62: a=np.float32(cc)+(e(12),-k_+3); L_=s.r.uniform(.4,.95)*w; s.pose(np.float32([a+(-L_,-2),a+(L_,-2.4),a+(L_*.8,2.4),a+(-L_*.7,2)]),.17,.06,c=cc,r=l)   # arête usée claire
            if s.r.random()<.5: a=np.float32(cc)+(e(20),e(6)); L_=s.r.uniform(10,34); s.pose(np.float32([a+(-L_,-5),a+(L_,-4),a+(L_*.7,5),a+(-L_*.8,6)]),e(.10),e(.05),c=cc,r=l)
    pl=_seuil(voir,.55,.5)*.75+.25; m_=float(np.median(s.v)); s.v=m_+(s.v-m_)*pl; s.t=float(np.median(s.t))+(s.t-float(np.median(s.t)))*(.35+.4*pl); s.v+=.05*s.bruit(3,3)   # l'aplat domine, les briques ne se devinent que par plaques
    s.v-=.12*_seuil(s.bruit(6,3),1.0,.3); s.fini('brique',.35,1.8)
def _fil(s,n,force,y0=0,y1=None,larg=(3,13)):
    """traînées du fil du bois, le long de x"""
    y1=y1 or s.n
    for _ in range(n):
        x=s.r.uniform(0,s.n); y=s.r.uniform(y0+4,y1-4); L_=s.r.uniform(140,620); k=8; X=np.linspace(0,L_,k); Y=y+np.cumsum(s.r.normal(0,1.4,k)); Y=np.clip(Y,y0+3,y1-3); s.trait(np.stack([(x+X),Y],1)-((L_/2 if x+L_>s.n*1.5 else 0),0),s.r.uniform(*larg),s.r.normal(0,force),s.r.normal(0,.05))
def toile_bois():
    s=Toile(4); s.v+=.06*s.bruit(5,2,2)*.6; s.touches(260,320,46,.075,0,3,.05); _fil(s,110,.075,larg=(9,26)); s.v=cv2.GaussianBlur(s.v,(0,0),2.2); _fil(s,34,.085,larg=(6,14))   # trois ou quatre bandes larges par planche, bord adouci
    for _ in range(9):   # nœuds
        c=s.r.uniform(0,s.n,2)
        for k in(26,17,9): t=np.linspace(0,6.28,14); s.pose(np.float32(np.stack([c[0]+k*1.7*np.cos(t),c[1]+k*np.sin(t)*s.r.uniform(.8,1.1,14)],1)),-.075,.04,c=c,r=60)
    for _ in range(26): x,y=s.r.uniform(0,s.n,2); L_=s.r.uniform(80,300); X=np.linspace(0,L_,6); s.trait(np.stack([x+X,y+np.cumsum(s.r.normal(0,2,6))],1),4.5,-.30)   # fentes
    s.fini('bois')
def toile_caisse():
    s=Toile(5); n=8; h=s.n/n
    for j in range(n):
        y0,y1=j*h,(j+1)*h; v,t=s.r.normal(0,.085),s.r.normal(0,.07); q=lambda:s.r.uniform(-3,3); s.pose(np.float32([(-9,y0+q()),(s.n*.5,y0+q()),(s.n+9,y0+q()),(s.n+9,y1+q()),(s.n*.5,y1+q()),(-9,y1+q())]),v,t,c=(s.n/2,y0+h/2),r=0); s.v[:, :]=s.v
        v0=s.v.copy(); t0=s.t.copy(); s.touches(26,420,34,.055,0,2,.04,ou=None); M_=np.zeros((s.n,1),np.float32); M_[int(y0):int(y1)]=1; s.v=s.v*M_+v0*(1-M_); s.t=s.t*M_+t0*(1-M_)
        for _ in range(11): _fil(s,1,.075,y0,y1,(9,22))
        X=np.linspace(-10,s.n+10,14); s.trait(np.stack([X,y1-1+s.r.normal(0,1.6,14)],1),8,-.42); s.trait(np.stack([X,y0+6+s.r.normal(0,1.3,14)],1),6,.13)   # jour entre planches, arête claire
        x=s.r.uniform(.1,.9)*s.n
        if j%3==1: s.trait([(x+s.r.uniform(-2,2),b) for b in np.linspace(y0+3,y1-3,4)],6,-.34)
        for a in(.03,.5,.97): c=np.array((a*s.n+s.r.uniform(-9,9),y0+h*s.r.uniform(.3,.7))); s.pose(np.float32([c+(-4,-4),c+(4,-4),c+(4,4),c+(-4,4)]),-.28,c=c,r=9)   # clous
    s.fini('caisse')
def toile_carton():
    s=Toile(6); s.v+=.06*s.bruit(2,2)*.6; s.touches(150,420,110,.050,0,8,.04); s.touches(260,240,46,.050,0,8,.04,opac=.6); s.touches(160,90,16,.06,0,9,.04); s.fini('carton')
def toile_sac():
    s=Toile(7); s.v+=.08*_seuil(s.bruit(4),.2,.4); s.touches(260,170,60,.075,0,40,.06); s.touches(420,80,18,.085,0,25,.04,opac=.6); s.fini('sac')
def toile_metal():
    s=Toile(8); s.v+=.08*s.bruit(2,2)*.6; s.touches(220,260,90,.065,80,25,.05); s.touches(300,190,30,.060,90,6,.04,opac=.55); m=_seuil(s.bruit(7,4),1.15,.12); s.v-=m*.13; s.t+=m*.22; s.touches(260,60,18,.05,85,25,.06,opac=.6); _epaufrures(s,22,4,13); s.fini('metal')
def toile_goudron():
    s=Toile(9); s.v+=.05*_seuil(s.bruit(3),.3,.3)-.05*_seuil(-s.bruit(4),.4,.3); s.touches(380,120,52,.05,0,5,.04); s.touches(380,52,110,.045,0,5,.04); s.touches(700,40,14,.06,0,8,.03); s.fini('goudron')
def toile_usure():
    """R : liseré interrompu ; G : coulures (u le long du mur, v sous le bord haut) ; B : salissure du pied, en flammes irrégulières"""
    s=Toile(10); s.v[:]=.5; s.touches(1500,46,20,.18,0,90); r=np.clip(s.v+.10*s.bruit(10,3),0,1); g=np.zeros((s.n,s.n),np.float32)
    for _ in range(80):
        x=s.r.uniform(0,s.n); L_=s.r.beta(1.2,2.6)*s.n*.95+30; w=s.r.uniform(5,30); Y=np.linspace(0,L_,10); X=x+np.cumsum(s.r.normal(0,1.6,10)); W=w*np.interp(Y/L_,(0,.12,.6,1),(1.5,1,.7,.15))
        for d in(-s.n,0,s.n): m=np.zeros_like(g); cv2.fillPoly(m,[np.int32(np.concatenate([np.stack([X+d-W/2,Y],1),np.stack([X+d+W/2,Y],1)[::-1]])*16)],1.,cv2.LINE_AA,4); g=np.maximum(g,m*s.r.uniform(.35,1)*(1-.6*np.linspace(0,1,s.n)[:,None]))
    b=np.clip(.5+.22*s.bruit(4,3,14),0,1); I=np.stack([b,cv2.GaussianBlur(g,(0,0),1.5),r],-1); cv2.imwrite(f'{ICI}/jaune_peint_usure.png',(I*255).astype(np.uint8))
# ------------------------------------------------------------------ matière
_genre={}
def peint(nom,c,genre='lisse',rug=.9,met=0,sale=.5,brut=False):
    """brut : ni liseré, ni salissure, ni coulures (surfaces lointaines)"""
    import bpy; from commun import lin,_N,K; from peint import _facteur,_plage,_bruit
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    toile,(tu,tv),lis,pied,coul,force=GENRE[genre]; _genre[nom]=genre; m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; b.inputs['Specular IOR Level'].default_value=.22
    def uv(n): q=N.n('ShaderNodeUVMap'); q.uv_map=n; return q.outputs[0]
    def sep(v): q=N.n('ShaderNodeSeparateXYZ'); N.ln(v,q.inputs[0]); return q.outputs
    def image(f,v,interp='Linear'):
        t=N.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{ICI}/jaune_peint_{f}.png',check_existing=True); t.image.colorspace_settings.name='Non-Color'; N.ln(v,t.inputs[0]); return t.outputs[0]
    def vec(x,y): q=N.n('ShaderNodeCombineXYZ'); [N.ln(v,q.inputs[i]) if not isinstance(v,(int,float)) else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return q.outputs[0]
    M=N.math; base=lin(c); mu=sep(uv('m')); t=image(toile,vec(M('DIVIDE',mu[0],tu),M('DIVIDE',mu[1],tv)))
    f=N.mix(1,t,(2,2,2),'MULTIPLY'); f=f if force==1 else N.mix(force,(1,1,1),f); col=N.mix(1,f,base,'MULTIPLY')
    if genre!='sac': pos=N.n('ShaderNodeNewGeometry').outputs['Position']; n=_bruit(N,pos,520,1); col=N.mix(1,col,N.mix(_plage(N,n,.36,.64,0,1),(1.16,1.08,.98),(.84,.90,1.0)),'MULTIPLY')   # grande dérive : la toile ne se répète pas à l'œil
    if not brut and (lis or pied or coul):
        b0,b1=sep(uv('b0')),sep(uv('b1')); u=image('usure',vec(M('DIVIDE',mu[0],310),M('DIVIDE',mu[1],310))); us=N.n('ShaderNodeSeparateColor'); N.ln(u,us.inputs[0]); A=lambda v:M('ABSOLUTE',v); haut=M('ADD',A(b0[1]),A(b1[1])); mur=M('GREATER_THAN',b1[1],0)
        if pied:   # pied de mur sali, en flammes
            u2=N.n('ShaderNodeSeparateColor'); N.ln(image('usure',vec(M('DIVIDE',mu[0],900),M('DIVIDE',mu[1],1500))),u2.inputs[0]); h=M('MULTIPLY_ADD',u2.outputs[2],150,-28); g=_plage(N,M('DIVIDE',b0[1],M('MAXIMUM',h,8)),.25,1,pied,0,True); col=N.mix(M('MULTIPLY',M('MULTIPLY',g,mur),M('GREATER_THAN',haut,84)),col,[v*k for v,k in zip(base,(.30,.27,.27))])
        if coul:   # coulures sous le bord haut
            g_=N.n('ShaderNodeSeparateColor'); N.ln(image('usure',vec(M('DIVIDE',mu[0],520),M('SUBTRACT',1,M('DIVIDE',b1[1],190)))),g_.inputs[0]); q=M('MULTIPLY',M('MULTIPLY',M('LESS_THAN',b1[1],188),mur),M('MULTIPLY',M('GREATER_THAN',haut,70),g_.outputs[1])); col=N.mix(M('MULTIPLY',q,coul),col,[v*k for v,k in zip(base,(.34,.33,.36))])
        if lis:
            d=M('MINIMUM',M('MINIMUM',A(b0[0]),A(b1[0])),M('MINIMUM',A(b1[1]),M('MULTIPLY_ADD',A(b0[1]),1,1.6))); w=M('MULTIPLY',M('SUBTRACT',us.outputs[0],.33),7.5); q=M('SUBTRACT',w,d,clamp=True); q=M('MULTIPLY',q,M('GREATER_THAN',haut,.01)); usure=M('MULTIPLY',q,lis)
    ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=1; ao.inputs['Distance'].default_value=.45; o=N.math('POWER',ao.outputs['AO'],1.3); clair=[min(1,v*2.05+.03) for v in base]
    if not brut and lis: col=N.mix(M('MULTIPLY',usure,o),col,clair)
    if sale: col=N.mix(M('MULTIPLY_ADD',o,-sale,sale),col,[v*.26 for v in base])
    bw=N.n('ShaderNodeRGBToBW'); N.ln(t,bw.inputs[0]); bu=N.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.28; bu.inputs['Distance'].default_value=.05; N.ln(bw.outputs[0],bu.inputs['Height']); N.ln(bu.outputs[0],b.inputs['Normal'])
    N.ln(col,b.inputs['Base Color']); return m
FIL=('bois','caisse','carton')
def deplier():
    """écrit m, b0 et b1 sur chaque maillage qui porte une matière peinte (voir en tête)"""
    import bpy; from commun import K
    al=np.random.default_rng(12)
    for me in bpy.data.meshes:
        G_=[_genre.get(q.name) if q else None for q in me.materials]
        if not any(G_) or 'm' in me.uv_layers or not me.polygons: continue
        nl,np_=len(me.loops),len(me.polygons); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/K; vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); ls,lt,mi=(np.empty(np_,np.int32) for _ in range(3)); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt); me.polygons.foreach_get('material_index',mi); sm=np.empty(np_,bool); me.polygons.foreach_get('use_smooth',sm); nr=np.empty(np_*3,np.float32); me.polygons.foreach_get('normal',nr); nr=nr.reshape(-1,3)
        fp=np.repeat(np.arange(np_),lt); P=co[vi]; n=nr[fp]; plat=np.abs(n[:,2])>.8; lg=np.hypot(n[:,0],n[:,1])+1e-6; M=np.stack([np.where(plat,P[:,0],(P[:,1]*n[:,0]-P[:,0]*n[:,1])/lg),np.where(plat,P[:,1],P[:,2])],1); B0=np.full((nl,2),1e4,np.float32); B1=B0.copy()
        if sm.any() and not any(g_=='sac' for g_ in G_):   # pièces tournées : la peinture fait le tour sans se couper à chaque pan
            c_=(co.min(0)+co.max(0))/2; a_=np.arctan2(P[:,1]-c_[1],P[:,0]-c_[0]); a0=a_[ls][fp]; a_=a0+(a_-a0+np.pi)%(2*np.pi)-np.pi; ray=np.hypot(co[:,0]-c_[0],co[:,1]-c_[1]).max(); e_=np.array([g_ in FIL for g_ in G_])[mi][fp]
            T=np.where(e_[:,None],np.stack([P[:,2],a_*ray],1),np.stack([a_*ray,P[:,2]],1)); q_=sm[fp]&~plat; M[q_]=T[q_]
        fil=np.array([g_ in FIL for g_ in G_])[mi] if len(G_)>1 else np.full(np_,G_[0] in FIL); car=np.array([g_ in('caisse','carton') for g_ in G_])[mi] if len(G_)>1 else np.full(np_,G_[0] in('caisse','carton'))
        q=np.nonzero(lt==4)[0]
        if len(q):
            I=ls[q][:,None]+np.arange(4); p=P[I]; e1=((p[:,1]-p[:,0])+(p[:,2]-p[:,3]))/2; e2=((p[:,3]-p[:,0])+(p[:,2]-p[:,1]))/2; w,h=np.linalg.norm(e1,axis=1),np.linalg.norm(e2,axis=1); s=np.stack([0*w,w,w,0*w],1); t=np.stack([0*h,0*h,h,h],1)
            ec=(np.abs(e1[:,2])/(w+1e-6)>np.abs(e2[:,2])/(h+1e-6)+.05); s,t=np.where(ec[:,None],t,s),np.where(ec[:,None],s,t); W,H=np.where(ec,h,w),np.where(ec,w,h); ev=np.where(ec[:,None],e1,e2); bas=ev[:,2]<0; t=np.where(bas[:,None],H[:,None]-t,t)      # t monte toujours
            r=np.maximum(1,np.minimum(4,13/np.maximum(np.minimum(W,H),1)))[:,None]; hz=np.abs(nr[q,2])>.8; sg=np.where(hz,-1.,1.)[:,None]; ok=~sm[q]; J=I[ok]
            B0[J]=np.stack([s*r,t*r],-1)[ok]; B1[J]=np.stack([(W[:,None]-s)*r,sg*((H[:,None]-t)*r+.02)],-1)[ok]
            lon=(H>W*1.3)|(hz&(H>W)); a_=np.where(lon[:,None],t,s); b_=np.where(lon[:,None],s,t); f=fil[q]&~sm[q]; d1=al.uniform(0,900,len(q)); d2=np.where(car[q],23*al.integers(0,8,len(q)),al.uniform(0,900,len(q))); M[I[f]]=np.stack([a_+d1[:,None],b_+d2[:,None]],-1)[f]
        for nom,U in(('m',M),('b0',B0),('b1',B1)): l=me.uv_layers.new(name=nom); l.data.foreach_set('uv',np.float32(U).ravel())
def _fondre(I):
    """fond le ciel : la photo montre de larges dégradés, à peine marqués par le pinceau"""
    J=np.concatenate([I[:,-200:],I,I[:,:200]],1); d=cv2.GaussianBlur(J,(0,0),30); m=cv2.GaussianBlur(J,(0,0),6); return (d+(m-d)*.45+(J-m)*.10)[:,200:-200]
def toile_ciel(l=2880,h=720):
    """ciel de tempête : azimut 0-360 en largeur, hauteur 90 (haut) à 0 degré ; couleurs affichées, relevées sur J020, J031, J043, J068, J086, J090, J096, J126"""
    r=np.random.default_rng(21); el=np.linspace(90,0,h)[:,None]*np.ones((1,l)); az=np.linspace(0,360,l,endpoint=False)[None]*np.ones((h,1))
    def br(kx,ky,oct=4):
        o=0;a=1
        for i in range(oct):
            q=r.random((ky*2**i+1,kx*2**i)); q=np.concatenate([q,q[:,:3]],1).astype(np.float32); y,x=np.mgrid[0:h,0:l].astype(np.float32); o=o+a*cv2.remap(q,x*kx*2**i/l,y*ky*2**i/h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a*=.52
        return (o-o.mean())/o.std()
    pas=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))[...,None]; ec=lambda c:np.abs((az-c+180)%360-180); C=lambda *c:np.float32(c)
    n=br(9,5); n2=br(16,9); e=el+n*4; f=lambda i,q:np.interp(e,(0,7,18,38,70),q)
    I=np.stack([f(0,(118,104,84,66,50)),f(1,(102,96,88,78,64)),f(2,(104,106,108,106,94))],-1); so=pas(-ec(235),-100,-15); I=I*(1-so*.75)+np.stack([f(0,(142,120,98,78,58)),f(1,(114,102,90,80,66)),f(2,(104,102,102,100,88))],-1)*so*.75
    t=pas(-np.hypot(ec(74)/44,(el-50)/27)+n*.10,-1,-.15); I=I*(1-t*.9)+C(62,138,176)*t*.9   # trouée claire au nord-est
    t=pas(-np.hypot(ec(336)/40,(el-42)/22)+n2*.10,-1,.0); I=I*(1-t*.85)+C(168,124,76)*t*.85; t=pas(-np.hypot(ec(334)/20,(el-34)/8)+n2*.12,-1,.0); I=I*(1-t*.6)+C(206,160,96)*t*.6   # grande nuée dorée au sud-est
    m=n*.75+n2*.45; b=np.exp(-((el-24)/30)**2)[...,None]; I=I*(1-pas(m,-.1,1.1)*b*.20); I=I+pas(-m,.1,1.2)*b*C(12,10,10)   # dessous sombres, ventres clairs, liserés
    I=np.clip(I,0,255).astype(np.float32); B=I.copy(); ang=br(6,4,2)*11
    for L_,H_,k in((170,64,5000),(110,34,5000),(60,20,5000)):   # la peinture : chaque coup prend la couleur qu'il couvre
        for x,y in zip(r.integers(0,l,k),r.integers(0,h,k)):
            c=B[y,x]*r.uniform(.955,1.045)+r.normal(0,1.6,3); s_=1/max(.25,math.cos(math.radians(el[y,0]))); a,b_=L_*r.uniform(.5,1.4)*min(s_,3),H_*r.uniform(.5,1.4)
            for d in((0,) if 300<x<l-300 else (-l,0,l)): cv2.ellipse(I,(int(x+d),int(y)),(max(1,int(a/2)),max(1,int(b_/2))),float(ang[y,x]),0,360,tuple(float(v) for v in c),-1,cv2.LINE_AA)
    cv2.imwrite(f'{ICI}/jaune_peint_ciel.png',np.clip(_fondre(I),0,255).astype(np.uint8)[:,:,::-1])
if __name__=='__main__':
    import sys; [globals()['toile_'+k]() for k in (sys.argv[1:] or ('enduit','panneau','pierre','massif','brique','bois','caisse','carton','sac','metal','goudron','usure','ciel'))]
