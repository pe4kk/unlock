# Broadway (Times Square), centre de « City Never Sleeps ». x est, y nord, unités du jeu. La lane est symétrique par demi-tour.
# Ordre : ambiance, outils, matières, îlots d'immeubles, pont et rampes, fonds de rue ; les objets sont dans bleue_objets.py.
import bmesh,commun; from gothique import lettres; from math import cos,sin,pi,radians,atan2,degrees,hypot
J=G['J']; hi,lo=G['hi'],G['lo']; X3,Y3,Z3=(1,0,0),(0,1,0),(0,0,1)
AMB.update(ciel_bas=(88,100,120),ciel_haut=(36,46,64),ambiance=(134,126,130),force_ambiance=1.0,soleil=(150,170,235),force_soleil=.2,angle_soleil=(48,-30),brume=(66,68,96),dist_brume=9500,expo=.62,contraste=1.0,saturation=.84,
    expo_haut=1.0,soleil_haut=.42,ambiance_haut=.24)      # vue du dessus : nuit de lune (le reste dans bleue_nuit.py)
# le relief mesuré garde la trace des objets : on l'aplanit là où la rue est plane
g=G['g']; h_,w_=g.shape; XX=np.arange(w_)*C-HX+8; YY=(HY-np.arange(h_)*C-8)[:,None]; XX,YY=np.broadcast_arrays(XX,YY); aX_,aY_=abs(XX),abs(YY)
g[(aY_>1010)&(aX_<560)]=hi; g[(aX_>560)&(aY_>470)&(g>hi-16)&(g<hi+90)]=hi; g[(aX_>1240)&(aY_<480)&(g>hi-10)&(g<hi+90)]=hi; g[(aX_<385)&(aY_<600)&(g<lo+60)]=lo; g[(aX_<530)&(aY_<200)]=lo
BORD=[(398,1034),(404,800),(410,625),(470,535),(565,484),(760,458),(960,452)]       # garde-corps d'un angle : de la rue haute à la rampe est-ouest
def dansbas(x,y):
    x,y=abs(x),abs(y); return y<452 or (x<398 or y<float(np.interp(x,[p[0] for p in BORD],[p[1] for p in BORD]))) and y<1040
rampe=np.clip(lo+(aY_-640)/365*(hi-lo),lo,hi); coin=(aX_>2390)&(aY_>700); g[coin&(g>hi-70)&(g<hi+130)]=hi
g[(aX_>1000)&(aX_<2600)&(aY_>480)&(aY_<700)]=hi; fond_=(aX_>1380)&(aY_>690); FOSSES=[]      # cours du fond : contours redressés au lieu de pentes interpolées
for seuil,z_ in((350,320),(286,lo),(168,84)):
    m_=np.uint8(fond_&(g<seuil)); m_=commun.cv2.medianBlur(m_*255,7); q_=[commun.cv2.approxPolyDP(c_,3.2,True)[:,0] for c_ in commun.cv2.findContours(m_,commun.cv2.RETR_EXTERNAL,commun.cv2.CHAIN_APPROX_NONE)[0] if commun.cv2.contourArea(c_)>40]; m2_=np.zeros_like(m_); commun.cv2.fillPoly(m2_,q_,1); FOSSES.append((z_,m2_>0,q_))
g[fond_&(g<hi+130)]=hi
for z_,m_,_ in FOSSES: g[m_&fond_]=z_; g[m_&fond_&~((XX<0)&(YY>0))]=min(z_,lo)      # deux niveaux seulement, sauf au nord-ouest
g[(aX_>470)&(aX_<830)&(aY_>800)&(aY_<1230)]=hi      # cours du fond : paliers francs au lieu de pentes interpolées
bas=np.vectorize(dansbas)(XX,YY); m_=bas&(aX_<590)&(aY_>440); g[m_]=rampe[m_]; g[~bas&(aX_<1000)&(aY_<1100)]=hi
# ---------------------------------------------------------------- outils
VUE={'photo':[],'haut':[]}                      # objets visibles seulement à hauteur d'homme (étages, voûtes, tablier haut) ou seulement vus du dessus (toits à la hauteur mesurée)
def seulement(quoi,f,*a):
    L.vider(); av=set(bpy.data.objects); f(*a); L.vider(); VUE[quoi]+=[o for o in bpy.data.objects if o not in av]
