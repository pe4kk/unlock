"""Prépare une lane : relief, sol peint, murs, objets. Tout vient de mesures (positions des joueurs) et du plan du jeu."""
import numpy as np,cv2,json,sys
from scipy import ndimage as nd
C=16;HX=2784;HY=2560;S=2  # 2 unités par pixel pour le sol peint
CX={'jaune':-7311,'bleue':0,'verte':7311}
rng=np.random.default_rng(7)
def bruit(h,w,pas,graine):
    r=np.random.default_rng(graine); g=r.random((h//pas+3,w//pas+3)).astype(np.float32); return cv2.resize(g,(w+2*pas,h+2*pas),interpolation=cv2.INTER_CUBIC)[pas:pas+h,pas:pas+w]
def fbm(h,w,pas,graine,n=4):
    s=0;a=1;t=0
    for i in range(n):
        if pas<1: break
        s=s+a*bruit(h,w,max(1,pas),graine+i);t+=a;a*=.55;pas//=2
    return s/t
def contours(m,ech,eps,amin):
    """masque haute définition -> polygones (extérieur, trous) en unités du monde locales (x-cx, y)"""
    cs,hi=cv2.findContours(m.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    if hi is None: return out
    P=lambda c:[[float(p[0][0]*ech-HX),float(HY-p[0][1]*ech)] for p in cv2.approxPolyDP(c,eps/ech,True)]
    for i,c in enumerate(cs):
        if hi[0][i][3]!=-1 or cv2.contourArea(c)*ech*ech<amin: continue
        t=[];j=hi[0][i][2]
        while j!=-1:
            if cv2.contourArea(cs[j])*ech*ech>1500: t.append(P(cs[j]))
            j=hi[0][j][0]
        e=P(c)
        if len(e)>2: out.append([e,[q for q in t if len(q)>2]])
    return out
def droit(p,tol=9,snap=1):
    """redresse : les murs presque droits deviennent droits, comme dans le jeu"""
    p=[list(q) for q in p]
    for _ in range(3):
        for i in range(len(p)):
            a,b=p[i-1],p[i]; dx,dy=b[0]-a[0],b[1]-a[1]; an=abs(np.degrees(np.arctan2(dy,dx)))%180
            if min(an,180-an)<tol: a[1]=b[1]=(a[1]+b[1])/2
            elif abs(an-90)<tol: a[0]=b[0]=(a[0]+b[0])/2
    o=[]
    for q in p:
        if not o or np.hypot(q[0]-o[-1][0],q[1]-o[-1][1])>9: o.append(q)
    return o if len(o)>2 else p
def rect(p):
    q=np.float32(p); (cx,cy),(a,b),an=cv2.minAreaRect(q); aire=abs(cv2.contourArea(q)); f=aire/max(1,a*b)
    for v in(0,45,90,-45,-90):
        if abs(an-v)<13: an=v
    return cv2.boxPoints(((cx,cy),(a,b),an)).tolist(),f,min(a,b),max(a,b)
def faire(n):
    cx=CX[n]; d=np.load(f'../h/{n}.npz'); G=d['G'].astype(np.float32); N=d['N']; h,w=N.shape; z=np.arange(G.shape[2])*8+4
    carte=cv2.imread('../carte.png',-1)[:,:,3]; k=8
    W2,H2=2*HX//4,2*HY//4   # masque des bâtiments à 4 u/px
    M=np.float32([[1024/21504*4,0,(cx-HX+10752)/21504*1024-.5],[0,1024/21504*4,(10752-HY)/21504*1024-.5]])
    bh=cv2.GaussianBlur(cv2.warpAffine(carte.astype(np.float32),M,(W2,H2),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_CUBIC),(0,0),3)<90
    bat=cv2.resize(bh.astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA)>0
    # --- relief : la hauteur la plus fréquente, hors objets
    hi=388 if n=='bleue' else 260; lo=252 if n=='bleue' else 132
    T=G.sum(2); dom=z[G.argmax(2)].astype(np.float32); sol0=np.load(f'../h/sol_{n}.npy')
    au=(G*(z[None,None]<=sol0[:,:,None]+26)).sum(2); s3=lambda a:cv2.blur(a.astype(np.float32),(3,3)); F=1-s3(au)/np.maximum(s3(T),1e-3); F[s3(T)<.3]=np.nan
    # là où un passage souterrain court sous le sol, on montre le sol du dessus, comme vu d'en haut
    X=np.arange(w)*C-HX+8; Y=HY-np.arange(h)*C-8; XX,YY=np.meshgrid(X,Y); zone=(abs(XX)>2380) if n=='bleue' else (XX<-1130)&(abs(YY)<900) if n=='jaune' else (XX>1230)&(XX<1950)&(abs(YY)<560)
    H_=G*(z>hi-24)*(z<hi+60); zone&=nd.uniform_filter(H_.sum(2),5)>.05; dom=np.where(zone,z[nd.uniform_filter(H_,(5,5,0)).argmax(2)],dom); print(n,'dessus',zone.sum())
    ok=((T>2)|zone)&~((np.nan_to_num(F,nan=1)>.72)&~zone)&~bat&(dom<hi+60)
    i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); g=nd.median_filter(dom[tuple(i)],5)
    if n=='bleue':   # sous le pont : on garde la rue
        X=np.arange(w)*C-HX+8; Y=HY-np.arange(h)*C-8; XX,YY=np.meshgrid(X,Y); g=np.where((abs(YY)<240)&(abs(XX)<560),lo+4,g); g=np.where((abs(YY)<230)&(abs(XX)>=560)&(abs(XX)<2150),np.where(abs(XX)>1100,hi,g),g)
    for v,(a,b) in {hi:(hi-14,hi+14),lo:(lo-10,lo+12)}.items(): g=np.where((g>a)&(g<b),v,g)
    g=nd.gaussian_filter(g,.7)
    if n=='bleue':   # les deux descentes de métro, le long du pont : même place et même pente que les positions relevées, bords nets
        for q in(1,-1):
            U,V=XX*q,YY*q; z_=(U>820)&(U<1880)&(V>200)&(V<680); g=np.where(z_&(g<hi),hi,g)
            t=(U>1040)&(U<1800)&(V>236)&(V<372); g=np.where(t,np.clip(68+(U-1160)/640*320,68,hi),g)
    # --- murets et objets restants
    noir=(cv2.blur(N,(3,3))<.35); noir=nd.binary_opening(noir,np.ones((3,3)))
    m=(np.nan_to_num(F,nan=0)>.78)&~bat
    np.savez(f'{n}_brut.npz',F=F,g=g,bat=bat,noir=noir)
    # --- intérieurs : les pièces dessinées en creux sur le plan
    fer=cv2.morphologyEx(bh.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(75,75)))>0
    l,q=nd.label(bh); aires=nd.sum(bh,l,range(1,q+1)); minces=np.zeros_like(bh)
    er=nd.binary_erosion(bh,np.ones((3,3)),iterations=9)
    for j in range(1,q+1):
        c=l==j
        if not (er&c).any(): minces|=c
    piece=np.zeros_like(bh); l2,q2=nd.label(cv2.morphologyEx(minces.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(66,66))))
    for j in range(1,q2+1):
        yx=np.argwhere((l2==j)&minces)
        if len(yx)<200: continue
        t=np.zeros(bh.shape,np.uint8); cv2.fillConvexPoly(t,cv2.convexHull(yx[:,::-1].astype(np.int32)),1)
        if t.sum()*16<900*900: piece|=(t>0)&~bh
    J={'cx':cx,'hi':hi,'lo':lo,'murs':[[droit(e),[droit(t) for t in q]] for e,q in contours(minces,4,11,900)],'bats':[[droit(e),[droit(t) for t in q]] for e,q in contours(bh&~minces,4,11,1500)]}
    # murets : contours lissés de la zone « jamais au sol »
    up=cv2.resize(np.nan_to_num(F,nan=0).astype(np.float32),(w*4,h*4),interpolation=cv2.INTER_CUBIC); J['F']=[]
    l,q=nd.label(m,np.ones((3,3)))
    for j in range(1,q+1):
        c=l==j; a=c.sum()
        if a<8: continue
        big=cv2.resize(cv2.dilate(c.astype(np.uint8),np.ones((3,3))),(w*4,h*4),interpolation=0)>0
        ps=G[c].sum(0); fl=np.median(g[c]); sel=z>max(fl,0)+30; pk=float(z[sel][ps[sel].argmax()]) if ps[sel].sum()>0 else fl+48
        y,x=np.nonzero(c)
        for p in contours(big&(up>.80),4,16,900):
            rc,f,pt,gd=rect(p[0]); colle=float(cv2.dilate(bat.astype(np.uint8),np.ones((5,5)))[c].mean())
            if f>.58: p=[rc,[]]
            elif colle>.35 or pt>330: continue
            elif pt>150 or f<.4 or (n!='verte' and abs(x.mean()*C-HX)>1150): continue
            else: p=[droit(p[0],14),[]]
            J['F'].append({'f':f,'pt':pt,'gd':gd,'colle':colle,'p':p,'z':pk,'sol':float(fl),'c':[float(x.mean()*C-HX+8),float(HY-y.mean()*C-8)],'a':int(a),'b':[float(x.min()*C-HX),float(x.max()*C-HX+16),float(HY-y.max()*C-16),float(HY-y.min()*C)]})
    nb=cv2.resize((noir&~cv2.dilate(bat.astype(np.uint8),np.ones((3,3))).astype(bool)).astype(np.uint8)*255,(W2,H2),interpolation=cv2.INTER_CUBIC)>127
    J['noirs']=contours(nb,4,8,9000)
    json.dump(J,open(f'{n}.json','w'))
    # --- sol peint
    H,W=2*HY//S,2*HX//S; R=lambda a,i=cv2.INTER_LINEAR:cv2.resize(a.astype(np.float32),(W,H),interpolation=i)
    B=R(bh)>.5; dist=cv2.distanceTransform((~B).astype(np.uint8),cv2.DIST_L2,5)*S; dc=cv2.distanceTransform((~cv2.morphologyEx(B.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((110,110))).astype(bool)).astype(np.uint8),cv2.DIST_C,3)*S; g2=R(g); P=R(piece)>.5
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx*S-HX; Y=HY-yy*S
    f1=fbm(H,W,160,1); f2=fbm(H,W,24,9,3); f3=fbm(H,W,5,20,2); bord=dc if n!='jaune' else dc+(f2-.5)*10
    def mel(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
    col=lambda *c:np.ones((H,W,3),np.float32)*np.float32(c)
    ang=lambda pas,ep:np.minimum(abs((X+4000)%pas-pas/2),abs((Y+4000)%pas-pas/2))
    joint=lambda pas,ep:((np.minimum((X+4000)%pas,(Y+4000)%pas))<ep)
    def paves(c1,c2,px=30,py=18):
        r=np.floor((Y+4000)/py); u=(X+4000)+(r%2)*px/2; cc=np.floor(u/px); hz=np.modf(abs(np.sin(r*12.9898+cc*78.233)*43758.5453))[0]; j=((u%px)<2.6)|(((Y+4000)%py)<2.6)
        o=mel(col(*c1),col(*c2),hz.astype(np.float32)); o[j]*=.62; return o
    bas_=(g2<(hi+lo)/2+20)
    lane=np.array({k:v for k,v in json.load(open('../lanes.json')).items()}[n]); pts=np.stack([(lane[:,0]-cx+HX)/S,(HY-lane[:,1])/S],1); L=np.zeros((H,W),np.uint8); cv2.polylines(L,[np.int32(pts*8)],False,255,1,cv2.LINE_AA,3); dl=cv2.distanceTransform(255-(L>40).astype(np.uint8)*255,cv2.DIST_L2,5)*S
    asph=mel(col(74,76,92),col(98,98,112),f1*.8+f3*.35)
    trot=mel(col(142,136,138),col(168,160,156),f2); trot[joint(64,3)]*=.74
    if n=='bleue':
        A=mel(asph,trot,(152-bord)/4)
        A[(bord>148)&(bord<158)]=(182,176,172)
        rue=(bord>165)
        for s_ in(1,-1):   # passages piétons et lignes
            zc=rue&(abs(Y*s_-1130)<62)&(abs(X)<330)&(((X+4000)%56)<30); A[zc]=mel(A,col(206,204,200),.55+.5*(f3-.3))[zc]
            zc=rue&(abs(X*s_-1130+0)<62)&(abs(abs(Y)-420)<150)&(((Y+4000)%56)<30); A[zc]=mel(A,col(206,204,200),.4+.5*(f3-.3))[zc]
            zl=rue&((abs(X)<5))&(((Y+4000)%120)<64)&(abs(Y)>240)&(abs(abs(Y)-1130)>90); A[zl]=mel(A,col(206,204,198),.45+.7*f3)[zl]; zj=(dist>0)&(bord>172)&(bord<181)&(abs(X)<1000); A[zj]=mel(A,col(206,164,62),.35+.6*f3)[zj]
            zs=(abs(abs(Y)-1035)<8)&(abs(X)<330)&rue; A[zs]=mel(A,col(206,204,200),.6)[zs]
        co=(64,150,205)
    elif n=='jaune':
        terre=mel(col(112,90,70),col(142,117,90),f1); terre=mel(terre,col(82,62,50),np.clip((f2-.55)*3,0,.45)); terre=mel(terre,col(100,86,92),np.clip((fbm(H,W,90,40)-.58)*3,0,.45)*np.clip((X-500)/300,0,1))
        for o in(-46,46): t=abs(dl+0*X-abs(o)); terre=mel(terre,col(86,64,46),np.clip(1-t/12,0,1)*.55)
        haut=mel(paves((104,94,88),(132,118,106)),col(120,104,88),f1*.35); haut=mel(haut,mel(col(140,122,104),col(158,140,118),f2),(120-bord)/4*(1)); haut[(bord>116)&(bord<126)]=(92,80,70)
        A=mel(haut,terre,(( (hi+lo)/2+44)-g2+(f2-.5)*50)/26)
        mar=(g2>lo+12)&(g2<hi-8)&(X<900)&(X>-1050)&(abs(Y)>560)&(abs(Y)<1250); bois=mel(col(116,86,60),col(146,110,78),f2); bois[(g2%16)<4.5]*=.45; A[mar]=bois[mar]
        quai=(X<-1240)&(abs(Y)<860)   # le quai en planches
        pl=mel(col(112,84,60),col(142,108,78),np.modf(abs(np.sin(np.floor((Y+4000)/26)*12.9)*4375.5))[0].astype(np.float32)); pl[((Y+4000)%26)<3]*=.5; A[quai]=pl[quai]
        co=(222,186,64)
    else:
        herbe=mel(col(58,88,54),col(92,124,66),f1*.8+f3*.3); herbe=mel(herbe,col(44,68,48),np.clip((f2-.55)*3,0,.7))
        pierre=mel(paves((136,140,130),(164,164,150),44,34),col(150,150,136),f1*.4)
        haut=mel(asph*np.float32([.98,1.02,.98]),trot*np.float32([.96,1,.95]),(132-bord)/4); haut[(bord>128)&(bord<138)]=(176,176,164)
        larg=235+(f1-.5)*170; ch=np.maximum((larg-dl)/18,np.minimum(np.minimum((120+(f1-.5)*70-abs(Y+(f1-.5)*60)),900-X),X+420)/18); ch=np.maximum(ch,(150-np.hypot(X-600,Y+0)/2.2)/20)
        parc=mel(herbe,pierre,ch); 
        bordc=np.clip(1-abs(ch-.1)*1.2,0,1); parc=mel(parc,col(108,110,100),bordc*.7)
        A=mel(haut,parc,(((hi+lo)/2+44)-g2+(f2-.5)*30)/20)
        ouest=(X<-900)&(g2<hi-24); eau=np.clip((86-g2)/16,0,1)*ouest; A=mel(A,col(52,70,48),eau*.6)
        co=(98,196,104)
    A[P]=(paves((126,92,62),(152,112,76),120,22) if n!='bleue' else paves((128,108,96),(150,128,112),60,60))[P]
    st=(dl<9)&~P&(~B)&((g2>hi-20)|(n=='bleue')); A[st]=mel(A,col(*co),.62+.5*(f3-.4))[st]
    A*=(np.clip(dist/70,0,1)*.28+.72)[...,None]; A*=(.9+.2*f1)[...,None]
    cv2.imwrite(f'{n}_sol.png',np.clip(A,0,255).astype(np.uint8)[:,:,::-1]); cv2.imwrite(f'../crit/sol_{n}.jpg',cv2.resize(np.clip(A,0,255).astype(np.uint8)[:,:,::-1],(1392,960),interpolation=cv2.INTER_AREA))
    print(n,len(J['murs']),len(J['bats']),len(J['F']),len(J['noirs']))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as e: list(e.map(faire,sys.argv[1:] or CX))
