"""Le Guardian des schémas : le colosse de scene/gardien.py, dans les deux couleurs, vu comme les figurines.
    python gardiens.py ../interface     écrit gardien-allie.webp (de dos) et gardien-ennemi.webp (de face)"""
import os,sys,math,tempfile
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,ICI+'/scene'); import commun as c
from PIL import Image
bpy=c.bpy; c.init('jaune'); ns={k:v for k,v in vars(c).items() if not k.startswith('__')}; exec(compile(open(f'{c.ICI}/gardien.py').read(),'g','exec'),ns); from peint_verte import peint
S=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
P={}
for nom,col,le,rot in(('allie',(58,128,196),(190,226,255),90),('ennemi',(206,76,54),(255,206,120),-90)): P[nom]=ns['gardien'](0,0,0,rot,peint('p '+nom,col,rug=.55,met=.1,usure=.35,rayon=2.5,touche=40,coulures=0,pied=0,brosse=.06),le)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=48; S.cycles.use_denoising=True; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=352; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
W=bpy.data.worlds.new('w2'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.9,1); W.node_tree.nodes['Background'].inputs[1].default_value=.9
for r,e,k,a in(((38,-30,0),4.6,(1,.93,.82),.15),((-55,25,0),2.2,(.7,.85,1),.3)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=k; l.angle=a; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(v) for v in r]; S.collection.objects.link(o)
k=bpy.data.cameras.new('c'); k.type='ORTHO'; k.ortho_scale=3.7; o=bpy.data.objects.new('c',k); S.collection.objects.link(o); S.camera=o; i=math.radians(48); z=1.4; o.location=(0,-20*math.sin(i),z+20*math.cos(i)); o.rotation_euler=(i,0,0)
for nom in P:
    for q,l in P.items(): [setattr(x,'hide_render',q!=nom) for x in l]
    S.render.filepath=f=f'{tempfile.gettempdir()}/gardien_{nom}.png'; bpy.ops.render.render(write_still=True); Image.open(f).crop((70,5,282,312)).save(f'{sys.argv[1]}/gardien-{nom}.webp',quality=84,method=6)
