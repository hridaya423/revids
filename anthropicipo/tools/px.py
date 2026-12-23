import cv2,numpy as np,json,sys
from multiprocessing import Pool
from trace import pot
cv2.setNumThreads(1); U=3
FR=list(range(624,662))
def rd(f): return cv2.imread(f'f/{f:04d}.jpg').astype(np.float32)
def disc(cx,cy,r,S=8):
    x0,y0=int(cx)-8,int(cy)-8; yy,xx=np.mgrid[0:17*S,0:17*S]; m=((xx+.5)/S+x0-cx-.0)**2+((yy+.5)/S+y0-cy)**2<=r*r
    return x0,y0,m.reshape(17,S,17,S).mean((1,3)).astype(np.float32)
def lat():
    F=rd(626)[880:1030]; L=F.max(2); L=L-L.mean(); Y,X=np.mgrid[880:1030,0:1920]+.5
    best=max((abs((L*np.exp(-2j*np.pi*X/p)).sum()),p) for p in np.arange(11.7,12,.004)); p=best[1]; ph=-np.angle((L*np.exp(-2j*np.pi*X/p)).sum())/2/np.pi*p
    e=max(((L*np.cos(2*np.pi*(Y-y0)/p)).sum(),y0) for y0 in np.arange(0,p,.05)); return p,ph%p,e[1]%p
def go(a):
    f,(p,ox,oy)=a; F=rd(f); bg=np.median(F[600:640],(0,1)); D=[]; R=np.tile(bg,(1080,1920,1)).astype(np.float32); R=R.astype(np.float32); T=F.copy()
    for j in range(int(760/p),int(1040/p)+1):
        for i in range(-1,int(1920/p)+2):
            cx,cy=ox+i*p,oy+j*p
            if not(3<cx<1917 and 790<cy<1030): continue
            y,x=int(cy),int(cx); c=F[y-2:y+3,max(0,x-2):x+3].reshape(-1,3); m=np.median(c,0)
            if m.max()<70 or m.max()-m.min()>45 or np.abs(c-m).mean()>14: continue
            x0,y0,d=disc(cx,cy,5.05); 
            yy,xx=slice(y0,y0+17),slice(max(0,x0),min(1920,x0+17)); d=d[:,max(0,-x0):17-max(0,x0+17-1920)]
            sel=F[yy,xx]; ring=(d==0); 
            if ((np.abs(sel-m).max(2)<30)&(d>.95)).sum()<.55*(d>.95).sum(): continue
            # reject big flat areas: corners of the cell must not match the dot colour
            cr=[F[int(cy+sy*5.6),int(np.clip(cx+sx*5.6,0,1919))] for sx in(-1,1) for sy in(-1,1)]
            if sum(np.abs(q-m).max()<25 for q in cr)>=3: continue
            D.append([round(cx,2),round(cy,2),*[int(v) for v in m[::-1]]]); R[yy,xx]=R[yy,xx]*(1-d[...,None])+m*d[...,None]
    E=np.abs(cv2.GaussianBlur(F-R,(0,0),.6)).max(2); m=(E>34); m[:600]=False
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); m=np.isin(l,[k for k in range(1,n) if st[k,4]>=7])
    y,x=np.where(m); sh=[]
    if len(x):
        x0,y0,x1,y1=max(0,x.min()-4),max(0,y.min()-4),min(1920,x.max()+5),min(1080,y.max()+5); C=F[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]
        g=sum(np.abs(np.roll(C,1,a)-C).max(2) for a in(0,1))
        pts=C[mm&(g<30)]; pts=pts[::max(1,len(pts)//12000)]
        PAL=np.float32(PALETTE); big=cv2.resize(C,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC); lab=np.argmin(((big[:,:,None]-PAL[None,None])**2).sum(3),2).astype(np.uint8); lab=cv2.medianBlur(lab,5)
        M=cv2.resize(mm.astype(np.float32),None,fx=U,fy=U,interpolation=cv2.INTER_LINEAR)>.5
        for k in range(len(PAL)):
            q=(lab==k)&M
            if q.sum()<30: continue
            ys,xs=np.where(q); a0,b0=ys.min()//U*U,xs.min()//U*U; q=np.pad(q[a0:ys.max()+4,b0:xs.max()+4],3); d,h=pot(q)
            if d: sh.append([int(x0+b0/U-1),round(float(y0+a0/U-1+h/U),2),[int(v) for v in PAL[k][::-1]],d])
    return f,dict(bg=[round(float(v),1) for v in bg[::-1]],dots=D,shapes=sh)
def init(p): global PALETTE; PALETTE=p
if __name__=='__main__':
    L=lat(); print('lattice',L)
    P=[]
    for f in(624,636,640,651,660):
        F=rd(f)[655:1000,740:1330]; g=sum(np.abs(np.roll(F,1,a)-F).max(2) for a in(0,1)); P.append(F[(g<24)&(F.max(2)>30)])
    P=np.concatenate(P); np.random.seed(1); P=P[np.random.permutation(len(P))[:60000]]
    # farthest-point palette over flat pixels, then refined
    _,lb,c=cv2.kmeans(P,18,None,(3,60,.5),4,cv2.KMEANS_PP_CENTERS); c=np.vstack([c,[[4,3,3]],[[17,13,11]]]).round(1); print(c[:,::-1].astype(int).tolist())
    with Pool(8,init,(c.tolist(),)) as p: r=dict(p.map(go,[(f,L) for f in FR]))
    json.dump(r,open('px.json','w'),separators=(',',':')); print(len(json.dumps(r))//1000,'KB',[(f,len(v['dots']),len(v['shapes'])) for f,v in r.items()][::9])