_lum0,_pose0=commun.lumiere,commun.pose
def _lumiere(haut):
    _lum0(haut); ZIP.data.bevel_depth=(8.5 if haut else .6)*K; ZIPO.hide_render=not haut
    for q,l in VUE.items():
        for o in l: o.hide_render=(q=='haut')!=haut
    W=bpy.context.scene.world.node_tree
    if 'est' not in W.nodes:                     # ciel : orangé au sud, bleu profond au nord, mauve à l'ouest
        N=lambda k:W.nodes.new(k); g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); W.links.new(g.outputs['Incoming'],s.inputs[0]); m=N('ShaderNodeMapRange'); m.name='est'; W.links.new(s.outputs[1],m.inputs[0]); m.inputs[1].default_value=.74; m.inputs[2].default_value=.99; o=N('ShaderNodeMapRange'); o.inputs[1].default_value=.25; o.inputs[2].default_value=.8; mv=N('ShaderNodeMix'); mv.data_type='RGBA'; hz=N('ShaderNodeMapRange'); W.links.new(s.outputs[2],hz.inputs[0]); hz.inputs[1].default_value=-.8; hz.inputs[2].default_value=-.1; ab=N('ShaderNodeMath'); ab.operation='ABSOLUTE'; W.links.new(s.outputs[0],ab.inputs[0]); W.links.new(ab.outputs[0],o.inputs[0]); om=N('ShaderNodeMath'); om.operation='MULTIPLY'; W.links.new(o.outputs[0],om.inputs[0]); W.links.new(hz.outputs[0],om.inputs[1]); W.links.new(om.outputs[0],mv.inputs[0]); de=N('ShaderNodeValToRGB'); W.links.new(hz.outputs[0],de.inputs[0]); e=de.color_ramp.elements; e[0].color=lin((52,50,66))+[1]; e[1].color=lin((158,122,102))+[1]; x=e.new(.55); x.color=lin((92,80,90))+[1]; bn=N('ShaderNodeVectorMath'); bn.operation='SCALE'; W.links.new(de.outputs[0],bn.inputs[0]); W.links.new(bn.outputs[0],mv.inputs[7])      # est et ouest : dégradé chaud à l'horizon, bancs de brume
        b2=[n for n in W.nodes if n.type=='BACKGROUND'][1]; vieux=b2.inputs[0].links[0].from_socket; sud=N('ShaderNodeValToRGB'); e=sud.color_ramp.elements; e[0].color=lin((156,96,56))+[1]; e[1].color=lin((44,40,54))+[1]; e[1].position=.7; W.links.new([n for n in W.nodes if n.type=='MATH'][0].outputs[0],sud.inputs[0])
        for p_,c_ in((.18,(190,128,62)),(.42,(150,106,60))): x=e.new(p_); x.color=lin(c_)+[1]
        x=N('ShaderNodeMix'); x.data_type='RGBA'; W.links.new(m.outputs[0],x.inputs[0]); W.links.new(vieux,mv.inputs[6]); W.links.new(mv.outputs[2],x.inputs[6]); nu=N('ShaderNodeTexNoise'); nu.inputs['Scale'].default_value=3.4; nu.inputs['Detail'].default_value=5; nu.inputs['Distortion'].default_value=.7; ma=N('ShaderNodeMapping'); ma.inputs['Scale'].default_value=(1,1,3.2); W.links.new(g.outputs['Incoming'],ma.inputs[0]); W.links.new(ma.outputs[0],nu.inputs['Vector']); mr=N('ShaderNodeMapRange'); W.links.new(nu.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.65; mr.inputs[3].default_value=.34; mr.inputs[4].default_value=1.12
        vm=N('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.name='nuages bruns'; W.links.new(sud.outputs[0],vm.inputs[0]); W.links.new(mr.outputs[0],vm.inputs['Scale']); W.links.new(vm.outputs[0],x.inputs[7]); mb=N('ShaderNodeMath'); mb.operation='MULTIPLY_ADD'; W.links.new(mr.outputs[0],mb.inputs[0]); mb.inputs[1].default_value=.55; mb.inputs[2].default_value=.62; W.links.new(mb.outputs[0],bn.inputs['Scale']); W.links.new(x.outputs[2],b2.inputs[0])
        # lumière d'ambiance : froide quand elle tombe du ciel, tiède quand elle vient des murs et du sol
        z=N('ShaderNodeMapRange'); z.name='zenith'; z.inputs[1].default_value=-.1; z.inputs[2].default_value=.8; h=N('ShaderNodeMath'); h.operation='MULTIPLY'; h.inputs[1].default_value=-1; W.links.new(s.outputs[2],h.inputs[0]); W.links.new(h.outputs[0],z.inputs[0]); a=N('ShaderNodeMix'); a.data_type='RGBA'; a.name='ambiance'; W.links.new(z.outputs[0],a.inputs[0]); a.inputs[6].default_value=lin((138,126,120))+[1]; a.inputs[7].default_value=lin((124,134,158))+[1]; b1=[n for n in W.nodes if n.type=='BACKGROUND'][0]; W.links.new(a.outputs[2],b1.inputs[0])
    w=W.nodes['ambiance']; w.inputs[7].default_value=lin((120,142,196) if haut else (124,134,158))+[1]; commun._l['s'].color=lin((150,176,232) if haut else AMB['soleil'])
    for m in bpy.data.materials:                 # du dessus, les fenêtres éclairées doivent se voir malgré la distance
        q=m.node_tree.nodes.get('gain de nuit') if m.use_nodes else None
        if q: q.inputs[1].default_value=3 if haut else 1
_cam={}; AIR=[]      # AIR : (x,y,z,couleur 0-1,force,portée,cône) ; lumières qui se voient dans la brume
def _dans_l_air(I,Z):
    """brume éclairée, calculée après le rendu : halo de chaque lampe intégré le long du rayon jusqu'au premier obstacle, cône sous les réverbères, lueur du sud"""
    h,w=Z.shape; p=np.float32(_cam['p']); f=np.float32(_cam['t'])-p; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); T=math.tan(radians(_cam['f'])/2)
    X=((np.arange(w)+.5)/w*2-1)*T; Y=(1-(np.arange(h)+.5)/h*2)*T*h/w; D=(f+X[None,:,None]*r+Y[:,None,None]*u).astype(np.float32); n=np.linalg.norm(D,axis=2); D/=n[...,None]; S=np.minimum(Z/K,3e4)*n; A=np.zeros_like(I)
    for x,y,z,c,k,R_,cone in AIR:
        v=np.float32((x,y,z))-p; b=D@v; d2=np.maximum(float(v@v)-b*b,0); m=(b>-R_)&(b-R_<S)&(d2<R_*R_)
        if not m.any(): continue
        j,i=np.where(m); b,d2,s_=b[m],d2[m],S[m]
        if cone:
            q=np.zeros_like(b); a0=np.maximum(b-R_,0); a1=np.minimum(b+R_,s_); N=22; dl=np.maximum(a1-a0,0)/N
            for e in range(N):
                P=p+D[m]*(a0+(e+.5)*dl)[:,None]-np.float32((x,y,z)); ra=np.sqrt((P*P).sum(1)); co=-P[:,2]/np.maximum(ra,1); q+=dl*np.clip((co-.72)/.2,0,1)**1.5*np.exp(-ra/(R_*.45))/(ra**1.35+60)
            q*=k*.05
        else: H=np.sqrt(d2+30**2); q=k*(np.arctan((s_-b)/H)+np.arctan(b/H))/H*np.clip(1-np.sqrt(d2)/R_,0,1)**1.5
        A[j,i]+=q[:,None]*np.float32(c)
    l=np.float32((-15893,-151056,98286)); l/=np.linalg.norm(l); an=np.arccos(np.clip(D@l,-1,1)); loin=np.clip((S-2500)/9000,0,1); A*=.45; A+=(loin/(1+max(0,p[2]-900)/500)*(.10*np.exp(-an/.13)+.06*np.exp(-an/.32)))[...,None]*np.float32((1,.68,.27)); return I+cv2.GaussianBlur(A,(0,0),w/900)
def _pose(v):   # la brume prend la couleur du ciel vers lequel on regarde
    r=_pose0(v); s=-sin(radians(v['dir'])); t=min(1,max(0,(s+.2)/1.1)); AMB['brume']=tuple(a*(1-t)+b*t for a,b in zip((56,74,106),(96,66,56))); cx_=cos(radians(v['dir'])); o=.8*max(0,-cx_,cx_*.8); AMB['brume']=tuple(a*(1-o)+b*o for a,b in zip(AMB['brume'],(106,90,93))); h=min(1,max(0,(r[0][2]-700)/1300)); AMB['expo']=.64-.72*h**.8; AMB['dist_brume']=9500-3600*o; _cam.update(p=r[0],t=r[1],f=r[2]); return r
_etal0=commun.etalonner
def _etalonner(I,Z,haut):   # brume calculée ici, avec des bords adoucis (la passe de profondeur est crénelée)
    if not haut and Z is not None:
        f=(1-np.exp(-(np.maximum(np.clip(Z,0,400)/K-700,0)/(AMB['dist_brume']*(1+max(0,_cam['p'][2]-900)/800)))**1.2))*.94; f=np.where(Z>1500,0,f).astype(np.float32); f=commun.cv2.GaussianBlur(f,(0,0),.8)[...,None]; I=_dans_l_air(I*(1-f)+np.float32(lin(AMB['brume']))*f,Z)
    J=_etal0(I,None,haut).astype(np.float32)/255          # contraste local : touches et arêtes plus nettes, comme la netteté appliquée par le jeu
    if haut:                                     # nuit : large halo doux autour des lumières, ombres bleutées mais jamais noires
        s=J.shape[1]/800; fl=lambda I,q:commun.cv2.GaussianBlur(I,(0,0),q*s); v=np.maximum(J-.42,0); J=J+.30*fl(v,4)+.42*fl(v,14); y=J.mean(2,keepdims=True); J=J+np.float32((.030,.042,.078))*np.clip(1-y*2.2,0,1); d=np.clip(.5*(y[...,0]-fl(y[...,0],1.1)),-.1,.1); return (np.clip(J+d[...,None],0,1)*255).astype(np.uint8)
    y=J.mean(2); s=J.shape[1]/800; fl=lambda q:commun.cv2.GaussianBlur(y,(0,0),q*s); d=np.clip(.55*(y-fl(1.1))+.16*(y-fl(16)),-.14,.14)*np.clip(1.25-y,0,1); return (np.clip(J+(d*np.clip(y*5,0,1))[...,None],0,1)*255).astype(np.uint8)
commun.lumiere,commun.pose,commun.etalonner=_lumiere,_pose,_etalonner
import OpenEXR; _exr=OpenEXR.File
def _toutes_passes(chemin):   # Blender 5 écrit un EXR en plusieurs parties : sans cela commun.rendre ne trouve pas la profondeur, donc pas de brume
    f=_exr(chemin); ca={k:v for p in f.parts for k,v in p.channels.items()}; return type('Exr',(),{'channels':lambda _:ca})()
OpenEXR.File=_toutes_passes
_pieces={}
def piece(nom,f):
    """construit un objet une seule fois à l'origine ; poser() en fait des copies légères"""
    L.vider(); av=set(bpy.data.objects); f(); L.vider(); c=bpy.data.collections.new(nom)
    for o in [o for o in bpy.data.objects if o not in av]:
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    _pieces[nom]=c
def poser(nom,x,y,z=None,rot=0,ech=1):
    e=bpy.data.objects.new(nom,None); e.instance_type='COLLECTION'; e.instance_collection=_pieces[nom]; e.location=(x*K,y*K,(sol(x,y) if z is None else z)*K); e.rotation_euler=(0,0,radians(rot)); e.scale=(ech,)*3 if isinstance(ech,(int,float)) else ech; bpy.context.scene.collection.objects.link(e); return e
def B(m,x0,y0,z0,x1,y1,z1): L.boite(m,(0,0,0),X3,Y3,Z3,(x0,y0,z0),(x1,y1,z1))
def repere(a,b): l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); return l,u,(u[1],-u[0],0)
def plaque(m,pts,ep,o,u,v,w):
    """polygone plat (repère u v) épaissi de ep le long de w"""
    P=lambda d:[tuple(o[i]+u[i]*x+v[i]*y+w[i]*d for i in range(3)) for x,y in pts]; n=len(pts); L.poly(m,P(0)+P(ep),[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def extrude(m,prof,l,o,u,v,w):
    """profil (v,w) tiré sur la longueur l le long de u : corniches, bordures, tabliers"""
    P=[tuple(o[i]+u[i]*d+v[i]*a+w[i]*b for i in range(3)) for d in(0,l) for a,b in prof]; n=len(prof); L.poly(m,P,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def image(nom,x,y,z,l,h,rot,emi=.35,ep=5,cadre=None):
    """affiche peinte (textures/bl_*.png), face tournée vers la direction rot-90"""
    n='aff '+nom
    if n not in bpy.data.materials:
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{TEX}/bl_{nom}.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emi; b.inputs['Roughness'].default_value=.75
    c,s=cos(radians(rot)),sin(radians(rot)); P=[(x+a*c+ep*s,y+a*s-ep*c,z+q) for a,q in((-l/2,-h/2),(l/2,-h/2),(l/2,h/2),(-l/2,h/2))]
    o=objet(n,P,[(0,1,2,3)],bpy.data.materials[n],[[(0,0),(1,0),(1,1),(0,1)]]); u,w=(c,s,0),(s,-c,0); L.boite(cadre or fer,(x,y,z),u,Z3,w,(-l/2-5,-h/2-5,-4),(l/2+5,h/2+5,ep-1.2)); return o
def gothique(t,x,y,z,taille,m,rot,ep=8):
    S,l=lettres(t); u=(cos(radians(rot)),sin(radians(rot)),0); w=(u[1],-u[0],0)
    for p in S: plaque(m,[((a-l/2)*taille,b*taille) for a,b in p],ep,(x,y,z),u,Z3,w)
_dim={}
def titre(t,x,y,z,l,h,m,rot,police='Black',ep=6,dos=None,bord=0):
    """texte en relief étiré dans une case l x h"""
    f=police if '/' in police else f'/usr/share/fonts/opentype/inter/Inter-{police}.otf'; o=texte(t,x,y,z,100,m,rot,True,ep,f)
    if (t,f) not in _dim:      # mesuré dans une scène vide : bien plus rapide
        S=bpy.data.scenes.get('mesure') or bpy.data.scenes.new('mesure'); S.collection.objects.link(o); S.view_layers[0].update(); _dim[t,f]=tuple(o.dimensions); S.collection.objects.unlink(o)
    d=_dim[t,f]; o.scale=(l*K/max(d[0],1e-3),h*K/max(d[1],1e-3),1)
    if dos: q=texte(t,x+sin(radians(rot))*-2,y+cos(radians(rot))*2,z,100,dos,rot,True,ep,f); q.scale=o.scale; q.data.offset=bord*K
    return o
_boule={}
def sphere(x,y,z,r,m,sz=1,irr=0,det=2):
    """même résultat que celle du moteur, sans les opérateurs de Blender (lents dès qu'il y a beaucoup d'objets)"""
    if det not in _boule:
        q=bmesh.new(); bmesh.ops.create_icosphere(q,subdivisions=det,radius=1); q.verts.index_update(); _boule[det]=([tuple(v.co) for v in q.verts],[tuple(v.index for v in f.verts) for f in q.faces]); q.free()
    V,Fa=_boule[det]; k=[1+R.uniform(-irr,irr) if irr else 1 for _ in V]; return objet('sphere',[(x+a*r*j,y+b*r*j,z+c*r*sz*j) for (a,b,c),j in zip(V,k)],Fa,m,lisse=True)
CAL='/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
def neon(c,emi=7): return mat('neon%s'%(c,),c,.4,0,emi,brosse=0,sale=0)
# ---------------------------------------------------------------- matières
from peint_bleue import peint,vitre_peinte,vitrail,lueur
_mat0=commun.mat
_spot0,_lampe0=commun.spot,commun.lampe
def spot(x,y,z,tx,ty,tz,p,c=(1,.68,.36),angle=70,r=10): return _spot0(x,y,z,tx,ty,tz,p*.42,c,angle,r*2.5)      # lumière douce : projecteurs larges et modérés, l'ambiance fait le reste
def lampe(x,y,z,p,c=(1,.68,.36),r=14): return _lampe0(x,y,z,p*.6,c,r*1.6)
def mat(nom,c,rug=.85,met=0,emi=0,tex=None,ech=200,force=.8,nor=.5,brosse=.22,sale=.45,joints=None,taille=None,**k):
    """les murs et la pierre passent par la matière peinte ; verres, métaux et néons gardent la matière simple du moteur"""
    if tex is None or emi: return _mat0(nom,c,rug,met,emi,None,ech,force,nor,brosse*.5,sale)
    return peint(nom,c,joints or('brique' if 'brick' in tex else 'pierre' if 'sandstone' in tex else None),taille,rug,met,**k)
noir_=_mat0('rainure',(20,19,24),.9,brosse=0,sale=0); fer=mat('fer noir',(34,34,42),.55,.2,brosse=.15); bronze=mat('bronze sombre',(96,86,76),.6,.25,brosse=.3); laiton=mat('laiton',(196,150,72),.4,.6,brosse=.15); bois=mat('bois',(104,72,50),.85,brosse=.3); menu=mat('menuiserie',(44,42,50),.7,brosse=.1)
verre=mat('verre',(24,30,46),.16,brosse=.15,sale=0); verre2=mat('verre mat',(48,52,66),.35,brosse=.2,sale=0); store=mat('store',(176,158,130),.9,brosse=.15); beton=mat('beton',(128,132,142),.9,tex='concrete_wall_006',ech=240,force=.6); toit=mat('toit',(72,72,74),.95,tex='concrete_floor_worn_001',ech=300); TOITS=[peint('goudron',(66,68,74),'pierre',(150,150),aplats=.05,teinte=.04,ecart=.07,trait=.35,usure=0,creux=0,sale=0,coulures=0,fissures=.3),peint('gravier',(112,104,94),None,aplats=.05,teinte=.05,usure=0,creux=0,sale=0,coulures=0,fissures=0),peint('zinc de toit',(92,104,112),'planches',(900,46),aplats=.05,teinte=.05,ecart=.06,usure=0,creux=0,sale=0,coulures=0,fissures=0)]
zinc=mat('zinc',(92,98,110),.6,.2,brosse=.25)
chaude=vitre_peinte('lum chaude',(244,194,146),(128,82,62),.36); pale=vitre_peinte('lum pale',(214,184,150),(108,84,72),.24); froide=verre_allume('lum froide',(150,190,235),.5); creme=mat('lettres creme',(232,214,166),.7,emi=.16,brosse=.12,sale=0); ivoire=mat('ivoire',(222,210,180),.8,brosse=.15)
def famille(nom,c,tex,ech=220,force=.8,clair=1.12,**k): return dict(mur=mat(nom,c,.9,tex=tex,pied=(hi,hi+500,.72,1.06),**k),pierre=mat(nom+' taille',tuple(min(255,v*clair) for v in c),.88,tex='concrete_wall_006',ech=230,force=.55,brosse=.3))
TOURB=dict(mur=mat('tour brune',(122,92,80),.9,tex='concrete_wall_006',joints='pierre',taille=(150,46),trait=.3),pierre=mat('tour brune taille',(150,112,96),.88,tex='concrete_wall_006')); HOTEL=famille('hotel',(150,150,138),'sandstone_blocks_05',250,.6,1.1,joints='pierre',taille=(9000,30),trait=.42,ecart=.03); HOTELB=famille('hotel bas',(74,78,72),'sandstone_blocks_05',250,.6,1.05); ORA=famille('oracle',(94,85,81),'concrete_wall_006',260,.8,1.12); SEL=famille('sel',(174,146,114),'sandstone_blocks_05',240,.6,1.05,taille=(170,62),trait=.28,ecart=.06)
SELB=famille('sel bas',(130,84,66),'sandstone_blocks_05',240,.6,1.12,taille=(120,56),trait=.35); OR_=mat('corniche doree',(150,128,70),.6,.25,brosse=.3); MINUIT=famille('minuit',(98,97,102),'concrete_wall_006',260,.6,1.12); FER_BLEU=dict(mur=mat('devanture bleue',(48,56,82),.6,brosse=.25),pierre=mat('devanture bleue moulures',(62,72,102),.55,brosse=.25)); BRUN=famille('gres brun',(118,90,76),'concrete_wall_006',240,.9,1.1); ROUGE=famille('brique',(116,58,48),'brick_wall_006',130,.9,1.0); ROUGE['pierre']=mat('pierre brique',(140,112,96),.9,tex='concrete_wall_006',ech=230); SOMBRE=famille('brun sombre',(82,56,52),'brick_wall_006',130,.8,1.15); GOTH=famille('gothique',(94,88,94),'concrete_wall_006',260,.8,1.15); GRIS=famille('gris',(108,104,112),'concrete_wall_006',260,.7,1.1); PONT=mat('pierre du pont',(108,98,80),.92,tex='concrete_wall_006',ech=260,force=.8,brosse=.3); PONTC=mat('pierre du pont claire',(130,122,101),.9,tex='concrete_wall_006',ech=230,force=.7,brosse=.25); RAMPE=mat('pierre rampe',(116,110,112),.9,tex='sandstone_blocks_05',ech=260,force=.7,brosse=.28); BLAFARD=mat('platre chaud',(168,140,112),.9,tex='sandstone_blocks_05',ech=300,force=.6,taille=(150,62),trait=.4,coulures=.12,aplats=.09); MURB=mat('mur des rampes',(108,108,122),.9,tex='concrete_wall_006',ech=420,force=.7,brosse=.35,sale=.6); CREPI=peint('crepi des rampes',(158,128,106),None,aplats=.045,teinte=.1,vie=.5,fissures=.4,coulures=.12); CREPIC=mat('pierre claire des rampes',(178,154,130),.9,aplats=.04,tex='concrete_wall_006',ech=240,force=.5,brosse=.25); BOISN=dict(mur=peint('devanture',(58,46,44),'planches',(46,400),.7,ecart=.1,trait=.4,coulures=.3),pierre=peint('devanture moulures',(74,60,56),None,None,.65,ecart=.1))
# ---------------------------------------------------------------- façades : de vrais murs percés, étage par étage
def corniche(o,u,w,l,y,h,out,m,ext=(0,0),dent=True,mod=0):
    y+=.35*(abs(u[0])>abs(u[1])); q=lambda d:tuple(o[i]-u[i]*(d-.6)*ext[0] for i in range(3)); n=lambda d:l+(d-.6)*sum(ext)      # décalage infime : deux pièces d'angle ne partagent aucune face, sinon l'angle est rendu noir
    for a,b,c in((0,.22,.28),(.22,.5,.45),(.5,.8,.86),(.8,1,1)): L.boite(m,q(out*c),u,Z3,w,(0,y+h*a,0),(n(out*c),y+h*b,out*c))
    if dent:
        for i in range(int(l/20)): L.boite(m,o,u,Z3,w,(i*20+4,y+h*.28,0),(i*20+14,y+h*.5,out*.68))
    if mod:
        for i in range(int(l/mod)+1): L.boite(m,o,u,Z3,w,(i*mod+2,y-h*.35,0),(i*mod+13,y+h*.5,out*.75))
def facade(a,b,z0,niv,S,ext=(1,1)):
    """niv : liste d'étages de bas en haut. t = fen, arc (plein cintre), ogive, plein, vitrine, corniche, bandeau. e : épaisseur du mur devant les vitres"""
    l,u,w=repere(a,b); y=0; o=(a[0],a[1],z0+.2*(abs(u[0])>abs(u[1]))); e=S.get('e',15); T,M=S['pierre'],S['mur']; bx=lambda m,p,q:L.boite(m,o,u,Z3,w,p,q)
    for N in niv:
        h,t=N['h'],N.get('t','fen'); g0,g1=-e*ext[0] if ext[0]<.95 else 0,l+(e-.5)*ext[1]; MM=N.get('mur',M); TT=N.get('pierre',T)
        if t=='corniche': corniche(o,u,w,l,y,h,e+N.get('out',26),TT,ext,N.get('dent',True),N.get('mod',0)); y+=h; continue
        if t=='bandeau': bx(TT,(g0-5*ext[0],y,0),(g1+5*ext[1],y+h,e+7)); y+=h; continue
        m=N.get('marge',26); n=max(1,round((l-2*m)/N.get('pas',104))) if l-2*m>N.get('mini',44) else 0
        if t=='plein' or not n: bx(MM,(g0,y,0),(g1,y+h,e)); y+=h; continue
        p=(l-2*m)/n; fw=min(N.get('fw',54),p-14); y0=N.get('y0',26); fh=min(N.get('fh',84),h-y0-8); arc=t in('arc','ogive'); fl=max(20,fh-(fw/2 if t=='arc' else fw*.95 if arc else 0)); c0=lambda i:m+(i+.5)*p
        bx(MM,(g0,y,0),(g1,y+y0,e)); hs=y+y0+fl
        if not arc: bx(MM,(g0,hs,0),(g1,y+h,e))
        for i in range(n+1):
            x0=g0 if i==0 else c0(i-1)+fw/2; x1=g1 if i==n else c0(i)-fw/2; bx(MM,(x0,y+y0,0),(x1,hs,e))
            if arc: bx(MM,(x0,hs,0),(x1,y+h,e))
            if N.get('rust'):
                q=y
                while q<y+h-14: bx(TT,(x0,q+3,e-2),(x1,q+25,e+4)); q+=28
            if N.get('can') and x1-x0>26:
                for q in range(3): xm=x0+(x1-x0)*(q+.5)/3; bx(TT,(xm-3.4,y,e),(xm+3.4,y+h,e+5))
            if N.get('pile'):                                        # gros piliers de pierre à base moulurée, d'une baie à l'autre
                xa,xb=(x0-4,x0+34) if i==0 else (x1-34,x1+4) if i==n else ((x0+x1)/2-30,(x0+x1)/2+30); bx(MM,(xa,y,0),(xb,y+h,e+16))
                for za,zb_,d in((0,16,30),(16,26,23),(26,31,19)) if N['pile']==1 else ((h-16,h,24),(h-24,h-16,19)): bx(TT,(xa-d+16,y+za,0),(xb+d-16,y+zb_,e+d))
            if N.get('pil') and 0<i<n and i%N['pil']==0: xm=(x0+x1)/2; pw=N.get('pw',8); bx(TT,(xm-pw,y,0),(xm+pw,y+h,e+8)); [bx(noir_,(xm+d-2,y+18,0),(xm+d+2,y+h*.86,e+8.6)) for d in(-pw*.45,pw*.45) if N.get('rain')]
        for i in range(n):
            c=c0(i); x0,x1=c-fw/2,c+fw/2; r=R.random(); on=r<N.get('on',.32)*.66; G_=(N.get('vitre') if on or N.get('on',.32)>=1 else None) or ((chaude if R.random()<.6 else pale) if on else (verre if R.random()<.7 else verre2)); C_=None
            if arc:
                k=8; C_=[(c+fw/2*cos(pi*j/k),hs+fw/2*sin(pi*j/k)) for j in range(k+1)] if t=='arc' else [(c+fw/2-fw*(1-cos(1.047*j/4)),hs+fw*sin(1.047*j/4)) for j in range(5)]+[(c-fw/2+fw*(1-cos(1.047*j/4)),hs+fw*sin(1.047*j/4)) for j in range(3,-1,-1)]; k=len(C_)-1
                P=lambda q,d:tuple(o[j]+u[j]*q[0]+Z3[j]*q[1]+w[j]*d for j in range(3)); yh=y+h
                for j in range(k):
                    A_,B_=C_[j],C_[j+1]; L.poly(MM,[P(A_,e),P((A_[0],yh),e),P((B_[0],yh),e),P(B_,e),P(A_,0),P(B_,0)],[(0,1,2,3),(0,3,5,4)])
                    if N.get('orne',1): ca,cb=[((q[0]-c)*1.17+c,(q[1]-hs)*1.17+hs) for q in(A_,B_)]; L.poly(TT,[P(A_,e),P(ca,e),P(cb,e),P(B_,e),P(A_,e+5),P(ca,e+5),P(cb,e+5),P(B_,e+5)],[(4,5,6,7),(0,4,7,3),(1,2,6,5)])
                L.poly(G_,[P(q,1.5) for q in C_],[tuple(range(k+1))])
                if t=='arc' and N.get('orne',1): bx(TT,(c-6,hs+fw/2-3,e),(c+6,hs+fw/2+15,e+10))
            bx(G_,(x0,y+y0,0),(x1,hs,1.5))
            if R.random()<N.get('store',.4) and not N.get('vitre'): bx(store if not on else pale,(x0,hs-fl*R.uniform(.2,.6),0),(x1,hs,3))
            mx,my=N.get('croix',(1,2)); F=S.get('menu',menu); cd=N.get('cad',max(4,min(9,fw*.085))); mi=1.6 if mx*my>8 else 2
            for j in range(mx+1): q=x0+fw*j/mx; bx(F,(q-mi if 0<j<mx else (x0 if j==0 else x1-cd),y+y0,0),(q+mi if 0<j<mx else (x0+cd if j==0 else x1),hs+(fw*.42 if C_ and 0<j<mx else 0),5 if 0<j<mx else 8))
            for j in range(my+1): q=y+y0+fl*j/my; e_=cd*.5 if my%2==0 and j==my//2 else mi; bx(F,(x0,y+y0 if j==0 else q-(cd if j==my and not C_ else e_),0),(x1,y+y0+cd if j==0 else q+(0 if j==my and not C_ else e_),6 if j else 10))
            if C_ and N.get('cad'):                                  # dormant noir qui suit l'arc
                for A_,B_ in zip(C_,C_[1:]): L.poly(F,[P(A_,7),P(B_,7),P((c+(B_[0]-c)*.88,hs+(B_[1]-hs)*.88),7),P((c+(A_[0]-c)*.88,hs+(A_[1]-hs)*.88),7)],[(0,1,2,3)])
            if N.get('remplage'):                                    # grande ogive : lancette intérieure en Y
                a=fw*.27; yb,yt=hs-fw*.18,hs+fw*.44; T_=[(-a,y+y0),(-a,yb)]+[(-a*cos(t_),yb+(yt-yb)*sin(t_)**.8) for t_ in(.35,.7,1.05,1.35)]+[(0,yt)]
                for A_,B_ in zip(T_,T_[1:]):
                    for s_ in(1,-1): L.poly(F,[P((c+s_*(A_[0]-3.5),A_[1]),7),P((c+s_*(A_[0]+3.5),A_[1]),7),P((c+s_*(B_[0]+3.5),B_[1]+(5 if B_[0]>-a else 0)),7),P((c+s_*(B_[0]-3.5),B_[1]+(5 if B_[0]>-a else 0)),7)],[(0,1,2,3)])
                bx(F,(c-3.5,yt,0),(c+3.5,hs+fw*.86,7))
            bx(TT,(x0-7,y+y0-7,0),(x1+7,y+y0,e+7))
            if N.get('allege'):                                      # panneaux de pierre à losanges entre les étages d'une grande arcade, meneaux épais
                for q in range(1,N['allege']+1):
                    zc=y+y0+fl*q/N['allege']; bx(MM,(x0,zc-20,0),(x1,zc+20,9)); bx(TT,(x0,zc+16,0),(x1,zc+22,12)); bx(TT,(x0,zc-22,0),(x1,zc-17,11))
                    for j in range(mx): xc=x0+fw*(j+.5)/mx; plaque(TT,[(xc-17,zc-1),(xc,zc-11),(xc+17,zc-1),(xc,zc+10)],4,tuple(o[j_]+w[j_]*9 for j_ in range(3)),u,Z3,w)
                for j in range(1,mx): q=x0+fw*j/mx; bx(TT,(q-5,y+y0,0),(q+5,hs+fw*.4,10))
            if N.get('arch'):                                        # archivolte à trois ressauts posée sur une imposte moulurée
                R0=fw/2; ox=[o[j_]+u[j_]*c+Z3[j_]*hs for j_ in range(3)]
                for ra,rb,d in((1.0,1.13,e+4),(1.13,1.27,e+11),(1.27,1.37,e+19)):
                    for j in range(16): a0,a1=pi*j/16,pi*(j+1)/16; plaque(TT,[(R0*ra*cos(a0),R0*ra*sin(a0)),(R0*rb*cos(a0),R0*rb*sin(a0)),(R0*rb*cos(a1),R0*rb*sin(a1)),(R0*ra*cos(a1),R0*ra*sin(a1))],d,ox,u,Z3,w)
                hd=(p-fw)/2; [bx(TT,(xa-hd,hs+za,0),(xa+hd,hs+zb_,e+d)) for xa in(x0-hd,x1+hd) for za,zb_,d in((-34,-24,9),(-24,-8,5),(-8,2,16))]
            if N.get('losange'):                                     # allège de terre cuite à motif, entre deux étages
                bx(TT,(x0+2,y+1,0),(x1-2,y+y0-9,e+2)); [plaque(MM,[(c+d*10,y+2),(c+d*18,y+y0*.5-4),(c+d*4,y+y0*.5-4)],3,tuple(o[j_]+w[j_]*(e+2) for j_ in range(3)),u,Z3,w) for d in(-1,1)]
            if N.get('trav'): q=y+y0+fl*N['trav']; bx(F,(x0,q-17,0),(x1,q+17,9)); bx(F,(x0,q+13,0),(x1,q+19,13))
            if N.get('segment'):                                     # fenêtre à linteau en arc de cercle, clé et sommier
                for j in range(8): t0,t1=-.5+j/8,-.5+(j+1)/8; h0,h1=[hs+13-34*t*t for t in(t0,t1)]; plaque(TT,[(c+fw*1.16*t0,h0),(c+fw*1.16*t1,h1),(c+fw*1.16*t1,h1+13),(c+fw*1.16*t0,h0+13)],e+7,o,u,Z3,w); plaque(MM,[(c+fw*t0,hs-9),(c+fw*t1,hs-9),(c+fw*t1,h1-12),(c+fw*t0,h0-12)][::1],e,o,u,Z3,w) if abs(t0+t1)>.7 else None
                bx(TT,(c-8,hs+10,0),(c+8,hs+34,e+12))
            if N.get('harpe'):                                       # chaînage de blocs alternés autour de l'arcade
                for q in range(int((fl+14)/46)): d=30 if q%2 else 18; [bx(TT,(p,y+y0+q*46+1,e-2),(p_,y+y0+q*46+44,e+4)) for p,p_ in((x0-d,x0-.5),(x1+.5,x1+d))]
            if not arc and N.get('orne',1): bx(TT,(x0-6,hs,0),(x1+6,hs+9,e+5))
            if N.get('balcon') and i%2==0:
                bx(TT,(x0-12,y+y0-9,0),(x1+12,y+y0-2,e+26))
                for j in range(6): q=x0-10+(fw+20)*j/5; bx(fer,(q-1,y+y0-2,e+22),(q+1,y+y0+20,e+24))
                bx(fer,(x0-12,y+y0+19,e+21),(x1+12,y+y0+22,e+25))
        y+=h
    return y
def convexe(P,i):
    a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; d=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]); n=math.dist(a,b)*math.dist(b,c); s=max(-1,min(1,d/n)); return math.tan(math.asin(s)/2) if s>0 else 0
def ilot(P,z0,niv,S,saute=None,fond=0,toitz=None,para=20):
    """immeuble : noyau plein + façades sur les côtés non sautés. niv peut être une fonction(a,b) -> étages"""
    P=P if aire(P)>0 else P[::-1]; z1=0
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]
        if math.dist(a,b)<8 or (saute and saute(a,b)): continue
        N=niv(a,b) if callable(niv) else niv; z1=max(z1,z0+facade(a,b,z0,N,S,(convexe(P,i),convexe(P,(i+1)%len(P)))))
    z1=z1 or toitz; prisme(P,[],z0-fond,toitz or z1,S['mur'],toit,para=para,mrebord=S['pierre']); return z1
