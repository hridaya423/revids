import cv2,numpy as np,json
from st2 import *
from cur import out as CO
OUT='./assets/still/'
L=list(R.values()); done={}; meta=[]
def gen():
    with Pool(4) as p: yield from p.imap(merge,[r['n'] for r in L])
for r,(n,im,w) in zip(L,gen() if __name__=='__main__' else []):
    im=im.astype(np.float32); w=w.astype(np.float32); g=geo(r)
    acc=im*np.minimum(w,1e9)[...,None]; core=w>.01
    prev=[q for q in L if q['k']==r['k']-1]
    A2=np.zeros_like(im); W2=np.zeros(w.shape,np.float32)
    if prev:
        A=prev[0]; pim=done[A['n']]
        for d in sorted(CO(n))[1:]:
            f=start(r['k'])+d
            if f>=r['a']: continue
            F=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); a=CO(n)[d];b=1-a
            pa=cv2.warpAffine(pim,M_c2f(A,f)[:2],(W,H),borderMode=cv2.BORDER_REPLICATE)
            N=(F-a*pa)/b; mk=cv2.imread(f'mask/{f:04d}.png',0) if __import__('os').path.exists(f'mask/{f:04d}.png') else np.zeros((H,W),np.uint8)
            q=(mk==0).astype(np.float32)*b*b; q[:2]=q[-2:]=0;q[:,:2]=q[:,-2:]=0
            M=M_c2f(r,f)[:2]; fl=cv2.WARP_INVERSE_MAP
            x=cv2.warpAffine(N,M,g,flags=cv2.INTER_LINEAR|fl); y=cv2.warpAffine(q,M,g,flags=cv2.INTER_LINEAR|fl); A2+=x*y[...,None]; W2+=y
    ring=(~core)&(W2>.05); im[ring]=np.clip(A2[ring]/W2[ring][:,None],0,255)
    miss=(~core)&~ring
    yy,xx=np.where(core|ring); 
    k=6; s=cv2.resize(im,(g[0]//k,g[1]//k),interpolation=cv2.INTER_AREA); ms=cv2.resize(miss.astype(np.float32),(g[0]//k,g[1]//k),interpolation=cv2.INTER_AREA)>0
    # text strokes: full-res inpaint in the middle; borders: nearest mirrored fill
    lab=miss.copy(); ys,xs=np.where(core); by0,by1,bx0,bx1=ys.min(),ys.max(),xs.min(),xs.max(); inner=np.zeros_like(miss); inner[by0+30:by1-30,bx0+30:bx1-30]=True
    t=(miss&inner).astype(np.uint8); yy,xx=np.where(t)
    u=np.clip(im,0,255).astype(np.uint8)
    if len(yy):
        a0,a1,b0,b1=yy.min()-20,yy.max()+20,xx.min()-20,xx.max()+20
        u[a0:a1,b0:b1]=cv2.inpaint(u[a0:a1,b0:b1],cv2.dilate(t[a0:a1,b0:b1],np.ones((3,3))),4,cv2.INPAINT_TELEA)
    good=~(miss&~inner); er=cv2.erode(good.astype(np.uint8),np.ones((7,7)))
    d,li=cv2.distanceTransformWithLabels(1-er,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    if (er==0).any():
        py,px=np.where(er==1); lut=np.zeros(li.max()+1,np.int64); lut[li[py,px]]=np.arange(len(py)); by=py[lut[li]];bx=px[lut[li]]
        Y,X=np.mgrid[0:g[1],0:g[0]]; my=np.clip(2*by-Y,0,g[1]-1);mx=np.clip(2*bx-X,0,g[0]-1); f2=u[my,mx]; ok=er[my,mx]==1; f2=np.where(ok[...,None],f2,u[by,bx]); u=np.where(er[...,None]==1,u,f2).astype(np.uint8)
    done[n]=u.astype(np.float32); cv2.imwrite(OUT+n+'.jpg',u,[cv2.IMWRITE_JPEG_QUALITY,95])
    meta.append(dict(n=n,k=r['k'],a=r['a'],b=r['b'],m={f:[round(float(v),6) for v in M_c2f(r,f)[:2].T.ravel()] for f in range(start(r['k'])-2,start(r['k']+1)+4)},w=g[0],h=g[1])); print(n,ring.mean().round(3),miss.mean().round(3))
if meta: json.dump(meta,open('stillmeta.json','w'))
