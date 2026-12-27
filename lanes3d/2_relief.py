import numpy as np,glob,cv2,sys
from concurrent.futures import ProcessPoolExecutor
P=np.concatenate([np.fromfile(f,dtype=np.float32) for f in glob.glob('h/morts_*.bin')]).reshape(-1,4)
P=P[(abs(P[:,1])<2650)&(P[:,2]>40)&(P[:,2]<1400)]
C=16;HX=2784;HY=2560;B=8
def lane(a):
    n,cx=a; q=P[abs(P[:,0]-cx)<HX]; w=2*HX//C; h=2*HY//C; nb=1400//B
    H=np.zeros((h,w,nb),np.float32); np.add.at(H,(((HY-q[:,1])/C).astype(int).clip(0,h-1),((q[:,0]-cx+HX)/C).astype(int).clip(0,w-1),(q[:,2]/B).astype(int).clip(0,nb-1)),1)
    N=H.sum(2); G=np.stack([cv2.blur(H[:,:,k],(3,3))*9 for k in range(nb)],2)*.35+H*.65*3
    # une surface : une hauteur bien plus fréquente que ses voisines
    v=sum(np.roll(G,s,2) for s in(-3,-2,2,3))/4; s=(G>2.5)&(G>2.2*v+1)&(G>=np.roll(G,1,2))&(G>=np.roll(G,-1,2))
    z=np.arange(nb)*B+B/2
    bas=np.where(s.any(2),z[s.argmax(2)],np.nan); T=s&(G>.12*G.max(2,keepdims=True)); haut=np.where(T.any(2),z[nb-1-T[:,:,::-1].argmax(2)],np.nan)
    maxi=np.where(N>5,0,np.nan)
    np.savez(f'h/{n}.npz',bas=bas,haut=haut,N=N,G=G.astype(np.float16)); 
    c=np.nan_to_num(bas); u,k=np.unique(c[c>0],return_counts=True); print(n,len(q),np.isfinite(bas).mean(),sorted(zip(k,u),reverse=True)[:10])
    carte=cv2.imread('carte.png',-1)[:,:,3]; M=np.float32([[1024/21504*C/5,0,(cx-HX+10752)/21504*1024],[0,1024/21504*C/5,(10752-HY)/21504*1024]])
    m=cv2.warpAffine(carte,M,(w*5,h*5),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR); e=cv2.Canny((m>90).astype(np.uint8)*255,50,100)>0
    for t,g in(('bas',bas),('haut',haut)):
        x=np.nan_to_num((g-200)/800*255).clip(0,255).astype(np.uint8); I=cv2.applyColorMap(x,cv2.COLORMAP_TURBO); I[np.isnan(g)]=(25,25,25); I=cv2.resize(I,(w*5,h*5),interpolation=0); I[e]=(255,255,255)
        for gx in range(0,w*5,125): cv2.putText(I,str(int(cx-HX+gx/5*C)),(gx,10),0,.33,(255,255,255),1); I[::4,gx]=(120,120,120)
        for gy in range(0,h*5,125): cv2.putText(I,str(int(HY-gy/5*C)),(0,gy+10),0,.33,(255,255,255),1); I[gy,::4]=(120,120,120)
        cv2.imwrite(f'crit/s_{n}_{t}.png',I)
with ProcessPoolExecutor(3) as e: list(e.map(lane,(('jaune',-7311),('bleue',0),('verte',7311))))
