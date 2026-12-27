"""Les figurines neutres des schémas : un pion de jeu de société, sans visage, dessiné par nous. Aucun héros n'est imité : son portrait officiel est posé au-dessus par la page.
    python figurines.py brut/          rend chaque pose, dans 8 directions et 3 couleurs (relancer reprend où ça s'est arrêté)
    python figurines.py brut/ --planches ../interface     assemble une planche par couleur : 6 poses en lignes, 8 directions en colonnes (0 = vers la droite, puis tous les 45 degrés, sens inverse des aiguilles)
Chaque volume est un champ de distance bâti sur le squelette déjà posé. Repère du corps : x devant, y à gauche, z en haut."""
import bpy,math,numpy as np,os,sys
K=.01; A=lambda *v:np.array(v,float)
EQUIPES=dict(toi=(236,176,58),allie=(66,146,220),ennemi=(226,82,64)); TAILLE=176
C=dict(tenue=(255,0,0),sombre=(120,0,0),bois=(236,218,186),cuir=(52,46,52),metal=(150,158,166))
# ------------------------------------------------------------------ petite algèbre
def uni(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
def rot(rx=0,ry=0,rz=0):
    """degrés ; ry > 0 penche en avant, rz > 0 tourne à gauche, rx > 0 penche à droite"""
    a,b,c=[math.radians(v) for v in(rx,ry,rz)]; X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); return Z@Y@X
class Os:
    """repère : p = R·x + t"""
    def __init__(s,R=np.eye(3),t=(0,0,0)): s.R=np.asarray(R,float); s.t=np.asarray(t,float)
    def __call__(s,p): return np.asarray(p,float)@s.R.T+s.t
    def inv(s,p): return (np.asarray(p,float)-s.t)@s.R
    def autour(s,c,R): c=A(*c); return Os(s.R@R,s(c)-s.R@R@c)          # tourne de R autour du point c (repère de repos)
    def fils(s,c,R=np.eye(3)): return Os(s.R@R,s(c))                    # repère accroché au point c
def plier(a,b,l1,l2,pole):
    """genou ou coude : articulation entre a et b, pliée vers pole ; renvoie (articulation, extrémité atteinte)"""
    d=b-a; L=min(np.linalg.norm(d),(l1+l2)*.995); u=uni(d); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); q=np.asarray(pole,float); q=uni(q-u*(q@u)); return a+u*x+q*h,a+u*L
