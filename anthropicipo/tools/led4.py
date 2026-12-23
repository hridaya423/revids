import cv2,numpy as np,json,base64,sys
from scipy.sparse import csr_matrix
from scipy.optimize import minimize
from multiprocessing import Pool
from led3 import src
cv2.setNumThreads(1); NI,NJ=54,36; j,i=np.mgrid[-NJ:NJ+1,-NI:NI+1]; J=j.ravel();I=(i+.5*(j%2)).ravel(); R=17; dy,dx=np.mgrid[-R:R+1,-R:R+1]; dx=dx.ravel();dy=dy.ravel()
RAT=(1.0123,1.,.9895)
def geom(f,ch,p):
    a=(19.7267+.0333*(f-206))*RAT[ch]*(1+p[0]); x=a*I; y=a*.8655*J; r2=(x*x+y*y)/960**2; g=1+p[1]*r2+p[2]*r2*r2; s=1+max(p[5],0)*r2*r2
    return 960+p[6]+x*g,540+p[7]+y*g,p[3]*s,p[4]*s
def K(f,ch,p):
    x,y,sx,sy=geom(f,ch,p); q=(x>-25)&(x<1945)&(y>-25)&(y<1105); id=np.where(q)[0]; x,y,sx,sy=x[q,None],y[q,None],sx[q,None],sy[q,None]; X=np.floor(x)+dx;Y=np.floor(y)+dy
    v=np.exp(-.5*(np.abs((X+.5-x)/sx)**2+np.abs((Y+.5-y)/sy)**2)).astype(np.float32); ok=(X>=0)&(X<1920)&(Y>=0)&(Y<1080)&(v>.006); return csr_matrix((v[ok],((Y[ok]*1920+X[ok]).astype(np.int32),np.repeat(id[:,None],X.shape[1],1)[ok])),shape=(1920*1080,I.size))
def solve(F,k,b,it):
    y=np.maximum(F.ravel()-b,0); num=k.T@y; a=num/np.maximum(k.T@np.ones(k.shape[0],np.float32),1e-3)
    for _ in range(it): a=a*num/np.maximum(k.T@(k@a),1e-3)
    return a,(k@a).reshape(1080,1920)+b
OF=((-.15,.12),(-.7,.1),(-1.65,.3))
def fit(ch):
    Fs=[(f,src(f)[...,ch]) for f in(213,220)]; 
    def e(p):
        if min(p[3:5])<1.5 or max(p[3:5])>10: return 99
        t=0
        for f,F in Fs: b=float(np.percentile(F,10))-1; a,m=solve(F,K(f,ch,p),b,4); t+=float(np.abs(m-F).mean())
        return t
    p0=np.array([0,0,0,6.6,4,.3,*OF[ch]]); st=[e(p0)]
    best=min((e(p0+np.array([-k1*.6,k1,0,0,0,0,0,0])),k1) for k1 in(-.03,-.02,-.01,0,.01,.02)); p0[1]=best[1];p0[0]=-.6*best[1]
    S=np.array([p0]*9); S[1:]+=np.diag([.004,.008,.008,.8,.5,.4,.8,.8]); o=minimize(e,p0,method='Nelder-Mead',options=dict(initial_simplex=S,maxfev=90)); return ch,o.x.tolist(),round(st[0],2),round(o.fun,2)
if __name__=='__main__':
    r=sorted(Pool(3).map(fit,range(3))); json.dump([x[1] for x in r],open('ledp.json','w'))
    for x in r: print(x[0],np.round(x[1],4).tolist(),x[2:])
