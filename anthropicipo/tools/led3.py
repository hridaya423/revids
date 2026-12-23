import cv2,numpy as np,json,base64
from scipy.sparse import csr_matrix
from multiprocessing import Pool
cv2.setNumThreads(1); NI,NJ=52,34
RAT=(1.0123,1.,.9895); OFS=((-.15,.12),(-.7,.1),(-1.65,.3)) # b g r
PM=None
def src(f):
    import os
    q=f'plate/{f:04d}.png'
    if not os.path.exists(q): return cv2.imread(f'f/{f:04d}.jpg').astype(np.float32)
    def Mx(kr,kb):
        kg=1-kr-kb; return np.array([[kr,kg,kb],[-kr/(2*(1-kb)),-kg/(2*(1-kb)),.5],[.5,-kg/(2*(1-kr)),-kb/(2*(1-kr))]])
    M=np.linalg.inv(Mx(.2126,.0722))@Mx(.299,.114); return np.clip((cv2.imread(q).astype(np.float64)[...,::-1]@M.T)[...,::-1],0,255).astype(np.float32)
import os
PIT=json.load(open('pitch.json')) if os.path.exists('pitch.json') else {}
def cells(f,ch,g=None):
    a=(g or PIT.get(str(f)) or 19.7267+.0333*(f-206))*RAT[ch]; b=a*.8655; j,i=np.mgrid[-NJ:NJ+1,-NI:NI+1]; return 960+OFS[ch][0]+a*(i+.5*(j%2)),540+OFS[ch][1]+b*j
def K(f,ch,sx,sy,R=11,g=None):
    x,y=cells(f,ch,g); n=x.size; x,y=x.ravel(),y.ravel(); dy,dx=np.mgrid[-R:R+1,-R:R+1]; X=np.floor(x)[:,None]+dx.ravel(); Y=np.floor(y)[:,None]+dy.ravel()
    v=np.exp(-.5*(((X+.5-x[:,None])/sx)**2+((Y+.5-y[:,None])/sy)**2)); ok=(X>=0)&(X<1920)&(Y>=0)&(Y<1080)&(v>.004); c=np.repeat(np.arange(n)[:,None],X.shape[1],1)
    return csr_matrix((v[ok],((Y[ok]*1920+X[ok]).astype(int),c[ok])),shape=(1920*1080,n))
def solve(F,k,base,it=25):
    y=np.maximum(F.ravel()-base,0); num=k.T@y; a=np.ones(k.shape[1])*num.mean()/((k.T@(k@np.ones(k.shape[1]))).mean()+1e-6)
    for _ in range(it): a*=num/np.maximum(k.T@(k@a),1e-3)
    return a,(k@a).reshape(1080,1920)+base
def shape(ch):
    F=cv2.imread('f/0212.jpg').astype(np.float32)[...,ch]; base=float(np.percentile(F,20)); r=[]
    for sx in(4.2,5.4,6.6,8):
        for sy in(2.4,3.2,4,5): a,m=solve(F,K(212,ch,sx,sy),base,8); r.append((round(float(np.abs(m-F).mean()),3),sx,sy))
    return ch,base,sorted(r)[:3]
def run(z):
    f,sh=z; F=src(f); o={'b':[],'a':[],'e':[]}; res=np.zeros_like(F)
    for ch in range(3):
        base=max(0,float(np.percentile(F[...,ch],10))-1); a,m=solve(F[...,ch],K(f,ch,*sh[ch]),base); o['b'].append(round(base,2)); a[a<.8]=0; o['a'].append(base64.b64encode(np.clip(a/2,0,255).round().astype(np.uint8).tobytes()).decode()); res[...,ch]=F[...,ch]-m
    o['e']=round(float(np.abs(res).mean()),2); return f,o
if __name__=='__main__':
    p=Pool(6); s=p.map(shape,range(3)); print(s); sh=[q[2][0][1:] for q in s]; r=dict(p.map(run,[(f,sh) for f in range(202,224)],chunksize=1)); print({f:v['e'] for f,v in r.items()})
    json.dump(dict(sh=sh,rat=RAT,ofs=OFS,ni=NI,nj=NJ,f=r),open('led.json','w'),separators=(',',':'))
