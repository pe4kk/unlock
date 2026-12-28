# Greenwich (Central Park) : parc en contrebas, pont de pierre à lanternes, arbre creux, kiosques de cuivre, tour de l'horloge, collines boisées derrière leurs murs.
# Les places viennent des mesures (verte.json, relief) et d'une photogrammétrie des photos (voir inventaire_verte.md).
import bmesh
J=G['J']; hi,lo=G['hi'],G['lo']; pi=math.pi
for x0,x1,y0,y1 in((-340,-140,-1600,-1390),(880,1080,1270,1470)): G['g'][int((HY-y1)/C):int((HY-y0)/C)+1,int((x0+HX)/C):int((x1+HX)/C)+1]=hi      # bosses du relief dues au tombeau et à la charrette, modelés plus bas
_x=np.arange(G['g'].shape[1])*C-HX; _y=HY-np.arange(G['g'].shape[0])*C; _X,_Y=np.meshgrid(_x,_y); _g=G['g']
_g[(_X>-1764)&(_X<-1000)&(_Y>-1990)&(_Y<-1040)&(_g>230)]=hi; _g[(_X>1190)&(_X<1690)&(np.hypot((_X-1290)/480,_Y/580)<1)&((abs(_Y)>210)|(_X<1560))&(_g>250)]=292      # cases jamais foulées : bosse au milieu de la bibliothèque, creux au bord du plateau
SERIF,CURSIF='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf','/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
_boite,_rj=L.boite,random.Random(3)
def _boite_gonflee(m,o,u,v,w,a,b):
    """gonfle chaque boîte d'un rien différent : deux faces confondues (angles de corniches) sortent noires au rendu"""
    e=[_rj.uniform(.03,.4) for _ in range(6)]; _boite(m,o,u,v,w,tuple(a[i]-e[i] for i in range(3)),tuple(b[i]+e[i+3] for i in range(3)))
L.boite=_boite_gonflee
AMB.update(ciel_bas=(76,98,118),ciel_haut=(34,58,88),ambiance=(98,140,146),force_ambiance=.82,soleil=(170,212,216),force_soleil=1.4,angle_soleil=(26,52),brume=(60,82,96),dist_brume=3900,expo=.36,contraste=1.02,saturation=.89,expo_haut=1.1,soleil_haut=.55,ambiance_haut=.17)
NUIT=dict(soleil=(112,156,226),ambiance=(74,104,150),lampes=.3)      # vue de haut, de nuit : lune froide, lampes d'intérieur baissées ; les vues au sol gardent leur lumière
SO=dict(bas=(178,134,102),haut=(102,87,88),brume=(66,64,68),axe=250)      # couchant orangé au sud-ouest (V006, V035, V048), bleu canard ailleurs
# ================================================================== ciel et brume
import commun,OpenEXR
from peint_verte import peint,plage,bruit
_exr,_etal,_lumiere,_pose=OpenEXR.File,commun.etalonner,commun.lumiere,commun.pose; _cam={}
def _toutes_passes(chemin):
    """Blender 5 écrit un EXR en plusieurs parties : on les réunit, sinon le moteur ne trouve pas la profondeur"""
    ca={k:v for p in _exr(chemin).parts for k,v in p.channels.items()}; return type('Exr',(),{'channels':lambda _:ca})()
def _couchant(c): t=np.clip((c-.05)/.95,0,1); return t*t*(3-2*t)      # c : cosinus de l'écart au couchant
def _avec_brume(I,Z,haut):
    """brume de distance aux bords adoucis (la passe de profondeur est crénelée), teintée comme le ciel derrière, puis l'étalonnage du moteur"""
    if not haut and Z is not None:
        p,t,fo=_cam['v']; h,w=Z.shape; d=np.array(t)-np.array(p); d=d/np.linalg.norm(d); q=np.arange(w)-w/2; r=np.array([d[1],-d[0]]); f0=w/2/math.tan(math.radians(fo)/2); X_,Y_=d[0]*f0+r[0]*q,d[1]*f0+r[1]*q; a=math.radians(SO['axe']); c=_couchant((X_*math.cos(a)+Y_*math.sin(a))/np.hypot(X_,Y_))[None,:,None]
        br=np.float32(lin(AMB['brume']))*(1-c)+np.float32(lin(SO['brume']))*c; f=(1-np.exp(-(np.clip(Z,0,400)/K/AMB['dist_brume'])**1.3))*.92; f=cv2.GaussianBlur(np.where(Z>1500,0,f).astype(np.float32),(0,0),.8)[...,None]; I=(I*(1-f)+br*f).astype(np.float32)
    return _etal(I if haut else (I*np.float32((1.03,.97,1.03))).astype(np.float32),None,haut)
def _pose_notee(v): _cam['v']=_pose(v); return _cam['v']
HAUTS,BAS,LAMPES=[],[],[]
class hauts:
    """with hauts(): … étages, toits et branches qui dominent la lane : vus du sol, retirés de la vue de haut (ils pencheraient sur les rues), sans ombre portée pour ne rien changer à la lumière du parc"""
    def __init__(s,ombre=False): s.ombre=ombre
    def __enter__(s): L.vider(); s.av=set(bpy.data.objects); return s
    def __exit__(s,*_):
        L.vider()
        for o in set(bpy.data.objects)-s.av:
            if o.hide_render: continue
            if not s.ombre: o.visible_shadow=False
            HAUTS.append(o)
class plan_seul(hauts):
    """with plan_seul(): … toitures basses et arbre taillé qui remplacent, dans la seule vue de haut, ce que hauts() retire"""
    def __exit__(s,*_):
        L.vider()
        for o in set(bpy.data.objects)-s.av:
            if not o.hide_render: o.hide_render=True; BAS.append(o)
def _ciel(haut):
    """le ciel du moteur, plus un second dégradé fondu du côté du couchant, et de larges nuages peints"""
    neuf='w' not in commun._l; _lumiere(haut); commun._l['s'].angle=.05 if haut else .22      # ombres au bord fondu, comme dans les photos
    commun._l['s'].color=lin((NUIT if haut else AMB)['soleil']); commun._l['w'].inputs[0].default_value=lin((NUIT if haut else AMB)['ambiance'])+[1]
    if not LAMPES: LAMPES.extend((o,o.data.energy) for o in bpy.data.objects if o.type=='LIGHT' and o.data.type!='SUN' and o not in BAS)
    for o,e_ in LAMPES: o.data.energy=e_*(NUIT['lampes'] if haut else 1)
    for o in HAUTS: o.hide_render=haut
    for o in BAS: o.hide_render=not haut
    if not neuf: return
    W=bpy.context.scene.world; N=_N(W); no={q.type:q for q in N.t.nodes}; cr=no['VALTORGB']; b2=cr.outputs[0].links[0].to_node; ge=no['NEW_GEOMETRY'].outputs['Incoming']; el=cr.inputs[0].links[0].from_socket
    a=math.radians(SO['axe']); s=N.n('ShaderNodeSeparateXYZ'); N.ln(ge,s.inputs[0]); lg=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',s.outputs[0],s.outputs[0]),N.math('ADD',N.math('MULTIPLY',s.outputs[1],s.outputs[1]),1e-5))); c=N.math('DIVIDE',N.math('ADD',N.math('MULTIPLY',s.outputs[0],-math.cos(a)),N.math('MULTIPLY',s.outputs[1],-math.sin(a))),lg)
    r2=N.n('ShaderNodeValToRGB'); e=r2.color_ramp.elements; e[0].color=lin(SO['bas'])+[1]; e[1].color=lin(SO['haut'])+[1]; e[1].position=.60; N.ln(el,r2.inputs[0]); col=N.mix(plage(N,c,.05,1,0,1,True),cr.outputs[0],r2.outputs[0])
    mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2,2,3.2); N.ln(ge,mp.inputs[0]); t=N.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=3; t.inputs['Distortion'].default_value=.6; N.ln(mp.outputs[0],t.inputs['Vector']); v=N.n('ShaderNodeVectorMath'); v.operation='SCALE'; N.ln(col,v.inputs[0]); N.ln(plage(N,t.outputs[0],.34,.66,.76,1.22,True),v.inputs['Scale']); N.ln(v.outputs[0],b2.inputs[0])
OpenEXR.File,commun.etalonner,commun.lumiere,commun.pose=_toutes_passes,_avec_brume,_ciel,_pose_notee
# ================================================================== matières : surtout peintes (peint_verte.py), quelques textures CC0 pour l'écorce, les planches et les sols
pierre=peint('pierre',(106,122,118),coulures=.34); pontm=peint('pierre du pont',(90,104,103),coulures=.36,usure=.4); pontc=peint('moulures du pont',(86,99,97),usure=.25); filet=peint('filet du pont',(108,122,118),usure=.2); pontd=peint('dessous du pont',(46,54,55),usure=.1); pierre2=peint('pierre2',(142,161,159),usure=.8,rayon=3,coulures=.26)
blocs=peint('blocs',(102,115,110),'pierre',(170,70),trait=.34,ecart=.05,coulures=.36); gresr=peint('gres rose',(150,108,90)); gres=peint('gres',(134,112,98),'pierre',(120,48),trait=.28); gris=peint('gris',(100,104,100),'pierre',(130,52),trait=.32,ecart=.06)
brun=peint('brun',(122,90,78),aplats=.22,coulures=.35); sombre=peint('sombre',(66,58,60),'brique',trait=.4,coulures=.4); gothique=peint('gothique',(84,78,72),'pierre',(104,46),trait=.45); rousse=peint('pierre rousse',(112,80,60),'pierre',(120,52),trait=.2,rayon=3)
brique=peint('brique',(104,62,50),'brique',trait=.4); tan=peint('tan',(158,124,98),coulures=.34); lisse_=peint('enduit nord',(118,128,128),aplats=.2,coulures=.4)
rouge=mat('rouge pont',(70,47,52),.93,tex='concrete_floor_worn_001',ech=420,force=.5,brosse=.3); toit=mat('toit',(92,76,70),.95,tex='concrete_floor_worn_001',ech=300); sarcelle=peint('ardoise verte',(46,78,78),'pierre',(34,24),trait=.4)
cuivre=peint('cuivre',(132,100,94),rug=.75,usure=.7,rayon=1.4,touche=50); dome_=peint('dome',(152,124,128),rug=.92,aplats=.13,usure=0,creux=.3,coulures=.22,touche=45); vertk=peint('bois vert',(200,236,212),pied=.12,usure=.8,rayon=1.3,touche=34,coulures=.34,aplats=.16); vertf=peint('bois vert fonce',(180,216,192),pied=.12,usure=.8,rayon=1.3,touche=34,coulures=.4); olive=peint('bois olive',(84,82,56),usure=.7,rayon=2,touche=70,coulures=.35); boisb=mat('planches',(126,104,80),.85,tex='brown_planks_03',ech=170,force=.7); boisf=peint('bois fonce',(70,52,42),usure=.5,rayon=1.6,touche=60)
vertq=peint('vert de quai',(76,82,50),coulures=.35)
fer=mat('fer',(26,30,32),.5,.5,brosse=.15); bronze=peint('bronze',(38,50,60),rug=.55,met=.3,usure=.5,rayon=4,touche=70); socle=peint('socle bronze',(108,122,106),rug=.75,usure=.5,rayon=2,touche=30); pointe=peint('pointe',(100,114,126),usure=.4,rayon=1.5,touche=30)
ecorce=mat('ecorce',(96,88,74),.95,tex='bark_willow',ech=620,force=.35,nor=.4,brosse=.4); pale=mat('ecorce pale',(110,107,90),.95,tex='bark_willow',ech=480,force=.35,nor=.5,brosse=.4); casse=mat('bois casse',(134,130,108),.9,tex='bark_willow',ech=300,force=.5,brosse=.35); branchn=peint('branche morte',(46,42,40),usure=.3,rayon=3,touche=40)
roche=peint('roche',(112,132,142),usure=.7,rayon=5,touche=70,aplats=.2); noirm=mat('noir',(20,20,22),.8,sale=0); verre=mat('verre',(46,54,58),.2,brosse=.4,sale=0); verrek=mat('verre kiosque',(70,88,96),.3,0,.07,brosse=.35,sale=0); fondk=mat('fond kiosque',(62,74,80),.9,brosse=.35,sale=0)
lum=verre_allume('lum',(255,196,140),.8); creme=verre_allume('creme',(238,192,150),.55); lampev=mat('verre lanterne',(206,240,160),.4,0,1.5,brosse=0); globe=mat('globe',(255,232,190),.4,0,2.6,brosse=0); vertlum=mat('halo vert',(170,255,196),.4,0,1.6,brosse=0); blafard=mat('blafard',(190,204,200),.6,0,.30,brosse=.4,sale=0)
tige=mat('herbe',(140,184,112),.95,brosse=.3,sale=0)
terre=mat('terre rouge',(124,72,60),.95,brosse=.35); interieur=peint('interieur',(168,140,110)); blanc=peint('peinture blanche',(190,202,190),usure=.4,touche=40); panneau=mat('panneau',(24,56,44),.7,brosse=.2); ecrit=mat('lettres',(206,224,200),.8,0,.12,brosse=0,sale=0); affiche=mat('affiche',(204,196,170),.8,brosse=.2)
def percee(m):
    """les toits des salles sont pleins, aussi dans la vue de haut (demande du joueur) ; le nom reste pour repérer les salles où l'on entre"""
    return m
# ================================================================== outils
_sph={}
def sphere(x,y,z,r,m,sz=1,irr=0,det=2):
    """même appel que celle de commun.py, sans opérateur Blender : le maillage est partagé, la scène se construit bien plus vite"""
    k=(m.name,det)
    if k not in _sph: bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=det,radius=1); me=bpy.data.meshes.new('sph'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth(); _sph[k]=me
    o=bpy.data.objects.new('sph',_sph[k]); o.location=(x*K,y*K,z*K); o.scale=(r*K,r*K,r*K*sz); bpy.context.scene.collection.objects.link(o); return o
rep=lambda x,y,rot:(lambda a,b,c=math.cos(math.radians(rot)),s=math.sin(math.radians(rot)):(x+a*c-b*s,y+a*s+b*c))   # repère local tourné
def B(m,a,b):
    """boîte droite entre deux coins"""
    L.boite(m,(0,0,0),(1,0,0),(0,1,0),(0,0,1),a,b)
def cadre_mur(a,b,z=0):
    """repère d'un mur de a vers b, extérieur à droite : B(m,(le long,haut,saillie),(…))"""
    l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); return l,lambda m,p,q:L.boite(m,(a[0],a[1],z),u,(0,0,1),w,p,q),lambda s,h,d:(a[0]+u[0]*s+w[0]*d,a[1]+u[1]*s+w[1]*d,z+h),math.degrees(math.atan2(u[1],u[0]))
def fusion(nom,parts,m,vox=5,lisse=1):
    """sculpture : ellipsoïdes et tubes fondus en une seule peau (voxels)"""
    V=[];F=[]
    for (x,y,z,rx,ry,rz,*r) in parts:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); M=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r[0]) if r else 0,4,'Y')@Matrix.Rotation(math.radians(r[1]) if len(r)>1 else 0,4,'X')@Matrix.Diagonal((rx,ry,rz,1)); bm.transform(M); k=len(V); bm.verts.ensure_lookup_table(); V+=[tuple(v.co) for v in bm.verts]; F+=[tuple(v.index+k for v in f.verts) for f in bm.faces]; bm.free()
    o=objet(nom,V,F,m); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox*K; q.use_smooth_shade=True
    if lisse: q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=lisse
    return o
def copie(o,x,y,z,rot=0,ech=1,sz=None):
    c=bpy.data.objects.new(o.name,o.data); c.location=(x*K,y*K,z*K); c.rotation_euler=(0,0,math.radians(rot)); c.scale=(ech,ech,sz or ech); bpy.context.scene.collection.objects.link(c)
    for q in o.modifiers:
        n=c.modifiers.new(q.name,q.type)
        for p in q.bl_rna.properties:
            if not p.is_readonly and p.identifier not in('name','type'):
                try: setattr(n,p.identifier,getattr(q,p.identifier))
                except Exception: pass
    return c
def cache(o): o.hide_render=True; return o
def feuillage(nom,sombre,moyen,clair,var=.16):
    """feuilles peintes en trois valeurs d'après l'attribut « ton » du maillage (creux et dessous sombres, dessus clair) ; chaque arbre a sa nuance"""
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.1; a=N.n('ShaderNodeAttribute'); a.attribute_name='ton'; pos=N.n('ShaderNodeNewGeometry').outputs['Position']
    t=N.math('ADD',a.outputs['Fac'],N.math('MULTIPLY_ADD',bruit(N,pos,120,2),.5,-.25)); col=N.mix(plage(N,t,.52,.80,0,1,True),N.mix(plage(N,t,.16,.46,0,1,True),lin(sombre)+[1],lin(moyen)+[1]),lin(clair)+[1]); oi=N.n('ShaderNodeObjectInfo'); h=N.n('ShaderNodeHueSaturation'); N.ln(col,h.inputs['Color']); N.ln(plage(N,oi.outputs['Random'],0,1,.5-var*.22,.5+var*.12),h.inputs['Hue']); N.ln(plage(N,N.math('FRACT',N.math('MULTIPLY',oi.outputs['Random'],7.3)),0,1,1-var,1+var),h.inputs['Value']); N.ln(h.outputs[0],b.inputs['Base Color']); return m
def _tir(r): return Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()
def masse(g,m,lobes,n,t,etale=.5,bas=-90,haut=90):
    """feuillage d'un seul tenant : lobes = [(centre, rayon)] fondus par leurs normales, creux sombres entre eux, frange serrée de petites feuilles sur toute la peau. Unité : 100 = rayon de l'ensemble"""
    r=random.Random(g); V=[];F=[];Nn=[];T=[]; S=[(Vector(c),q) for c,q in lobes]; aire_=[q*q for _,q in S]
    def etat(p,k,d):          # normale adoucie vers celle de l'ensemble, et ton : hauteur, orientation, creux entre lobes
        nn=(d*.42+p.normalized()*.75+Vector((0,0,.18))).normalized(); e=min([(p-c).length-q for i,(c,q) in enumerate(S) if i!=k] or [99]); return nn,.08+.42*max(0,min(1,(p.z-bas)/(haut-bas)))+.34*max(0,nn.z)+.20*min(1,max(0,e)/20)-.04
    while len(F)<n:
        k=r.choices(range(len(S)),aire_)[0]; c,q=S[k]; d=_tir(r); sort=r.random()<.34; p=c+d*q*(r.uniform(1.0,1.15) if sort else r.uniform(.93,1.06))
        if any((p-c2).length<q2*.93 for i,(c2,q2) in enumerate(S) if i!=k): continue
        nn,ton=etat(p,k,d); a=d.cross(_tir(r)).normalized(); b=(d.cross(a)*(.45 if sort else 1)+d*(1 if sort else r.uniform(-.05,etale))+Vector((0,0,-.25))).normalized(); l=t*100*(r.uniform(.9,1.6) if sort else r.uniform(.6,1.35)); i=len(V); V+=[tuple(v) for v in(p-b*l*.55,p+a*l*.34,p+b*l*.95,p-a*l*.34)]; Nn+=[tuple(nn)]*4; T+=[ton+r.uniform(-.10,.14)]*4; F.append((i,i+1,i+2,i+3) if a.cross(b).dot(d)>0 else (i+3,i+2,i+1,i))
    for k,(c,q) in enumerate(S):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); i=len(V)
        for v in bm.verts: d=v.co.normalized(); p=c+d*q*.97; nn,ton=etat(p,k,d); V.append(tuple(p)); Nn.append(tuple(nn)); T.append(ton-.12)
        F+=[tuple(v.index+i for v in f.verts) for f in bm.faces]; bm.free()
    o=objet('masse',V,F,m,lisse=True); o.data.normals_split_custom_set_from_vertices(Nn); o.data.attributes.new('ton','FLOAT','POINT').data.foreach_set('value',T); return cache(o)
def lobes(g,n,ex=1,ez=.8,q0=.36,q1=.52):
    """lobes répartis sur un ellipsoïde : la silhouette d'un arbre ou d'une haie"""
    r=random.Random(g); L_=[((0,0,0),58)]
    for i in range(n): t=(i+.5)/n; a=i*2.4+r.uniform(-.3,.3); h=1-2*t; d=math.sqrt(1-h*h); q=100*r.uniform(q0,q1); k=(100-q)*r.uniform(.92,1.08); L_.append(((k*d*math.cos(a)*ex,k*d*math.sin(a),k*h*ez),q))
    return L_
fe=[feuillage('feuille%d'%i,*c) for i,c in enumerate((((22,44,36),(46,84,62),(88,134,96)),((30,46,32),(64,88,56),(110,132,84)),((18,42,40),(40,84,70),(78,132,106))))]; feu=fe; bleuv=[mat('buis%d'%i,c,.95,brosse=.28,sale=.12) for i,c in enumerate(((78,146,118),(90,162,128),(66,130,108)))]; vifv=[feuillage('vif%d'%i,*c) for i,c in enumerate((((24,54,34),(58,112,62),(108,170,92)),((28,58,30),(70,122,60),(124,180,90))))]
def _touffe(g,m,n=520,t=.17,etale=.45):
    """buis taillé des vasques, rayon 1 (unité = 100) : un cœur bosselé et des feuilles pointues qui prennent l'orientation de la masse"""
    r=random.Random(g); V=[];F=[];Nn=[]; tir=lambda:_tir(r); bos=[tir() for _ in range(7)]; ray=lambda d:.70+.24*max(0,max(d.dot(b) for b in bos))**5
    nor=lambda d:(d+.45*max(bos,key=lambda b:d.dot(b))+Vector((0,0,.15))).normalized()
    for i in range(n):
        d=tir(); p=d*(ray(d)+r.uniform(-.05,.07))*100; a=d.cross(tir()).normalized(); b=(d.cross(a)+d*r.uniform(-.1,etale)).normalized(); s=t*100*r.uniform(.6,1.3); k=len(V); V+=[tuple(q) for q in(p-b*s*.6,p-b*s*.1+a*s*.36,p+b*s*.35+a*s*.26,p+b*s*.95,p+b*s*.35-a*s*.26,p-b*s*.1-a*s*.36)]; Nn+=[tuple(nor(d))]*6; f=(k,k+1,k+2,k+3,k+4,k+5); F.append(f if a.cross(b).dot(d)>0 else f[::-1])
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=70); k=len(V)
    for v in bm.verts: d=v.co.normalized(); V.append(tuple(d*100*(ray(d)-.02))); Nn.append(tuple(nor(d)))
    F+=[tuple(v.index+k for v in f.verts) for f in bm.faces]; bm.free(); o=objet('touffe',V,F,m,lisse=True); o.data.normals_split_custom_set_from_vertices(Nn); return cache(o)
T1=[masse(i,fe[i%3],lobes(i,6,q0=.46,q1=.62),2600,.085,.7) for i in range(4)]; buisv=[feuillage('buis%d'%i,*c) for i,c in enumerate((((14,36,30),(36,80,66),(70,130,104)),((16,40,34),(42,88,74),(80,140,114))))]; T2=[masse(20+i,buisv[i%2],lobes(50+i,8,q0=.44,q1=.60),4600,.10,.9) for i in range(3)]; T3=[masse(30+i,vifv[i%2],lobes(40+i,7,q0=.42,q1=.60),2400,.11,1.0) for i in range(3)]
TC=[masse(60+i,fe[i%3],lobes(80+i,17),8000,.05,.75) for i in range(6)]      # couronnes entières
def couronne(x,y,z,r,h,k=None): return copie(TC[R.randrange(6) if k is None else k%6],x,y,z,R.uniform(0,360),r/100,h/100)
def boule(x,y,z,r,sz=.9,bleu=False): return copie(R.choice(T3 if bleu==2 else T2 if bleu else T1),x,y,z,R.uniform(0,360),r/100,r/100*sz)
def _brins(g):
    r=random.Random(g); V=[];F=[]
    for _ in range(26):
        a,d=r.uniform(0,6.28),r.uniform(0,16); x,y=d*math.cos(a),d*math.sin(a); h=r.uniform(10,26); q=r.uniform(0,3.14); dx,dy=1.3*math.cos(q),1.3*math.sin(q); ex,ey=r.uniform(-9,9),r.uniform(-9,9); k=len(V); V+=[(x-dx,y-dy,-2),(x+dx,y+dy,-2),(x+ex*.4+dx*.6,y+ey*.4+dy*.6,h*.6),(x+ex,y+ey,h),(x+ex*.4-dx*.6,y+ey*.4-dy*.6,h*.6)]; F.append((k,k+1,k+2,k+3,k+4))
    return cache(objet('brins',V,F,tige))
HB=[_brins(i) for i in range(4)]
def herbe(x,y,z=None,e=1): copie(R.choice(HB),x,y,sol(x,y) if z is None else z,R.uniform(0,360),e*R.uniform(.8,1.3))
def _roc(g):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=100); r=random.Random(g); pl=[(Vector((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(0,1)))).normalized(),r.uniform(50,84)) for _ in range(11)]
    for v in bm.verts:
        for n,d in pl:
            e=v.co.dot(n)-d
            if e>0: v.co-=n*e
    o=objet('roc',[tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],roche); bm.free(); return cache(o)
RO=[_roc(i) for i in range(5)]
def roc(x,y,r,sz=.6,z=None): c=copie(R.choice(RO),x,y,(sol(x,y) if z is None else z)-r*.1,R.uniform(0,360),r/100,r/100*sz); return c
def arbre(x,y,h=560,r=165,z=None,m=None):
    """arbre de parc : tronc souple, couronne d'un seul tenant"""
    z=sol(x,y) if z is None else z; t=m or ecorce; dx,dy=R.uniform(-20,20),R.uniform(-20,20); tube([(x,y,z-6),(x+dx*.3,y+dy*.3,z+h*.22),(x+dx,y+dy,z+h*.5),(x+dx*.8,y+dy*.8,z+h*.78)],h*.028,t,rs=[1.7,1,.8,.4])
    for i in range(4): a=i*1.57+R.uniform(-.4,.4); tube([(x+dx*.8,y+dy*.8,z+h*.4),(x+dx+r*.3*math.cos(a),y+dy+r*.3*math.sin(a),z+h*.56),(x+dx+r*.6*math.cos(a),y+dy+r*.6*math.sin(a),z+h*.68)],h*.013,t,rs=[1.2,.8,.4])
    couronne(x+dx,y+dy,z+h*.74,r*1.12,h*.31)
def buis(x,y,z,r): boule(x,y,z+r*.26,r*.84,.66,True)
def grille(pts,h=70,pas=13,pique=True,m=None):
    """grille de fer forgé le long d'une ligne de points (x,y,z)"""
    m=m or fer
    for a,b in zip(pts,pts[1:]):
        l=math.dist(a[:2],b[:2]); n=max(1,int(l/pas)); dz=b[2]-a[2]; _,Bm,_,_=cadre_mur(a,b,0)
        for i in range(n+1):
            s=l*i/n; z=a[2]+dz*i/n; Bm(m,(s-1.5,z,-1.5),(s+1.5,z+h,1.5))
            if pique: Bm(m,(s-3,z+h-8,-1),(s+3,z+h-2,1))
        for f in(.1,.82): objet('g',[(a[0],a[1],a[2]+h*f),(b[0],b[1],b[2]+h*f),(b[0],b[1],b[2]+h*f+5),(a[0],a[1],a[2]+h*f+5)],[(0,1,2,3)],m)
def ajour(a,b,z,h=44,m=None):
    """balustrade du parc : dalle pleine percée d'anneaux et de croisillons"""
    m=m or pierre2; l,Bm,P,_=cadre_mur(a,b,z)
    if l<40: return
    n=max(1,round(l/150)); p=l/n; Bm(m,(0,0,-7),(l,7,7)); Bm(m,(-2,h-8,-9),(l+2,h,9))
    for i in range(n+1): s=min(max(i*p,8),l-8); Bm(m,(s-9,0,-10),(s+9,h+3,10))
    k=max(1,round(l/44)); q=l/k; r=(h-15)/2
    for i in range(k):
        c=(i+.5)*q; y=7+r
        for j in range(8):
            t=2*pi*j/8; t2=2*pi*(j+1)/8; e=.66; pt=lambda t,f,d:P(c+r*f*math.cos(t)*1.15,y+r*f*math.sin(t),d); L.poly(m,[pt(t,1,4),pt(t2,1,4),pt(t2,e,4),pt(t,e,4),pt(t,1,-4),pt(t2,1,-4),pt(t2,e,-4),pt(t,e,-4)],[(0,1,2,3),(7,6,5,4),(2,3,7,6),(0,1,5,4)])
        Bm(m,(c+q/2-3,7,-3),(c+q/2+3,h-8,3))
def pan(a,b,z0,z1,m=None,mc=None,pil=0,coif=0,assise=True):
    """habille un mur de pierre : soubassement, bandeau, corniche à deux ressauts, pilastres espacés de pil, coif : pinacle ou vase au sommet"""
    m=m or blocs; mc=mc or pierre2; l,Bm,P,_=cadre_mur(a,b,z0); H=z1-z0
    if l<24: return
    Bm(mc,(0,-30,0),(l,26,9)); Bm(mc,(-4,H-12,0),(l+4,H+5,16)); Bm(mc,(-2,H-24,0),(l+2,H-12,8))
    if assise and H>150: Bm(mc,(0,H*.44,0),(l,H*.44+9,5))
    if pil:
        n=max(1,round(l/pil))
        for i in range(n+1):
            s=min(max(l*i/n,26),l-26); Bm(m,(s-26,-30,0),(s+26,H,16)); Bm(mc,(s-33,-30,0),(s+33,34,24)); Bm(mc,(s-32,H-16,0),(s+32,H+10,26)); Bm(mc,(s-24,H+10,-24),(s+24,H+34,18))
            if coif: x,y,z=P(s,H+34,-3); (pinacle if coif==1 else vase)(x,y,z)
def pinacle(x,y,z,h=120): tour(x,y,z,[(24,0),(24,8),(15,14),(12,30),(17,36),(15,42),(4,h*.8),(6,h*.84),(1,h)],bronze,8,False)
def vase(x,y,z,e=1): tour(x,y,z,[(16*e,0),(16*e,6*e),(7*e,12*e),(9*e,18*e),(24*e,34*e),(30*e,52*e),(33*e,56*e),(33*e,62*e),(20*e,60*e)],pierre2,28)
def mur_masse(p,z,m=None,bal=(),pilas=0,coif=0):
    """mur de soutènement plein, d'après son contour mesuré ; bal : balustrade sur les côtés qui dominent le parc"""
    prisme(p,[],lo-60,z,m or pierre,pierre2); q=p if aire(p)>0 else p[::-1]
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; l=math.dist(a,b)
        if l<30: continue
        w=((b[1]-a[1])/l,-(b[0]-a[0])/l); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; s=sol(mx+w[0]*30,my+w[1]*30)
        if z-s>60: pan(a,b,s,z,m or pierre,pil=pilas if l>pilas*.8 else 0,coif=coif,assise=False)
        if bal and s<hi-50 and (bal is True or bal(mx,my)): ajour((a[0]-w[0]*12,a[1]-w[1]*12),(b[0]-w[0]*12,b[1]-w[1]*12),z+4)
MARCHES=[]
def marches(x0,x1,y0,y1,n,axe='y'):
    """escalier posé sur la pente mesurée"""
    MARCHES.append((x0,x1,y0,y1,n))
    for i in range(n):
        t0,t1=i/n,(i+1)/n
        if axe=='y': a,b=y0+(y1-y0)*t0,y0+(y1-y0)*t1; z=max(sol((x0+x1)/2,a+(b-a)*.75),sol((x0+x1)/2,b)); B(pierre2,(x0,min(a,b),lo-20),(x1,max(a,b),z+3)); B(pierre,(x0,min(a,b)-3,z-5),(x1,max(a,b),z+4))
def lanterne(x,y,z,p=26,rot=0,e=1):
    """lanterne du pont : verre vert pâle évasé sur un gros socle sculpté"""
    P=rep(x,y,rot)
    for d in(-1,1):
        for f in(-1,1): sphere(*P(d*15*e,f*13*e),z+11*e,13*e,socle,.8)
    tour(x,y,z,[(27*e,0),(27*e,6*e),(20*e,10*e),(17*e,22*e),(10*e,30*e),(9*e,36*e),(15*e,40*e)],socle,10); tour(x,y,z+40*e,[(11*e,0),(20*e,38*e),(20*e,40*e)],lampev,6,False,pi/6); tour(x,y,z+79*e,[(25*e,0),(25*e,5*e),(14*e,14*e),(5*e,17*e),(4*e,24*e),(1,29*e)],fer,6,False,pi/6)
    for i in range(6): q=pi/3*i+pi/6; tube([(x+11.5*e*math.cos(q),y+11.5*e*math.sin(q),z+40*e),(x+21*e*math.cos(q),y+21*e*math.sin(q),z+80*e)],1.5*e,fer)
    lampe(x,y,z+118*e,p*1.5,(.80,1,.60),16)
def applique(x,y,z,rot,p=22,c=(.86,1,.62)):
    """lanterne murale sur console ; rot : direction vers la rue"""
    P=rep(x,y,rot); tube([(*P(0,0),z-46),(*P(6,0),z-30),(*P(30,0),z-22),(*P(34,0),z-8)],3,fer); tube([(*P(0,0),z-10),(*P(20,0),z-14),(*P(30,0),z-22)],2,fer); a,b=P(34,0); tour(a,b,z-8,[(8,0),(15,30),(15,32)],lampev,6,False); tour(a,b,z+24,[(18,0),(17,4),(5,13),(2,20)],fer,6,False); lampe(*P(62,0),z+6,p,c,14)
def plaque(t,x,y,z,rot,l,h,ta,m=None,ml=None,ep=6): P=rep(x,y,rot); boite(*P(0,ep/2),z-h/2,l+8,ep,h+8,blanc,rot,2); boite(*P(0,-1),z-h/2+4,l,ep,h,m or panneau,rot,1); texte(t,*P(0,-ep*.5-2),z+1,ta,ml or ecrit,rot,ep=1)
# ================================================================== le parc : kiosques, vases, pont
def godron(x,y,z,prof,m,n=16,cote=64,am=.3):
    """pièce tournée à godrons : prof = [(rayon, hauteur, creux 0-1)]"""
    V=[(x+r*(1+c*(abs(math.cos(n*pi*i/cote))-.75)*am)*math.cos(2*pi*i/cote),y+r*(1+c*(abs(math.cos(n*pi*i/cote))-.75)*am)*math.sin(2*pi*i/cote),z+h) for r,h,c in prof for i in range(cote)]; k=len(prof)
    return objet('godron',V,[(j*cote+i,j*cote+(i+1)%cote,(j+1)*cote+(i+1)%cote,(j+1)*cote+i) for j in range(k-1) for i in range(cote)]+[tuple(range((k-1)*cote,k*cote))],m,lisse=True)
