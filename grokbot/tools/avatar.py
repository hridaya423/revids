import cv2,numpy as np,json
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import minimize
from track import C
def arc(im,c,cy,r,t0,t1,clip=None,d=1.6):
    th=np.linspace(t0,t1,300);x=lambda q:(c+(r+q)*np.cos(th)).astype(np.float32)[None];y=lambda q:(cy+(r+q)*np.sin(th)).astype(np.float32)[None]
    a=cv2.remap(im,x(-d),y(-d),1)[0];b=cv2.remap(im,x(d),y(d),1)[0];s=np.minimum(np.abs(a-b).sum(1),90)
    if clip is not None:
        k=np.hypot(x(0)[0]-clip[0],y(0)[0]-clip[1])<clip[2]-4
        if k.sum()<20:return 0
        return s[k].mean()
    return s.mean()
def fit(fn,p,ds):
    best=(1e9,p)
    for d in ds:
        q=best[1]
        for a in(-d,0,d):
            for b in(-d,0,d):
                for c in(-d,0,d):
                    m=minimize(lambda v:-fn(*v),[q[0]+a,q[1]+b,q[2]+c],method='Nelder-Mead',options={'xatol':.03,'fatol':.01,'maxiter':90})
                    if m.fun<best[0]: best=(m.fun,m.x)
    return best
def run(f):
    im=cv2.GaussianBlur(C(f),(0,0),.7);pi=np.pi
    y0=np.interp(f,[61,62,63,64,66,70,80,100],[545,543,541,540,540,540,539.5,539]);r0=np.interp(f,[62,64,70,76,100],[86,84,73,69,66]);x0=np.interp(f,[62,100,105,116],[381,373.5,373.5,360])
    A=fit(lambda *v:arc(im,*v,-pi,pi),(x0,y0,r0),(6,2))
    top=np.interp(f,[62,64,70,76,100],[494,499,502,502,503]);a=A[1]
    B=fit(lambda *v:arc(im,*v,-pi*.95,-pi*.05,clip=a) if 40<v[2]<200 else 0,(a[0]-6,top+90,90),(12,3))
    return f,[round(float(v),2) for v in A[1]],round(-A[0],1),[round(float(v),2) for v in B[1]],round(-B[0],1)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: R=list(ex.map(run,range(61,117)))
    for r in R[:14]+R[14::6]: print(r)
    json.dump({'a':61,'av':[r[1] for r in R],'ball':[r[3] for r in R]},open('ref/t/avatar.json','w'))