def arrondi(P,i,r,n=4):
    """remplace le sommet i par un arc de rayon r"""
    b=Vector(P[i]); a=(Vector(P[i-1])-b).normalized(); c=(Vector(P[(i+1)%len(P)])-b).normalized(); o=b+(a+c)*r; t0=atan2(*(b+a*r-o)[::-1]); t1=atan2(*(b+c*r-o)[::-1]); d=(t1-t0+pi)%(2*pi)-pi; return P[:i]+[(o.x+r*cos(t0+d*k/n),o.y+r*sin(t0+d*k/n)) for k in range(n+1)]+P[i+1:]
def dt(P): return [(-x,-y) for x,y in P]     # demi-tour
def arche(x0,x1,z0,zs,zt,m,y,ep,sens,moul=None,plat=1.0,axe='y',k=16,ex=2,lm=.1):
    """pan de mur percé d'une arche entre x0 et x1 (naissance zs, sommet zs+plat*r), du côté y, épaisseur ep ; axe='x' : mur est-ouest"""
    r=(x1-x0)/2; c=(x0+x1)/2; u,w=((0,1,0),(sens,0,0)) if axe=='y' else ((1,0,0),(0,sens,0)); o=(y,0,0) if axe=='y' else (0,y,0); P=lambda q,d:tuple(o[j]+u[j]*q[0]+Z3[j]*q[1]+w[j]*d for j in range(3)); se=lambda v:math.copysign(abs(v)**(2/ex),v); C_=[(c+r*se(cos(pi*j/k)),zs+plat*r*se(sin(pi*j/k))) for j in range(k+1)]     # ex > 2 : arche plate à coins arrondis
    for A_,B_ in zip(C_,C_[1:]):
        L.poly(m,[P(A_,0),P((A_[0],zt),0),P((B_[0],zt),0),P(B_,0),P(A_,-ep),P(B_,-ep),P((A_[0],zt),-ep),P((B_[0],zt),-ep)],[(0,1,2,3),(0,3,5,4),(4,5,7,6),(1,6,7,2)])
        if moul: q=[((v[0]-c)*(1+lm)+c,(v[1]-zs)*(1+lm*1.2)+zs) for v in(A_,B_)]; L.poly(moul,[P(A_,-6),P(q[0],-1),P(q[1],-1),P(B_,-6),P(A_,14),P(q[0],14),P(q[1],14),P(B_,14)],[(4,5,6,7),(0,4,7,3),(1,2,6,5)])
