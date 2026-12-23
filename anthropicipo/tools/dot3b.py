from eng import *
from scipy.optimize import least_squares
T={int(k):v for k,v in json.load(open('bd.json')).items()}
G={'top':dict(ref=354,c=(960,540),x0=112,cell=180.55,dx=63.6,y0=188.3,dy=61.4,rng=(345,384)),'bot':dict(ref=350,c=(1051,776),x0=74.5,cell=238.95,dx=84.2,y0=860.7,dy=81.8,rng=(345,394))}
S={}
for nm,g in G.items():
    near=(lambda y:y<480) if nm=='top' else (lambda y:y>650)
    grid=np.array([[g['x0']+i*g['cell']+a*g['dx'],g['y0']+b*g['dy']] for i in range(-3,14) for a in(0,1) for b in(0,1,2)]); C=np.array(g['c'])
    s={g['ref']:1.0}
    def cost(k,Q): D=np.hypot(*((C+(grid-C)*k)[:,None]-Q[None]).transpose(2,0,1)); return D
    for d in(1,-1):
        n=g['ref']; v=0.
        while g['rng'][0]<=n+d<g['rng'][1]:
            Q=np.array([q[:2] for q in T.get(n+d,[]) if not q[4] and near(q[1])]); p=s[n]; n+=d
            if len(Q)<2: s[n]=p; continue
            ks=p+d*np.linspace(-.004,.075,160); e=[np.minimum(cost(k,Q).min(0),12).mean() for k in ks]; k=ks[int(np.argmin(e))]
            r=[(np.minimum(cost(z,Q).min(0),12).mean(),z) for z in np.linspace(k-.001,k+.001,21)]; s[n]=round(float(min(r)[1]),4)
    votes=np.zeros(len(grid)); seen=np.zeros(len(grid))
    for n in range(346,364 if nm=='top' else 372):
        Q=np.array([q[:2] for q in T[n] if near(q[1])]); P=C+(grid-C)*s[n]; vis=(P[:,0]>12)&(P[:,0]<1908)&(P[:,1]<1070); D=cost(s[n],Q).min(1); seen+=vis; votes+=vis&(D<14)
    f=votes/np.maximum(seen,1); cells=[]
    for i in range(17): b=f[i*6:i*6+6]; cells.append(('.' if seen[i*6:i*6+6].max()<1 else chr(0x2800+sum(1<<j for j in range(6) if b[j]>.4))))
    g['cells']=''.join(cells); g['on']=[tuple(q) for q,v in zip(grid,f) if v>.4]; S[nm]=s; print(nm,g['cells'],[round(x,1) for x in f if .1<x<.9]); print(s)
b=S['bot']
for n in (377,379,381,383,385,387,389,391): m=(b[n]+b.get(n-1,b[n]))/2; b[n]=b[n-1]=m
b[392]=b[393]=1.87
S['top']={n:1/(1-1.3*(1-1.0297/b[n])) for n in range(345,386)}
A={'top':{},'bot':{}}
for n,P in frames('plate.mp4',345,50):
    O=cv2.imread(f'f/{n:04d}.jpg').astype(np.float32); P=P.astype(np.float32)
    for nm,g in G.items():
        if n not in S[nm]: continue
        s=S[nm][n]; g['on']=[tuple(q) for q in g['on']]; C=np.array(g['c']); R=int(18*s*(1 if nm=='top' else 1.4))+8; ac=[];pt=[]
        for q in g['on']:
            x,y=C+(np.array(q)-C)*s; X,Y=int(round(x)),int(round(y))
            if not(R<X<1920-R and R<Y<1080-R): continue
            o,p=O[Y-R:Y+R+1,X-R:X+R+1],P[Y-R:Y+R+1,X-R:X+R+1]; yy,xx=np.mgrid[-R:R+1,-R:R+1]; pt.append((np.hypot(xx-(x-X),yy-(y-Y)),o,p))
        if not pt: continue
        r=np.concatenate([a[0].ravel() for a in pt]); o=np.concatenate([a[1].reshape(-1,3) for a in pt]); p=np.concatenate([a[2].reshape(-1,3) for a in pt]); res={}
        from math import sqrt
        import scipy.special as sp
        for md in('alpha','add'):
            def pred(z): m=z[2]*.5*(1-sp.erf((r-z[0])/(sqrt(2)*z[1])))[:,None]; return p*(1-m)+255*m if md=='alpha' else np.minimum(255,p+255*m)
            z=least_squares(lambda z:(pred(z)-o)[::7].ravel(),[9*s if nm=='top' else 13*s,2,.4],bounds=([2,.4,.0],[60,30,1])); res[md]=(round(float(np.abs(pred(z.x)-o).mean()),2),*[round(float(v),2) for v in z.x])
        A[nm][n]=res; print(nm,n,len(pt),s,res['alpha'])
json.dump(dict(S=S,A=A,G={k:{a:b for a,b in g.items() if a!='on'} for k,g in G.items()}),open('braille.json','w'))
