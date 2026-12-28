"""python nuit_haut.py <lane> <dossier> <larg> <ech> : la vue de haut, de nuit. Ne change pas les fichiers des lanes."""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import commun as c
lane,dos,larg,ech=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); t=time.time()
c.init(lane); ns={k:v for k,v in vars(c).items() if not k.startswith('__')}; exec(compile(open(f'{c.ICI}/{lane}.py').read(),f'{lane}.py','exec'),ns); c.L.vider(); print(lane,'scene',round(time.time()-t),flush=True)
os.makedirs(dos,exist_ok=True)
V={'n1':dict(soleil_haut=.55,ambiance_haut=.32,expo_haut=1.0),'n2':dict(soleil_haut=.3,ambiance_haut=.16,expo_haut=1.0)}
T={'jaune':(176,184,214),'bleue':(150,172,226),'verte':(150,186,214)}[lane]
for n,v in V.items():
    c.AMB.update(v,soleil=T); t=time.time(); c.rendre('haut',f'{dos}/{lane}_{n}.png',larg,ech); print(lane,n,round(time.time()-t),flush=True)
