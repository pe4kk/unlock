"""Matière peinte de Greenwich : trois valeurs franches en larges touches, coups de pinceau posés dans le plan de chaque face, joints à demi effacés, arêtes claires usées, pied des murs sali.

c : couleur moyenne (0-255) ; joints : None, 'brique', 'pierre', 'planches', taille=(longueur,hauteur) ; trait : force du joint ; ecart : différence d'un élément à l'autre ;
aplats et teinte : contraste des grandes touches et de la dérive chaud/froid ; brosse et poil : contraste et taille (longueur, largeur) des coups de pinceau ; coulures : traînées verticales sombres ;
usure et rayon : arêtes claires ; relief : épaisseur des touches et creux des joints ; creux : angles rentrants assombris ; pied : assombrissement verdâtre au ras du sol voisin (relief mesuré).
Les joints et les touches suivent la direction réelle de chaque face, un mur biais n'est jamais étiré. Aucune image, sauf la carte des hauteurs du sol, calculée."""
import bpy,commun,cv2,numpy as np
from commun import lin,_N,K,HX,HY,C
GABARIT={'brique':(26,9,.55),'pierre':(92,40,.6),'planches':(900,22,.5)}
def _facteur(N,col,f):
    q=N.n('ShaderNodeVectorMath'); q.operation='SCALE'; N.ln(f,q.inputs['Scale'])
    if isinstance(col,list): q.inputs[0].default_value=col[:3]
    else: N.ln(col,q.inputs[0])
    return q.outputs[0]
def plage(N,v,a,b,c,d,doux=False):
    q=N.n('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP' if doux else 'LINEAR'; N.ln(v,q.inputs[0])
    for i,x in enumerate((a,b,c,d)): q.inputs[i+1].default_value=x
    return q.outputs[0]
def bruit(N,pos,ech,detail=1,tordu=0,etire=(1,1,1)):
    mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=[e/(ech*K) for e in etire]; N.ln(pos,mp.inputs[0]); t=N.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=detail; t.inputs['Distortion'].default_value=tordu; N.ln(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
def _plan(N,pos,nor,couche):
    """coordonnées (le long du mur, hauteur) propres à chaque face ; sol et toits : (x, y)"""
    s=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,s.inputs[0]); n=N.n('ShaderNodeSeparateXYZ'); N.ln(nor,n.inputs[0]); x,y,z=s.outputs; a,b,c=n.outputs
    lg=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',a,a),N.math('ADD',N.math('MULTIPLY',b,b),1e-6))); u=N.math('DIVIDE',N.math('SUBTRACT',N.math('MULTIPLY',y,a),N.math('MULTIPLY',x,b)),lg)
    plat=N.math('GREATER_THAN',N.math('ABSOLUTE',c),.8); choix=lambda p,q:N.math('ADD',N.math('MULTIPLY',p,plat),N.math('MULTIPLY',q,N.math('SUBTRACT',1,plat)))
    v=N.n('ShaderNodeCombineXYZ'); U,V=choix(x,u),choix(y,z); N.ln(V if couche else U,v.inputs[0]); N.ln(U if couche else V,v.inputs[1]); return v.outputs[0]
def _image_sol():
    """hauteur de la rue la plus proche de chaque point, pour savoir où est le pied d'un mur"""
    if 'pied des murs' in bpy.data.images: return bpy.data.images['pied des murs']
    g=commun.G['g'].astype(np.float32); b=commun.G['D']['bat'].astype(bool)|(g>300)|(g<95); _,q=cv2.distanceTransformWithLabels(b.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros(q.max()+1,np.float32); t[q[~b]]=g[~b]; g=cv2.GaussianBlur(t[q],(0,0),.8)
    h,w=g.shape; im=bpy.data.images.new('pied des murs',w,h,float_buffer=True,is_data=True); a=np.ones((h,w,4),np.float32); a[...,:3]=(g*K)[::-1,:,None]; im.pixels.foreach_set(a.ravel()); im.update(); return im
def hauteur_au_sol(N,pos):
    """hauteur du point au-dessus de la rue voisine, en unités du jeu"""
    mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/(2*HX*K),1/(2*HY*K),0); mp.inputs['Location'].default_value=(.5,.5,0); N.ln(pos,mp.inputs[0]); t=N.n('ShaderNodeTexImage'); t.image=_image_sol(); t.extension='EXTEND'; N.ln(mp.outputs[0],t.inputs[0])
    z=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,z.inputs[0]); s=N.n('ShaderNodeSeparateXYZ'); N.ln(t.outputs[0],s.inputs[0]); return N.math('DIVIDE',N.math('SUBTRACT',z.outputs[2],s.outputs[0]),K)
def touches(N,plan,l,h,angle=.35):
    """valeur au hasard (0 à 1) par coup de pinceau : cellules allongées, un peu tordues"""
    mp=N.n('ShaderNodeMapping'); mp.vector_type='TEXTURE'; mp.inputs['Rotation'].default_value=(0,0,angle); mp.inputs['Scale'].default_value=(l*K,h*K,1); q=N.n('ShaderNodeTexNoise'); q.noise_dimensions='2D'; q.inputs['Scale'].default_value=1/(l*K); q.inputs['Detail'].default_value=1; N.ln(plan,q.inputs['Vector'])
    a=N.n('ShaderNodeVectorMath'); a.operation='SCALE'; a.inputs['Scale'].default_value=l*K*.55; N.ln(q.outputs['Color'],a.inputs[0]); b=N.n('ShaderNodeVectorMath'); N.ln(plan,b.inputs[0]); N.ln(a.outputs[0],b.inputs[1]); N.ln(b.outputs[0],mp.inputs[0])
    v=N.n('ShaderNodeTexVoronoi'); v.voronoi_dimensions='2D'; v.inputs['Scale'].default_value=1; N.ln(mp.outputs[0],v.inputs['Vector']); s=N.n('ShaderNodeSeparateXYZ'); N.ln(v.outputs['Color'],s.inputs[0]); return s.outputs[0]