# ---------------------------------------------------------------- îlots
def F(h=118,**k): return dict(h=h,**k)
def CO(h,out=26,**k): return dict(t='corniche',h=h,out=out,**k)
BD=dict(t='bandeau',h=12)
OGIV=verre_allume('lum ogive',(206,178,110),.13); VITRAIL=vitrail('vitrail',.34); VITRAILS=vitrail('vitrail haut',.1); TERRA=peint('platre terracotta',(142,96,72),None,aplats=.12,coulures=.1,fissures=.2); PLINTHE=peint('plinthe du hall',(52,56,50),None,sale=.2); PECHE=vitre_peinte('lum peche',(226,170,120),(104,66,48),.17); VITRP=vitre_peinte('lum devanture pale',(246,212,164),(150,104,74),.42)
VITR=vitre_peinte('lum vitrine',(226,176,116),(96,60,40),.2,.7,.75)
BO=dict(mur=BOISN['mur'],pierre=BOISN['pierre'])
CATB=mat('brun catalyst',(82,62,54),.9,tex='concrete_wall_006')
BAS={   # du trottoir (388) à 700, par quartier
 'hotel':(HOTELB,[F(26,t='plein'),F(148,fw=52,fh=112,pas=104,rust=1,y0=18,croix=(2,4),on=.5),F(108,fw=52,fh=72,pas=104,rust=1),CO(30,24)]),
 'oracle':(ORA,[F(34,t='plein',**BO),F(266,fw=158,fh=236,pas=256,y0=16,croix=(3,4),cad=11,on=1.6,store=0,orne=0,can=1,vitre=VITR,**BO),F(12,t='plein',**BO)]),
 'sel':(SELB,[F(140,fw=64,fh=96,pas=158,y0=34,on=.3,pile=1),F(144,fw=64,fh=104,pas=158,y0=20,on=.2,pile=2),CO(28,30)]),
 'nu':(famille('mur nu',(92,64,58),'concrete_wall_006',300,.7,1.12),[F(24,t='plein'),F(286,t='plein'),BD]),
 'brun':(BRUN,[F(24,t='plein'),F(150,fw=62,fh=112,pas=118,on=.45,rust=1),F(110,fw=62,fh=80,pas=118,on=.4),CO(28,22)]),
 'club':(SOMBRE,[F(20,t='plein',mur=BOISN['mur']),F(150,fw=96,fh=120,pas=120,on=.35,mur=BOISN['mur'],pierre=BOISN['pierre']),CO(18,18,pierre=BOISN['pierre']),F(112,fw=48,fh=78,pas=96),BD]),
 'brique':(ROUGE,[F(20,t='plein'),F(150,fw=70,fh=110,pas=110,on=.5),CO(20,18),F(122,fw=46,fh=80,pas=92)]),
 'goth':(GOTH,[F(20,t='plein',mur=CATB),F(186,fw=62,fh=150,pas=104,y0=22,on=1.6,croix=(2,3),store=0,orne=0,pil=1,vitre=PECHE,mur=CATB),CO(22,16),F(84,t='plein',mur=CATB)])}
NOM={13:'hotel',16:'hotel',18:'goth',10:'oracle',14:'oracle',15:'oracle',17:'oracle',12:'oracle',11:'brique',9:'sel',3:'nu',0:'brique',1:'brique',4:'brun',5:'brun',6:'brun',7:'brique',8:'brique',2:'club'}
COQUE=[[(-1476,652),(-686,652),(-690,1944),(-1136,1944),(-1524,1580)],[(554,868),(788,648),(1836,648),(1836,1540),(2718,1540),(2718,2128),(2304,2560),(884,2560),(560,2340)]]; COQUE+=[dt(COQUE[0]),dt(COQUE[1])]; COQUE[2]=[(592,-1000),(940,-640),(1632,-640),(1632,-1944),(592,-1944)]
def interieur(x,y): return any(dedans(x,y,q) for q in COQUE)
REBORD=mat('rebord de toit',(132,142,166),.85,emi=.05,brosse=.2,sale=0)      # vu du dessus la nuit, un liseré pâle dessine chaque bâtiment
for i,(e,_) in enumerate(J['bats']):
    S,N=BAS[NOM[i]]; e=e if aire(e)>0 else e[::-1]; e=[(-580 if i==18 and x>-700 else x,y) for x,y in e]
    marchand=(None,[F(26,t='plein'),F(222,fw=150,fh=190,pas=176,y0=14,croix=(4,4),on=1.6,store=0,orne=0,can=1,vitre=VITRP),F(20,t='plein'),CO(44,26)])
    if i==18: e=[(-1340,2130),(-560,2130),(-560,2600),(-1340,2600)]
    if i in(13,16): k=next(k for k,p in enumerate(e) if hypot(p[0]+686,p[1]-(652 if i==13 else 1944))<12); e=arrondi(e,k,130,3)
    def niv(a,b,N=N,i=i):
        l,u,w=repere(a,b)
        if i==17 and w[1]>.5 and w[0]<-.2 or i==2 and w[1]<-.3 and w[0]>.2: return [dict(n,mur=FER_BLEU['mur'],pierre=FER_BLEU['pierre']) for n in marchand[1]]
        if i in(13,16) and l<100: return N                 # angles arrondis de l'hôtel : même appareil que la façade
        if i==18 and w[1]<-.9: return [F(290,t='plein',mur=CATB),CO(22,20)]          # mur aux deux affiches
        return [*([F(90,t='plein',mur=PLINTHE),F(32,t='plein',mur=TERRA)] if a[0]>0 and a[1]<0 else [F(12,t='plein',mur=menu),F(110,t='plein',mur=(BOISN['mur'] if a[1]>0 else TERRA) if a[0]>0 else BLAFARD)]),BD,F(178,t='plein',mur=(ORA['mur'] if a[1]>0 else TERRA) if a[0]>0 else BLAFARD)] if interieur((a[0]+b[0])/2+w[0]*46,(a[1]+b[1])/2+w[1]*46) else N
    h=ilot(e,hi,niv,S,lambda a,b:abs(a[1])>2550 and abs(b[1])>2550 or max(abs(a[0]),abs(b[0]))>2690,60+(hi-lo),toitz=700,para=6); seulement('haut',lambda:(prisme(e,[],690,712,S['mur'],TOITS[i%3],para=8,mrebord=REBORD),[B(REBORD,x-17,y-17,690,x+17,y+17,704) for x,y in e]))
