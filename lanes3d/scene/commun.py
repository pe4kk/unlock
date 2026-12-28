"""Moteur commun des lanes en 3D : matières, façades, objets simples, lumière, caméra, rendu.
Unités = celles du jeu (un héros mesure environ 90). x vers l'est, y vers le nord, z vers le haut ; origine = centre de la lane."""
import bpy,json,math,os,random,sys,urllib.request,numpy as np,cv2
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
ICI=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(ICI,'textures'); os.makedirs(TEX,exist_ok=True)
C=16;HX=2784;HY=2560;K=.01; R=random.Random(4); G={}
def init(n):
    """charge les mesures de la lane : g = relief (pas de 16), hi/lo = niveau de la rue / de la partie basse, J = murs, bâtiments, objets"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    J=json.load(open(f'{ICI}/{n}.json')); D=np.load(f'{ICI}/{n}_brut.npz'); H=f'{ICI}/../mesures/{n}.npz'
    G.update(n=n,J=J,D=D,g=D['g'].copy(),cx=J['cx'],hi=J['hi'],lo=J['lo'],H3=np.load(H)['haut'] if os.path.exists(H) else None); return G
def sol(x,y): g=G['g']; h,w=g.shape; return float(g[min(h-1,max(0,int((HY-y)/C))),min(w-1,max(0,int((x+HX)/C)))])
def est_bat(x,y): b=G['D']['bat']; h,w=b.shape; i,j=int((HY-y)/C),int((x+HX)/C); return not(0<=i<h and 0<=j<w) or bool(b[i,j])
def lin(c): return [((v/255)/12.92 if v/255<.04045 else ((v/255+.055)/1.055)**2.4) for v in c]
# ------------------------------------------------------------------ matières
def _get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
def kuwahara(I,r=4):
    """donne un aspect peint : chaque point prend la moyenne du voisinage le plus uni"""
    I=I.astype(np.float32); g=I.mean(2); P=[]; k=(r+1,r+1)
    for dx in(0,r):
        for dy in(0,r):
            a=(r-dx,r-dy); m=cv2.blur(I,k,anchor=a,borderType=cv2.BORDER_REFLECT); mg=cv2.blur(g,k,anchor=a); v=cv2.blur(g*g,k,anchor=a)-mg*mg; P.append((m,v))
    V=np.stack([v for _,v in P]); i=V.argmin(0); return np.take_along_axis(np.stack([m for m,_ in P]),i[None,...,None],0)[0]
def texture(id_,peint=5):
    """texture libre (CC0) de Poly Haven, passée en « peinture » ; gardée dans textures/"""
    f=f'{TEX}/{id_}_{peint}.png'; f2=f'{TEX}/{id_}_nor.jpg'
    if not os.path.exists(f):
        d=json.loads(_get(f'https://api.polyhaven.com/files/{id_}')); k=next(x for x in d if x.lower() in('diffuse','diff','col1','col_01','col_1','albedo','color') or x.lower().startswith(('diff','col'))); I=cv2.imdecode(np.frombuffer(_get(d[k]['1k']['jpg']['url']),np.uint8),1)
        if peint: I=kuwahara(kuwahara(I,peint),max(2,peint-2))
        cv2.imwrite(f,I)
        if 'nor_gl' in d: open(f2,'wb').write(_get(d['nor_gl']['1k']['jpg']['url']))
    return f,(f2 if os.path.exists(f2) else None)
class _N:
    def __init__(s,m): s.t=m.node_tree; s.L=s.t.links
    def n(s,k): return s.t.nodes.new(k)
    def ln(s,a,b): s.L.new(a,b); return b
    def math(s,op,a,b=None,c=None,clamp=False):
        q=s.n('ShaderNodeMath'); q.operation=op; q.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: s.ln(v,q.inputs[i])
        return q.outputs[0]
    def mix(s,f,a,b,op='MIX'):
        q=s.n('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=op
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            elif isinstance(v,(list,tuple)): q.inputs[i].default_value=list(v)[:3]+[1]
            else: s.ln(v,q.inputs[i])
        return q.outputs[2]
def mat(nom,c,rug=.85,met=0,emi=0,tex=None,ech=200,force=.8,nor=.5,brosse=.22,sale=.45,peint=5,vrai=0):
    """matière peinte. c : couleur voulue (0-255). tex : texture Poly Haven, ech : taille d'un motif en unités du jeu, force : contraste de la texture,
    vrai : part de la couleur d'origine de la texture (0 = teintée par c). brosse : taches de peinture. sale : assombrit les creux. emi : lumière propre."""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; c=lin(c)+[1]
    b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; col=c
    pos=N.n('ShaderNodeNewGeometry').outputs['Position']
    if tex:
        f,fn=texture(tex,peint); I=cv2.imread(f)[:,:,::-1].astype(np.float32); moy=[float(v) for v in I.reshape(-1,3).mean(0)]
        mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=[1/(ech*K)]*3; N.ln(pos,mp.inputs[0])
        def im(f,nc=False):
            t=N.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.projection='BOX'; t.projection_blend=.15; N.ln(mp.outputs[0],t.inputs[0])
            if nc: t.image.colorspace_settings.name='Non-Color'
            return t.outputs[0]
        t=im(f); q=N.n('ShaderNodeVectorMath'); q.operation='DIVIDE'; N.ln(t,q.inputs[0]); q.inputs[1].default_value=lin(moy)      # 1 = moyenne
        a=N.mix(force,(1,1,1),q.outputs[0]); col=N.mix(1,a,c,'MULTIPLY')
        if vrai: col=N.mix(vrai,col,t)
        if fn and nor: nm=N.n('ShaderNodeBump'); nm.inputs['Strength'].default_value=nor; nm.inputs['Distance'].default_value=.04; g=N.n('ShaderNodeRGBToBW'); N.ln(t,g.inputs[0]); N.ln(g.outputs[0],nm.inputs['Height']); N.ln(nm.outputs[0],b.inputs['Normal'])
    if brosse:
        tn=N.n('ShaderNodeTexNoise'); mp2=N.n('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(.9,.9,.42); N.ln(pos,mp2.inputs[0]); N.ln(mp2.outputs[0],tn.inputs['Vector']); tn.inputs['Scale'].default_value=.9; tn.inputs['Detail'].default_value=5; tn.inputs['Distortion'].default_value=1.2
        mr=N.n('ShaderNodeMapRange'); mr.inputs[1].default_value=.32; mr.inputs[2].default_value=.68; mr.inputs[3].default_value=1-brosse; mr.inputs[4].default_value=1+brosse; N.ln(tn.outputs[0],mr.inputs[0]); q=N.n('ShaderNodeVectorMath'); q.operation='SCALE'; N.ln(mr.outputs[0],q.inputs['Scale'])
        if isinstance(col,list): q.inputs[0].default_value=col[:3]
        else: N.ln(col,q.inputs[0])
        col=q.outputs[0]
    if sale and not emi:
        ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=.5; f=N.math('POWER',ao.outputs['AO'],1.4); col=N.mix(N.math('MULTIPLY_ADD',f,-sale,sale),col,(.12,.09,.09),'MIX') if not isinstance(col,list) else N.mix(N.math('MULTIPLY_ADD',f,-sale,sale),col,(.12,.09,.09))
    if isinstance(col,list): b.inputs['Base Color'].default_value=col
    else: N.ln(col,b.inputs['Base Color'])
    if emi: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emi
    return m
def verre_allume(nom,c=(255,190,104),emi=2.2):
    """vitre éclairée : plus claire en bas, un store en haut, irrégulière d'une fenêtre à l'autre"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=mat(nom,c,.4,0,emi,brosse=0); N=_N(m); b=N.t.nodes['Principled BSDF']; pos=N.n('ShaderNodeNewGeometry').outputs['Position']; t=N.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.3; t.inputs['Detail'].default_value=3; N.ln(pos,t.inputs['Vector']); N.ln(N.math('MULTIPLY',N.math('POWER',t.outputs[0],1.6),emi*2.6),b.inputs['Emission Strength']); return m
# ------------------------------------------------------------------ géométrie
def objet(nom,V,Fa,m,uv=None,lisse=False):
    me=bpy.data.meshes.new(nom); me.from_pydata([(a*K,b*K,c*K) for a,b,c in V],[],Fa)
    for q in (m if isinstance(m,list) else [m]): me.materials.append(q)
    if uv:
        l=me.uv_layers.new(); k=0
        for f in uv:
            for p in f: l.data[k].uv=p; k+=1
    me.validate(); me.update()
    if lisse: me.shade_smooth()
    o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); return o
class Lot:
    """beaucoup de boîtes et de polygones dans un seul maillage par matière : des milliers de fenêtres restent rapides. Finir par vider()."""
    def __init__(s): s.d={}
    def poly(s,m,pts,faces):
        V,F=s.d.setdefault(m.name,([],[])); k=len(V); V+=pts; F+=[tuple(k+i for i in f) for f in faces]
    def boite(s,m,o,u,v,w,a,b):
        """boîte entre a=(u0,v0,w0) et b=(u1,v1,w1) dans le repère (origine o, axes u v w)"""
        P=[tuple(o[i]+u[i]*x+v[i]*y+w[i]*z for i in range(3)) for z in(a[2],b[2]) for x,y in((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]; s.poly(m,P,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def vider(s,biseau=0):
        for m,(V,F) in s.d.items():
            o=objet('lot '+m,V,F,bpy.data.materials[m])
            import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
            if biseau: q=o.modifiers.new('b','BEVEL'); q.width=biseau*K; q.segments=1; q.limit_method='ANGLE'
        s.d={}
L=Lot()
def aire(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def prisme(ext,trous,z0,z1,mm,mt,nom='p',para=0,mrebord=None):
    """extrude un polygone (avec trous). para : le toit est plus bas que le haut du mur, avec un rebord"""
    bou=[ext if aire(ext)>0 else ext[::-1]]+[t if aire(t)<0 else t[::-1] for t in trous]; V=[];Fa=[];idx=[]
    for b in bou:
        for i in range(len(b)): a,c=b[i],b[(i+1)%len(b)]; k=len(V); V+=[(*a,z0),(*c,z0),(*c,z1),(*a,z1)]; Fa.append((k,k+1,k+2,k+3)); idx.append(0)
    zt=z1-para; tri=tessellate_polygon([[Vector((*p,0)) for p in b] for b in bou]); P=[p for b in bou for p in b]; k=len(V); V+=[(*p,zt) for p in P]
    for t in tri:
        t=list(t); a,b,c=[P[i] for i in t]
        if (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])<0: t=t[::-1]
        Fa.append(tuple(k+i for i in t)); idx.append(1)
    o=objet(nom,V,Fa,[mm,mt])
    for i,f in enumerate(o.data.polygons): f.material_index=idx[i] if i<len(idx) else 1
    if para:
        for b in bou:
            pts=[]
            for i in range(len(b)):
                p,a,c=Vector(b[i]),Vector(b[i-1]),Vector(b[(i+1)%len(b)]); d1=(p-a).normalized(); d2=(c-p).normalized(); nn=Vector((-(d1+d2).y,(d1+d2).x)); nn=nn.normalized() if nn.length>.1 else Vector((-d1.y,d1.x)); pts.append(p+nn*min(26,16/max(.45,nn.dot(Vector((-d1.y,d1.x))))))
            V=[];Fa=[]
            for i in range(len(b)): j=(i+1)%len(b); k=len(V); V+=[(*b[i],z1),(*b[j],z1),(*pts[j],z1),(*pts[i],z1),(*pts[j],zt),(*pts[i],zt)]; Fa+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4,k+5)]
            objet('reb',V,Fa,mrebord or mt)
    return o
def boite(x,y,z,lx,ly,lz,m,rot=0,biseau=4,incl=0):
    """boîte posée en z, centrée en x,y, tournée de rot degrés, inclinée de incl autour de son axe long"""
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot)); V=[]; ci,si=math.cos(math.radians(incl)),math.sin(math.radians(incl))
    for dz in(0,lz):
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): p,q,r=a*lx/2,b*ly/2,dz; p,r=p*ci-r*si,p*si+r*ci; V.append((x+p*c-q*s,y+p*s+q*c,z+r))
    o=objet('b',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    if biseau: q=o.modifiers.new('b','BEVEL'); q.width=min(biseau,lx*.4,ly*.4,lz*.4)*K; q.segments=2
    return o
def cyl(x,y,z,r,hh,m,r2=None,cote=20,rot=0,lisse=True):
    r2=r if r2 is None else r2; V=[(x+rr*math.cos(2*math.pi*i/cote+rot),y+rr*math.sin(2*math.pi*i/cote+rot),zz) for rr,zz in((r,z),(r2,z+hh)) for i in range(cote)]
    o=objet('c',V,[(i,(i+1)%cote,cote+(i+1)%cote,cote+i) for i in range(cote)]+[tuple(range(cote,2*cote)),tuple(range(cote-1,-1,-1))],m)
    if lisse and cote>8:
        for f in o.data.polygons[:cote]: f.use_smooth=True
    return o
def tour(x,y,z,prof,m,cote=24,lisse=True,rot=0,ex=1,ey=1):
    """pièce tournée : prof = [(rayon, hauteur), …] de bas en haut (urnes, colonnes, dômes, lanternes, tonneaux)"""
    V=[(x+ex*r*math.cos(2*math.pi*i/cote+rot),y+ey*r*math.sin(2*math.pi*i/cote+rot),z+h) for r,h in prof for i in range(cote)]; n=len(prof)
    F=[(j*cote+i,j*cote+(i+1)%cote,(j+1)*cote+(i+1)%cote,(j+1)*cote+i) for j in range(n-1) for i in range(cote)]+[tuple(range((n-1)*cote,n*cote)),tuple(range(cote-1,-1,-1))]
    o=objet('tour',V,F,m)
    if lisse:
        for f in o.data.polygons[:-2]: f.use_smooth=True
        q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=math.radians(42)
    return o
def sphere(x,y,z,r,m,sz=1,irr=0,det=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=det,radius=r*K,location=(x*K,y*K,z*K)); o=bpy.context.object; o.scale=(1,1,sz); o.data.materials.append(m)
    if irr:
        for v in o.data.vertices: v.co*=1+R.uniform(-irr,irr)
    o.data.shade_smooth(); return o
def tube(pts,r,m,rs=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r*K; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(p[0]*K,p[1]*K,p[2]*K,1); s.points[i].radius=rs[i] if rs else 1
    c.materials.append(m); o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); return o
def lampe(x,y,z,p,c=(1,.68,.36),r=14):
    l=bpy.data.lights.new('l','POINT'); l.energy=p; l.color=c; l.shadow_soft_size=r*K; o=bpy.data.objects.new('l',l); o.location=(x*K,y*K,z*K); bpy.context.scene.collection.objects.link(o); return o
def spot(x,y,z,tx,ty,tz,p,c=(1,.68,.36),angle=70,r=10):
    """projecteur dirigé vers (tx,ty,tz) : enseigne ou façade éclairée"""
    l=bpy.data.lights.new('s','SPOT'); l.energy=p; l.color=c; l.shadow_soft_size=r*K; l.spot_size=math.radians(angle); l.spot_blend=.8; o=bpy.data.objects.new('s',l); o.location=(x*K,y*K,z*K); o.rotation_euler=(Vector((tx,ty,tz))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def texte(t,x,y,z,taille,m,rot=0,debout=True,ep=3,police=None):
    """texte en relief. debout : contre un mur, lisible quand on regarde dans la direction rot+90 ; sinon couché au sol"""
    c=bpy.data.curves.new('tx','FONT'); c.body=t; c.size=taille*K; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ep*K; c.materials.append(m)
    if police: c.font=bpy.data.fonts.load(police,check_existing=True)
    o=bpy.data.objects.new('tx',c); o.location=(x*K,y*K,z*K); o.rotation_euler=(math.radians(90 if debout else 0),0,math.radians(rot)); bpy.context.scene.collection.objects.link(o); return o
_mod={}
def modele(id_,x,y,z,rot=0,ech=1,teinte=None):
    """modèle libre (CC0) de Poly Haven, importé une fois puis copié. ech=1 : taille réelle (1 m = 52 unités du jeu)"""
    if id_ not in _mod:
        d=f'{TEX}/m_{id_}'; g=f'{d}/{id_}.gltf'
        if not os.path.exists(g):
            f=json.loads(_get(f'https://api.polyhaven.com/files/{id_}'))['gltf']; f=f.get('1k') or f[sorted(f)[0]]; f=f['gltf']; os.makedirs(d,exist_ok=True)
            for p,q in f['include'].items(): os.makedirs(os.path.dirname(f'{d}/{p}'),exist_ok=True); open(f'{d}/{p}','wb').write(_get(q['url']))
            open(g,'wb').write(_get(f['url']))
        av=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); o=[q for q in bpy.data.objects if q not in av]; ms=[q for q in o if q.type=='MESH']; c=bpy.data.collections.new(id_)
        for q in ms:
            w=q.matrix_world.copy(); q.parent=None; q.matrix_world=w
        for q in o:
            for k in list(q.users_collection): k.objects.unlink(q)
            if q in ms: c.objects.link(q)
        _mod[id_]=c
    e=bpy.data.objects.new(id_,None); e.instance_type='COLLECTION'; e.instance_collection=_mod[id_]; e.location=(x*K,y*K,z*K); e.scale=[52*K*ech]*3; e.rotation_euler=(0,0,math.radians(rot)); bpy.context.scene.collection.objects.link(e); return e
# ------------------------------------------------------------------ façades
STYLE=dict(rez=150,etage=132,travee=108,fen=(50,82),cadre=7,saillie=6,corniche=30,hcorn=36,bandeau=True,denticules=True,rezchaussee='fenetres',allume=.35,arc=False,appui=True,pilastres=0,croisillon=(2,2),marge=36,soubassement=26)
def arete(a,b,z0,z1,s):
    """habille un mur de a vers b (extérieur à droite du sens a->b) : soubassement, rez-de-chaussée, fenêtres en relief, bandeaux, corniche"""
    l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); w=(u[1],-u[0],0); v=(0,0,1); o=(a[0],a[1],z0); H=z1-z0; B=lambda m,p,q:L.boite(m,o,u,v,w,p,q); T,V,A=s['pierre'],s['verre'],s['lumiere']; cd,sa=s['cadre'],s['saillie']
    if l<30: return
    if s['soubassement']: B(T,(0,0,0),(l,s['soubassement'],sa+3))
    c,hc=s['corniche'],s['hcorn']
    if c:
        B(T,(-c*.6,H-hc*.45,0),(l+c*.6,H+6,c)); B(T,(-c*.4,H-hc,0),(l+c*.4,H-hc*.45,c*.62)); B(T,(0,H-hc*1.7,0),(l,H-hc*1.35,sa+2))
        if s['denticules']:
            for i in range(int(l/22)): B(T,(i*22+5,H-hc*1.35,0),(i*22+15,H-hc,c*.5))
    n=max(1,int((l-s['marge'])/s['travee'])) if l>s['fen'][0]+30 else 0
    if not n: return
    pas=(l-s['marge'])/n; rez=min(s['rez'],H-hc*2); ne=max(0,int((H-hc*1.8-rez)/s['etage'])); et=(H-hc*1.8-rez)/ne if ne else 0
    if s['bandeau']: B(T,(0,rez-12,0),(l,rez,sa+6))
    if s['pilastres']:
        for i in range(0,n+1,s['pilastres']): x=s['marge']/2+i*pas; B(T,(x-9,s['soubassement'],0),(x+9,H-hc,sa+4))
    def fen(x,y,fw,fh,arc,vit=False,on=None):
        on=R.random()<s['allume'] if on is None else on; m=A if on else V; x0,x1=x-fw/2,x+fw/2; e=3
        B(m,(x0,y,0),(x1,y+fh,1.2)); F=s.get('menuiserie',T)
        for p,q in(((x0-cd,y-2,0),(x0,y+fh,sa)),((x1,y-2,0),(x1+cd,y+fh,sa))): B(T,p,q)
        if arc:
            k=8; P=[(x+fw/2*math.cos(math.pi*i/k),y+fh+fw/2*math.sin(math.pi*i/k)) for i in range(k+1)]; pt=lambda p,d:tuple(o[j]+u[j]*p[0]+v[j]*p[1]+w[j]*d for j in range(3)); L.poly(m,[pt(p,1.2) for p in P],[tuple(range(k+1))])
            Q=[(x+(fw/2+cd)*math.cos(math.pi*i/k),y+fh+(fw/2+cd)*math.sin(math.pi*i/k)) for i in range(k+1)]
            for i in range(k): L.poly(T,[pt(P[i],0),pt(P[i+1],0),pt(Q[i+1],0),pt(Q[i],0),pt(P[i],sa),pt(P[i+1],sa),pt(Q[i+1],sa),pt(Q[i],sa)],[(4,5,6,7),(0,1,5,4),(2,3,7,6)])
        else: B(T,(x0-cd-2,y+fh,0),(x1+cd+2,y+fh+cd*1.3,sa+2))
        if s['appui']: B(T,(x0-cd-4,y-cd-1,0),(x1+cd+4,y,sa+5))
        cx_,cy_=s['croisillon'] if not vit else (max(2,int(fw/34)),1)
        for i in range(1,cx_): q=x0+fw*i/cx_; B(F,(q-1.6,y,0),(q+1.6,y+fh,2.6))
        for i in range(1,cy_): q=y+fh*i/cy_; B(F,(x0,q-1.8,0),(x1,q+1.8,3))
        if vit: B(F,(x0,y,0),(x1,y+4,3)); B(F,(x0,y+fh*.76,0),(x1,y+fh*.76+5,4))
    fw,fh=s['fen']
    for i in range(n):
        x=s['marge']/2+(i+.5)*pas
        for e in range(ne):
            h_=min(fh,et-34); fen(x,rez+e*et+(et-h_)*.45,min(fw,pas-24),h_-(fw/2 if s['arc'] and e==ne-1 else 0),s['arc'] and e==ne-1)
        g=s['rezchaussee']
        if g=='fenetres': fen(x,s['soubassement']+22,min(fw,pas-24),min(fh,rez-80),False)
        elif g=='vitrines': fen(x,s['soubassement']+6,pas-22,rez-62,False,True,R.random()<.75); B(s.get('enseigne',T),(x-pas/2+4,rez-38,0),(x+pas/2-4,rez-14,sa+8))
        elif g=='arcades': fen(x,s['soubassement'],min(pas-30,84),rez-90,True)
def immeuble(ext,trous,z0,zt,s,para=26,mini=60,saute=None):
    """bâtiment complet : murs + habillage de chaque côté visible. s : réglages de STYLE à changer (mur, toit, pierre, verre, lumiere obligatoires).
    saute(milieu_x, milieu_y, longueur) -> True pour laisser un côté nu"""
    s={**STYLE,**s}; prisme(ext,trous,min(z0,G['lo'])-60,zt,s['mur'],s['toit'],para=para,mrebord=s['pierre'])
    for k,b in enumerate([ext]+list(trous)):
        b=b if (aire(b)>0)==(k==0) else b[::-1]
        for i in range(len(b)):
            p,q=b[i],b[(i+1)%len(b)]; l=math.dist(p,q)
            if l<mini: continue
            mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2; w=((q[1]-p[1])/l,-(q[0]-p[0])/l)
            if abs(mx)>HX-30 and abs(w[0])>.9 or abs(my)>HY-30 and abs(w[1])>.9 or (saute and saute(mx,my,l)): continue
            z=sol(mx+w[0]*44,my+w[1]*44); arete(p,q,min(z,zt-120),zt,s)
def bbox(p): X=[q[0] for q in p];Y=[q[1] for q in p]; return min(X),max(X),min(Y),max(Y)
def dedans(x,y,p):
    r=False
    for i in range(len(p)):
        (a,b),(c,d)=p[i-1],p[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def hauteur_toit(e,defaut):
    """hauteur du toit d'après les positions des joueurs qui y montent, sinon defaut"""
    if G['H3'] is None: return defaut
    x0,x1,y0,y1=bbox(e); q=G['H3'][max(0,int((HY-y1)/C)):int((HY-y0)/C)+1,max(0,int((x0+HX)/C)):int((x1+HX)/C)+1]; q=q[np.isfinite(q)&(q>G['hi']+90)] if np.size(q) else np.array([]); return float(np.median(q)) if q.size>45 else defaut
# ------------------------------------------------------------------ sol
def terrain(details=(),rug=.9):
    """le relief mesuré, couvert du sol peint <lane>_sol.png (2 unités par pixel).
    details : [(masque ou None, texture, ech, force)] ; masque = tableau numpy de la taille du sol peint, 0 à 1, où la texture s'applique"""
    n,g=G['n'],G['g']; h,w=g.shape; m=bpy.data.materials.new('sol'); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rug
    uv=N.n('ShaderNodeUVMap').outputs[0]
    def im(I,nc=False): t=N.n('ShaderNodeTexImage'); t.image=I; N.ln(uv,t.inputs[0]); t.extension='EXTEND'; 
    ti=N.n('ShaderNodeTexImage'); ti.image=bpy.data.images.load(f'{ICI}/{n}_sol.png'); N.ln(uv,ti.inputs[0]); col=ti.outputs[0]; pos=N.n('ShaderNodeNewGeometry').outputs['Position']; haut=None
    for k,(M,tex,ech,force) in enumerate(details):
        f,_=texture(tex); I=cv2.imread(f)[:,:,::-1].astype(np.float32); moy=[float(v) for v in I.reshape(-1,3).mean(0)]; mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=[1/(ech*K)]*3; mp.inputs['Rotation'].default_value=(0,0,0); N.ln(pos,mp.inputs[0])
        t=N.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.projection='BOX'; t.projection_blend=.2; N.ln(mp.outputs[0],t.inputs[0]); q=N.n('ShaderNodeVectorMath'); q.operation='DIVIDE'; N.ln(t.outputs[0],q.inputs[0]); q.inputs[1].default_value=lin(moy)
        fac=force
        if M is not None:
            p=f'{TEX}/masque_{n}_{k}.png'; cv2.imwrite(p,(np.clip(M,0,1)*255).astype(np.uint8)); ma=N.n('ShaderNodeTexImage'); ma.image=bpy.data.images.load(p); ma.image.colorspace_settings.name='Non-Color'; N.ln(uv,ma.inputs[0]); fac=N.math('MULTIPLY',ma.outputs[0],force)
        col=N.mix(fac,col,N.mix(1,col,q.outputs[0],'MULTIPLY')); bw=N.n('ShaderNodeRGBToBW'); N.ln(q.outputs[0],bw.inputs[0]); e=N.math('MULTIPLY',bw.outputs[0],fac); haut=e if haut is None else N.math('ADD',haut,e)
    N.ln(col,b.inputs['Base Color']); bu=N.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.05
    if haut is None: hh=N.n('ShaderNodeRGBToBW'); N.ln(col,hh.inputs[0]); haut=hh.outputs[0]
    N.ln(haut,bu.inputs['Height']); N.ln(bu.outputs[0],b.inputs['Normal'])
    V=[(i*C-HX+8,HY-j*C-8,float(g[j,i])) for j in range(h) for i in range(w)]; o=objet('sol',V,[(j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1) for j in range(h-1) for i in range(w-1)],m,lisse=True); l=o.data.uv_layers.new(); co=np.array([v.co[:2] for v in o.data.vertices])/K; ix=np.zeros(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',ix); l.data.foreach_set('uv',np.stack([(co[ix,0]+HX)/(2*HX),(co[ix,1]+HY)/(2*HY)],1).ravel()); return o
def tyrolienne(z=None):
    E=json.load(open(f'{ICI}/../mesures/carte.json')); co,k={'bleue':((90,200,255),0),'verte':((120,255,130),1),'jaune':((255,214,70),2)}[G['n']]; Z=E['zipline_paths'][k]; pt=[[a+b for a,b in zip(Z['origin'],p)] for p in Z['P0_points']]; pt=[(p[0]-G['cx'],p[1],p[2]) for p in pt if abs(p[1])<3600]; fin=[]
    for i in range(len(pt)-1):
        p=[pt[max(0,i-1)],pt[i],pt[i+1],pt[min(len(pt)-1,i+2)]]
        for j in range(8): t=j/8; fin.append(tuple(.5*(2*p[1][c]+(p[2][c]-p[0][c])*t+(2*p[0][c]-5*p[1][c]+4*p[2][c]-p[3][c])*t*t+(3*p[1][c]-p[0][c]-3*p[2][c]+p[3][c])*t**3) for c in range(3)))
    return tube(fin,3.2,mat('zip',co,.4,0,3,brosse=0))
# ------------------------------------------------------------------ ciel, horizon, lumière
AMB=dict(ciel_bas=(196,140,120),ciel_haut=(30,40,78),ambiance=(70,82,120),force_ambiance=.55,soleil=(255,190,150),force_soleil=.5,angle_soleil=(62,-40),brume=(112,92,104),dist_brume=5200,expo=.6,contraste=1.0,saturation=1.0,expo_haut=1.0,soleil_haut=2.0,ambiance_haut=.9)
def horizon(m_mur,m_lum,n=70,r0=4300,r1=9000,graine=3):
    """silhouettes de la ville au loin, tout autour"""
    q=random.Random(graine)
    for i in range(n):
        a=q.uniform(0,6.283); r=q.uniform(r0,r1); x,y=r*math.cos(a),r*math.sin(a); lx,ly,h=q.uniform(300,700),q.uniform(300,700),q.uniform(900,2600)*(.7+.5*(r-r0)/(r1-r0)); b=random.Random(i)
        for k,(f,dz) in enumerate(((1,.62),(.72,.86),(.42,1))): L.boite(m_mur,(x,y,0),(1,0,0),(0,1,0),(0,0,1),(-lx*f/2,-ly*f/2,0),(lx*f/2,ly*f/2,h*dz))
        for _ in range(26):
            s=b.choice((-1,1)); z=b.uniform(300,h*.6); t=b.uniform(-.45,.45)
            if b.random()<.5: L.boite(m_lum,(x+t*lx,y+s*ly/2,z),(1,0,0),(0,1,0),(0,0,1),(-14,-3,0),(14,3,40))
            else: L.boite(m_lum,(x+s*lx/2,y+t*ly,z),(1,0,0),(0,1,0),(0,0,1),(-3,-14,0),(3,14,40))
_l={}
def lumiere(haut):
    S=bpy.context.scene; A=AMB
    if 'w' not in _l:
        W=bpy.data.worlds.new('w'); W.use_nodes=True; S.world=W; t=W.node_tree; bg=t.nodes['Background']; b2=t.nodes.new('ShaderNodeBackground'); mx=t.nodes.new('ShaderNodeMixShader'); lp=t.nodes.new('ShaderNodeLightPath'); gc=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); cr=t.nodes.new('ShaderNodeValToRGB'); inv=t.nodes.new('ShaderNodeMath'); inv.operation='MULTIPLY'; inv.inputs[1].default_value=-1
        t.links.new(gc.outputs['Incoming'],sx.inputs[0]); t.links.new(sx.outputs[2],inv.inputs[0]); t.links.new(inv.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=lin(A['ciel_bas'])+[1]; e[1].color=lin(A['ciel_haut'])+[1]; e[1].position=.55
        t.links.new(cr.outputs[0],b2.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(bg.outputs[0],mx.inputs[1]); t.links.new(b2.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],t.nodes['World Output'].inputs[0]); bg.inputs[0].default_value=lin(A['ambiance'])+[1]
        s=bpy.data.lights.new('soleil','SUN'); s.angle=.06; s.color=lin(A['soleil']); o=bpy.data.objects.new('soleil',s); S.collection.objects.link(o); cam=bpy.data.cameras.new('c'); cam.clip_end=2000; c=bpy.data.objects.new('c',cam); S.collection.objects.link(c); S.camera=c; _l.update(w=bg,s=s,so=o,c=c)
    _l['w'].inputs[1].default_value=A['ambiance_haut'] if haut else A['force_ambiance']; _l['s'].energy=A['soleil_haut'] if haut else A['force_soleil']; _l['so'].rotation_euler=(math.radians(38),math.radians(-24),0) if haut else (math.radians(A['angle_soleil'][0]),0,math.radians(A['angle_soleil'][1]))
def pose(v):
    """caméra « épaule » du jeu : v = dict(x,y,dir, z=sol du joueur, pitch, fov, recul, cote, haut). Même position que la photo"""
    q=math.radians(v['dir']); d=(math.cos(q),math.sin(q)); z=v.get('z'); z=sol(v['x'],v['y']) if z is None else z; re,co=v.get('recul',110),v.get('cote',26); p=(v['x']-d[0]*re+d[1]*co,v['y']-d[1]*re-d[0]*co,z+v.get('haut',104)); a=math.radians(v.get('pitch',-3)); t=(p[0]+d[0]*math.cos(a)*100,p[1]+d[1]*math.cos(a)*100,p[2]+math.sin(a)*100); return p,t,v.get('fov',88)
def rendre(vue,sortie,larg=800,ech=24):
    """vue : 'haut' ou un dict de pose(). Écrit un PNG fini (brume, halo, étalonnage)"""
    S=bpy.context.scene; haut=vue=='haut'; lumiere(haut); o=_l['c']; cam=o.data
    if haut: AL=9600; o.location=(0,0,(G['hi']+AL)*K); o.rotation_euler=(0,0,0); cam.sensor_width=36; cam.lens=36*AL/(2*2688); S.render.resolution_x=larg; S.render.resolution_y=round(larg*2368/2688)
    else: p,t,f=pose(vue); o.location=[a*K for a in p]; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=18/math.tan(math.radians(f)/2); S.render.resolution_x=larg; S.render.resolution_y=round(larg*9/16)
    S.render.engine='CYCLES'; y=S.cycles; y.device='CPU'; y.samples=ech; y.use_denoising=True; y.max_bounces=4; y.diffuse_bounces=2; y.glossy_bounces=2; y.transmission_bounces=2; y.use_adaptive_sampling=True; y.adaptive_threshold=.04; y.sample_clamp_indirect=3; y.sample_clamp_direct=12; y.use_light_tree=True; S.render.use_persistent_data=True
    if os.environ.get('FILS'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['FILS'])
    bpy.context.view_layer.use_pass_z=True; S.view_settings.view_transform='Standard'; S.render.image_settings.media_type='MULTI_LAYER_IMAGE'; S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'; tmp=sortie[:-4]+'.exr'; S.render.filepath=tmp; bpy.ops.render.render(write_still=True)
    import OpenEXR; f=OpenEXR.File(tmp); ca=f.channels(); I=None;Z=None
    for k,v in ca.items():
        if 'ombined' in k and I is None: I=np.array(v.pixels)[...,:3].astype(np.float32)
        if ('Depth' in k or k.endswith('.Z')) and Z is None: Z=np.array(v.pixels).astype(np.float32); Z=Z if Z.ndim==2 else Z[...,0]
    os.remove(tmp); cv2.imwrite(sortie,etalonner(I,Z,haut)[:,:,::-1])
def etalonner(I,Z,haut):
    A=AMB
    if not haut and Z is not None and A['dist_brume']:
        d=np.clip(Z,0,400)/K; f=(1-np.exp(-(d/A['dist_brume'])**1.3))*.92; f=np.where(Z>1500,.0,f)[...,None]; I=I*(1-f)+np.float32(lin(A['brume']))*f
    I=I*2**(A['expo_haut'] if haut else A['expo']); hal=np.maximum(I-1.0,0); hal=np.minimum(hal,6); s=I.shape[1]/800
    I=I+.32*cv2.GaussianBlur(hal,(0,0),5*s)+.20*cv2.GaussianBlur(hal,(0,0),22*s)
    I=np.clip((I*(2.51*I+.03))/(I*(2.43*I+.59)+.14),0,1)**(1/2.2)   # courbe douce de type film
    g=I.mean(2,keepdims=True); I=np.clip(g+(I-g)*A['saturation'],0,1); I=np.clip((I-.45)*A['contraste']+.45,0,1); return (I*255).astype(np.uint8)
