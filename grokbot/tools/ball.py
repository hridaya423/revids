import cv2,numpy as np,json
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import least_squares
from track import C,Y
rows=list(range(0,1080,67))+[1079]
def grad(f):
    im=C(f);return [[int(round(v)) for v in cv2.GaussianBlur(im,(1,9),0)[r,0:4].mean(0)[::-1]] for r in rows]
def ball(f):
    # circle maximising signed radial edge contrast
    im=cv2.GaussianBlur(C(f),(0,0),1.5);W=np.array([1,1,1.])
    def score(c,cy,r,ret=False):
        th=np.linspace(-np.pi,0,240) if r>420 else np.linspace(-np.pi,np.pi,360)
        ct,st=np.cos(th),np.sin(th)
        def smp(rr):
            x=(c+rr*ct).astype(np.float32);y=(cy+rr*st).astype(np.float32);ok=(x>3)&(x<1916)&(y>3)&(y<1076)
            return cv2.remap(im,x[None],y[None],1)[0],ok
        a,o1=smp(r-3);b,o2=smp(r+3);ok=o1&o2
        if ok.sum()<30:return 0
        d=np.abs(a-b).sum(1)[ok];return np.minimum(d,60).mean()
    return score
def run(f):
    return f,grad(f)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: g=dict(ex.map(run,range(15,117)))
    json.dump({'a':15,'rows':rows,'v':[g[f] for f in range(15,117)]},open('ref/t/purplebg.json','w'))
    def ev(a):
        from scipy.optimize import minimize
        f,p0=a;s=ball(f);best=None
        return f
    # sequential fit, forward from a high-contrast frame each way
    from scipy.optimize import minimize
    res={}
    def fit(f,p):
        s=ball(f);best=(1e9,None)
        for d in (30,10,3): 
            q=p if best[1] is None else best[1]
            for dx in (-d,0,d):
                for dr in (-d,0,d):
                    m=minimize(lambda v:-s(*v),[q[0]+dx,q[1]+dr,q[2]+dr],method='Nelder-Mead',options={'xatol':.05,'fatol':.005,'maxiter':120})
                    if m.fun<best[0]: best=(m.fun,m.x)
        return best
    for f,p in((15,(960,1200,945)),(25,(960,1190,945)),(33,(960,1190,945)),(51,(960,1190,920)),(55,(880,1100,830)),(57,(770,965,680)),(58,(480,800,520)),(59,(530,720,280)),(60,(470,605,135))):
        r=fit(f,p);print(f,np.round(r[1],1),round(-r[0],1),flush=True)
