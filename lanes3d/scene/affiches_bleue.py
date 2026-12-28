"""Affiches et bannières de Broadway, dessinées ici (aucune image du jeu) : python affiches_bleue.py -> textures/bl_*.png"""
import os,math,random,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures'); S=2
I_='/usr/share/fonts/opentype/inter/Inter-%s.otf'; CA='/usr/share/fonts/truetype/crosextra/Caladea-%s.ttf'; JA='/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
def toile(l,h,c): i=Image.new('RGB',(l*S,h*S),c); return i,ImageDraw.Draw(i)
def ecrit(im,t,x,y,l,h,c,f=I_%'Black',rot=0):
    """texte étiré pour remplir exactement la case (x,y,l,h)"""
    p=ImageFont.truetype(f,200); b=p.getbbox(t); m=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(m).text((4-b[0],4-b[1]),t,font=p,fill=255)
    m=m.resize((int(l*S),int(h*S)),Image.LANCZOS)
    if rot: m=m.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(Image.new('RGB',m.size,c),(int(x*S),int(y*S)),m)
def pt(*a): return [(x*S,y*S) for x,y in a]
def ligne(d,p,c,w): 
    p=pt(*p); d.line(p,fill=c,width=int(w*S),joint='curve')
    for x,y in(p[0],p[-1]): r=w*S/2; d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def rond(d,x,y,r,c=None,o=None,w=2,ry=None): ry=ry or r; d.ellipse(((x-r)*S,(y-ry)*S,(x+r)*S,(y+ry)*S),fill=c,outline=o,width=int(w*S))
