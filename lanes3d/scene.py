"""Les trois lanes de Deadlock en 3D (carte « City Never Sleeps »), montées et rendues par Blender. Voir LISEZMOI.md.

    python scene.py <jaune|bleue|verte> <largeur> <finesse> <image.png> [x,y,z,vers_x,vers_y,vers_z,focale]
"""
import bpy,json,sys,os,math,random,numpy as np,cv2
DEPART=os.getcwd(); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
n=sys.argv[1]; LARG=int(sys.argv[2]); ECH=int(sys.argv[3]); SORTIE=os.path.join(DEPART,sys.argv[4]); VUE=sys.argv[5] if len(sys.argv)>5 else 'haut'
J=json.load(open(f'mesures/{n}.json')); D=np.load(f'mesures/{n}.npz'); H3=D['haut']
C=16;HX=2784;HY=2560;K=.01; cx,hi,lo=J['cx'],J['hi'],J['lo']; R=random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
g=D['g']; h,w=g.shape
def sol(x,y): return float(g[min(h-1,max(0,int((HY-y)/C))),min(w-1,max(0,int((x+HX)/C)))])
# ---------------- matières
def mat(nom,c,rug=.85,met=0,emi=0,bruit=0,ech=.6):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    c=[((v/255)/12.92 if v/255<.04045 else ((v/255+.055)/1.055)**2.4) for v in c]+[1]
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met
    if emi: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emi
    if bruit:
        N=t.nodes.new('ShaderNodeTexNoise'); N.inputs['Scale'].default_value=ech; N.inputs['Detail'].default_value=6; co=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(co.outputs['Position'],N.inputs['Vector'])
        x=t.nodes.new('ShaderNodeMapRange'); x.inputs[1].default_value=.3; x.inputs[2].default_value=.7; x.inputs[3].default_value=1-bruit; x.inputs[4].default_value=1+bruit; t.links.new(N.outputs['Fac'],x.inputs[0])
        v=t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=c[:3]; t.links.new(x.outputs[0],v.inputs['Scale']); t.links.new(v.outputs[0],b.inputs['Base Color'])
    return m
def facade(nom,mur,fen=(255,196,110),pas=(92,118),taux=.42):
    m=bpy.data.materials.new(nom); m.use_nodes=True; t=m.node_tree; L=t.links; b=t.nodes['Principled BSDF']; N=lambda k:t.nodes.new(k)
    lin=lambda c:[((v/255)/12.92 if v/255<.04045 else ((v/255+.055)/1.055)**2.4) for v in c]
    uv=N('ShaderNodeUVMap'); sp=N('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
    def M(op,a,bb=None,cc=None):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,bb,cc)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    u=M('DIVIDE',sp.outputs[0],pas[0]*K); v=M('DIVIDE',sp.outputs[1],pas[1]*K); fu,fv=M('FRACT',u),M('FRACT',v)
    dans=lambda f,a,z:M('MULTIPLY',M('GREATER_THAN',f,a),M('LESS_THAN',f,z))
    fe=M('MULTIPLY',dans(fu,.24,.76),dans(fv,.24,.8)); cad=M('MULTIPLY',dans(fu,.18,.82),dans(fv,.17,.86))
    cr=M('MULTIPLY',M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fu,.5)),.022),M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fv,.54)),.02)); fe=M('MULTIPLY',fe,cr)
    cell=N('ShaderNodeCombineXYZ'); L.new(M('FLOOR',u),cell.inputs[0]); L.new(M('FLOOR',v),cell.inputs[1]); oi=N('ShaderNodeObjectInfo'); L.new(oi.outputs['Random'],cell.inputs[2]); wn=N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'; L.new(cell.outputs[0],wn.inputs[0]); al=M('LESS_THAN',wn.outputs[0],taux)
    br=N('ShaderNodeTexBrick'); L.new(uv.outputs[0],br.inputs['Vector']); br.inputs['Scale'].default_value=2.2; br.inputs['Color1'].default_value=lin(mur)+[1]; br.inputs['Color2'].default_value=lin([x*.82 for x in mur])+[1]; br.inputs['Mortar'].default_value=lin([x*.66 for x in mur])+[1]; br.inputs['Mortar Size'].default_value=.015
    def mix(f,a,bb):
        q=N('ShaderNodeMix'); q.data_type='RGBA'; L.new(f,q.inputs[0]); 
        for i,vv in((6,a),(7,bb)):
            if isinstance(vv,list): q.inputs[i].default_value=vv
            else: L.new(vv,q.inputs[i])
        return q.outputs[2]
    ban=M('LESS_THAN',fv,.05); c=mix(ban,br.outputs[0],lin([min(255,x*1.3) for x in mur])+[1]); c=mix(cad,c,lin([min(255,x*1.25+10) for x in mur])+[1]); c=mix(fe,c,lin((40,46,62))+[1]); L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
    b.inputs['Emission Color'].default_value=lin(fen)+[1]; L.new(M('MULTIPLY',M('MULTIPLY',fe,al),2.6),b.inputs['Emission Strength']); return m
def objet(nom,V,Fa,m,uv=None,lisse=False):
    me=bpy.data.meshes.new(nom); me.from_pydata([(a*K,b*K,c*K) for a,b,c in V],[],Fa); 
    for q in (m if isinstance(m,list) else [m]): me.materials.append(q)
    if uv:
        l=me.uv_layers.new(); k=0
        for f in uv:
            for p in f: l.data[k].uv=(p[0]*K,p[1]*K); k+=1
    me.validate(); me.update()
    if lisse: me.shade_smooth()
    o=bpy.data.objects.new(nom,me); S.collection.objects.link(o); return o