# ------------------------------------------------------------------ volumes par champ de distance
class Forme:
    def __init__(s,k=1.5): s.k=k; s.L=[]; s.lo=A(1e9,1e9,1e9); s.hi=-s.lo; s.relief=None
    def _b(s,P,r): P=np.atleast_2d(P); s.lo=np.minimum(s.lo,P.min(0)-r); s.hi=np.maximum(s.hi,P.max(0)+r)
    def cap(s,a,b,ra,rb,col,k=None,rel=None):
        a,b=A(*a),A(*b); s._b([a,b],max(ra,rb)+1.5); ba=b-a; n=ba@ba+1e-9; lg=math.sqrt(n)
        def f(P): q=P-a; h=np.clip(q@ba/n,0,1); d=np.linalg.norm(q-h[:,None]*ba,axis=1)-(ra+(rb-ra)*h); return d+rel(h*lg,lg) if rel else d
        s.L.append((f,col,s.k if k is None else k,1)); return s
    def ell(s,o,c,r,col,k=None,signe=1,R=np.eye(3)):
        q=o.fils(c,R); r=A(*r); s._b(q.t,r.max()+1.5) if signe>0 else None
        def f(P): p=q.inv(P); m=np.linalg.norm(p/r,axis=1); g=np.linalg.norm(p/(r*r),axis=1); return m*(m-1)/np.maximum(g,1e-6)
        s.L.append((f,col,s.k if k is None else k,signe)); return s
    def boite(s,o,c,h,r,col,k=None,signe=1,R=np.eye(3)):
        q=o.fils(c,R); h=A(*h)-r; s._b(q.t,np.linalg.norm(h)+r+1) if signe>0 else None
        def f(P): e=np.abs(q.inv(P))-h; return np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0)-r
        s.L.append((f,col,s.k if k is None else k,signe)); return s
    def d(s,P,couleur=False):
        P=np.asarray(P,float); D=None; best=np.full(len(P),1e9); col=np.zeros((len(P),3))
        for f,c,k,sg in s.L:
            e=f(P)
            if D is None: D=e
            elif sg>0: h=np.maximum(k-np.abs(D-e),0)/max(k,1e-6); D=np.minimum(D,e)-h*h*k/4
            else: h=np.maximum(k-np.abs(D+e),0)/max(k,1e-6); D=np.maximum(D,-e)+h*h*k/4
            if couleur and sg>0: m=e<best; best[m]=e[m]; col[m]=C[c]
        if s.relief: D=D+s.relief(P)
        return (D,col) if couleur else D
    def mailler(s,pas=.5):
        """« surface nets » : un sommet par case traversée, un carré par arête traversée"""
        n=np.ceil((s.hi-s.lo)/pas).astype(int)+1; ax=[s.lo[i]+pas*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); F=np.concatenate([s.d(g) for g in np.array_split(G,max(1,len(G)//150000))]).reshape(n); S=F<0
        som=np.zeros(tuple(n-1)+(3,)); nb=np.zeros(tuple(n-1)); I=np.indices(tuple(n-1)).transpose(1,2,3,0).astype(float); coin=lambda T,c:T[c[0]:n[0]-1+c[0],c[1]:n[1]-1+c[1],c[2]:n[2]-1+c[2]]
        for i in range(3):
            for u in(0,1):
                for v in(0,1):
                    a=[0,0,0]; a[(i+1)%3]=u; a[(i+2)%3]=v; b=a.copy(); b[i]=1; fa,fb=coin(F,a),coin(F,b); m=(fa<0)!=(fb<0); t=np.where(m,fa/np.where(m,fa-fb,1),0); p=I+np.array(a); p[...,i]+=t; som+=p*m[...,None]; nb+=m
        ok=nb>0; idx=np.full(ok.shape,-1); idx[ok]=np.arange(ok.sum()); V=s.lo+pas*som[ok]/nb[ok][:,None]; Q=[]
        for i in range(3):
            j,l=(i+1)%3,(i+2)%3; sl=[slice(1,-1)]*3; sl[i]=slice(0,-1); a=S[tuple(sl)]; sb=list(sl); sb[i]=slice(1,None); b=S[tuple(sb)]; W=np.argwhere(a!=b)+np.array([0 if q==i else 1 for q in range(3)]); sens=S[tuple(W.T)]
            def g(dj,dl): q=W.copy(); q[:,j]-=dj; q[:,l]-=dl; return idx[tuple(q.T)]
            q=np.stack([g(1,1),g(0,1),g(0,0),g(1,0)],1); q[~sens]=q[~sens][:,::-1]; Q.append(q)
        return V,np.concatenate(Q)
# ------------------------------------------------------------------ squelette et poses
H1,H2=20.5,19.5; B1,B2=15.5,14.5      # cuisse, jambe ; bras, avant-bras
# bassin (position, rotation), buste et tête (rotations), pieds (cheville, lacet, tangage), mains (point dans le repère du buste, direction des doigts, sens de la paume), sens des coudes
POSES={
 'repos':dict(bassin=((0,0,43.5),(0,0,0)),buste=(0,2,0),tete=(0,2,0),piedG=((2,9,5),14,0),piedD=((0,-9,5),-14,0),mainG=((5,19,43),(.3,0,-1),(0,-1,0)),mainD=((6,-19,43),(.6,.1,-.8),(0,1,0)),coudes=((-.8,.8,0),(-.8,-.8,0)),arme=1),
 'course':dict(bassin=((0,0,42),(0,14,6)),buste=(0,10,-16),tete=(0,-15,10),piedG=((19,5,15),2,-18),piedD=((-23,-5,21),0,72),mainG=((-11,20,50),(.2,.1,-1),(0,-1,0)),mainD=((15,-15,50),(.9,.25,.25),(0,1,0)),coudes=((-1,.5,0),(-.7,-.8,-.4)),arme=1),
 'tir':dict(bassin=((-1,0,40),(0,5,-18)),buste=(0,5,-8),tete=(3,-4,22),piedG=((15,9,5),6,0),piedD=((-15,-10,5),-48,0),mainG=((23,-3,60),(.9,-.3,.1),(0,-1,0)),mainD=((24,-7,62),(1,.12,.03),(0,1,0)),coudes=((.1,.8,-1),(-.4,-1,-.6)),arme=1),
 'slide':dict(bassin=((-6,0,13),(-6,-34,8)),buste=(0,10,-6),tete=(0,16,0),piedG=((33,6,6),4,-24),piedD=((11,-13,5),-14,-4),mainG=((-13,22,50),(-.35,.45,-.8),(-.2,-.2,-1)),mainD=((20,-14,59),(.95,.1,.1),(0,1,0)),coudes=((-.9,.6,.2),(-.5,-1,-.3)),arme=1),
 'sort':dict(bassin=((2,0,41),(0,6,-24)),buste=(2,0,-16),tete=(0,-3,38),piedG=((16,8,5),4,0),piedD=((-14,-9,8),-34,30),mainG=((8,19,86),(.1,.2,1),(1,.1,.3)),mainD=((7,-21,45),(.6,-.1,-.8),(0,1,0)),coudes=((-.5,1,-.2),(-.9,-.7,0)),arme=0),
 'mort':dict(bassin=((-4,0,9),(4,-86,0)),buste=(0,-3,10),tete=(0,8,24),piedG=((36,13,7),24,-70),piedD=((28,-13,7),-40,-70),mainG=((3,34,60),(0,1,.1),(1,0,0)),mainD=((3,-32,74),(0,-.8,.5),(1,0,0)),coudes=((-.2,.4,-1),(-.2,-.4,-1)),arme=0)}
def squelette(nom):
    p=POSES[nom]; t,r=p['bassin']; S={}; bas=Os(rot(*r),A(*t)-rot(*r)@A(0,0,44)); S['bassin']=bas; b=bas.autour((0,0,50),rot(*p['buste'])); S['buste']=b; S['tete']=b.autour((0,0,71),rot(*p['tete']))
    for c,s in(('G',1),('D',-1)):
        h=bas((0,6*s,43)); (q,lac,tan)=p['pied'+c]; av=rot(0,0,lac)@A(1,.12*s,.25); g,ch=plier(h,A(*q),H1,H2,av); S['hanche'+c],S['genou'+c],S['cheville'+c]=h,g,ch; S['pied'+c]=Os(rot(0,tan,lac),ch)
        e=b((0,13.2*s,66.5)); m,d,n=p['main'+c]; m=b(m); d=uni(b.R@A(*d)); n=b.R@A(*n); n=uni(n-d*(n@d)); co,po=plier(e,m,B1,B2,b.R@A(*p['coudes'][0 if s>0 else 1])); S['epaule'+c],S['coude'+c],S['poignet'+c]=e,co,po; S['main'+c]=Os(np.stack([d,n,np.cross(d,n)],1),po)
    S['p']=p; return S
def pion(S):
    """un seul maillage lissé, une couleur par sommet"""
    b,t,p=S['bassin'],S['buste'],S['tete']; f=Forme(3)
    f.ell(t,(0,0,61),(9,14,12),'tenue').ell(t,(0,0,51),(8,11,9),'tenue').ell(b,(0,0,45),(8.5,11,7),'tenue')
    for c,s in(('G',1),('D',-1)):
        h,g,ch=S['hanche'+c],S['genou'+c],S['cheville'+c]; e,co,po=S['epaule'+c],S['coude'+c],S['poignet'+c]; m=S['main'+c]; q=S['pied'+c]
        f.cap(h,g,7.4,5.8,'sombre').cap(g,ch,5.8,4.6,'sombre').cap(g+(ch-g)*.42,ch,6.2,5.6,'cuir',k=.8)
        f.cap(q((-3,0,-1)),q((9,0,-2)),5,4.6,'cuir',k=2)
        f.cap(e,co,5.8,4.6,'tenue').cap(co,po,4.7,4.1,'tenue').cap(co+(po-co)*.8,po,5,5,'cuir',k=.6).ell(m,(4,0,0),(5.6,4.2,4.8),'bois',k=1)
    f.cap(t((0,0,70)),p((0,0,75)),4.4,4.4,'bois',k=2).ell(p,(1.5,0,86),(10.4,9.8,11.6),'bois',k=1.2)
    a=Forme(.6); a.ell(b,(0,0,49.5),(9.6,12.2,2.2),'cuir').boite(b,(9.2,0,49.5),(1.6,3,2.4),.8,'metal')          # ceinture
    n=[t((0,0,71)),]; a.ell(t,(0,0,71.5),(7.6,8.2,2.8),'sombre')                                                          # col
    if S['p']['arme']:
        m=S['mainD']; a.boite(m,(10,0,3.2),(11,2.2,2.8),1,'cuir').cap(m((18,0,3.4)),m((27,0,3.4)),1.9,1.9,'metal').boite(m,(4,0,-1.4),(2.2,1.8,4),.8,'cuir')
    return [f.mailler(.8)+(f,),a.mailler(.6)+(a,)]
def matiere(equipe):
    m=bpy.data.materials.new('pion'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.5; ln=t.links.new; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='c'
    fr=t.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.3; rp=t.nodes.new('ShaderNodeMapRange'); rp.inputs[1].default_value=.6; rp.inputs[2].default_value=1; rp.inputs[4].default_value=.55; ln(fr.outputs['Facing'],rp.inputs[0])
    x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=(1,.95,.85,1); ln(rp.outputs[0],x.inputs[0]); ln(at.outputs['Color'],x.inputs[6]); ln(x.outputs[2],b.inputs['Base Color']); ln(at.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.18; return m
def lin(c): x=np.asarray(c,float)/255; return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=40; S.cycles.use_denoising=True; S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('FILS',2))
    S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=TAILLE; S.view_settings.view_transform='Standard'; S.render.image_settings.color_mode='RGBA'
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.9,1); W.node_tree.nodes['Background'].inputs[1].default_value=.55
    for r,e,c,a in(((38,-30,0),3.2,(1,.93,.82),.15),((-55,25,0),1.6,(.7,.85,1),.3)):
        l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=a; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(v) for v in r]; S.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1.24; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; i=math.radians(48); z=.3; o.location=(0,-6*math.sin(i),z+6*math.cos(i)); o.rotation_euler=(i,0,0); return S
def rendre(sortie):
    S=scene(); os.makedirs(sortie,exist_ok=True)
    for pose in(os.environ.get('POSES') or ','.join(POSES)).split(','):
        for equipe,teinte in EQUIPES.items():
            faire=[d for d in range(8) if not os.path.exists(f'{sortie}/{equipe}_{pose}_{d}.png') and str(d) in os.environ.get('DIRS','01234567')]
            if not faire: continue
            if 'P' not in locals() or P[0]!=pose: P=(pose,pion(squelette(pose)))
            objs=[]
            for V,F,f in P[1]:
                _,c=f.d(V,True); teint=(c[:,1]==0)&(c[:,2]==0); L=lin(c); L[teint]=lin(teinte)*np.where(c[teint,:1]>200,1,.42); me=bpy.data.meshes.new('p'); me.from_pydata((V*K).tolist(),[],F.tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.column_stack([L,np.ones(len(L))]).astype(np.float32).ravel()); me.shade_smooth(); me.materials.append(matiere(equipe)); o=bpy.data.objects.new('p',me); S.collection.objects.link(o); objs.append(o)
            for d in faire:
                for o in objs: o.rotation_euler=(0,0,math.radians(45*d))
                S.render.filepath=f'{sortie}/{equipe}_{pose}_{d}.png'; bpy.ops.render.render(write_still=True)
            for o in objs: bpy.data.objects.remove(o)
def planches(brut,vers):
    import cv2
    for e in EQUIPES: cv2.imwrite(f'{vers}/figurines-{e}.webp',np.vstack([np.hstack([cv2.imread(f'{brut}/{e}_{p}_{d}.png',-1) for d in range(8)]) for p in POSES]),[cv2.IMWRITE_WEBP_QUALITY,82])
if __name__=='__main__': planches(sys.argv[1],sys.argv[3]) if '--planches' in sys.argv else rendre(sys.argv[1])