for e,_ in J['murs']: prisme(e,[],lo-60,640,ROUGE['mur'],toit)
COUVERTS=((-2740,679,-1865,1459),(2060,-1448,2606,-713),(1950,690,2400,1085),(-1548,824,-1130,1120),(1364,-1290,1700,-830),(-2290,-1075,-1830,-745),(-2150,-2460,-1885,-2050),(1970,2080,2180,2430))
def couvertures():
    """vu du dessus : un toit sur les cours et les pièces hors de la lane ; seuls les passages voûtés jouables restent ouverts"""
    for (x0,y0,x1,y1),S in zip(COUVERTS,(ROUGE,ROUGE,ROUGE,HOTELB,SELB,ROUGE,SOMBRE,ROUGE)):
        prisme([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[],lo,746,S['mur'],TOITS[1],para=8,mrebord=REBORD)      # plus haut que le muret de l'immeuble qu'il recouvre
seulement('haut',couvertures)
CATA=[(-1340,2130),(-560,2130),(-560,3050),(-1340,3050)]
def tour_gothique():
    """gratte-ciel au-dessus du CATALYST : nervures continues, lancettes hautes comme trois étages, deux retraits"""
    OG=lambda h,fw,pas,on,**k: F(h,t='ogive',fw=fw,fh=h-20,pas=pas,y0=10,on=on,store=.12,marge=16,orne=1,**k)
    for r,z0,niv in((0,726,[F(24,t='plein'),F(150,t='ogive',fw=62,fh=124,pas=78,y0=12,on=.45,croix=(2,1),store=0,vitre=PECHE),CO(30,26),OG(1120,158,187,1.6,croix=(1,1),cad=6,remplage=1,vitre=VITRAIL),F(34,t='plein')]),(50,2084,[F(900,fw=92,fh=880,pas=170,y0=8,on=1.6,croix=(4,5),store=0,orne=0,vitre=VITRAILS),CO(26,14)]),(130,3010,[F(700,fw=70,fh=680,pas=150,y0=8,on=1.6,croix=(3,4),store=0,orne=0,vitre=VITRAILS),CO(40,24)])):
        x0,y0,x1,y1=-1340+r,2130+r,-560-r,3050-r; P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; z1=ilot(P,z0,niv,GOTH,para=30)
        for a,b in zip(P,P[1:]+P[:1]):
            l,u,w=repere(a,b); n=max(1,round((l-(32 if not r else 52))/(187 if not r else 170 if r<100 else 150)))
            for k in range(n+1): d=(16 if not r else 26)+(l-(32 if not r else 52))*k/n; o=(a[0]+u[0]*d,a[1]+u[1]*d,z0); L.boite(GOTH['mur'],o,u,Z3,w,(-13,0 if r else 210,4),(13,z1-z0+34,13)); L.boite(GOTH['pierre'],o,u,Z3,w,(-5,0 if r else 210,12),(5,z1-z0+50,18)); tour(o[0]+w[0]*20,o[1]+w[1]*20,z1+34,[(13,0),(2,54)],GOTH['pierre'],4,False,pi/4)
            if not r:                                                # couronne en étoile : la pierre se tend d'une nervure à l'autre
                for k in range(n):
                    d0,d1=[16+(l-32)*q/n for q in(k,k+1)]; top=[(d0+(d1-d0)*t,150*(2*t-1)**2+(26 if t in(0,1) else 0)) for t in [j/10 for j in range(11)]]; plaque(GOTH['mur'],[(d0,-60)]+top[:6]+[((d0+d1)/2,-60)],30,(*a,z1+20),u,Z3,w); plaque(GOTH['mur'],[((d0+d1)/2,-60)]+top[5:]+[(d1,-60)],30,(*a,z1+20),u,Z3,w)
ROUILLE=peint('enduit brun-rouge',(134,76,54),None,aplats=.12,fissures=.3,coulures=.2); ROUILLEC=peint('enduit brun-rouge moulures',(150,90,66),None,aplats=.08); BRUNM=mat('menuiserie brune',(40,34,32),.7,brosse=.1)
def hauts():
    """les étages au-dessus de 700, qui recouvrent halls et passages"""
    def hot(a,b):
        if math.dist(a,b)<130: return [F(14,t='plein'),F(230,fw=36,fh=140,pas=60,marge=2,mini=20,on=.8,croix=(2,2)),F(28,t='plein',mur=HOTEL['pierre']),F(230,fw=36,fh=128,pas=60,marge=2,mini=20,on=.6,croix=(2,2)),CO(40,34),F(164,fw=36,fh=108,pas=60,marge=2,mini=20,on=.6),F(164,fw=36,fh=108,pas=60,marge=2,mini=20,on=.4),CO(34,60,pierre=OR_,dent=False)]
        return [F(14,t='plein'),F(488,t='arc',fw=126,fh=318,pas=196,y0=120,croix=(3,1),cad=10,on=.8,store=0,orne=0,arch=1,trav=.6,rust=1,marge=30,vitre=PECHE),CO(40,34),F(164,fw=42,fh=112,pas=96,y0=22,on=.6,croix=(1,2)),F(164,fw=42,fh=112,pas=96,y0=26,on=.45,croix=(1,2),balcon=1),CO(34,60,pierre=OR_,dent=False)]
    P=arrondi(arrondi(COQUE[0],1,110,3),5,120,3); z=ilot(P,700,hot,dict(HOTEL,menu=BRUNM),para=0); toit_hotel(P,z)
    # l'Oracle : tour bleutée, pan coupé aveugle pour le visage
    def ora(a,b):
        c=abs(math.dist(a,b)-hypot(234,220))<30 and a[0]<800
        return ([CO(26,22),F(150,t='plein')] if c else [F(26,t='plein',**BO),F(100,fw=158,fh=70,pas=256,y0=14,croix=(3,1),cad=9,on=0,store=0,orne=0,can=1,**BO),F(84,t='plein',**BO),CO(36,34,pierre=BOISN['pierre'])])+sum(([(F(138,t='plein') if k<2 else F(138,fw=44,fh=92,pas=78,on=.1,orne=0)) if c else F(138,fw=48,fh=92,pas=94,on=.14,pil=2,orne=0)]*(4 if k<1 else 3)+[BD] for k in range(3)),[])+[CO(56,46,mod=36)]
    ilot([(554,868),(788,648),(1420,648),(1420,1720),(554,1720)],700,ora,ORA)
    for P,z,n in(([(650,950),(840,764),(1330,764),(1330,1620),(650,1620)],2250,5),([(740,1020),(900,860),(1240,860),(1240,1540),(740,1540)],3080,5)): ilot(P,z,[F(40,t='plein'),F(200,t='arc',fw=70,fh=160,pas=120,on=.3,croix=(2,3))]+[F(128,fw=46,fh=88,pas=92,on=.14,pil=2,orne=0)]*n+[CO(60,50,mod=36)],ORA)
    ilot([(560,1720),(1420,1720),(1836,1720),(2718,1720),(2718,2128),(2304,2560),(1480,2920),(1050,2590),(560,2340)],700,[CO(24,30)]+[F(284,fw=76,fh=226,pas=118,y0=24,croix=(2,3),on=1.15,store=.25,segment=1,pil=2,pw=15,rain=1,orne=0,trav=.72)]*4+[BD,F(186,fw=58,fh=130,pas=100,on=1.0,segment=1,orne=0,pil=3,pw=19,rain=1),CO(66,60,mod=34)],MINUIT); comble([(560,1720),(1420,1720),(2718,1720),(2718,2128),(2304,2560),(1480,2920),(1050,2590),(560,2340)],2140,330,110,400)
    ilot([(1420,648),(1836,648),(1836,1540),(2718,1540),(2718,1720),(1420,1720)],700,[CO(26,24),F(150,fw=60,fh=108,pas=120,on=.3)]+[F(134,fw=52,fh=92,pas=104,on=.3,pil=2,orne=0)]*2+[CO(48,40,mod=36)],ORA)
    # Salt & Chalk : pierre dorée, grandes arcades, large corniche
    haut_=[CO(24,16),F(64,fw=34,fh=40,pas=66,y0=14,on=.2,orne=0),CO(32,40,mod=30),CO(62,88,dent=False)]; T3=lambda **k:F(158,fw=84,fh=118,pas=112,y0=24,croix=(1,2),on=.08,pil=3,store=.5,**k)
    def sel(a,b):
        l=math.dist(a,b)
        if 300<l<460: return [F(16,t='plein'),F(612,t='arc',fw=236,fh=584,pas=380,y0=12,croix=(3,9),on=.12,store=0,orne=0,arch=1,harpe=1,allege=3),*haut_]
        n=max(1,round(l/300)); p=(l-52)/n; t3=lambda **k:dict(T3(**k),pas=p/3,fw=min(84,p/3-22))          # travées de trois fenêtres entre pilastres, un grand arc au sommet de chacune (B054)
        return [F(16,t='plein'),t3(),t3(),F(296,t='arc',fw=p*.8,fh=276,pas=p,y0=10,croix=(3,3),cad=8,on=.12,store=0,orne=0,arch=1,pil=1,pw=10,allege=1),*haut_] if l>200 else [F(628,t='plein'),*haut_]
    ilot([(672,-917),(592,-1085),(592,-1944),(1250,-1944),(1250,-640),(940,-640)],700,sel,SEL)
    ilot([(1252,-1944),(1632,-1944),(1632,-642),(1252,-642)],700,[F(20,t='plein')]+[F(208,fw=104,fh=158,pas=182,y0=22,croix=(1,2),on=.12,store=.55,orne=0,pil=1,pw=16),F(16,t='plein')]*3+[F(80,t='plein'),CO(40,34)],dict(mur=ROUILLE,pierre=ROUILLEC,menu=BRUNM))
    for x,z,h in((1346,742,150),(1530,966,120)):           # panneaux arrachés, vitres noires (B067, B087)
        B(noir_,x-50,-634,z,x+50,-626,z+150); L.poly(mat('panneau arrache',(150,150,150),.8),[(x-48,-622,z+150),(x+30,-618,z+150),(x+44,-612,z+150-h*.4),(x-10,-606,z+150-h*.62),(x-40,-610,z+150-h*.95)],[(0,1,2,3,4),(4,3,2,1,0)])
    ilot([(720,-1130),(720,-1930),(1600,-1930),(1600,-800),(1050,-800)],1500,([F(128,fw=48,fh=88,pas=92,on=.32,pil=2,orne=0)]*4+[BD])*5+[F(210,t='arc',fw=60,fh=170,pas=100,on=.4,pil=2),CO(60,60,mod=36)],TOURB)
    # sud-est : immeuble à colonnes géantes et son bandeau MIDAS
    P=[(634,-2150),(634,-3030),(1324,-3030),(1324,-2150)]; ilot(P,700,[F(60,t='plein'),CO(16,14),F(150,t='plein'),CO(20,20),F(900,fw=44,fh=860,pas=110,y0=10,croix=(2,16),on=.1,store=0,orne=0),CO(30,40),F(110,fw=40,fh=70,pas=110),CO(60,60)],GRIS)
    for a,b in((P[1],P[0]),(P[0],P[3])):
        l,u,w=repere(a,b); w=(-w[0],-w[1],0) if (a,b)==(P[1],P[0]) else w; w=(-1,0,0) if a==P[1] else (0,1,0)
        for k in range(int((l-30)/110)+1): d=26+k*(l-52)/int((l-30)/110); tour(a[0]+u[0]*d+w[0]*26,a[1]+u[1]*d+w[1]*26,946,[(34,0),(34,14),(27,22),(26,440),(23,860),(32,880),(36,900)],GRIS['pierre'],16)
    B(mat('bandeau midas',(206,196,172),.8,emi=.12),592,-2920,778,622,-2280,924); [B(fer,590,y,778,593,y+2,924) for y in range(-2920,-2279,58)]; [B(fer,590,-2920,z,593,-2280,z+2) for z in(814,850,886)]; titre('MIDAS',586,-2600,851,560,118,mat('noir midas',(26,24,30),.6),-90,'Medium',6)
    # sud-ouest : grès brun (Astral), puis l'îlot de la boîte de nuit
    def bru(a,b):
        c=abs(math.dist(a,b)-hypot(234,220))<30 and a[0]>-800; b_=dict(mur=BRUN['mur'],pierre=BRUN['pierre']); w1=dict(fw=50,fh=100,pas=92,y0=16,orne=0,pil=2,losange=1)
        return [BD,F(166,t='plein',**b_) if c else F(166,fw=62,fh=120,pas=118,y0=20,on=.35,rust=1,**b_),CO(47,58,mod=26,**b_)]+[F(128,t='plein') if c else F(128,on=.4,**w1)]*3+[BD]+sum(([F(128,t='plein') if c else F(128,on=.4,**w1)]*3+[BD] for _ in range(6)),[])+[F(170,t='plein') if c else F(170,on=.4,**w1)]+[F(230,t='arc',fw=56,fh=190,pas=92,on=.45,pil=2),CO(70,70,mod=36)]
    ilot(dt([(554,868),(788,648),(1420,648),(1420,1546),(530,1546)]),700,bru,TOURB)
    ilot([(-530,-1546),(-1420,-1546),(-2656,-1548),(-2656,-2120),(-2240,-2556),(-1480,-2900),(-1050,-2590),(-530,-2340)],700,[F(330,t='arc',fw=150,fh=290,pas=236,croix=(4,6),on=.1,store=0),CO(24,20)]+[F(120,fw=46,fh=84,pas=92,on=.25)]*4+[CO(50,40)],ROUGE); ilot([(-600,-1560),(-1400,-1560),(-1400,-2300),(-600,-2300)],1550,([F(128,fw=46,fh=88,pas=92,on=.25,pil=2,orne=0)]*4+[BD])*3+[CO(60,50)],TOURB); passerelle()
    ilot(dt([(1420,648),(1836,648),(2658,650),(2658,1012),(1420,1012)]),700,[F(116,fw=46,fh=78,pas=96,on=.4)]*4+[CO(40,30)],ROUGE)
    ilot(CATA,700,[CO(26,20)],GOTH); tour_gothique()
    ilot(arrondi([(1788,-1910),(1788,-2700),(2256,-2700),(2256,-1910)],0,60,2),700,[F(116,fw=44,fh=78,pas=88)]*8+[CO(40,30)],GRIS)
    # plafonds et voûtes des halls
    for s,x0,x1,y0,y1 in((1,-1476,-686,1048,1654),(1,-1476,-620,-1546,-1040),(1,560,1454,1240,1560),(1,560,1400,1890,2150),(1,-1720,-560,-2150,-1870),(1,592,1632,-1650,-1000)): B(BLAFARD,x0+4,y0,694,x1-4,y1,702)
def comble(P,z,h,ret,pas):
    """toit brisé en ardoise : pan raide, grandes lucarnes de pierre à fronton, terrasse"""
    P=P if aire(P)>0 else P[::-1]; n=len(P); cx_=sum(p[0] for p in P)/n; cy_=sum(p[1] for p in P)/n; k_=lambda p:(lambda d:(p[0]+(cx_-p[0])*ret/d,p[1]+(cy_-p[1])*ret/d))(hypot(cx_-p[0],cy_-p[1])); Q=[k_(p) for p in P]
    for i in range(n):
        a,b,c,d=P[i],P[(i+1)%n],Q[(i+1)%n],Q[i]; L.poly(ARDO,[(*a,z-4),(*b,z-4),(*c,z+h),(*d,z+h)],[(0,1,2,3)]); l,u,w=repere(a,b)
        N_=max(1,round(l/pas)) if l>pas*.6 else 0; m=MINUIT['pierre']
        for j in range(N_):                  # lucarne à trois baies : piédroits, fronton creux, petite baie de chaque côté de la grande ; rampants de pierre entre deux lucarnes
            t=(j+.5)*l/N_; o=(a[0]+u[0]*t,a[1]+u[1]*t,z); bx=lambda q,x0,y0,d0,x1,y1,d1:L.boite(q,o,u,Z3,w,(x0,y0,d0),(x1,y1,d1))
            bx(MINUIT['mur'],-126,0,-170,126,262,-10)
            for x0,x1,d in((-138,-112,4),(112,138,4),(-72,-54,0),(54,72,0)): bx(m,x0,0,-14,x1,250,d); bx(m,x0-4,0,-14,x1+4,22,d+5); bx(m,x0-4,232,-14,x1+4,250,d+5)
            bx(m,-148,250,-170,148,266,10); bx(m,-142,266,-170,142,276,4)
            for x0,x1 in((-106,-78),(-48,48),(78,106)):
                bx(PECHE if R.random()<.85 else verre,x0,34,-14,x1,226,-8); bx(menu,x0,126,-14,x1,133,-3); [bx(menu,x,34,-14,x+4,226,-3) for x in(x0,x1-4)]; [bx(menu,x0,y,-14,x1,y+5,-3) for y in(34,221)]
            pt=lambda c_,h_,d_:tuple(o[q]+u[q]*c_+Z3[q]*h_+w[q]*d_ for q in range(3)); L.poly(m,[pt(*q) for q in((-150,276,8),(150,276,8),(0,346,8),(-150,276,-190),(150,276,-190),(0,346,-190))],[(0,1,2),(0,2,5,3),(1,4,5,2)]); plaque(MINUIT['mur'],[(-108,284),(108,284),(0,332)],3,tuple(o[q]+w[q]*8 for q in range(3)),u,Z3,w)
            for d in(-1,1): L.poly(m,[pt(c_,h_,d_) for d_ in(-60,2) for c_,h_ in((d*138,0),(d*196,0),(d*196,18),(d*164,40),(d*146,96),(d*138,150))],[tuple(range(6)),tuple(range(11,5,-1))]+[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)])      # rampant courbe
        for j in range(N_+1): t=j*l/N_ if N_ else 0; o=(a[0]+u[0]*t,a[1]+u[1]*t,z); [L.boite(m,o,u,Z3,w,(-34-e,h0,-60),(34+e,h1,6+e)) for h0,h1,e in((0,60,0),(60,72,7))] if N_ else None
    L.poly(ARDO,[(*q,z+h) for q in Q],[tuple(range(n))])