def prisme(ext,trous,z0,z1,mm,mt,nom='p',para=0):
    ar=lambda p:sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
    bou=[ext if ar(ext)>0 else ext[::-1]]+[t if ar(t)<0 else t[::-1] for t in trous]
    V=[];Fa=[];U=[];idx=[]
    for b in bou:
        q=len(b); u=0
        for i in range(q):
            a,c=b[i],b[(i+1)%q]; l=math.dist(a,c); k=len(V); V+=[(*a,z0),(*c,z0),(*c,z1),(*a,z1)]; Fa.append((k,k+1,k+2,k+3)); U.append([(u,0),(u+l,0),(u+l,z1-z0),(u,z1-z0)]); u+=l; idx.append(0)
    zt=z1-para; tri=tessellate_polygon([[Vector((*p,0)) for p in b] for b in bou]); P=[p for b in bou for p in b]; k=len(V); V+=[(*p,zt) for p in P]
    for t in tri:
        t=list(t); a,b,c=[P[i] for i in t]
        if (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])<0: t=t[::-1]
        Fa.append(tuple(k+i for i in t)); U.append([P[i] for i in t]); idx.append(1)
    o=objet(nom,V,Fa,[mm,mt],U)
    for i,f in enumerate(o.data.polygons): f.material_index=idx[i] if i<len(idx) else 1
    if para:   # l'acrotère : un rebord épais autour du toit
        for b in bou:
            pts=[]
            for i in range(len(b)):
                p,a,c=Vector(b[i]),Vector(b[i-1]),Vector(b[(i+1)%len(b)]); d1=(p-a).normalized(); d2=(c-p).normalized(); nn=Vector((-(d1+d2).y,(d1+d2).x)); nn=nn.normalized() if nn.length>.1 else Vector((-d1.y,d1.x)); pts.append(p+nn*min(26,16/max(.45,nn.dot(Vector((-d1.y,d1.x))))))
            V=[];Fa=[]
            for i in range(len(b)):
                j=(i+1)%len(b); k=len(V); V+=[(*b[i],z1),(*b[j],z1),(*pts[j],z1),(*pts[i],z1),(*pts[j],zt),(*pts[i],zt)]; Fa+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4,k+5)]
            objet('reb',V,Fa,mat('rebord',(150,140,132) if n!='verte' else (150,152,138)))
    return o
