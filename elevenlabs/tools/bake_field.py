"""Bake a soft colour field (animated gradient) from reference frames into a small atlas for K.field().
bake_field.py <assets/sNN/name> --frames 540-637:6 --rect x,y,w,h --size 96x54 [--mask x,y,w,h ...] [--blur s] [--rects rects.json]
--mask: source-pixel boxes covered by UI, inpainted smoothly. --rects: {"frame":[x,y,w,h]} when the panel moves or scales.
Writes name.webp and prints the manifest line to paste: K.field({...})."""
import cv2,sys,json,numpy as np,argparse,os
from concurrent.futures import ThreadPoolExecutor
a=argparse.ArgumentParser();a.add_argument('name');a.add_argument('--frames',nargs='+');a.add_argument('--rect',default='0,0,1920,1080');a.add_argument('--size',default='96x54');a.add_argument('--mask',action='append',default=[]);a.add_argument('--blur',type=float,default=0);a.add_argument('--rects');a=a.parse_args()
W,H=map(int,a.size.split('x'));fr=[]
for t in a.frames:
    r,_,s=t.partition(':')
    if '-' in r:p,q=map(int,r.split('-'));l=list(range(p,q+1,int(s or 1)));l+=[q] if l[-1]!=q else [];fr+=l
    else:fr.append(int(r))
RJ=json.load(open(a.rects)) if a.rects else {};M=[list(map(int,m.split(','))) for m in a.mask]
def one(n):
    im=cv2.imread(f'ref/f/{n:04d}.jpg').astype(np.float32);x,y,w,h=RJ.get(str(n),list(map(float,a.rect.split(','))))
    k=np.ones(im.shape[:2],np.float32)
    for mx,my,mw,mh in M:k[my:my+mh,mx:mx+mw]=0
    # texel centres i map to positions x + (i-0.5)/(W-2+1)... K.field draws the inner (W-1)x(H-1) texel span onto the rect
    sx=w/(W-1);sy=h/(H-1);A=np.float32([[sx,0,x+sx*0.0],[0,sy,y+sy*0.0]])
    sig=max(.5*sx,a.blur);sg2=max(.5*sy,a.blur);num=cv2.GaussianBlur(im*k[...,None],(0,0),sig,sigmaY=sg2,borderType=cv2.BORDER_REPLICATE);den=cv2.GaussianBlur(k,(0,0),sig,sigmaY=sg2,borderType=cv2.BORDER_REPLICATE)
    good=(den>.35);f=num/np.maximum(den,1e-3)[...,None]
    s=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);g=cv2.warpAffine(good.astype(np.uint8),A,(W,H),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    if (g==0).any():
        # harmonic fill
        z=s.copy();miss=g==0;z[miss]=s[~miss].mean(0)
        for _ in range(1500):
            b=cv2.blur(z,(3,3),borderType=cv2.BORDER_REPLICATE);z[miss]=b[miss]
        s=z
    return np.clip(s+.5,0,255).astype(np.uint8)
with ThreadPoolExecutor(6) as ex:c=list(ex.map(one,fr))
cols=min(len(c),max(1,4096//W));rows=-(-len(c)//cols);at=np.zeros((rows*H,cols*W,3),np.uint8)
for i,t in enumerate(c):at[i//cols*H:i//cols*H+H,i%cols*W:i%cols*W+W]=t
os.makedirs(os.path.dirname(a.name),exist_ok=True);cv2.imwrite(a.name+'.webp',at,[cv2.IMWRITE_WEBP_QUALITY,98])
print('K.field('+json.dumps(dict(src=a.name+'.webp',w=W,h=H,cols=cols,keys=fr))+')',os.path.getsize(a.name+'.webp')//1024,'KB')
