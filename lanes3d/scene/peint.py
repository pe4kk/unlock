"""Matière « peinte » générique, sans aucune image : aplats larges, joints nets, arêtes éclaircies, teinte qui varie lentement.

Usage, dans <lane>.py :
    from peint import peint
    mur=peint('mur brique',(116,58,48),joints='brique')
    pierre=peint('pierre',(120,110,100),joints='pierre',taille=(110,44))
    lisse=peint('platre',(168,140,112))

Paramètres
    c         couleur moyenne voulue (0-255)
    joints    None, 'brique', 'pierre' (grand appareil), 'planches' (lames verticales) ; taille=(longueur,hauteur) d'un élément en unités du jeu
    trait     force du trait de joint (0 à 1) ; ecart : différence de valeur d'un élément à l'autre
    aplats    contraste des grandes touches ; teinte : dérive lente du chaud au froid
    usure     éclaircissement des arêtes vives (0 = coupé, et c'est plus rapide) ; rayon : largeur de l'arête en unités du jeu
    creux     assombrissement des angles rentrants
    pied      (z bas, z haut, facteur bas, facteur haut) : dégradé vertical, sombre au pied des murs
Les joints suivent la direction réelle de chaque face : un mur biais ou courbe n'est jamais étiré.
Coût mesuré : environ +15 % de temps de rendu avec l'usure d'arêtes."""
import bpy,commun
from commun import lin,_N,K
GABARIT={'brique':(26,9,.55),'pierre':(92,40,.6),'planches':(900,22,.5)}
def _facteur(N,col,f):
    q=N.n('ShaderNodeVectorMath'); q.operation='SCALE'; N.ln(f,q.inputs['Scale'])
    if isinstance(col,list): q.inputs[0].default_value=col[:3]
    else: N.ln(col,q.inputs[0])
    return q.outputs[0]
def _plage(N,v,a,b,c,d,doux=False):
    q=N.n('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP' if doux else 'LINEAR'; N.ln(v,q.inputs[0])
    for i,x in enumerate((a,b,c,d)): q.inputs[i+1].default_value=x
    return q.outputs[0]
def _bruit(N,pos,ech,detail=1,tordu=0,etire=(1,1,1)):
    mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=[e/(ech*K) for e in etire]; N.ln(pos,mp.inputs[0]); t=N.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=detail; t.inputs['Distortion'].default_value=tordu; N.ln(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
def _plan(N,pos,nor,couche=False):
    """coordonnées (le long du mur, hauteur) propres à chaque face ; sol et toits : (x, y)"""
    s=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,s.inputs[0]); n=N.n('ShaderNodeSeparateXYZ'); N.ln(nor,n.inputs[0]); x,y,z=s.outputs; a,b,c=n.outputs
    lg=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',a,a),N.math('ADD',N.math('MULTIPLY',b,b),1e-6))); u=N.math('DIVIDE',N.math('SUBTRACT',N.math('MULTIPLY',y,a),N.math('MULTIPLY',x,b)),lg)
    plat=N.math('GREATER_THAN',N.math('ABSOLUTE',c),.8); choix=lambda p,q:N.math('ADD',N.math('MULTIPLY',p,plat),N.math('MULTIPLY',q,N.math('SUBTRACT',1,plat)))
    v=N.n('ShaderNodeCombineXYZ'); U,V=choix(x,u),choix(y,z); N.ln(V if couche else U,v.inputs[0]); N.ln(U if couche else V,v.inputs[1]); return v.outputs[0]
def peint(nom,c,joints=None,taille=None,rug=.88,met=0,emi=0,aplats=.15,teinte=.13,ecart=.10,trait=None,usure=.6,rayon=2.6,creux=.5,pied=None):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met
    base=lin(c); geo=N.n('ShaderNodeNewGeometry'); pos,nor=geo.outputs['Position'],geo.outputs['True Normal']
    # dérive lente chaud / froid, puis grandes touches aux bords francs
    ch=[min(1,v*k) for v,k in zip(base,(1+teinte,1+teinte*.2,1-teinte))]; fr=[v*k for v,k in zip(base,(1-teinte,1,1+teinte*1.3))]; col=N.mix(_plage(N,_bruit(N,pos,420,1),.35,.65,0,1),ch,fr) if teinte else base+[1]
    if aplats:
        t=_bruit(N,pos,120,2,.8,(1,1,.55)); f=N.math('ADD',_plage(N,t,.44,.48,0,1,True),_plage(N,t,.56,.61,0,1,True)); col=_facteur(N,col,N.math('MULTIPLY_ADD',f,aplats,1-aplats))
    if joints:
        l,h,f_=GABARIT[joints]; l,h=taille or(l,h); w=N.n('ShaderNodeTexBrick'); N.ln(_plan(N,pos,nor,joints=='planches'),w.inputs['Vector']); I=w.inputs; I['Scale'].default_value=1; I['Brick Width'].default_value=l*K; I['Row Height'].default_value=h*K; I['Mortar Size'].default_value=min(l,h)*K*(.05 if joints=='brique' else .028); I['Mortar Smooth'].default_value=.25; I['Bias'].default_value=0
        I['Color1'].default_value=[1-ecart]*3+[1]; I['Color2'].default_value=[1+ecart]*3+[1]; I['Mortar'].default_value=[1-(f_ if trait is None else trait)]*3+[1]; col=N.mix(1,col,w.outputs[0],'MULTIPLY')
    if pied: s=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,s.inputs[0]); col=_facteur(N,col,_plage(N,s.outputs[2],pied[0]*K,pied[1]*K,pied[2],pied[3],True))
    if creux: ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=.45; f=N.math('MULTIPLY_ADD',N.math('POWER',ao.outputs['AO'],1.3),-creux,creux); col=N.mix(f,col,[v*.28 for v in base])
    if usure:
        bv=N.n('ShaderNodeBevel'); bv.samples=3; bv.inputs['Radius'].default_value=rayon*K; d=N.n('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; N.ln(bv.outputs[0],d.inputs[0]); N.ln(nor,d.inputs[1]); f=N.math('MULTIPLY',_plage(N,d.outputs['Value'],.99,.9,0,usure),_plage(N,_bruit(N,pos,45,1),.3,.55,.25,1)); col=N.mix(f,col,[min(1,v*1.9+.03) for v in base])
    if isinstance(col,list): b.inputs['Base Color'].default_value=col
    else: N.ln(col,b.inputs['Base Color'])
    if emi: b.inputs['Emission Color'].default_value=base+[1]; b.inputs['Emission Strength'].default_value=emi
    return m