def passerelle():
    """galerie couverte entre les deux tours du sud : arche surbaissée, rangée de fenêtres éclairées, toit d'ardoise, visages sculptés sous les naissances"""
    x0,x1,y0,y1=-600,740,-1960,-1790; m=TOURB['mur']; t=TOURB['pierre']; arche(x0+60,x1-60,2440,2520,2760,m,y1,y1-y0,1,t,.27,axe='x',k=24); B(m,x0,y0,2440,x0+60,y1,2760); B(m,x1-60,y0,2440,x1,y1,2760)
    for a,b in(((x1,y1),(x0,y1)),((x0,y0),(x1,y0))): facade(a,b,2760,[BD,F(200,fw=62,fh=140,pas=150,y0=30,croix=(2,3),on=1.6,store=0,orne=0,pil=1,vitre=PECHE),CO(36,30)],TOURB,(0,0))
    B(m,x0,y0+4,2760,x1,y1-4,3000); extrude(ARDO,[(3000,-40),(3054,85),(3000,210)],x1-x0,(x0,y0,0),X3,Z3,Y3)
    for s,x in((1,x0+70),(-1,x1-70)):       # visage de profil tourné vers la rue : front, nez, bouche ouverte, menton
        for y in(y1-14,): tour(x+s*6,y,2210,[(20,0),(44,30),(60,90),(70,170),(96,236),(120,262),(124,300)],t,16,ex=.9); sphere(x+s*52,y,2360,24,t,1.4,0,2); sphere(x+s*66,y,2330,17,t,.8,0,2); sphere(x+s*50,y,2288,18,t,.5,0,2); sphere(x+s*44,y,2246,20,t,.7,0,2); sphere(x+s*46,y,2268,13,noir,.7,0,1); [sphere(x+s*42,y+d,2392,18,t,.45,0,2) for d in(-22,22)]
def toit_hotel(P,z):
    """toit de l'hôtel : dômes nervurés sur tambours blancs, large pignon blanc à épaulements, comble d'ardoise à deux étages, épis de bronze vert (HD)"""
    bl=HOTEL['pierre']; v=mat('bronze vert',(46,140,142),.55,.1,brosse=.3); b2=peint('enduit blanc',(196,196,188),fissures=.2,coulures=.2); b3=peint('tambour',(124,126,122),fissures=.2,coulures=.2); fin=[(20,0),(20,14),(12,18),(10,30),(24,38),(26,46),(14,54),(10,62),(18,74),(18,84),(10,92),(7,104),(13,130),(9,170),(5,200),(8,206),(3,214),(1,234)]
    epi=lambda x,y,z,k=1: tour(x,y,z,[(a*k,b*k) for a,b in fin],v,12)
    for x,y,r in((-806,776,122),(-806,1826,122),(-1370,770,108)):
        PR_=[(1,348),(1.07,405),(1.05,470),(.94,536),(.74,592),(.47,640),(.28,684),(.2,750),(.1,840)]; tour(x,y,z-6,[(r,0),(r,196)],b3,32)      # bulbe noir très pentu, terminé en pointe (B124, B128); tour(x,y,z,[(r+6,190),(r+12,200),(r+26,214),(r+26,226),(r+6,240)],bl,32); tour(x,y,z,[(r-2,238),(r-2,318),(r+10,326),(r+10,342),(r,348)]+[(r*a,b) for a,b in PR_],ARDN,32)
        [tube([(x+(r*q+2)*cos(a),y+(r*q+2)*sin(a),z+b) for q,b in PR_],4,ZINCB) for a in [pi*k/6 for k in range(12)]]; tour(x,y,z+830,[(16,0),(14,10),(10,20)],ZINCB,12); epi(x,y,z+846,.62)
    y0,y1,x=1186,1634,-716; ym=(y0+y1)/2; G_=[(224,0),(116,372),(128,372),(128,396),(98,404),(7,650)]; prof=[(ym-a,b) for a,b in G_]+[(ym+a,b) for a,b in G_[::-1]]     # pignon : pentes raides, épaulement, pointe
    plaque(b2,prof,34,(x-34,0,z+40),Y3,Z3,X3); g2=[(238,-4),(130,366),(142,366),(142,408),(112,416),(0,690)]; q2=[(ym-a,b) for a,b in g2]+[(ym+a,b) for a,b in g2[-2::-1]]; plaque(ARDO,q2,330,(x-366,0,z+40),Y3,Z3,X3)
    for a,b in zip(q2,q2[1:]): l=math.dist(a,b); u=(0,(b[0]-a[0])/l,(b[1]-a[1])/l); L.boite(ARDO,(x-40,a[0],z+40+a[1]),u,X3,(0,-u[2],u[1]),(-3,0,-9),(l+3,58,9))      # bordure d'ardoise en relief
    for a,b,c,d in((ym-15,ym+15,404,560),(ym-24,ym+24,34,196),(ym-86,ym-68,34,128),(ym+68,ym+86,34,128)): B(noir,x,a,z+40+c,x+3,b,z+40+d); [B(bl,x+1,p,z+36+c,x+8,p+6,z+46+d) for p in(a-6,b)]; B(bl,x+1,a-9,z+34+c,x+11,b+9,z+41+c)
    B(bl,x-40,y0-64,z,x+16,y1+64,z+62); B(b2,x-44,y0-70,z+62,x+22,y1+70,z+74); B(bl,x+10,ym-70,z+40,x+52,ym+70,z+54); B(bl,x+38,ym-74,z+104,x+54,ym+74,z+116); [tour(x+46,ym-62+q*20.6,z+54,[(5,0),(8,14),(4,30),(6,50)],bl,8) for q in range(7)]; [B(bl,x+36,ym+d-7,z+54,x+54,ym+d+7,z+120) for d in(-68,68)]
    for y in(y0-30,y1+30): B(bl,x-32,y-24,z+74,x+14,y+24,z+92); epi(x-8,y,z+92,1.12)
    B(ARDO,x-150,ym-46,z+300,x-62,ym+46,z+800); B(ZINCB,x-160,ym-56,z+770,x-52,ym+56,z+800); epi(x-106,ym,z+800,1.35)
    c=(-1100,1290); Q=[(-1440,712),(-752,712),(-752,1890),(-1130,1890),(-1440,1560)]; ins=lambda k,m: [(p[0]+(c[0]-p[0])*k,p[1]+(c[1]-p[1])*m) for p in Q]      # combles d'ardoise à deux étages, corniche de zinc entre les deux
    for (P0,z0),(P1,z1),m in(((Q,-4),(ins(.2,.1),470),ARDN),((ins(.17,.08),470),(ins(.17,.08),500),ZINCB),((ins(.24,.13),500),(ins(.42,.26),860),ARDN),((ins(.38,.23),860),(ins(.38,.23),896),ZINCB)):
        for i in range(5): j=(i+1)%5; L.poly(m,[(*P0[i],z+z0),(*P0[j],z+z0),(*P1[j],z+z1),(*P1[i],z+z1)],[(0,1,2,3)])
        L.poly(m,[(*q,z+z1) for q in P1],[(0,1,2,3,4)])
    for p in ins(.36,.22)[1:3]: B(ARDO,p[0]-38,p[1]-38,z+800,p[0]+38,p[1]+38,z+980); B(ZINCB,p[0]-46,p[1]-46,z+966,p[0]+46,p[1]+46,z+984); epi(*p,z+984,1.35)
