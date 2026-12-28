"""Sol peint de Broadway : asphalte gris bleuté, trottoirs en grandes dalles, zébras. 2 unités par pixel. python sol_bleue.py -> bleue_sol.png + bleue_masques.npz"""
import json,os,numpy as np,cv2
ICI=os.path.dirname(os.path.abspath(__file__)); HX,HY,S,C=2784,2560,2,16; W,H=2*HX//S,2*HY//S
J=json.load(open(f'{ICI}/bleue.json')); D=np.load(f'{ICI}/bleue_brut.npz'); rg=np.random.default_rng(7)
def bruit(pas,n=4,etire=1):
    a=np.zeros((H,W),np.float32); p=1;t=0
    for k in range(n): q=max(3,pas/2**k); a+=p*cv2.resize(rg.random((int(H*S/q/etire)+2,int(W*S/q)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); t+=p; p*=.55
    return a/t
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx*S-HX+1; Y=HY-yy*S-1; aX,aY=abs(X),abs(Y)
def poly(ps): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([((x+HX)/S*16,(HY-y)/S*16) for x,y in p]) for p in ps],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
def mel(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
col=lambda *c:np.ones((H,W,3),np.float32)*np.float32(c)
g=cv2.resize(D['g'].astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); bat=poly([e for e,_ in J['bats']+J['murs']])
f1,f2,f3=bruit(420),bruit(60,3),bruit(9,2); balai=cv2.GaussianBlur(bruit(22,3),(0,0),1); trace=bruit(26,2,14)
# trottoirs : tout ce qui n'est pas la chaussée
rue=np.maximum(poly([[(-395,-2560),(395,-2560),(395,2560),(-395,2560)]]),poly([[(-2784,-478),(2784,-478),(2784,478),(-2784,478)]]))
for s in(1,-1):   # les angles arrondis des carrefours, les poches de la rue basse
    rue=np.maximum(rue,poly([[(s*x,s*y) for x,y in [(380,640),(395,1030),(400,620),(560,478),(380,400)]],[(s*x,s*y) for x,y in [(-380,640),(-395,1030),(-400,620),(-560,478),(-380,400)]]]))
rue=np.maximum(rue,(aX>1660)*(aX<1760)*(aY>478)*0)
asph=mel(mel(col(66,73,98),col(98,105,130),f1*.75+f2*.35),mel(col(98,82,75),col(134,114,103),f1*.75+f2*.35),np.clip((aX-560)/260,0,1)*.85); asph=mel(asph,col(116,116,122),np.clip((f3-.62)*2.2,0,.5)); asph=mel(asph,col(48,49,58),np.clip((bruit(150,3)-.56)*3.2,0,.55)); asph*=(.93+.14*trace)[...,None]
def dalles(px,py,c1,c2,j=3):
    r=np.floor((Y+6000)/py); u=X+6000+(r%2)*px*.5; h=np.modf(abs(np.sin(r*12.9898+np.floor(u/px)*78.233)*43758.5453))[0].astype(np.float32); o=mel(col(*c1),col(*c2),h*.8+f2*.3); q=((u%px)<j)|(((Y+6000)%py)<j); o[q]*=.6; e=((u%px)<j+4)|(((Y+6000)%py)<j+4); o[e&~q]*=1.1; return o
trot=dalles(112,96,(107,94,85),(135,119,106)); trot=mel(trot,col(96,86,82),np.clip((f1-.5)*2,0,.5)); trot=mel(trot,col(176,160,140),np.clip((bruit(90,2,.5)-.66)*2,0,.22))
c_=bruit(90,3); trot=mel(trot,col(62,54,52),(abs(c_-.5)<.0045)*(bruit(300,2)>.53)*.75)                    # dalles fendues
trot=mel(trot,col(78,68,66),np.clip((bruit(70,2)-.72)*3,0,.45)); m_=cv2.distanceTransform((bat<.5).astype(np.uint8),cv2.DIST_L2,5)*S; trot=mel(trot,col(58,50,50),np.clip(1-m_/54+(f2-.5)*1.1,0,1)*.62)      # taches, pied des murs noirci
A=mel(trot,asph,rue)
def peins(m,c=(196,194,202),t=.9): 
    global A; m=np.clip((cv2.GaussianBlur(m,(0,0),1.3)-.5)*1.7+.5,0,1); A=mel(A,col(*c),m*t*np.clip(.55+1.3*(f2-.25)+.7*(f3-.4),0,1)*rue)
def trait(x0,y0,x1,y1,l): m=np.zeros((H,W),np.uint8); q=lambda x,y:(int((x+HX)/S*16),int((HY-y)/S*16)); cv2.line(m,q(x0,y0),q(x1,y1),255,max(1,l//S),cv2.LINE_AA,4); return m.astype(np.float32)/255
R=(rue>.5)
for s in(1,-1):
    peins(((aX<356)&(abs(Y*s-1130)<58)&((X+4000)%62<34)).astype(np.float32)); peins(((aX<356)&((abs(Y*s-1056)<6)|(abs(Y*s-1206)<6))).astype(np.float32))           # grands passages piétons
    peins(((aX<372)&(abs(Y*s-2286)<44)&((X+4000)%62<34)).astype(np.float32)); z=(aX<84)&(Y*s>1230)&(Y*s<1990); peins((z&(((Y*s+X*s*.55)+4000)%64<26)).astype(np.float32)); peins((((abs(aX-88)<6)&(Y*s>1230)&(Y*s<2000))).astype(np.float32))              # zébra central, sous le gardien
    peins(((aX<60)&(Y*s>2370)&(aY<2560)&(((Y*s-abs(X)*.8)+4000)%70<26)).astype(np.float32)); peins(((abs(aX-66)<5)&(Y*s>2370)).astype(np.float32))
    peins(((aX<356)&(abs(Y*s-590)<50)&((X+4000)%62<32)&(aX>60)).astype(np.float32),t=.8)                                                                    # passages de la rue basse
    peins(((abs(X*s-1135)<60)&(aY>240)&(aY<470)&((Y+4000)%58<30)).astype(np.float32),t=.8)
    peins(((X*s>96)&(X*s<470)&(abs(Y+20)<74)&((X+4000)%66<34)).astype(np.float32),t=.85); peins(((X*s>470)&(X*s<540)&(aY<190)&((Y*.9+X*s+4000)%74<28)).astype(np.float32),t=.7)
peins(((aX<74)&(aY<540)&(((Y+X*.7)+4000)%84<32)).astype(np.float32),t=.85); peins(((abs(aX-80)<6)&(aY<560)).astype(np.float32))                                # zébra sous le pont
for s in(1,-1):   # terre-pleins de béton arrondis (y 2150-2330) : le tapis clair au sol, le volume est dans la scène
    A=mel(A,mel(col(124,120,130),col(142,136,142),f2),poly([[(-70*1,s*1996),(70,s*1996),(70,s*2224),(-70,s*2224)]]))
# caniveau, plaques, rapiéçages
d=cv2.distanceTransform((rue>.5).astype(np.uint8),cv2.DIST_L2,5)*S; A=mel(A,col(40,40,48),np.clip(1-d/46+(f2-.5)*.5,0,1)*rue*.6); d2=cv2.distanceTransform((rue<=.5).astype(np.uint8),cv2.DIST_L2,5)*S; A=mel(A,col(160,150,146),((d2>0)&(d2<16)).astype(np.float32)*.8)
for _ in range(46):
    x,y=rg.uniform(-390,390),rg.uniform(-2500,2500)
    if rg.random()<.45: x,y=rg.uniform(-2700,2700),rg.uniform(-470,470)
    a,l=rg.uniform(40,150),rg.uniform(30,90); m=poly([[(x,y),(x+a,y+rg.uniform(-8,8)),(x+a,y+l),(x,y+l)]])*rue; A=mel(A,A*rg.choice([.78,.86,1.12]),m)
for x,y in((210,1500),(-240,-1620),(150,-2230),(-130,2240),(-180,330),(240,-520),(1400,-410),(-1420,410),(-60,-1240),(310,1900)): 
    r=np.hypot(X-x,Y-y); A=mel(A,col(58,56,66),(r<24).astype(np.float32)); A[(r<24)&(((X-x)%9<3)|((Y-y)%9<3))]*=.7; A[(r>22)&(r<27)]*=1.35
# intérieurs : planches et tapis
use=lambda m:np.clip((cv2.GaussianBlur(m,(0,0),13)+(f2-.5)*.8-.5)*2.2+.5,0,1)      # bords usés, pas coupés au cordeau
bois=dalles(150,24,(104,78,58),(134,102,74),2); salles=poly([[(-1300,1048),(-686,1048),(-686,1654),(-1300,1654)]]); A=mel(A,dalles(90,90,(148,128,108),(172,150,126),3),use(np.maximum(salles,poly([[(1300,-1016),(600,-1016),(600,-1640),(1300,-1640)]]))))
A=mel(A,bois,use(poly([[(568,1296),(1454,1296),(1454,1544),(568,1544)],[(-568,-1192),(-1454,-1192),(-1454,-1544),(-568,-1418)]])))
A=mel(A,dalles(60,60,(150,64,110),(180,84,130),3),poly([[(-560,-2150),(-1720,-2108),(-1720,-1880),(-560,-1880)]])*.9)
# derrière les immeubles, les cours sont plus sombres que les rues ; les halls et passages où l'on joue, un peu plus clairs
cour=cv2.GaussianBlur(((aX>650)&(aY>700)).astype(np.float32),(0,0),12); halls=cv2.GaussianBlur(poly([[(-1476,1048),(-686,1048),(-686,1654),(-1476,1654)],[(-1454,-1546),(-560,-1546),(-560,-1050),(-1454,-1050)],[(592,-1640),(1632,-1640),(1632,-1016),(592,-1016)],[(560,1240),(1454,1240),(1454,1560),(560,1560)],[(-1720,-2150),(-560,-2150),(-560,-1870),(-1720,-1870)],[(560,1890),(1400,1890),(1400,2150),(560,2150)]]),(0,0),18); A*=(1-.25*cour*(1-halls)+.1*halls)[...,None]
A=mel(A,mel(col(74,66,62),col(98,86,76),f2),poly([e for e,_ in J['bats']]))
# trace de la tyrolienne, discrète
Z=json.load(open(f'{ICI}/../mesures/lanes.json'))['bleue']; L=np.zeros((H,W),np.uint8); cv2.polylines(L,[np.int32([((x-J['cx']+HX)/S*8,(HY-y)/S*8) for x,y in Z])],False,255,4,cv2.LINE_AA,3)
np.savez_compressed(f'{ICI}/bleue_masques.npz',rue=(rue*255).astype(np.uint8),zip=L)
for s in(1,-1):   # au bout du pont, la chaussée claire continue jusqu'au bord du plan
    A=mel(A,mel(col(68,69,73),col(83,83,85),f2),poly([[(s*2120,-134),(s*2784,-134),(s*2784,134),(s*2120,134)]])*.9)
    for e in(1,-1): A=mel(A,col(116,111,100),trait(s*2140,e*142,s*2784,e*142,14)*.9)
A*=(.9+.2*bruit(700,2))[...,None]; cv2.imwrite(f'{ICI}/bleue_sol.png',np.clip(A,0,255).astype(np.uint8)[:,:,::-1])
