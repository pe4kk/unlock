# Le gardien, de York, de Greenwich et des schémas : colosse de fonte à chapeau-passoire, construit par nous. Lu par chaque lane avec ses propres outils (sphere, tour, tube, texte, mat).
# Places officielles, en unités de la lane : York (281,2056) et (-913,-1922), Broadway (0,1856) et (0,-1856), Greenwich (846,1922) et (-281,-2056).
pi=math.pi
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
                t=t0+(i-(len(mot)-1)/2)*5.6/r_; w=texte(c,r_*math.cos(t),r_*math.sin(t),214+h,7,le,math.degrees(t)+90,ep=.4,police='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'); w.rotation_euler.rotate_axis('X',-math.asin(max(-.6,min(.6,h/74)))); o.append(w)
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
    return o
