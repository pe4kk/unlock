import json,urllib.request,time,sys,array,os
now=int(time.time()); P=array.array('f'); t0=time.time(); n=0
from concurrent.futures import ThreadPoolExecutor
def page(i):
    b=now-86400-i*2700
    u=f"https://api.deadlock-api.com/v1/matches/metadata?include_player_death_details=true&include_player_info=true&min_unix_timestamp={b-2700}&max_unix_timestamp={b}&min_duration_s=1200&game_mode=normal&limit=400"
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Unlock/1.0'}),timeout=45); c=r.headers.get('X-CH-Read-Compressed-Bytes'); d=json.loads(r.read())
    except urllib.error.HTTPError as e: return i,0,str(e.code)+str(e.read()[:200]),[]
    except Exception as e: return i,0,str(e)[:100],[]
    o=[]
    for m in d:
        for p in m.get('players') or []:
            for x in p.get('death_details') or []:
                for t,k in enumerate(('death_pos','killer_pos')):
                    v=x.get(k)
                    v=list(v.values()) if isinstance(v,dict) else v
                    if v and abs(v[1])<2700: o+=[v[0],v[1],v[2],t]
    return i,len(d),c,o
A,B=int(sys.argv[1]),int(sys.argv[2])
with ThreadPoolExecutor(4) as e:
    for i,m,c,o in e.map(page,range(A,B)):
        P.extend(o); n+=m; print(i,m,c,len(o)//4,round(time.time()-t0),flush=True)
P.tofile(open(f'h/morts_{A}.bin','wb'))
