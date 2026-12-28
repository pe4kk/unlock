"""Matières peintes de Broadway, entièrement calculées (aucune image) : elles prolongent peint.py avec ce qui fait la peinture du jeu.

Une seule fonction pour tous les murs de la lane, peint(nom, couleur, joints=…), et une pour les vitres, vitre_peinte(nom, couleur…).
Couches, de bas en haut :
    teinte     dérive lente chaud / froid
    touches    coups de pinceau : cellules allongées, trois valeurs franches, deux tailles
    blocs      chaque pierre ou brique prend une valeur parmi quatre ; joints tremblés qui s'effacent par endroits, filet clair sous le joint
    fissures   rares, fines, là où un bruit lent le permet
    coulures   traînées verticales sombres, seulement sous une saillie (corniche, appui, auvent)
    pied       salissure au bas des murs, bord irrégulier
    creux      angles rentrants assombris ; usure : arêtes saillantes éclaircies par touches"""
import bpy
from commun import lin,_N,K
from peint import _facteur,_plage,_bruit,_plan
GABARIT={'brique':(26,9,.42),'pierre':(92,40,.5),'planches':(900,22,.5)}
RUE=388
def _rampe(N,v,pas):
    """escalier de valeurs franches : pas = [(seuil, valeur)]"""
    q=N.n('ShaderNodeValToRGB'); r=q.color_ramp; r.interpolation='CONSTANT'
    while len(r.elements)<len(pas): r.elements.new(.5)
    for e,(p,c) in zip(r.elements,pas): e.position=p; e.color=(c,c,c,1)
    N.ln(v,q.inputs[0]); return q.outputs[0]
def _const(N,v): q=N.n('ShaderNodeValue'); q.outputs[0].default_value=v; return q.outputs[0]
def _vec(N,op,a,b=None,s=None):
    q=N.n('ShaderNodeVectorMath'); q.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(tuple,list)): q.inputs[i].default_value=v
        else: N.ln(v,q.inputs[i])
    if s is not None: q.inputs['Scale'].default_value=s
    return q.outputs['Value'] if op=='DOT_PRODUCT' else q.outputs[0]
def _tremble(N,p,ech,force):
    """déplace les coordonnées de force unités : bords dessinés à la main"""
    t=N.n('ShaderNodeTexNoise'); t.noise_dimensions='2D'; t.inputs['Detail'].default_value=1; t.inputs['Scale'].default_value=1/(ech*K); N.ln(p,t.inputs['Vector']); return _vec(N,'ADD',p,_vec(N,'SCALE',_vec(N,'SUBTRACT',t.outputs['Color'],(.5,.5,.5)),s=2*force*K))
def _cellules(N,p,l,h,angle,quoi='Color'):
    m=N.n('ShaderNodeMapping'); m.vector_type='TEXTURE'; m.inputs['Rotation'].default_value=(0,0,angle); m.inputs['Scale'].default_value=(l*K,h*K,1); N.ln(p,m.inputs[0]); v=N.n('ShaderNodeTexVoronoi'); v.voronoi_dimensions='2D'; v.inputs['Scale'].default_value=1
    if quoi=='bord': v.feature='DISTANCE_TO_EDGE'
    N.ln(m.outputs[0],v.inputs['Vector']); return v.outputs['Distance'] if quoi=='bord' else v.outputs['Color']
def _brique(N,p,l,h,joint,doux=.3):
    w=N.n('ShaderNodeTexBrick'); N.ln(p,w.inputs['Vector']); I=w.inputs; I['Scale'].default_value=1; I['Brick Width'].default_value=l*K; I['Row Height'].default_value=h*K; I['Mortar Size'].default_value=joint*K; I['Mortar Smooth'].default_value=doux; I['Bias'].default_value=0
    I['Color1'].default_value=(0,0,0,1); I['Color2'].default_value=(1,1,1,1); I['Mortar'].default_value=(.5,.5,.5,1); return w.outputs['Color'],w.outputs['Fac']
