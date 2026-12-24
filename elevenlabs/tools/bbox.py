"""Sub-pixel ink box per frame. bbox.py x,y,w,h <dark|light|#rrggbb> <frames a-b[:step] ...> [--tol 60]
dark/light = differs from the crop's border colour in that direction; #hex = close to that colour. Prints frame: left top right bottom (px edges, interpolated) and peak colour."""
import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:];tol=60.
if '--tol' in a:i=a.index('--tol');tol=float(a[i+1]);del a[i:i+2]
x,y,w,h=map(int,a[0].split(','));m=a[1];fr=[]
for t in a[2:]:
    r,_,s=t.partition(':');p=r.split('-');fr+=range(int(p[0]),int(p[-1])+1,int(s or 1))
def edge(v):
    k=np.nonzero(v>=.5)[0]
    if not len(k):return None
    lo,hi=k[0],k[-1];l=lo-(v[lo-1] if lo>0 else 0);r=hi+1+(v[hi+1] if hi+1<len(v) else 0);return l,r
def f(n):
    im=cv2.imread(f'ref/f/{n:04d}.jpg').astype(np.float32)[y:y+h,x:x+w];g=im.mean(2)
    if m[0]=='#':
        c=np.array([int(m[i:i+2],16) for i in(5,3,1)],np.float32);cov=np.clip(1-np.abs(im-c).max(2)/tol,0,1)
    else:
        bg=np.median(np.r_[g[0],g[-1],g[:,0],g[:,-1]]);d=(bg-g) if m=='dark' else (g-bg);pk=np.percentile(d,99.8);cov=np.clip(d/max(pk,12),0,1)
    X,Y=edge(cov.max(0)),edge(cov.max(1))
    if not X or not Y:return f'{n}: -'
    q=im[cov>=.98];c=q.mean(0)[::-1] if len(q) else [0,0,0];return f'{n}: {x+X[0]:.2f} {y+Y[0]:.2f} {x+X[1]:.2f} {y+Y[1]:.2f}  rgb({c[0]:.0f},{c[1]:.0f},{c[2]:.0f})'
with ThreadPoolExecutor(6) as ex:print('\n'.join(ex.map(f,fr)))
