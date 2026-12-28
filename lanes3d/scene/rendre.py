"""python rendre.py <lane> <dossier> [--vues haut,B054,...] [--larg 800] [--ech 24]
Construit la lane (<lane>.py) une seule fois, puis rend chaque vue. Une vue = « haut » ou l'identifiant d'une photo (position et direction lues sur la minimap),
ajustée au besoin dans vues_<lane>.json : {"B054": {"x":…, "y":…, "z":…, "dir":…, "pitch":…, "fov":…, "recul":…, "cote":…, "haut":…}}."""
import argparse,json,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import commun as c
a=argparse.ArgumentParser(); a.add_argument('lane'); a.add_argument('sortie'); a.add_argument('--vues',default='haut'); a.add_argument('--larg',type=int,default=800); a.add_argument('--ech',type=int,default=24); a=a.parse_args()
t=time.time(); c.init(a.lane); ns={k:v for k,v in vars(c).items() if not k.startswith('__')}; exec(compile(open(f'{c.ICI}/{a.lane}.py').read(),f'{a.lane}.py','exec'),ns); c.L.vider(); print('scène',round(time.time()-t),'s,',len(c.bpy.data.objects),'objets',flush=True)
r=f'{c.ICI}/../ref/ref.json'; P={m['id']:dict(x=m['X'],y=m['Y'],dir=m['dir']) for q in(json.load(open(r)) if os.path.exists(r) else {}).values() for m in q}; f=f'{c.ICI}/vues_{a.lane}.json'; X=json.load(open(f)) if os.path.exists(f) else {}
os.makedirs(a.sortie,exist_ok=True)
for v in a.vues.split(','):
    t=time.time(); c.rendre('haut' if v=='haut' else {**P.get(v,{}),**X.get(v,{})},f'{a.sortie}/{v}.png',a.larg,a.ech); print(v,round(time.time()-t),'s',flush=True)