def mansarde(P,z):
    """toit noir gothique de l'hôtel : pans raides, lucarnes, flèches, réservoir cylindrique"""
    n=len(P); cx_=sum(p[0] for p in P)/n; cy_=sum(p[1] for p in P)/n; Q=[(p[0]+(cx_-p[0])*.16,p[1]+(cy_-p[1])*.1) for p in P]
    for i in range(n): a,b,c,d=P[i],P[(i+1)%n],Q[(i+1)%n],Q[i]; L.poly(ARDO,[(*a,z-4),(*b,z-4),(*c,z+210),(*d,z+210)],[(0,1,2,3)])
    L.poly(ARDO,[(*q,z+210) for q in Q],[tuple(range(n))])
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; l,u,w=repere(a,b); k=max(1,int(l/150))
        for j in range(k):
            t=(j+.5)*l/k; o=(a[0]+u[0]*t,a[1]+u[1]*t,z)
            if l>120: L.boite(ARDO,o,u,Z3,w,(-26,0,-60),(26,96,-6)); L.boite(chaude if R.random()<.5 else verre,o,u,Z3,w,(-16,14,-6),(16,76,-4)); L.poly(ARDO,[tuple(o[q]+u[q]*c+Z3[q]*h+w[q]*d for q in range(3)) for c,h,d in((-32,94,0),(32,94,0),(0,170,-20),(-32,94,-80),(32,94,-80),(0,170,-80))],[(0,1,2),(0,2,5,3),(1,4,5,2)])
        if i%2==0: cyl(a[0]*.985,a[1],z-6,26,150,ARDO,22,8); cyl(a[0]*.985,a[1],z+140,34,190,ARDO,1,8)
    for x,y,r,h in((-820,800,60,300),(-820,1760,64,320),(-1000,1300,90,260),(-1240,900,50,280)): cyl(x,y,z+150,r,h,ARDO,r*.9,12); cyl(x,y,z+150+h,r*1.15,h*.8,ARDO,1,12)
    cyl(-800,1130,z+120,96,230,HOTEL['mur'],96,24); cyl(-800,1130,z+350,108,26,ARDO); cyl(-800,1130,z+376,100,120,ARDO,4,24)
ARDN=peint('ardoise noire',(34,42,50),'brique',(38,17),.62,ecart=.14,trait=.45,aplats=.16,sale=0,fissures=0,coulures=0); ARDO=peint('ardoise',(50,64,74),'brique',(38,17),.62,ecart=.14,trait=.45,aplats=.16,sale=0,fissures=0,coulures=0); ZINCB=mat('zinc sombre',(58,72,82),.55,.15,brosse=.3); noir=mat('noir laque',(26,25,32),.4)
seulement('photo',hauts)
# murs percés au-dessus des ouvertures (388-700)
ASTR=peint('pierre astral',(134,106,88),None,aplats=.06,teinte=.08,usure=.8,fissures=0,coulures=.08,sale=.25)
def ouverture(x,y0,y1,z1,S,sens): B(S['mur'],*sorted((x,x-sens*60))[:1],y0,z1,max(x,x-sens*60),y1,700)
arche(1050,1652,hi,556,700,HOTELB['mur'],-672,70,1,None,.44,ex=3.6); arche(-1652,-1050,hi,556,700,SELB['mur'],578,70,-1,SELB['pierre'],.44,ex=3.6)
for y0,y1 in((1036,1050),(1652,1664)): B(HOTELB['mur'],-742,y0,hi,-672,y1,700)
arche(-1424,-1212,hi,700,860,ASTR,-486,90,1,ASTR,1.0); B(ASTR,-576,-1470,hi,-486,-1424,860); B(ASTR,-576,-1212,hi,-486,-1130,860); L.boite(ASTR,(0,0,0),X3,Y3,Z3,(-576,-1484,860),(-470,-1116,884)); B(BRUN['pierre'],-560,-1424,606,-492,-1212,628); B(mat('tympan',(214,168,136),.8,emi=.22,brosse=.2),-536,-1420,628,-530,-1216,808)
for q in range(5): t=pi*(q+1)/6; L.boite(BOISN['pierre'],(-527,-1318,664),(0,cos(t),sin(t)),(0,-sin(t),cos(t)),X3,(18,-3.2,-4),(140,3.2,6))      # meneaux en rayons
for ra,e in((40,3),(98,3)): [L.boite(BOISN['pierre'],(-527,-1318+ra*cos(pi*q/16),664+ra*sin(pi*q/16)),(0,-sin(pi*(q+.5)/16),cos(pi*(q+.5)/16)),(0,cos(pi*(q+.5)/16),sin(pi*(q+.5)/16)),X3,(-1,-e,-4),(ra*pi/16+1,e,6)) for q in range(16)]
B(BOISN['mur'],-548,-1424,624,-508,-1212,664); B(BOISN['pierre'],-552,-1424,656,-502,-1212,666)
B(BOISN['mur'],540,1286,566,620,1554,612); B(BOISN['mur'],552,1290,612,620,1550,700); B(BOISN['mur'],538,1270,740,552,1550,930); B(verre2,546,1300,620,553,1540,690); [B(menu,542,y-3,612,554,y+3,700) for y in(1290,1340,1390,1440,1490,1550)]; B(menu,543,1290,652,554,1550,656); B(BOISN['pierre'],536,1280,690,556,1560,702); B(ORA['mur'],546,1900,572,620,2144,700); B(BOISN['mur'],-620,-2156,566,-516,-1870,700)
def passage(P,m=BLAFARD): prisme(P,[],lo-40,700,m,m)
def passages():
  passage([(-1500,1048),(-1476,1048),(-1476,1654),(-1500,1654)]); passage([(1454,1290),(1480,1290),(1480,1560),(1454,1560)],BOISN['mur']); passage([(-1480,-1546),(-1454,-1546),(-1454,-1180),(-1480,-1180)]); passage([(1400,1890),(1420,1890),(1420,2150),(1400,2150)]); passage([(1632,-1650),(1650,-1650),(1650,-1040),(1632,-1040)],TERRA)
