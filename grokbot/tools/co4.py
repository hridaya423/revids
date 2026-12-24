"""collage: grey card right edge while it lies over the portrait"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import C
from co1 import at
E={int(k):v for k,v in json.load(open('ref/z/co_ER.json')).items()}
k={f:E[f] for f in list(range(1930,1938))+list(range(1953,1964))}
ks=sorted(k);
from scipy.interpolate import CubicSpline,PchipInterpolator
P=CubicSpline(ks,[k[f] for f in ks])
for f in range(1938,1953):
    p=float(P(f));I=C(f)[4:345].astype(int);a,b=int(p-70),min(1916,int(p+70));best=(0,0)
    d=np.abs(I[:,a+1:b+1]-I[:,a:b]).max(2)+0  # one-pixel steps
    s=(np.median(d,0)); d2=np.abs(I[:,a+2:b+2]-I[:,a:b]).max(2);s2=np.percentile(d2,30,axis=0);j=int(s2.argmax())
    L=np.median(I[:,a+j-1],0);M=I[:,a+j+1].astype(float);lf=I[:,a+j-1].astype(float);rt=I[:,a+j+3].astype(float);w=np.abs(lf-rt).max(1)>25
    fr=np.median(np.clip(((M-rt)*(lf-rt)).sum(1)[w]/((lf-rt)**2).sum(1)[w],0,1));E[f]=round(a+j+1+float(fr),2);print(f,round(p,1),E[f],s2.max().round(1),np.sort(s2)[-4].round(1))
json.dump(E,open('ref/z/co_ER.json','w'))
