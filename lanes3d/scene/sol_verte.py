"""Sol peint de Greenwich : allées de grandes dalles pâles aux bords irréguliers, pelouses vert sombre, canal. Écrit verte_sol.png et verte_masques.npz."""
import numpy as np,cv2,json,os
ICI=os.path.dirname(os.path.abspath(__file__)); HX=2784;HY=2560;S=2;W,H=2*HX//S,2*HY//S; hi,lo=260,132
D=np.load(f'{ICI}/verte_brut.npz'); g=D['g']; bat=D['bat']
def bruit(pas,graine):
    r=np.random.default_rng(graine); q=r.random((H//pas+4,W//pas+4)).astype(np.float32); return cv2.resize(q,(W+3*pas,H+3*pas),interpolation=cv2.INTER_CUBIC)[pas:pas+H,pas:pas+W]
def fbm(pas,graine,n=4):
    s=0;a=1;t=0
    for i in range(n):
        s=s+a*bruit(max(2,pas),graine+i); t+=a; a*=.55; pas//=2
        if pas<2: break
    return s/t
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx*S-HX;Y=HY-yy*S; mel=lambda a,b,t:a*(1-np.clip(t,0,1)[...,None])+b*np.clip(t,0,1)[...,None]; col=lambda *c:np.ones((H,W,3),np.float32)*np.float32(c)
gr=lambda a,i=cv2.INTER_LINEAR:cv2.resize(a.astype(np.float32),(W,H),interpolation=i)
G=gr(g);B=gr(bat)>.5; f1,f2,f3,f4=fbm(90,1),fbm(24,9,3),fbm(6,20,2),fbm(220,5)
dist=lambda m:cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)*S      # distance à un masque
wx,wy=X+(fbm(110,31,3)-.5)*70,Y+(fbm(110,32,3)-.5)*70                                 # bords et joints ondulent, comme peints à la main
jx,jy=X+(fbm(110,31,3)-.5)*20,Y+(fbm(110,32,3)-.5)*20      # les joints des dalles ondulent à peine
def ell(x,y,rx,ry,rot=0): q=np.radians(rot); u,v=(wx-x)*np.cos(q)+(wy-y)*np.sin(q),-(wx-x)*np.sin(q)+(wy-y)*np.cos(q); return (np.hypot(u/rx,v/ry)-1)*min(rx,ry)
def rect(x0,x1,y0,y1,r=40): dx=np.maximum(np.maximum(x0+r-wx,wx-x1+r),0);dy=np.maximum(np.maximum(y0+r-wy,wy-y1+r),0); return np.hypot(dx,dy)-r
def capsule(pts,r):
    d=np.full((H,W),1e9,np.float32)
    for (a,b),(c,e) in zip(pts,pts[1:]): t=np.clip(((wx-a)*(c-a)+(wy-b)*(e-b))/((c-a)**2+(e-b)**2),0,1); d=np.minimum(d,np.hypot(wx-a-t*(c-a),wy-b-t*(e-b)))
    return d-r
U=lambda *a:np.minimum.reduce(a)
# ---- le parc en contrebas : tout est allée, sauf les îlots de pelouse vus sur les photos (négatif = pelouse)
parc=G<hi-26
ilots=U(ell(715,325,185,150),ell(-90,345,250,170),ell(-60,-350,215,150),ell(700,-325,175,135),ell(-545,-640,190,150),ell(-190,-830,120,78),ell(365,-850,125,95,45),ell(690,-600,90,60,45),ell(560,650,120,60),ell(470,740,130,70),ell(-500,680,260,80),ell(960,-470,90,130,30),ell(1000,470,70,200,15))
ouest=np.maximum(wx+190,-U(capsule([(-60,560),(-330,560),(-640,420),(-1000,330),(-1500,250)],92),capsule([(-60,-560),(-330,-480),(-700,-420),(-1100,-380),(-1500,-300)],88),capsule([(-250,560),(-175,400),(-235,210),(-200,0),(-245,-190),(-190,-340),(-300,-520)],88)))   # à l'ouest c'est l'herbe qui domine, avec trois sentiers
pel=U(ilots,ouest)
kq_=np.minimum(np.hypot(X-425,Y-502),np.hypot(X-78,Y+648))<120; murs=dist(~kq_&((np.nan_to_num(D['F'],nan=0)>.72).repeat(8,0).repeat(8,1)[:H,:W]&(abs(Y)>500)|B)); pel=np.where((abs(X)<1100),np.minimum(pel,murs-46+(f1-.5)*50),pel)
entree=U(rect(560,760,-860,-600),capsule([(-60,-760),(-70,-1000),(-45,-1300)],85),rect(600,760,740,1000),rect(140,380,640,1000),rect(1020,1260,170,300),rect(1020,1260,-330,-170)); pel=np.maximum(pel,-entree); kq=np.minimum(ell(425,502,95,95),ell(78,-648,95,95)); pel=np.where(kq<0,60,pel)      # pas d'herbe sous les kiosques
# ---- les rues du haut : dalles, et bandes de pelouse au pied des murs
haut_=U(rect(1050,1345,1300,1660,90),rect(960,1345,1040,1330,90),rect(600,690,1790,2330,30),rect(200,560,1700,1800,40),rect(-470,-110,-1690,-1230,60),rect(1080,1600,-1500,-1050,80),rect(1400,1640,-2560,-1700,60),rect(1650,2030,-540,570,30),rect(1360,1560,560,1000,60),rect(1240,1640,-660,-540,40),
    ell(560,-1430,110,60,-45),rect(-1290,-690,1540,1600,20),rect(-2784,-2690,-1300,400,50),rect(-480,-240,1550,1700,60),rect(1000,1330,2020,2500,60),
    capsule([(272,1040),(282,1330),(272,1530),(160,1690)],62),rect(45,250,1610,1800,50),capsule([(-400,905),(-60,915),(110,925)],40))      # pelouses autour de l'octogone (image officielle)
haut_=np.maximum(haut_,-U(rect(1160,1400,1660,2100,30)))
pl=np.where(parc,pel,haut_); tw=np.clip((-X-1060)/340,0,1); pl=np.where(parc,np.clip(pl,-60,60)*(1-tw)+np.maximum(-40,-capsule([(-1100,-330),(-1500,-250),(-2000,-330),(-2784,-300)],80))*tw,pl)      # raccord fondu avec les berges du canal
herbe=(pl<0)&~B
# ---- couleurs
def dalles(px,py,graine):
    r=np.random.default_rng(graine); lig=np.floor((jy+6000)/py); dec=r.random(4096)[(lig.astype(int)*7)%4096].astype(np.float32); u=(jx+6000)/px+dec; c=np.floor(u); t=r.random(65536)[((lig*131+c*17).astype(int))%65536].astype(np.float32)
    j=np.minimum(np.minimum(np.mod(u,1),1-np.mod(u,1))*px,np.minimum(np.mod(jy+6000,py),py-np.mod(jy+6000,py))); return t,j
t,j=dalles(230,165,3); al=mel(col(138,160,164),col(164,184,186),t*.5+f1*.5); al=mel(al,col(118,134,138),np.clip((f2-.55)*1.4,0,.26)); al=mel(al,col(172,186,182),np.clip((f3-.55)*1.2,0,.14)); al=al*(.955+.075*t)[...,None]      # dalles franchement distinctes, peu de nuages
joint=np.clip(1-j/2.6,0,1)*np.clip((f2-.42)*4,.12,.8); al=mel(al,col(100,114,116),joint*.35); al=mel(al,col(120,132,130),np.clip(1-j/9,0,1)*.09)
touche=np.clip((fbm(46,88,3)-.47)*14,0,1); al=al*(.955+.09*touche)[...,None]          # larges coups de pinceau
fis=abs(fbm(130,77,4)-.5); al=mel(al,col(88,100,100),np.clip(1-fis/.0035,0,1)*np.clip((f1-.5)*6,0,1)*.12)     # quelques fissures, à peine
he=mel(col(48,92,68),col(64,120,84),f1*.8+f4*.2); he=mel(he,col(122,196,128),np.clip(1+pl/80,0,1)**1.4*.85)      # dégradé lisse : vif au bord, sombre au cœur
terre=mel(col(96,84,66),col(126,112,88),f2); he=mel(he,terre,np.clip((f4-.62)*6,0,.6))
al=mel(al,al*np.float32((1.03,1.08,1.08)),parc*1.);          # allées du parc plus sombres que les rues
A=al.copy(); b=np.clip(pl,0,99); so=np.minimum.reduce([np.hypot(X-x,Y-y) for x,y in((-85,314),(715,337),(-88,-348),(686,-327))]); he=mel(he,col(26,48,42),np.clip(1-(so-60)/75,0,1)*.8); r=np.random.default_rng(5); pts=np.zeros((H,W),np.uint8)+255; q=r.integers(0,[W,H],(int(W*H*S*S/62**2),2)); pts[q[:,1],q[:,0]]=0
_,lab=cv2.distanceTransformWithLabels(pts,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); bord=(cv2.morphologyEx(lab.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0)
band=(b>0)&(b<17); A=np.where(band[...,None],mel(al*1.09,col(102,112,108),(bord|(b>14.5))*.62),A)            # bordure de pierres inégales
under=(abs(Y)<105)&(X>-420)&(X<1130)&parc; A=mel(A,terre*.62,under*.6*np.clip(f2*1.6,0,1))
A=np.where(herbe[...,None],he,A)
# rue du nord : rangs de grandes dalles rectangulaires décalées, joints fins et pâles, quelques joints creusés (V003, V006, V009, V018)
nord=np.clip((Y-1010)/120,0,1)*np.clip((X-200)/120,0,1)*(~parc); t4,j4=dalles(212,128,41); dn=mel(col(98,124,128),col(124,152,154),t4*.75+f1*.3); dn=mel(dn,col(150,176,176),np.clip((f3-.55)*1.2,0,.14)); dn=dn*(.95+.1*touche)[...,None]
dn=mel(dn,col(168,190,190),np.clip(1-abs(j4-5)/4,0,1)*np.clip((f1-.42)*3,0,.30)); dn=mel(dn,col(92,112,118),np.clip(1-j4/2.2,0,1)*np.clip(.55+(f2-.5)*3,.3,.9)); A=np.where(((nord>.5)&(b>17))[...,None],dn,A)
# le reste de la ville : trottoirs et chaussée plus gris, plus bruns
t2,j2=dalles(150,110,8); ville=mel(col(118,114,108),col(146,140,130),t2*.5+f1*.5); ville=mel(ville,col(72,72,72),np.clip(1-j2/3,0,1)*.7); loin=np.clip((-X-1350)/250,0,1)*(~parc); A=np.where(herbe[...,None],A,mel(A,ville,loin))
# le canal : eau verte immobile, berges de pierre
eau=np.clip((92-G)/14,0,1)*(X<-1330); A=mel(A,mel(col(38,58,56),col(58,84,72),f1),eau*.9)
# planchers du pavillon (planches) et de l'église (carreaux)
pav=(X>-1235)&(X<-740)&(Y>570)&(Y<1525)&(Y>570+np.maximum(0,X+930)*.9); u=np.floor((X+4000)/24); h_=np.modf(abs(np.sin(u*12.9)*4375.5))[0]; pla=mel(col(94,90,62),col(122,114,80),h_*.7+f2*.4); pla[(np.mod(X+4000,24)<2.4)|(np.mod(Y+h_*400,210)<2.6)]*=.5; A=np.where(pav[...,None],pla,A)
egl=(X>360)&(X<1008)&(Y<-1550)&((X>496)&(X<892)|(Y<-1935))&~B; t3,j3=dalles(104,78,21); dal=mel(col(52,38,32),col(84,62,48),t3*.45+f2*.6); dal=mel(dal,col(26,20,18),np.clip(1-j3/2.2,0,1)*.7); A=np.where(egl[...,None],dal,A)
# plancher roux et usé de la bibliothèque
bib=((X>-1760)&(X<-724)&(Y>-1990)&(Y<-1066)|(X>1345)&(X<1905)&(Y>1800)&(Y<2300))&~B; u=np.floor((Y+4000)/30); h_=np.modf(abs(np.sin(u*7.7)*4375.5))[0]; pl2=mel(col(98,72,58),col(128,98,80),h_*.5+f2*.6); pl2=mel(pl2,col(150,120,98),np.clip((f1-.55)*3,0,.45)); pl2[(np.mod(Y+4000,30)<1.8)|(np.mod(X+h_*500,260)<2)]*=.55; t5,j5=dalles(100,100,33); tc=mel(col(84,50,36),col(112,68,50),t5*.7+f2*.4); tc=mel(tc,col(44,28,22),np.clip(1-j5/2.6,0,1)*.7); A=np.where((bib&(X<0))[...,None],tc,A); A=np.where((bib&(X>0))[...,None],mel(pl2,np.repeat(pl2.mean(2,keepdims=True),3,2),bib*.3),A)
for x,y,a,b,k in((905,1885,95,75,.62),(-300,-1800,80,70,.5),(425,502,92,92,.45),(78,-648,135,135,.55),(-85,314,100,100,.35),(715,337,100,100,.35),(-88,-348,100,100,.35),(686,-327,100,100,.35)): A*=(1-k*np.clip(1.6-1.3*np.hypot((X-x)/a,(Y-y)/b),0,1))[...,None]      # ombres de contact peintes, larges et presque noires (V009, V054)
A*=(.93+.14*f4)[...,None]; A*=(np.clip(dist(B)/60,0,1)*.2+.8)[...,None]
fon=np.where(parc,.80,1.)*(1-np.clip((-1080-Y)/160,0,1)*np.clip((X+760)/60,0,1)*(1-.60/np.where(parc,.80,1.))); fon=cv2.GaussianBlur(fon.astype(np.float32),(0,0),9); A=np.where((herbe|egl|bib|pav)[...,None],A,A*fon[...,None])      # dalles x0,80 dans le parc, x0,60 dans la cour du sud
cv2.imwrite(f'{ICI}/verte_sol.png',np.clip(A,0,255).astype(np.uint8)[:,:,::-1])
np.savez_compressed(f'{ICI}/verte_masques.npz',herbe=herbe,dalle=~herbe&~B&~pav&(eau<.3),pel=pl[::4,::4].astype(np.float32))