def kiosque(x,y,z,rot=0):
    c=[(x+44.5*math.cos(pi/3*i+rot),y+44.5*math.sin(pi/3*i+rot)) for i in range(6)]; B0=lambda f,z0,h,m:objet('k',[(x+f*(a-x),y+f*(b-y),z0+d) for d in(0,h) for a,b in c],[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],m)
    cuivre=peint('ceinture kiosque',(140,108,114),usure=.6,rayon=2,touche=40)
    B0(1.1,z-6,12,vertf); B0(.9,z+2,58,vertf); B0(1.12,z+60,5,cuivre); B0(1.07,z+65,5,cuivre); B0(1.08,z+138,8,cuivre); B0(1.12,z+146,6,cuivre); B0(1.16,z+151,4,cuivre); B0(.6,z+66,2,vertf)
    for i in range(6):
        a,b=c[i],c[(i+1)%6]; l,Bm,P,_=cadre_mur(a,b,z)
        for k in range(5): Bm(vertk if k%2 else vertf,(k*l/5+.7,6,-3),((k+1)*l/5-.7,60,-1+R.uniform(-.6,.4)))
        for s in((0,6),(l-6,l)): Bm(vertk,(s[0],4,-3),(s[1],146,2.5))
        Bm(vertk,(0,6,-2),(l,13,1.6)); Bm(vertk,(0,53,-2),(l,60,1.6))
        for sg in(0,1):
            p,q=((8,14),(l-8,52)) if sg else ((8,52),(l-8,14)); nx,ny=(q[1]-p[1]),-(q[0]-p[0]); n=math.hypot(nx,ny)/2.6; nx/=n;ny/=n
            L.poly(vertk,[P(p[0]-nx,p[1]-ny,1.5),P(q[0]-nx,q[1]-ny,1.5),P(q[0]+nx,q[1]+ny,1.5),P(p[0]+nx,p[1]+ny,1.5),P(p[0]-nx,p[1]-ny,-1),P(q[0]-nx,q[1]-ny,-1),P(q[0]+nx,q[1]+ny,-1),P(p[0]+nx,p[1]+ny,-1)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
        # fenêtre en plein cintre : écoinçons, petits bois rayonnants, quelques carreaux cassés
        x0,x1,y0,ya=4.5,l-4.5,69,119; r=(x1-x0)/2; mx=l/2; Bm(vertk,(0,66,-2),(l,y0,1.5)); n=8; arc=[(mx+r*math.cos(pi*k/n),ya+r*math.sin(pi*k/n)) for k in range(n+1)]
        for k in range(n):
            p,q=arc[k],arc[k+1]; L.poly(vertk,[P(*p,1),P(*q,1),P(q[0],140,1),P(p[0],140,1),P(*p,-2),P(*q,-2)],[(0,1,2,3),(0,1,5,4)])
            if k in(2,4,6): 
                for w in(.35,): L.poly(vertk,[P(mx+w*r*math.cos(pi*k/n)-1.1,ya+w*r*math.sin(pi*k/n),0),P(mx+w*r*math.cos(pi*k/n)+1.1,ya+w*r*math.sin(pi*k/n),0),P(p[0]+1.1,p[1],0),P(p[0]-1.1,p[1],0)],[(0,1,2,3)])
            a1=(mx+.35*r*math.cos(pi*k/n),ya+.35*r*math.sin(pi*k/n)); a2=(mx+.35*r*math.cos(pi*(k+1)/n),ya+.35*r*math.sin(pi*(k+1)/n)); L.poly(vertk,[P(*a1,0),P(*a2,0),P(a2[0],a2[1]+2,0),P(a1[0],a1[1]+2,0)],[(0,1,2,3)])
        Bm(vertk,(x0,ya-1.3,-1),(x1,ya+1.3,.8)); Bm(vertk,(x0,(y0+ya)/2-1.1,-1),(x1,(y0+ya)/2+1.1,.6))
        for a_ in range(2):
            for b_ in range(2):
                if R.random()<.88: Bm(verrek,(x0+r*a_,y0+(ya-y0)*b_/2,-1.2),(x0+r*(a_+1),y0+(ya-y0)*(b_+1)/2,-.7))
        if R.random()<.8: L.poly(verrek,[P(*p,-1) for p in arc],[tuple(range(n+1))])
    B0(.8,z+70,70,fondk); d=[(53,0),(54,3),(49,7),(47,16),(43,28),(36,39),(26,48),(15,54),(9,56)]; tour(x,y,z+154,d,dome_,42,True,rot)
    for i in range(6): q=rot+pi/3*i; tube([(x+r*math.cos(q),y+r*math.sin(q),z+154+h+.2) for r,h in d[:-1]],.55,noirm); [boite(x+42*math.cos(q),y+42*math.sin(q),z+h,7,8,13,cuivre,math.degrees(q),1) for h in(-6,58)]
    tour(x,y,z+207,[(13,0),(13,3),(6,5),(6,8),(16,9),(16,11),(11,15),(5,18),(4,20),(7,23),(7,26),(3,29),(1.4,31),(.6,44)],pointe,20)
kiosque(425,502,132,.18); kiosque(78,-648,132,.35)
for x,y in((425,502),(78,-648)): [lampe(x+150*math.cos(t),y+150*math.sin(t),300,9,(.74,1,.88),20) for t in(.6,2.2,3.8,5.4)]
def socle_urne(x,y,h=153,plein=True,rot=0,e=1):
    z=132; boite=lambda x,y,z,a,b,*q:globals()['boite'](x,y,z,a*e,b*e,*q); boite(x,y,z-8,124,124,20,pierre2,rot,4); boite(x,y,z+12,108,108,12,pierre2,rot,5); boite(x,y,z+24,92,92,h-50,pierre2,rot,3); boite(x,y,z+h-28,104,104,9,pierre2,rot,4); boite(x,y,z+h-19,122,122,12,pierre2,rot,5); boite(x,y,z+h-7,108,108,7,pierre2,rot,3)
    if not plein: return
    u=z+h; tour(x,y,u,[(36,0),(36,5),(24,9),(15,15),(12,24),(14,31),(21,34)],pierre2,28); godron(x,y,u+32,[(16,0,.3),(34,5,1),(50,15,1),(59,26,1),(61,33,.6),(58,37,0),(60,40,0)],pierre2,am=.07); tour(x,y,u+70,[(59,0),(65,5),(67,12),(67,17),(59,18),(56,10)],pierre2,40)
    boule(x,y,u+98,52,.92,True)
    for i in range(8): a=i*.785+R.uniform(-.2,.2); boule(x+33*math.cos(a),y+33*math.sin(a),u+84+R.uniform(-6,6),R.uniform(22,30),.85,True)
for x,y in((-85,314),(715,337),(-88,-348),(686,-327)): socle_urne(x,y,rot=2)
boite(-541,-650,124,176,150,26,pierre2,3,5); boite(-541,-650,150,158,134,12,pierre2,3,5)
def _evase(x,y,z,lx,ly,prof,m,rot=0):
    """bloc à flancs creux : prof = [(facteur, hauteur)]"""
    P=rep(x,y,rot); c=[(math.copysign(abs(math.cos(t))**.35,math.cos(t))*lx/2,math.copysign(abs(math.sin(t))**.35,math.sin(t))*ly/2) for t in np.linspace(0,2*pi,41)[:-1]]; n=len(c); o=objet('evase',[(*P(a*f,b*f),z+h) for f,h in prof for a,b in c],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]+[tuple(range((len(prof)-1)*n,len(prof)*n))],m,lisse=True); q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.7; return o
_evase(-541,-650,162,142,118,[(1,0),(.90,10),(.82,30),(.78,54),(.80,74),(.88,90),(1.0,100),(1.16,104),(1.2,106),(1.2,120),(1.12,124)],pierre2,3)
tab=lambda x:float(np.interp(x,(-520,-60,300,650,850,980,1080,1180,1252),(424,428,436,432,424,404,372,322,292)))   # dessus du tablier
XB,YB=(-440,1252),100
def arche(x):
    for x0,x1,zc in((-380,-40,262),(108,500,330),(622,1022,330)):
        if x0<x<x1: t=(x-(x0+x1)/2)/((x1-x0)/2); return 150+(zc-150)*(1-abs(t)**2.5)**(1/2.2) if abs(t)<1 else None
    return None
def pont():
    xs=sorted(set(list(range(XB[0],XB[1],14))+[-380.1,-40.1,108.1,500.1,622.1,1022.1,-379.9,-39.9,108.2,499.9,622.2,1021.9,XB[1]])); bas=lambda x:arche(x) or 100
    for s in(-1,1):
        y=s*YB
        for a,b in zip(xs,xs[1:]):
            m=(a+b)/2; z=arche(m); za,zb=(arche(a) or 150,arche(b) or 150) if z else (60,60); L.poly(pontm,[(a,y,za),(b,y,zb),(b,y,tab(b)-20),(a,y,tab(a)-20)],[(0,1,2,3)])
            for (h0,h1,d) in((-62,-53,11),(-53,-48,5),(9,15,7)): L.poly(pontc,[(a,y+s*d,tab(a)+h0),(b,y+s*d,tab(b)+h0),(b,y+s*d,tab(b)+h1),(a,y+s*d,tab(a)+h1),(a,y-s*12,tab(a)+h0),(b,y-s*12,tab(b)+h0),(b,y-s*12,tab(b)+h1),(a,y-s*12,tab(a)+h1)],[(0,1,2,3),(3,2,6,7),(0,1,5,4),(4,5,6,7)])
            L.poly(pontm,[(a,y,tab(a)-20),(b,y,tab(b)-20),(b,y,tab(b)+10),(a,y,tab(a)+10),(a,y-s*10,tab(a)-20),(b,y-s*10,tab(b)-20),(b,y-s*10,tab(b)+10),(a,y-s*10,tab(a)+10)],[(0,1,2,3),(4,5,6,7)])
            if z:
                for e,f,d in((0,9,7),(9,24,12),(24,29,5)):      # voussures en trois ressauts
                    L.poly(pontc,[(a,y+s*d,za+e),(b,y+s*d,zb+e),(b,y+s*d,zb+f),(a,y+s*d,za+f),(a,y,za+e),(b,y,zb+e),(b,y,zb+f),(a,y,za+f)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
        x=XB[0]+44          # frise d'ovales debout, gravés sous le tapis (V028, V051)
        while x<1200:
            z=tab(x)-23; pe=(tab(x+20)-tab(x-20))/40; A=[(math.cos(t),math.sin(t)) for t in np.linspace(0,2*pi,25)[:-1]]
            if not any(abs(x-px)<l/2+22 for px,l in((52,104),(561,112),(1116,96))):
                g=lambda k,d:[(x+k*15*u,y+s*d,z+k*20*v+pe*k*15*u) for u,v in A]; L.poly(pontc,g(1,.8),[tuple(range(24))]); L.poly(filet,g(1.08,2.5)+g(.88,2.5)+g(1.08,0)+g(.88,0),[(k,(k+1)%24,24+(k+1)%24,24+k) for k in range(24)]+[(k,(k+1)%24,48+(k+1)%24,48+k) for k in range(24)]+[(24+k,24+(k+1)%24,72+(k+1)%24,72+k) for k in range(24)])
            x+=40
        for px,l in((52,104),(561,112),(1116,96)):           # pilastres et lanternes
            zt=tab(px)+20; B(pontm,(px-l/2,min(y,y+s*24),60),(px+l/2,max(y,y+s*24),zt)); 
            for g,h0,h1,d in((10,90,160,34),(5,160,170,30),(6,zt-34,zt-24,32),(12,zt-6,zt+8,38)): B(pontc,(px-l/2-g,min(y-s*14,y+s*d),h0),(px+l/2+g,max(y-s*14,y+s*d),h1))
            B(pontc,(px-l/2+16,min(y,y+s*29),190),(px+l/2-16,max(y,y+s*29),zt-60)); lanterne(px,y+s*8,zt+8,30,0,.86)
    for a,b in zip(xs,xs[1:]):                # tablier de terre rouge, intrados, piles
        m=(a+b)/2; z=arche(m); L.poly(rouge,[(a,-YB,tab(a)),(b,-YB,tab(b)),(b,YB,tab(b)),(a,YB,tab(a))],[(0,1,2,3)]); L.poly(pontc,[(a,s*q,tab(a)+h) for s in(-1,1) for q,h in((88,0),(74,5))]+[(b,s*q,tab(b)+h) for s in(-1,1) for q,h in((88,0),(74,5))],[(0,1,5,4),(2,3,7,6)])
        if z: za,zb=arche(a) or 150,arche(b) or 150; L.poly(pontd,[(a,-YB,za),(b,-YB,zb),(b,YB,zb),(a,YB,za)],[(0,1,2,3)])
    for x in(-380,-40,108,500,622,1022): L.poly(pontm,[(x,-YB,60),(x,YB,60),(x,YB,152),(x,-YB,152)],[(0,1,2,3)])
pont()
# ================================================================== l'arbre creux
PIEDS=((-486,-168),(-610,-212),(-742,-214),(-832,-120),(-958,118),(-792,244),(-624,206),(-498,190))      # bosses mesurées dans le relief
def bois(nom,c,mousse=0,creux_=.55,clair=1.6,fil=(46,46,420)):
    """écorce peinte : longues traînées dans le fil du bois en trois valeurs, arêtes claires, sillons sombres (courbure du maillage), mousse sur le dessus des parties basses"""
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.15; g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; base=lin(c); f=None
    for e,k,x in((fil,.13,1),([v*.38 for v in fil],.08,1.7)): t=bruit(N,pos,1,2,.5,[1/v for v in e]); u=N.math('MULTIPLY_ADD',N.math('ADD',plage(N,t,.42,.46,0,1,True),plage(N,t,.55,.59,0,1,True)),k,1-k); f=u if f is None else N.math('MULTIPLY',f,u)
    col=N.mix(plage(N,bruit(N,pos,500,1),.35,.65,0,1),[base[0]*1.12,base[1],base[2]*.90],[base[0]*.90,base[1],base[2]*1.14]); q=N.n('ShaderNodeVectorMath'); q.operation='SCALE'; N.ln(col,q.inputs[0]); N.ln(f,q.inputs['Scale']); col=q.outputs[0]
    p=g.outputs['Pointiness']; col=N.mix(plage(N,p,.505,.56,0,.55),col,[min(1,v*clair+.03) for v in base]); col=N.mix(plage(N,p,.495,.43,0,creux_),col,[v*.20 for v in base])
    if mousse: s=N.n('ShaderNodeSeparateXYZ'); N.ln(g.outputs['Normal'],s.inputs[0]); z=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,z.inputs[0]); h=N.math('MULTIPLY',plage(N,N.math('ADD',s.outputs[2],N.math('MULTIPLY_ADD',bruit(N,pos,90,3),1.6,-.8)),.35,.60,0,mousse,True),plage(N,z.outputs[2],8.4,10.5,1,0,True)); col=N.mix(h,col,lin((58,84,48)))
    ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=1.2; col=N.mix(N.math('MULTIPLY_ADD',N.math('POWER',ao.outputs['AO'],1.2),-.55,.55),col,[v*.16 for v in base]); N.ln(col,b.inputs['Base Color']); return m
ecv=bois('ecorce du grand arbre',(112,100,88),.85); bpal=bois('bois de la cassure',(176,180,156),.35,.35,1.35,(300,36,36)); bclair=bois('bois blanchi',(186,196,196),0,.3,1.2)
def lisse_courbe(p,n=6):
    """points (x,y,z,rayon) lissés"""
    P=[]
    for i in range(len(p)-1):
        q=[Vector(p[k]) for k in(max(0,i-1),i,i+1,min(len(p)-1,i+2))]
        for k in range(n): t=k/n; P.append(.5*(2*q[1]+(q[2]-q[0])*t+(2*q[0]-5*q[1]+4*q[2]-q[3])*t*t+(3*q[1]-q[0]-3*q[2]+q[3])*t**3))
    return P+[Vector(p[-1])]
def boyau(p,co=18,cotes=.10,n=6,g=0):
    """tube fermé le long de points (x,y,z,rayon), à côtes irrégulières qui tournent lentement"""
    P=lisse_courbe(p,n); N=len(P); V=[]; r=random.Random(g); ph=[r.uniform(0,6.28) for _ in range(3)]; a=None
    for i,c in enumerate(P):
        d=(P[min(N-1,i+1)].xyz-P[max(0,i-1)].xyz).normalized(); a=(a-d*a.dot(d)).normalized() if a is not None else (d.cross(Vector((0,0,1))) if abs(d.z)<.9 else d.cross(Vector((1,0,0)))).normalized(); b=a.cross(d)
        for k in range(co): t=2*pi*k/co; q=max(1.5,c.w)*(1+cotes*(math.sin(3*t+i*.09+ph[0])+.7*math.sin(5*t-i*.06+ph[1]))+.05*math.sin(i*.8+ph[2]+t)); V.append(tuple(c.xyz+a*q*math.cos(t)+b*q*math.sin(t)))
    return V,[(i*co+k,i*co+(k+1)%co,(i+1)*co+(k+1)%co,(i+1)*co+k) for i in range(N-1) for k in range(co)]+[tuple(range((N-1)*co,N*co)),tuple(range(co-1,-1,-1))]
def peau(nom,tubes,m,vox=11,it=3):
    """fond plusieurs tubes en une seule peau sculptée"""
    V=[];F=[]
    for v,f in tubes: k=len(V); V+=v; F+=[tuple(k+i for i in q) for q in f]
    o=objet(nom,V,F,m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox*K; q.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.6; q.iterations=it; o.cycles.shadow_terminator_geometry_offset=.2; o.cycles.shadow_terminator_offset=.1; return o
# les grosses branches, points (x,y,z,rayon) relevés sur la vue plongeante de référence ; la profondeur x est estimée
GROS=dict(T1=[(-650,-120,600,96),(-640,-168,749,90),(-648,-178,971,82),(-657,-182,1184,88),(-665,-190,1391,86),(-673,-217,1594,90),(-682,-245,1753,98),(-690,-231,1858,90)],
    La=[(-680,-250,1755,72),(-676,-338,1860,50),(-672,-347,2008,40),(-668,-345,2143,42),(-664,-365,2241,30),(-660,-401,2322,25)],La2=[(-650,-347,2179,40),(-643,-401,2266,30),(-636,-494,2330,18)],
    Lb=[(-690,-231,1858,88),(-696,-159,1957,76),(-701,-135,2043,66),(-707,-161,2153,54),(-712,-177,2260,48),(-718,-194,2382,48),(-723,-212,2485,44),(-729,-199,2582,30),(-734,-188,2652,20)],
    T2=[(-440,-14,640,66),(-472,17,720,84),(-482,28,820,98),(-494,16,1008,106),(-506,27,1192,108),(-518,21,1308,117),(-529,35,1399,110),(-541,87,1523,98),(-553,151,1662,86),(-565,222,1758,74),(-577,260,1839,68),(-589,294,1937,52),(-601,334,2071,46),(-612,361,2167,37),(-624,378,2317,30),(-636,392,2481,22)],
    T2b=[(-590,200,1690,54),(-596,326,1789,42),(-592,402,1889,36),(-588,455,1923,31),(-584,527,1878,26),(-580,628,1837,22)],T3=[(-700,-60,900,80),(-730,-90,1120,84),(-740,-71,1289,84),(-768,-41,1465,70),(-796,33,1610,60),(-824,136,1707,56),(-852,238,1803,55),(-880,314,1844,50)],
    T3b=[(-720,-108,1486,46),(-724,-9,1610,38),(-728,90,1671,28),(-732,201,1750,24)],T4=[(-728,-140,2060,34),(-744,-63,2215,31),(-748,-31,2315,31),(-752,3,2343,28),(-756,70,2362,22)],T4b=[(-745,-52,2339,23),(-747,-68,2445,17)],
    N0=[(-640,40,1000,90),(-660,100,1050,72),(-690,198,1086,62),(-710,307,1062,58),(-730,412,967,54),(-745,488,833,48),(-750,532,690,40),(-750,540,625,36)])
FINS=(('La',[(-656,-398,2448,22),(-652,-392,2538,19),(-648,-424,2613,14),(-644,-463,2605,10),(-640,-526,2684,6),(-636,-590,2700,2)]),('La2',[(-629,-599,2352,14),(-621,-691,2342,12),(-614,-783,2312,9),(-607,-851,2257,6),(-600,-895,2179,3)]),('La',[(-640,-400,2498,16),(-627,-376,2609,10),(-613,-352,2734,8),(-600,-323,2807,3)]),
    ('Lb',[(-740,-148,2767,5)]),(0,[(-735,-200,2430,28),(-735,-240,2455,24),(-730,-270,2478,20),(-725,-336,2534,16),(-720,-408,2603,14),(-715,-478,2664,12),(-710,-516,2756,10),(-705,-590,2838,8),(-700,-640,2874,3)]),(0,[(-735,-195,2510,18),(-730,-125,2485,10),(-725,-59,2463,6),(-720,6,2468,2)]),
    ('T2',[(-648,419,2604,14),(-660,437,2700,3)]),('T2b',[(-576,693,1880,18),(-572,764,1864,16),(-568,842,1787,13),(-564,905,1722,10),(-560,968,1727,3)]),(0,[(-600,310,1800,28),(-615,473,1767,22),(-620,593,1699,19),(-625,715,1639,16),(-630,769,1686,14),(-635,857,1687,10),(-640,986,1591,3)]),(0,[(-560,420,1928,24),(-540,409,1814,18),(-520,399,1698,14)]),
    (0,[(-650,400,2500,16),(-651,507,2505,11),(-648,553,2588,8),(-644,629,2615,6),(-640,721,2612,3)]),(0,[(-640,392,2440,14),(-652,564,2470,10),(-649,631,2455,8),(-646,675,2487,6),(-640,742,2405,2)]),('T3b',[(-736,313,1808,20),(-740,426,1836,19),(-744,527,1827,18),(-748,577,1932,17),(-752,636,1920,13),(-756,673,1832,10),(-760,792,1811,3)]),
    ('T4',[(-760,153,2324,18),(-764,236,2318,16),(-768,245,2420,14),(-772,267,2518,12),(-776,320,2551,10),(-780,429,2534,3)]),('T4b',[(-749,-57,2571,16),(-751,8,2595,13),(-754,60,2629,10),(-756,56,2745,9),(-758,108,2745,6),(-760,169,2719,2)]),(0,[(-745,15,2335,20),(-740,96,2314,14),(-735,163,2300,10),(-730,197,2264,3)]),(0,[(-768,250,2540,12),(-700,300,2565,10),(-685,343,2497,10),(-678,348,2380,8),(-670,386,2292,6)]))
BLANCS=([(-540,150,1840,15),(-510,271,1798,15),(-500,349,1743,14),(-490,405,1709,16),(-480,477,1647,14),(-470,533,1537,13),(-460,593,1476,12),(-450,645,1426,8),(-440,667,1354,3)],[(-500,220,1815,13),(-488,187,1726,12),(-475,220,1694,8),(-462,243,1624,7),(-450,264,1573,3)],[(-490,186,1744,12),(-478,174,1658,10),(-466,196,1587,8),(-454,176,1522,8),(-442,198,1448,7),(-430,224,1335,3)],[(-455,585,1480,10),(-435,649,1505,6),(-420,729,1450,3)])
def grand_tronc():
    """tronc côtelé : une côte par racine, qui monte de la terre jusqu'aux charpentières, et tout est fondu en une seule peau"""
    cx,cy=-655,0; tu=[boyau([(cx,cy,236,205),(cx,cy,420,172),(cx+6,-8,620,158),(cx+10,-30,820,146),(cx+20,-60,1000,118),(cx+20,-80,1130,70)],24,.05,g=1)]
    for i,(a,b) in enumerate(PIEDS):
        u=Vector((a-cx,b-cy)); g=lambda f:(cx+u.x*f,cy+u.y*f); w=(-u.y*.14,u.x*.14); h=math.atan2(b-cy,a-cx); s=(-1)**i; f=lambda r,dh:(cx+r*math.cos(h+dh),cy+r*math.sin(h+dh))
        tu.append(boyau([(*g(1.62),104,20),(g(1.36)[0]+w[0]*.5*s,g(1.36)[1]+w[1]*.5*s,150,44),(*g(1.06),205,64),(g(.86)[0]-w[0]*.4*s,g(.86)[1]-w[1]*.4*s,318,72),(*f(158,.05*s),470,66),(*f(146,.16*s),660,60),(*f(128,.30*s),850,54),(*f(92,.44*s),1030,42),(*f(50,.5*s),1150,26)],16,.10,g=10+i))
    # racines qui courent (vue plongeante, V032) et voûtes vers le pont
    for g,p in enumerate(([(-600,150,520,86),(-430,176,474,72),(-260,206,430,64),(-110,208,378,60),(-30,197,262,58),(2,190,96,70)],[(-580,106,480,72),(-516,150,390,54),(-474,184,270,44),(-440,204,104,40)],[(-580,-90,480,72),(-520,-124,390,52),(-480,-156,270,42),(-450,-172,96,36)],
        [(-600,200,250,60),(-554,305,172,42),(-530,400,158,36),(-505,500,146,30),(-484,610,126,14)],[(-690,210,260,60),(-740,300,206,42),(-765,420,190,32),(-769,530,176,14)],[(-590,-190,250,58),(-550,-260,186,42),(-500,-370,150,36),(-442,-495,124,14)],[(-700,-200,270,60),(-720,-320,222,44),(-742,-455,190,16)],[(-790,-180,270,56),(-835,-310,224,42),(-872,-430,196,14)],
        [(-930,110,190,52),(-1060,150,160,42),(-1190,50,150,34),(-1290,-40,118,12)])): tu.append(boyau(p,16,.12,g=30+g))
    # masse moussue qui porte la grosse branche cassée au-dessus du pont
    tu+=[boyau([(-700,10,680,120),(-560,8,790,150),(-470,8,826,160),(-380,8,838,110)],24,.05,g=3)]
    tu+=[boyau(p,20,.07,g=50+i) for i,p in enumerate(GROS.values())]; peau('grand arbre',tu,ecv)
    for a,p in FINS: branche([q[:3] for q in(GROS[a][-1:] if a else [])+p],1,ecv,rs=[q[3] for q in(GROS[a][-1:] if a else [])+p],n=5)
    for p in BLANCS: branche([q[:3] for q in p],1,bclair,rs=[q[3] for q in p],n=5)
    g=random.Random(5)
    for a,p in FINS:       # rameaux crochus au bout des branches
        for q in(p[-3:-1] if len(p)>2 else ()): rameaux(q[:3],Vector(p[-1][:3])-Vector(p[-3][:3])+Vector((g.gauss(0,90),g.gauss(0,50),g.gauss(20,50))),130,max(3,q[3]*.5),1,g,ecv)
def eclats():
    """la cassure : grandes esquilles pâles à arêtes franches sur la branche nord, bois jaune à nu entre elles"""
    def esquille(P,m,d=34):
        n=len(P); c=sum((Vector(p) for p in P),Vector())/n; av=[tuple(Vector(p)+(Vector(p)-c)*.02) for p in P]; ar=[(x-d,y,z) for x,y,z in P]; mi=tuple(c+Vector((16,0,0))); objet('esquille',av+ar+[mi],[(i,(i+1)%n,2*n) for i in range(n)]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],m)
    esquille([(-372,-178,1266),(-352,-139,1193),(-340,-85,1099),(-338,-25,1022),(-356,8,885),(-358,-28,906),(-350,-76,1020),(-354,-128,1062),(-366,-168,1146)],bclair,70); esquille([(-370,52,1050),(-352,85,1090),(-330,152,1118),(-344,142,1057),(-356,114,977),(-366,92,912),(-366,74,984)],bclair,70)
    esquille([(-384,-72,930),(-380,-26,922),(-376,2,897),(-376,76,990),(-380,91,921),(-376,50,789),(-372,-14,687),(-376,-55,741)],bpal,60)
def cassee():
    """la grosse branche couchée au-dessus du pont : gaine de bois pâle qui s'effile vers l'est et finit en quelques dents, second pli déchiré plus près du tronc, branche moussue qui en sort et se divise en deux. Points repris de V048 (rayons de la caméra recalée)"""
    co=48; g=random.Random(17)
    def gaine(p,dents,m,ep,ouvre,gr,n=9):
        """tube creux le long de (x,y,z,rayon) ; son bord est coupé en dents larges, un peu retroussées"""
        P=lisse_courbe(p,n); N=len(P)-1; q=random.Random(gr); nd=6; am=[q.uniform(.35,1) for _ in range(nd)]; V=[]
        dent=lambda j:(lambda u:am[int(u)%nd]*(1-abs(2*(u%1)-1))**.8)(j/co*nd+.3)
        for i,c in enumerate(P):
            d=(P[min(N,i+1)].xyz-P[max(0,i-1)].xyz).normalized(); a=Vector((d.y,-d.x,0)).normalized(); b=a.cross(d); b=b if b.z>0 else -b; w=max(0,(i-N+n*.55)/(n*.55))
            for k in range(co): h=2*pi*k/co; r=c.w*(1+.055*math.sin(3*h+i*.10+gr)+.035*math.sin(5*h-i*.07)+ouvre*w*w*(.3+dent(k))); V.append(tuple(c.xyz+d*dents*w*(dent(k)-.35)+a*r*math.cos(h)+b*r*math.sin(h)))
        o=objet('gaine',V,[(i*co+k,i*co+(k+1)%co,(i+1)*co+(k+1)%co,(i+1)*co+k) for i in range(N) for k in range(co)],m); q=o.modifiers.new('e','SOLIDIFY'); q.thickness=ep*K; q.offset=-1; q=o.modifiers.new('b','BEVEL'); q.width=3*K; q.segments=1; q.limit_method='ANGLE'; q.angle_limit=.9; o.data.shade_smooth(); q=o.modifiers.new('p','EDGE_SPLIT'); q.split_angle=math.radians(38); return o
    gaine([(-700,0,905,190),(-560,0,895,172),(-400,0,868,146),(-260,0,832,112),(-140,0,800,88),(-30,0,768,72),(48,0,752,62)],70,bpal,13,.16,3); gaine([(-720,0,930,214),(-560,2,914,190),(-420,2,890,166),(-300,2,862,136),(-190,2,830,108)],105,bpal,16,.30,8)
    for q,r_ in(((-150,60,890),30),((-330,110,930),44),((-240,-70,770),40)): objet('éclat',[tuple(Vector(q)+Vector(v)*r_) for v in((-2.2,0,-.3),(1.7,.35,.55),(.7,.3,-.75),(-.4,.75,.1))],[(0,1,3),(1,2,3),(2,0,3),(0,2,1)],bclair)
    B1=[(-480,-50,960,60),(-330,-48,958,58),(-160,-44,920,54),(-16,-40,876,54),(111,-36,846,58),(200,-38,846,56),(252,-42,878,44),(298,-46,934,34),(345,-54,1018,28),(384,-60,1110,24),(410,-40,1230,19),(400,-6,1340,13),(430,20,1420,6)]; B2=[(150,-20,800,40),(215,-6,782,32),(262,0,794,28),(306,2,824,25),(338,0,858,23),(368,-10,896,20),(450,-30,968,16),(560,-52,1040,11),(690,-70,1090,5)]; B3=[(300,-4,752,12),(215,-4,745,15),(170,0,733,16),(115,4,737,11),(60,4,730,9)]
    peau('bough',[boyau(p,16,.12,g=70+i) for i,p in enumerate((B1[:-2],B2[:-1],B3))],branchg,7,2)
    for p in(B1[-4:],B2[-3:],[(262,0,790,12),(286,24,772,8),(290,40,742,4)]): branche([q[:3] for q in p],1,branchg,rs=[q[3] for q in p],n=5)
    for (x,y,z),v,l,r_ in(((120,-50,895),(-.35,-.2,1),190,10),((70,-40,905),(.3,-.1,1),160,9),((20,-40,925),(-.5,.1,1),170,9),((384,-60,1110),(-.8,.3,.5),150,8),((402,-20,1300),(.7,.3,.3),170,7),((450,-30,968),(.3,.5,.8),150,7),((560,-52,1040),(.6,-.5,.4),130,6)): rameaux((x,y,z),v,l,r_,2,g,branchg)
    for k,(x,h_) in enumerate(((212,58),(184,50),(166,54),(138,44))): boite(x,26,776-k*3,7,5,h_,bclair,R.uniform(-8,8),1,R.uniform(-6,6))      # éclats pâles plantés sous la branche
    for x,y,z,r_,a_ in((262,-43,888,46,.9),(150,-37,846,64,.15)):          # liens de corde
        o=objet('lien',*boyau([(r_*1.05*math.cos(t),0,r_*1.05*math.sin(t),6) for t in np.linspace(0,2*pi,13)],8,.2,1),noirm); o.matrix_world=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(a_,4,'Y')@Matrix.Rotation(pi/2,4,'Z')
    rune=mat('rune',(70,235,190),.5,0,.8,brosse=0,sale=0)
    for i,x in enumerate((136,121,104,88,74,58)): u=(x-111)/127; y,z=-37+58*math.cos(.72),850-u*26+58*math.sin(.72); [tube([(x+a,y+3-b*.62,z+b*.75),(x+c,y+3-e*.62,z+e*.75)],1.6,rune) for a,b,c,e in(((-5,-6,0,7),(0,7,5,-6)),((-5,0,5,0),(0,-7,0,7)),((-5,-5,5,5),(-5,5,5,-5)))[i%3]]
def talisman(x,y,z,e,h=60,m=None,forme=0):
    """amulette de brindilles pendue à un lien : étoile à six branches, ou grand triangle"""
    m=m or noirm; q=R.uniform(-.5,.5); P=lambda a,b:(x+a*math.sin(q),y+a*math.cos(q),z+b); tube([(x,y,z+h),(x,y,z+e*(.5 if forme else .1))],max(1.2,e*.05),m)
    if forme: T=[(e*math.cos(a),e*math.sin(a)) for a in(pi/2,pi/2+2.09,pi/2+4.19)]; [tube([P(T[i][0]*1.18,T[i][1]*1.18),P(T[(i+1)%3][0]*1.18,T[(i+1)%3][1]*1.18)],e*.065,m) for i in range(3)]; [tube([P(*t),P(0,0)],e*.04,m) for t in T]
    else: [tube([P(-e*math.cos(a),-e*math.sin(a)),P(e*math.cos(a),e*math.sin(a))],e*.075,m) for a in(.3,.3+pi/3,.3+2*pi/3)]; tube([P(e*.55*math.cos(t),e*.55*math.sin(t)) for t in np.linspace(0,2*pi,7)],e*.05,m)
branchg=bois('bough sombre',(84,78,68),.5,.5,1.7,(160,60,60))
def corbeau(x,y,z,rot,e=1): fusion('corbeau',[(0,0,0,9,4,5,-25),(8,0,6,4,3.4,3.6),(-13,0,-5,9,2.5,1.6,-20),(13,0,6,4,1,1)],noirm,1.2).matrix_world=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Scale(e,4)
def vol(x,y,z,rot,e=1):
    """corbeau en vol, ailes levées"""
    P=rep(x,y,rot); V=[(*P(a*e,b*e),z+c*e) for a,b,c in((14,0,2),(4,0,5),(-16,0,-2),(6,14,12),(-4,16,10),(0,34,20),(-8,30,14),(6,-14,12),(-4,-16,10),(0,-34,20),(-8,-30,14),(2,0,-4))]; objet('vol',V,[(0,1,11),(1,2,11),(0,11,2),(1,3,4),(3,5,6,4),(1,4,2),(1,8,7),(7,8,10,9),(1,2,8)],noirm)
def branche(p,r,m=None,rs=None,n=10,j=8):
    """branche tordue : points lissés, irréguliers, qui s'affinent"""
    N=len(p); rs=[r*q for q in rs] if rs else [r*(1-.85*i/(N-1)) for i in range(N)]
    if len(rs)<N: rs=rs+[rs[-1]]*(N-len(rs))
    o=objet('branche',*boyau([(*a,b) for a,b in zip(p,rs)],14,.09,n,int(abs(p[0][0]*7+p[0][1]*3))),m or ecorce,lisse=True); o.cycles.shadow_terminator_geometry_offset=.2; o.cycles.shadow_terminator_offset=.12; return o
def rameaux(p,d,l,r,n,g,m=None):
    """branchages morts, noirs et crochus"""
    if n<0 or l<16: return
    P=[p]; v=Vector(d).normalized(); q=Vector(p)
    for _ in range(4): v=(v+Vector((g.gauss(0,.33),g.gauss(0,.33),g.gauss(.05,.28)))).normalized(); q=q+v*l/4; P.append(tuple(q))
    tube(P,r,m or branchn,rs=[1,.85,.7,.55,.35])
    for i in range(1,5):
        if g.random()<.8: rameaux(P[i],v+Vector((g.gauss(0,.9),g.gauss(0,.9),g.gauss(0,.7))),l*.58,r*.52,n-1,g,m)
g3=random.Random(11); _arbre=hauts(True); _arbre.__enter__(); grand_tronc(); eclats(); cassee()
for q in((262,-2,712,24,66),(300,-48,900,15,34),(140,-8,694,19,66),(-750,440,727,34,190,None,1),(-750,540,480,30,110),(-740,470,610,24,260)): talisman(*q)
for q in((-450,457,1541,46,110,bclair,1),(-450,535,1361,62,130,bclair,1),(-640,-760,2130,90,160,None,1)): talisman(*q)
for x,y,z in((-740,-186,2747),(-690,-248,2290),(-690,-105,2152),(-740,122,2165),(-600,245,2241),(-740,183,1724),(-560,354,1763),(-600,489,1964),(-740,691,1875),(-590,765,1904),(-560,839,1864),(-620,619,1699),(-620,-648,2489),(-620,-620,2563)): vol(x,y,z,R.uniform(0,360),1.5)
for q in((-420,-42,1535,60,1.6),(-740,595,818,40,1.6),(60,-44,942,40),(250,-44,905,200),(0,-40,938,320),(1091,470,690,250),(20,-100,462,140)): corbeau(*q)
_arbre.__exit__()
champ=mat('champignons',(110,200,210),.5,0,.8,brosse=0)
for x,y,z in((-318,190,200),(-326,176,232),(-300,214,170),(-352,-160,210),(-338,-186,170),(-560,-226,190),(-470,226,170),(-466,214,196)): 
    for i in range(4): a,b=x+R.uniform(-9,9),y+R.uniform(-9,9); tour(a,b,z+R.uniform(-8,8),[(.8,0),(.8,4),(4,5),(3,7),(.5,8)],champ,8)
    lampe(x+34*(1 if x>-545 else -1),y+34*(1 if y>0 else -1),z+26,1.1,(.4,.95,1),16)
# ================================================================== plateau est : mur en couronne, grille, lions de bronze
def ligne(pts,z0,z1,m=None,pil=0,coif=0,ep=26,gr=False,bal=False,assise=True):
    """mur libre le long d'une ligne ; l'extérieur visible est à droite du sens de parcours"""
    for a,b in zip(pts,pts[1:]):
        l,Bm,P,_=cadre_mur(a,b,0); Bm(m or pierre,(-4,z0-60,-ep),(l+4,z1,0)); pan(a,b,z0,z1,m or pierre,pil=pil if l>pil*.6 else 0,coif=coif,assise=assise)
        if gr: grille([(*P(0,z1,-ep/2)[:2],z1),(*P(l,z1,-ep/2)[:2],z1)],82,15)
        if bal: ajour(P(0,0,-ep/2)[:2],P(l,0,-ep/2)[:2],z1)
blocp=peint('blocs de la grille',(82,86,78),'pierre',(170,70),trait=.30,ecart=.05,coulures=.36,usure=.4); moulp=peint('moulure de la grille',(104,112,102),usure=.5,rayon=3,coulures=.3); _garde=(blocs,pierre2); blocs,pierre2=blocp,moulp
def anneau(s):
    """demi-couronne autour du plateau ; s = 1 au nord, -1 au sud"""
    q=[(1712,s*262),(1690,s*345),(1640,s*420),(1560,s*490),(1470,s*530),(1370,s*548),(1290,s*545)]; q=q[::-1] if s<0 else q; q=q[::-1]
    for i,(a,b) in enumerate(zip(q,q[1:])):
        l,Bm,P,_=cadre_mur(a,b,0); Bm(blocs,(-6,200,-30),(l+6,800,0)); pan(a,b,286,800,blocs)
        grille([(*P(0,0,-14)[:2],806),(*P(l,0,-14)[:2],806)],86,15)
        if i%2==0: x,y,_=P(0,0,-8); boite(x,y,250,62,62,600,blocs,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))); boite(x,y,850,80,80,14,pierre2,20); (boite(x,y,864,58,58,34,pierre2,20),vase(x,y,898,1.15)) if i==2 else tour(x,y,864,[(46,0),(40,8),(30,14),(5,64)],pierre2,4,False,pi/4)