def cadre(d,l,h,c,m=8,w=4): d.rectangle((m*S,m*S,(l-m)*S,(h-m)*S),outline=c,width=w*S)
def fini(im,n,sale=.28,graine=1):
    """vieillit l'affiche : taches, coups de pinceau, bords usés"""
    a=np.asarray(im.resize((im.width//S*2,im.height//S*2),Image.LANCZOS)).astype(np.float32); h,w=a.shape[:2]; r=np.random.default_rng(graine)
    g=sum(cv2.resize(r.random((max(2,h//k),max(2,w//k))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*p for k,p in((160,.5),(50,.3),(14,.2)))
    v=cv2.resize(r.random((max(2,h//90),max(2,w//9))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a*=(1-sale+sale*1.6*(g*.7+v*.3))[...,None]; cv2.imwrite(f'{D}/bl_{n}.png',np.clip(a,0,255)[...,::-1])
def serpentin(d,P,W,c,n=90):
    """trait souple d'épaisseur variable passant par les points P"""
    t=np.linspace(0,len(P)-1,n); q=np.arange(len(P)); x,y,w=[np.interp(t,q,[a[k] for a in v]) if v is not W else np.interp(t,np.linspace(0,len(P)-1,len(W)),W) for k,v in((0,P),(1,P),(0,W))]
    for _ in range(3): x[1:-1]=(x[:-2]+2*x[1:-1]+x[2:])/4; y[1:-1]=(y[:-2]+2*y[1:-1]+y[2:])/4
    for a,b,r in zip(x,y,w): d.ellipse(((a-r)*S,(b-r)*S,(a+r)*S,(b+r)*S),fill=c)
def saxo(d,x,y,k,c,o):
    """saxophone à clés et ses deux serpents, tracés au ruban : bord orangé, corps doré, reflet clair"""
    q=lambda P:[(x+a*k,y+b*k) for a,b in P]; cl=tuple(min(255,int(v*1.0+26)) for v in c)
    corps=[(-30,-104),(-33,-60),(-34,0),(-34,60),(-28,104),(-4,134),(26,128),(44,98),(50,58),(58,18),(74,-14)]; w=[8,9,10,12,15,18,21,20,21,25,31]
    s1=[(-30,-104),(-28,-122),(-8,-132),(20,-140),(40,-158),(36,-184),(10,-190),(-20,-176),(-52,-168)]; s2=[(-24,-108),(2,-116),(34,-112),(54,-128),(50,-150)]; s3=[(-8,-196),(14,-214),(-10,-226),(-34,-216),(-52,-238)]
    for P,L,g in((s1,[9,9,10,10,10,9,8,8,6],0),(s2,[8,8,7,6,5],0),(s3,[8,8,8,7,5],0),(corps,w,0)):
        serpentin(d,q(P),[(v+2.4)*k for v in L],o); serpentin(d,q(P),[v*k for v in L],c); serpentin(d,q([(a-2,b-1) for a,b in P]),[v*.42*k for v in L],cl)
    for a,b in((-54,-168),(-54,-240)): rond(d,x+a*k,y+b*k,11*k,c,o,1.6,7.4*k); rond(d,x+(a-4)*k,y+(b-2)*k,1.8*k,o)
    d.polygon(pt(*q([(44,6),(72,-52),(110,8),(92,24)])),fill=c,outline=o); serpentin(d,q([(56,-2),(74,-34),(98,8)]),[5*k,4*k,4*k],cl)      # pavillon
    for i in range(7): rond(d,x+(-34+(i>4)*3)*k,y+(-62+i*24)*k,8.4*k,cl,o,1.8); rond(d,x+(-34+(i>4)*3)*k,y+(-62+i*24)*k,3.4*k,c,o,1)
    serpentin(d,q([(-14,-70),(-12,0),(-12,70)]),[1.6*k]*3,o); serpentin(d,q([(-50,-40),(-52,20),(-50,76)]),[1.4*k]*3,o)
def sirene():
    # HEX JAZZ RECORDS : saxophone doré sur orange, fumée
    l,h=200,560; im,d=toile(l,h,(196,92,34)); d.rectangle((0,0,l*S,74*S),fill=(176,72,32)); ecrit(im,'HEX',36,18,128,48,(240,226,196))
    saxo(d,92,300,.98,(236,186,84),(204,118,48)); ecrit(im,'JAZZ',14,448,172,46,(52,24,20)); ecrit(im,'RECORDS',14,500,172,40,(52,24,20)); cadre(d,l,h,(92,40,24),4,3); fini(im,'jazz')
    # ZAP SODA : bouteille verte sur bleu
    l,h=170,470; im,d=toile(l,h,(96,140,196)); P=[(-13,-150),(13,-150),(14,-90),(34,-48),(38,20),(34,60),(40,130),(36,150),(-36,150),(-40,130),(-34,60),(-38,20),(-34,-48),(-14,-90)]
    d.polygon(pt(*[(88+a*.98,190+b*1.05) for a,b in P]),fill=(156,152,62),outline=(84,92,40)); d.polygon(pt((78,60),(82,60),(76,330),(60,330),(64,150)),fill=(196,190,104)); d.rectangle((74*S,22*S,102*S,40*S),fill=(180,176,160))
    rond(d,88,196,38,(40,52,44),(214,206,150),4); ecrit(im,'ZAP',62,182,52,26,(224,212,150))
    r=random.Random(3)
    for _ in range(40): rond(d,r.uniform(12,158),r.uniform(20,360),r.uniform(1,4),(150,186,222))
    ecrit(im,'ZAP',16,362,138,56,(44,62,140)); ecrit(im,'SODA',42,426,86,24,(44,62,140)); cadre(d,l,h,(206,212,214),2,4); fini(im,'zap',graine=2)
def cassandra():
    l,h=230,430; im,d=toile(l,h,(188,64,44)); d.polygon(pt((0,430),(0,300),(230,215),(230,430)),fill=(214,196,164)); cadre(d,l,h,(224,206,176),9,5)
    ecrit(im,'Cassandra',30,36,170,48,(236,218,188),CA%'BoldItalic'); n=(34,24,28); rond(d,115,136,20,n,None,1,24); d.polygon(pt((100,150),(130,150),(152,186),(146,250),(130,262),(127,330),(103,330),(100,262),(84,250),(78,186)),fill=n); rond(d,115,206,14,(188,64,44)); rond(d,115,340,46,n,None,1,12); ecrit(im,'NEW TOTEM MODELS',40,384,150,16,(60,30,28)); fini(im,'cassandra',graine=4)
    l,h=200,140; im,d=toile(l,h,(176,106,52)); ecrit(im,'IMMORTAL ONES',14,14,172,30,(70,34,26)); d.pieslice((60*S,56*S,140*S,170*S),180,360,fill=(70,34,26)); ecrit(im,'TONIGHT',40,110,120,18,(236,206,150)); cadre(d,l,h,(90,46,30),4,3); fini(im,'immortal',graine=5)
def abeille():
    l,h=300,200; im,d=toile(l,h,(190,48,44)); d.polygon(pt((0,0),(300,0),(300,56),(150,30),(0,56)),fill=(224,210,190)); d.polygon(pt((0,200),(300,200),(300,150),(150,172),(0,150)),fill=(224,210,190)); d.polygon(pt((150,6),(172,26),(150,46),(128,26)),fill=(190,48,44)); ecrit(im,'12',140,16,20,20,(236,224,200)); ecrit(im,'RED',14,72,100,54,(238,226,204)); ecrit(im,'BEE',186,72,100,54,(238,226,204))
    for a in range(-1,2): rond(d,150,86+a*15+8,14-abs(a)*3,(238,226,204),None,1,6)
    ecrit(im,'CRYSTAL DROPS',66,136,168,18,(238,226,204)); fini(im,'redbee',graine=6)
    l,h=300,170; im,d=toile(l,h,(62,150,190)); ecrit(im,'CACAO',24,20,180,48,(208,232,236),CA%'Bold'); ecrit(im,'FAIRY',60,78,150,48,(208,232,236),CA%'Bold'); ligne(d,[(20,140),(280,140)],(24,60,96),6); rond(d,250,60,24,(208,232,236)); d.polygon(pt((226,60),(200,30),(236,44)),fill=(208,232,236)); d.polygon(pt((274,60),(296,30),(262,44)),fill=(208,232,236)); cadre(d,l,h,(24,60,96),3,4); fini(im,'cacao',graine=7)
    l,h=120,470; im,d=toile(l,h,(212,200,172)); n=(38,34,36); ecrit(im,'VANYA',36,16,44,150,(120,96,80)); d.polygon(pt((16,214),(104,204),(66,196),(60,174),(50,198)),fill=n); d.polygon(pt((36,240),(84,240),(74,300),(104,440),(16,440),(46,300)),fill=(176,140,84))
    for i in range(7): ligne(d,[(52+i*2.6,300),(20+i*13,438)],n,3)
    cadre(d,l,h,(60,46,40),3,3); fini(im,'robe',graine=8)
def divers():
    l,h=170,420; im,d=toile(l,h,(38,98,150)); ecrit(im,'HEX',26,18,118,50,(176,226,240)); saxo(d,80,220,.9,(66,142,190),(30,70,120)); ecrit(im,'JAZZ',22,352,126,44,(20,46,84)); fini(im,'hexbleu',graine=9)
    l,h=300,250; im,d=toile(l,h,(84,72,140)); rond(d,190,90,62,(200,140,150)); d.polygon(pt((120,250),(150,120),(196,96),(246,150),(262,250)),fill=(40,30,66)); rond(d,196,84,26,(40,30,66)); d.polygon(pt((150,84),(244,72),(212,50),(176,52)),fill=(26,20,44)); ecrit(im,'Vyomi',14,20,120,46,(240,200,190),CA%'BoldItalic'); ecrit(im,'VICIOUS',14,180,80,20,(232,196,120)); ecrit(im,'STYLE',14,206,64,20,(232,196,120)); cadre(d,l,h,(30,24,50),3,4); fini(im,'vicious',graine=10)
    l,h=150,270; im,d=toile(l,h,(36,36,44)); d.pieslice((44*S,18*S,106*S,120*S),180,360,fill=(176,180,184)); d.rectangle((26*S,66*S,124*S,76*S),fill=(176,180,184)); ecrit(im,'INVISIBILITY',12,112,126,28,(206,204,196)); ecrit(im,'CREAM',24,146,102,32,(206,204,196)); rond(d,75,222,24,None,(176,180,184),4); d.polygon(pt((58,206),(62,190),(72,202),(80,202),(90,190),(92,206)),fill=(176,180,184)); cadre(d,l,h,(110,108,104),5,2); fini(im,'invisible',graine=11)
    l,h=130,280; im,d=toile(l,h,(30,36,46)); ligne(d,[(64+24*math.sin(t/14),30+t) for t in range(0,160)],(178,184,182),16); rond(d,64,34,14,(178,184,182)); ecrit(im,'BANNED',18,204,94,24,(206,204,196)); ecrit(im,'LEECH',26,234,78,24,(206,204,196)); cadre(d,l,h,(110,108,104),5,2); fini(im,'leech',graine=12)
    l,h=150,210; im,d=toile(l,h,(150,146,128)); d.polygon(pt((40,140),(76,40),(112,60),(96,100),(120,150),(80,130)),fill=(176,64,48)); ligne(d,[(30,160),(120,172)],(60,56,50),4); ecrit(im,'THE SIREN',26,182,98,14,(60,56,50)); cadre(d,l,h,(50,46,42),6,4); fini(im,'affiche1',graine=13)
    l,h=150,210; im,d=toile(l,h,(96,92,84)); rond(d,75,60,18,(40,38,38)); d.polygon(pt((50,170),(60,84),(92,84),(104,170)),fill=(40,38,38)); ligne(d,[(60,96),(30,130)],(40,38,38),8); ecrit(im,'GREBB',34,180,82,18,(190,182,160)); cadre(d,l,h,(50,46,42),6,4); fini(im,'affiche2',graine=14)
    l,h=130,150; im,d=toile(l,h,(196,188,166)); ecrit(im,'WANTED',14,12,102,24,(50,44,40)); rond(d,65,82,28,(70,62,56)); ecrit(im,'REWARD',30,122,70,14,(50,44,40)); fini(im,'avis',graine=15)
    l,h=110,240; im,d=toile(l,h,(196,150,40))
    for i,c in enumerate('武術'): ecrit(im,c,18,20+i*106,74,86,(60,26,20),JA)
    fini(im,'wushu',graine=16)
    l,h=110,260; im,d=toile(l,h,(26,30,30))
    for i,c in enumerate('墨迹'): ecrit(im,c,20,30+i*106,70,84,(170,240,200),JA)
    cadre(d,l,h,(150,236,190),8,4); fini(im,'moji',.1,17)
def ruban(d,P,c,W,n=14):
    """trait souple d'épaisseur variable qui passe par les points P ; W = épaisseurs aux points"""
    P=[P[0]]+list(P)+[P[-1]]; W=[W[0]]+list(W)+[W[-1]]
    for i in range(1,len(P)-2):
        for j in range(n*3):
            t=j/(n*3); q=[.5*(2*P[i][k]+(P[i+1][k]-P[i-1][k])*t+(2*P[i-1][k]-5*P[i][k]+4*P[i+1][k]-P[i+2][k])*t*t+(3*P[i][k]-P[i-1][k]-3*P[i+1][k]+P[i+2][k])*t**3) for k in(0,1)]; rond(d,q[0],q[1],(W[i]*(1-t)+W[i+1]*t)/2,c)
def jazz(nom,fond,clair,blanc,sombre,graine):
    """bannière HEX JAZZ RECORDS : saxophone debout, trois serpents sortent du bec"""
    l,h=216,790; im,d=toile(l,h,fond); ecrit(im,'HEX',14,22,188,92,blanc)
    omb=tuple(int(v*.6+f*.4) for v,f in zip(clair,fond)); vif=tuple(min(255,int(v*1.08+8)) for v in clair); q=lambda P:[((x-20)*1.0,(y-35)*.94) for x,y in P]
    SE=[(q([(44,172),(62,186),(92,196),(128,190),(162,206),(182,240),(172,276),(140,296),(108,310),(94,340)]),[13,13,14,15,17,18,18,18,20,22]),(q([(44,276),(58,256),(86,244),(120,240),(150,222)]),[13,13,14,15,14]),(q([(94,330),(118,318),(140,330),(160,352),(186,358),(198,338),(182,320),(162,334),(152,362),(126,386)]),[18,16,14,13,13,12,12,13,14,13])]
    co=q([(92,316),(88,370),(82,440),(78,520),(76,600),(80,668),(104,700),(136,696),(154,652),(158,590),(156,540),(150,500)]); W_=[18,22,28,34,42,52,58,60,56,46,36,18]; pav=q([(122,520),(134,492),(148,462),(164,498),(202,556),(184,552),(168,572),(140,574)])
    for k,c in((8,omb),(0,clair)):
        ruban(d,co,c,[w+k for w in W_]); [ruban(d,P,c,[w+k*.7 for w in W]) for P,W in SE]; d.polygon(pt(*[(x+(x-150)*k*.008,y+(y-500)*k*.006) for x,y in pav]),fill=c)
    ruban(d,[(x-5,y) for x,y in co[1:-1]],vif,[w*.34 for w in W_[1:-1]]); [ruban(d,P[1:],vif,[w*.3 for w in W[1:]]) for P,W in SE]; d.polygon(pt(*q([(138,520),(150,480),(162,508),(184,540),(160,536)])),fill=omb); d.polygon(pt(*q([(144,520),(151,492),(158,512),(170,528),(158,528)])),fill=vif)
    for x,y in((44,172),(44,276),(126,386)): (x,y),=q([(x,y)]); rond(d,x-2,y,11,omb,None,1,9); rond(d,x-2,y,8.6,clair,None,1,6.8); rond(d,x-4,y-2,1.8,sombre)
    for i in range(8): (x,y),=q([(97-i*1.6,420+i*30)]); rond(d,x,y,8.4-abs(i-4)*.4,omb,None,1,6.4); rond(d,x,y,5.6,vif,None,1,4)
    for P in([(66,392),(64,470),(60,560),(60,640)],[(112,380),(112,460),(108,560)],[(120,470),(119,540),(122,610)]): ligne(d,q(P),omb,2.6)
    for x,y in((62,420),(60,500),(58,590),(116,400),(118,500)): (x,y),=q([(x,y)]); d.rectangle(((x-6)*S,(y-3)*S,(x+6)*S,(y+3)*S),fill=omb)
    ecrit(im,'JAZZ',12,674,192,58,sombre); ecrit(im,'RECORDS',12,738,192,38,sombre); fini(im,nom,.16,graine)
def grandes():
    jazz('jazz',(208,98,44),(238,184,92),(246,232,214),(74,28,20),1); jazz('hexbleu',(40,120,172),(104,182,222),(206,238,246),(16,48,86),9)
    # ZAP SODA : longue bouteille penchée, étoiles, grand mot bleu
    l,h=200,690; im,d=toile(l,h,(120,170,214)); d.rectangle((0,560*S,l*S,h*S),fill=(196,214,228)); P=[(-13,-262),(13,-262),(15,-150),(30,-70),(44,20),(40,90),(38,150),(52,236),(46,252),(-46,252),(-52,236),(-38,150),(-40,90),(-44,20),(-30,-70),(-15,-150)]; a_=.13; Q=[(98+x*math.cos(a_)-y*math.sin(a_),296+x*math.sin(a_)+y*math.cos(a_)) for x,y in P]
    d.polygon(pt(*Q),fill=(178,152,56),outline=(120,98,40)); d.polygon(pt(*[(98+(x*.45-10)*math.cos(a_)-y*.96*math.sin(a_),296+(x*.45-10)*math.sin(a_)+y*.96*math.cos(a_)) for x,y in P]),fill=(204,180,88)); d.polygon(pt((116,30),(148,34),(146,50),(114,46)),fill=(56,84,170)); rond(d,98,292,50,(44,46,48),(216,196,120),5); rond(d,98,292,40,None,(216,196,120),2); ecrit(im,'ZAP',66,272,66,30,(224,204,130)); ecrit(im,'SODA',76,308,46,13,(224,204,130))
    for x,y,r in((34,150,9),(48,210,6),(166,190,7),(30,420,8),(172,430,9),(160,380,5),(44,470,6),(24,90,6),(170,110,8)): d.polygon(pt((x,y-r*1.6),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r*1.6),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)),fill=(232,240,240))
    ecrit(im,'ZAP',22,572,156,74,(50,84,176)); ecrit(im,'ZAP',30,580,140,58,(96,136,210)); ecrit(im,'SODA',48,652,106,28,(50,84,176)); fini(im,'zap',.16,2)
    # Vicious Style : escarpin à griffes sur fond violet
    l,h=300,300; im,d=toile(l,h,(104,82,132)); r=random.Random(5)
    for _ in range(12): x,y=r.uniform(0,300),r.uniform(0,300); [d.pieslice(((x-40)*S,(y-26)*S,(x+40)*S,(y+26)*S),a,a+30,fill=(78,60,104)) for a in range(0,360,60)]
    n=(38,28,44); d.polygon(pt((228,54),(252,64),(238,120),(216,196),(208,196),(212,130),(176,176),(118,214),(56,226),(50,206),(104,176),(170,120)),fill=n); d.polygon(pt((222,66),(236,74),(206,122),(150,168),(120,178),(178,120)),fill=(196,84,70)); [ruban(d,[(70+i*16,214-i*2),(60+i*15,236),(58+i*15,254-i*2)],n,[13,9,2]) for i in range(4)]
    ecrit(im,'Vyrm',20,26,130,56,(240,214,150),CA%'BoldItalic'); ecrit(im,'Vicious',206,230,76,26,(236,214,190),CA%'Bold'); ecrit(im,'Style',214,258,58,22,(236,214,190),CA%'Bold'); [ligne(d,[(18,262+i*9),(180-i*20,262+i*9)],(226,190,170),3) for i in range(3)]; fini(im,'vicious',.16,10)
    # MIDNIGHT CADENCE : libellule noire devant un croissant rouge
    l,h=330,560; im,d=toile(l,h,(92,140,200)); d.polygon(pt((196,0),(276,0),(90,560),(0,560),(0,440)),fill=(176,204,222)); rond(d,160,190,120,(196,60,58)); rond(d,190,184,117,(98,146,204)); d.polygon(pt((184,36),(262,36),(170,300),(100,310)),fill=(178,206,224)); n=(18,20,28)
    for a in range(0,360,6): rond(d,190+136*math.cos(math.radians(a)),190+136*math.sin(math.radians(a)),1.3,(206,220,228))
    aile=lambda x0,y0,x1,y1,w: d.polygon(pt(*[(x0+(x1-x0)*t+w*math.sin(math.pi*t**.75)*s*(y1-y0)/math.hypot(x1-x0,y1-y0),y0+(y1-y0)*t-w*math.sin(math.pi*t**.75)*s*(x1-x0)/math.hypot(x1-x0,y1-y0)) for s,T in((1,range(0,21)),(-1,range(20,-1,-1))) for t in [k/20 for k in T]]),fill=n)
    aile(192,228,8,34,23); aile(186,238,14,156,19); aile(200,224,306,14,31); aile(196,226,214,62,27); ruban(d,[(60,150),(120,200),(180,240),(212,262),(232,280)],n,[7,9,20,24,20]); rond(d,238,284,17,n); rond(d,246,280,5,(200,210,220))
    for x,y in((150,380),(176,392),(206,396),(236,388),(258,372),(270,350)): ruban(d,[(214,266),((214+x)/2+6,320),(x,y-26),(x-3,y)],n,[7,5,4,3])
    for t,y,x,w,k in(('MIDNIGHT CADENCE',418,20,290,34),('HARLEM FESTIVAL OF JAZZ',456,20,290,26),("CHARLIE'S CLUB 17/18 MAY",486,20,290,30),('58 W 128TH ST',522,110,130,14)): ecrit(im,t,x,y,w,k,n)
    fini(im,'libellule',.14,21)
    # KELSEY : longue bannière blanche verticale ; NATIONALS : panneau sombre
    l,h=90,900; im,d=toile(l,h,(206,204,194)); [ecrit(im,c,24,24+i*142,42,70,(92,96,104),I_%'SemiBold') for i,c in enumerate('KELSEY')]; fini(im,'kelsey',.16,22)
def graffiti():
    # grand panneau pâle barbouillé de rouge, posé contre le parapet du pont
    l,h=220,110; im,d=toile(l,h,(176,168,158)); r=(176,44,34)
    for p in([(18,96),(52,14),(66,92)],[(28,60),(62,56)],[(84,18),(118,94)],[(122,14),(82,96)],[(142,94),(160,20),(176,72),(192,16),(204,92)]): ligne(d,p,r,9)
    for x in(52,118,176): ligne(d,[(x,90),(x+1,106)],r,3)
    fini(im,'graffiti',.4,graine=31)
if __name__=='__main__': sirene(); cassandra(); abeille(); divers(); grandes(); graffiti()