def boite(x,y,z,lx,ly,lz,m,rot=0,biseau=4,nom='b'):
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot)); V=[]
    for dz in(0,lz):
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): p,q=a*lx/2,b*ly/2; V.append((x+p*c-q*s,y+p*s+q*c,z+dz))
    o=objet(nom,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    if biseau: q=o.modifiers.new('b','BEVEL'); q.width=biseau*K; q.segments=2
    return o
def cyl(x,y,z,r,hh,m,r2=None,cote=20,lisse=True,rot=0):
    r2=r if r2 is None else r2; V=[(x+rr*math.cos(2*math.pi*i/cote+rot),y+rr*math.sin(2*math.pi*i/cote+rot),zz) for rr,zz in((r,z),(r2,z+hh)) for i in range(cote)]
    F=[(i,(i+1)%cote,cote+(i+1)%cote,cote+i) for i in range(cote)]+[tuple(range(cote,2*cote)),tuple(range(cote-1,-1,-1))]; o=objet('c',V,F,m)
    if lisse and cote>8: 
        for f in o.data.polygons[:cote]: f.use_smooth=True
    return o
def sphere(x,y,z,r,m,sz=1,irr=0,det=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=det,radius=r*K,location=(x*K,y*K,z*K)); o=bpy.context.object; o.scale=(1,1,sz); o.data.materials.append(m)
    if irr:
        for v in o.data.vertices: v.co*=1+R.uniform(-irr,irr)
    o.data.shade_smooth(); return o
def tube(pts,r,m,emi=False,rs=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r*K; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(p[0]*K,p[1]*K,p[2]*K,1); s.points[i].radius=rs[i] if rs else 1
    c.materials.append(m); o=bpy.data.objects.new('t',c); S.collection.objects.link(o); return o
def lampe(x,y,z,p,c=(1,.68,.36),r=20):
    l=bpy.data.lights.new('l','POINT'); l.energy=p; l.color=c; l.shadow_soft_size=r*K; o=bpy.data.objects.new('l',l); o.location=(x*K,y*K,z*K); S.collection.objects.link(o)
def texte(t,x,y,z,taille,m,rot=0,incl=0,ep=3):
    c=bpy.data.curves.new('tx','FONT'); c.body=t; c.size=taille*K; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ep*K; c.materials.append(m); o=bpy.data.objects.new('tx',c); o.location=(x*K,y*K,z*K); o.rotation_euler=(math.radians(incl),0,math.radians(rot)); S.collection.objects.link(o); return o
# ---------------- couleurs de la lane
if n=='bleue': MUR=[(126,76,68),(108,104,112),(92,96,122),(142,112,98),(98,70,74)]; TOIT=(82,82,96); PIE=(140,132,134)
elif n=='jaune': MUR=[(132,88,62),(116,82,64),(146,110,82),(108,86,72)]; TOIT=(96,82,72); PIE=(128,96,70)
else: MUR=[(118,124,112),(132,92,76),(102,112,104),(142,134,118)]; TOIT=(84,94,90); PIE=(150,152,138)
FA=[facade(f'f{i}',c) for i,c in enumerate(MUR)]; toit=mat('toit',TOIT,.95,0,0,.28,1.4); pierre=mat('pierre',PIE,.85,0,0,.2,1.1); bois=mat('bois',(150,108,70),.8,0,0,.25,2); boisf=mat('boisf',(98,70,48),.85,0,0,.25,2); fer=mat('fer',(58,60,68),.5,.6); noirm=mat('noirm',(34,36,42),.6); vitre=mat('vitre',(60,80,100),.15); blanc=mat('blanc',(214,212,204),.55); lum=mat('lum',(255,206,130),.5,0,9); feu=mat('feuille',(74,112,58),.9,0,0,.35,2.5); feu2=mat('feuille2',(98,128,60),.9,0,0,.35,2.5); piece=mat('mur int',(176,152,126),.85,0,0,.12,1)
# ---------------- sol
im=bpy.data.images.load(os.getcwd()+f'/mesures/{n}-sol.webp'); m=bpy.data.materials.new('sol'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.88; ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im; t.links.new(ti.outputs[0],b.inputs['Base Color'])
bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.05; t.links.new(ti.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
V=[(i*C-HX+8,HY-j*C-8,float(g[j,i])) for j in range(h) for i in range(w)]; Fa=[(j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1) for j in range(h-1) for i in range(w-1)]
o=objet('sol',V,Fa,m,lisse=True); l=o.data.uv_layers.new(); co=np.array([v.co[:2] for v in o.data.vertices])/K; ix=np.zeros(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',ix); l.data.foreach_set('uv',np.stack([(co[ix,0]+HX)/(2*HX),(co[ix,1]+HY)/(2*HY)],1).ravel())
# ---------------- bâtiments
def dedans(x,y,p):
    r=False
    for i in range(len(p)):
        (a,b),(c,d)=p[i-1],p[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def bbox(p): X=[q[0] for q in p];Y=[q[1] for q in p]; return min(X),max(X),min(Y),max(Y)
SANS=[]  # polygones remplacés par un modèle
if n=='verte': SANS=[(-100,1260)]
TOITS=[]
for i,(e,tr) in enumerate(J['bats']):
    x0,x1,y0,y1=bbox(e); a,b_=(x0+x1)/2,(y0+y1)/2
    if any(dedans(p[0],p[1],e) and x1-x0<800 for p in SANS): continue
    grand=x1-x0>2500 or y1-y0>2600; q=H3[max(0,int((HY-y1)/C)):int((HY-y0)/C)+1,max(0,int((x0+HX)/C)):int((x1+HX)/C)+1]; q=q[np.isfinite(q)&(q>hi+90)] if np.size(q) else np.array([])
    zt=float(np.median(q)) if q.size>45 and not grand else hi+R.choice([430,500,560,620]); 
    if grand: zt=hi+560
    zt=min(max(zt,hi+190),hi+640); prisme(e,tr,min(lo,hi)-60,zt,FA[i%len(FA)],toit,para=26); TOITS.append((e,tr,zt,(x1-x0)*(y1-y0)))
for e,tr in J['murs']: prisme(e,tr,min(lo,hi)-40,hi+185,piece if n!='verte' else pierre,mat('haut mur',(206,186,160) if n!='verte' else (188,190,172)),para=0)
# sur les toits : châteaux d'eau, cheminées, trappes
for e,tr,z,a in TOITS:
    x0,x1,y0,y1=bbox(e); k=min(9,int(a/110000)+1)
    for _ in range(k):
        for _ in range(14):
            x,y=R.uniform(max(x0,-HX),min(x1,HX)),R.uniform(max(y0,-HY),min(y1,HY))
            if all(dedans(x+dx,y+dy,e) and not any(dedans(x+dx,y+dy,q) for q in tr) for dx in(-75,75) for dy in(-75,75)): break
        else: continue
        c=R.random()
        if c<.22:
            for dx in(-26,26):
                for dy in(-26,26): boite(x+dx,y+dy,z-26,7,7,70,boisf,0,0)
            cyl(x,y,z+40,44,86,bois); cyl(x,y,z+126,50,38,boisf,3)
        elif c<.55: boite(x,y,z-26,R.uniform(60,110),R.uniform(50,90),R.uniform(34,60),mat('vent',(124,124,130),.6,.3),R.choice([0,0,90]),5); cyl(x,y,z+20,16,18,fer)
        elif c<.8: boite(x,y,z-26,90,60,30,pierre,0,3); boite(x,y,z+4,78,48,5,mat('lucarne',(150,186,200),.2,0,.5),0,2)
        else: boite(x,y,z-26,34,34,72,mat('brique',(120,72,58),.9,0,0,.2,2),0,2); cyl(x,y,z+46,9,16,noirm)
# ---------------- objets mesurés
def voiture(x,y,rot,c=(60,72,96),taxi=False,z=None):
    z=sol(x,y) if z is None else z; q=math.radians(rot); P=lambda a,b:(x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q)); m=mat(f'car{c}',c,.28,.25); 
    boite(*P(0,0),z+16,206,80,30,m,rot,12); boite(*P(-8,0),z+44,106,68,30,vitre,rot,12); boite(*P(-8,0),z+70,92,62,8,m,rot,6); boite(*P(72,0),z+42,56,54,9,m,rot,6)
    for a in(-64,64):
        for b in(-38,38): boite(*P(a,b),z,40,15,34,noirm,rot,8)
    for b in(-28,28): boite(*P(102,b),z+28,6,14,12,lum,rot,2); boite(*P(-103,b),z+28,5,14,10,mat('rouge feu',(255,60,40),.5,0,4),rot,1)
    if taxi:
        boite(*P(-8,0),z+78,26,40,10,lum,rot,3)
        for i in range(-5,6):
            for s in(-1,1):
                if i%2: boite(*P(i*15,s*40),z+34,14,3,10,noirm,rot,0)
def camion(x,y,rot,bach=(206,204,196),L=380,cab=(70,86,120)):
    z=sol(x,y); q=math.radians(rot); P=lambda a,b:(x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q)); m=mat(f'cab{cab}',cab,.35,.2); r=mat(f'rem{bach}',bach,.6,.1,0,.08,1)
    boite(*P(-L*.13,0),z+44,L*.72,106,150,r,rot,5)
    for i in range(int(L*.72/22)): boite(*P(-L*.13-L*.36+11+i*22,0),z+192,7,104,5,r,rot,1)
    boite(*P(L*.33,0),z+30,L*.15,98,118,m,rot,10); boite(*P(L*.385,0),z+98,8,82,40,vitre,rot,2); boite(*P(L*.44,0),z+28,L*.11,82,58,m,rot,10)
    for a in(-L*.42,-L*.32,L*.1,L*.42):
        for b in(-44,44): boite(*P(a,b),z,44,18,44,noirm,rot,9)
    for b in(-32,32): boite(*P(L*.497,b),z+38,5,16,14,lum,rot,2)
def caisse(x,y,z,a,rot,hh=None): 
    hh=hh or a; boite(x,y,z,a,a,hh,bois,rot,2); q=math.radians(rot)
    for d in(-1,1):
        for (lx,ly,dx,dy) in((a+5,a*.13,0,d*a*.44),(a*.13,a+5,d*a*.44,0)): boite(x+dx*math.cos(q)-dy*math.sin(q),y+dx*math.sin(q)+dy*math.cos(q),z,lx,ly,hh+3,boisf,rot,1)
def tas(x,y,lx,ly,rot,hh):
    z=sol(x,y); z=min(z,lo+6) if abs(y)<700 else z; q=math.radians(rot); nx,ny=max(1,round(lx/76)),max(1,round(ly/76))
    for i in range(nx):
        for j in range(ny):
            a,b=(i-(nx-1)/2)*lx/nx,(j-(ny-1)/2)*ly/ny; X,Y=x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q); s=min(lx/nx,ly/ny)*.95; caisse(X,Y,z,s,rot+R.uniform(-4,4),hh*.55)
            if R.random()<.72: caisse(X+R.uniform(-6,6),Y+R.uniform(-6,6),z+hh*.55,s*.8,rot+R.uniform(-16,16),hh*.45)
def sacs(x,y,r,z,etages=5):
    m=mat('sac',(178,142,98),.95,0,0,.2,3)
    for e in range(etages):
        rr=r*(1-e/etages*.85); k=max(1,int(2*math.pi*rr/50))
        for i in range(k):
            a=2*math.pi*(i+(e%2)/2)/k; o=sphere(x+rr*math.cos(a),y+rr*math.sin(a),z+14+e*25,31,m,.55,.03); o.scale=(.72,1.1,.52); o.rotation_euler=(0,0,a)
def arbre(x,y,r,z=None,hh=190):
    z=sol(x,y) if z is None else z; cyl(x,y,z,11,hh*.7,boisf,7,8); f=[feu,feu2]
    for _ in range(9): a=R.uniform(0,6.3); d=R.uniform(0,r*.62); sphere(x+d*math.cos(a),y+d*math.sin(a),z+hh*R.uniform(.68,1.05),r*R.uniform(.36,.55),R.choice(f),.75,.09)
def reverb(x,y,c=(1,.7,.4),p=16):
    z=sol(x,y); cyl(x,y,z,6,150,fer,4,10); cyl(x,y,z,12,16,fer,8,10); sphere(x,y,z+160,13,lum,1,0,2); lampe(x,y,z+185,p,c)
def kiosque(x,y,z):
    v=mat('vert k',(62,112,84),.6); boite(x,y,z,92,92,74,v,0,3); boite(x,y,z+74,84,84,76,mat('vk',(150,190,150),.25,0,.7),0,2)
    for a in(-1,1):
        for b in(-1,1): boite(x+a*42,y+b*42,z,12,12,156,v,0,2)
    boite(x,y,z+152,116,116,12,mat('cuivre',(132,92,72),.5,.4),0,4); o=sphere(x,y,z+160,50,mat('cuivre',(132,92,72)),.8); sphere(x,y,z+206,8,lum)
def urne(x,y,z,hh=130):
    boite(x,y,z,84,84,18,pierre,0,4); boite(x,y,z+18,66,66,hh-34,pierre,0,3); boite(x,y,z+hh-18,84,84,16,pierre,0,4); cyl(x,y,z+hh,14,16,pierre,24); cyl(x,y,z+hh+14,24,30,pierre,42); o=sphere(x,y,z+hh+50,38,feu,.8,.08)
def boutique(x,y,z,rot,co=(150,40,44)):
    q=math.radians(rot); P=lambda a,b:(x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q)); boite(*P(0,0),z,250,110,70,boisf,rot,4); boite(*P(0,0),z+70,230,90,70,mat('int b',(255,190,110),.6,0,1.6),rot,2)
    for i in range(9): boite(*P((i-4)*32,-14),z+140,31,160,9,mat('ray1',co,.8) if i%2 else mat('ray2',(226,204,160),.8),rot,1)
    boite(*P(0,40),z+150,190,16,44,mat('ens',(60,36,30),.7),rot,3); texte('CURIOSITY',*P(0,-20),z+153,34,mat('or',(255,204,90),.4,0,3),rot); lampe(*P(0,-90),z+130,22)
FAIT=[]
if n=='bleue':
    camion(232,205,90,(56,60,70),380,(44,48,58)); camion(-233,-212,-90,(198,196,190),380,(120,130,146))
    voiture(489,1830,90,(222,170,40),True); voiture(-470,-1830,-90,(222,170,40),True)
    for s in(1,-1):
        x,y=0,926*s; z=hi; boite(x,y,z-60,96,164,176,pierre,0,6); boite(x,y,z+116,70,120,16,pierre,0,4); to=mat('totem',(84,58,52),.7,0,0,.2,2)
        for i in range(5): cyl(x,y,z+130+i*52,30-i*2,50,to if i%2 else mat('totem2',(126,70,58),.7),24-i*2,10)
        boite(x,y,z+330,96,18,16,to,0,3); sphere(x,y,z+408,14,mat('oeil',(255,90,50),.5,0,7)); boite(0,700*s,lo+20,34,230,70,pierre,0,5)
        x,y=-161*s,1293*s; boite(x,y,hi,136,92,78,mat('guichet',(64,78,104),.5),0,10); boite(x,y,hi+78,80,64,72,mat('guv',(255,214,150),.4,0,1.5),0,3); boite(x,y,hi+150,124,96,14,mat('guichet',(64,78,104)),0,6)
        for i in range(-3,4): sphere(x+i*18,y+48,hi+156,5,lum,1,0,1); sphere(x+i*18,y-48,hi+156,5,lum,1,0,1)
        x,y=521*s,1240*s; boite(x,y,hi,46,46,150,mat('cabine',(40,84,150),.4),0,4); boite(x,y,hi+150,50,50,10,lum,0,3)
        boutique(-905*s,1182*s,hi,0 if s>0 else 180)
    # le pont : le profil est celui des positions relevées
    Z=[(2140,388),(2000,416),(1800,488),(1600,546),(1400,590),(1200,616),(1000,628),(800,637),(600,645),(400,652),(0,653)]; xs=[-a for a,_ in Z]+[a for a,_ in Z[-2::-1]]; zs=[b for _,b in Z]+[b for _,b in Z[-2::-1]]
    rb=mat('route pont',(92,92,106),.9,0,0,.18,1.4)
    def ruban(y0,y1,dz,ep,m):
        V=[];Fa=[]
        for a,b in zip(xs,zs): V+=[(a,y0,b+dz),(a,y1,b+dz),(a,y1,b+dz-ep),(a,y0,b+dz-ep)]
        for i in range(len(xs)-1): k=4*i; Fa+=[(k,k+4,k+5,k+1),(k+1,k+5,k+6,k+2),(k+2,k+6,k+7,k+3),(k+3,k+7,k+4,k)]
        Fa+=[(0,1,2,3),(len(V)-1,len(V)-2,len(V)-3,len(V)-4)]; objet('pont',V,Fa,m)
    ruban(-132,136,0,40,rb); ruban(136,212,16,60,pierre); ruban(-208,-132,16,60,pierre); ruban(186,212,66,60,pierre); ruban(-208,-182,66,60,pierre); ruban(-4,6,2,3,mat('ligne',(206,200,186),.8))
    for s in(1,-1):
        for y0,y1 in((-206,-140),(140,210)):
            e=[(560*s,y0),(1130*s,y0),(1130*s,y1),(560*s,y1)]; prisme(e,[],lo-10,606,pierre,pierre); e=[(1280*s,y0),(1960*s,y0),(1960*s,y1),(1280*s,y1)]; V=e
            xx=[1280,1400,1600,1800,1960]; zz=[596,580,536,478,420]; VV=[];FF=[]
            for a,b in zip(xx,zz): VV+=[(a*s,y0,lo),(a*s,y0,b),(a*s,y1,b),(a*s,y1,lo)]
            for i in range(4): k=4*i; FF+=[(k,k+4,k+5,k+1),(k+2,k+6,k+7,k+3)]
            objet('culee',VV,FF,pierre)
        for x in(350,900,1450,1950):
            for y in(199,-195): z=float(np.interp(x,[a for a,_ in Z][::-1],[b for _,b in Z][::-1])); cyl(x*s,y,z+60,5,120,fer,4,8); sphere(x*s,y,z+186,12,lum); lampe(x*s,y*.9,z+200,9)
    beige=mat('beige',(186,166,140),.8,0,0,.15,1.2)
    for s in(1,-1):   # balustrade de pierre claire, statue sur son socle, bouches de métro
        for k in range(-52,53):
            x=k*40; z=float(np.interp(abs(x),[a for a,_ in Z][::-1],[b for _,b in Z][::-1])); y=199 if s>0 else -195; boite(x,y,z+60,20,30,20,beige,0,3)
            if k%9==0: boite(x,y,z+40,46,46,64,beige,0,4)
        P=lambda a,b:(a*s,b*s); sign=mat('subway',(46,96,72),.5)
        for (x0,y0,x1,y1) in((1030,228,1810,228),(1030,380,1810,380),(1030,228,1030,380)):
            a,b=P((x0+x1)/2,(y0+y1)/2); boite(a,b,hi-4,abs(x1-x0)+14,abs(y1-y0)+14,46,beige,0,3)
        a,b=P(1740,304); boite(a,b,hi+96,20,176,34,sign,0,3); texte('SUBWAY',a,b,hi+134,38,mat('tsub',(240,240,220),.4,0,4),90 if s>0 else -90); 
        for v in(-84,84): cyl(a,b+v,hi,6,100,fer,None,8)
        lampe(a,b,hi+80,16)
        for i in range(18):
            a,b=P(1190+i*34,304); boite(a,b,68+(i+.5)*17.5-26,34,134,28,pierre,0,0)
    boite(0,268,300,70,70,400,beige,0,5); boite(0,268,700,92,92,14,beige,0,4); st=mat('statue',(158,160,156),.7,0,0,.15,2); cyl(0,268,714,30,80,st,16,14); sphere(0,268,806,15,st); cyl(0,268,770,26,20,st,20,12)
    FAIT=[(1000,1860,200,640),(-1860,-1000,-640,-200),(-2300,2300,-260,260),(-420,420,-420,420),(-60,60,560,1020),(-60,60,-1020,-560),(-240,-80,1230,1350),(80,240,-1350,-1230),(480,560,1200,1290),(-560,-480,-1290,-1200),(-1100,-720,1080,1280),(720,1190,-1280,-1080),(400,560,1690,1920),(-560,-400,-1920,-1690)]
    B=lambda c:mat(f'neon{c}',c,.4,0,6)
    for t,x,y,rot,c,ta in(('LOLO NOIR',-585,1290,-90,(235,240,255),66),('CATALYST',492,1090,90,(255,70,60),62),('SANGUINE',-540,760,-90,(255,176,60),58),('DELICACIES',560,-1130,90,(255,70,70),58),('ECLIPSE BLADES',-492,-1080,-90,(90,190,255),50),('JAZZ',545,-1560,90,(255,160,50),70)):
        q=math.radians(rot); boite(x,y,hi+176,26,ta*len(t)*.62,40,mat('panneau',(46,40,52),.7),0,3); texte(t,x+(8 if x<0 else -8),y,hi+220,ta,B(c),rot); lampe(x+(60 if x<0 else -60),y,hi+190,14,[v/255 for v in c])
    for s in(1,-1):
        for y in(520,1450): reverb(385*s,y); reverb(-385*s,-y); reverb(-385*s,y) ; reverb(385*s,-y)
        for x in(1150,1900): reverb(x*s,560); reverb(x*s,-560)
elif n=='jaune':
    X=lambda x:x-cx
    # le pont de rail
    a,b_=-1205,300; mm=mat('poutre',(122,96,70),.7,.2,0,.2,2); boite((a+b_)/2,-8,352,b_-a,132,58,mm,0,3)
    for i in range(int((b_-a)/26)): boite(a+13+i*26,-8,410,14,158,9,boisf,R.uniform(-2,2),1)
    for y in(-44,28): boite((a+b_)/2,y,417,b_-a,7,10,mat('rail',(150,140,130),.35,.8),0,0)
    for x,lx,ly in((-1075,200,150),(-504,140,170),(22,140,200)):
        boite(x,-8,lo-10,lx,ly,236,boisf,0,4)
        for s in(-1,1): boite(x+s*lx*.42,-8,lo,22,ly+22,262,mm,0,2)
    boite(511,-5,lo-10,130,146,700,mat('pile',(128,98,72),.8,0,0,.25,1.5),0,6); boite(511,-5,lo+690,160,176,26,mm,0,4); boite(511,-5,lo-10,164,180,44,mm,0,5)
    for x,y,lx,ly,r,hh in((-117,634,144,128,0,172),(451,613,176,150,45,158),(-726,334,112,144,0,150),(155,342,192,112,0,138),(-733,-309,150,170,0,156),(140,-325,128,112,0,158),(-361,-482,112,160,0,150)): tas(x,y,lx,ly,r,hh)
    for x,y in((270,1168),(-497,-903)): boite(x,y,lo-10,190,190,hi-lo+16,boisf,45,4); sacs(x,y,92,hi+4,6)
    voiture(240,1490,90,(74,60,54)); voiture(-998,-1384,45,(66,76,82)); voiture(525,1629,-45,(110,60,50)); camion(515,-1726,0,(134,112,84),256,(86,64,50)); camion(-1267,951,90,(120,104,86),260,(70,74,78))
    for s_,(x,y) in enumerate(((-630,-1350),(-600,-1322),(-588,-1362),(620,900),(-1010,560))): cyl(x,y,sol(x,y),20,56,mat('baril',(112,74,56),.6,.3),20,14)
    boite(1060,478,hi+230,620,60,14,mat('pan j',(70,50,40)),0,3); texte('RADIO STATION',1060,478,hi+246,58,mat('ens j',(255,214,130),.5,0,3.5),0)
    for _ in range(26):
        x,y=R.uniform(-2350,-1450),R.uniform(-740,740)
        if not D['bat'][int((HY-y)/C),int((x+HX)/C)]: cyl(x,y,sol(x,y),20,56,mat('baril',(112,74,56),.6,.3),20,14)
    FAIT=[(-1350,330,-140,140),(400,620,-110,110),(-230,-20,540,730),(330,580,490,740),(-820,-640,240,430),(40,270,260,420),(-840,-620,-420,-200),(50,230,-410,-240),(-440,-280,-590,-380),(110,430,1000,1330),(-660,-330,-1060,-740),(170,310,1360,1620),(-1120,-880,-1500,-1270),(440,620,1560,1700),(370,660,-1800,-1650),(-1340,-1190,800,1100),(900,2800,-560,560),(-670,-560,-1400,-1290)]
    for x,y in((-560,1330),(430,1360),(-230,-1080),(420,-1250),(-1010,-700),(830,540),(-1010,700),(860,-640)): reverb(x,y,(1,.62,.28),20)
    for x,y in((-300,180),(300,-150),(-900,60)): lampe(x,y,lo+330,26,(1,.6,.28),40)
else:
    # le pont de pierre, ses arches et ses piles
    a,b_=-225,1190; 
    def arche(x0,x1,z0,zt,y0,y1):
        k=14; c=(x0+x1)/2; r=(x1-x0)/2; hh=min(r,zt-z0-46); P=[(c-r*math.cos(math.pi*i/k),z0+(zt-z0-46-hh)+hh*math.sin(math.pi*i/k)) for i in range(k+1)]; V=[];F=[]
        for (px,pz) in P: V+=[(px,y0,pz),(px,y1,pz),(px,y0,zt),(px,y1,zt)]
        for i in range(k): q=4*i; F+=[(q,q+4,q+5,q+1),(q,q+2,q+6,q+4),(q+1,q+5,q+7,q+3)]
        objet('arche',V,F,pierre)
    PIL=[(47,164,220),(560,164,196),(1116,230,206)]
    for x,lx,ly in PIL: boite(x,-2,lo-20,lx,ly,300,pierre,0,5); boite(x,-2,lo-20,lx+26,ly+26,50,pierre,0,6)
    for x0,x1 in((129,478),(642,1001)): arche(x0,x1,lo,424,-88,88)
    boite((a+b_)/2,0,404,b_-a,176,24,mat('dalle',(158,160,146),.9,0,0,.2,1.6),0,3)
    for y in(-82,82):
        boite((a+b_)/2,y,428,b_-a,14,34,pierre,0,3)
    for x,lx,ly in PIL:
        for y in(-1,1): boite(x,y*(ly/2-14),428,60,34,52,pierre,0,4); cyl(x,y*(ly/2-14),480,10,14,pierre,18); sphere(x,y*(ly/2-14),504,18,pierre)
    # l'arbre creux
    ec=mat('ecorce',(104,86,66),.95,0,0,.35,2.2); X0,Y0=-545,-6
    k=26; V=[];F=[]
    prof=[(0,150),(40,118),(110,98),(220,92),(330,104),(400,92)]
    for j,(dz,r) in enumerate(prof):
        for i in range(k): q=2*math.pi*i/k; rr=r*(1+.13*math.sin(5*q+j*.5)+.05*math.sin(11*q)); V.append((X0+rr*1.15*math.cos(q),Y0+rr*math.sin(q),lo-8+dz))
    F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]; V.append((X0,Y0,lo+300)); F+=[((len(prof)-1)*k+i,(len(prof)-1)*k+(i+1)%k,len(V)-1) for i in range(k)]; objet('tronc',V,F,ec,lisse=True)
    for q,L_ in((95,250),(65,230),(120,260),(170,250),(255,260),(285,250),(300,280),(230,210),(200,190),(330,120),(20,110)):
        q=math.radians(q); tube([(X0+(60+(L_)*i/6)*math.cos(q+.13*math.sin(i*1.3)),Y0+(60+L_*i/6)*math.sin(q+.13*math.sin(i*1.3)),lo+70*(1-i/6)**2+4) for i in range(7)],26,ec,rs=[1.5,1.25,1,.85,.65,.45,.15])
    def branche(p,q,inc,L_,r,prof_):
        pts=[p]; 
        for i in range(5): q+=R.uniform(-.38,.38); p=(p[0]+L_/5*math.cos(q),p[1]+L_/5*math.sin(q),p[2]+inc*L_/5); pts.append(p)
        tube(pts,r,ec,rs=[1,.9,.78,.66,.52,.36])
        if prof_:
            for i in(2,3,5): branche(pts[i],q+R.choice([-1,1])*R.uniform(.4,.95),inc*.6,L_*.58,r*.45,prof_-1)
        elif R.random()<.4:
            a,b,z=pts[3]; tube([(a,b,z),(a,b,z-34)],1.6,noirm); tube([(a-11,b,z-34),(a+11,b,z-52)],2.4,noirm); tube([(a+11,b,z-34),(a-11,b,z-52)],2.4,noirm)
    for i in range(6): branche((X0+60*math.cos(i*1.05),Y0+60*math.sin(i*1.05),lo+370),i*1.05+R.uniform(-.2,.2),.32,330,24,2)
    # le pavillon rond, éclairé par une guirlande : place, taille et pente du toit relevées
    x,y=-120,1258; z=hi; ro=mat('pav1',(66,82,78),.7,.1,0,.15,2); cr=mat('pav2',(84,102,94),.7,.1,0,.15,2); fr=mat('pavf',(196,226,196),.5,0,.8)
    cyl(x,y,z,268,24,pierre,None,8,False,math.pi/8); cyl(x,y,z+24,70,200,mat('pavc',(150,146,120),.6),None,12)
    for i in range(16): q=2*math.pi*i/16+.2; cyl(x+212*math.cos(q),y+212*math.sin(q),z+24,6,196,fer,None,8)
    for i in range(32):
        q0,q1=2*math.pi*i/32,2*math.pi*(i+1)/32; qm=(q0+q1)/2; p=lambda q,r,h:(x+r*math.cos(q),y+r*math.sin(q),z+h)
        objet('to',[p(q0,268,226),p(q1,268,226),p(q1,60,322),p(q0,60,322)],[(0,1,2,3)],ro if i%2 else cr); objet('fr',[p(q0,270,228),p(q0,270,200),p(qm,274,184),p(q1,270,200),p(q1,270,228)],[(0,1,2,3,4)],fr); sphere(*p(q0,274,206),7,lum,1,0,1)
    cyl(x,y,z+318,64,26,cr,30,16); cyl(x,y,z+344,12,40,fer,3,8); lampe(x,y,z+120,60,(.95,.9,.6),50)
    # le parc
    kiosque(-96,312,lo); kiosque(688,-328,lo)
    for x,y in((704,312),(-88,-360),(400,480),(-536,-654),(80,-640)): urne(x,y,lo,150)
    boite(491,952,lo-10,250,64,hi-lo+18,pierre,0,5); boite(491,860,lo-10,136,130,hi-lo+18,pierre,0,5); urne(491,850,hi+8,60)
    e=[(-395,-1184),(-150,-1184),(-200,-930),(-345,-930)]; prisme(e,[],lo-10,hi-24,pierre,pierre); arbre(-272,-1060,84,hi-24,150)
    voiture(-234,-1502,84,(58,74,66)); voiture(995,1381,45,(112,58,56)); voiture(-1370,-1524,90,(52,60,78)); camion(1268,-915,90,(98,112,100),226,(52,66,60)); urne(-1556,767,hi,110); boite(588,1383,hi,46,76,110,mat('kj',(60,100,76),.5),0,4); boite(588,1383,hi+110,56,86,8,mat('cuivre',(132,92,72)),0,3)
    for x,y,r in((-330,560,95),(-420,300,70),(-330,-560,90),(-420,-840,105),(300,700,85),(820,520,85),(520,-640,85),(330,-860,75),(860,130,60),(860,-190,64),(-20,760,66)):
        if D['bat'][int((HY-y)/C),int((x+HX)/C)]: continue
        arbre(x,y,r*.62,lo,170) if 0 else [sphere(x+R.uniform(-r,r)*.5,y+R.uniform(-r,r)*.4,lo+16,r*R.uniform(.24,.4),R.choice([feu,feu2]),.7,.1) for _ in range(5)]
    for x,y in((330,1560),(870,1130),(-640,1650),(-20,-1640),(-640,-1480),(1150,-1300),(980,-1100),(-1560,300),(-1900,250),(1230,1050),(-2100,-1500)):
        if not D['bat'][int((HY-y)/C),int((x+HX)/C)]: arbre(x,y,96)
    for _ in range(26):
        x,y=R.uniform(-2600,-1000),R.uniform(-420,380)
        if sol(x,y)<118 and R.random()<.5 and not D['bat'][int((HY-y)/C),int((x+HX)/C)]: sphere(x,y,sol(x,y)+4,R.uniform(18,46),pierre,.6,.16)
    FAIT=[(-440,170,960,1560),(-900,-330,-330,330),(-230,1230,-130,130),(-140,-50,270,350),(640,750,-370,-290),(650,760,270,350),(-140,-30,-400,-320),(350,450,440,520),(-590,-480,-700,-600),(30,130,-690,-590),(340,630,720,1000),(-420,-130,-1210,-900),(-320,-140,-1640,-1370),(880,1110,1280,1490),(-1450,-1290,-1690,-1360),(1190,1350,-1050,-780),(-1640,-1470,680,850),(540,640,1320,1440),(-2800,-1000,-520,430)]
    for x,y in((250,640),(-240,-820),(690,80),(-190,180),(-330,1000),(640,1200),(200,-1330),(-520,-1290),(-1200,420),(1230,430),(1230,-430)): reverb(x,y,(.86,1,.62),15)
# ---------------- murets relevés
fait=lambda x,y:any(a<x<b and c<y<d for a,b,c,d in FAIT)
bat2=cv2.dilate(D['bat'].astype(np.uint8),np.ones((3,3)))>0
mur=mat('muret',(156,148,146) if n=='bleue' else (136,102,74) if n=='jaune' else (158,160,144),.85,0,0,.2,1.4)
for q in J['F']:
    e,tr=q['p']; X=[p[0] for p in e]; Y=[p[1] for p in e]; x,y=sum(X)/len(X),sum(Y)/len(Y)
    if fait(x,y) or abs(x)>2690: continue
    z=max(q['z'],q['sol']+34); base=q['sol']
    if z<hi+30 and base<hi-30 and q['a']>30: z=hi+44
    if z>hi+330: z=hi+330
    if z-base<24: continue
    if q['colle']>.45 and q['pt']<70: continue
    prisme(e,tr,min(lo,hi)-20 if n!='bleue' else lo-60,z,mur,mur)
for e,tr in J['noirs']:
    x0,x1,y0,y1=bbox(e); x,y=(x0+x1)/2,(y0+y1)/2; a=abs(sum(e[i-1][0]*e[i][1]-e[i][0]*e[i-1][1] for i in range(len(e))))/2
    if fait(x,y) or a<9000 or a>90000 or a/((x1-x0)*(y1-y0))<.62 or abs(x)>2600 or n=='bleue': continue
    prisme(e,tr,lo-20,hi+300,pierre,mur)
# ---------------- caisses, statues, tyrolienne
E=json.load(open('mesures/carte.json'))
for k,t in(('crates',34),('tough_crates',44)):
    for q in E['entities'][k]:
        x,y,z=q['position']; x-=cx
        if abs(x)<2690 and abs(y)<2450 and abs(z-sol(x,y))<70: caisse(x,y,sol(x,y),t,R.uniform(0,90))
for q in E['entities']['golden_statues']:
    x,y,z=q['position']; x-=cx
    if abs(x)<2690 and abs(y)<2450 and abs(z-sol(x,y))<130: cyl(x,y,min(z,sol(x,y)+40)-20,11,36,mat('dore',(236,180,70),.3,.7,.5),7,10); sphere(x,y,min(z,sol(x,y)+40)+24,9,mat('dore',(236,180,70)))
zi={'bleue':((90,200,255),0),'verte':((120,255,130),1),'jaune':((255,214,70),2)}[n]; Z=E['zipline_paths'][zi[1]]; pt=[[a+b for a,b in zip(Z['origin'],p)] for p in Z['P0_points']]; pt=[(p[0]-cx,p[1],p[2]) for p in pt if abs(p[1])<3600]
fin=[]
for i in range(len(pt)-1):
    p=[pt[max(0,i-1)],pt[i],pt[i+1],pt[min(len(pt)-1,i+2)]]
    for j in range(8): t=j/8; fin.append(tuple(.5*(2*p[1][c]+(p[2][c]-p[0][c])*t+(2*p[0][c]-5*p[1][c]+4*p[2][c]-p[3][c])*t*t+(3*p[1][c]-p[0][c]-3*p[2][c]+p[3][c])*t**3) for c in range(3)))
if not os.environ.get('SANSZIP'): tube(fin,3.2,mat('zip',zi[0],.4,0,3))
# ---------------- personnages : des pantins de couleur, à la taille du jeu (x,y,z,angle,couleur ; …)
def pantin(x,y,z,rot,c):
    m=mat(f'pan{c}',c,.45,0,.55); f=mat(f'panf{c}',[v*.35 for v in c],.6); q=math.radians(rot); P=lambda a,b:(x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q)); k=1.0
    for s_ in(-1,1): p=P(0,s_*8); cyl(*p,z,6,40,f,7,10); 
    cyl(*P(0,0),z+34,15,30,m,17,14); cyl(*P(0,0),z+62,17,8,m,6,14); sphere(*P(0,0),z+80,10.5,m,1.1)
    for s_ in(-1,1): a,b=P(2,s_*18); u,v=P(24,s_*7); tube([(a,b,z+64),(*P(8,s_*22),z+50),(u,v,z+56)],4.6,m)
    boite(*P(34,3),z+56,38,5,7,noirm,rot,1)