anneau(1); anneau(-1)
def portail(x=1706):
    """deux grands piliers à obélisque, arche de pierre et grille en éventail"""
    for y in(224,-282+58):
        s=1 if y>0 else -1; boite(x,y,240,118,118,40,pierre2,0,4); boite(x,y,280,100,100,560,blocs,0,3); boite(x,y,560,110,110,12,pierre2); boite(x,y,838,124,124,14,pierre2,0,4); boite(x,y,852,144,144,16,pierre2,0,5)
        boite(x,y,868,96,96,76,blocs,0,4); boite(x,y,944,122,122,14,pierre2,0,5); tour(x,y,958,[(52,0),(52,8),(40,16),(38,30),(44,34),(30,44),(24,60),(22,66),(28,70),(14,76),(12,84),(5,170),(1,196)],bronze,4,False,pi/4)
        for d in(-1,1): tour(x-52,y+d*34,872,[(17,0),(17,24)],pierre2,14); sphere(x-50,y+d*40,900,15,pierre2)
    R0=[(x+k*20,-168,168) for k in(-1,1)]; n=18; za=600; rr=164
    for k in range(n):
        t0,t1=pi*k/n,pi*(k+1)/n; P=[(rr*math.cos(t),za+rr*.62*math.sin(t)) for t in(t0,t1)]; Q=[(max(-170,min(170,p[0]*1.14)),za+(p[1]-za)*1.22+4) for p in P]
        for X_ in(x-24,x+24): L.poly(blocs,[(X_,P[0][0],P[0][1]),(X_,P[1][0],P[1][1]),(X_,P[1][0],800),(X_,P[0][0],800)],[(0,1,2,3)]); 
        L.poly(pierre2,[(x-32,p[0],p[1]) for p in P+Q[::-1]]+[(x-24,p[0],p[1]) for p in P+Q[::-1]],[(0,1,2,3),(0,1,5,4),(2,3,7,6)]); L.poly(blocs,[(x-24,*P[0]),(x-24,*P[1]),(x+24,*P[1]),(x+24,*P[0])],[(0,1,2,3)])
    for s in(-1,1): B(blocs,(x-24,min(s*164,s*176),240),(x+24,max(s*164,s*176),800))
    B(pierre2,(x-40,-176,800),(x+40,176,816)); B(pierre2,(x-48,-176,816),(x+48,176,830)); B(blocs,(x-22,-176,830),(x+22,176,900)); B(pierre2,(x-38,-176,900),(x+38,176,914)); B(pierre2,(x-28,-64,914),(x+28,64,922))
    grille([(x-34,-170,830),(x-34,170,830)],64,14)
    for k in range(-10,11): y=k*15.6; h=za-20+rr*.6*math.sqrt(max(0,1-(y/164)**2)); L.boite(fer,(x,y,0),(1,0,0),(0,1,0),(0,0,1),(-2,-2,286),(2,2,h))
    for h in(300,420,540): B(fer,(x-3,-160,h),(x+3,160,h+6))
    for k in range(9): t=pi*k/8; tube([(x-5,34*math.cos(t),za-10+22*math.sin(t)),(x-5,160*math.cos(t),za-10+99*math.sin(t))],2.4,fer)
    for r in(34,90,159): tube([(x-5,r*math.cos(pi*k/14),za-10+r*.62*math.sin(pi*k/14)) for k in range(15)],3,fer)
    lampe(x+120,0,470,34,(1,.8,.5),40); lampe(x-70,150,330,14,(1,.82,.5),14); lampe(x-70,-150,330,14,(1,.82,.5),14)
def agrandi(f,x,y,z,e,dx=0):
    """construit f() puis l'agrandit autour de (x, y, z)"""
    L.vider(); av=set(bpy.data.objects); f(); L.vider(); bpy.context.view_layer.update(); M=Matrix.Translation(((x+dx)*K,y*K,z*K))@Matrix.Scale(e,4)@Matrix.Translation((-x*K,-y*K,-z*K))
    for o in set(bpy.data.objects)-av: o.matrix_world=M@o.matrix_world
agrandi(portail,1706,0,262,1.25,-20); blocs,pierre2=_garde; lampe(1240,900,640,30,(.85,.95,.9),60)
def lion(x,y,z,s):
    """sphinx assis très droit, tourné vers le nord (s=1) ou le sud (s=-1)"""
    P=[(-44,0,40,52,36,40),(-14,0,72,40,33,58,-34),(-58,30,26,38,15,28),(-58,-30,26,38,15,28),(26,0,112,28,28,76,10),(34,0,66,26,29,60),(46,17,52,11,12,56),(46,-17,52,11,12,56),(60,18,9,20,12,9),(60,-18,9,20,12,9),(32,0,186,25,26,38),(26,0,206,22,34,46),(44,0,226,25,22,30),(66,0,218,13,12,12),(24,20,254,7,5,14),(24,-20,254,7,5,14),(-70,0,10,56,38,10)]
    o=fusion('lion',P,bronze,4,2); o.matrix_world=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(math.radians(90*s),4,'Z')@Matrix.Scale(1.04,4)
    tube([(x+a*1,y-s*b,z+c) for a,b,c in((0,100,20),(26,104,12),(44,70,9),(46,20,8))],6,bronze)
for x,y,s in((1091,430,1),(1101,-459,-1)):
    b=sol(x-90,y); boite(x,y,80,140,250,60,pierre,0,5); boite(x,y,120,118,226,350,pierre,0,3); boite(x,y,250,128,236,12,pierre2,0,4); boite(x,y,466,134,244,12,pierre2,0,4); boite(x,y,478,150,260,14,pierre2,0,5); boite(x,y,492,128,238,14,socle,0,4); lion(x,y,506,s)
    pan((x-59,y+113),(x-59,y-113),140,470,pierre)
# bord du plateau et murs du parc côté est, avec leurs bouches de tunnel éclairées
def tunnel(y0,y1,x=1196):
    ym=(y0+y1)/2; w=(y1-y0)/2; n=12; l,Bm,P,_=cadre_mur((x,y1+34),(x,y0-34),0)
    for k in range(n):
        t0,t1=-1+2*k/n,-1+2*(k+1)/n; f=lambda t:176+62*(1-abs(t)**2.4)**(1/2.2); a,b=ym+w*t0,ym+w*t1; L.poly(pierre,[(x,a,f(t0)),(x,b,f(t1)),(x,b,300),(x,a,300)],[(0,1,2,3)]); L.poly(blafard,[(x,a,f(t0)),(x,b,f(t1)),(x+230,b,f(t1)),(x+230,a,f(t0))],[(0,1,2,3)])
        for g,h in((0,12),(12,22)): L.poly(pierre2,[(x-8+g*.3,a,f(t0)+g),(x-8+g*.3,b,f(t1)+g),(x-8+g*.3,b,f(t1)+h),(x-8+g*.3,a,f(t0)+h),(x,a,f(t0)+g),(x,b,f(t1)+g)],[(0,1,2,3),(0,1,5,4)])
    for y in(y0,y1): L.poly(blafard,[(x,y,60),(x+230,y,60),(x+230,y,180),(x,y,180)],[(0,1,2,3)])
    B(blafard,(x+228,y0,60),(x+232,y1,240)); B(blafard,(x,y0,100),(x+230,y1,131)); lampe(x+150,ym,205,26,(.95,1,.95),26); lampe(x+30,ym,200,8,(.95,1,.95),20)
    for a,b in((y0-34,y0),(y1,y1+34)): B(pierre,(x,a,60),(x+20,b,300))
tunnel(60,280); tunnel(-330,-60); B(pierre2,(1184,-370,288),(1204,310,300))
ligne([(1196,60),(1196,-60)],110,292,pierre,assise=False)
ligne([(1046,800),(1030,640),(1040,560),(1080,520),(1100,470),(1160,380),(1196,310)],132,264,blocs,bal=True,assise=False); ligne([(1196,-362),(1168,-420),(1100,-510),(1062,-540)],132,292,blocs,bal=True,assise=False)
for y,d in((-217,-1),(211,1)): boite(1200,y,280,64,64,90,pierre2,0,4); lanterne(1200,y,366,22,0,.9); ajour((1212,y),(1232,d*400),292)
for y in(-108,108): ajour((1252,y),(1206,y*1.7),294)
# mur nord-est : longue terrasse basse, enseigne Red Cross et panneau GREENWICH
ligne([(1046,800),(1010,830)],132,262,blocs,assise=False)
def cursive(x,y,z,rot,e,m,r=1.5):
    """« Red Cross » tracé au pinceau : une suite de traits liés, points en unités de corps"""
    T_=(((-.1,1.55),(.15,2.1),(.5,2.15),(.35,1.1),(.1,0)),((.5,2.15),(1.1,2.2),(1.25,1.7),(.9,1.25),(.45,1.12),(.85,.55),(1.25,.02),(1.6,.18)),((1.6,.18),(2.05,.55),(2.15,.9),(1.9,1),(1.72,.6),(1.85,.1),(2.15,.02),(2.5,.3)),((3.2,.9),(2.85,1.05),(2.55,.6),(2.65,.05),(2.95,.15),(3.2,.8),(3.5,2.25)),((3.2,.8),(3.15,.15),(3.35,.02),(3.7,.4)),((5.5,1.75),(5.25,2.2),(4.6,2.0),(4.2,1.1),(4.4,.2),(5.0,0),(5.6,.45)),((5.6,.45),(5.9,1.1),(6.0,.92),(6.3,.98),(6.2,.35),(6.35,.02),(6.65,.3)),((7.1,.95),(6.8,.95),(6.65,.4),(6.9,0),(7.2,.35),(7.1,.95),(7.5,.8)),((7.5,.3),(7.95,1.1),(8.0,.55),(8.1,.2),(7.8,0),(7.6,.15)),((8.1,.25),(8.65,1.1),(8.7,.55),(8.8,.2),(8.5,0),(8.3,.15)),((-.2,-.45),(3,-.62),(6,-.5),(9.2,-.25)))
    P=rep(x,y,rot)
    for t in T_:
        q=[Vector((a,b,0)) for a,b in t]; q=[q[0]]+q+[q[-1]]; p=[.5*(2*q[i]+(q[i+1]-q[i-1])*u+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*u*u+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*u**3) for i in range(1,len(q)-2) for u in(0,.25,.5,.75)]+[q[-1]]; tube([(*P((v.x-4.5)*e,-3),z+(v.y-1)*e) for v in p],r,m)
plaque('',905,790,356,-42,190,78,46,panneau); rc=mat('lettres passees',(118,140,126),.9,brosse=.4); cursive(907,787,356,-42,17,rc); texte('Drink',862,829,384,20,rc,-42,ep=1,police=CURSIF); texte('COLA',946,751,328,19,rc,-42,ep=1,police=SERIF)
for d in(-74,74): boite(909+d*.743,795-d*.669,150,7,7,200,fer)
ajour((840,858),(985,727),262); ligne([(840,858),(985,727),(1046,640)],132,262,blocs,assise=False)
def mur_long(a,b,z1,**k): ligne([a,b],132,z1,blocs,**k)
mur_long((768,846),(1046,800),262,bal=True,assise=False); boite(940,622,120,66,66,150,pierre,-50,4); boite(940,622,270,82,82,14,pierre2,-50,5); plaque('GREENWICH',914,600,226,-50,150,38,26,panneau)
# escaliers nord, de part et d'autre du bloc de pierre
prisme([(376,836),(612,836),(612,950),(376,950)],[],60,396,pierre,pierre2); [pan(a,b,132,396,pierre) for a,b in(((376,836),(612,836)),((612,836),(612,950)),((376,950),(376,836)))]; B(pierre2,(360,820,396),(628,960,410))
def dalle_roche(x,y,z,rot):
    """grande plaque de rocher couchée, inclinée depuis les marches (V030) ; a : vers la droite de la photo, b : vers le fond"""
    rb=peint('roche bleue',(96,126,150),usure=.7,rayon=12,touche=130,aplats=.24,brosse=.13,coulures=0,pied=.2); P=rep(x,y,rot); bm=bmesh.new()
    for a,b,h in((-100,-70,-20),(-110,10,-20),(-70,70,-20),(80,66,-20),(150,14,-20),(120,-72,-20),(-92,-36,58),(-98,14,76),(-58,48,78),(-6,52,62),(66,36,30),(124,4,6),(70,-52,12),(-20,-58,42)): X,Y=P(a,b); bm.verts.new((X*K,Y*K,(z+h)*K))
    bmesh.ops.convex_hull(bm,input=bm.verts); me=bpy.data.meshes.new('dalle'); bm.to_mesh(me); bm.free(); me.materials.append(rb); o=bpy.data.objects.new('dalle',me); bpy.context.scene.collection.objects.link(o); q=o.modifiers.new('b','BEVEL'); q.width=9*K; q.segments=3; me.shade_smooth(); q=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
dalle_roche(505,776,150,-107); [roc(x,y,r_,z) for x,y,r_,z in((372,768,26,.6),(618,764,30,.6))]
marches(146,372,772,950,9); marches(616,772,772,950,9)
prisme([(66,740),(140,740),(140,960),(66,960)],[],60,270,pierre,pierre2); pan((66,740),(140,740),132,270,pierre,assise=False); pan((140,740),(140,960),200,270,pierre,assise=False); ajour((70,746),(136,746),274); ajour((134,746),(134,950),274); plaque('UPTOWN',103,736,244,0,78,24,19,panneau)
ligne([(-420,786),(-330,770),(-150,775),(-60,790),(66,790)],134,262,blocs,bal=True,assise=False); ligne([(-740,800),(-600,835),(-520,800),(-420,786)],134,262,blocs,assise=False)
# bord sud
marches(-150,60,-1030,-1190,8); ligne([(384,-1000),(240,-1140),(150,-1150),(64,-1130)],140,262,blocs,bal=True,assise=False); plaque('DOWNTOWN',116,-1112,222,171,112,28,20,panneau); ligne([(-154,-1130),(-230,-1080),(-400,-1080),(-500,-1130),(-720,-1140)],140,262,blocs,bal=True,assise=False)
plaque('GREENWICH',-622,-1100,214,176,104,28,20,panneau)
# ================================================================== le temple (bâtiment tourné à 45°)
pt_=peint('pierre du temple',(98,118,110),coulures=.3); pt2=peint('moulure du temple',(110,130,126),usure=.7,rayon=3); porteb=mat('porte orangee',(176,104,62),.85,brosse=.3)
def temple():
    for k in(2,5):
        e=J['bats'][k][0]; prisme(e,[],60,640,pt_,pt2)
        q=e if aire(e)>0 else e[::-1]
        for a,b in zip(q,q[1:]+q[:1]):
            l=math.dist(a,b)
            if l<60: continue
            w=((b[1]-a[1])/l,-(b[0]-a[0])/l); s=sol((a[0]+b[0])/2+w[0]*40,(a[1]+b[1])/2+w[1]*40); pan(a,b,s,560,pt_,assise=True); _,Bm,P,_=cadre_mur(a,b,0); Bm(pt2,(-14,600,0),(l+14,618,26)); Bm(pt2,(-20,618,0),(l+20,640,36)); Bm(pt2,(-6,560,0),(l+6,600,14))
            if l>200:
                n=max(2,int(l/150))
                for i in range(n+1): s_=min(max(l*i/n,30),l-30); Bm(pt_,(s_-28,s-20,0),(s_+28,566,13)); Bm(pt2,(s_-36,538,0),(s_+36,560,22)); Bm(pt2,(s_-34,s-20,0),(s_+34,s+22,20))
                for i in range(n):      # panneaux moulurés entre les pilastres, une applique au milieu
                    c_,d_=(i+.5)*l/n,max(16,l/n/2-52); [Bm(pt2,p_,q_) for p_,q_ in(((c_-d_,s+48,0),(c_+d_,s+58,9)),((c_-d_,500,0),(c_+d_,510,9)),((c_-d_,s+48,0),(c_-d_+10,510,9)),((c_+d_-10,s+48,0),(c_+d_,510,9)))]; Bm(pt2,(c_-d_+22,s+72,0),(c_+d_-22,486,4))
                    if i==n//2: X_,Y_,_=P(c_,0,4); applique(X_,Y_,430,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),15,(.75,1,.7))
    # façade nord-ouest : colonnes cannelées, porte de planches dans une niche éclairée en vert, coquille et lampe
    a,b=(688,-680),(552,-808); a,b=(384+168*.0+168,-988+180),(688,-680); l,Bm,P,r=cadre_mur(b,a,0)   # de droite à gauche en venant du nord-ouest
    Bm(percee(pt_),(-40,470,-190),(l+40,640,0)); Bm(pt2,(-50,470,0),(l+50,486,14)); Bm(pt2,(-60,600,0),(l+60,618,26)); Bm(pt2,(-66,618,0),(l+66,640,38)); Bm(pt_,(-10,100,-78),(l+10,472,-48))
    m=l/2
    for d,z0,z1,e in((62,132,400,24),(78,132,412,14)): Bm(pierre2,(m-d-16,z0,-48),(m-d,z1,-48+e)); Bm(pierre2,(m+d,z0,-48),(m+d+16,z1,-48+e)); Bm(pierre2,(m-d-16,z1-14,-48),(m+d+16,z1,-48+e+4))
    for k in range(6): Bm(porteb if k%2 else boisb,(m-62+k*20.6,132,-48),(m-62+(k+1)*20.6-1,330,-40))
    for h in(160,238,316): Bm(boisf,(m-62,h,-40),(m+62,h+14,-34))
    Bm(blanc,(m-68,334,-48),(m+68,414,-40)); Bm(blanc,(m-68,334,-40),(m+68,340,-28)); Bm(blanc,(m-68,408,-40),(m+68,414,-28))
    for q0,q1,d in((1,.82,-32),(.74,.58,-28),(.5,.34,-24)):      # ovales moulurés autour de la lampe
        o0=[(m+58*q*math.cos(2*pi*k/28),374+31*q*math.sin(2*pi*k/28)) for q in(q0,q1) for k in range(28)]; L.poly(blanc,[P(*p,d) for p in o0]+[P(*p,-42) for p in o0],[(k,(k+1)%28,28+(k+1)%28,28+k) for k in range(28)]+[(k,(k+1)%28,56+(k+1)%28,56+k) for k in range(28)]+[(28+k,28+(k+1)%28,84+(k+1)%28,84+k) for k in range(28)])
    x,y,z=P(m+10,372,-16); o=sphere(0,0,0,13,mat('amande',(196,224,140),.4,0,1.5,brosse=0),1,0,3); bpy.context.view_layer.update(); o.matrix_world=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(math.radians(r),4,'Z')@Matrix.Rotation(.12,4,'Y')@Matrix.Diagonal((1.75,.7,1,1))@o.matrix_world
    pt=[P(m+10+(24+2.5*math.sin(5*a))*math.cos(a),372+(14+1.5*math.cos(7*a))*math.sin(a)+(24*math.cos(a))*.12,-12) for a in np.linspace(0,2*pi,25)]; tube(pt,2.6,fer); tube([P(m-12,376,-10),P(m-28,383,-12),P(m-42,390,-18),P(m-50,392,-28)],5.5,fer,rs=[.7,.9,1.5,1.7])
    for d in(0,110): x,y,z=P(m-60+d,440,14); lampe(x,y,z-10,7,(.62,1,.74),20)
    x,y,z=P(m,430,40); lampe(x,y,z,15,(.66,1,.76),20)
    for s in(-6,l+6):
        x,y,_=P(s,0,6); c=132; tour(x,y,c-10,[(31,0),(31,22),(25,26),(27,34),(22,40)],pt2,20); tour(x,y,c+30,[(20,0),(20.5,140),(18,300)],pt2,28); tour(x,y,c+330,[(18,0),(21,4),(19,10),(31,34)],pt2,20); boite(x,y,c+364,72,72,14,pt2,45)
    # façade sud-ouest : fronton, lanterne et porte ouvragée vert pâle
    a,b=(384,-988),(748,-1344); l,Bm,P,r=cadre_mur(a,b,0); L.poly(pt2,[P(l*.2,640,24),P(l*.8,640,24),P(l*.5,770,24),P(l*.2,640,-120),P(l*.8,640,-120),P(l*.5,770,-120)],[(0,1,2),(0,2,5,3),(1,4,5,2)]); Bm(pt2,(l*.18,634,0),(l*.82,652,40))
    s=l*.58; Bm(blanc,(s-56,256,0),(s+56,448,14)); Bm(pt2,(s-68,256,0),(s-54,456,22)); Bm(pt2,(s+54,256,0),(s+68,456,22)); Bm(pt2,(s-74,448,0),(s+74,466,30)); Bm(mat('fond de porte',(120,150,130),.8,0,.12),(s-42,262,14),(s+42,436,15))
    for i in range(5): Bm(blanc,(s-40+i*17,262,15),(s-34+i*17,436,18))
    for i in range(4): Bm(blanc,(s-42,290+i*40,15),(s+42,296+i*40,18))
    x,y,_=P(s-120,0,0); applique(x,y,470,r-90,46,(.75,1,.7))
temple(); lampe(480,-660,420,46,(.74,1,.84),50); lampe(800,-920,520,70,(.7,1,.85),60)
# ---- porte du bout est du temple, côté parc : muret et coins
for x,y,r in((-255,430,48),(-150,452,34),(560,634,46),(770,430,30),(-40,-420,34),(-150,-300,28),(-620,-560,40),(640,-420,26),(955,560,62),(980,500,44),(1000,-480,40),(620,-560,28),(-640,480,60),(-760,-420,52),(-700,520,34),(360,-850,30)): roc(x,y,r,.55)
for x,y,r in((620,250,46),(-190,250,60),(590,372,34),(-1010,-300,60),(-1130,340,70),(-900,-560,44)): roc(x,y,r,.7)
def parc_vegetal():
    M=np.load(f'{ICI}/verte_masques.npz')['pel']; q=lambda x,y:M[min(M.shape[0]-1,max(0,int((HY-y)/8))),min(M.shape[1]-1,max(0,int((x+HX)/8)))]
    n=0
    while n<110:
        x,y=R.uniform(-1500,1300),R.uniform(-1300,1000); d=q(x,y)
        if -34<d<-4 and not est_bat(x,y): herbe(x,y,None,.55+.45*R.random()); n+=1
        elif d<=-60 and R.random()<.3 and not est_bat(x,y): herbe(x,y,None,.8); n+=1
parc_vegetal()
for x,y in((-85,314),(715,337),(-88,-348),(686,-327)):
    for k in range(5): a=R.uniform(0,6.28); [herbe(x+74*max(-1,min(1,1.35*math.cos(a)))+R.uniform(-14,14),y+74*max(-1,min(1,1.35*math.sin(a)))+R.uniform(-14,14),None,R.uniform(.8,1.3)) for _ in range(5)]
