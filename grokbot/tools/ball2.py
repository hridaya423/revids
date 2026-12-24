import cv2,numpy as np,json
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import minimize
from scipy.signal import savgol_filter
from track import C,Y,track
from ball import ball
from bots import trace,enc
K={15:(958.8,1256.6,961),25:(960.9,1201.5,958.1),33:(959.5,1178.3,960.2),51:(934.8,1121.8,923.4),55:(875.4,1063.5,836.2),57:(771.6,965.9,685.3),58:(663.6,870.4,526.5),59:(524.6,715.3,278.4),60:(443.1,614.4,131.7),61:(415,590,113),62:(395,575,102)}
def fit(f):
    ks=sorted(K);p=[np.interp(f,ks,[K[k][i] for k in ks]) for i in range(3)];s=ball(f);best=(1e9,None)
    for d in (12,4):
        q=p if best[1] is None else best[1]
        for a in(-d,0,d):
            for b in(-d,0,d):
                m=minimize(lambda v:-s(*v),[q[0]+a,q[1]+b,q[2]+b],method='Nelder-Mead',options={'xatol':.05,'fatol':.005,'maxiter':100})
                if m.fun<best[0]: best=(m.fun,m.x)
    return f,[float(v) for v in best[1]],float(-best[0])
def gradfit(a):
    f,(cx,cy,r),mask=a
    im=C(f);yy,xx=np.mgrid[0:1080:3,0:1920:3];m=(np.hypot(xx-cx,yy-cy)<r-4);px=im[::3,::3];m&=px[...,1]<140
    u=(xx[m]-cx)/r;v=(yy[m]-cy)/r;c=px[m]
    A=np.stack([np.ones_like(u),u,v],1);g=np.linalg.lstsq(A,c@np.array([.0722,.7152,.2126]),rcond=None)[0]
    ang=float(np.arctan2(g[2],g[1]));t=u*np.cos(ang)+v*np.sin(ang);bins=np.linspace(-1,1,13);out=[]
    for i,b in enumerate(bins):
        q=np.abs(t-b)<.09;out.append([int(round(z)) for z in np.median(c[q],0)[::-1]] if q.sum()>20 else None)
    idx=[i for i,o in enumerate(out) if o]
    out=[out[min(idx,key=lambda j:abs(j-i))] for i in range(13)]
    return f,round(ang,3),out
def eyes(f):
    # white eyes over the ball
    im=C(f);x0,y0,w,h=(0,0,1920,1080)
    r=[]
    box=(0,0,1900,1080) if f<61 else (280,420,170,160)
    t=trace(f,box,(254,254,254),(80,50,165),pick=False,tol=.12,gate=80)
    if not t:return f,0
    return f,enc([p for p in t[0] if cv2.contourArea(p.astype(np.float32))>25])
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:
        F={f:(p,s) for f,p,s in ex.map(fit,range(15,63))}
        E=dict(ex.map(eyes,range(15,117)))
        G=0
        for i in range(3):
            pass
        fs=sorted(F);P=np.array([F[f][0] for f in fs]);S=np.array([F[f][1] for f in fs])
        w=S>22;print('low contrast',[f for f,q in zip(fs,w) if not q])
        for i in range(3):
            good=np.array(fs)[w];P[:,i]=np.interp(fs,good,P[w,i])
        P[:41]=savgol_filter(P[:41],7,2,axis=0)
        print(np.round(P[::3],1).tolist())
        G={f:(a,c) for f,a,c in ex.map(gradfit,[(f,tuple(P[f-15]),None) for f in fs])}
        print({f:G[f][0] for f in fs[::4]})
    json.dump({'a':15,'c':np.round(P,2).tolist(),'g':[G[f] for f in fs],'eyes':[E[f] for f in range(15,117)]},open('ref/t/ball.json','w'))
