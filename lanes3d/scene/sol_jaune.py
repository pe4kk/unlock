"""Sol peint de la lane jaune (York : Docks) : cour de terre brune et vieux pavés, rues usées, trottoirs, passage piéton, quai.
Écrit jaune_sol.png et masque_jaune_*.png (terre, pavés). Même cadrage que prep.py : 2 unités par pixel."""
import cv2,json,math,os,numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)); HX,HY,S=2784,2560,2; W,H=2*HX//S,2*HY//S
J=json.load(open(f'{ICI}/jaune.json')); D=np.load(f'{ICI}/jaune_brut.npz'); g=D['g'].astype(np.float32); hi,lo=J['hi'],J['lo']
def bruit(pas,n,oct=4):
    s=0;a=1;t=0
    for i in range(oct):
        if pas<1: break
        r=np.random.default_rng(n+i).random((H//pas+3,W//pas+3)).astype(np.float32); s=s+a*cv2.resize(r,(W+2*pas,H+2*pas),interpolation=cv2.INTER_CUBIC)[pas:pas+H,pas:pas+W]; t+=a; a*=.55; pas//=2
    return s/t
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx*S-HX; Y=HY-yy*S; G2=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
B=np.zeros((H,W),np.uint8); P=lambda p:np.int32([[(a+HX)/S,(HY-b)/S] for a,b in p])
for e,t in J['bats']+J['murs']: cv2.fillPoly(B,[P(e)]+[P(q) for q in t],1)
ferme=cv2.morphologyEx(B,cv2.MORPH_CLOSE,np.ones((115,115),np.uint8)); dist=cv2.distanceTransform(1-B,cv2.DIST_L2,5)*S; dc=cv2.distanceTransform(1-ferme,cv2.DIST_L2,5)*S
f1,f2,f3,f4=bruit(170,1),bruit(26,9,3),bruit(5,20,2),bruit(60,33)
c=lambda *v:np.ones((H,W,3),np.float32)*np.float32(v)
def mel(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def paves(px,py,c1,c2,joint=.55,ep=3,onde=5):
    """rangs de pavés irréguliers, peints à gros traits"""
    x,y=X+4000+(f2-.5)*onde*2,Y+4000+(f4-.5)*onde*3; r=np.floor(y/py); u=x+(r%2)*px/2; k=np.floor(u/px); h=np.modf(abs(np.sin(r*12.9898+k*78.233)*43758.5453))[0]; o=mel(c(*c1),c(*c2),h); o*=(.93+.14*np.modf(h*7.3)[0])[...,None]; j=(u%px<ep)|(y%py<ep); o[j]*=joint; return o
# cour : terre tassée, traînées plus claires là où l'on passe, plaques de vieux pavés, taches humides
terre=mel(c(118,84,56),c(146,108,74),f1*1.1); terre=mel(terre,c(92,64,44),(f4-.52)*4*.28); terre=mel(terre,c(160,122,86),(f2-.62)*4*.5)
pv=paves(27,20,(112,82,58),(142,106,76),.62); mp=np.clip((bruit(150,71,3)-.60)*9,0,1)*np.clip((f2-.28)*4,0,1); mp*=(X>-1050)&(X<900)
cour=mel(terre,pv,mp*.3); cour=mel(cour,c(66,50,42),(bruit(70,55,3)-.67)*14*.12)
# rues : revêtement brun usé, coulures, pièces rapportées
rue=mel(c(120,90,66),c(146,112,82),f1*.7+f3*.35); rue=mel(rue,c(92,70,54),(f4-.55)*4*.34); rue=mel(rue,paves(34,17,(120,90,68),(140,108,82),.72,2.4),np.clip((bruit(210,88,2)-.60)*7,0,.5)); rue=mel(rue,c(84,66,54),(bruit(110,42,3)-.66)*16*.16)
rue=mel(rue,rue*np.float32((.70,.64,.58)),np.clip((bruit(320,61,3)-.40)*3.2,.18,.85)); rue=mel(rue,rue*1.12,np.clip((f4-.58)*5,0,.8))   # terre brune brossée, larges plages sombres (J098, J121)
dalle=mel(c(134,107,82),c(152,123,96),f2); j=(np.minimum((X+4000)%72,(Y+4000)%72))<3; dalle[j]*=.87; dalle=mel(dalle,c(118,92,70),(f4-.55)*3*.5)
dc=cv2.GaussianBlur(dc,(0,0),7); larg=112+(f4-.5)*2; haut=mel(rue,dalle,(larg-dc)/3); bord=(dc>larg-2)&(dc<larg+9); haut[bord]=mel(haut,c(176,146,114),.8)[bord]; cani=(dc>larg+9)&(dc<larg+26); haut[cani]*=.74
qx=(X<-1130)&(abs(Y)<760); haut[qx]=mel(c(104,74,50),c(126,92,64),f2)[qx]
# lignes : passage piéton en haut de l'escalier sud, filets blancs, rails dans le pavé
us=np.clip(.75+(f3-.45)*1.6-(f4-.4),.0,1)
z=(X>-930)&(X<-110)&(abs(Y+1040)<34)&(((X+4000)%58)<30); haut[z]=mel(haut,c(190,168,138),us*.55)[z]
z=(X>-250)&(X<700)&(abs(Y-1330)<30)&(((X+4000)%58)<30); haut[z]=mel(haut,c(196,172,140),us*.35)[z]
# place de livraison au pied des Docks : épis à 45 degrés entre deux filets, mot peint presque effacé (J125, image officielle)
hz=(X>-268)&(X<-208)&(Y<-1180)&(Y>-1412); z=(hz&((X-Y)%29<8))|((abs(X+271)<1.6)&(Y<-1176)&(Y>-1416))|((X>-930)&(X<-150)&(abs(Y+1084)<2)); haut[z]=mel(haut,c(198,176,144),us*.5)[z]
M_=np.zeros((60,400),np.uint8); cv2.putText(M_,'NO PARKING',(8,44),cv2.FONT_HERSHEY_DUPLEX,1.75,255,6,cv2.LINE_AA); mo=cv2.rotate(cv2.resize(M_,(96,15),interpolation=cv2.INTER_AREA),cv2.ROTATE_90_CLOCKWISE); q=np.zeros((H,W),np.float32); a,b=int((-304+HX)/S),int((HY+1202)/S); q[b:b+96,a:a+15]=mo/255.; haut=mel(haut,c(198,176,144),q*us*.6)
def filets(xc,ecart,cond,force):
    """paire de filets blancs usés qui s'incurvent avec la rue (J099, J118, J121)"""
    for d in(-ecart,ecart): z=(abs(X-xc-d)<2.8)&cond; haut[z]=mel(haut,c(206,190,162),us*force)[z]
filets(np.interp(Y,[-2600,-2208,-1870,-1500,-1180],[-1130,-1120,-1075,-960,-760])+(f2-.5)*7,7,Y<-1140,.42); filets(np.interp(Y,[1380,1920,2560],[60,150,320])+(f2-.5)*7,7,Y>1400,.4)
A=mel(haut,cour,((hi+lo)/2+30-G2+(f2-.5)*44)/20)
# flaques et taches humides de la cour (J077, image officielle)
eau=np.zeros((H,W),np.float32)
for x_,y_,r1,r2,an in((120,760,120,62,20),(-260,250,96,44,-30),(330,900,84,40,60),(560,250,110,52,10),(-420,-430,90,46,40),(80,-540,130,50,-12),(-820,60,80,40,80),(620,-330,86,40,35)):
    t=math.radians(an); u_,v_=(X-x_)*math.cos(t)+(Y-y_)*math.sin(t),-(X-x_)*math.sin(t)+(Y-y_)*math.cos(t); eau=np.maximum(eau,np.clip((1-np.hypot(u_/r1,v_/r2)+(f2-.5)*.9+(f4-.5)*.5)*5,0,1))
eau*=G2<lo+30; A=mel(A,c(66,57,52),eau*.62)
# chantier de l'est, plus bas : terre retournée plus grise
A=mel(A,mel(c(108,84,64),c(134,106,82),f4),np.clip((104-G2)/18,0,1)*.85)
# ornières de la voie : sable clair entre deux traces sombres
Z=np.array([(143,1920),(33,1152),(-126,387),(-305,0),(-484,-389),(-560,-800),(-631,-1280),(-870,-1870),(-913,-2560)],float); L=np.full((H,W),255,np.uint8); cv2.polylines(L,[P(Z)],False,0,1); dl=cv2.distanceTransform(L,cv2.DIST_L2,5)*S
A=mel(A,A*.80,np.clip(1-abs(dl-48)/(11+f2*8),0,1)*np.clip(f4*2-.5,0,1)); A=mel(A,A*1.10,np.clip(1-dl/70,0,1)*.6)
A*=(np.clip(dist/80,0,1)*.30+.70)[...,None]*(.90+.2*f1)[...,None]
A*=np.float32((.875,.905,.965)); B8=np.clip(A,0,255).astype(np.uint8); B8=cv2.bilateralFilter(B8,7,26,5); cv2.imwrite(f'{ICI}/jaune_sol.png',B8[:,:,::-1])
bas=np.clip(((hi+lo)/2+30-G2)/20,0,1); np.savez_compressed(f'{ICI}/jaune_masques.npz',eau=(eau*255).astype(np.uint8)[::2,::2],cour=(bas*255).astype(np.uint8)[::2,::2],pave=(np.maximum(mp*bas,0)*255).astype(np.uint8)[::2,::2])
