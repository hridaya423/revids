import cv2,numpy as np,sys,json
g=lambda d,n:cv2.imread(f'{d}/{n:04d}.png').astype(float)
S={'changing':(118,143,325,395,400,1235,0,1),'everything':(145,167,325,395,440,845,0,1),'knows':(212,225,375,455,630,820,0,1),'won':(268,303,335,385,330,900,1,1),'believe':(411,440,335,385,500,770,1,1),'sell':(449,500,335,385,360,920,1,1)}
def prof(im,s):
    y0,y1,x0,x1,light=s[2:7];c=im[y0:y1,x0:x1];d=c[...,0]-c[...,2]
    ink=(255-c[...,1]) if not light else c[...,1]
    xs,t=[],[]
    for i in range(c.shape[1]):
        if light: m=c[:,i,0]>225
        else: m=c[:,i,2]<45
        if m.sum()>=3: xs.append(x0+i);t.append(np.percentile(d[m,i],75))
    return np.array(xs),np.array(t)
def fit(xs,t,w,pk):
    if len(xs)<8 or t.max()<14: return None
    cs=np.arange(xs[0]-w,xs[-1]+w,1.);e=np.abs(np.clip(1-np.abs(xs[None]-cs[:,None])/w,0,1)*pk-t[None]).mean(1);k=e.argmin();return cs[k],e[k]
out={}
for k,s in S.items():
    pr={d:{n:prof(g(d,n),s) for n in range(s[0],s[1]+1)} for d in sys.argv[1:]}
    for d in pr:
        best=min(((np.mean([f[1] for f in (fit(*p,w,pk) for p in pr[d].values()) if f] or [99]),w,pk) for w in range(40,150,8) for pk in ((235,250) if not s[6] else (90,111,130))))
        r={n:fit(*p,best[1],best[2]) for n,p in pr[d].items()};out[k,d]=best
        print(k,d,'err %.1f w %d pk %d'%best,' '.join(f'{n}:{v[0]:.0f}' for n,v in r.items() if v))