for q in os.environ.get('PANTINS','').split(';'):
    if q: x,y,z,rot,a,b,c=[float(v) for v in q.split(',')]; pantin(x,y,z,rot,(a,b,c))
# ---------------- lumière, caméra, rendu
s=bpy.data.lights.new('soleil','SUN'); s.energy=2.7; s.angle=.05; s.color=(1,.88,.74) if n!='bleue' else (.95,.86,.86); o=bpy.data.objects.new('soleil',s); o.rotation_euler=(math.radians(38),math.radians(-24),0); S.collection.objects.link(o)
W=bpy.data.worlds.new('w'); W.use_nodes=True; S.world=W; W.node_tree.nodes['Background'].inputs[0].default_value=(.34,.44,.72,1) if n=='bleue' else (.6,.56,.54,1) if n=='jaune' else (.42,.58,.55,1); W.node_tree.nodes['Background'].inputs[1].default_value=.85
if VUE!='haut':   # un ciel de nuit, sans changer la lumière
    t=W.node_tree; bg=t.nodes['Background']; b2=t.nodes.new('ShaderNodeBackground'); b2.inputs[1].default_value=.5; mx=t.nodes.new('ShaderNodeMixShader'); lp=t.nodes.new('ShaderNodeLightPath'); gc=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); cr=t.nodes.new('ShaderNodeValToRGB')
    t.links.new(gc.outputs['Incoming'],sx.inputs[0]); inv=t.nodes.new('ShaderNodeMath'); inv.operation='MULTIPLY'; inv.inputs[1].default_value=-1; t.links.new(sx.outputs[2],inv.inputs[0]); t.links.new(inv.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.30,.19,.24,1); e[1].color=(.02,.035,.11,1); e[1].position=.45
    t.links.new(cr.outputs[0],b2.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(bg.outputs[0],mx.inputs[1]); t.links.new(b2.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],t.nodes['World Output'].inputs[0])
cam=bpy.data.cameras.new('c'); cam.clip_end=1000; o=bpy.data.objects.new('c',cam); S.collection.objects.link(o); S.camera=o
AL=9600; DX,DY=2688,2368
if VUE=='haut': o.location=(0,0,(hi+AL)*K); cam.sensor_width=36; cam.lens=36*AL/(2*DX); S.render.resolution_x=LARG; S.render.resolution_y=round(LARG*DY/DX)
else:
    vx,vy,vz,tx,ty,tz,le=[float(v) for v in VUE.split(',')][:7]; o.location=(vx*K,vy*K,vz*K); o.rotation_euler=(Vector((tx,ty,tz))-Vector((vx,vy,vz))).to_track_quat('-Z','Y').to_euler(); cam.lens=le; S.render.resolution_x=LARG; S.render.resolution_y=round(LARG*9/16)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=ECH; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.sample_clamp_indirect=4
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35 if VUE=='haut' else .85
S.render.image_settings.file_format='PNG'; S.render.filepath=SORTIE; bpy.ops.render.render(write_still=True); print('fini',len(bpy.data.objects))