def peint(nom,c,joints=None,taille=None,rug=.88,met=0,emi=0,aplats=.09,teinte=.15,ecart=.17,trait=None,usure=.75,rayon=3.0,creux=.5,pied=None,fissures=.12,coulures=.16,sale=.3,relief=.55,vie=.34):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met
    base=lin(c); geo=N.n('ShaderNodeNewGeometry'); pos,nor=geo.outputs['Position'],geo.outputs['True Normal']; p=_plan(N,pos,nor); pt=_tremble(N,_tremble(N,p,150,26),40,8)
    ch=[min(1,v*k) for v,k in zip(base,(1+teinte,1+teinte*.15,1-teinte))]; fr=[v*k for v,k in zip(base,(1-teinte,1,1+teinte*1.3))]; col=N.mix(_plage(N,_bruit(N,pos,380,1),.38,.62,0,1),ch,fr)
    # coups de pinceau : grandes touches presque horizontales, puis petites touches inclinées
    g,q=[N.n('ShaderNodeSeparateColor') for _ in(0,1)]; N.ln(_cellules(N,pt,150,58,.22),g.inputs[0]); N.ln(_cellules(N,pt,46,15,-.35),q.inputs[0])
    v=N.math('MULTIPLY',_rampe(N,g.outputs[0],[(0,1-aplats*1.25),(.3,1),(.74,1+aplats)]),_rampe(N,q.outputs[0],[(0,1-aplats*.75),(.24,1),(.82,1+aplats*.8)]))
    # larges coups de brosse, bien plus grands que les pierres : c'est eux qu'on voit de loin
    v=N.math('MULTIPLY',v,_plage(N,_bruit(N,pos,230,2,.9,(1,1,2.2)),.36,.64,.87,1.13))
    if vie:                                          # crasse en nuages déchirés, puis grain et éclats de quelques centimètres
        v=N.math('MULTIPLY',v,_plage(N,_bruit(N,pos,85,5,.6),.3,.7,1-.3*vie,1+.2*vie)); gr=_bruit(N,pos,9,3); v=N.math('MULTIPLY',v,_plage(N,gr,.3,.7,1-.17*vie,1+.13*vie))
    creuse=N.math('MULTIPLY_ADD',gr,.5,_bruit(N,pos,30,2)) if vie else _bruit(N,pos,30,2)                         # hauteur : grain de la pierre, creusé aux joints, blocs plus ou moins saillants
    if joints:
        l,h,f_=GABARIT[joints]; l,h=taille or(l,h); f_=f_ if trait is None else trait; pj=_tremble(N,p,34,1.0 if joints=='brique' else 1.6); e=min(l,h)*(.055 if joints=='brique' else .03); s=max(1,ecart/.17)
        if joints=='planches': pj=_plan(N,pos,nor,True)
        t,j=_brique(N,pj,l,h,e); libre=joints=='pierre' and l<2000          # pierre : l'appareil n'apparaît que par plaques, le reste du mur est lisse
        eff=_plage(N,_bruit(N,pos,190,2),.5,.6,.04,.9) if libre else _plage(N,_bruit(N,pos,95,1),.36,.52,.3,1); ecart*=.62 if libre else 1; j_=j; j=N.math('MULTIPLY',j,eff) if libre else j; creuse=N.math('ADD',N.math('MULTIPLY_ADD',j,-1.5,N.math('MULTIPLY',creuse,.9)),N.math('MULTIPLY',t,.7)); v=N.math('MULTIPLY',v,_rampe(N,t,[(0,1-ecart*1.35),(.2,1-ecart*.4),(.5,1+ecart*.3),(.86,1+ecart*1.25)]))
        _,j2=_brique(N,_vec(N,'ADD',pj,(0,(e*1.9)*K,0)),l,h,e*.8)
        v=N.math('MULTIPLY',v,N.math('MULTIPLY_ADD',N.math('MULTIPLY',j2,eff),f_*.55,1)); v=N.math('MULTIPLY',v,N.math('MULTIPLY_ADD',N.math('MULTIPLY',j_,eff),-f_,1))
    if fissures:
        d=_cellules(N,_tremble(N,pt,26,9),210,260,.5,'bord'); f=N.math('MULTIPLY',_plage(N,d,.003,.011,1,0),_plage(N,_bruit(N,pos,260,1),.55,.6,0,1)); v=N.math('MULTIPLY',v,N.math('MULTIPLY_ADD',f,-fissures,1))
    if coulures:                                     # une saillie au-dessus = moins de ciel vu en regardant vers le haut
        ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=1; ao.inputs['Distance'].default_value=1.3; N.ln(_vec(N,'NORMALIZE',_vec(N,'ADD',_vec(N,'SCALE',nor,s=.75),(0,0,.8))),ao.inputs['Normal'])
        mp=N.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/(17*K),1/(340*K),1); N.ln(p,mp.inputs[0]); t=N.n('ShaderNodeTexNoise'); t.noise_dimensions='2D'; t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=1; N.ln(mp.outputs[0],t.inputs['Vector'])
        f=N.math('MULTIPLY',_plage(N,t.outputs[0],.5,.57,0,1),_plage(N,ao.outputs['AO'],.86,.45,0,1)); v=N.math('MULTIPLY',v,N.math('MULTIPLY_ADD',f,-coulures,1))
    z=N.n('ShaderNodeSeparateXYZ'); N.ln(pos,z.inputs[0]); z=z.outputs[2]
    if pied: v=N.math('MULTIPLY',v,_plage(N,z,pied[0]*K,pied[1]*K,pied[2],pied[3],True))
    col=_facteur(N,col,v)
    if sale:                                         # éclaboussures : du trottoir à hauteur d'épaule, limite déchirée
        lim=N.math('MULTIPLY_ADD',_bruit(N,pos,60,2,0,(1,1,.45)),-1.9,z); f=N.math('MULTIPLY',_plage(N,lim,(RUE-60)*K,(RUE+25)*K,1,0,True),N.math('GREATER_THAN',z,(RUE-3)*K)); f=N.math('MULTIPLY',f,sale); col=N.mix(f,col,[v*.22+.004 for v in base])
    if creux or usure: ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=1; ao.inputs['Distance'].default_value=.45; ao=ao.outputs['AO']
    if creux: col=N.mix(N.math('MULTIPLY_ADD',N.math('POWER',ao,1.3),-creux,creux),col,[v*k for v,k in zip(base,(.24,.22,.28))])
    if usure:
        bv=N.n('ShaderNodeBevel'); bv.samples=2; bv.inputs['Radius'].default_value=rayon*K; f=N.math('MULTIPLY',_plage(N,_vec(N,'DOT_PRODUCT',bv.outputs[0],nor),.985,.9,0,usure),_plage(N,_bruit(N,pos,38,1),.38,.5,.12,1)); f=N.math('MULTIPLY',f,_plage(N,ao,.4,.7,0,1)); col=N.mix(f,col,[min(1,v*2.1+.035) for v in base])
    if relief: bu=N.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=relief; bu.inputs['Distance'].default_value=2.6*K; N.ln(creuse,bu.inputs['Height']); N.ln(bu.outputs[0],b.inputs['Normal'])
    N.ln(col,b.inputs['Base Color'])
    if emi: N.ln(col,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emi
    return m
def vitre_peinte(nom,c=(255,214,174),bord=(150,96,74),emi=.5,dist=.34,voile=.5):
    """vitre éclairée du jeu : centre crème, bords brunis près du cadre, voile plus sombre par endroits (stores, meubles)"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.45; geo=N.n('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    ao=N.n('ShaderNodeAmbientOcclusion'); ao.samples=2; ao.inputs['Distance'].default_value=dist; f=_plage(N,ao.outputs['AO'],.42,.95,0,1,True); col=N.mix(f,lin(bord),lin(c)); b.inputs['Base Color'].default_value=[v*.35 for v in lin(c)]+[1]; N.ln(col,b.inputs['Emission Color'])
    t=_bruit(N,pos,120,1); N.ln(N.math('MULTIPLY',_plage(N,t,.42,.58,1-voile,1.15,True),_plage(N,f,0,1,emi*.45,emi)),b.inputs['Emission Strength']); return m
def vitrail(nom,emi=.3,c=(232,196,120),bord=(150,112,72)):
    """verrière éclairée par grands carreaux : la plupart brunis, quelques-uns vifs, rideaux verticaux à peine visibles"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=_N(m); b=N.t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.5; geo=N.n('ShaderNodeNewGeometry'); pos=geo.outputs['Position']; p=_plan(N,pos,geo.outputs['True Normal'])
    t,_=_brique(N,p,158,196,0); f=_rampe(N,t,[(0,.2),(.4,.3),(.72,.44),(.88,1)]); r=_plage(N,_bruit(N,p,24,0,0,(1,.02,1)),.4,.6,.78,1.05,True); g=_plage(N,_bruit(N,pos,500,1),.35,.65,.7,1.2)
    b.inputs['Base Color'].default_value=lin((70,58,44))+[1]; N.ln(N.mix(f,lin(bord),lin(c)),b.inputs['Emission Color']); N.ln(N.math('MULTIPLY',N.math('MULTIPLY',N.math('MULTIPLY',f,r),g),emi*1.6),b.inputs['Emission Strength']); return m
def lueur(nom,c,centre,rayon,emi=.4):
    """mur baigné d'une lumière rasante : vif autour de centre (x,z), brun sombre au loin, larges coups de pinceau"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m=peint(nom,c,'pierre',(170,90),ecart=.06,trait=.22,sale=0); N=_N(m); b=N.t.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; pos=N.n('ShaderNodeNewGeometry').outputs['Position']; d=_vec(N,'MULTIPLY',_vec(N,'SUBTRACT',pos,(centre[0]*K,0,centre[1]*K)),(1.15,0,.8)); q=N.n('ShaderNodeVectorMath'); q.operation='LENGTH'; N.ln(d,q.inputs[0])
    r=N.math('ADD',N.math('DIVIDE',q.outputs['Value'],rayon*K),N.math('MULTIPLY_ADD',_bruit(N,pos,520,3,1.2),.7,-.35)); f=_plage(N,r,.1,1.05,1,.05,True); N.ln(N.mix(f,_facteur(N,src,_const(N,.55)),src),b.inputs['Emission Color']); N.ln(N.math('MULTIPLY',f,emi*1.5),b.inputs['Emission Strength']); return m
