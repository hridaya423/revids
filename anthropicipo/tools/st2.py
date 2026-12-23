import cv2,numpy as np,json
from multiprocessing import Pool
cv2.setNumThreads(1); U=1.5; W,H=1920,1080
R={r['n']:r for r in json.load(open('still.json'))}
def start(k): return 1037+16*k
def P(r,f): x=f-r['mid']; return [np.polyval(p,x) for p in r['pol']]
def wide(r): return start(r['k'])-3
def geo(r): return (int(W*U),int((H+ (900 if r['n']=='gene' else 0))*U))
RX={n:({int(f):np.array(v[2]) for f,v in o.items()}) for n,o in json.load(open('refine1.json')).items()}
def corr(n,f):
    o=RX[n]; k=sorted(o)
    if f in o: X=o[f]
    else: x=np.array(k)-np.mean(k); A=np.array([o[q].ravel() for q in k]); X=np.array([np.polyval(np.polyfit(x,A[:,j],1),f-np.mean(k)) for j in range(6)]).reshape(2,3)
    return np.vstack([X,[0,0,1]])
def M_c2f(r,f): return corr(r['n'],f)@M0(r,f)
def M0(r,f): # canvas px -> frame px
    s0,ro0,dx0,dy0=P(r,wide(r)); s,ro,dx,dy=P(r,f)
    def T(s,ro,dx,dy): c,n=np.cos(np.radians(ro))*s,np.sin(np.radians(ro))*s; return np.array([[c,-n,W/2+dx-c*W/2+n*H/2],[n,c,H/2+dy-n*W/2-c*H/2],[0,0,1]])
    off=600 if r['n']=='gene' else 0
    C=np.array([[1/U,0,0],[0,1/U,-off],[0,0,1]])
    if r['n']=='gene': T0=T(s0,ro0,dx0,0)
    else: T0=T(s0,ro0,dx0,dy0)
    return T(s,ro,dx,dy)@np.linalg.inv(T0)@C
def merge(n):
    r=R[n]; g=geo(r); acc=np.zeros((g[1],g[0],3),np.float32); wt=np.zeros((g[1],g[0]),np.float32)
    for f in range(r['a'],r['b']+1):
        im=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); mk=cv2.imread(f'mask/{f:04d}.png',0); w=1-cv2.GaussianBlur((mk>0).astype(np.float32),(0,0),1.5); w[mk>0]=0
        w[:2]=w[-2:]=0; w[:,:2]=w[:,-2:]=0
        M=M_c2f(r,f)[:2]; s=P(r,f)[0]
        a=cv2.warpAffine(im,M,g,flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); q=cv2.warpAffine(w,M,g,flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)*s**5
        acc+=a*q[...,None]; wt+=q
    out=acc/np.maximum(wt,1e-4)[...,None]
    return n,np.clip(out,0,255).astype(np.float16),wt.astype(np.float16)
def small(n,f,q=4):
    z=Z[n]; M=np.linalg.inv(np.diag([q,q,1.]))@M_c2f(R[n],f); 
    a=cv2.warpAffine(z[0],M[:2],(W//q,H//q),flags=cv2.INTER_AREA); w=cv2.warpAffine(z[1],M[:2],(W//q,H//q)); return a,w
if __name__=='__main__':
    print(Pool(6).map(merge,list(R)))
    Z={}
    for n in R:
        z=np.load(f'still/{n}.npz'); Z[n]=(cv2.GaussianBlur(z['im'].astype(np.float32),(0,0),2.5),(z['w']>.01).astype(np.float32))
    L=list(R.values())
    for A,B in zip(L,L[1:]):
        if B['k']!=A['k']+1: continue
        o=[]
        for f in range(A['b']+1,B['a']):
            F=cv2.GaussianBlur(cv2.imread(f'f/{f:04d}.jpg').astype(np.float32),(0,0),1.7)[2::4,2::4]; a,wa=small(A['n'],f); b,wb=small(B['n'],f)
            m=(wa>.99)&(wb>.99); m[125:145,100:380]=False
            X=np.c_[a[m].ravel(),b[m].ravel(),np.ones(m.sum()*3)]; c,*_=np.linalg.lstsq(X,F[m].ravel(),rcond=None); e=np.abs(X@c-F[m].ravel()).mean()
            o.append((f-start(B['k']),*np.round(c,3).tolist(),round(float(e),2)))
        print(A['n'],B['n'],o)
