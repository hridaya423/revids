"""compare.py render.mp4 source.mp4 : per-frame mean difference (0-255) and frame-offset test, both decoded as bt709."""
import sys, numpy as np
from compare_io import rd
a,b=rd(sys.argv[1]),rd(sys.argv[2]); D=[]; late=[]; pa=None; pb=None; n=0
while True:
    x,y=a.get(),b.get()
    if x is None or y is None: print("frames",n,"render ended",x is None,"source ended",y is None); break
    d=np.abs(x-y).mean(); D.append(d)
    if pb is not None and np.abs(y-pb).mean()>.5 and np.abs(x-pb).mean()<d: late.append(n)
    pa,pb=x,y; n+=1
D=np.array(D); o=np.argsort(-D)[:15]; print(f"mean {D.mean():.3f} median {np.median(D):.3f} worst",[(int(i),round(float(D[i]),2)) for i in o]); print("frames closer to the previous source frame:",late)
np.savetxt(sys.argv[3],D) if len(sys.argv)>3 else None