# ================================================================== bâtiments
percee_toit=percee(toit)
store=peint('store',(150,128,104),usure=0,touche=30,coulures=.2)
def facade(a,b,z0,z1,s):
    """façade de ville : contreforts à ressauts, trois sortes de fenêtres (jumelées, triple en arc, simple à fronton), vitres ternes, stores inégaux, corniche à consoles"""
    l,Bm,P,_=cadre_mur(a,b,z0); H=z1-z0; T,V=s['pierre'],s['verre']; F=s['menuiserie']; ct=s.get('contrefort',2); n=max(1,round((l-30)/s['travee'])); pas=(l-30)/n; co=s['hcorn']; rez=min(s['rez'],H-co*2); ne=max(1,round((H-co-rez)/s['etage'])); et=(H-co-rez)/ne
    if l<50: return
    Bm(T,(0,0,0),(l,s['soubassement'],9)); Bm(T,(-14,H-co*.42,0),(l+14,H+5,s['corniche'])); Bm(T,(-8,H-co*.75,0),(l+8,H-co*.42,s['corniche']*.55)); Bm(T,(0,H-co*1.25,0),(l,H-co*1.1,8)); Bm(T,(0,rez-14,0),(l,rez,11))
    for i in range(int(l/52)): Bm(T,(i*52+16,H-co*1.05,0),(i*52+34,H-co*.42,s['corniche']*.86)); Bm(T,(i*52+18,H-co*1.75,0),(i*52+32,H-co*1.05,s['corniche']*.42))      # grosses consoles à deux ressauts
    for i in range(int((H-co*1.3)/32)): [Bm(T,(l-w_ if q else -3,i*32+1,0),(l+3 if q else w_,i*32+29,9)) for q in(0,1) for w_ in((34,22)[i%2]*s.get('chaine',1),)]      # chaînes d'angle
    def vitre(x,y,w,h):
        r=R.random(); on=r<s['allume']; Bm(s['lumiere'] if on else V,(x-w/2,y,0),(x+w/2,y+h,1)); k=R.random()
        if k<.55: Bm(store,(x-w/2,y+h*(1-R.uniform(.15,.6)),1),(x+w/2,y+h,2))
        Bm(F,(x-1.4,y,1),(x+1.4,y+h,3)); Bm(F,(x-w/2,y+h*.5-1.4,1),(x+w/2,y+h*.5+1.4,3.4))
        for q in(-1,1): Bm(T,(x+q*(w/2+4)-4,y-3,0),(x+q*(w/2+4)+4,y+h+3,10))
    def arc(x,y,r,m,d,e=6):
        for k in range(8): t0,t1=pi*k/8,pi*(k+1)/8; L.poly(m,[P(x+q*math.cos(t),y+q*math.sin(t)*.8,d_) for d_ in(d,0) for q,t in((r,t0),(r,t1),(r+e,t1),(r+e,t0))],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
    for i in range(n):
        x=15+(i+.5)*pas
        for e in range(ne):
            y=rez+e*et+et*.2; h=min(et*.62,s['fen'][1]); ty=(s['type']+i+(e//2)*2)%3 if s['type']<4 else s['type']-4      # 7 : fenêtre simple sans fronton
            if ty==0:
                w=min(27,pas*.24)
                for q in(-1,1): vitre(x+q*(w*.5+6),y,w,h)
                Bm(T,(x-w-14,y+h,0),(x+w+14,y+h+9,9)); Bm(T,(x-w-16,y-9,0),(x+w+16,y-1,10)); [Bm(T,(x+q*(w+8)-3,y-18,0),(x+q*(w+8)+3,y-9,8)) for q in(-1,1)]
            elif ty==1:
                w=min(22,pas*.2)
                for q in(-1,0,1): vitre(x+q*(w+6),y,w,h*(.8 if q else .92))
                arc(x,y+h*.86,w*1.5+10,T,8,7); Bm(T,(x-w*1.5-18,y-8,0),(x+w*1.5+18,y,10))
            else:
                w=min(s['fen'][0],pas*.46); vitre(x,y,w,h); yy=y+h+5; Bm(T,(x-w/2-12,yy-3,0),(x+w/2+12,yy+3,11)); Bm(T,(x-w/2-12,y-9,0),(x+w/2+12,y-2,11))
                if e%2==0 and s['type']!=7: L.poly(T,[P(x-w/2-13,yy+3,d) for d in(0,)]+[P(x+w/2+13,yy+3,0),P(x,yy+20,0),P(x-w/2-13,yy+3,10),P(x+w/2+13,yy+3,10),P(x,yy+20,10)],[(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
        g=s['rezchaussee']
        if g=='arcades': w=pas*.6; q=rez-60-w*.4; Bm(V,(x-w/2,s['soubassement'],0),(x+w/2,q,1)); L.poly(V,[P(x+w/2*math.cos(pi*k/8),q+w*.4*math.sin(pi*k/8),1) for k in range(9)],[tuple(range(9))]); arc(x,q,w/2,T,12,11); [Bm(T,(x+k*(w/2+5.5)-5.5,0,0),(x+k*(w/2+5.5)+5.5,q,12)) for k in(-1,1)]; [Bm(F,(x+k*w/4-2,s['soubassement'],1),(x+k*w/4+2,q+w*.3,5)) for k in(-1,0,1)]; Bm(F,(x-w/2,q-3,1),(x+w/2,q+3,6))
        elif rez>90: vitre(x,s['soubassement']+rez*.22,min(44,pas*.4),rez*.5)
    if ct:
        for i in range(0,n+1,ct):
            x=15+i*pas; 
            for f0,f1,w,d in[(q0,q1,q2,q3*s.get('plat',1)) for q0,q1,q2,q3 in((0,.36,19,30),(.36,.72,15,22),(.72,1,12,15))]: y0,y1=(H-co*1.1)*f0,(H-co*1.1)*f1; Bm(s.get('mcontre',s['mur']),(x-w,y0,0),(x+w,y1-8,d)); Bm(T,(x-w-3,y1-8,0),(x+w+3,y1,d+4))
def retrait(p,d):
    """contour rentré de d, coins compris"""
    p=p if aire(p)>0 else p[::-1]; q=[]; n=len(p)
    for i in range(n):
        a,b,c=Vector(p[i-1]),Vector(p[i]),Vector(p[(i+1)%n]); u,v=(b-a).normalized(),(c-b).normalized(); nu,nv=Vector((-u.y,u.x)),Vector((-v.y,v.x)); k=1+nu.dot(nv); q.append(tuple(b+(nu+nv)*d/max(.4,k)))
    return q
def combles(e,z,h,m,pas=130,allume=.35):
    """comble brisé d'ardoise, faîte de zinc, lucarnes éclairées par endroits (V013, V024)"""
    p=retrait(e,16); q=retrait(e,62); n=len(p); objet('comble',[(*v,z) for v in p]+[(*v,z+h) for v in q],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],m); prisme(retrait(e,56),[],z+h-3,z+h+9,pierre2,toit)
    for a,b in zip(p,p[1:]+p[:1]):
        l=math.dist(a,b)
        if l<150: continue
        _,Bm,P,_=cadre_mur(a,b,z); k=max(1,round((l-60)/pas))
        for i in range(k): x=30+(i+.5)*(l-60)/k; Bm(m,(x-24,14,-56),(x+24,h*.72,-6)); Bm(pierre2,(x-27,h*.72,-58),(x+27,h*.72+7,0)); Bm(pierre2,(x-21,16,-6),(x+21,h*.68,-4)); Bm(creme if R.random()<allume else verre,(x-15,20,-5),(x+15,h*.64,-3)); Bm(boisf,(x-1.3,20,-3),(x+1.3,h*.64,-2)); L.poly(pierre2,[P(x-27,h*.72+7,0),P(x+27,h*.72+7,0),P(x,h*.72+22,0),P(x-27,h*.72+7,-58),P(x+27,h*.72+7,-58),P(x,h*.72+22,-58)],[(0,1,2),(0,2,5,3),(1,4,5,2)])
def bati(e,z0,z1,s,socle_=None,mini=60,trous=(),para=26,nu=None,rez=None):
    """bâtiment sur un grand soubassement aveugle : fenêtres à partir de z0 seulement. nu(mx,my) : côté laissé nu"""
    s={**STYLE,**dict(toit=toit,pierre=pierre2,verre=verre,lumiere=lum,menuiserie=boisf),**s}; prisme(e,list(trous),60,z1,s['mur'],s['toit'],para=para,mrebord=s['pierre']); q=e if aire(e)>0 else e[::-1]
    for a,b in zip(q,q[1:]+q[:1]):
        l=math.dist(a,b)
        if l<mini: continue
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; w=((b[1]-a[1])/l,-(b[0]-a[0])/l)
        if abs(abs(mx)-HX)<30 and abs(w[0])>.9 or abs(abs(my)-HY)<30 and abs(w[1])>.9: continue      # bord de carte
        g=sol(mx+w[0]*44,my+w[1]*44)
        if socle_ and z0-g>60: pan(a,b,g,z0,socle_,pil=280,assise=True)
        if nu and nu(mx,my): continue
        (facade if s.get('type') else arete)(a,b,max(z0,g) if socle_ else g,z1,{**s,'soubassement':10 if socle_ else 26})
def arcade(a,b,z,h,larg,ha,m=None,prof=60,fond=None,porte=False,ep=16):
    """grande arche en relief dans un mur, avec claveaux ; éclairée du fond, ou fermée par une porte de bois"""
    l,Bm,P,_=cadre_mur(a,b,z); m=m or pierre2; n=max(1,int(l/larg)); pas=l/n; r=min(pas*.36,larg*.4); hd=ha-r
    for i in range(n):
        c=(i+.5)*pas; k=12; A=[(c+r*math.cos(pi*j/k),hd+r*math.sin(pi*j/k)) for j in range(k+1)]; f=fond or creme
        L.poly(boisf if porte else f,[P(*p,1.5) for p in A]+[P(c-r,0,1.5),P(c+r,0,1.5)],[tuple(range(k+3))])
        for j in range(k):
            for q0,q1,d in((1,1.07,6),(1.07,1.2,ep),(1.2,1.26,8)): p0,p1=[(c+(x-c)*q0,hd+(y-hd)*q0) for x,y in A[j:j+2]]; p2,p3=[(c+(x-c)*q1,hd+(y-hd)*q1) for x,y in A[j:j+2]]; L.poly(m,[P(*p0,d),P(*p1,d),P(*p3,d),P(*p2,d),P(*p0,0),P(*p1,0),P(*p3,0),P(*p2,0)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
        for s in(-1,1):
            x0,x1=sorted((c+s*r,c+s*r*1.26)); Bm(m,(x0,0,0),(x1,hd,ep-2)); Bm(m,(x0-5,hd-10,0),(x1+5,hd+4,ep+6)); Bm(m,(x0-4,0,0),(x1+4,26,ep+4))
        Bm(m,(c-9,ha-6,0),(c+9,ha+r*.34,ep+8))
        if porte:
            for j in range(1,8): Bm(noirm,(c-r+j*r/4-1,0,1),(c-r+j*r/4+1,hd+r*.5,2.2))
            Bm(boisf,(c-r,hd-6,0),(c+r,hd+6,8)); [Bm(fer,(c+s*r*.5-r*.4,h_,1),(c+s*r*.5+r*.4,h_+5,4)) for s in(-1,1) for h_ in(hd*.25,hd*.7)]
        else:
            for j in range(1,4): Bm(boisf,(c-r+j*r/2-2,0,1),(c-r+j*r/2+2,hd+(r*.8 if j!=2 else r),4))
            for h_ in(hd*.33,hd*.66,hd): Bm(boisf,(c-r,h_-2,1),(c+r,h_+2,4))
            x,y,_=P(c,0,50); lampe(x,y,z+ha*.45,14,(1,.66,.34),30)
# bibliothèque (ouest du parc) : haut socle aveugle, puis des rangs de fenêtres, quelques-unes allumées par paires
blafc=verre_allume('fenetre pale',(236,204,166),.62)
grisb=peint('pierre brun gris',(92,104,106),'pierre',(230,86),trait=.13,ecart=.03,coulures=.4); moul=peint('moulures brun gris',(112,120,118),coulures=.3); brgw=peint('brique greenwich',(122,82,70),'brique',trait=.2,ecart=.06,coulures=.4,poil=(40,14))
def facade_nord(a,b,z0,haut):
    """la face du grand immeuble tournée vers le canal et la place (V000, V013, V024) : un seul étage de socle, puis brique brun-rose entre pilastres crème, frontons, premier rang allumé, rampe de lampes au pied"""
    l,Bm,P,_=cadre_mur(a,b,0); n=7; pas=l/n; Z1=1478; br=peint('brique brun rose',(150,98,82),'brique',trait=.16,ecart=.06,coulures=.35,poil=(40,14)); cr=peint('pilastre creme',(164,142,116),coulures=.3); lo,hi_=(778,1478) if haut else (430,778)
    if not haut: Bm(moul,(-18,z0-30,0),(l+18,z0+26,26)); Bm(grisb,(0,z0+26,0),(l,406,14)); [Bm(blafc if i%3 else verre,((i+.5)*pas-20,316,14),((i+.5)*pas+20,384,15.5)) for i in range(n)]; Bm(cr,(-10,406,0),(l+10,418,22)); Bm(cr,(-16,418,0),(l+16,430,30))
    Bm(br,(0,lo,0),(l,hi_,4))
    for i in range(n+1): c=min(max(i*pas,15),l-15); Bm(cr,(c-15,lo,0),(c+15,hi_,15)); (Bm(cr,(c-20,430,0),(c+20,460,21)) if not haut else Bm(cr,(c-21,1440,0),(c+21,Z1,22)))
    for y,h,p in((458,128,1),(638,112,0),(834,130,1),(1056,126,0),(1276,122,0)):
        if (y>778)!=haut: continue
        Bm(cr,(0,y-20,0),(l,y-12,9)) if p else None
        for i in range(n):
            c=(i+.5)*pas; w=46; on=R.random()<(.85 if y<600 else .32); Bm(blafc if on else verre,(c-w/2,y,4),(c+w/2,y+h,6)); Bm(store,(c-w/2,y+h*R.uniform(.5,.9),6),(c+w/2,y+h,7)); Bm(boisf,(c-w/2,y+h*.5-2,6),(c+w/2,y+h*.5+2,9)); [Bm(cr,(c+q*30-7,y-8,0),(c+q*30+7,y+h+8,13)) for q in(-1,1)]; Bm(cr,(c-40,y-14,0),(c+40,y-6,17)); Bm(cr,(c-38,y+h,0),(c+38,y+h+11,15))
            if p: L.poly(cr,[P(c-46,y+h+11,20),P(c+46,y+h+11,20),P(c,y+h+38,20),P(c-46,y+h+11,0),P(c+46,y+h+11,0),P(c,y+h+38,0)],[(0,1,2),(1,4,5,2),(2,5,3,0),(0,3,4,1)])
    if haut:
        for h0,h1,d in((1478,1500,14),(1500,1512,28),(1512,1534,48),(1534,1544,56),(1706,1722,30),(1722,1744,56)): Bm(cr if d<50 else moul,(-d*.7,h0,0),(l+d*.7,h1,d))
        for i in range(n): c=(i+.5)*pas; Bm(blafc if R.random()<.5 else verre,(c-24,1582,0),(c+24,1684,3)); [Bm(cr,(c+q*31-7,1574,0),(c+q*31+7,1694,8)) for q in(-1,1)]; [Bm(cr,(c+q*pas*.36-8,1450,0),(c+q*pas*.36+8,1512,34)) for q in(-1,1)]
        return
    for i in range(6): x,y,_=P((i+.5)*l/6,0,120); spot(x,y,300,x,y-120,900,84,(1,.68,.46),100,14)
def facade_greenwich(a,b,z0,haut):
    """façade de l'immeuble Greenwich, niveaux relevés sur la vue plongeante : socle lisse à deux bandeaux, rang de fenêtres éclairées, puis des panneaux de brique dentelés entre des travées de pierre, frontons au premier rang, attique et double corniche"""
    l,Bm,P,_=cadre_mur(a,b,0); n=max(1,round(l/232)); pas=l/n; Z1=1478
    for h0,h1,d in((z0-30,z0+30,26),(z0+30,350,14),(350,366,20),(582,600,16),(754,778,20),(1478,1500,12),(1500,1512,26),(1512,1534,46),(1534,1544,54),(1706,1722,30),(1722,1744,56)):
        if (h0>=778)==haut: Bm(moul if h1-h0<40 else grisb,(-d*.7,h0,0),(l+d*.7,h1,d))
    def fen(c,y,w,h,on,d=0):
        Bm(blafc if on else verre,(c-w/2,y,d),(c+w/2,y+h,d+1.5)); Bm(store,(c-w/2,y+h*(.52 if on else R.uniform(.45,1)),d+1.5),(c+w/2,y+h,d+2.5)); Bm(boisf,(c-w/2,y+h*.5-2,d+2),(c+w/2,y+h*.5+2,d+4.5)); [Bm(boisf,(c+q*w/2-2.5,y,d+1),(c+q*w/2+2.5,y+h,d+5)) for q in(-1,1)]; Bm(moul,(c-w/2-9,y-10,d),(c+w/2+9,y,d+12))
    centre=lambda i:((i+.5)*pas,n%2 and i==n//2 and n>1)
    if not haut:
        for i in range(n):
            c,mil=centre(i)
            for q in((-39,39) if mil else (0,)): fen(c+q,656,62,84,R.random()<.82)
        return
    for i in range(n+1): c=min(max(i*pas,17),l-17); Bm(grisb,(c-17,778,0),(c+17,Z1,13)); Bm(moul,(c-21,1120,0),(c+21,1130,15))
    for i in range(n):
        c,mil=centre(i); dq=6 if mil else 0; w=60
        for s_ in(-1,1):       # panneaux de brique au bord dentelé par les chaînages de pierre
            x0,x1=c+s_*49,c+s_*(pas/2-19); x0,x1=min(x0,x1),max(x0,x1)
            if x1-x0<14: continue
            Bm(brgw,(x0,790,0),(x1,Z1-6,5+dq))
            for k in range(26):
                y=790+k*26
                if k%2: Bm(grisb,(x0-1,y,0),(x0+R.uniform(7,12),y+26,8+dq)); Bm(grisb,(x1-R.uniform(7,12),y,0),(x1+1,y+26,8+dq))
        Bm(grisb,(c-49,778,0),(c+49,Z1,6+dq)); d=6+dq
        for y,h,p in((840,134,1),(1092,136,0),(1307,134,0)):
            fen(c,y,w,h,p==0 and R.random()<.5,d); [Bm(moul,(c+q*39-8,y-8,d),(c+q*39+8,y+h+10,d+8)) for q in(-1,1)]; Bm(moul,(c-49,y+h,d),(c+49,y+h+12,d+10))
            if p:
                [Bm(moul,(c+q*46-9,y+h-30,d),(c+q*46+9,y+h+14,d+18)) for q in(-1,1)]; Bm(moul,(c-68,y+h+12,d),(c+68,y+h+23,d+26)); L.poly(moul,[P(c-68,y+h+23,d+26),P(c+68,y+h+23,d+26),P(c,y+h+58,d+26),P(c-68,y+h+23,0),P(c+68,y+h+23,0),P(c,y+h+58,0)],[(0,1,2),(1,4,5,2),(2,5,3,0)]); L.poly(grisb,[P(c-44,y+h+28,d+27),P(c+44,y+h+28,d+27),P(c,y+h+50,d+27)],[(0,1,2)])
            elif y<1200: Bm(moul,(c-32,y+h+26,d),(c+32,y+h+58,d+4))
        [Bm(moul,(c+q*52-9,1396,d),(c+q*52+9,Z1,d+20)) for q in(-1,1)]       # consoles sous la corniche
        for q in((-52,52) if mil else (0,)): fen(c+q,1582,54,106,False,2)
        for s_ in(-1,1): x=c+s_*pas*.30 if not mil else c+s_*pas*.42; Bm(moul,(x-pas*.11,1572,0),(x+pas*.11,1696,5))
    for i in range(int(l/40)): Bm(moul,(i*40+8,1690,0),(i*40+26,1708,30))
def immeuble_greenwich(haut):
    e=J['bats'][3][0]; prisme(e,[],778 if haut else 60,1735 if haut else 790,grisb,toit); q=e if aire(e)>0 else e[::-1]
    for a,b in zip(q,q[1:]+q[:1]):
        l=math.dist(a,b); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; w=((b[1]-a[1])/l,-(b[0]-a[0])/l)
        if l>60: (facade_nord if w[1]>.99 and l>500 else facade_greenwich)(a,b,sol(mx+w[0]*44,my+w[1]*44),haut)
immeuble_greenwich(False)
for a,b in(((-1048,-1352),(-720,-1352)),): arcade(a,b,260,0,160,190)
arcade((-720,-1330),(-720,-1090),256,0,120,184)
# immeubles bruns à l'ouest, combles d'ardoise verte
e=J['bats'][4][0]; bati(e,180,820,dict(chaine=.5,type=6,contrefort=3,mur=brun,pierre=gresr,allume=.3,travee=104,fen=(46,88),etage=132,rez=150,rezchaussee='fenetres',lumiere=creme,corniche=44,hcorn=48)); combles(e,818,130,sarcelle)
# grand immeuble sombre au nord-ouest, avec sa réclame peinte effacée
e=J['bats'][7][0]; clair=peint('pierre creme',(170,158,138),aplats=.07,brosse=.05,coulures=.22); bati(e,260,686,dict(mur=gris,pierre=clair,toit=toit,allume=.16,travee=130,etage=150,rezchaussee=''),nu=lambda x,y:x>-2040 and y>500); pan((-2034,434),(-2034,1528),260,686,clair,gris)
prisme([(-2784,446),(-2046,446),(-2046,1540),(-2784,1540)],[],210,656,gris,peint('zinc de toit bas',(118,98,90),aplats=.3,touche=260)); gai=peint('gaine de toit',(150,146,142),usure=.5,touche=60)      # toit plein, à conduits (vue plongeante)
def conduit(p,r,z,m=None):
    """gaine ronde coudée : colliers tous les 130 et aux coudes, pieds de fer"""
    m=m or gai; q=[(a,b,z) for a,b in p]; tube([q[0]]+[v for i in range(1,len(q)-1) for v in(tuple(Vector(q[i]).lerp(Vector(q[i-1]),min(.45,r*1.5/math.dist(q[i],q[i-1])))),tuple(Vector(q[i]).lerp(Vector(q[i+1]),min(.45,r*1.5/math.dist(q[i],q[i+1])))))]+[q[-1]],r,m)
    for a,b in zip(p,p[1:]):
        l=math.dist(a,b); u=Vector((b[0]-a[0],b[1]-a[1],0)).normalized(); n=max(2,int(l/130)+1)
        for k in range(n): t=r*1.6+(l-r*3.2)*k/(n-1); o=cyl(0,0,0,r*1.16,9,m,cote=18); o.matrix_world=Matrix.Translation(((a[0]+u.x*t)*K,(a[1]+u.y*t)*K,z*K))@u.to_track_quat('Z','Y').to_matrix().to_4x4()
def event(x,y,z,rot=0,e=1):
    """caisson à lames inclinées"""
    boite(x,y,z,86*e,66*e,14,gris,rot,3); boite(x,y,z+14,70*e,52*e,44*e,gai,rot,3); P=rep(x,y,rot); [boite(*P(0,s*27*e),z+20+k*9*e,58*e,5,3,fer,rot,0,24*s) for s in(-1,1) for k in range(4)]; boite(x,y,z+14+44*e,84*e,64*e,7,gris,rot,3)
for p,r_ in((((-2650,600),(-2440,600),(-2440,800),(-2240,800)),20),(((-2120,700),(-2120,960),(-2330,960),(-2330,1080)),17),(((-2660,760),(-2560,760),(-2560,1040),(-2650,1040)),15),(((-2140,1120),(-2140,1490)),19)): conduit(p,r_,656+r_+8)
for x_,y_,q_,e_ in((-2300,560,0,1.1),(-2200,620,90,.9),(-2520,900,0,1),(-2420,1080,90,1.1),(-2650,1200,0,.9),(-2110,1040,0,.8)): event(x_,y_,656,q_,e_)
for x_,y_ in((-2640,520),(-2360,680),(-2240,1000)): tour(x_,y_,656,[(13,0),(13,44),(22,50),(22,60),(4,72)],fer,14)
for x0,x1,y0,y1 in((-2590,-2200,1170,1500),):
    for q_ in((x0-26,x0,y0-26,y1+26),(x1,x1+26,y0-26,y1+26),(x0,x1,y0-26,y0),(x0,x1,y1,y1+26)): B(gai,(q_[0],q_[2],650),(q_[1],q_[3],716))
    B(noirm,(x0,y0,656),(x1,y1,664)); [boite((x0+x1)/2,y0+18+k*(y1-y0-36)/9,676,x1-x0,24,6,gai,0,1,32) for k in range(10)]; [sphere(x_,y_,718,7,fer) for x_ in(x0-13,x1+13) for y_ in(y0,(y0+y1)/2,y1)]
for a,b in(((-2034,428),(-2034,1552)),((-2688,434),(-2030,434))): _,Bm,_,_=cadre_mur(a,b,0); l=math.dist(a,b); [Bm(clair,(-d_,h0,-20),(l+d_,h1,d_)) for h0,h1,d_ in((540,566,14),(590,612,26),(612,700,44),(700,716,56))]; Bm(peint('zinc bleu',(112,132,146),aplats=.2),(-50,716,-60),(l+50,722,50))
B(mat('chaux',(96,88,86),.95,brosse=.4),(-2036,560,400),(-2027,1010,600)); boite(-2030,474,250,70,92,300,clair,0,4); boite(-2030,474,540,84,106,18,clair,0,5)
lampe(-1770,320,650,90,(1,.90,.76),40)      # la corniche est claire (V042)
texte('Ethereal',-2025,780,520,124,mat('reclame',(58,48,50),.95,brosse=.4,sale=0),90,ep=.4); texte('SOAPS & TONICS',-2025,780,436,40,bpy.data.materials['reclame'],90,ep=.4)
CONT={12:[(-742,2560),(-742,1872),(-496,1872),(-496,2430),(-556,2560)],14:[(-2060,2560),(-2060,1966),(-1576,1966),(-1566,2366),(-1894,2366),(-1894,2560)]}      # contours simplifiés des combles : les décrochements étroits se retournaient et laissaient un trou noir
# nord : deux immeubles bourgeois à corniches denticulées, et le grand bloc de brique
def platre(z1=1000):
    """façade de plâtre nue : six petites fenêtres noires sans cadre, porte de bois à deux battants, lierre au bord du toit (V027, V044, image officielle)"""
    e=J['bats'][12][0]; pl=peint('platre',(126,118,106),aplats=.24,coulures=.5,pied=.5); prisme(e,[],60,z1,pl,toit,para=20,mrebord=pierre2); q=e if aire(e)>0 else e[::-1]
    for a,b in zip(q,q[1:]+q[:1]):
        l,Bm,P,_=cadre_mur(a,b,0)
        if l<150 or abs(a[1]-HY)<30 and abs(b[1]-HY)<30: continue
        n=2 if l<420 else 4; [(Bm(noirm,((i+.5)*l/n-30,z,-1),((i+.5)*l/n+30,z+110,.6)),Bm(pierre2,((i+.5)*l/n-34,z-8,0),((i+.5)*l/n+34,z,8)),Bm(boisf,((i+.5)*l/n-1.5,z,0),((i+.5)*l/n+1.5,z+110,2))) for i in range(n) for z in(524,680,836)]
        if a[1]<1900 and b[1]<1900:
            c=l*.62; Bm(pl,(c-84,250,0),(c+84,478,8)); Bm(pierre2,(c-90,470,0),(c+90,486,16)); [Bm(boisb,(c+s_*32-31,258,0),(c+s_*32+31,462,11)) for s_ in(-1,1)]; [Bm(boisf,(c+s_*32-31,h_,0),(c+s_*32+31,h_+9,14)) for s_ in(-1,1) for h_ in(270,356,446)]; Bm(noirm,(c-1,258,0),(c+1,462,12)); X_,Y_,_=P(c,0,60); lampe(X_,Y_,520,16,(1,.74,.46),14)
        Bm(pierre2,(0,490,0),(l,500,7)); lierre_boules(a,b,z1+10,int(l/16))
def lierre_boules(a,b,z,n):
    _,_,P,_=cadre_mur(a,b,0); l=math.dist(a,b); g=random.Random(int(l)); [copie(g.choice(T3),*P(g.uniform(8,l-8),z-abs(g.gauss(0,58)),5),g.uniform(0,360),g.uniform(.16,.34)) for _ in range(n)]
platre()
for k,z,m,mo,al,ty in((13,1000,gresr,gres,.24,6),(14,1130,brun,gresr,.22,0)): bati(J['bats'][k][0],260,z,dict(type=ty or 3,mur=m,pierre=mo,allume=al,travee=124,etage=146,rez=170,fen=(48,92),rezchaussee='arcades',corniche=44,hcorn=54,lumiere=creme)); k==14 and combles(CONT[k],z-2,120,sarcelle)
# sud : long bâtiment aux arcades de pierre, chaudes
def portique(a,b,za,zt,ep=60,gris=gris,pierre2=moul):
    """corps de bâtiment sur une grande arche ouverte qui enjambe la rue"""
    l,Bm,P,_=cadre_mur(a,b,260); r=l*.40; c=l/2; n=14; hd=za-r*.8; f=lambda t:(c+r*math.cos(t),hd+r*.8*math.sin(t))
    for d,s in((0,1),(-ep,-1)):
        for k in range(n):
            p,q=f(pi*k/n),f(pi*(k+1)/n); L.poly(gris,[P(*p,d),P(*q,d),P(q[0],zt,d),P(p[0],zt,d)],[(0,1,2,3)])
            for e0,e1,h in((1,1.08,8),(1.08,1.2,18),(1.2,1.26,8)): g=lambda p,e:(c+(p[0]-c)*e,hd+(p[1]-hd)*e); L.poly(pierre2,[P(*g(p,e0),d+s*h),P(*g(q,e0),d+s*h),P(*g(q,e1),d+s*h),P(*g(p,e1),d+s*h),P(*g(p,e0),d),P(*g(q,e0),d),P(*g(q,e1),d),P(*g(p,e1),d)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
    for k in range(n): p,q=f(pi*k/n),f(pi*(k+1)/n); L.poly(interieur,[P(*p,0),P(*q,0),P(*q,-ep),P(*p,-ep)],[(0,1,2,3)])
    for x0,x1 in((0,c-r),(c+r,l)): Bm(gris,(x0,-20,-ep),(x1,zt,0)); Bm(pierre2,(x0-6,hd-10,-ep-10),(x1+6,hd+6,12)); Bm(pierre2,(x0-6,-20,-ep-10),(x1+6,30,12))
    Bm(gris,(0,zt-1,-ep),(l,zt,0)); Bm(pierre2,(-6,za+18,0),(l+6,za+32,14)); facade(a,b,260+za+34,260+zt,{**STYLE,**dict(type=1,mur=gris,pierre=pierre2,verre=verre,lumiere=creme,menuiserie=boisf,allume=.2,travee=150,fen=(62,112),etage=170,rez=20,rezchaussee='',corniche=40,hcorn=50,soubassement=0)}); x,y,_=P(c,0,-ep/2); lampe(x,y,260+za*.62,60,(1,.66,.36),30)
def mur_arcs(a,b,z,zt,arcs,ep=64,m=None,mo=None,chaud=None,imposte=None):
    """grand mur percé d'arches surbaissées à embrasure profonde : arcs = [(centre, largeur, hauteur, flèche)] le long du mur"""
    l,Bm,P,_=cadre_mur(a,b,z); m=m or gris; mo=mo or moul; H=zt-z; bords=[0]; n=16
    for c,w,h,fl in sorted(arcs):
        A=[(c-w/2*math.cos(pi*k/n),h-fl+fl*math.sin(pi*k/n)**.9) for k in range(n+1)]; bords+=[c-w/2,c+w/2]
        for p,q in zip(A,A[1:]):
            L.poly(m,[P(*p,0),P(*q,0),P(q[0],H,0),P(p[0],H,0),P(*p,-ep),P(*q,-ep),P(q[0],H,-ep),P(p[0],H,-ep)],[(0,1,2,3),(4,5,6,7),(0,1,5,4)])
            for e0,e1,d in((0,7,9),(7,26,18),(26,33,10)):
                g=lambda p,e:(p[0]+(p[0]-c)/(w/2)*e,p[1]+e*max(.25,(p[1]-h+fl)/fl)); L.poly(mo,[P(*g(p,e0),d),P(*g(q,e0),d),P(*g(q,e1),d),P(*g(p,e1),d),P(*g(p,e0),0),P(*g(q,e0),0),P(*g(q,e1),0),P(*g(p,e1),0)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
        for s_ in(-1,1): x0,x1=sorted((c+s_*w/2,c+s_*(w/2+33))); Bm(mo,(x0,0,-ep),(x1,h-fl-14,16)); Bm(mo,(x0-5,h-fl-16,-ep),(x1+5,h-fl+2,24)); Bm(mo,(x0-4,-20,-ep),(x1+4,26,24))
    bords.append(l)
    for x0,x1 in zip(bords[::2],bords[1::2]):
        if x1-x0>2: Bm(m,(x0,-20,-ep),(x1,H,0))
    Bm(mo,(0,H-16,-ep),(l,H,18)); return P
pcour=peint('pierre de la cour',(108,122,126),'pierre',(210,92),trait=.14,ecart=.04,coulures=.4); mcour=peint('moulures de la cour',(128,142,144),coulures=.3)
mur_arcs((-724,-1986),(-724,-1352),260,610,[(272,254,242,96),(556,130,286,64)],m=pcour,mo=mcour)
for y in(-1548,-1986+118): boite(-716,y,250,40,72,360,pcour,0,4); boite(-712,y,250,60,88,40,mcour,0,4); boite(-712,y,596,64,92,18,mcour,0,4)
facade((-724,-1986),(-724,-1352),610,870,{**STYLE,**dict(type=1,mur=pcour,pierre=mcour,verre=verre,lumiere=creme,menuiserie=boisf,allume=.2,travee=158,fen=(62,112),etage=170,rez=40,rezchaussee='',corniche=40,hcorn=50,soubassement=0)}); B(pcour,(-784,-1986,610),(-724,-1352,870))
prisme([(-1120,-1980),(-726,-1980),(-726,-1356),(-1120,-1356)],[],596,1130,pcour,toit); chd=peint('brique chaude',(150,96,66),'brique',trait=.25,coulures=.3); B(chd,(-1124,-1986,250),(-1110,-1480,600)); B(chd,(-1120,-1990,250),(-784,-1978,600)); [B(boisf,(-1120,y,560),(-726,y+18,597)) for y in range(-1940,-1360,96)]
for y in(-1880,-1700,-1520): boite(-1100,y,260,30,40,336,mcour,0,3)
for q in((-900,-1760,520,46),(-900,-1450,500,34),(-1040,-1860,430,24)): lampe(*q,(1,.62,.32),40)
bati(J['bats'][1][0],260,956,dict(mur=gris,pierre=pierre2,allume=.28,travee=140,etage=160,rez=210,rezchaussee='arcades',corniche=38)); 
# ================================================================== tour de l'horloge
ph_=peint('pierre de l horloge',(124,146,154),usure=.7,rayon=4,coulures=.3,aplats=.09,brosse=.06)
def horloge():
    e=J['bats'][9][0]; prisme(e,[],200,1120,ph_,toit); q=e if aire(e)>0 else e[::-1]
    for a,b in zip(q,q[1:]+q[:1]):
        if math.dist(a,b)<60: continue
        face=a[1]<1800 and b[1]<1800; pan(a,b,260,1120,ph_,pil=0 if face else 260); l,Bm,P,r=cadre_mur(a,b,0); Bm(ph_,(-10,1040,0),(l+10,1056,14)); Bm(ph_,(-26,1120,0),(l+26,1146,40)); Bm(ph_,(-16,1100,0),(l+16,1120,24))
        for i in range(int(l/34)): Bm(ph_,(i*34+6,1082,0),(i*34+22,1102,20))
        if face:      # niche haute, cloche tenue par une main sculptée
            n=16; r0=112; c=l/2; zs=870; A=[(c+r0*math.cos(pi*j/n),zs+r0*math.sin(pi*j/n)) for j in range(n+1)]; L.poly(mat('niche',(66,76,82),.95),[P(*p,1.5) for p in A]+[P(c-r0,404,1.5),P(c+r0,404,1.5)],[tuple(range(n+3))])
            for s in(-1,1):
                x0,x1=sorted((c+s*r0,c+s*(r0+46))); Bm(ph_,(x0,260,0),(x1,zs,64)); Bm(ph_,(x0-8,zs-16,0),(x1+8,zs+6,74)); Bm(ph_,(x0-8,260,0),(x1+8,300,74)); x0,x1=sorted((c+s*(r0+46),c+s*(r0+76))); Bm(ph_,(x0,260,0),(x1,1060,40))
            for j in range(n):
                p0,p1=A[j],A[j+1]; f=lambda p,q:(c+(p[0]-c)*q,zs+(p[1]-zs)*q); L.poly(ph_,[P(*p0,64),P(*p1,64),P(*f(p1,1.41),64),P(*f(p0,1.41),64),P(*p0,0),P(*p1,0),P(*f(p1,1.41),0),P(*f(p0,1.41),0)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)]); L.poly(ph_,[P(*f(p0,1.41),58),P(*f(p1,1.41),58),P(f(p1,1.41)[0],1044,58),P(f(p0,1.41)[0],1044,58)],[(0,1,2,3)])
            Bm(ph_,(c-r0-50,300,0),(c+r0+50,404,96)); Bm(ph_,(c-r0-60,392,0),(c+r0+60,408,108)); Bm(pierre,(c-r0+10,320,96),(c+r0-10,380,99))
            x,y,_=P(c,0,56); cl=mat('cloche',(116,134,134),.5,.2,brosse=.3); tour(x,y,520,[(76,0),(78,8),(70,20),(58,48),(50,90),(47,130),(40,152),(22,164),(8,168)],cl,32); tour(x,y,528,[(82,0),(82,4),(78,8)],cl,32); tour(x,y,496,[(14,0),(15,14),(6,30)],bronze,12)
            fusion('main',[(x,y-6,700,30,24,26),(x-22,y-18,716,10,12,40,-12),(x,y-22,720,10,12,44),(x+22,y-18,716,10,12,40,12),(x-34,y-4,706,9,11,30,-34),(x,y+4,770,24,24,70),(x,y+16,850,34,30,60),(x-20,y+16,900,24,26,40,20),(x+20,y+16,900,24,26,40,-20)],ph_,5,2)
            x,y,_=P(c,0,190); lampe(x,y,440,24,(.78,1,.94),30)
    # le bloc de l'horloge
    dal=peint('dalle horloge',(104,106,122),aplats=.12,coulures=.15); phb=peint('pierre du bloc',(90,106,110),usure=.7,rayon=5,coulures=.4); x,y=372,2062
    for k,(m1,m2,z_,h_) in enumerate(((520,640,1146,20),(464,604,1166,18),(408,566,1184,20))): boite(x+18-k*6,y,z_,m1,m2,h_,phb,0,5)
    boite(x,y,1206,290,510,310,phb,0,4); boite(x,y,1206,306,526,22,phb,0,4); [boite(x+a*132,y+b*242,1206,44,44,306,phb,0,3) for a in(-1,1) for b in(-1,1)]
    boite(x,y,1512,330,550,18,phb,0,5); boite(x,y,1530,430,650,20,dal,0,6); objet('toith',[(x+a*209*q,y+b*318*q,z_) for z_,q in((1548,1),(1590,.82)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],dal); y=2062-255+131
    cad=mat('cadran',(214,214,198),.7,0,.5,brosse=.12,sale=0)
    for rot in(0,):
        P=rep(x,y,rot); d=-131; c=lambda r,z0,z1,m:objet('cad',[(*P(r*math.cos(2*pi*i/40),d-q),1376+r*math.sin(2*pi*i/40)) for q in(z0,z1) for i in range(40)],[tuple(range(40,80)),tuple(range(39,-1,-1))]+[(i,(i+1)%40,40+(i+1)%40,40+i) for i in range(40)],m)
        c(138,-4,8,dal); c(128,0,9.5,fer); c(118,0,10.8,cad); [L.boite(noirm,(*P(0,d),1376),(math.cos(a_),0,math.sin(a_)),(-math.sin(a_),0,math.cos(a_)),(0,-1,0),(109,-1.2,10),(117,1.2,12)) for a_ in np.linspace(0,2*pi,61)[:-1]]; c(36,0,12,phb); c(31,0,13,cad); c(8,0,18,noirm)
        u=(math.cos(math.radians(rot)),math.sin(math.radians(rot)),0); w=(u[1],-u[0],0); o=(*P(0,d),1376)
        for k in range(12):
            t=pi/6*k; a,b=(math.cos(t),math.sin(t)); L.boite(noirm,o,tuple(u[i]*a+(0,0,1)[i]*b for i in range(3)),tuple(-u[i]*b+(0,0,1)[i]*a for i in range(3)),w,(62,-8 if k%3 else -11,11),(108,8 if k%3 else 11,13))
        for t,l,e in((1.05,58,5),(2.75,84,3.4)): a,b=(math.cos(t),math.sin(t)); L.boite(noirm,o,tuple(u[i]*a+(0,0,1)[i]*b for i in range(3)),tuple(-u[i]*b+(0,0,1)[i]*a for i in range(3)),w,(-14,-e,13),(l,e,16))
    lampe(x,y-330,1300,34,(.9,1,.95),40)
horloge(); lampe(820,2120,540,80,(.48,.84,1),90)      # reflet bleu du mur est (V006)
# poteau de pierre à double boule au coin sud-est de la tour
for x,y in((646,1778),): boite(x,y,250,106,106,20,pierre2,0,5); boite(x,y,270,92,92,14,pierre2,0,5); boite(x,y,284,74,74,166,pierre2,0,4); boite(x,y,450,92,92,16,pierre2,0,5); boite(x,y,466,70,70,16,pierre2,0,5); [sphere(x+a,y+b,484,24,pierre2,.9) for a in(-11,11) for b in(-11,11)]; sphere(x,y,502,25,pierre2)
for i in range(44): boule(640+R.uniform(-8,14),1970+i*9+R.uniform(-6,6),R.uniform(272,392)-abs(i-22)*1.4,R.uniform(26,42),1.5)      # haie haute à franges (V006)
# ================================================================== octogone : petit pavillon de brique du parc
volet=peint('volet roulant',(110,70,52),usure=.5,rayon=1,touche=40)
def octogone():
    e=J['bats'][6][0]; q=e if aire(e)>0 else e[::-1]; prisme(q,[],60,430,tan,toit); cx,cy=-112,1256; g=lambda f:[(cx+(x-cx)*f,cy+(y-cy)*f) for x,y in q]
    prisme(g(1.02),[],60,300,pierre2,pierre2); prisme(g(1.05),[],424,440,vertq,vertq); prisme(g(1.12),[],440,464,vertq,vertq); ar=peint('ardoise octogone',(92,88,80),'pierre',(30,20),trait=.35,ecart=.12,usure=.4)
    n=len(q); f_=1.13; z=464
    for f1,dz in((.93,20),(.73,20),(.53,20),(.36,18)):      # quatre couronnes en ressauts, puis le petit lanternon à toit plat (vue plongeante de référence)
        V=[(*p,z) for p in g(f_)]+[(*p,z+7) for p in g(f_)]+[(*p,z+dz) for p in g(f1-.015)]; objet('toit8',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(2*n,3*n))],ar); z+=dz-5; f_=f1
    prisme(g(.27),[],z,z+30,pierre2,pierre2); prisme(g(.32),[],z+28,z+35,vertq,vertq); objet('toit8',[(*p,z+35) for p in g(.31)]+[(*p,z+48) for p in g(.05)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],ar)
    for a,b in zip(q,q[1:]+q[:1]):
        l,Bm,Q,r=cadre_mur(a,b,0); Bm(brique,(0,262,0),(l,308,2.5)); Bm(tan,(0,404,0),(l,424,5)); 
        for s in(0,l-26): Bm(tan,(s,260,0),(s+26,424,9))
        Bm(pierre2,(0,296,0),(l,306,10)); n=max(1,int(l/120)); pas=l/n
        for i in range(n):
            c=(i+.5)*pas
            Bm(brique,(c-54,306,0),(c+54,404,2.5))
            if (i+int(a[0]))%3==1: Bm(vertq,(c-34,256,0),(c+34,400,6)); Bm(boisf,(c-28,258,6),(c+28,394,9)); Bm(tan,(c-24,330,9),(c+24,386,11)); Bm(tan,(c-24,270,9),(c+24,320,11))
            else:
                Bm(boisf,(c-44,316,0),(c+44,404,7)); Bm(noirm if i%2 else volet,(c-38,322,6),(c+38,398,8)); [Bm(boisf,(c-38+k*12.6,322,8),(c-34+k*12.6,398,10)) if i%2 else Bm(volet,(c-38,322+k*9.5,8),(c+38,328+k*9.5,10)) for k in range(1,6+2*(1-i%2))]; Bm(pierre2,(c-48,308,0),(c+48,317,12))
            x,y,_=Q(c+pas/2,0,0)
            if i<n-1 or n==1: X_,Y_,_=Q(c+(pas/2 if n>1 else 58),0,26); tube([(*Q(c+(pas/2 if n>1 else 58),0,0)[:2],386),(X_,Y_,394)],2.5,fer); sphere(X_,Y_,386,11,globe); X_,Y_,_=Q(c+(pas/2 if n>1 else 58),0,46); lampe(X_,Y_,384,13,(1,.74,.46),12)
octogone()
# ================================================================== pavillon du thé : bois olive, grandes verrières chaudes
def pavillon():
    ex=[(-1248,554),(-924,554),(-880,640),(-736,768),(-736,1526),(-1248,1526)]; z0,z1=260,540; ch=mat('verriere',(236,178,140),.35,0,1,brosse=0); q=_N(ch); no=q.t.nodes['Principled BSDF']; tn=q.n('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value=1.1; tn.inputs['Detail'].default_value=4; tn.inputs['Distortion'].default_value=1; po_=q.n('ShaderNodeNewGeometry').outputs['Position']; q.ln(po_,tn.inputs['Vector']); xyz=q.n('ShaderNodeSeparateXYZ'); q.ln(po_,xyz.inputs[0]); mr=q.n('ShaderNodeMapRange'); [setattr(mr.inputs[k],'default_value',v) for k,v in((1,2.9),(2,5.1),(3,.40),(4,.10))]; q.ln(xyz.outputs[2],mr.inputs[0]); q.ln(q.math('MULTIPLY',mr.outputs[0],q.math('MULTIPLY_ADD',tn.outputs[0],1.1,.4)),no.inputs['Emission Strength']); no.inputs['Base Color'].default_value=(.13,.085,.055,1)
    def verriere(a,b,y0=306,y1=496):
        l,Bm,P,r=cadre_mur(a,b,0); 
        if l<50: Bm(olive,(0,z0-20,-34),(l,z1,0)); return
        Bm(olive,(0,60,-34),(l,y0-10,0)); Bm(olive,(0,y1,-34),(l,z1,0)); n=max(1,round(l/150)); p=l/n
        for i in range(n+1): s=min(max(i*p,7),l-7); Bm(olive,(s-7,200,-36),(s+7,z1,6)); Bm(olive,(s-11,200,-36),(s+11,288,10)); Bm(olive,(s-9,288,-36),(s+9,295,8)); Bm(olive,(s-9,y1-4,-36),(s+9,y1+8,9))
        Bm(boisf,(0,y0-12,-38),(l,y0-4,9)); Bm(olive,(0,z0-4,0),(l,z0+16,8))
        for i in range(n):
            a_,b_=i*p+6,(i+1)*p-6; Bm(ch,(a_,y0-5,-19),(b_,y1,-17)); q=(b_-a_)/3
            for c0,c1 in zip(np.linspace(-1,1,13),np.linspace(-1,1,13)[1:]): y_=lambda c:y1-34*abs(c)**2.4; xm=(a_+b_)/2; w_=(b_-a_)/2; L.poly(olive,[P(xm+c0*w_,y_(c0),-15),P(xm+c1*w_,y_(c1),-15),P(xm+c1*w_,y1+2,-15),P(xm+c0*w_,y1+2,-15),P(xm+c0*w_,y_(c0),-3),P(xm+c1*w_,y_(c1),-3),P(xm+c1*w_,y1+2,-3),P(xm+c0*w_,y1+2,-3)],[(4,5,6,7),(0,1,5,4)])
            for k in range(1,3): e_=3.2; Bm(olive,(a_+k*q-e_,y0-5,-22),(a_+k*q+e_,y1,-10))
            for k in range(1,4): h=y0+(y1-y0)*k/4; e_=3 if k==3 else 1.8; Bm(olive,(a_,h-e_,-22),(b_,h+e_,-11))
            Bm(olive,(a_+8,276,2),(b_-8,294,3.5))
    for a,b in(((-1248,554),(-924,554)),((-924,554),(-892,640)),((-892,640),(-836,664)),((-836,664),(-736,768)),((-736,768),(-736,1044)),((-738,1226),(-738,1526)),((-738,1526),(-998,1526)),((-1152,1526),(-1248,1526)),((-1248,1516),(-1248,1236)),((-1248,1036),(-1248,564))): verriere(a,b)
    cx,cy=-992,1040; g=lambda f:[(cx+(x-cx)*f,cy+(y-cy)*f) for x,y in ex]; po=percee(olive); pt=percee(toit)
    prisme(ex,[],z1-34,z1,po,po); prisme(g(1.05),[],z1,z1+14,po,po); prisme(g(1.08),[],z1+14,z1+26,po,pt); V=[(*p,z1+26) for p in g(1.07)]+[(*p,z1+120) for p in g(.55)]; n=len(ex); objet('toitpav',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],pt)
    for a,b in(((-998,1526),(-1152,1526)),((-1248,1236),(-1248,1036)),((-738,1044),(-738,1226))):       # passages : linteau et montants
        l,Bm,P,_=cadre_mur(a,b,0); Bm(olive,(0,470,-34),(l,z1,2)); [Bm(olive,(s,250,-36),(s+14,z1,8)) for s in(0,l-14)]; x,y,_=P(l/2,0,70); lampe(x,y,440,20,(1,.86,.62),20)
    for x in(-1130,-860):
        for y in(820,1060,1300):
            if x>-900 and y<830: continue
            boite(x,y,250,34,34,24,boisf,0,3); boite(x,y,274,22,22,232,olive,0,3); boite(x,y,484,40,40,20,olive,0,4); lampe(x+60,y+60,470,18,(1,.86,.62),22)
    for q in((-1360,1380),(-1360,860),(-640,1380),(-860,1640)): lampe(*q,430,42,(1,.72,.40),50)      # halo des verrières sur la façade
    for y in(760,940,1180,1400): boite(-992,y,488,480 if y>780 else 260,16,18,po,0,2)
    def banc(x,y,r): P=rep(x,y,r); [boite(*P(0,d),282,110,8,4,boisb,r,1) for d in(-14,-4,6)]; [boite(*P(0,16),h,110,4,9,boisb,r,1) for h in(296,310)]; [boite(*P(s*46,0),260,5,34,22,fer,r,1) for s in(-1,1)]
    for q in((-1180,700,-90),(-1180,900,-90),(-1080,620,0),(-790,1420,90),(-1000,1470,180)): banc(*q)
    for x,y in((-1050,900),(-930,1180),(-1040,1340),(-900,960)):
        tour(x,y,260,[(16,0),(4,4),(4,36),(28,40),(28,44)],boisf,18); [boite(x+38*math.cos(t),y+38*math.sin(t),260,18,18,24,boisb,math.degrees(t),2) for t in(.4,2.5,4.4)]
    # bougies vertes au sol et distributeur « Sinner's Sacrifice » devant l'entrée ouest (V014, V015)
    cire=mat('bougie verte',(90,240,160),.5,0,1.3,brosse=0,sale=0)
    for x,y in((-1130,1120),(-1050,1200),(-1010,1080),(-860,1130),(-1100,1420),(-1090,760)): [tour(x+a,y+b,258,[(4,0),(4,h),(1,h+3)],cire,8) for a,b,h in((-9,0,20),(3,6,32),(12,-4,14))]; lampe(x,y,300,3,(.4,1,.7),6)
def distributeur(x,y,rot):
    P=rep(x,y,rot); z=260; bo_=mat('caisse doree',(104,66,42),.6,.2,brosse=.3); [boite(*P(a,b),z,6,6,20,fer,rot,1) for a in(-28,28) for b in(-18,18)]; boite(x,y,z+18,66,46,62,bo_,rot,3); boite(x,y,z+78,72,50,8,bronze,rot,2)
    boite(*P(0,16),z+86,66,14,86,noirm,rot,1); [boite(*P(s*32,0),z+86,7,46,86,bo_,rot,1) for s in(-1,1)]; boite(x,y,z+168,76,52,12,bo_,rot,4); boite(*P(0,-24),z+26,44,3,26,mat('tiroir',(150,116,70),.6,brosse=.2),rot,1); boite(*P(0,-25),z+58,40,6,17,bronze,rot,2); [boite(*P(-12+k*12,-28.5),z+61,10,1.5,11,mat('symbole%d'%k,((170,190,170),(190,40,34),(196,196,180))[k],.5,0,.25,brosse=.2),rot,0) for k in range(3)]; boite(*P(14,-26),z+44,30,2,8,noirm,rot,0); texte('Quarts Only',*P(14,-27.5),z+48,5.2,ecrit,rot,ep=.3,police=SERIF)
    B_v=mat('fond vert',(40,220,150),.6,0,1.5,brosse=0,sale=0); boite(*P(0,6),z+90,56,3,76,B_v,rot,0); bv=mat('boule noire',(6,16,13),.08,0,sale=0,brosse=0); re_=mat('reflet vert',(70,255,170),.3,0,1.7,brosse=0,sale=0); N_=_N(bv); b_=N_.t.nodes['Principled BSDF']; N_.ln(N_.mix(plage(N_,bruit(N_,N_.n('ShaderNodeNewGeometry').outputs['Position'],13,1,1.2),.585,.62,0,1),(.002,.02,.012),(.05,.95,.42)),b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value=1.1
    [sphere(*P(-19+c*19+(l%2)*9.5-(4 if l%2 else 0),-7+4*((c+l)%2)),z+100+l*19,14.6,bv) for l in range(4) for c in range(3-l%2) if l<3 or c==0]; lampe(*P(0,-34),z+124,9,(.4,1,.72),8)
    # enseigne de foire : panneau bombé, lettres sur un arc, deux ovales, ampoules
    en=mat('enseigne creme',(226,206,160),.6,0,.3,brosse=.2); oc=mat('ocre foire',(120,78,38),.6,brosse=.25); q=lambda u,h,d:(*P(u*.91,-12-d),z+178+h*.80); ar=lambda u,h:h+9*(1-(u/56)**2); n=12; F_=[]
    for g,m_,d in((1.05,oc,0),(1,en,3)): u_=[56*g*(-1+2*k/n) for k in range(n+1)]; V=[q(u*(1.0 if e else .82),ar(u,(48*g if e else 8/g)),d) for e in(0,1) for u in u_]; V+=[q(u*(1.0 if e else .82),ar(u,(48*g if e else 8/g)),d-3) for e in(0,1) for u in u_]; k=n+1; objet('enseigne',V,[(i,i+1,k+i+1,k+i) for i in range(n)]+[(2*k+i,2*k+i+1,3*k+i+1,3*k+i) for i in range(n)]+[(i,i+1,2*k+i+1,2*k+i) for i in range(n)]+[(k+i,k+i+1,3*k+i+1,3*k+i) for i in range(n)]+[(0,k,3*k,2*k),(n,k+n,3*k+n,2*k+n)],m_)
    for t,u0,pas,h,ta in(("SINNER'S",-40,11.6,34,23),('SACRIFICE',-29,7.2,16,11.5)):
        for i,c in enumerate(t): u=u0+i*pas+(3 if t[0:2]=='SI' and i==7 else 0); o=texte(c,*q(u,ar(u,h),4),ta,noirm,rot,ep=.8,police=SERIF); o.rotation_euler.rotate_axis('Z',-math.atan(18*u/56**2)); o.scale=(.82,1.15,1)
    for s,t in((-1,(('Pain',4,0),('for Gain',-5,2))),(1,(('Bleed',4,0),('to Succeed!',-5,2)))):
        X_,Y_=P(s*54,-20); 
        for e,m_,d in((1.1,vertf,0),(1,noirm,1.5)): o=cyl(0,0,0,1,2,m_,cote=28); o.matrix_world=Matrix.Translation((P(s*47,-19-d)[0]*K,P(s*47,-19-d)[1]*K,(z+180)*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(-s*.18,4,'Y')@Matrix.Rotation(pi/2,4,'X')@Matrix.Diagonal((19*e,11.5*e,1,1))
        for w_,h_,_ in t: o=texte(w_,*P(s*47,-23),z+180+h_,8.6 if len(w_)<6 else 6,mat('lettre rouge',(214,70,60),.7,0,.3,brosse=0) if w_=='Bleed' else en,rot,ep=.4,police=CURSIF); o.rotation_euler.rotate_axis('Z',s*-.18)
    [sphere(*q(-50+k*20,ar(-50+k*20,54),1),2.4,globe) for k in range(6)]
pavillon(); distributeur(-1290,1385,-90)
socle_=boite(-1335,560,250,96,96,84,pierre2,0,5); vase(-1335,560,334,1.9); buis(-1335,560,430,64)
# ================================================================== collines boisées derrière leurs hauts murs, à l'est
feuillu=mat('sol de colline',(58,84,48),.95,brosse=.4)
E10=J['bats'][10][0]; prisme(E10,[],60,862,blocs,feuillu); E10=E10 if aire(E10)>0 else E10[::-1]
for a,b in zip(E10,E10[1:]+E10[:1]):
    if max(a[0],b[0])>2500: continue
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; fond=mx>1690 and 1140<my<2310 or my in(1140.0,)
    if fond: pan(a,b,260,500,interieur,boisf,assise=False); continue
    pan(a,b,260,862,blocs,pil=330,coif=2 if my>0 else 1); l,Bm,P,_=cadre_mur(a,b,0)
    if l>60: grille([(*P(6,0,-16)[:2],866),(*P(l-6,0,-16)[:2],866)],84,15)
# rue du nord : la halle ouverte sous la colline (garages chauds, piliers à lanternes)
def halle():
    hs,ht=520,862; ex=[(1332,998),(1332,2560),(1720,2560),(1720,2300),(1930,2200),(1930,1500),(1712,1480),(1712,1130),(1500,998)]
    prisme(ex,[],hs,ht,percee(blocs),percee(feuillu)); a,b=(1332,2560),(1332,998); pan(a,b,hs,ht,blocs,assise=False,pil=260,coif=2); l,Bm,P,_=cadre_mur(a,b,0); grille([(*P(6,0,-16)[:2],866),(*P(l-6,0,-16)[:2],866)],84,15); pan((1332,1140),(1332,998),260,520,blocs); pan((1332,998),(1496,998),260,862,blocs,pil=160)
    Bm(pierre2,(0,hs-4,0),(l,hs+22,20)); Bm(pierre2,(0,hs+22,0),(l,hs+34,30)); Bm(pierre2,(0,hs-22,0),(l,hs-4,10))
    for y0,y1 in((1296,1494),(1660,1794),(2302,2560)):
        prisme([(1332,y0),(1364 if y0<1400 else 1752,y0),(1364 if y0<1400 else 1752,y1),(1332,y1)],[],200,hs+4,blocs,blocs); pan((1332,y1),(1332,y0),260,hs,blocs,assise=True); applique(1326,(y0+y1)/2 if y1<2400 else 2352,626,180,24)
        for d in(y0+10,y1-10): B(pierre2,(1318,d-14,260),(1336,d+14,hs-20))
        if y0==1660:      # gros massif taluté entre le dépôt et la remise (V003)
            objet('massif',[(x,y,z) for z,e in((255,30),(300,24),(300,16),(486,4)) for x,y in((1332-e,y0-e*.4),(1340,y0-e*.4),(1340,y1+e*.4),(1332-e,y1+e*.4))],[(k*4+i,k*4+(i+1)%4,k*4+4+(i+1)%4,k*4+4+i) for k in range(3) for i in range(4)],pierre2); B(pierre2,(1312,y0-14,486),(1344,y1+14,504)); [B(noirm,(1319,y0+q_*(y1-y0),310),(1326,y0+q_*(y1-y0)+1.5,484)) for q_ in(.34,.67)]
    for y0,y1,xf in((1144,1292,1690),(1500,1660,1905),(1800,2300,1905)):
        n=max(1,int((y1-y0)/230))
        for k in range(n): ym=y0+(k+.5)*(y1-y0)/n; tour(1460,ym,500,[(3,18),(3,12),(18,8),(20,4),(18,0)],globe,16); lampe(1560,ym,452,46,(1,.72,.44),50); lampe(1460,ym,470,60,(1,.70,.40),30); lampe(1660,ym,440,60,(1,.68,.38),34)
        B(interieur,(1336,y0-6,hs-6),(xf,y1+6,hs+2))
        for x in range(1420,int(xf),150): B(boisf,(x-9,y0,hs-26),(x+9,y1,hs-4))
    for x_,l_ in((1334,64),(1492,60)): boite(x_,992,240,l_,62,632,blocs,0,3); boite(x_,992,872,l_+16,78,14,pierre2,0,4); boite(x_,992,886,l_-4,58,22,pierre2,0,4)      # piles d'angle
    # rayonnages du garage sud, caisses
    for h in(300,352,404,456): B(boisf,(1660,1150,h),(1694,1284,h+7))
    for h in(307,359,411):
        for y in range(1160,1280,26): boite(1676,y,h,R.uniform(14,22),R.uniform(14,22),R.uniform(16,38),R.choice((boisb,vertf,brique,gris)),R.uniform(-15,15),2)
    for x,y,e in((1500,1190,52),(1548,1230,44),(1840,1560,56),(1780,1540,46),(1860,2140,60),(1810,2170,48),(1560,2270,54)): caisse(x,y,260,e)
def caisse(x,y,z,e,rot=None):
    r=R.uniform(-25,25) if rot is None else rot; boite(x,y,z,e,e,e-3,boisb,r,1.5); P=rep(x,y,r); boite(x,y,z-1,e+4,e+4,8,boisf,r,1)
    for d in(-1,1): boite(*P(0,d*(e/2-2)),z+e-8,e+4,8,9,boisf,r,1); boite(*P(d*(e/2-2),0),z+e-8,8,e-12,9,boisf,r,1)      # cadre du couvercle : un plateau plein se confondait avec la caisse et sortait noir
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): boite(*P(a*(e/2-3),b*(e/2-3)),z,8,8,e,boisf,r,1)
halle()
def locomotive(x,y,rot):
    """locomotive noire du dépôt, vue de face dans la photo V003"""
    P=rep(x,y,rot); z=260; noir=mat('fonte',(40,42,46),.45,.4,brosse=.3)
    def cyx(a,h,r,l,m,c=20): q=P(a,0); o=cyl(0,0,0,r,l,m,cote=c); o.matrix_world=Matrix.Translation((q[0]*K,q[1]*K,(z+h)*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(pi/2,4,'Y'); return o
    boite(x,y,z+26,300,96,14,noir,rot); cyx(-140,86,42,190,noir); cyx(-146,86,46,8,fer); cyx(-150,86,30,6,bronze); cyx(-153,86,8,6,cuivre); cyx(-158,140,15,16,fer); cyx(-160,140,12,4,bronze)
    
    for a0,a1,e_,h0,m_ in((50,150,0,40,noir),(42,162,7,128,fer)):
        pr=[(-54-e_,h0),(54+e_,h0)]+[((54+e_)*math.cos(pi*k/12),134+(34+e_)*math.sin(pi*k/12)) for k in range(13)]; n_=len(pr); objet('cabine',[(*P(a_,b_),z+h_) for a_ in(a0,a1) for b_,h_ in pr],[tuple(range(n_)),tuple(range(2*n_-1,n_-1,-1))]+[(k,(k+1)%n_,n_+(k+1)%n_,n_+k) for k in range(n_)],m_)
    [boite(*P(152,q_*23),z+92,5,34,32,creme,rot,1) for q_ in(-1,1)]; [boite(*P(151,q_*40),z+58,4,2,54,fer,rot) for q_ in(-1,0,1)]; [cyx(156,h_,8,8,globe) for h_ in(66,)]; boite(*P(156,0),z+20,14,116,18,cuivre,rot,2); q=P(-110,0); tour(*q,z+124,[(13,0),(12,30),(20,46),(21,52),(17,54)],noir,18); q=P(-40,0); tour(*q,z+124,[(17,0),(17,12),(10,22),(2,25)],cuivre,18)
    for s in(-1,1):
        for a in(-110,-60,30,100): q=P(a,s*46); o=cyl(0,0,0,26,8,fer,cote=18); o.matrix_world=Matrix.Translation((q[0]*K,q[1]*K,(z+26)*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(pi/2,4,'X')
        boite(*P(-10,s*52),z+22,240,5,7,gris,rot,1); boite(*P(100,s*53),z+96,50,3,46,creme,rot,0)
    boite(*P(-162,0),z+20,12,110,18,cuivre,rot); [boite(*P(-178,s*16*k),z+6,26,6,20,fer,rot,1) for k in(1,2,3) for s in(-1,1)]
    for s in(-1,1): boite(x,y+s*28,z-1,520,7,7,fer,rot,1)
agrandi(lambda:locomotive(1690,2200,180),1690,2200,260,1.25)
def boutique(x,y,rot):
    """la Curiosity Shop (V010) : plancher, comptoir de planches, étagère rouge à tiroirs, coffre, caisse, poêle, fanion à étoile, enseigne"""
    P=rep(x,y,rot); bx=lambda a,b,h,l,d,k,m,r=0,bi=2: boite(*P(a,b),260+h,l,d,k,m,rot+r,bi); rg=peint('bois rouge',(88,68,58),'planches',(300,18),trait=.35,usure=.8,rayon=1.5,touche=40); cr=peint('mur creme',(128,110,92),touche=80); lait=peint('coffre',(88,104,116),usure=.7,rayon=2); or_=mat('laiton',(150,106,62),.5,.3,brosse=.3)
    bx(0,84,0,330,10,250,cr); bx(0,77,0,330,6,34,rg)
    bx(0,0,0,300,44,54,rg); bx(0,0,54,316,60,9,peint('planche comptoir',(112,94,80),'planches',(300,18),trait=.35,usure=.8,touche=60),0,2); [bx(-125+k*50,-23,8,42,3,40,boisf,0,1) for k in range(6)]
    for h in(120,176): bx(-30,64,h,230,32,7,rg)
    for a in(-145,-70,5,85): bx(a,64,120,7,32,60,rg)
    for k in range(5): bx(-32+k*24-40,47,126,21,3,16,rg,0,1); sphere(*P(-32+k*24-40,44),394,2,or_)
    for k in range(7): a=-132+k*32; tour(*P(a,62),260+183,[(7,0),(10,3),(10,20+k%3*6),(6,24+k%3*6),(6,28+k%3*6)],(vertf,cuivre,lait,brique)[k%4],14) if k!=3 else bx(a,62,183,30,22,24,vertf)
    bx(112,8,63,70,60,70,lait,0,5); bx(112,-23,70,56,4,56,lait,0,4); sphere(*P(112,-27),356,6,or_); [bx(112+a_,-26,h_,14,3,5,or_,0,1) for a_,h_ in((-20,84),(-20,112))]
    ca_=mat('caisse enregistreuse',(104,72,50),.5,.2,brosse=.3); bx(42,2,63,46,38,20,ca_,0,3); bx(42,10,83,42,22,24,ca_,0,6); bx(42,4,107,34,4,14,cr,0,1); [sphere(*P(42-16+k*8,-14-l_*4),260+80+l_*6,2.6,cr) for k in range(5) for l_ in(0,1)]
    tour(*P(-138,2),323,[(r_*.7,h_*.7) for r_,h_ in((15,0),(15,5),(5,9),(5,30),(11,34),(17,42),(18,56),(15,68),(10,72),(24,75),(22,86),(12,96),(3,98))],peint('buste',(84,60,66),touche=30),24)
    q=P(152,-60); tour(*q,260,[(17,0),(17,4),(13,8),(22,16),(24,34),(20,54),(24,56),(24,60),(6,64)],fer,18); tour(*q,324,[(6,0),(6,190)],fer,12)
    a,b=P(20,-46); no=mat('blanc fanion',(150,150,146),.7,0,.05,brosse=.15); Fp=lambda u,d:P(118+u*.21*1.1-d*.98,-52-u*.98*1.1-d*.21); objet('fanion',[(*Fp(s*u,d),z) for d in(0,5) for s,u,z in((-1,40,500),(1,40,500),(1,4,430),(-1,4,430))],[(0,1,2,3),(7,6,5,4),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],no)
    for d in(-6,1): objet('etoile',[(*Fp((15 if k%2==0 else 6.5)*math.sin(pi*k/5),-d),478+(15 if k%2==0 else 6.5)*math.cos(pi*k/5)) for k in range(10)],[tuple(range(10))],peint('etoile rouge',(170,52,38),usure=0))
    for t in np.linspace(0,1,6): [sphere(*Fp(s*(38-34*t),6),498-66*t,2.6,globe) for s in(-1,1)]
    bx(0,-80,238,330,24,34,peint('enseigne boutique',(84,42,36)),0,3); texte('THE',*P(0,-93),523,12,mat('or',(255,214,130),.5,0,.9,brosse=0),rot,ep=1,police=SERIF); texte('CURIOSITY SHOP',*P(0,-93),508,24,bpy.data.materials['or'],rot,ep=1,police=SERIF)
    lampe(*P(-10,-70),500,9,(1,.88,.78),24); lampe(*P(80,-110),440,4,(1,.86,.74),20)
boutique(1495,1885,180)
def wagon(x,y,rot):
    """petit wagon bleu et tonneaux couchés, sous l'arcade de V074"""
    P=rep(x,y,rot); bl=peint('tole bleue',(52,74,98),usure=.7,rayon=2,touche=40); boite(x,y,278,190,84,12,fer,rot,2); boite(x,y,290,170,74,66,bl,rot,4); boite(x,y,356,182,86,8,bl,rot,2); boite(x,y,364,176,60,12,bl,rot,5); [boite(*P(-60+k*40,-38),304,28,3,34,creme if k%2 else verre,rot,1) for k in range(4)]; [boite(*P(-80+k*40,-39),290,4,4,66,bronze,rot,1) for k in range(5)]
    for a in(-60,60):
        for s in(-1,1): q=P(a,s*38); o=cyl(0,0,0,17,7,fer,cote=16); o.matrix_world=Matrix.Translation((q[0]*K,q[1]*K,278*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(pi/2,4,'X')
wagon(-850,-1690,70)
# ================================================================== la bibliothèque (V067 à V071) : salle close au sud-ouest du parc
def sepia(f):
    """portrait flou en sépia, peint ici : 0, un homme à la main levée devant la poitrine ; 1, une figure drapée vue de dos"""
    h,w=420,300; im=np.full((h,w,3),(.17,.125,.085),np.float32); g=np.random.default_rng(f); e=lambda c,a,co,ang=0:cv2.ellipse(im,c,a,ang,0,360,co,-1); fl=lambda s:cv2.GaussianBlur(im,(0,0),s,dst=im)
    e((150,170),(130,170),(.27,.205,.14)); fl(40)
    if f==0:
        e((150,400),(150,200),(.055,.04,.03)); e((150,112),(62,64),(.06,.045,.032)); fl(6); e((152,128),(40,54),(.42,.32,.225)); e((152,82),(50,22),(.07,.05,.035)); e((102,130),(14,36),(.07,.05,.035)); e((202,130),(14,36),(.07,.05,.035)); e((170,130),(22,46),(.34,.255,.18)); [e((x,122),(9,4),(.13,.09,.06)) for x in(136,168)]; e((152,162),(13,4),(.2,.13,.09)); e((152,140),(5,14),(.47,.36,.25))
        cv2.fillConvexPoly(im,np.array([(118,182),(186,182),(168,206),(134,206)],np.int32),(.62,.52,.38)); e((158,222),(9,26),(.3,.23,.16)); fl(3); e((160,292),(38,26),(.5,.38,.26),24); [cv2.line(im,(142,280+k*8),(66+k*7,226+k*21),(.5,.385,.265),13) for k in range(4)]; cv2.line(im,(150,272),(112,206),(.5,.385,.265),12); [cv2.line(im,(140,286+k*8),(74+k*7,238+k*21),(.25,.18,.12),3) for k in range(3)]; fl(3)
    else:
        e((150,360),(112,230),(.34,.27,.19)); e((160,86),(34,46),(.3,.22,.15)); e((156,68),(38,34),(.07,.05,.035)); fl(5)
        for k in range(40): x=g.integers(50,250); y=int(g.integers(170,300)); cv2.line(im,(int(150+(x-150)*.8),y),(int(x),y+int(g.integers(60,130))),(.24,.18,.125) if k%2 else (.44,.355,.25),int(g.integers(5,13)))
        fl(6)
    im*=(1+.10*cv2.GaussianBlur(g.normal(0,1,(h,w)).astype(np.float32),(0,0),6)[...,None]*4); return 'sepia%d'%f,np.clip(im,0,1)
def tableau(ni,P):
    """image peinte tendue sur quatre points"""
    n,a=ni; m=bpy.data.materials.get(n)
    if not m:
        h,w=a.shape[:2]; im=bpy.data.images.new(n,w,h); px=np.ones((h,w,4),np.float32); px[...,:3]=a[::-1]; im.pixels.foreach_set(px.ravel()); im.pack(); m=bpy.data.materials.new(n); m.use_nodes=True; N=_N(m); t=N.n('ShaderNodeTexImage'); t.image=im; b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.6; N.ln(t.outputs[0],b.inputs['Base Color'])
    o=objet(n,P,[(0,1,2,3)],m); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]
def bibliotheque():
    ps=peint('pierre brun rose',(142,114,102),'pierre',(96,46),trait=.36,ecart=.06,rayon=3); mo=peint('moulure brun rose',(156,128,114)); bo_=peint('bois de rayonnage',(66,44,34),usure=.6,rayon=2,touche=60); bu=peint('bois de bureau',(126,96,76),usure=.7,rayon=1.6,touche=40); do=peint('cadre dore',(188,128,52),rug=.6,usure=.8,rayon=1.5,touche=30,coulures=.15); toile=mat('toile sombre',(58,46,38),.8,brosse=.5); chair=mat('figure sepia',(100,82,64),.8,brosse=.4); habit=mat('habit',(36,28,26),.8,brosse=.4); cire=mat('cire',(220,196,150),.6,0,.15,brosse=.1); flam=mat('flamme',(255,190,100),.4,0,6,brosse=0,sale=0); vlampe=mat('abat-jour vert',(40,108,70),.35,0,.12,brosse=.2)
    dos=[mat('livre%d'%i,c,.8,brosse=.25,sale=.3) for i,c in enumerate(((104,32,32),(84,28,32),(116,46,38),(36,62,50),(44,74,58),(78,58,42),(56,46,60),(116,96,66)))]; livre=lambda:R.choices(dos,(4,4,2,4,3,3,3,1))[0]
    X0,X1,X2,Y0,Y1,Y2,Y3=-1700,-1064,-1120,-1070,-1352,-1986,-1536; H=380
    def etagere(Bm,s0,s1,h=356,d0=30,prof=36):
        """rayonnage du sol au plafond, livres rouges et verts serrés"""
        Bm(bo_,(s0,0,d0),(s1,h,d0+4)); d1=d0+prof; n=max(1,round((s1-s0)/110)); w=(s1-s0)/n
        for i in range(n+1): s=min(max(s0+i*w,s0+4),s1-4); Bm(bo_,(s-5,0,d0),(s+5,h,d1+3)); Bm(bo_,(s-8,0,d0),(s+8,18,d1+7)); Bm(bo_,(s-8,h-16,d0),(s+8,h,d1+7))
        Bm(bo_,(s0-5,h,d0),(s1+5,h+10,d1+10)); Bm(bo_,(s0,0,d0),(s1,12,d1))
        for i in range(n):
            a,b=s0+i*w+6,s0+(i+1)*w-6
            for y in range(12,int(h)-34,43):
                Bm(bo_,(a-2,y,d0),(b+2,y+4,d1)); x=a+1
                while x<b-6:
                    e=R.uniform(6,12); q=R.uniform(26,36)
                    if R.random()<.06: x+=R.uniform(8,20); continue
                    if x+e>b: break
                    Bm(livre(),(x,y+4,d0+4+R.uniform(0,3)),(x+e-.6,y+4+q,d1-R.uniform(2,9))); x+=e
    def portrait(Bm,P,c,y,w=104,h=148,f=0):
        for e,d,m in((13,38,do),(8,42,do)): [Bm(m,p,q) for p,q in(((c-w/2-e,y-e,30),(c+w/2+e,y,d)),((c-w/2-e,y+h,30),(c+w/2+e,y+h+e,d)),((c-w/2-e,y,30),(c-w/2,y+h,d)),((c+w/2,y,30),(c+w/2+e,y+h,d)))]
        tableau(sepia(f),[P(*q,33.5) for q in((c-w/2,y),(c+w/2,y),(c+w/2,y+h),(c-w/2,y+h))])
    def bureau(x,y,rot,lampe_=1):
        """bureau à cylindre : caissons à tiroirs, plateau, rideau bombé, casiers"""
        P=rep(x,y,rot); [boite(*P(s*46,0),260,34,54,46,bu,rot,2) for s in(-1,1)]; boite(*P(0,20),260,70,6,44,bu,rot,0); boite(x,y,306,132,64,6,bu,rot,2)
        for s in(-1,1):
            for k in range(3): boite(*P(s*46,-28),266+k*13.5,28,3,11,bu,rot,1); boite(*P(s*46,-30),271+k*13.5,8,2,2,do,rot,0)
            V=[(*P(s*62+q_,b),312+h) for q_ in(-3,3) for b,h in((-26,0),(30,0),(30,44),(14,44),(-6,34),(-20,16))]; objet('joue',V,[tuple(range(6)),tuple(range(11,5,-1))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],bu)
        boite(*P(0,26),312,122,8,44,bu,rot,1); boite(*P(0,16),352,126,34,5,bu,rot,2); [boite(*P(-50+k*20,15),334,2,20,20,bo_,rot,0) for k in range(6)]; boite(*P(0,15),333,118,20,2,bu,rot,0); [boite(*P(R.uniform(-50,50),R.uniform(-14,4)),312,R.uniform(16,26),R.uniform(12,18),R.uniform(3,7),livre(),rot+R.uniform(-30,30),1) for _ in range(3)]
        if lampe_: q=P(38,14); tour(*q,357,[(8,0),(8,3),(2,5),(2,24)],do,12); o=boite(*P(38,8),379,40,16,9,vlampe,rot,4); lampe(*P(38,-6),374,5,(1,.82,.5),6)
    def chaise(x,y,rot):
        P=rep(x,y,rot); tour(x,y,290,[(20,0),(22,3),(20,6)],bu,16); tour(x,y,260,[(20,0),(16,4),(4,8),(4,30)],bu,10); [tube([(*P(20*math.cos(t),20*math.sin(t)),294),(*P(23*math.cos(t),23*math.sin(t)),322)],1.8,bu) for t in np.linspace(.2,2.94,7)]; tube([(*P(24*math.cos(t),24*math.sin(t)),324) for t in np.linspace(-.1,3.24,9)],3.4,bu)
    def pile(x,y,z,n,e=1):
        a=b=0
        for _ in range(n): h=R.uniform(5,10)*e; boite(x+a,y+b,z,R.uniform(28,42)*e,R.uniform(22,30)*e,h-.5,livre(),R.uniform(-28,28),1); z+=h; a+=R.uniform(-2.4,2.4); b+=R.uniform(-2.4,2.4)
    def bougies(x,y,z=260):
        for a,b,h in((-9,3,16),(4,-5,26),(12,7,12)): tour(x+a,y+b,z,[(4.4,0),(4.6,3),(4,h),(1,h+2)],cire,10); tour(x+a,y+b,z+h+2,[(.5,0),(1.8,4),(.2,10)],flam,6)
        lampe(x,y,z+44,5,(1,.6,.28),5)
    def pilastre(Bm,s):
        for w,h0,h1,d in((44,0,24,60),(39,24,36,55),(35,36,46,51),(27,46,300,44),(33,300,310,50),(38,310,326,56),(44,326,342,62)): Bm(mo if h0 in(24,300,310) else ps,(s-w,h0,0),(s+w,h1,d))
        for q in(-1,0,1): Bm(ps,(s+q*15-4.5,46,0),(s+q*15+4.5,300,48))
    murs=(((X0,Y0),(X1,Y0)),((X1,Y0),(X1,Y1)),((X1,Y1),(-784,Y1)),((-784,Y3),(X2,Y3)),((X2,Y3),(X2,-1760)),((X2,-1760),(-784,-1760)),((-784,Y2),(X0,Y2)))
    for a,b in murs:
        l,Bm,P,_=cadre_mur(a,b,260); Bm(ps,(0,-12,0),(l,H,30)); Bm(mo,(0,H-46,0),(l,H-34,40)); Bm(mo,(0,H-34,0),(l,H,50)); Bm(mo,(0,0,0),(l,16,36))
    # mur nord, de gauche à droite : pilastre, rayonnage, deux grands portraits, bureaux, rayonnage en épi chargé de piles
    l,Bm,P,_=cadre_mur(*murs[0],260); pilastre(Bm,92); etagere(Bm,140,262); Bm(bo_,(270,0,30),(560,100,35)); Bm(bo_,(270,100,30),(560,106,40)); portrait(Bm,P,336,142); portrait(Bm,P,456,142,f=1); etagere(Bm,566,636); bureau(-1366,-1140,0); bureau(-1232,-1140,0,0); chaise(-1330,-1206,150); chaise(-1216,-1210,200)
    _,Be,_,_=cadre_mur((-1160,-1100),(-1160,-1236),260); etagere(Be,0,130,300,0); _,Be,_,_=cadre_mur((-1160,-1236),(-1160,-1100),260); etagere(Be,6,136,300,0)
    for x,y,z,n in((-1214,-1254,260,26),(-1254,-1262,260,13),(-1196,-1296,260,17),(-1284,-1150,312,9),(-1402,-1146,357,7),(-1160,-1272,260,22),(-1560,-1700,260,11),(-1500,-1900,260,18),(-1180,-1880,260,20),(-1220,-1900,260,9)): pile(x,y,z,n)
    # autres murs : rayonnages et portraits en alternance
    l,Bm,P,_=cadre_mur(*murs[1],260); etagere(Bm,10,l-10)
    l,Bm,P,_=cadre_mur(*murs[4],260); etagere(Bm,14,l-14)
    l,Bm,P,_=cadre_mur(*murs[6],260); n0=l-636
    for k,s in enumerate((n0+10,n0+160,n0+310,n0+460)): (etagere(Bm,s,s+140) if k%2==0 else (portrait(Bm,P,s+70,142,f=k==3),Bm(bo_,(s,0,30),(s+140,100,35)),Bm(bo_,(s,100,30),(s+140,106,40))))
    pilastre(Bm,l-40); bureau(-1530,-1905,180); bureau(-1236,-1905,180)
    # côté ouest : deux grandes arches de pierre qui donnent sur la rue
    portique((-1760,Y0),(-1760,-1528),300,770,60,ps,mo); portique((-1760,-1528),(-1760,Y2),300,770,60,ps,mo); [bougies(*q) for q in((-1660,-1130),(-1664,-1510),(-1140,-1530),(-1420,-1960),(-1080,-1330))]
    pl=percee(boisf); contour=[(-1764,-1066),(-1060,-1066),(-1060,-1348),(-782,-1348),(-782,-1540),(-1116,-1540),(-1116,-1756),(-782,-1756),(-782,-1990),(-1764,-1990)]; prisme(contour,[],260+H,300+H,pl,percee(toit)); [boite(-1410,y,234+H,700,22,26,pl,0,2) for y in range(-1960,-1080,110)]
    for x,y,z,p in((-1400,-1270,560,64),(-1500,-1640,560,60),(-1240,-1660,540,40),(-1420,-1880,540,46),(-900,-1450,540,34),(-900,-1870,540,28),(-1640,-1300,470,24)): lampe(x,y,z,p*.78,(1,.80,.64),46)
    B(ps,(-1962,-1360,250),(-1946,-1066,650)); prisme([(-1962,-1360),(-1762,-1360),(-1762,-1066),(-1962,-1066)],[],260+H,300+H,pl,percee(toit)); lampe(-1850,-1200,520,16,(1,.84,.70),40)
bibliotheque(); distributeur(-1512,-1126,0)
# ---- charrette à bras, kiosque à journaux, tonneaux, bancs
def roue(x,y,z,r,rot,m=None):
    m=m or boisf; P=rep(x,y,rot); tube([(*P(r*math.cos(t),0),z+r*math.sin(t)) for t in[pi*k/12 for k in range(25)]],r*.09,m); [tube([(*P(0,0),z),(*P(r*math.cos(t),0),z+r*math.sin(t))],r*.05,m) for t in[pi*k/5 for k in range(10)]]; sphere(x,y,z,r*.16,fer)
def charrette(x,y,z,rot,e=1):
    """charrette à bras posée sur ses brancards : long plateau de planches sans ridelles, deux grandes roues (V006, V009)"""
    P=rep(x,y,rot); q=lambda a,b,h:(*P(a*e,b*e),z+h*e); f=lambda a:45+a*.29; pl=lambda a0,a1,b0,b1,h0,h1,m:objet('ch',[q(a,b,f(a)+h) for h in(h0,h1) for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m); bv=peint('bois vieux',(104,86,72),usure=.8,rayon=2,touche=40,coulures=0)
    for k in range(6): pl(-88,96,-33+k*11,-22.8+k*11,0,4,bv)
    for s in(-1,1): pl(-150,100,s*30-3,s*30+3,-8,0,boisf); pl(-88,96,s*34-2,s*34+2,-3,9,bv)
    for a in(-80,0,86): pl(a-4,a+4,-33,33,-5,0,boisf)
    pl(94,98,-35,35,-5,13,bv)
    for s in(-1,1): X,Y,Z_=q(8,s*43,38); roue(X,Y,Z_,38*e,rot)
    tube([q(8,-45,38),q(8,45,38)],3*e,fer); pl(-148,-142,-32,32,-6,-1,boisf)
charrette(985,1390,260,25,1.5); charrette(-430,-1640,260,22,1.3)
def journaux(x,y,rot):
    P=rep(x,y,rot); z=260; vertk,vertf=mat('kiosque a journaux',(88,150,130),.75,brosse=.3),mat('kiosque a journaux fonce',(60,112,98),.75,brosse=.3); boite(x,y,z,96,84,10,vertf,rot); boite(x,y,z+10,88,76,66,vertk,rot,3); boite(x,y,z+76,100,92,8,vertf,rot); boite(*P(0,20),z+84,88,34,72,vertk,rot,2); [boite(*P(s*40,-32),z+84,8,8,72,vertk,rot,1) for s in(-1,1)]; boite(x,y,z+156,106,98,10,vertf,rot,3); boite(x,y,z+166,92,84,8,vertk,rot,3)
    V=[(*P(40*math.cos(pi*k/12),-44+d),z+174+26*math.sin(pi*k/12)) for d in(0,8) for k in range(13)]; objet('fronton',V,[tuple(range(13)),tuple(range(25,12,-1))]+[(k,k+1,14+k,13+k) for k in range(12)],vertf); texte('NEWS',*P(0,-46),z+182,17,ecrit,rot,ep=1)
    boite(*P(0,-39),z+16,56,3,54,mat('affiche noire',(30,30,28),.8),rot,0); texte('CURSED',*P(0,-41),z+58,12,ecrit,rot,ep=.5); [sphere(*P(s*13,-41),z+38,6,ecrit,1.1) for s in(-1,1)]; [boite(*P(-30+k*20,-14),z+84,15,20,R.uniform(4,12),affiche,rot+R.uniform(-6,6),1) for k in range(4)]; boite(*P(0,0),z+100,60,3,40,affiche,rot,0); lampe(*P(0,-14),z+146,9,(1,.8,.5),8)
journaux(589,1378,0)
def tonneau(x,y,z=None,e=1,couche=None):
    o=tour(x if couche is None else 0,y if couche is None else 0,sol(x,y) if couche is None and z is None else (z or 0) if couche is None else -31*e,[(19*e,0),(23*e,14*e),(25*e,31*e),(23*e,48*e),(19*e,62*e)],boisf,18)
    if couche is not None: o.matrix_world=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(math.radians(couche),4,'Z')@Matrix.Rotation(pi/2,4,'Y')
    else: [tour(x,y,(sol(x,y) if z is None else z)+h*e,[(r*e,0),(r*e,4*e)],fer,18) for h,r in((10,22.6),(28,25.6),(48,23.2))]
for q in((668,1352),(708,1376),(690,1400),(1310,1130),(1300,1180),(-560,1840),(-610,1852),(250,-1520),(300,-1500),(-770,-1420),(1290,-700)): tonneau(*q)
boite(-642,-1762,262,70,216,14,boisb,0,2); [[tonneau(-644,-1846+d*42,298+h*36,.82,0) for d in(np.arange(5-h)+h/2)] for h in range(3)]      # la pyramide de tonneaux de V074
def banc(x,y,r,z=None):
    z=sol(x,y) if z is None else z; P=rep(x,y,r)
    for d in(-15,-5,5): boite(*P(0,d),z+24,124,8,4,boisb,r,1)
    for h in(36,48,60): boite(*P(0,15),z+h,124,4,9,boisb,r,1)
    for s in(-1,1): boite(*P(s*50,0),z,6,38,24,fer,r,2); boite(*P(s*50,17),z,6,6,68,fer,r,1); boite(*P(s*50,-4),z+40,6,36,4,fer,r,1)
for q in((262,1300,90),(262,1140,90),(-112,1590,0),(1240,1480,90),(1240,1220,90),(-560,1180,-90),(1500,-1560,-90),(690,2240,-90)): banc(*q)
# petite porte de service verte (V003, V019), au fond de la rue
boite(930,2470,250,300,60,190,blocs,8,5); boite(930,2470,440,316,76,14,pierre2,8,5); pat=peint('plaque patinee',(118,176,138),usure=.4,touche=40,coulures=.5); boite(922,2430,254,112,14,150,pat,8,3); boite(920,2424,260,84,8,134,pat,8,2); [boite(919,2421,292+k_*13,60-(k_%3)*9,3,3,socle,8,0) for k_ in range(7)]; boite(922,2430,404,130,22,12,pat,8,3); objet('fr',[(862,2420,416),(980,2436,416),(921,2428,446),(862,2434,416),(980,2450,416),(921,2442,446)],[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2)],pat); lampe(900,2360,420,20,(.7,1,.8),20)
# ================================================================== gardiens : colosses de fonte à chapeau-passoire
def gardien(x,y,z,rot,m,lettre=(150,176,206)):
    """colosse de fonte (V003, V005, V006, V009), hauteur 300 : longues jambes à gros anneaux, boules de hanche, taille fine, torse en boule, épaules rondes, bras à manchettes, passoire penchée, lance tenue à bout de bras"""
    o=[]; bo=lambda p,r,mm=m,sz=1: o.append(sphere(*p,r,mm,sz,0,3)); to=lambda x_,y_,z_,q,mm=m,c=26: o.append(tour(x_,y_,z_,q,mm,c))
    def cone(p,q,prof):          # membre tourné le long d'un axe : prof = [(rayon, part de la longueur)]
        p,q=Vector(p),Vector(q); d=q-p; t=tour(0,0,0,[(r,d.length*f) for r,f in prof],m,24); t.matrix_world=Matrix.Translation(p*K)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); o.append(t)
    to(0,0,164,[(30,0),(44,5),(53,18),(57,36),(58,52),(56,68),(50,82),(38,92),(20,96)],c=36); to(0,0,212,[(56,0),(60,1.5),(60,4),(56,6)],c=36); to(0,0,152,[(8,0),(15,3),(15,8),(12,12),(12,16),(18,20),(33,24),(41,27),(41.5,30),(33,34)]); to(0,0,252,[(22,0),(26,3),(26,8),(14,12)]); to(0,0,128,[(18,0),(27,3),(31,8),(31,16),(22,20),(22,26),(32,30),(33,36),(24,40)])
    for t in np.linspace(0,2*pi,13)[:-1]: bo((57.6*math.cos(t),57.6*math.sin(t),229),1.9)
    for t in(.55,-.55,3.14): o.append(tube([(math.cos(t)*57+7*math.cos(k*pi/6)*-math.sin(t)+3*math.cos(t),math.sin(t)*57+7*math.cos(k*pi/6)*math.cos(t)+3*math.sin(t),222+8*math.sin(k*pi/6)) for k in range(13)],1.7,m))
    le=mat('gravure '+m.name,lettre,.8,sale=0,brosse=.3)
    for t0 in(0,pi):          # inscriptions en couronne sur le ventre et le dos
        for h,mot in((14,'G M'),(5,'XGENEI'),(-5,'COLOSSUS TVA'),(-14,'APXEI MAGNA'),(-22,'TUTELAE')):
            r_=58.6*math.sqrt(max(.1,1-(h/74)**2))
            for i,c in enumerate(mot):
                if c==' ': continue
                t=t0+(i-(len(mot)-1)/2)*5.6/r_; w=texte(c,r_*math.cos(t),r_*math.sin(t),214+h,7,le,math.degrees(t)+90,ep=.4,police=SERIF); w.rotation_euler.rotate_axis('X',-math.asin(max(-.6,min(.6,h/74)))); o.append(w)
    for s in(-1,1):          # jambes : boule de hanche, cuisse à gros anneau, genou, mollet à manchette, pied à orteils
        h,g,c=(-2,s*21,146),(9,s*38,84),(0,s*43,18); bo(h,21.5); cone(h,g,[(18,.06),(25,.12),(28,.20),(28,.34),(24,.38),(23,.66),(20,.72),(20,.86),(17,.90),(12,.98)]); bo(g,16); cone(g,c,[(13,.06),(21,.12),(22.5,.18),(22.5,.60),(20,.64),(20,.72),(23,.76),(23,.90),(17,.96),(12,1)]); bo((4,s*43,14),11,sz=.8)
        a=math.radians(s*12); D=lambda u,v:(4+u*math.cos(a)-v*math.sin(a),s*43+u*math.sin(a)+v*math.cos(a)); q=sphere(0,0,0,11.5,m,.55,0,3); bpy.context.view_layer.update(); q.matrix_world=Matrix.Translation((D(9,0)[0]*K,D(9,0)[1]*K,7*K))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((1.5,1,1,1))@q.matrix_world; o.append(q)
        for k in range(4): bo((*D(26-abs(k-1.2)*2,(k-1.5)*6.4),5),5,sz=.85)
        e_=(0,s*66,232); bo(e_,24); cone((0,s*52,234),(0,s*70,231),[(24,.1),(26,.3),(26,.6),(23,.8)])
    def bras(e_,c,p):
        cone(e_,c,[(14,.24),(20,.30),(20.5,.46),(16,.50),(16,.78),(19,.84),(19,.95),(12,1)]); bo(c,14); cone(c,p,[(12,.10),(17,.18),(17.5,.62),(21,.70),(21,.93),(13,1)])
    def main(p,d,u):             # paume, quatre doigts repliés, pouce
        p,d,u=Vector(p),Vector(d).normalized(),Vector(u).normalized(); n_=d.cross(u); bo(tuple(p+d*5),9.5)
        for k in range(4): q=p+u*(k-1.5)*5+d*11; o.append(tube([tuple(q),tuple(q+d*7+n_*2),tuple(q+d*8+n_*9),tuple(q+d*2+n_*11)],2.9,m))
        o.append(tube([tuple(p+u*9+d*3),tuple(p+u*12+d*9+n_*4),tuple(p+u*8+d*13+n_*8)],3.1,m))
    bras((0,-70,226),(-6,-88,180),(6,-92,132)); main((6,-92,130),(.1,-.03,-1),(1,0,0)); bras((0,70,226),(-2,88,184),(34,88,164)); main((36,85,163),(1,.25,-.25),(0,0,1))
    ca=mat('passoire',(38,44,60),.6,.2,brosse=.25); cha=[tour(0,0,0,[(20,0),(27,2),(35,10),(43,20),(51,30),(57,36),(58,40),(53,42),(44,40),(24,45),(10,49),(1,50)],ca,36)]+[tour(50*math.cos(t),50*math.sin(t),39,[(4,0),(4,9),(1,15)],ca,8) for t in(.8,2.4,4,5.5)]
    tr=mat('trous',(196,206,212),.6,sale=0); cha+=[sphere(R_*math.cos(2*pi*k/18+j_*.17),R_*math.sin(2*pi*k/18+j_*.17),h,2.1,tr) for j_,(R_,h) in enumerate(((37.4,12),(44.0,20.5),(50.6,28.8))) for k in range(18)]
    bpy.context.view_layer.update(); Mc=Matrix.Translation((4*K,0,258*K))@Matrix.Rotation(math.radians(12),4,'Y')@Matrix.Rotation(math.radians(-8),4,'X')
    for q in cha: q.matrix_world=Mc@q.matrix_world
    o+=cha; X_,Y_=50,90; to(X_,Y_,0,[(8,0),(10,6),(9,12),(5,16),(4,62),(6,66),(6,72),(4,76),(4,126),(7,130),(7,136),(4.5,140),(4.5,186),(7,190),(7,200),(4.5,204),(4.5,244),(9,250),(9,256),(6,262),(12,272)],ca,12)
    for k in range(6): t=2*pi*k/6; o.append(tube([(X_+a_*math.cos(t+d_),Y_+a_*math.sin(t+d_),h) for a_,d_,h in((11,0,270),(18,.2,290),(17,.35,312),(19,.45,330),(21,.45,352))],2.2,ca)); o.append(tube([(X_+a_*math.cos(t+d_),Y_+a_*math.sin(t+d_),h) for a_,d_,h in((18,.2,290),(17,-.5,312))],1.7,ca))
    for h,a_ in((290,18.5),(312,17.5),(329,20)): to(X_,Y_,h-2,[(a_,0),(a_+1.5,2),(a_,4)],ca,16)
    M=Matrix.Translation((x*K,y*K,z*K))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Scale(.90,4); bpy.context.view_layer.update()
    for q in o: q.matrix_world=M@q.matrix_world
feu_g=mat('feu',(255,170,80),.4,0,3,brosse=0); fonte=peint('fonte bleue',(56,84,114),rug=.6,met=.1,usure=.5,rayon=2.5,touche=40,coulures=0,pied=0,brosse=.04)
spot(640,1560,1020,880,1880,262,420,(.80,1,.92),34,7); gardien(870,1859,260,-90,fonte); gardien(-300,-1800,260,100,peint('fonte brune',(100,72,64),rug=.6,met=.1,usure=.5,rayon=2.5,touche=40,coulures=0,pied=0,brosse=.04),(120,96,90))
# ================================================================== sud : muret à boules, tombes, tombeau, église gothique
mons,monc=peint('monument',(56,72,68),coulures=.4),peint('monument moulure',(74,92,86),coulures=.3)
prisme([(-384,-1196),(-160,-1196),(-160,-1156),(-384,-1156)],[],180,430,mons,monc); pan((-384,-1196),(-160,-1196),260,424,mons,assise=False); pan((-160,-1156),(-384,-1156),200,424,mons,assise=False)
for x in(-392,-152): boite(x,-1176,180,84,84,270,monc,0,4); boite(x,-1176,450,104,104,16,monc,0,5); boite(x,-1176,250,100,100,30,monc,0,5); tour(x,-1176,466,[(34,0),(38,10),(28,24),(18,30),(24,42),(26,54),(18,68),(4,76)],monc,20)
def tombe(x,y,rot,h=62,l=44,g=0):
    P=rep(x,y,rot); z=sol(x,y)-6; n=10; pr=[(-l/2,0),(l/2,0),(l/2,h*.7)]+[(l/2*math.cos(pi*k/n),h*.7+h*.32*math.sin(pi*k/n)) for k in range(1,n)]+[(-l/2,h*.7)]; k=len(pr); V=[(*P(a,d+b*g),z+b) for d in(-7,7) for a,b in pr]; objet('tombe',V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],roche if R.random()<.5 else pierre2); boite(x,y,z,l+14,26,12,pierre2,rot,3)
for x,y,r in((-215,-1262,62),(-240,-1250,70),(-440,-1390,-12),(-70,-1830,20),(-20,-1810,8),(30,-1830,-14),(80,-1800,5),(-470,-1500,-7),(560,-1450,40),(610,-1400,38),(1180,-1300,6),(1260,-1360,-8),(1340,-1240,10),(1440,-1330,-4),(1500,-1200,12)): tombe(x,y,r+180*(R.random()<.5),R.uniform(62,112),R.uniform(34,54),R.uniform(-.30,.30))
def tombeau(x,y,rot):
    P=rep(x,y,rot); boite(x,y,250,270,150,24,pierre2,rot,5); boite(x,y,272,236,120,14,pierre2,rot,5); N_=((112,48,284),(100,42,300),(78,36,326),(62,30,350),(56,28,372)); V=[(*P(a*u,b*v),h) for a,b,h in N_ for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; objet('tombeau',V,[(16,17,18,19)]+[(k*4+i,k*4+(i+1)%4,k*4+4+(i+1)%4,k*4+4+i) for k in range(4) for i in range(4)],pierre2); [boite(*P(-13+k*13,(-9,8,-3)[k%3]),388-k*3,26-k*3,30-k*4,14+k*5,pierre2,rot+k*17,3,8) for k in range(3)]
lampe(-420,-2060,430,120,(.42,.66,1),60)
def nappe(x,y,z,rx,rz,c,f,rot=0):
    """nappe de brume éclairée entre les troncs (V061, V074) : lueur bleue qui se perd sur les bords, sans ombre"""
    m=bpy.data.materials.new('nappe'); m.use_nodes=True; N=_N(m); so=next(q for q in N.t.nodes if q.type=='OUTPUT_MATERIAL'); e,t,mx=N.n('ShaderNodeEmission'),N.n('ShaderNodeBsdfTransparent'),N.n('ShaderNodeMixShader'); e.inputs[0].default_value=lin(c)+[1]
    g=N.n('ShaderNodeTexCoord'); v=N.n('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(2,2,2); v.inputs[2].default_value=(-1,-1,-1); N.ln(g.outputs['Generated'],v.inputs[0]); s=N.n('ShaderNodeSeparateXYZ'); N.ln(v.outputs[0],s.inputs[0]); d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',s.outputs[0],s.outputs[0]),N.math('MULTIPLY',s.outputs[2],s.outputs[2])))
    N.ln(plage(N,d,.15,1,f,0,True),mx.inputs[0]); N.ln(t.outputs[0],mx.inputs[1]); N.ln(e.outputs[0],mx.inputs[2]); N.ln(mx.outputs[0],so.inputs[0]); P=rep(x,y,rot); o=objet('nappe',[(*P(a,b),z+h) for a,b,h in((-rx,0,-rz),(rx,0,-rz),(rx,1,rz),(-rx,1,rz))],[(0,1,2,3)],m); o.visible_shadow=False; o.visible_diffuse=False; HAUTS.append(o)
nappe(-430,-2230,470,330,380,(82,126,162),.75,-20); lampe(-190,-1480,640,95,(.24,.46,1),130)      # la cour baigne dans un bleu de nuit (V074, V076)
tombeau(-250,-1540,62); tombeau(1330,-1160,0); lampe(70,-1740,440,46,(1,.70,.46),30)      # porche de l'église (V074)
vitrail=verre_allume('vitrail',(214,140,76),.28)
def ogive(a,b,z,c,l,h,porte=True,m=None):
    """arc brisé profond, voussures concentriques, porte de bois ferrée ou intérieur chaud"""
    _,Bm,P,_=cadre_mur(a,b,z); m=m or pierre2; r=l/2; hd=h-r*1.55; n=9; cote=[(r-2*r*(1-math.cos(t)),2*r*math.sin(t)) for t in[math.acos(.5)*k/n for k in range(n+1)]]; A=[(c+x,hd+y*.9) for x,y in cote]+[(c-x,hd+y*.9) for x,y in cote[::-1][1:]]
    L.poly(boisf if porte else vitrail,[P(*p,1.5) for p in A]+[P(c-r,0,1.5),P(c+r,0,1.5)],[tuple(range(len(A)+2))]); A=[(c+r,0)]+A+[(c-r,0)]
    for q0,q1,d in((1,1.09,10),(1.09,1.2,22),(1.2,1.34,34),(1.34,1.4,20)):
        f=lambda p,q:(c+(p[0]-c)*q,hd*.6+(p[1]-hd*.6)*(1+(q-1)*.55) if p[1]>0 else 0)
        for p0,p1 in zip(A,A[1:]): L.poly(m,[P(*f(p0,q0),d),P(*f(p1,q0),d),P(*f(p1,q1),d),P(*f(p0,q1),d),P(*f(p0,q0),0),P(*f(p1,q0),0),P(*f(p1,q1),0),P(*f(p0,q1),0)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
    if porte:
        Bm(noirm,(c-1.5,0,2),(c+1.5,h*.92,3)); [Bm(boisb,(c-r+k*l/8-1,0,2),(c-r+k*l/8+1,hd+r*.4,3)) for k in range(1,8)]; [Bm(fer,(c+s*r*.5-r*.42,q,2),(c+s*r*.5+r*.42,q+6,5)) for s in(-1,1) for q in(h*.18,h*.5)]
    else: [Bm(pierre2,(c-r+k*l/4-3,0,1),(c-r+k*l/4+3,hd+r*(.9 if k!=2 else 1.5),8)) for k in(1,2,3)]; [Bm(pierre2,(c-r,q,1),(c+r,q+6,7)) for q in(hd*.5,hd)]
NEF=[(496,-1550),(892,-1550),(892,-1920),(980,-1950),(1008,-2556),(360,-2556),(360,-1950),(496,-1930)]
def lambris(a,b):
    """mur intérieur de l'église (V079 à V081) : pierre rousse, hauts lambris noirs en arcades, baies à remplage et rideaux pâles derrière une grille, piliers engagés à base moulurée"""
    l,Bm,P,_=cadre_mur(a,b,260); nb=peint('lambris noir',(34,30,30),usure=.5,rayon=2,touche=50); clair=mat('rideau',(206,186,150),.9,0,.22,brosse=.5); Bm(rousse,(0,-10,0),(l,810,6)); Bm(nb,(0,0,6),(l,196,13)); n=max(1,round(l/46)); p=l/n
    for i in range(n+1): s=min(max(i*p,4),l-4); Bm(nb,(s-4,0,13),(s+4,190,21)); Bm(nb,(s-6,0,13),(s+6,22,24))
    for i in range(n):
        c=(i+.5)*p; r=p/2-4
        for q in(-1,1):
            for k in range(5): t0,t1=k/5,(k+1)/5; g=lambda t:(c+q*r*(1-t**1.6),136+34*math.sin(t*pi/2)); L.poly(nb,[P(*g(t0),20),P(*g(t1),20),P(g(t1)[0],186,20),P(g(t0)[0],186,20),P(*g(t0),13),P(*g(t1),13)],[(0,1,2,3),(0,1,5,4)])
    Bm(nb,(0,184,6),(l,198,27)); Bm(nb,(0,198,6),(l,206,20)); Bm(rousse,(0,238,0),(l,256,16)); Bm(rousse,(0,560,0),(l,584,22))
    m=max(1,round(l/230)); pp=l/m
    for i in range(m):          # la baie : rideau pâle, meneaux, tête en ogive, grille noire
        c=(i+.5)*pp; w=pp*.60; Bm(noirm,(c-w/2,262,6),(c+w/2,512,8)); [Bm(clair,(c-w/2+k*w/6+3,266,8),(c-w/2+(k+1)*w/6-3,430+(60 if k in(2,3) else 30 if k in(1,4) else 0),9)) for k in range(6)]; [Bm(rousse,(c-w/2+k*w/3-5,256,6),(c-w/2+k*w/3+5,520,24)) for k in range(4)]; Bm(rousse,(c-w/2,508,6),(c+w/2,530,24)); [Bm(nb,(c-w/2+k*w/12-1.5,258,18),(c-w/2+k*w/12+1.5,352,21)) for k in range(13)]; [Bm(nb,(c-w/2,h,18),(c+w/2,h+6,22)) for h in(262,304,346)]
        for k in range(3):
            q=c-w/2+(k+.5)*w/3; r=w/6-5
            for s in(-1,1): L.poly(rousse,[P(q+s*r,470,22),P(q+s*r*.6,492,22),P(q,508,22),P(q+s*r,508,22)],[(0,1,2,3)])
    for i in range(m+1):
        s=min(max(i*pp,30),l-30)
        for w,h0,h1,d in((38,0,26,52),(34,26,40,47),(29,40,54,42),(24,54,520,36),(30,520,534,42),(34,534,556,47)): Bm(rousse,(s-w,h0,0),(s+w,h1,d))
        for q in(-1,1): Bm(rousse,(s+q*24-7,54,0),(s+q*24+7,520,24))
def pilier(x,y,z=255,h=560):
    for w,h0,h1 in((92,0,26),(80,26,40)): boite(x,y,z+h0,w,w,h1-h0,rousse,0,4)
    tour(x,y,z+40,[(38,0),(38,10),(33,18),(33,34),(36,40),(33,47),(26,54),(25,120),(24.5,h-150),(30,h-144),(30,h-132),(26,h-126),(28,h-110),(40,h-70),(44,h-64),(44,h-40)],rousse,10,False)      # fût à dix pans, bagues (V079, V081)
def eglise():
    for e in(J['bats'][0][0],J['murs'][0][0]):
        prisme(e,[],200,1080,gothique,percee(toit)); q=e if aire(e)>0 else e[::-1]
        for a,b in zip(q,q[1:]+q[:1]):
            l=math.dist(a,b)
            if l<110: continue
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            if dedans(mx+(b[1]-a[1])/l*60,my-(b[0]-a[0])/l*60,NEF): lambris(a,b); continue
            pan(a,b,260,1080,gothique,moul,pil=l/max(1,round(l/210))); n=max(1,round(l/210))
            if l>200: [(ogive(a,b,260,(i+.5)*l/n,*((236,262) if a[0]==b[0]==354 else (112,300)),True,moul),ogive(a,b,640,(i+.5)*l/n,120,380,False,moul)) for i in range(n)]
        for a,b in zip(q,q[1:]+q[:1]):
            if math.dist(a,b)>200:
                l,Bm,P,_=cadre_mur(a,b,0); [pinacle(*P(s,0,-6)[:2],1114,150) for s in np.linspace(26,l-26,max(2,round(l/210)+1))]
    a,b=(510,-1552),(872,-1540); ex=[(496,-1550),(892,-1550),(892,-1920),(980,-1950),(1008,-2556),(360,-2556),(360,-1950),(496,-1930)]; prisme(ex,[],700,1070,percee(gothique),percee(toit)); pg=percee(gothique)
    b,a=(900,-1546),(488,-1546); l,Bm,P,_=cadre_mur(b,a,0); Bm(gothique,(30,560,-40),(l-30,1090,4)); Bm(gres,(20,1090,-46),(l-20,1110,14)); L.poly(gothique,[P(20,1110,0),P(l-20,1110,0),P(l/2,1236,0),P(20,1110,-40),P(l-20,1110,-40),P(l/2,1236,-40)],[(0,1,2),(5,4,3),(1,4,5,2),(2,5,3,0)])
    tour(*P(l/2,0,6)[:2],0,[(1,0),(1,1)],gres,6); rose=[P(l/2+58*math.cos(pi*k/12),800+58*math.sin(pi*k/12),6) for k in range(24)]; L.poly(creme,rose,[tuple(range(24))]); [tube([P(l/2,800,9),P(l/2+60*math.cos(pi*k/6),800+60*math.sin(pi*k/6),9)],3.4,gres) for k in range(12)]; tube([P(l/2+61*math.cos(pi*k/16),800+61*math.sin(pi*k/16),8) for k in range(33)],7,gres)
    for x,y in((540,-2080),(836,-2080),(540,-2320),(836,-2320)): pilier(x,y); lampe(x+(70 if x<700 else -70),y+100,470,20,(1,.72,.50),40)
    for q in((690,-1640,560,30),(690,-1860,520,26),(690,-2460,600,40)): lampe(*q,(1,.72,.50),50)
    lambris((1006,-2550),(362,-2550))
    for x,y,e in((570,-1850,46),(585,-1800,38),(930,-2020,50),(940,-2470,48),(890,-2490,40),(430,-2440,50)): caisse(x,y,257,e)
    for x,y in((690,-2200),(740,-2300),(640,-2380)): [tour(x+a,y+b,256,[(4,0),(4,h),(1,h+3)],mat('bougie verte',(90,240,160),.5,0,1.3,brosse=0,sale=0),8) for a,b,h in((-9,0,20),(3,6,32),(12,-4,14))]; lampe(x,y,296,4,(.4,1,.7),6)
    # colonnes de l'entrée
    for x in(520,872): boite(x,-1536,250,70,60,620,gothique,0,4); pinacle(x,-1536,868,210)
eglise(); lampe(250,-2080,440,30,(1,.70,.45),34)
arcade((-720,-2000),(-720,-2232),260,0,230,300,porte=True); arcade((-2316,-1986),(-732,-1986),260,0,260,250)
# grille, tonneaux et réverbères des rues
def reverbere(x,y,z=None):
    z=sol(x,y) if z is None else z; tour(x,y,z,[(20,0),(20,6),(12,14),(9,40),(6,46),(5,196),(8,202),(4,208)],fer,14); tour(x,y,z+208,[(8,0),(16,30),(16,32)],lampev,6,False); tour(x,y,z+240,[(20,0),(18,5),(6,14),(2,24)],fer,6,False); lampe(x,y,z+222+44,30,(.88,1,.68),14)
for q in((-2300,-620),): reverbere(*q)      # seulement au bord du canal
with hauts(True):
  for x,y in((250,1560),(1000,1560),(-520,1560),(1040,2100),(1060,-1480),(-560,-1700),(1840,420),(1840,-420),(-1000,1750)): lampe(x,y,560,34,(.62,.95,1),90)      # reflets doux des rues
def grille_basse(pts,h=46):
    """grille noire à grands motifs carrés et losanges entre des piles à chaperon (V001, V002)"""
    for a,b in zip(pts,pts[1:]):
        l,Bm,P,_=cadre_mur(a,b,0); z=a[2]; n=max(1,round(l/44)); p=l/n; [Bm(noirm,(0,z+h_,-2.5),(l,z+h_+4,2.5)) for h_ in(3,h-12,h-3)]
        for i in range(n+1): Bm(noirm,(i*p-2.5,z,-3),(i*p+2.5,z+h+4,3))
        for i in range(n):
            c=(i+.5)*p; y=z+h/2-3; r=min(p,h)*.36
            for q0,q1 in(((c-r,y),(c,y+r)),((c,y+r),(c+r,y)),((c+r,y),(c,y-r)),((c,y-r),(c-r,y))): dx,dy=q1[0]-q0[0],q1[1]-q0[1]; m_=math.hypot(dx,dy)/1.9; nx,ny=-dy/m_,dx/m_; L.poly(noirm,[P(q0[0]-nx,q0[1]-ny,2),P(q1[0]-nx,q1[1]-ny,2),P(q1[0]+nx,q1[1]+ny,2),P(q0[0]+nx,q0[1]+ny,2),P(q0[0]-nx,q0[1]-ny,-2),P(q1[0]-nx,q1[1]-ny,-2),P(q1[0]+nx,q1[1]+ny,-2),P(q0[0]+nx,q0[1]+ny,-2)],[(0,1,2,3),(0,1,5,4),(2,3,7,6)])
            Bm(noirm,(c-r*.45,y-r*.45,-2),(c+r*.45,y+r*.45,2)); [Bm(noirm,(c+s*(p/2-6)-1.2,z+6,-1.5),(c+s*(p/2-6)+1.2,z+h-10,1.5)) for s in(-1,1)]
def pile_(x,y,z,h=72,e=1): boite(x,y,z-20,52*e,52*e,h+20,pierre2,0,3); boite(x,y,z,60*e,60*e,12,pierre2,0,4); boite(x,y,z+h,64*e,64*e,9,pierre2,0,4); objet('chaperon',[(x+a*32*e,y+b*32*e,z+h+9) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+a*7*e,y+b*7*e,z+h+25) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6,7)],pierre2)
def cour_nord(x0=-398,x1=100,y0=1926,y1=2292,z=300):
    """cour creuse bordée de moulures, entre l'immeuble du nord et la tour de l'horloge"""
    for a,b,d,h in((92,60,0,z+10),(60,44,0,z+20),(44,22,0,z+8)):
        for q in((x0-a,x1+a,y0-a,y0-b),(x0-a,x1+a,y1+b,y1+a),(x0-a,x0-b,y0-b,y1+b),(x1+b,x1+a,y0-b,y1+b)): 
            if a==92 and q[3]>y1+80: continue
            B(pierre2 if b!=22 else pierre,(q[0],q[2],200),(q[1],q[3],h))
    for a in(64,): [B(pierre2,(q[0],q[1],200),(q[2],q[3],z+3)) for q in((x0+a,y0+a,x1-a,y0+a+12),(x0+a,y1-a-12,x1-a,y1-a),(x0+a,y0+a+12,x0+a+12,y1-a-12),(x1-a-12,y0+a+12,x1-a,y1-a-12))]
    e=52; c=[(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e)]; g=lambda p,q,t0,t1:[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,z+20) for t in(t0,t1)]
    grille_basse(g(c[0],c[1],.04,.36)); grille_basse(g(c[0],c[1],.64,.96)); grille_basse(g(c[1],c[2],.05,.95)); grille_basse(g(c[3],c[0],.05,.40)); grille_basse(g(c[3],c[0],.60,.95)); grille_basse(g(c[2],c[3],.04,.96))
    for x,y in c+[(x0-e+(x1-x0+2*e)*t,y0-e) for t in(.36,.64)]+[(x0-e,y1+e-(y1-y0+2*e)*t) for t in(.40,.60)]: pile_(x,y,z+14)
    for x,y in((x0-e,y0-e),(x1+e,y0-e)): reverbere(x+(34 if x<0 else -34),y+(34 if y<2000 else -34),z)
    for _ in range(26): t=R.random(); x,y=((x1+R.uniform(70,96),y0+t*(y1-y0)) if _%2 else (x0+t*(x1-x0),y1+R.uniform(64,90))); boule(x,y,z+R.uniform(16,46),R.uniform(34,62),.9,2)
    for x,y,r in((x1+84,y0-30,66),(x0-74,y1+30,60),(x0-76,y0+40,52),(x0-70,y0+110,44)): boule(x,y,z+34,r,.9,2)
    # au nord, haut mur de soutènement à balustrade ; à l'ouest, mur clair mangé de lierre
    B(blocs,(-500,y1+100,200),(204,y1+140,560)); pan((204,y1+100),(-500,y1+100),z,560,blocs,pil=230,assise=True); ajour((204,y1+112),(-500,y1+112),594,50); B(pierre2,(-500,y1+84,560),(204,y1+150,594)); cl=peint('mur clair',(150,172,160),coulures=.35); B(cl,(-502,2010,200),(-478,y1+110,470)); B(pierre2,(-506,2004,470),(-470,y1+112,484)); lierre_((-478,y1+110),(-478,2010),470,46,70)
    lampe(-150,2110,640,60,(.55,.95,.85),70)
def lierre_(a,b,z,n,h):
    _,_,P,_=cadre_mur(a,b,0); l=math.dist(a,b)
    for _ in range(n): boule(*P(R.uniform(10,l-10),z-abs(R.gauss(0,h)),8),R.uniform(18,38),1.1,2)
cour_nord()
prisme([(-492,1836),(204,1836),(204,1812),(-492,1812)],[],200,312,blocs,pierre2); pan((-492,1812),(-60,1812),260,306,blocs,assise=False); marches(-60,60,1812-60,1900,4)
def rue_nord():
    """la rue devant le parc est peuplée (V005, V009) : petit monument à fronton, colonne, piédestaux à vases, réverbères, arbre mort"""
    x,y,z=858,1010,260; boite(x,y,z-10,230,96,26,pierre2,-12,4); boite(x,y,z+16,204,80,20,pierre2,-12,4); boite(x,y,z+36,150,54,170,pierre,-12,3); P=rep(x,y,-12)
    for s in(-1,1): boite(*P(s*76,0),z+36,34,70,14,pierre2,-12,3); tour(*P(s*76,0),z+50,[(14,0),(15,4),(12,8),(11,142),(16,148)],pierre2,16); boite(*P(s*76,0),z+196,36,66,10,pierre2,-12,3)
    boite(x,y,z+206,214,80,16,pierre2,-12,4); V=[(*P(a,b),z+h) for b in(-40,40) for a,h in((-108,222),(108,222),(0,282))]; objet('fronton',V,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],pierre2); vase(*P(0,0),z+276,.8)
    for d in(-1,1): boite(*P(0,d*30),z+66,92,6,104,pierre2,-12,2); boite(*P(0,d*33),z+76,76,4,84,blocs,-12,1)
    a,b=690,1120; boite(a,b,z-10,92,92,30,pierre2,0,4); boite(a,b,z+20,70,70,64,pierre,0,3); boite(a,b,z+84,84,84,12,pierre2,0,4); tour(a,b,z+96,[(28,0),(30,6),(22,12),(20,210),(22,216),(30,226),(34,240)],pierre2,20); boite(a,b,z+336,72,72,10,pierre2,0,3); tour(a,b,z+346,[(18,0),(26,14),(28,30),(18,46),(6,54),(3,70)],bronze,16)
    for x,y,e in((1010,860,1),(760,880,1),(1250,1120,.9),(470,1010,.9)): boite(x,y,z-10,74*e,74*e,24,pierre2,0,4); boite(x,y,z+14,56*e,56*e,70*e,pierre,0,3); boite(x,y,z+14+70*e,72*e,72*e,10,pierre2,0,4); vase(x,y,z+24+70*e,1.1); buis(x,y,z+84+70*e,44)
    for q in((560,1130),): reverbere(*q)
    _h=hauts(True); _h.__enter__(); branche([(630,985,250),(620,995,470),(646,981,660),(600,1010,850)],34,branchn,rs=[1.7,1,.8,.5]); [rameaux(p,d,280,12,3,g3) for p,d in(((632,988,540),(1,.2,.7)),((637,984,640),(-1,-.3,.6)),((620,1000,740),(.2,1,.6)),((600,1010,845),(-.4,-.2,1)),((602,1008,840),(.8,-.4,.8)))]; _h.__exit__()
    for x,y,e in((1286,1540,50),(1292,1586,38),(760,1290,46)): caisse(x,y,260,e)
rue_nord(); lampe(1235,1727,570,64,(.70,1,.52),70)      # halo vert du massif (V003)
for x,y,z,p in((-1880,-420,520,110),(-1880,-900,600,90),(-2440,-420,560,110),(-1800,-420,330,50),(-2250,150,420,40)): lampe(x,y,z,p,(1,.66,.44),70)      # lueurs chaudes du canal (V023, V042)
# ================================================================== ouest : canal, petit pont, passerelles, toits
def canal():
    eau=mat('eau',(44,72,72),.12,0,brosse=.35,sale=0); L.poly(eau,[(-2790,-420,74),(-1380,-420,74),(-1380,330,74),(-2790,330,74)],[(0,1,2,3)])
    ligne([(-2784,190),(-1840,190)][::-1],60,262,blocs,assise=False); ligne([(-2784,-420),(-2420,-420)],60,262,blocs,assise=False); ajour((-2000,190),(-1840,190),262)
    # bord du canal (V036) : large muret mouluré, piles sombres, urne de cuivre géante, arbre en boule dans son pot
    for x0_,x1_,h_ in((-2784,-2600,318),(-2250,-2010,300)): B(gris,(x0_,168,60),(x1_,212,h_)); B(pierre2,(x0_-6,158,h_),(x1_+6,222,h_+9)); B(gris,(x0_-4,152,h_+9),(x1_+4,228,h_+22)); B(gris,(x0_,160,240),(x1_,220,276))
    for x_,h_ in((-2384,130),(-2264,90)): boite(x_,190,240,84,84,h_,gris,0,4); boite(x_,190,240+h_,104,104,16,pierre2,0,4); boite(x_,190,256+h_,70,70,22,gris,0,6)
    uc=peint('urne de bronze',(84,78,62),rug=.7,met=.2,usure=.7,rayon=3,touche=50,pied=0,coulures=.5); boite(-2324,196,240,100,100,110,sombre,0,4); boite(-2324,196,350,120,120,16,gris,0,4); tour(-2324,196,366,[(36,0),(36,7),(17,15),(14,28),(25,42),(54,76),(68,114),(71,142),(77,149),(77,159),(66,156)],uc,28); buis(-2324,196,522,74)
    boite(-1640,205,250,70,70,96,gris,0,4); boite(-1640,205,346,86,86,12,pierre2,0,4); vase(-1640,205,358,1); tour(-1640,205,410,[(6,0),(5,120)],branchn,8); boule(-1640,205,590,78,1.25)
    ajour((-2784,-420),(-2420,-420),262)
    # petit pont de pierre bossu
    n=14; x0,x1=-2560,-2430; f=lambda t:262+66*math.sin(pi*t); y=lambda t:-430+640*t
    for k in range(n):
        a,b=k/n,(k+1)/n; L.poly(rouge,[(x0,y(a),f(a)),(x1,y(a),f(a)),(x1,y(b),f(b)),(x0,y(b),f(b))],[(0,1,2,3)])
        for X_,d in((x0,-1),(x1,1)):
            g=lambda t:70+196*math.sin(pi*min(1,max(0,(t-.12)/.76))) if .12<t<.88 else 40
            L.poly(pierre,[(X_,y(a),g(a)),(X_,y(b),g(b)),(X_,y(b),f(b)+38),(X_,y(a),f(a)+38),(X_-d*14,y(a),g(a)),(X_-d*14,y(b),g(b)),(X_-d*14,y(b),f(b)+38),(X_-d*14,y(a),f(a)+38)],[(0,1,2,3),(4,5,6,7),(2,3,7,6)]); L.poly(pierre2,[(X_+d*6,y(a),f(a)+32),(X_+d*6,y(b),f(b)+32),(X_+d*6,y(b),f(b)+42),(X_+d*6,y(a),f(a)+42),(X_-d*18,y(a),f(a)+42),(X_-d*18,y(b),f(b)+42)],[(0,1,2,3),(3,2,5,4)])
            if .12<=a<.88: L.poly(pierre2,[(X_+d*6,y(a),g(a)),(X_+d*6,y(b),g(b)),(X_+d*6,y(b),g(b)+20),(X_+d*6,y(a),g(a)+20)],[(0,1,2,3)])
    for q in((x0,-430),(x1,-430),(x0,210),(x1,210)): boite(*q,180,44,44,140,pierre2,0,4); sphere(*q,336,17,pierre2)
    for _ in range(46):
        x,y_=R.uniform(-2760,-1330),R.uniform(-400,300); z=sol(x,y_)
        if 40<z<250: roc(x,y_,R.uniform(24,74),R.uniform(.5,.9))
    for _ in range(80):
        x,y_=R.uniform(-2760,-1300),R.uniform(-400,360); z=sol(x,y_)
        if 80<z<250: (boule(x,y_,z+16,R.uniform(24,56),.8) if R.random()<.45 else herbe(x,y_,z,1.6))
canal()
# passerelle couverte vert-de-gris, fenêtres allumées ; passerelle d'acier à tuyaux
def passerelle(x,y0,y1,z):      # version vitrée de V042 seule : cinq autres photos et l'image officielle montrent le tablier à tuyaux, on ne la pose plus
    vg=mat('vert-de-gris',(70,130,126),.6,.1,brosse=.3); B(vg,(x-62,y0,z),(x+62,y1,z+20)); B(vg,(x-58,y0,z+20),(x+58,y1,z+130)); B(vg,(x-72,y0,z+130),(x+72,y1,z+146)); B(vg,(x-60,y0,z+146),(x+60,y1,z+156)); [B(vg,(x-w_,y0,z+156+h_),(x+w_,y1,z+168+h_)) for w_,h_ in((50,0),(36,10),(18,18))]; n=int(abs(y1-y0)/92)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        for s in(-1,1): [(B(creme,(x+s*58-1,y+d-12,z+50),(x+s*58+1,y+d+12,z+112)),B(vg,(x+s*60-2,y+d-12,z+80),(x+s*60+2,y+d+12,z+83)),B(vg,(x+s*61-3,y+d-16,z+44),(x+s*61+3,y+d+16,z+50))) for d in(-19,19)]; B(vg,(x+s*62-5,y-46-5,z+16),(x+s*62+5,y-46+5,z+132)); 
    for s in(-1,1):
        for k in range(12): a,b=[(y0+(y1-y0)*t,z-110*(2*t-1)**2) for t in(k/12,(k+1)/12)]; L.poly(vg,[(x+s*60,a[0],a[1]),(x+s*60,b[0],b[1]),(x+s*60,b[0],z+4),(x+s*60,a[0],z+4)],[(0,1,2,3)])
def passerelle_tuyaux(x,y0,y1,z):
    """tablier plat de tôles noires entre la petite maison et le théâtre, gros tuyaux sur les bords, poteaux et goussets noirs (V023, V037, V038, V040, V041, vue plongeante)"""
    zt=peint('tole de passerelle',(58,76,86),'planches',(190,150),trait=.3,ecart=.12,usure=.6,pied=0,touche=70); tp=peint('gros tuyau',(74,96,104),rug=.6,usure=.6,rayon=3,touche=50,pied=0,coulures=.4); B(noirm,(x-66,y0,z-26),(x+66,y1,z-12)); B(zt,(x-80,y0,z-14),(x+80,y1,z)); q=random.Random(5)
    for k in range(7): a=y0+30+k*(y1-y0-60)/7; boite(x+q.uniform(-26,26),a+45,z,q.uniform(70,120),q.uniform(60,96),5,zt,q.uniform(-4,4),1.5)
    for s in(-1,1):
        X=x+s*92
        for r,h,d in((11,-6,0),(8,-32,-4)):
            X_=X+s*d; tube([(X_,y0+22,60 if s>0 else z-190),(X_,y0+22,z+h-34),(X_,y0+27,z+h-14),(X_,y0+40,z+h-4),(X_,y0+56,z+h),(X_,y1,z+h)],r,tp)
            for a in(y0+90,y0+250,y0+430,y1-60): o=cyl(0,0,0,r+3,7,fer,cote=16); o.matrix_world=Matrix.Translation((X_*K,a*K,(z+h)*K))@Matrix.Rotation(-pi/2,4,'X')
        for a in(y0+26,(y0+y1)/2-10,y1-30):
            X2=x+s*56; g=min(z-60,z-sol(X2,a)); [B(noirm,(X2-w,a-t,40),(X2+w,a+t,z-40)) for w,t in((15,4),(4,15))]; B(noirm,(X2-19,a-19,z-66),(X2+19,a+19,z-40))
            for d in(-1,1):      # gousset cintré
                if y0<a+d*110<y1: A=[(a+d*(8+112*(1-math.cos(t))),z-40-150*(1-math.sin(t))) for t in np.linspace(0,pi/2,9)]; L.poly(noirm,[(X2-5,a_,h_) for a_,h_ in A]+[(X2-5,a,z-40)]+[(X2+5,a_,h_) for a_,h_ in A]+[(X2+5,a,z-40)],[tuple(range(10)),tuple(range(10,20))]+[(k,k+1,11+k,10+k) for k in range(8)])
passerelle_tuyaux(-2885,-330,446,470)
def acier(a,b,z):
    l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); Q=lambda p,q,m=fer:L.boite(m,(a[0],a[1],z),u,(0,0,1),w,p,q); Q((0,-8,-60),(l,0,60),toit); n=max(1,int(l/90)); p=l/n
    for s in(-60,60):
        for h in(-26,52): Q((0,h,s-5),(l,h+9,s+5))
        for i in range(n+1): Q((i*p-4,-26,s-5),(i*p+4,60,s+5))
        for i in range(n):
            q0,q1=(i*p,(i+1)*p) if i%2 else ((i+1)*p,i*p); A=(a[0]+u[0]*q0+w[0]*s,a[1]+u[1]*q0+w[1]*s,z-20); B_=(a[0]+u[0]*q1+w[0]*s,a[1]+u[1]*q1+w[1]*s,z+56); tube([A,B_],3.4,fer)
    for s,h,r in((-34,70,9),(30,74,12)): tube([(a[0]+w[0]*s,a[1]+w[1]*s,z+h),(b[0]+w[0]*s,b[1]+w[1]*s,z+h)],r,cuivre)
acier((-2784,-975),(-2416,-975),508); acier((-1940,-800),(-1708,-800),700)
def toiture(e,z,n,g):
    """édicules, conduits, réservoirs et lanterneaux des toits"""
    r=random.Random(g); x0,x1,y0,y1=bbox(e); k=0
    for _ in range(n*30):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if not all(dedans(x+a,y+b,e) for a in(-70,70) for b in(-70,70)): continue
        t=r.random(); q=r.choice((0,90)); k+=1
        if t<.3: boite(x,y,z,r.uniform(60,110),r.uniform(60,90),r.uniform(30,60),gris,q,3); boite(x,y,z+60,50,40,8,fer,q,2)
        elif t<.5: tour(x,y,z,[(12,0),(12,40),(18,44),(18,54),(3,64)],fer,12)
        elif t<.7: tube([(x-60,y,z+16),(x+40,y,z+16),(x+50,y+10,z+16),(x+50,y+60,z+16)],10,gris)
        elif t<.85: boite(x,y,z,110,80,16,pierre2,q,2); boite(x,y,z+16,96,66,10,sarcelle,q,8)
        else: [boite(x+a*20,y+b*20,z,5,5,60,boisf) for a in(-1,1) for b in(-1,1)]; tour(x,y,z+60,[(34,0),(34,70),(38,72),(4,98)],boisf,16)
        if k>=n: break
for k,z,n in((7,660,8),(1,956-26,14),(0,834,2)): toiture(J['bats'][k][0],z,n,k)
# rues de l'ouest : murets, caisses, étals
for x,y,e in((-1350,700,56),(-1410,740,44),(-1390,680,40),(-2500,-560,58),(-2560,-500,46),(-1640,1700,56),(-1700,1740,48),(-1130,-1420,54),(-1160,-1460,44),(-620,1560,46),(1240,960,54),(1190,930,40),(-2400,1700,58),(-2460,1760,46),(-1800,-1720,56),(-1860,-1700,42),(-1200,-1800,50)): caisse(x,y,sol(x,y),e)
# ================================================================== arbres et haies
R.seed(12)      # les arbres ne dépendent plus du nombre de fenêtres tirées avant
for k in range(46):          # la grande masse d'arbres sombre au sud, derrière le pont et le mur du parc (V032, V034, V048, V061)
    x,y=R.uniform(-640,150),R.uniform(-2480,-2080)
    if not est_bat(x,y) and not -640<x<-270:
        with hauts(True): boule(x,y,R.uniform(420,820),R.uniform(120,190),1)      # trouée de brume bleue entre -610 et -290 (V061, V074)
for x,y,h,r in((-190,-2330,780,150),(-60,-2240,760,180),(60,-2160,700,170),(1230,720,400,120),(1085,1235,640,200),(1470,1120,640,190),(-690,-2300,780,150),(-450,-2470,800,150),(760,2470,560,170),(1060,2430,620,190),(-760,-2440,640,150),(1250,-1420,520,170),(1440,-1080,560,180),(1500,-2050,560,170),(1500,-2400,560,170),(-2560,-1420,480,140),(1440,900,420,130),(1840,250,420,140),(1840,-250,420,140)): 
    if est_bat(x,y): continue
    if -250<x<100 and y<-2100:      # ils cachaient la rue et la fin de la tyrolienne dans le plan
        with hauts(True): arbre(x,y,h,r)
    else: arbre(x,y,h,r)
rh=random.Random(8)
for k in range(260):          # la colline : seulement les bords visibles
    x,y=rh.uniform(1350,2700),rh.uniform(-2540,2540); halle_=1340<x<1900 and 1010<y<2540
    if not(halle_ or dedans(x,y,E10) and dedans(x-60,y,E10)): continue
    if halle_ and x<1420 or abs(y)<430: continue
    r=rh.uniform(130,230); av=x<1650 and 1760<y<2130; h_=hauts(True)      # clairière devant la boutique, dans le plan seulement
    if av: h_.__enter__()
    couronne(x,y,862+r*.42,r,r*.72,k)
    if k%5==0: arbre(x,y,rh.uniform(420,640),rh.uniform(130,190),862)
    if av: h_.__exit__()
for s in(-1,1):              # verdure derrière la couronne du plateau
    for a,b in((1745,300),(1720,390),(1650,480),(1560,556),(1450,592),(1330,600),(1810,360),(1700,520)): boule(a+20,s*(b+30),820+rh.uniform(0,60),rh.uniform(80,130))
# lierre pâle qui retombe des murs
def lierre(a,b,z,n,h):
    _,_,P,_=cadre_mur(a,b,0); l=math.dist(a,b)
    for _ in range(n): boule(*P(rh.uniform(20,l-20),z-abs(rh.gauss(0,h)),6),rh.uniform(16,34),1.1)
lierre((1332,2560),(1332,998),862,12,20); lierre((2064,268),(2064,-240),862,20,90); lierre((1616,-644),(1616,-2556),862,46,80)
# ================================================================== les hauts : étages, combles, statue, grands arbres, relevés sur la vue plongeante de référence et V027, V034, V048, V052, V064
def mansarde(e,z,h,ins=90,pas=170,m=None,crete=True,allume=.7,dz=36,lu=(74,128)):
    """comble raide couleur vert-de-gris, lucarnes de pierre à fronton cintré, faîte plat bordé d'épis de fer"""
    m=m or ardv; p=retrait(e,14); q=retrait(e,ins); n=len(p); V=[(*v,z) for v in p]+[(*v,z+h*.9) for v in q]+[(*v,z+h) for v in retrait(e,ins+10)]; objet('mansarde',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(2*n,3*n))],m); prisme(retrait(e,ins-6),[],z+h*.97,z+h+14,pierre2,toit)
    for a,b in zip(p,p[1:]+p[:1]):
        l=math.dist(a,b); _,Bm,P,_=cadre_mur(a,b,z); w,H=lu; f=ins/h
        if crete:
            for i in range(int(max(0,l-2*ins)/64)+1): x,y,_=P(ins+i*64,0,-ins); tour(x,y,z+h+12,[(9,0),(11,8),(4,14),(12,30),(9,44),(1,86)],noirm,6,False)
        if l<130: continue
        k=max(1,round((l-80)/pas))
        for i in range(k):
            x=40+(i+.5)*(l-80)/k; c=f*(dz+H)+30; Bm(m,(x-w*.42,dz,-c),(x+w*.42,dz+H,-4)); Bm(moul,(x-w/2-6,dz-12,-20),(x+w/2+6,dz,8)); on=R.random()<allume; Bm(blafc if on else verre,(x-w*.27,dz+8,-5),(x+w*.27,dz+H*.74,-2)); Bm(moul,(x-1.6,dz+8,-3),(x+1.6,dz+H*.74,1)); Bm(moul,(x-w*.27,dz+H*.4,-3),(x+w*.27,dz+H*.4+3,1))
            for s_ in(-1,1): Bm(moul,(x+s_*w*.38-w*.12,dz,-14),(x+s_*w*.38+w*.12,dz+H*.8,4))
            Bm(moul,(x-w/2,dz+H*.74,-14),(x+w/2,dz+H*.86,8)); A=[(x+w*.56*math.cos(pi*j/8),dz+H*.86+w*.36*math.sin(pi*j/8)) for j in range(9)]; L.poly(moul,[P(*v,10) for v in A]+[P(*v,-c) for v in A],[tuple(range(9))]+[(j,j+1,10+j,9+j) for j in range(8)])
def etages(e,z0,z1,s):
    """étages au-dessus d'un corps de bâtiment déjà bâti"""
    s={**STYLE,**dict(toit=toit,pierre=moul,verre=verre,menuiserie=boisf,lumiere=blafc,rezchaussee='',rez=16,soubassement=6,corniche=58,hcorn=66),**s}; prisme(e,[],z0,z1,s['mur'],s['toit'],para=26,mrebord=s['pierre']); q=e if aire(e)>0 else e[::-1]
    for a,b in zip(q,q[1:]+q[:1]):
        if math.dist(a,b)>60: facade(a,b,z0,z1,s)
ardv=peint('ardoise verte haute',(58,112,104),'pierre',(38,30),trait=.22,ecart=.07,coulures=.35,touche=200); brq=peint('brique terne',(118,82,70),'brique',trait=.28,ecart=.06,coulures=.35); hotel_=peint('pierre hotel',(126,114,98),'pierre',(150,60),trait=.2,ecart=.04,coulures=.4)
def grand_immeuble():
    """comble vert à lucarnes de l'immeuble Greenwich, et étages de son voisin"""
    immeuble_greenwich(True); e=[(-1708,-528),(-1708,-1346),(-720,-1346),(-720,-680),(-856,-540),(-888,-528)]; mansarde(e,1742,520,100,215,allume=.9,lu=(116,138))
    e2=[(-1990,-1000),(-1990,-640),(-2290,-640),(-2290,-1000)]; prisme(e2,[],1700,2010,grisb,toit); lampe(-1250,-120,760,170,(1,.74,.58),120)      # la façade nord prend la lumière chaude de la place (V000, V024)
    e=J['bats'][4][0]; etages(e,818,1420,dict(type=6,mur=brun,pierre=gresr,contrefort=2,plat=.5,travee=150,fen=(56,104),etage=190,allume=.22)); mansarde(e,1420,430,90,180)
def hotel():
    """au-dessus du pavillon aux verrières : façade de pierre sur quatre étages, et sa tour d'angle plus haute au sud"""
    e=[(-1248,1000),(-740,1000),(-740,1522),(-1248,1522)]; etages(e,566,1610,dict(type=4,mur=hotel_,contrefort=2,travee=172,fen=(60,118),etage=226,allume=.16)); mansarde(e,1610,410,90,190)
    t=[(-1248,560),(-926,560),(-862,664),(-862,1010),(-1248,1010)]; etages(t,566,1900,dict(type=4,mur=hotel_,contrefort=0,travee=150,fen=(60,118),etage=226,allume=.14)); mansarde(t,1900,470,120,170)
    for x,y,h in((-800,760,150),(-770,900,110),(-800,690,70)): tour(x,y,566,[(26,0),(34,h*.3),(26,h*.7),(3,h)],feu[1],9)          # ifs de la terrasse
    for a,b in(((-926,556),(-738,770)),((-738,770),(-738,1000))): _,Bm,P,_=cadre_mur(a,b,566); l=math.dist(a,b); Bm(moul,(0,-6,-30),(l,8,14)); grille([(*P(4,0,2)[:2],574),(*P(l-4,0,2)[:2],574)],44,12,False)
def terrasse_manoir(cr):
    """le toit-terrasse du manoir (V001, V002, camp à (-1007, 2208, 1000)) : dalle creuse à double moulure, grilles noires, haies vert vif, mur brun-rouge à l'ouest, mur moussu à balustrade au nord et son bout blanc couvert de lierre"""
    z=1010; x0,x1,y0,y1=-1236,-806,2010,2326; dl=peint('dallage du manoir',(104,124,128),'pierre',(92,92),trait=.22,ecart=.10,coulures=0,pied=0); mo_=peint('mur moussu',(44,54,40),'pierre',(150,90),trait=.16,coulures=.5,aplats=.2); br=peint('mur brun rouge',(98,54,46),aplats=.18,coulures=.4); cl=peint('mur clair',(150,172,160),coulures=.35)
    B(cr,(-1322,1870,950),(-494,2520,z-8)); B(dl,(-1320,1872,z-8),(-496,2520,z)); B(dl,(x0,y0,z-6),(x1,y1,z+2))
    for a,b,h in((64,44,20),(44,20,8),(12,0,14)): [B(pierre2 if b!=20 else pierre,(q[0],q[2],z-9),(q[1],q[3],z+h)) for q in((x0-a,x1+a,y0-a,y0-b),(x0-a,x1+a,y1+b,y1+a),(x0-a,x0-b,y0-b,y1+b),(x1+b,x1+a,y0-b,y1+b))]
    e=54; h=z+20; X0,X1,Y0,Y1=x0-e,x1+e,y0-e,y1+e
    for a,b in(((X0,Y0),(X1,Y0)),((X0,Y1),(X0+300,Y1)),((X1-130,Y1),(X1,Y1)),((X1,Y1),(X1,Y1-120)),((X1,Y0+190),(X1,Y0)),((X0,Y0),(X0,Y1))): grille_basse([(*a,h),(*b,h)],52)
    for x,y,l_ in((-930,2440,1),(-1130,1925,1),(-690,1960,0),(-690,2436,0)):      # tables de pierre à lanterne
        a,b=(120,54) if l_ else (56,96); boite(x,y,z,a,b,56,pierre2,0,4); boite(x,y,z+56,a+34,b+30,13,pierre2,0,4); tour(x+16,y,z+69,[(9,0),(9,4),(3,8),(3,26),(9,32),(11,50),(3,60)],fer,6,False); tour(x+16,y,z+101,[(7.6,0),(9.6,17)],vertlum,6,False)
    for k in range(30): t=R.random(); x,y=((X0-R.uniform(8,34),Y0+t*(Y1-Y0)*.55) if k%3==0 else (X1+R.uniform(24,92),Y0+t*(Y1-Y0)) if k%3==1 else (X0+t*(X1-X0),Y0-R.uniform(26,70))); boule(x,y,z+R.uniform(8,30),R.uniform(38,66),.85,2)
    B(br,(-1352,1790,950),(-1324,2222,1196)); B(br,(-1356,1786,1196),(-1320,2226,1210)); B(cl,(-1350,2222,950),(-1324,2530,1180)); B(pierre2,(-1354,2220,1180),(-1318,2530,1196))
    B(mo_,(-900,2480,950),(-470,2530,1300)); B(pierre2,(-906,2466,1300),(-466,2540,1330)); ajour((-478,2478),(-900,2478),1330,52); B(cl,(-1010,2396,950),(-898,2530,1300)); B(pierre2,(-1018,2388,1300),(-890,2540,1322)); lierre_((-1010,2392),(-900,2392),1280,34,110); B(mo_,(-1324,2500,950),(-1010,2530,1180))
    B(pierre2,(-494,1866,z-10),(-476,2470,z+34)); B(pierre2,(-1324,1852,z-10),(-476,1872,z+34)); B(pierre2,(-690,2464,z),(-470,2482,z+60))
    for x,y,p in((-700,2160,40),(-1230,1950,16),(-1000,1930,30)): lampe(x,y,z+120,p,(.22,1,.36),30)
    lampe(-1010,2150,z+430,40,(.40,.74,1),80); lampe(-820,2350,z+230,12,(.7,1,.8),30)
def bloc_creme():
    """immeubles pâles du nord : petites fenêtres sombres, terrasse plantée, puis un second niveau à balustrade"""
    cr=peint('enduit creme',(126,120,108),aplats=.2,coulures=.4); e=[(-742,1872),(-496,1872),(-496,2416),(-742,2416)]
    prisme(e,[],700,1004,cr,toit)
    for i in range(16): boule(-510-R.uniform(0,30),1880+i*34,1010+R.uniform(0,20),R.uniform(28,46),1.1,2)
    terrasse_manoir(cr); e=[(-1960,2620),(-1010,2620),(-1010,3150),(-1960,3150)]; prisme(e,[],700,1300,cr,toit);
def temple_haut():
    """attique du temple et chouette colossale posée sur son toit (V048, V052, vue plongeante). Seuls le dos, les aigrettes et la masse sont vus : la face est supposée"""
    c_=math.cos(pi/4); U,V_=(c_,c_,0),(-c_,c_,0); L_=lambda m,p,q:L.boite(m,(803,-924,0),U,V_,(0,0,1),p,q)      # repère du temple : u vers le nord-est, v vers le pont
    def corps(u0,u1,v0,v1,z1,den=True):
        L_(pt_,(u0,v0,620),(u1,v1,z1-60)); L_(pt2,(u0-10,v0-10,640),(u1+10,v1+10,672)); L_(pt2,(u0-12,v0-12,z1-60),(u1+12,v1+12,z1-40)); L_(pt2,(u0-34,v0-34,z1-40),(u1+34,v1+34,z1-14)); L_(pt2,(u0-46,v0-46,z1-14),(u1+46,v1+46,z1))
        for i in range(int((u1-u0)/40)): [L_(pt2,(u0+12+i*40,q0,z1-62),(u0+30+i*40,q1,z1-42)) for q0,q1 in((v0-28,v0),(v1,v1+28))]
        for i in range(int((v1-v0)/40)): [L_(pt2,(q0,v0+12+i*40,z1-62),(q1,v0+30+i*40,z1-42)) for q0,q1 in((u0-28,u0),(u1,u1+28))]
        for f0,f1 in((.10,.46),(.54,.90)):      # panneaux en retrait et petites baies
            for q0,q1 in((v0-7,v0),(v1,v1+7)): L_(pt2,(u0+(u1-u0)*f0,q0,706),(u0+(u1-u0)*f1,q1,z1-96))
            for q0,q1 in((u0-7,u0),(u1,u1+7)): L_(pt2,(q0,v0+(v1-v0)*f0,706),(q1,v0+(v1-v0)*f1,z1-96)); w_=(v1-v0)*(f0+f1)/2; L_(verre,(q0-1,v0+w_-20,z1-190),(q1+1,v0+w_+20,z1-130))
    corps(188,322,-240,226,1050); corps(-322,-170,-240,226,1030); corps(-160,180,-240,-60,960); L_(pt2,(-172,-60,640),(190,236,668)); 
    for u in(-140,158): L_(pt_,(u-24,190,660),(u+24,238,800)); L_(pt2,(u-32,182,800),(u+32,246,822)); X=803+c_*(u-214); Y=-924+c_*(u+214); pinacle(X,Y,822,130)
    ho=peint('pierre de la chouette',(132,122,104),aplats=.24,coulures=.3,touche=260,usure=.5,rayon=9); x,y=738,-860; P=rep(0,0,45); zz=lambda z:790+(z-1000)*.82      # la face regarde le pont, au nord-ouest
    boite(x,y,660,330,330,150,pt2,45,8)
    def q(a,b,z,*r_): X,Y=P(a,b); return (X,Y,z,*r_)
    o=fusion('chouette',[q(0,0,1240,158,158,240),q(0,0,1440,166,166,260),q(0,4,1640,158,158,220),q(0,10,1800,148,148,150),q(0,18,1930,156,150,120),q(-118,10,1440,72,100,330),q(118,10,1440,72,100,330),q(-96,16,2030,40,40,78,-24),q(96,16,2030,40,40,78,24),q(-104,14,2090,20,20,60,-26),q(104,14,2090,20,20,60,26),q(0,118,1960,40,44,70),q(-62,104,1980,62,40,58),q(62,104,1980,62,40,58),q(-74,120,1100,66,96,60),q(74,120,1100,66,96,60)],ho,15,3); o.matrix_world=Matrix.Translation((x*K,y*K,zz(0)*K))@Matrix.Diagonal((1,1,.82,1))
    for z,r_ in((1836,152),(1816,158)): tour(x,y,zz(z),[(r_-10,0),(r_,6),(r_,16),(r_-10,22)],ho,32)          # bourrelet du cou
    for s_ in(-1,1): X,Y,_=q(s_*62,140,0); o=tour(0,0,0,[(46,0),(46,10),(36,14),(30,8),(12,8),(6,14)],ho,24); o.matrix_world=Matrix.Translation(((x+X)*K,(y+Y)*K,zz(1980)*K))@Matrix.Rotation(pi/4,4,'Z')@Matrix.Rotation(-pi/2,4,'X')
    lampe(560,-690,900,34,(.80,1,.62),60); lampe(870,-520,1120,30,(.8,1,.66),40)
def musee():
    """au sud-est, le grand bâtiment de brique rose à toits verts qui ferme l'horizon derrière la chouette (V048, vue plongeante) ; volumes approchés"""
    ro=peint('brique rose',(122,84,86),'brique',(60,20),trait=.12,coulures=.35)
    for x0,x1,y0,y1,h,f in((1500,2700,-3700,-2650,2300,700),(1150,1750,-3300,-2700,1700,460),(900,1500,-3700,-3150,1350,420)):
        bati([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],200,h,dict(type=5,mur=ro,pierre=moul,allume=.12,contrefort=2,travee=210,fen=(70,150),etage=260,rez=250,hcorn=60,corniche=44)); ym=(y0+y1)/2; objet('pignon',[(x0-30,y0-40,h),(x1+30,y0-40,h),(x1+30,y1+40,h),(x0-30,y1+40,h),(x0+60,ym,h+f),(x1-60,ym,h+f)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],ardv)
def clocher():
    """flèche noire de l'église, très haute et effilée (V035, V048)"""
    x,y=430,-1880; boite(x,y,900,150,150,420,gothique,0,3); [boite(x+a*76,y+b*76,900,36,36,470,gothique,0,3) for a in(-1,1) for b in(-1,1)]; tour(x,y,1320,[(112,0),(84,60),(70,260),(52,620),(26,1130),(9,1420),(3,1580)],gothique,8,False,pi/8)
    for a in(-1,1):
        for b in(-1,1): tour(x+a*76,y+b*76,1370,[(24,0),(24,20),(14,40),(2,250)],gothique,6,False)
    for k in range(4): P=rep(x,y,90*k); X,Y=P(0,-84); boite(X,Y,1420,40,30,110,gothique,90*k,2); tour(X,Y,1530,[(32,0),(2,84)],gothique,4,False,pi/4); X,Y=P(0,-101); boite(X,Y,1432,20,3,80,noirm,90*k,0)
    for z in range(1500,2760,110): r_=float(np.interp(z-1320,(0,60,260,620,1130,1420,1580),(112,84,70,52,26,9,3))); [boite(x+r_*math.cos(pi/8+k*pi/4),y+r_*math.sin(pi/8+k*pi/4),z,11,11,20,gothique,k*45,3) for k in range(8)]
def grand_arbre(x,y,z,h,r,g):
    """grand arbre du parc : tronc noueux, couronne en masses fondues, frangée de petites feuilles"""
    q=random.Random(g); dx,dy=q.uniform(-50,50),q.uniform(-50,50); branche([(x,y,z-10),(x+dx*.4,y+dy*.4,z+h*.25),(x+dx,y+dy,z+h*.55),(x+dx,y+dy,z+h*.8)],h*.030,branchn,rs=[1.6,1,.85,.4],n=5)
    for i in range(4): a=i*1.57+q.uniform(-.4,.4); branche([(x+dx*.8,y+dy*.8,z+h*.42),(x+dx+r*.35*math.cos(a),y+dy+r*.35*math.sin(a),z+h*.56),(x+dx+r*.75*math.cos(a),y+dy+r*.75*math.sin(a),z+h*.66)],h*.017,branchn,rs=[1.3,.9,.4],n=4)
    couronne(x+dx,y+dy,z+h*.78,r*1.08,r*.86,g)
def bosquets():
    for i,(x,y,h,r_) in enumerate(((-560,-2150,1700,420),(-120,-2140,1560,390),(-330,-2380,1850,440),(120,-2560,1800,400),(-760,-2560,1450,380),(-1160,-2700,1380,360),(-420,-2820,1500,380),(-1600,-2720,1300,350),(420,-3010,1300,330),(-2100,-2760,1250,340),(1180,-1500,900,240),(1370,-2300,980,260))): grand_arbre(x,y,260 if y>-2560 else 200,h,r_,i)
with hauts(): grand_immeuble(); hotel(); bloc_creme(); temple_haut(); clocher(); bosquets(); musee(); lampe(1160,0,470,300,(1,.95,.62),40)      # lueur jaune devant le portail (V046)
# ================================================================== la vue de haut : toitures basses, arbre taillé
def arbre_taille():
    """l'arbre creux vu de haut : racines moussues, tronc ouvert, six charpentières grises et fines, la grosse branche cassée côté pont"""
    cx,cy=-655,0; gb=bois('bois gris du plan',(176,174,170),.0,.55,1.35); tu=[boyau([(cx,cy,236,190),(cx,cy,420,150),(cx+6,-8,560,128),(cx+8,-14,650,118)],24,.05,g=1)]
    for i,(a,b) in enumerate(PIEDS):
        u=Vector((a-cx,b-cy)); h=math.atan2(b-cy,a-cx); f=lambda r,dh:(cx+r*math.cos(h+dh),cy+r*math.sin(h+dh)); tu.append(boyau([(cx+u.x*1.62,cy+u.y*1.62,112,16),(cx+u.x*1.36,cy+u.y*1.36,158,30),(cx+u.x*1.06,cy+u.y*1.06,214,42),(*f(150,.05),420,46),(*f(124,.2),560,36)],16,.10,g=10+i))
    peau('arbre taille',tu,ecv); peau('tronc ouvert',[boyau([(cx+8+100*math.cos(t),-14+100*math.sin(t),655+14*math.sin(3*t),26+5*math.sin(5*t)) for t in np.linspace(0,2*pi,25)],12,.10,g=5)],gb,8,2); cyl(cx+8,-14,646,92,10,noirm,cote=24); q=random.Random(3)
    for i,(h,l) in enumerate(((1.10,470),(1.85,390),(2.70,480),(3.65,460),(4.50,460),(5.35,350))):      # charpentières droites, brisées à chaque nœud, avec fourches et ramilles
        x,y,a=cx+8+92*math.cos(h),-14+92*math.sin(h),h; P=[(x,y,650,24)]
        for k in range(5): a=h+q.uniform(-.42,.42); x+=l*.17*math.cos(a); y+=l*.17*math.sin(a); P.append((x,y,690+k*38,(18,14,10,7,4)[k]))
        tube([v[:3] for v in P],1,gb,rs=[v[3] for v in P])
        for k in(1,2,3,4,5):
            for s_ in((-1,1) if k in(3,5) else ((-1)**k,)): t=h+s_*q.uniform(.45,.85); o=P[k]; rameaux(o[:3],(math.cos(t),math.sin(t),.12),l*(.40-.05*k),max(2.6,o[3]*.6),1,q,gb)
    p=[(cx+90,-6,650,62),(cx+190,-2,690,58),(cx+262,2,700,50)]; branche([v[:3] for v in p],1,ecv,rs=[v[3] for v in p],n=5)      # la branche cassée, bois pâle à nu
    for k in range(9): a=(k/8-.5)*84; e=q.uniform(50,120); objet('esquille',[(cx+250,a-9,712),(cx+250,a+9,712),(cx+250+e,a*.8+q.uniform(-8,8),716),(cx+240,a,742)],[(0,1,2),(0,2,3),(2,1,3)],bpal)
def toitures():
    dl=peint('dallage du manoir',(104,124,128),'pierre',(92,92),trait=.22,ecart=.10,coulures=0,pied=0)      # terrasses du manoir ; le passage qu'elles couvrent reste ouvert dans le plan
    for e,q in((CONT[12],(-716,-530,1900,2400)),([(-1320,2560),(-1320,1976),(-1252,1952),(-1236,1868),(-938,1868),(-938,1984),(-1040,2020),(-1040,2560)],(-1290,-1070,2030,2500))): prisme(e,[],990,1004,pierre2,dl); prisme(retrait(e,2),[retrait(e,20)],1000,1022,pierre2,pierre2); x0,x1,y0,y1=q; grille_basse([(x0+20,y0+20,1006),(x1-20,y0+20,1006),(x1-20,y1-20,1006),(x0+20,y1-20,1006),(x0+20,y0+20,1006)],52); [boule(x1-6 if k%2 else x0+6,y0+20+k*(y1-y0-40)/13,1016,30,.8,2) for k in range(14)]
    zp=peint('zinc du plan',(150,138,128),'planches',(400,46),trait=.16,aplats=.2,touche=260,coulures=0,pied=0); ard=peint('ardoise du plan',(92,176,160),'pierre',(60,30),trait=.24,ecart=.08,coulures=0,pied=0); vd=peint('cuivre du plan',(70,178,156),'planches',(400,40),trait=.2,ecart=.06,coulures=0,pied=0,touche=220); q=random.Random(6)
    def bas_toit(e,z,h,m,pas=150): prisme(e,[],z-40,z,pierre2,pierre2); combles(e,z,h,m,pas,.6)
    bas_toit([(-1708,-528),(-1708,-1346),(-720,-1346),(-720,-680),(-856,-540),(-888,-528)],800,120,vd,190); toiture([(-1600,-640),(-1600,-1240),(-830,-1240),(-830,-760)],926,7,3)
    bas_toit([(-1248,554),(-924,554),(-880,640),(-736,768),(-736,1526),(-1248,1526)],572,110,vd,170); boite(-990,1080,688,210,470,16,zp,0,6); [boule(-800+R.uniform(-8,8),700+i*42,590,26,1,2) for i in range(4)]; toiture([(-1180,640),(-960,640),(-960,850),(-1180,850)],686,1,5)
    # toits plats : tôles à joints debout, lanterneaux allumés, conduits
    zt=peint('tole du plan',(150,112,92),'planches',(230,96),trait=.34,ecart=.14,aplats=.2,touche=200,coulures=0,pied=0,relief=.8); vc=mat('lanterneau chaud',(200,144,84),.4,0,.17,brosse=.35,sale=0)
    def tole(e,z,feux=(),gaines=()):
        prisme(e,[],z-12,z,pierre2,zt)
        for x,y,l_,p_ in feux: boite(x,y,z,l_+22,p_+22,14,pierre2,0,3); boite(x,y,z+12,l_,p_,8,vc,0,2); [boite(x-l_/2+(k+1)*l_/5,y,z+19,4,p_,3,fer,0,0) for k in range(4)]; lampe(x,y,z+70,1.5,(1,.60,.27),20)
        for p in gaines: tube([(a_,b_,z+16) for a_,b_ in p],14,zp); [boite(*q_,z,54,54,46,zp,0,5) for q_ in(p[0],p[-1])]
    tole(retrait([(-1708,-528),(-1708,-1346),(-720,-1346),(-720,-680),(-856,-540),(-888,-528)],80),934,((-960,-1150,90,150),),(((-1570,-700),(-1400,-700),(-1400,-900)),((-1060,-660),(-900,-760),(-900,-1000))))
    tole(retrait([(-1248,554),(-924,554),(-880,640),(-736,768),(-736,1526),(-1248,1526)],84),692)
    tole([(-1078,-1372),(-752,-1372),(-752,-1950),(-1078,-1950)],1142,((-900,-1560,130,80),),(((-1030,-1880),(-850,-1880),(-850,-1720)),)); tole(retrait([(-2280,-532),(-2416,-680),(-2416,-1356),(-2008,-1356),(-2008,-1088),(-1940,-1044),(-1940,-532)],80),962,((-2210,-1180,90,130),),(((-2300,-800),(-2080,-800),(-2080,-640)),))
    # bibliothèque : terrasse de zinc, verrière éclairée, conduits
    e=[(-1764,-1352),(-784,-1352),(-784,-1990),(-1764,-1990)]; prisme(e,[],684,716,pierre2,zp,para=20,mrebord=pierre2); boite(-1440,-1640,696,420,240,34,pierre2,0,4); vl=mat('verriere du plan',(84,140,150),.4,0,.05,brosse=.3)
    for s in(-1,1): objet('verriere',[(-1640,-1640+s*110,730),(-1240,-1640+s*110,730),(-1240,-1640,790),(-1640,-1640,790)],[(0,1,2,3)],vl); [tube([(-1640+k*50,-1640+s*110,732),(-1640+k*50,-1640,793)],3,fer) for k in range(9)]
    tube([(-1640,-1640,794),(-1240,-1640,794)],5,fer); toiture([(-1160,-1400),(-830,-1400),(-830,-1950),(-1160,-1950)],698,5,8); prisme([(-1764,-1066),(-1060,-1066),(-1060,-1352),(-1764,-1352)],[],684,712,pierre2,zp,para=18,mrebord=pierre2)
    # église : nef et transept sous de longs combles d'ardoise, contreforts, base de la flèche
    for x0,x1,y0,y1,z,h in((184,1008,-2556,-1930,1072,120),(496,892,-2556,-1545,1076,190)):
        xm=(x0+x1)/2; objet('nef',[(x0-14,y0,z),(x1+14,y0,z),(x1+14,y1+14,z),(x0-14,y1+14,z),(xm,y0,z+h),(xm,y1+14,z+h)],[(0,3,5,4),(1,4,5,2),(2,5,3),(0,4,1)],ard); boite(xm,(y0+y1)/2,z+h-6,16,y1-y0,14,pierre2,0,3); [boite(x,y,z-30,34,26,60,gothique,0,3) for x in(x0,x1) for y in np.arange(y0+60,y1,200)]
    tour(690,-1930,1240,[(96,0),(70,30),(30,150),(4,300)],ard,8,False,pi/8)
    # temple : dalle de couverture, attique et chouette rabaissée
    T=[(384,-988),(748,-1344),(1224,-860),(872,-504)]; prisme(T,[],600,652,pierre2,pierre2); g=lambda f:[(803+(x-803)*f,-924+(y+924)*f) for x,y in T]; prisme(g(.93),[],640,664,pierre,peint('dalle du temple',(116,132,132),'pierre',(150,90),trait=.16,coulures=0,pied=0)); prisme(g(.60),[],660,730,pierre2,pierre2); prisme(g(.52),[],728,744,pierre,pierre)
    ho=peint('pierre de la chouette',(132,122,104)); o=fusion('chouette du plan',[(0,0,0,86,98,80),(0,-6,70,66,66,56),(-40,-14,112,16,16,30,-24),(40,-14,112,16,16,30,24),(-80,0,0,30,80,70),(80,0,0,30,80,70),(0,60,60,20,24,30)],ho,8,2); o.matrix_world=Matrix.Translation((803*K,-924*K,800*K))@Matrix.Rotation(pi/4,4,'Z')
    for x,y in T: pinacle(803+(x-803)*.9,-924+(y+924)*.9,664,90)
def reperes():
    """ce qui aide à lire le plan : nez de marches clairs, store et seuil éclairés de la boutique, toits plats bruns, bords de carte habités"""
    nz=mat('nez de marche',(150,152,142),.8,0,.03,brosse=.2,sale=0)
    for x0,x1,y0,y1,n in MARCHES:
        d=1 if y1>y0 else -1; p=(y1-y0)/n; [B(nz,(x0,min(a,a+p*.30),z+4),(x1,max(a,a+p*.30),z+6)) for i in range(n) for a in(y0+p*i,) for z in(max(sol((x0+x1)/2,a+p*.75),sol((x0+x1)/2,a+p)),)]; xm,ym=(x0+x1)/2,(y0+y1)/2; spot(xm,ym-d*60,760,xm,ym,200,26,(1,.90,.72),44+min(20,abs(x1-x0)/14),10)
    ro_,cr_=peint('store rouge du plan',(104,46,40),coulures=0,pied=0,usure=.2),peint('store creme du plan',(150,136,114),coulures=0,pied=0,usure=.2)      # la Curiosity Shop
    for k in range(8): a=1850+k*26; objet('store',[(1268,a,560),(1268,a+26,560),(1172,a+26,510),(1172,a,510),(1172,a+26,498),(1172,a,498)],[(0,1,2,3),(3,2,4,5)],(ro_,cr_)[k%2])
    B(pierre2,(1332,1838,862),(1470,2070,876)); B(vc_,(1352,1858,876),(1450,2050,884)); [B(boisf,(1352,1858+k*48-3,884),(1450,1858+k*48+3,889)) for k in range(5)]; spot(1290,1954,500,1150,1954,260,70,(1,.70,.36),120,10); lampe(1200,1954,640,14,(1,.74,.42),14)
    r=random.Random(9)          # pelouse derrière la grille : elle se perdait dans un aplat
    for x,y,q in((2640,-190,150),(2500,130,120),(2700,60,140),(2660,260,150),(2470,-330,130),(2290,340,95),(2300,-250,80),(2560,-60,70)): couronne(x,y,862+q*.4,q,q*.7,r.randrange(6))
    for _ in range(26): boule(r.uniform(2120,2420),r.uniform(-250,250),866,r.uniform(16,40),.7)
vc_=mat('enseigne du plan',(220,150,80),.5,0,.20,brosse=.3,sale=0)
def ressauts():
    """arêtes claires des toits de l'octogone et de l'horloge, dôme mauve des kiosques : leur forme se lit d'en haut"""
    q=J['bats'][6][0]; cx,cy=-112,1256; g=lambda f,z:[(cx+(x-cx)*f,cy+(y-cy)*f,z) for x,y in q]; ar=peint('arete du plan',(112,122,122),coulures=0,pied=0,usure=.2); z=464
    fil=lambda P,r,m=ar:tube([*P,P[0]],r,m)
    fil(g(1.14,462),11,peint('egout du plan',(96,120,116),coulures=0,pied=0))
    for f,dz in((.93,20),(.73,20),(.53,20),(.36,18)): fil(g(f-.01,z+dz+2),3.6); z+=dz-5
    fil(g(.32,z+37),5); [tube([(*g(1.12,0)[i][:2],474),(*g(.37,0)[i][:2],z+6)],1.5,ar) for i in range(len(q))]
    x,y=372,2062; rc=lambda a,b,z_:[(x+s*a,y+t*b,z_) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]; fil(rc(214,324,1550),6); fil(rc(171,261,1592),5); [tube([p,q_],3.5,ar) for p,q_ in zip(rc(209,318,1550),rc(171,261,1592))]
    dn,ds=mat('dome du plan',(136,94,108),.8,0,.03,brosse=.3,sale=0),mat('dome du plan sud',(136,74,98),.8,0,.12,brosse=.3,sale=0); nk=mat('nervure du plan',(66,44,54),.8,sale=0)
    for x,y,rot in((425,502,.18),(78,-648,.35)):
        d=[(56,-6),(57,3),(52,9),(49,20),(45,34),(36,47),(25,57),(14,63),(8,66)]; d=[(a*1.12,b) for a,b in d]; tour(x,y,286,d,dn if y>0 else ds,42,True,rot)
        for i in range(6): h=rot+pi/3*i; tube([(x+a*math.cos(h),y+a*math.sin(h),286+b+1) for a,b in d],1.8,nk)
        tour(x,y,350,[(15,0),(15,6),(7,14),(2,40)],ar,16)
with plan_seul(): arbre_taille(); toitures(); reperes(); ressauts()
# haie et rochers entre l'octogone et l'horloge (image officielle)
[copie(RO[i%5],x,y,sol(x,y)-4,i*67,q/100,q/100*.6) for i,(x,y,q) in enumerate(((62,1712,52),(126,1690,68),(190,1712,58),(246,1660,44),(304,1560,38)))]; [copie(T2[i%3],62+i*29,1812+(i%2)*8,sol(62+i*29,1800)+24,i*50,.36,.32) for i in range(5)]
# ================================================================== lointain : gratte-ciel art déco dans la brume, cimes cuivrées
def toit_pagode(x,y,z,w,d,h,rel,m,dessous,deb=.32):
    """toit de tuiles à coins relevés : bord large, pente creuse, arêtier"""
    n=8; bord=lambda e,f:[(x+sx*w/2*e if ax else x+(t*2-1)*w/2*e*sx,(y+(t*2-1)*d/2*e*sx*(1 if ax else 0)) if ax else y+sx*d/2*e,z+f(abs(t*2-1))) for ax,sx in((0,-1),(1,1),(0,1),(1,-1)) for t in np.arange(n)/n]
    A=[bord(1+deb,lambda t:rel*t**3),bord(1+deb*.55,lambda t:h*.20+rel*.35*t**3),bord(1.0,lambda t:h*.52+rel*.1*t**3),bord(.72,lambda t:h)]; k=4*n; V=sum(A,[])+[(a,b,c-9) for a,b,c in A[0]]+[(x+(a-x)/(1+deb),y+(b-y)/(1+deb),z+2) for a,b,c in A[0]]
    objet('pagode',V,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(3) for i in range(k)]+[tuple(range(3*k,4*k))],m); objet('pagode dessous',V,[(4*k+i,4*k+(i+1)%k,(i+1)%k,i) for i in range(k)]+[(5*k+i,5*k+(i+1)%k,4*k+(i+1)%k,4*k+i) for i in range(k)],dessous)
    for sx in(-1,1):
        for sy in(-1,1): tube([(x+sx*w/2*(1+deb),y+sy*d/2*(1+deb),z+rel+3),(x+sx*w/2*(1+deb*.55),y+sy*d/2*(1+deb*.55),z+h*.2+rel*.35+3),(x+sx*w/2,y+sy*d/2,z+h*.52+rel*.1+3),(x+sx*w*.36,y+sy*d*.36,z+h+3)],5,dessous)
def lointain():
    r=random.Random(21); bas=peint('loin',(96,88,96),'pierre',(150,260),trait=.10,ecart=.06,usure=0,creux=0,aplats=.12,touche=700,coulures=.18); haut_=mat('cime',(150,98,72),.9,0,.17,brosse=.35,sale=0)
    for m_,(e0,e1),co_ in((bas,(0,.12),(140,118,132)),(haut_,(.07,.30),(236,142,92))):      # lueur saumon qui monte avec la hauteur, le pied se perd dans la brume bleue
        N=_N(m_); b_=N.t.nodes['Principled BSDF']; x_=N.n('ShaderNodeSeparateXYZ'); N.ln(N.n('ShaderNodeNewGeometry').outputs['Position'],x_.inputs[0]); b_.inputs['Emission Color'].default_value=lin(co_)+[1]; N.ln(plage(N,x_.outputs[2],9,30,e0,e1,True),b_.inputs['Emission Strength']); feu_=mat('fen loin',(255,186,126),.5,0,.40,brosse=0)
    def tour_loin(x,y,a,w,h,c,g):
        """gratte-ciel art déco : retraits successifs, pilastres fins, petites fenêtres serrées, cime cuivrée noyée de brume (V020, V027, V043)"""
        u=(math.cos(a),math.sin(a),0); v=(-u[1],u[0],0); bo=lambda m,p,q:L.boite(m,(x,y,0),u,v,(0,0,1),p,q); mo_=g.randrange(4); et=(((1,0,.60),(.88,.60,.78),(.70,.78,.90),(.50,.90,.97),(.30,.97,1)),((1.35,0,.42),(1.05,.42,.86),(.96,.86,.93),(.60,.93,1)),((1.2,0,.55),(1.0,.55,.72),(.62,.72,.95),(.40,.95,1)),((1.1,0,.30),(.95,.30,.92),(.80,.92,.96),(.86,.96,1)))[mo_]
        for f,z0,z1 in et:
            m=haut_ if c and z0>=.40 else bas; bo(m,(-w*f/2,-w*f/2,h*z0),(w*f/2,w*f/2,h*z1)); bo(m,(-w*f/2-8,-w*f/2-8,h*z1-26),(w*f/2+8,w*f/2+8,h*z1))
            for q in(-1,1): [bo(m,(q*w*f*.40-w*f*.07,s*w*f/2-9,h*z0),(q*w*f*.40+w*f*.07,s*w*f/2+9,h*z1+h*.018)) for s in(-1,1)]; [bo(m,(s*w*f/2-9,q*w*f*.40-w*f*.07,h*z0),(s*w*f/2+9,q*w*f*.40+w*f*.07,h*z1+h*.018)) for s in(-1,1)]
        if mo_==3: [bo(haut_ if c else bas,(q*w*.2-w*.12,-w*.14,h),(q*w*.2+w*.12,w*.14,h*(1.02+.02*q))) for q in(-1,1)]
        elif mo_==1: tour(x,y,h,[(w*.27,0),(w*.25,h*.02),(w*.16,h*.045),(w*.05,h*.06),(w*.02,h*.10)],haut_ if c else bas,12,False)
        else: tour(x,y,h*.99,[(w*.15,0),(w*.11,h*.02),(w*.03,h*.045),(3,h*.08)],haut_ if c else bas,8,False)
        d=math.hypot(x,y); q=d/5000; n=max(4,int(w*.62/(30*q)))      # face tournée vers la lane
        for f,z0,z1 in et[:3]:
            for i in range(-n//2,n//2+1):
                t=i*30*q
                if abs(t)>w*f*.33: continue
                for z in np.arange(h*z0+60,h*z1-50,46*q):
                    if z>420 and g.random()<.20 and g.random()<.5: bo(feu_,(-w*f/2-3,t-4.5*q,z),(-w*f/2,t+4.5*q,z+13*q))
    for i in range(96):
        a=r.uniform(0,2*pi); d=r.uniform(5200,8800); tour_loin(d*math.cos(a)*1.1,d*math.sin(a),a,r.uniform(400,720),r.uniform(1500,3000)*(d/5600),r.random()<0,r)
    for a,d,w,h,c in((-7,5200,460,3000,0),(4,5700,640,2700,0),(12,5900,430,3500,0),(-17,4800,520,3300,0),(23,5200,520,2500,0),(38,5400,560,3500,0),(52,5000,620,3800,0),(-29,5300,460,3300,0),(75,5200,480,2900,1),(98,5000,430,2700,0),(118,5400,520,3200,0),(140,5000,460,2900,0),(-52,5000,430,2700,0),(-78,5200,470,2800,0),(168,5400,460,2800,0),(246,5200,470,2700,0),(222,5600,480,3000,0),(262,5200,420,2500,0)): tour_loin(d*math.cos(math.radians(a)),d*math.sin(math.radians(a)),math.radians(a),w,h,c,r)
    for a,d,w,h,c in((-13,3950,620,3300,0),(-4,4300,520,2350,1),(1,4000,430,2700,1),(9,4150,640,3500,0),(17,3900,430,2500,1),(29,4000,600,3300,0),(44,4200,620,3600,0),(64,4100,520,2900,1),(86,4200,600,3100,0),(-34,4000,520,2800,0)): tour_loin(d*math.cos(math.radians(a)),d*math.sin(math.radians(a)),math.radians(a),w,h,c,r)      # V046, V027, V054
    for k in range(150):      # rideaux d'arbres sombres au-delà des bords de la carte
        x=r.uniform(-2700,1700); s_=r.choice((-1,1)); y_,z_,q_=s_*r.uniform(2660,3050),260+r.uniform(60,560),r.uniform(120,210)
        if not(s_<0 and 360-q_*1.5<x<1008+q_*1.5 and y_+q_*1.5>-2560): boule(x,y_,z_,q_,1.1)      # jamais dans la nef de l'église (V079, V081)
    for k in range(18): x=-2700+k*250; [bati([(x,s_*3150),(x+236,s_*3150),(x+236,s_*3420),(x,s_*3420)],260,r.uniform(760,1150),dict(mur=r.choice((gres,gris,brun,sombre)),pierre=moul,allume=.25,travee=118,fen=(60,96),lumiere=creme)) for s_ in(-1,1)]
    # ---- Chinatown, au sud-ouest (V037, V040 à V042) : façades rouge profond, toits de pagode relevés, balcons, rue éclairée dans l'axe
    rg=peint('rouge chinatown',(126,38,34),aplats=.26,coulures=.4); rf=peint('laque rouge',(150,34,30),usure=.6,rayon=2,touche=50); tu=peint('tuile pagode',(40,52,62),'planches',(400,16),trait=.5,usure=.4); q=dict(type=2,contrefort=3,pierre=rf,toit=toit,allume=.42,travee=92,fen=(40,66),etage=112,hcorn=34,corniche=26,lumiere=creme)
    def maison(x0,x1,y0,y1,h,etages=2):
        """immeuble rouge coiffé de toits de pagode étagés, balcons à toits"""
        bati([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],260,h,dict(q,mur=rg)); x,y,w,d=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0; z=h
        for k in range(etages): f=.98-k*.24; toit_pagode(x,y,z+8,w*f,d*f,96,62,tu,rf); z+=96; f2=f*.66; boite(x,y,z,w*f2,d*f2,96,rg,0,2); [boite(x+w*f2*.5,y+t*d*f2,z+16,4,34,60,creme,0,0) for t in(-.33,0,.33)]; [boite(x+t*w*f2,y+d*f2*.5,z+16,34,4,60,creme,0,0) for t in(-.33,0,.33)]; z+=92
        toit_pagode(x,y,z,w*(.98-etages*.24)*1.0,d*(.98-etages*.24),130,80,tu,rf); tour(x,y,z+126,[(20,0),(26,10),(12,30),(16,42),(5,60),(2,120)],rf,10)
        for zz in np.arange(560,h-120,226): toit_pagode(x1+16,y,zz,60,d*.86,34,22,tu,rf,.4); B(rf,(x1,y-d*.40,zz-104),(x1+44,y+d*.40,zz-94)); [B(rf,(x1+38,y+t*d*.8-2,zz-94),(x1+42,y+t*d*.8+2,zz-56)) for t in np.linspace(-.5,.5,9)]
    maison(-3900,-3420,-3750,-3150,900,1)
    # la grande pagode : corps rouge à bannières, jupe de tuiles, terrasse à colonnes et cloche, second toit
    X0,X1,Y0,Y1=-4800,-3850,-2270,-1210; xc,yc=(X0+X1)/2,(Y0+Y1)/2; bati([(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)],260,1960,dict(type=4,mur=rg,pierre=rf,toit=toit,contrefort=2,allume=.45,travee=190,fen=(60,112),etage=220,rez=250,hcorn=60,corniche=50,lumiere=creme))
    toit_pagode(xc,yc,1970,X1-X0,Y1-Y0,190,120,tu,rf,.24); B(gris,(X0+90,Y0+90,2100),(X1-90,Y1-90,2180)); [B(rf,(X1-100,Y0+90+i*100,2180),(X1-90,Y0+104+i*100,2260)) for i in range(9)]; [B(rf,(X0+90+i*96,y_-5,2180),(X0+104+i*96,y_+5,2260)) for i in range(9) for y_ in(Y0+95,Y1-95)]; B(rf,(X1-102,Y0+90,2250),(X1-86,Y1-90,2266)); [B(rf,(X0+90,y_-7,2250),(X1-90,y_+7,2266)) for y_ in(Y0+95,Y1-95)]
    for a_ in(-1,1):
        for b_ in(-1,1): tour(xc+a_*290,yc+b_*330,2180,[(62,0),(62,150),(48,160),(44,640),(60,660)],rf,16); sphere(xc+a_*350,yc+b_*400,2620,34,lum,1.5)
    tour(xc,yc,2350,[(150,0),(140,30),(110,90),(100,240),(60,300),(20,330)],bronze,20); lampe(xc,yc,2300,420,(1,.45,.25),80)
    toit_pagode(xc,yc,2830,820,900,230,130,tu,rf,.30); tour(xc,yc,3040,[(330,0),(310,420)],rg,8,False,pi/8); toit_pagode(xc,yc,3450,560,560,300,150,tu,rf,.4)
    for y_ in(Y0+250,Y1-250): B(rf,(X1,y_-62,1080),(X1+22,y_+62,1900)); B(lum,(X1+22,y_-54,1088),(X1+24,y_-49,1892)); B(lum,(X1+22,y_+49,1088),(X1+24,y_+54,1892)); [B(lum,(X1+22,y_-26,z_),(X1+24,y_+26,z_+9)) or B(lum,(X1+22,y_-4,z_-44),(X1+24,y_+4,z_+34)) or B(lum,(X1+22,y_-30,z_-44),(X1+24,y_+30,z_-36)) for z_ in(1240,1490,1740)]
    toit_pagode(X1+30,yc,560,120,Y1-Y0-40,60,34,tu,rf,.3)
    for y_ in(-2150,-1740,-1330): lampe(X1+240,y_,900,420,(1,.13,.09),120)
    for q_ in((-3500,-3000,800),(-3300,-2400,500)): lampe(*q_,260,(1,.15,.10),100)
    # la rue de Chinatown (V040, V041, V075, vue plongeante) : immeubles rouges accolés à toit plat, échelles de secours, arche, lanternes et câbles
    qr=dict(chaine=.5,type=6,contrefort=0,pierre=rf,toit=toit,lumiere=creme,travee=104,etage=136,rez=140,hcorn=40,corniche=34)
    for x0,x1,y0,y1,h,al in((-3790,-3130,-1150,-760,760,.4),(-3700,-3060,-3120,-2420,1180,.45),(-3060,-2830,-2960,-2560,860,.4),(-3600,-2800,-2480,-1960,800,.35)):
        bati([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],256,h,dict(qr,mur=rg,allume=al)); boite((x0+x1)/2-60,(y0+y1)/2,h-20,120,90,90,sombre,0,3); tour(x1-90,y1-80,h-26,[(10,0),(10,60),(16,64),(16,76),(3,88)],fer,10)
        for z_ in range(380,int(h)-110,136):      # paliers et échelles de fer, face à la carte
            y_=(y0+y1)/2; B(noirm,(x1,y_-90,z_),(x1+40,y_+90,z_+5)); [B(noirm,(x1+37,y_-90,z_+a),(x1+40,y_+90,z_+a+3)) for a in(22,44)]; [B(noirm,(x1+37,y_+b,z_),(x1+40,y_+b+3,z_+46)) for b in range(-90,91,30)]; d=1 if (z_//136)%2 else -1; tube([(x1+22,y_-d*70,z_),(x1+22,y_+d*40,z_+136)],3,noirm); tube([(x1+34,y_-d*70,z_),(x1+34,y_+d*40,z_+136)],3,noirm)
    pf=lambda x,y,z,l,d,h: toit_pagode(x,y,z,l,d,h,h*.6,tu,rf,.35)
    for y_ in(-1880,-1200): boite(-3000,y_,250,70,70,560,rf,0,4); boite(-3000,y_,250,96,96,60,pierre2,0,4)      # arche au-dessus de la rue
    B(rf,(-3030,-1950,640),(-2970,-1130,700)); B(rf,(-3022,-1880,560),(-2978,-1200,590)); [B(lum,(-2969,-1840+k*76,600),(-2967,-1812+k*76,630)) for k in range(9)]; pf(-3000,-1540,706,130,800,60)
    la=mat('lanterne rouge',(255,70,40),.5,0,2.4,brosse=.2)
    for a,b in(((-3130,-1000,690),(-2830,-1950,640)),((-3060,-2500,760),(-2420,-1600,560)),((-3130,-900,620),(-2420,-900,560)),((-2960,-500,600),(-3130,-1100,660))):
        c=lambda t:tuple(a[i]+(b[i]-a[i])*t for i in(0,1))+(a[2]+(b[2]-a[2])*t-90*4*t*(1-t),); tube([c(k/12) for k in range(13)],2.2,noirm)
        for k in range(1,8): x,y,z_=c(k/8); tour(x,y,z_-30,[(4,0),(10,4),(13,11),(10,19),(4,23)],la,12)
    for x,y,z_,p in((-2920,-1700,480,150),(-2960,-900,480,80),(-2900,-2450,520,110)): lampe(x,y,z_,p,(1,.13,.08),60)
    orc=mat('cadre or',(214,156,64),.5,.2,.15,brosse=.2)
    for x1,y_,z0,z1 in((-2799,-2330,420,720),(-2799,-2060,420,720),(-3129,-1080,400,690),(-3129,-830,400,690)):      # bannières rouges à cadre doré
        B(orc,(x1,y_-34,z0),(x1+7,y_+34,z1)); B(rf,(x1+7,y_-28,z0+7),(x1+10,y_+28,z1-7)); [B(orc,(x1+10,y_-15,z_),(x1+12,y_+15,z_+6)) or B(orc,(x1+10,y_-3,z_-26),(x1+12,y_+3,z_+22)) or B(orc,(x1+10,y_-17,z_-28),(x1+12,y_+17,z_-22)) for z_ in np.arange(z0+60,z1-30,80)]
    tb=peint('tuile bleue',(52,84,104),'planches',(400,16),trait=.5,usure=.5)
    for x1,y_,l_ in((-2800,-2220,500),(-3130,-955,370)): toit_pagode(x1+40,y_,392,90,l_,40,26,tb,rf,.25)
    ca_=peint('cabane de toit',(150,168,170),'planches',(420,34),trait=.4,coulures=.4); boite(-3270,-2240,774,230,300,250,ca_,0,3); [boite(-3154,-2240,790+k*29,5,302,24,ca_,0,1.5) for k in range(8)]; boite(-3270,-2240,1024,262,336,12,sarcelle,0,3); boite(-3230,-2150,1036,60,60,86,brique,0,2); lampe(-3020,-2300,1120,44,(.84,.92,1),60); tube([(-2820,-2470,1010),(-2900,-2000,1120),(-3400,-1150,1300)],2.4,noirm)
    # derrière : immeuble-réclame gris, grande tour brune aux rangs de fenêtres, tour à comble bleu au nord de la rue
    B(gris,(-4720,-1160,200),(-4140,-620,980)); B(mat('reclame grise',(104,98,94),.9,brosse=.5),(-4140,-1130,480),(-4132,-650,950))
    brl=peint('tour brune',(104,76,60),'pierre',(180,90),trait=.15,coulures=.3); bati([(-6500,-1560),(-5650,-1560),(-5650,-640),(-6500,-640)],260,3500,dict(type=4,mur=brl,pierre=brl,allume=.40,contrefort=2,travee=150,fen=(56,90),etage=170,lumiere=creme)); bati([(-5600,-3100),(-4900,-3100),(-4900,-2400),(-5600,-2400)],260,2300,dict(type=4,mur=rg,pierre=brl,allume=.38,contrefort=2,travee=140,fen=(56,90),etage=170,lumiere=creme))
    zi=peint('zinc de toit',(104,92,88),aplats=.3,touche=260); e=[(-4640,610),(-2790,480),(-2790,2750),(-4640,2750)]; prisme(e,[],200,700,clair,zi,para=30,mrebord=clair)      # le toit bas de l'immeuble 7 continue au-delà de la carte : conduits et verrière ronde (V040, V041, vue plongeante)
    cd=peint('gaine',(150,146,142),usure=.5,touche=60); [conduit(p,q_,700+q_+8,cd) for p,q_ in((((-4300,860),(-3890,860),(-3890,1180),(-3480,1180)),26),(((-3700,960),(-3240,960),(-3240,1420)),20),(((-4100,1300),(-4100,2000),(-3600,2000)),24),(((-2950,700),(-2950,1300),(-3200,1300),(-3200,1700)),20))]
    [event(x_,y_,700,q_,e_) for x_,y_,q_,e_ in((-4060,1000,0,1.4),(-3500,1400,90,1.5),(-3150,760,0,1.2),(-3080,1560,90,1.2),(-3700,1700,0,1.5),(-2900,1980,0,1.2))]
    tour(-3900,2100,700,[(420,0),(420,40),(380,130),(290,210),(150,262),(20,280)],mat('verriere ronde',(96,60,48),.4,0,.5),24,False)
    e=[(-5800,660),(-4760,660),(-4760,2450),(-5800,2450)]; bati(e,260,2650,dict(type=4,mur=brq,pierre=moul,allume=.36,contrefort=2,travee=175,fen=(56,104),etage=190,lumiere=blafc,rezchaussee='arcades',rez=240,corniche=60,hcorn=70)); mansarde(e,2650,500,110,190,peint('ardoise bleue',(58,82,104),'pierre',(38,30),trait=.22),False)
    bati([(-2970,-700),(-2816,-700),(-2816,-330),(-2970,-330)],256,640,dict(type=6,contrefort=0,mur=sombre,pierre=gris,allume=.35,travee=92,fen=(40,66),etage=110,hcorn=30,rez=120)); boite(-2900,-560,650,60,70,110,sarcelle,0,3); boite(-2893,-515,634,196,414,9,noirm,0,3); boite(-2893,-515,643,222,440,14,sarcelle,0,3); [tour(-2870+k*26,-400,656,[(8,0),(8,50),(12,54),(12,64),(2,72)],fer,10) for k in(0,1)]
    for x0,x1,y0,y1,h,m_,p_ in((-7300,-5900,430,1000,2100,sombre,gris),): bati([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],260,h,dict(type=4,contrefort=2,mur=m_,pierre=p_,allume=.42,travee=130,fen=(48,80),etage=150,hcorn=40,lumiere=creme,rezchaussee='arcades'))
    ch_=mat('chaussee loin',(82,74,72),.9); [B(ch_,a,b) for a,b in(((-9000,-9000,200),(-2776,9000,254)),((-2790,2556,200),(2790,9000,254)),((-2790,-9000,200),(2790,-2556,254)))]
    # la tour HEX JAZZ : fronton en pyramide, panneau peint de danseurs
    X_,Y_=-5790,-470; hx=peint('tour hex',(94,70,64),'pierre',(120,60),trait=.25,coulures=.4); pn=mat('panneau peint',(232,150,66),.5,0,.75,brosse=.45,sale=0); ne=mat('neon',(255,232,180),.5,0,2.6,brosse=0); rn=mat('peint brun',(116,48,30),.6,0,.1,brosse=.3); B(hx,(X_-150,Y_-150,0),(X_+150,Y_+150,1900)); B(hx,(X_-170,Y_-170,1880),(X_+170,Y_+170,1930)); B(hx,(X_-120,Y_-120,1930),(X_+120,Y_+120,2060)); tour(X_,Y_,2060,[(184,0),(150,30),(10,300)],hx,4,False,pi/4); tour(X_,Y_,2350,[(10,0),(4,60),(14,70),(14,90),(2,160)],haut_,8)
    for s in(-1,1): B(hx,(X_+150,Y_+s*132-18,300),(X_+176,Y_+s*132+18,1960)); B(pn,(X_+176,Y_+s*132-5,900),(X_+179,Y_+s*132+5,1880))
    B(pn,(X_+150,Y_-108,760),(X_+162,Y_+108,1860)); texte('HEX',X_+166,Y_,1740,150,ne,90,ep=4,police=SERIF); texte('JAZZ',X_+166,Y_,1590,112,rn,90,ep=4,police=SERIF)
    for y,z,s in((-46,1250,1),(48,1210,-1),(0,960,1)):          # silhouettes peintes
        g=lambda pts,m:objet('danse',[(X_+165,Y_+y+s*a,z+b) for a,b in pts],[tuple(range(len(pts)))],m); g([(18*math.cos(t),140+22*math.sin(t)) for t in np.linspace(0,2*pi,12)[:-1]],rn); g([(-24,120),(24,120),(16,60),(40,-60),(-36,-60),(-14,60)],rn if s>0 else hx); g([(20,116),(70,150),(76,140),(26,96)],rn); g([(-22,116),(-60,70),(-52,62),(-14,98)],rn); g([(24,-60),(40,-140),(28,-142),(8,-60)],rn); g([(-28,-60),(-50,-140),(-38,-142),(-10,-60)],rn)
    lampe(X_+320,Y_,1000,160,(1,.62,.30),60)
    vi=lambda x:float(np.interp(x,(-7600,-6200,-3500),(860,820,300))); pv=peint('viaduc',(150,142,136),coulures=.3); X9=list(range(-7600,-3499,130))          # viaduc à lampadaires qui monte dans l'axe de la rue
    for a_,b_ in zip(X9,X9[1:]):
        L.poly(ch_,[(a_,-150,vi(a_)),(b_,-150,vi(b_)),(b_,90,vi(b_)),(a_,90,vi(a_))],[(0,1,2,3)])
        for y_ in(-150,90): L.poly(pv,[(a_,y_-9,240),(b_,y_-9,240),(b_,y_-9,vi(b_)+40),(a_,y_-9,vi(a_)+40),(a_,y_+9,240),(b_,y_+9,240),(b_,y_+9,vi(b_)+40),(a_,y_+9,vi(a_)+40)],[(0,1,2,3),(4,5,6,7),(2,3,7,6)])
    gll=mat('globe loin',(255,190,150),.4,0,.6,brosse=0)
    for x_ in range(-7400,-3500,840):
        for y_ in(-150,90): z_=vi(x_)+36; boite(x_,y_,z_-8,34,34,40,pv,0,3); tour(x_,y_,z_+30,[(7,0),(4,14),(3.5,120)],fer,8); sphere(x_,y_,z_+162,9,gll)
        lampe(x_,-30,vi(x_)+190,60,(1,.80,.62),30)
    taxi=mat('taxi',(206,150,40),.5)
    for k in range(18):          # voitures, réverbères et devantures de la rue
        x=-3080-k*190; boite(x,(-300,240)[k%2],262,120,56,44,(taxi,gris,sombre)[k%3],0,10); boite(x-10,(-300,240)[k%2],300,64,48,26,noirm,0,8); [boite(x+64,(-300,240)[k%2]+s*18,280,4,9,9,globe,0,0) for s in(-1,1)]
        for y in(-370,330): tour(x-60,y,258,[(8,0),(5,20),(4,190)],fer,8); sphere(x-60,y,460,11,gll)
        if k%3==0: [lampe(x-60,y,430,70,(1,.62,.34),30) for y in(-370,330)]
    p3=peint('acier du pont suspendu',(70,58,58),usure=0,creux=0)          # pont suspendu, à droite de l'enseigne
    for y in(-1500,-330,900):
        for s in(-1,1): B(p3,(-8200+s*70-22,y-26,0),(-8200+s*70+22,y+26,2700))
        for h in(1780,2100,2400,2640): B(p3,(-8270,y-24,h),(-8130,y+24,h+44))
        tour(-8200,y,2700,[(70,0),(60,30),(8,90)],p3,4,False,pi/4)
    for s in(-1,1):
        for a,b in((-1500,-330),(-330,900)): c=lambda t:(-8200+s*70,a+(b-a)*t,1800+(2*t-1)**2*880); tube([c(k/20) for k in range(21)],11,p3); [tube([c(k/20),(-8200+s*70,a+(b-a)*k/20,1720)],4,p3) for k in range(1,20)]
    B(p3,(-8280,-2600,1690),(-8120,2600,1750))
def tour_nord():
    """immeuble d'angle arrondi au nord, tout en fenêtres allumées, et la tour qui le surmonte (vue plongeante de référence, V062)"""
    c0,r0=(-1130,3950),210; ar_=[(c0[0]+r0*math.cos(t),c0[1]+r0*math.sin(t)) for t in np.linspace(-pi*.62,pi*.45,9)]; e=[(-2450,3560),(-1400,3560)]+ar_+[(-1500,4500),(-2450,4500)]; pl=peint('pierre de tour',(128,112,92),'pierre',(150,60),trait=.2,coulures=.35)
    bati(e,260,2150,dict(type=4,mur=pl,pierre=moul,allume=.85,contrefort=2,travee=150,fen=(60,112),etage=190,rez=230,lumiere=creme,corniche=90,hcorn=70)); bati(retrait(e,40),2150,2360,dict(type=4,mur=pl,pierre=moul,allume=.9,contrefort=0,travee=150,fen=(60,90),etage=150,rez=20,lumiere=creme,corniche=30,hcorn=30))
    mv=peint('tour mauve',(120,96,92),aplats=.12); vv=mat('vitrage vert',(60,84,84),.4,0,.06); X_,Y_=-1900,4100; B(mv,(X_-420,Y_-380,2350),(X_+420,Y_+380,5200))
    for i in range(3): B(vv,(X_+420,Y_-300+i*220,2500),(X_+426,Y_-140+i*220,5100)); B(vv,(X_-330+i*240,Y_-386,2500),(X_-160+i*240,Y_-380,5100)); [B(mv,(X_+426,Y_-300+i*220,z),(X_+432,Y_-140+i*220,z+20)) or B(mv,(X_-330+i*240,Y_-392,z),(X_-160+i*240,Y_-386,z+20)) for z in range(2600,5100,150)]
lointain(); tour_nord()
# ================================================================== la nuit vue de haut : lumières qui n'existent que dans cette vue
def nuit_haut():
    """flaques sous les lampadaires, fenêtres et vitrines qui débordent sur le trottoir, lueur rouge de Chinatown, cimes éclairées par endroits (d'après la vue plongeante de référence)"""
    CH,OR_,VE,RO=(1,.46,.15),(1,.52,.18),(.62,1,.62),(1,.12,.07)
    def mur(a,b,p=9,c=CH,pas=190,z=None,out=150):
        """des fenêtres allumées de a vers b (extérieur à droite) : autant de nappes au pied du mur"""
        l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l); w=(u[1],-u[0]); n=max(1,round(l/pas))
        for i in range(n):
            if n>3 and i%4==2: continue      # une vitrine éteinte de temps en temps
            t=(i+.5)*l/n; x,y=a[0]+u[0]*t,a[1]+u[1]*t; s=sol(x+w[0]*90,y+w[1]*90) if z is None else z; spot(x+w[0]*10,y+w[1]*10,s+140,x+w[0]*out,y+w[1]*out,s,p*7*(.75+.5*((i*7)%5)/4),c,104,10)
    # théâtre, pavillon, immeubles du nord et du canal
    mur((-2034,470),(-2034,1500),17); mur((-2660,434),(-2060,434),8); mur((-1250,1500),(-1250,580),12,OR_); mur((-740,800),(-740,1510),10,OR_); mur((-1230,1528),(-750,1528),9,OR_)
    mur((-1580,1966),(-2010,1966),13); mur((-1230,1868),(-940,1868),13); mur((-496,1872),(-740,1872),9); mur((-1560,2366),(-1560,2000),8); mur((-1320,2000),(-1320,2360),8)
    mur((-1690,-528),(-900,-528),9); mur((-720,-690),(-720,-1340),12); mur((-1940,-560),(-1940,-1040),9); mur((-1708,-1050),(-1708,-560),9); mur((-2400,-532),(-1960,-532),9); mur((-724,-1420),(-724,-1960),11)
    mur((1332,2280),(1332,1160),15,OR_,230)      # devantures de la halle
    SANS={(-1480,1480),(-1900,720),(330,1660),(-1840,-300),(1060,-1750),(-300,-2020),(-2500,2060),(-1700,1800),(1020,2300),(1230,700)}
    # lampadaires : une flaque nette à chaque lanterne, et le globe qui la fait
    gl=mat('globe du plan',(255,178,92),.4,0,1.9,brosse=0)
    def bec(x,y,p=60,c=OR_,h=300,ang=136): s=sol(x,y); tour(x,y,s,[(16,0),(14,8),(5,20),(4,h)],fer,8); sphere(x,y,s+h+12,8,gl); spot(x,y,s+h+30,x,y,s,p,c,ang,8); lampe(x,y,s+h+44,2.5,c,8)
    for x,y in((52,-108),(561,-108),(1116,-108),(52,108),(561,108),(1116,108)): s=1 if y>0 else -1; sphere(x,y,600,8,gl); spot(x,y,560,x,y+s*250,140,130,(1,.80,.40),92,8); spot(x,y,575,x,0,430,16,(1,.80,.46),100,8)
    for x,y,c in((-1480,1020,OR_),(-1480,1480,OR_),(-1900,1250,OR_),(-1900,720,OR_),(-1700,1800,OR_),(-1100,1700,OR_),(-560,1700,OR_),(-520,840,OR_),(330,1660,OR_),(350,960,OR_),(700,1700,VE),(1000,1950,VE),(1010,1330,OR_),(1240,1010,OR_),(1020,2300,VE),(1230,700,VE),(-2300,-620,OR_),(-1840,-300,OR_),(-1500,330,OR_),(1080,-1330,VE),(1060,-1750,OR_),(1200,-2100,VE),(-560,-1330,OR_),(80,-1480,OR_),(-300,-2020,OR_),(1500,330,OR_),(1500,-330,OR_),(-2500,2060,OR_),(-560,-2260,OR_)): bec(x,y,235 if c is OR_ else 190,c) if (x,y) not in SANS else spot(x,y,sol(x,y)+330,x,y,sol(x,y),140 if c is OR_ else 120,c,140,24)      # un tiers des flaques sans lanterne : on les prenait pour des pions
    for x,y in((425,502),(78,-648)): [lampe(x+a,y+b,240,7,(1,.86,.5),8) for a,b in((95,0),(-95,0),(0,95),(0,-95))]      # kiosques
    for k in range(8): a=pi/8+k*pi/4; x,y=-110+300*math.cos(a),1256+300*math.sin(a); spot(x,y,400,x+150*math.cos(a),y+150*math.sin(a),260,34,CH,110,8)      # auvent de l'octogone
    spot(590,-720,520,430,-560,140,60,VE,100,12); lampe(803,-924,1100,60,(.55,.85,1),40); spot(40,1660,2300,372,2062,1590,620,(.62,.82,1),62,40); spot(-520,1700,1250,-112,1256,480,620,(.74,.88,1),62,40)      # toits de l'horloge et de l'octogone
    for x,y,z,p,c in((-900,430,620,34,(.35,1,.75)),(-1150,-150,560,30,(.35,.9,1)),(-1750,60,560,34,(.35,.9,.95)),(-2350,60,520,24,(.4,.9,.9)),(-560,-330,560,22,(.4,1,.8)),(-655,0,1250,55,(.6,.95,.9)),(-420,-760,560,26,(.35,1,.7)),(800,700,560,24,(.5,1,.8)),(330,0,640,20,(.6,.95,1))): lampe(x,y,z,p,c,60)      # lueurs froides du parc et du canal
    # Chinatown, au sud-ouest
    for x,y,z,p in((-2620,-700,400,34),(-2560,-1050,400,34),(-2250,-1480,420,30),(-2560,-1900,420,34),(-2700,-1500,420,30)): lampe(x,y,z,p,RO,40)
    # cimes des arbres prises dans une lueur, comme sur la vue plongeante
    for x,y,z,p,c in((1700,2050,1750,150,(.34,1,.66)),(2380,1500,1850,190,(.5,1,.5)),(2300,820,1750,110,(.30,1,.74)),(1950,-950,1800,150,(.30,1,.72)),(2480,-1700,1850,190,(.5,1,.5)),(1800,-2150,1750,110,(.34,1,.7)),(2400,0,1250,60,(.45,1,.6))): lampe(x,y,z,p*.7,c,120)
with plan_seul(): nuit_haut()
# ================================================================== sol, tyrolienne
M_=np.load(f'{ICI}/verte_masques.npz'); terrain([(M_['dalle'],'concrete_floor_worn_001',340,.4),(M_['herbe'],'leafy_grass',160,.34)])
zip_=tyrolienne(); _z=bpy.data.materials['zip'].node_tree.nodes['Principled BSDF'].inputs; _z['Emission Strength'].default_value=2.3; _z['Emission Color'].default_value=lin((74,255,112))+[1]; zip_.data.bevel_depth*=.76      # nette vue de haut, à peine visible depuis le sol comme dans les photos
m=bpy.data.materials['zip']; t=m.node_tree; N=t.nodes.new; so=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL'); a=so.inputs[0].links[0].from_socket; ge,sx,mr,mx,tr=N('ShaderNodeNewGeometry'),N('ShaderNodeSeparateXYZ'),N('ShaderNodeMapRange'),N('ShaderNodeMixShader'),N('ShaderNodeBsdfTransparent')
mr.inputs[1].default_value=.95; mr.inputs[2].default_value=.962; mr.inputs[3].default_value=.012; t.links.new(ge.outputs['Incoming'],sx.inputs[0]); t.links.new(sx.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(a,mx.inputs[2]); t.links.new(mx.outputs[0],so.inputs[0])