def peint(nom,c,joints=None,taille=None,rug=.88,met=0,emi=0,aplats=.13,teinte=.12,ecart=.07,trait=None,usure=.75,rayon=4,creux=.5,coulures=.3,touche=150,brosse=.11,poil=(64,20),pied=.42,relief=.55):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met
    base=lin(c); geo=N.n('ShaderNodeNewGeometry'); pos,nor=geo.outputs['Position'],geo.outputs['True Normal']; col=base+[1]; plan=_plan(N,pos,nor,False) if joints or brosse else None
    if teinte: ch=[min(1,v*k) for v,k in zip(base,(1+teinte,1+teinte*.2,1-teinte))]; fr=[v*k for v,k in zip(base,(1-teinte,1,1+teinte*1.3))]; col=N.mix(plage(N,bruit(N,pos,420),.35,.65,0,1),ch,fr)
    f=None; plus=lambda v:v if f is None else N.math('MULTIPLY',f,v)      # f : facteur de valeur, toutes couches réunies
    if aplats: t=bruit(N,pos,touche,2,.8,(1,1,.55)); f=plus(N.math('MULTIPLY_ADD',N.math('ADD',plage(N,t,.36,.50,0,1,True),plage(N,t,.50,.64,0,1,True)),aplats,1-aplats))
    if brosse:      # deux tailles de coups de pinceau, trois valeurs chacune
        for (l,h),k,an in((poil,brosse,.10),((poil[0]*3,poil[1]*5),brosse*.6,-.14)): t=touches(N,plan,l,h,an); f=plus(N.math('MULTIPLY_ADD',N.math('ADD',plage(N,t,.30,.34,0,1),plage(N,t,.66,.70,0,1)),k,1-k))
    if coulures: f=plus(plage(N,bruit(N,pos,34,2,.3,(1,1,.10)),.54,.70,1,1-coulures,True))
    if f is not None: col=_facteur(N,col,f)
    haut=f
    if joints:
        l,h,f_=GABARIT[joints]; l,h=taille or(l,h); w=N.n('ShaderNodeTexBrick'); N.ln(_plan(N,pos,nor,True) if joints=='planches' else plan,w.inputs['Vector']); I=w.inputs; I['Scale'].default_value=1; I['Brick Width'].default_value=l*K; I['Row Height'].default_value=h*K; I['Mortar Size'].default_value=min(l,h)*K*(.05 if joints=='brique' else .026); I['Mortar Smooth'].default_value=.4; I['Bias'].default_value=0
        I['Color1'].default_value=[1-ecart]*3+[1]; I['Color2'].default_value=[1+ecart]*3+[1]; I['Mortar'].default_value=[1-(f_ if trait is None else trait)]*3+[1]; col=N.mix(1 if joints=='planches' else plage(N,bruit(N,pos,170),.38,.62,.25,1),col,N.mix(1,col,w.outputs[0],'MULTIPLY')); creuse=N.math('MULTIPLY',w.outputs['Fac'],-.9); haut=creuse if haut is None else N.math('ADD',haut,creuse)
    if relief and haut is not None: bu=N.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=relief; bu.inputs['Distance'].default_value=7*K; N.ln(haut,bu.inputs['Height']); N.ln(bu.outputs[0],b.inputs['Normal'])      # épaisseur de la peinture, joints en creux
    if pied:       # salissure au pied des murs, au bord irrégulier, qui tire vers le vert
        h=N.math('ADD',hauteur_au_sol(N,pos),N.math('MULTIPLY_ADD',bruit(N,pos,90,2),150,-75)); col=N.mix(plage(N,h,-10,190,pied,0,True),col,[base[0]*.22,base[1]*.36,base[2]*.30])
    if pied: col=_facteur(N,col,plage(N,hauteur_au_sol(N,pos),190,1000,1,.66,True))      # la lumière des lampes n'atteint pas le haut des murs
    if creux: ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=.5; f=N.math('MULTIPLY_ADD',N.math('POWER',ao.outputs['AO'],1.3),-creux,creux); col=N.mix(f,col,[v*.22 for v in base])
    if usure:
        bv=N.n('ShaderNodeBevel'); bv.samples=3; bv.inputs['Radius'].default_value=rayon*K; d=N.n('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; N.ln(bv.outputs[0],d.inputs[0]); N.ln(nor,d.inputs[1]); f=N.math('MULTIPLY',plage(N,d.outputs['Value'],.985,.9,0,usure),plage(N,bruit(N,pos,38,2),.38,.54,.12,1,True)); col=N.mix(f,col,[min(1,v*1.9+.04) for v in base])
    if isinstance(col,list): b.inputs['Base Color'].default_value=col
    else: N.ln(col,b.inputs['Base Color'])
    if emi: b.inputs['Emission Color'].default_value=base+[1]; b.inputs['Emission Strength'].default_value=emi
    return m
