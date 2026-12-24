"""patches.py render.mp4 source.mp4 : worst local mismatch per frame (mean difference over a 24 px patch)."""
import sys, cv2, numpy as np
from compare_io import rd
a,b=rd(sys.argv[1]),rd(sys.argv[2]); n=0; R=[]
while (x:=a.get()) is not None and (y:=b.get()) is not None:
    d=cv2.blur(np.abs(x-y).max(-1).astype(np.float32),(12,12)); i=d.argmax(); R.append((float(d.max()),n,int(i%d.shape[1])*2,int(i//d.shape[1])*2)); n+=1
hot=[r for r in R if r[0]>28]; print(len(hot),"frames with a patch over 28/255"); runs=[]
for r in hot:
    if runs and r[1]-runs[-1][-1][1]<=1: runs[-1].append(r)
    else: runs.append([r])
for q in runs: w=max(q); print(f"{q[0][1]}-{q[-1][1]} worst {w[0]:.0f} at frame {w[1]} x{w[2]} y{w[3]}")
