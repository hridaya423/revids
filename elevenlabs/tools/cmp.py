"""cmp.py <outdir> [--sheet f.jpg] [--crop x,y,w,h] [--width 640] [--max 12]
Prints per-frame mean abs difference (0-255) vs the reference and writes a sheet: ref | mine | diff x4."""
import cv2,sys,os,numpy as np,argparse
from concurrent.futures import ThreadPoolExecutor
a=argparse.ArgumentParser();a.add_argument('d');a.add_argument('--sheet');a.add_argument('--crop');a.add_argument('--width',type=int,default=640);a.add_argument('--max',type=int,default=12);a=a.parse_args()
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ref','f');fs=sorted(f for f in os.listdir(a.d) if f.endswith('.png'))
def L(f):
    n=int(f[:4]);r=cv2.imread(f'{R}/{n:04d}.jpg');m=cv2.imread(f'{a.d}/{f}')
    if a.crop:x,y,w,h=map(int,a.crop.split(','));r=r[y:y+h,x:x+w];m=m[y:y+h,x:x+w]
    d=cv2.absdiff(r,m);return n,float(d.mean()),r,m,d
with ThreadPoolExecutor(8) as ex:s=[(n,e) for n,e,*_ in ex.map(L,fs)]
print(' '.join(f'{n}:{e:.2f}' for n,e in s));v=[e for _,e in s];print(f'n={len(v)} mean={np.mean(v):.2f} median={np.median(v):.2f} worst={max(s,key=lambda t:t[1])}')
if a.sheet:
    pick=fs if len(fs)<=a.max else [fs[round(i*(len(fs)-1)/(a.max-1))] for i in range(a.max)];rows=[]
    for f in pick:
        n,e,r,m,d=L(f);h=round(r.shape[0]*a.width/r.shape[1]);z=lambda i:cv2.resize(i,(a.width,h),interpolation=cv2.INTER_AREA if a.width<r.shape[1] else cv2.INTER_CUBIC)
        row=np.hstack([z(r),np.full((h,3,3),(0,0,255),np.uint8),z(m),np.full((h,3,3),(0,0,255),np.uint8),z(np.clip(d.astype(int)*4,0,255).astype(np.uint8))]);cv2.putText(row,f'{n} {e:.2f}',(6,18),0,.55,(0,0,255),2);rows+=[row,np.full((3,row.shape[1],3),(0,0,255),np.uint8)]
    cv2.imwrite(a.sheet,np.vstack(rows),[1,92])
