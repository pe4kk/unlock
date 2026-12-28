"""Broadway, l'image du pont : l'allié doré tire d'en haut, l'allié violet attend en bas dans la rue. python pont_bleue.py [sortie.png] [largeur] [échantillons]
Même scène que les autres vues (bleue.py) ; seuls la caméra, les deux pantins et deux lumières douces sont ajoutés ici. Unités du jeu depuis le centre de la lane."""
import os,sys
from math import hypot
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import commun as c
CAMERA=dict(p=(300,-930,790),t=(20,-190,484),fov=67.38)      # focale 27 mm, même endroit que l'ancienne image ; visée réglée pour que les étiquettes de l'application tombent juste : doré vers 44 % 10 %, violet vers 51 % 82 %
PANTINS=[(-58,-168,672,-82,(236,168,62)),(62,-268,252,96,(152,96,246))]      # x, y, pieds, direction, couleur
def pantin(ns,x,y,z,rot,co):
    """silhouette simple à la taille du jeu : jambes sombres, buste et tête de couleur, bras pliés qui tiennent une arme"""
    mat,cyl,sphere,tube,boite=[ns[k] for k in('_mat0','cyl','sphere','tube','B')]; cos,sin,rad=ns['cos'],ns['sin'],ns['radians']
    m=mat('pantin%s'%(co,),co,.5,0,.3,brosse=0,sale=0); f=mat('pantin ombre%s'%(co,),tuple(v*.3 for v in co),.6,brosse=0,sale=0); n=ns['noir']; q=rad(rot); P=lambda a,b:(x+a*cos(q)-b*sin(q),y+a*sin(q)+b*cos(q))
    for s in(-1,1): cyl(*P(0,s*8),z,6.5,40,f,7,12)
    cyl(*P(0,0),z+34,15,30,m,18,18); cyl(*P(0,0),z+62,18,8,m,7,18); sphere(*P(0,0),z+81,11.5,m,1.1,0,3)
    for s in(-1,1): tube([(*P(2,s*18),z+64),(*P(8,s*22),z+50),(*P(24,s*7),z+56)],4.8,m)
    a,b=P(14,3),P(50,3); tube([(*a,z+58),(*b,z+59)],3.2,n)
def ajouter(ns):
    for p in PANTINS: pantin(ns,*p)
    x,y,z=PANTINS[1][:3]; ns['_spot0'](x+60,y-170,z+330,x,y,z+40,60,(.86,.8,1),50,20); x,y,z=PANTINS[0][:3]; ns['_spot0'](x+70,y-190,z+190,x,y,z+50,40,(1,.9,.7),40,16); ns['L'].vider()
def rendre(ns,sortie,larg=1200,ech=48):
    """rend en 16:9 avec la caméra ci-dessus"""
    avant=c.pose
    def pose(v): avant(v); r=(CAMERA['p'],CAMERA['t'],CAMERA['fov']); ns['_cam'].update(p=r[0],t=r[1],f=r[2]); return r
    air=list(ns['AIR']); ns['AIR'][:]=[a for a in air if hypot(a[0]-300,a[1]+930)>900 and not a[6]]      # pas de halo laiteux juste devant la caméra
    c.pose=pose
    try: c.rendre(dict(x=0,y=-930,z=686,dir=112),sortie,larg,ech)
    finally: c.pose=avant; ns['AIR'][:]=air
if __name__=='__main__':
    a=sys.argv[1:]; s=a[0] if a else f'{c.ICI}/r_bleue/pont.png'; c.init('bleue'); ns={k:v for k,v in vars(c).items() if not k.startswith('__')}; exec(compile(open(f'{c.ICI}/bleue.py').read(),'bleue.py','exec'),ns); ajouter(ns); rendre(ns,s,int(a[1]) if len(a)>1 else 1200,int(a[2]) if len(a)>2 else 48)