seulement('photo',passages)
# ---------------------------------------------------------------- pont
PR=[(0,653),(400,652),(600,645),(800,637),(1000,628),(1200,616),(1400,590),(1600,546),(1800,488),(2000,416),(2140,388)]
def zt(x): return float(np.interp(abs(x),[p[0] for p in PR],[p[1] for p in PR]))
def zb(x): return 446+112*(1-(x/550)**2)**.8 if abs(x)<550 else 446       # dessous de la travée : arc surbaissé
DP=-56                                       # la frise pend sous le bord du tablier ; son sommet est à +26
DY=212
def bande(m,x0,x1,y0,y1,z0f,z1f,pas=100):
    n=max(1,round((x1-x0)/pas))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; L.poly(m,[(a,y0,z0f(a)),(b,y0,z0f(b)),(b,y1,z0f(b)),(a,y1,z0f(a)),(a,y0,z1f(a)),(b,y0,z1f(b)),(b,y1,z1f(b)),(a,y1,z1f(a))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
pave=mat('chaussee pont',(84,86,94),.9,tex='asphalt_02',ech=200,force=.6,brosse=.3); bordure=mat('bordure',(134,136,142),.85,tex='concrete_wall_006',ech=200,force=.5)
bande(pave,-2140,2140,-134,134,lambda x:zt(x)-30,zt); 
for s in(1,-1):
    bande(bordure,-2140,2140,s*134,s*(DY-20),lambda x:zt(x)-30,lambda x:zt(x)+10); bande(bordure,-2140,2140,s*150,s*(DY-20),lambda x:zt(x)-30,lambda x:zt(x)+20)
    bande(PONT,-552,552,s*(DY-34),s*DY,zb,lambda x:zt(x)-46,40); bande(PONTC,-556,556,s*(DY-4),s*(DY+10),lambda x:zb(x)-2,lambda x:zb(x)+15,40)
    bande(PONTC,-1032,1032,s*(DY-10),s*(DY+24),lambda x:zt(x)-66,lambda x:zt(x)-50); bande(PONTC,-1032,1032,s*(DY-24),s*(DY+22),lambda x:zt(x)+13,lambda x:zt(x)+27); bande(PONT,-1032,1032,s*(DY-18),s*(DY+4),lambda x:zt(x)-54,lambda x:zt(x)+14)
    m=PONTC; n=28; ce=lambda ra,rb:[(ra*cos(2*pi*k/n),rb*sin(2*pi*k/n)) for k in range(n)]
    for z0_,z1_ in((-52,-45),(6,14)): bande(m,-1032,1032,s*(DY+4),s*(DY+11),lambda t:zt(t)+z0_,lambda t:zt(t)+z1_)
    for i in range(-15,15):                    # frise : dans chaque case, plus large que haute (B062), un œil en amande dans un ovale
        x=i*68.8+34.4; o=(x,s*(DY+4),zt(x)-19); u=(s,0,0); w=(0,s,0); C1,C2=ce(30,23.5),ce(25,18.8); bande(m,x+31,x+37.8,s*(DY+4),s*(DY+10),lambda t:zt(t)-50,lambda t:zt(t)+12,99)
        if i%2:                                # panneau étroit : cadre, trois barres, losange
            for a_,b_,c_,d_ in((-26,-22,-24,24),(22,26,-24,24),(-26,26,-26,-22),(-26,26,22,26),(-13,-10,-22,22),(10,13,-22,22),(-22,-13,-1.5,1.5),(13,22,-1.5,1.5)): plaque(m,[(a_,c_),(b_,c_),(b_,d_),(a_,d_)],3.4,o,u,Z3,w)
            for q in(17,10): plaque(m if q>12 else PONT,[(-q*.55,0),(0,-q),(q*.55,0),(0,q)],4 if q>12 else 4.4,o,u,Z3,w)
            continue
        for k in range(n): plaque(m,[C1[k],C1[(k+1)%n],C2[(k+1)%n],C2[k]],3.6,o,u,Z3,w)
        plaque(m,[(-22+44*k/10,8.4*(1-(k/5-1)**2)**.8) for k in range(11)]+[(22-44*k/10,-8.4*(1-(k/5-1)**2)**.8) for k in range(1,10)],2.8,o,u,Z3,w); plaque(PONT,[(-18+36*k/10,6*(1-(k/5-1)**2)**.8) for k in range(11)]+[(18-36*k/10,-6*(1-(k/5-1)**2)**.8) for k in range(1,10)],3.4,o,u,Z3,w); plaque(m,ce(4.6,4.6)[::2],4.6,o,u,Z3,w)
zp=lambda x:max(zb(x),520)                    # plafond du passage inférieur
bande(PONT,-552,552,-DY+30,DY-30,lambda x:zp(x)+34,lambda x:zp(x)+44)
acier=mat('poutres',(112,100,62),.8,.1,brosse=.3); tube_=mat('tube fluo',(222,236,186),.4,0,.5,brosse=0,sale=0)
for y in range(-168,169,48): bande(acier,-552,552,y-6,y+6,lambda x:zp(x)-8,lambda x:zp(x)+36); bande(acier,-552,552,y-13,y+13,lambda x:zp(x)-12,lambda x:zp(x)-5)      # grosses poutrelles cintrées
for x in range(-480,481,160): B(acier,x-7,-DY+30,zp(x)+6,x+7,DY-30,zp(x)+34)
for x in(-365,0,365):          # trois lignes de tubes dans le sens de la rue (B061)
    for y in range(-132,133,88): B(zinc,x-7,y-42,zp(x)-19,x+7,y+42,zp(x)-12); B(tube_,x-3,y-39,zp(x)-23,x+3,y+39,zp(x)-19)
for s in(1,-1):   # culées, passages voûtés de plain-pied, murs des rampes d'accès
    X=lambda a,b:(min(s*a,s*b),max(s*a,s*b)); f=lambda x:lo-40
    y0,y1=(-55,135) if s>0 else (-135,55)
    a,b=X(550,1030); bande(RAMPE,a,b,-DY+2,y0,f,lambda x:zt(x)-30); bande(RAMPE,a,b,y1,DY-2,f,lambda x:zt(x)-30); bande(RAMPE,a,b,y0,y1,lambda x:440,lambda x:zt(x)-30)
    a,b=X(1240,2140); bande(RAMPE,a,b,-DY+12,DY-12,f,lambda x:max(zt(x)-30,360)); a,b=X(1030,1240); bande(RAMPE,a,b,-DY+2,DY-2,lambda x:565,lambda x:zt(x)-30)
    for t in(1,-1):
        arche(a,b,hi,470,zt(1135)-28,RAMPE,t*DY,60,t,PONTC,.88,axe='x'); a2,b2=X(1236,2150)
        for q in(560,1022,1248): c=s*q; L.boite(RAMPE,(0,0,0),X3,Y3,Z3,(c-22,min(t*(DY-8),t*(DY+18)),lo),(c+22,max(t*(DY-8),t*(DY+18)),zt(q)-46))
    k=14; r=105   # berceau du passage
    for i in range(k):
        p,q=[(s*1135+r*cos(pi*j/k),470+.88*r*sin(pi*j/k)) for j in(i,i+1)]; L.poly(RAMPE,[(p[0],-DY,p[1]),(q[0],-DY,q[1]),(q[0],DY,q[1]),(p[0],DY,p[1])],[(0,1,2,3)])
def balustrade(P,zf,m=RAMPE,h=66,style='quadri',socle=0,pas=190,dome=True,ep=22):
    """garde-corps de pierre le long de P (points x,y) ; zf(x,y) = pied. style : quadri (losanges ajourés) ou balustres (groupes de fuseaux)"""
    for i,(a,b) in enumerate(zip(P,P[1:])):
        l,u,w=repere(a,b); n=max(1,round(l/pas)); at=lambda t:(a[0]+u[0]*t,a[1]+u[1]*t,zf(a[0]+u[0]*t,a[1]+u[1]*t))
        for j in range(n):
            t0,t1=l*j/n,l*(j+1)/n; p,q=at(t0),at(t1); dz=(q[2]-p[2])/(t1-t0); U=(u[0],u[1],dz); d=t1-t0; bx=lambda m_,A_,B_:L.boite(m_,p,U,Z3,w,A_,B_); H=ep/2
            bx(m,(0,-socle,-H-4),(d,12,H+4)); bx(m,(0,h-14,-H-3),(d,h,H+3)); bx(PONTC,(0,h-4,-H-6),(d,h+2,H+6))
            if style=='quadri':
                c=max(1,round((d-40)/62)); lg=(d-40)/c
                for k in range(c):
                    x=20+lg*(k+.5); y_=(12+h-14)/2; ry=(h-26)/2; e=12
                    for v in range(e):
                        t,t2=2*pi*v/e,2*pi*(v+1)/e; A1=[(x+lg*.44*f*cos(g_),y_+ry*f*sin(g_)) for f,g_ in((1.02,t),(1.02,t2),(.72,t2),(.72,t))]; plaque(m,A1,ep*.6,tuple(p[g_]-w[g_]*ep*.3 for g_ in range(3)),U,Z3,w)
                    bx(m,(x+lg*.5-5,10,-H*.6),(x+lg*.5+5,h-12,H*.6)); bx(m,(x-3,10,-3),(x+3,h-12,3)); bx(m,(x-lg*.4,y_-3,-3),(x+lg*.4,y_+3,3))
            else:
                bx(m,(d*.5-14,8,-H),(d*.5+14,h-10,H)); c=max(2,round((d*.5-44)/16)); K8=[(cos(pi*j/4+pi/8),sin(pi*j/4+pi/8)) for j in range(8)]; pr=[(12,6.6),(18,6.6),(20,4),(26,7),(33,6.6),(44,3.6),(h-20,3),(h-18,5.6),(h-14,5.6)]     # fuseaux en poire
                for z_ in(0,1):
                    for k in range(c):
                        x=26+(k+.5)*(d*.5-44)/c+z_*(d*.5-6)
                        P8=[tuple(p[g_]+U[g_]*(x+r_*c_)+Z3[g_]*yy+w[g_]*r_*s_ for g_ in range(3)) for yy,r_ in pr for c_,s_ in K8]; L.poly(m,P8,[(q_*8+v,q_*8+(v+1)%8,q_*8+8+(v+1)%8,q_*8+8+v) for q_ in range(len(pr)-1) for v in range(8)])
            pilier(*p[:2],p[2]-socle,h+socle+12,m,dome)
    p=at(l); pilier(*p[:2],p[2]-socle,h+socle+12,m,dome)
def rampe_droite(s,t):
    """garde-corps continu de x=1030 à 2140 : socle, main courante qui suit la pente sans marche, balustres serrés, un dé tous les neuf balustres"""
    m=CREPIC; y=t*200; a,b=sorted((s*1030,s*2140)); bande(m,a,b,y-15,y+15,lambda x:zt(x)-34,lambda x:zt(x)+13,37); bande(m,a,b,y-14,y+14,lambda x:zt(x)+58,lambda x:zt(x)+68,37); bande(m,a,b,y-18,y+18,lambda x:zt(x)+68,lambda x:zt(x)+77,37); K8=[(cos(pi*j/4+pi/8),sin(pi*j/4+pi/8)) for j in range(8)]; pr=[(13,8.4),(18,8.4),(20,5.2),(28,9.2),(35,8.4),(46,4.7),(52,4),(54,7.4),(58,7.4)]
    for i in range(int(1100/21)):
        x=s*(1044+i*21); z=zt(x)
        if i%10==0: B(m,x-11,y-14,z+8,x+11,y+14,z+62); continue
        L.poly(m,[(x+r_*c_,y+r_*s_,z+q) for q,r_ in pr for c_,s_ in K8],[(q_*8+v,q_*8+(v+1)%8,q_*8+8+(v+1)%8,q_*8+8+v) for q_ in range(len(pr)-1) for v in range(8)])
    pilier(s*1030,y,zt(1030)-54,146,RAMPE,True,26); pilier(s*2146,y,hi-10,110,m,True,24)
def pilier(x,y,z,h,m,dome=True,r=19):
    B(m,x-r,y-r,z,x+r,y+r,z+h-8); B(PONTC,x-r-5,y-r-5,z+h-8,x+r+5,y+r+5,z+h); B(m,x-r-4,y-r-4,z,x+r+4,y+r+4,z+14)
    if dome: L.poly(PONTC,[(x+a*(r+1)*f,y+b*(r+1)*f,z+h+q) for f,q in((1,0),(.86,9),(.5,17)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(8,9,10,11)])
for s in(1,-1):
    for t in(1,-1): rampe_droite(s,t)
    for t in(1,-1): a,b=sorted((s*1240,s*2140)); bande(CREPI,a,b,*sorted((t*192,t*(DY+2))),lambda x:lo-40,lambda x:zt(x)+6); bande(CREPIC,a,b,*sorted((t*188,t*(DY+9))),lambda x:zt(x)-14,lambda x:zt(x)+3); a,b=sorted((s*1244,s*2060)); bande(CREPIC,a,b,*sorted((t*DY,t*(DY+15))),lambda x:hi-10,lambda x:min(hi+30,zt(x)-20)); bande(CREPIC,a,b,*sorted((t*DY,t*(DY+22))),lambda x:hi-10,lambda x:min(hi+10,zt(x)-20))
    for t in(1,-1):   # le long des rampes nord-sud et est-ouest
        P=[(t*x,s*y) for x,y in BORD]; long_=s*t<0
        balustrade(P if not long_ else P[:6]+[(t*940,s*452)],lambda x,y:hi,RAMPE,62,'quadri',0,170)
        for a,b in zip(P,P[1:]): l,u,w=repere(a,b); L.boite(MURB,(*a,0),u,Z3,w,(-4,lo-40,-16),(l+4,hi+3,16)); L.boite(PONTC,(*a,0),u,Z3,w,(-4,hi-14,-21),(l+4,hi+2,21))
    # îlot central en béton, nez arrondi
    rp=lambda y:float(np.clip(lo+(y-640)/365*(hi-lo),lo,hi))
    for l_,dz,yn in((62,9,520),(46,20,545)):                     # deux gradins : bordure basse, dessus ; demi-largeur l_, nez arrondi à yn
        Y_=[yn+l_*(1-cos(pi/2*k/6)) for k in range(7)]+[yn+l_+(1030-yn-l_)*k/14 for k in range(1,15)]; W_=[max(3,l_*sin(pi/2*k/6)) for k in range(7)]+[l_]*14; V_=[p for y,b in zip(Y_,W_) for p in((-b,s*y,rp(y)+dz),(b,s*y,rp(y)+dz),(b+3,s*y,lo-30),(-b-3,s*y,lo-30))]
        L.poly(beton,V_,[q for k in range(20) for q in((4*k,4*k+1,4*k+5,4*k+4),(4*k+1,4*k+2,4*k+6,4*k+5),(4*k,4*k+4,4*k+7,4*k+3))]+[(0,3,2,1),(80,81,82,83)])
    stade=lambda r,z0,z1:prisme([(r*cos(a),s*2110+k*66+r*sin(a)) for k,a0 in((1,0),(-1,pi)) for a in [a0+pi*j/10 for j in range(11)]],[],z0,z1,beton,beton); stade(66,hi-20,hi+9); stade(46,hi+8,hi+15)
    # escaliers du métro le long du pont
    a,b=sorted((s*1030,s*1810)); y0,y1=sorted((s*228,s*380)); 
    for q in range(26): t=q/26; x=s*(1800-t*640); z=hi-t*320; B(beton,min(x,x-s*24),y0+8,z-14,max(x,x-s*24),y1-8,z)
    B(RAMPE,a,y1-10,lo-250,b,y1+8,hi+10); B(RAMPE,min(s*1022,s*1034),y0,lo-250,max(s*1022,s*1034),y1,hi+10)
terrain([(None,'asphalt_02',230,.22)],.46)
# au-delà du relief mesuré : chaussée, trottoirs et marquages prolongés jusqu'aux immeubles du fond
dalle=mat('trottoir lointain',(120,116,130),.9,tex='concrete_floor_worn_001',ech=260,force=.6,brosse=.3); ligne=mat('marquage',(176,172,176),.8,brosse=.4,sale=.5)
def abords():
    for s in(1,-1):
        L.boite(pave,(0,0,0),X3,Y3,Z3,(-9000,min(s*2560,s*9000),hi-60),(9000,max(s*2560,s*9000),hi-1)); L.boite(pave,(0,0,0),X3,Y3,Z3,(min(s*2784,s*9000),-2560,hi-60),(max(s*2784,s*9000),2560,hi-1))
        for P in([(-1400,2560),(-410,2560),(-410,3120),(-1400,3120)],[(-980,3170),(-480,3170),(-70,3490),(-400,3900),(-980,3800)],[(470,2290),(880,2560),(1530,2960),(3200,2960),(3200,2560),(880,2560)],[(-420,4140),(330,4140),(330,4800),(-420,4800)]):
            if s<0: P=dt(P)
            prisme(P,[],hi-20,hi+6,dalle,bordure)
        for q in range(9): L.boite(ligne,(0,0,0),X3,Y3,Z3,(s*(-340+q*78)-18,min(s*3120,s*3290),hi-1),(s*(-340+q*78)+18,max(s*3120,s*3290),hi+.4))
        for q in range(6): L.boite(ligne,(s*40,s*2620,hi),(s*.93,s*.37,0),(-s*.37,s*.93,0),Z3,(-60,q*62,-1),(60,q*62+20,.4))
abords()
# bordures de trottoir
for s in(1,-1):
    for x in(1,-1): B(bordure,min(x*s*394,x*s*408),min(s*1040,s*2560),hi-4,max(x*s*394,x*s*408),max(s*1040,s*2560),hi+7); B(bordure,min(x*970,x*2784),min(s*474,s*486),hi-4,max(x*970,x*2784),max(s*474,s*486),hi+7)
for f in('bleue_objets.py','bleue_decor.py','bleue_nuit.py'): exec(compile(open(f'{ICI}/{f}').read(),f,'exec'))
ZIP=tyrolienne(); ZIPO=ZIP.copy(); ZIPO.data=ZIP.data.copy(); ZIPO.data.materials.clear(); ZIPO.data.materials.append(mat('lisere de tyrolienne',(4,8,16),.9,brosse=0,sale=0)); ZIPO.data.bevel_depth=13*K; ZIPO.location.z-=26*K; bpy.context.scene.collection.objects.link(ZIPO); bpy.data.materials['zip'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.8
for m in bpy.data.materials:                      # vitres éclairées : un gain que _lumiere monte la nuit, vu du dessus
    if m.use_nodes and m.name.startswith('lum '):
        N=commun._N(m); e=N.t.nodes['Principled BSDF'].inputs['Emission Strength']; q=N.n('ShaderNodeMath'); q.operation='MULTIPLY'; q.name='gain de nuit'; q.inputs[1].default_value=1
        if e.links: N.ln(e.links[0].from_socket,q.inputs[0])
        else: q.inputs[0].default_value=e.default_value
        N.ln(q.outputs[0],e)
for m in bpy.data.materials:                      # une seule mesure de creux par point : deux fois plus rapide, le lissage fait le reste
    for n in (m.node_tree.nodes if m.use_nodes else ()):
        if n.type=='AMBIENT_OCCLUSION': n.samples=1
