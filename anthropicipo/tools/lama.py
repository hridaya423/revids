import torch,cv2,numpy as np,os,sys
import time
m=torch.jit.load('big-lama.pt',map_location='cuda').eval()
cap=cv2.VideoCapture('ref.mp4'); os.makedirs('plate',exist_ok=True); i=-1
todo=sorted(int(f[:4]) for f in os.listdir('mask')); mine=set(t for t in todo if not os.path.exists(f'plate/{t:04d}.png'))
while True:
    ok,F=cap.read(); i+=1
    if not ok: break
    if i not in mine: continue
    M=(cv2.imread(f'mask/{i:04d}.png',0)>127).astype(np.uint8); out=F.copy()
    k,l,st,c=cv2.connectedComponentsWithStats(cv2.dilate(M,np.ones((121,121),np.uint8)))
    for j in range(1,k):
        x,y,w,h,_=st[j]; x0,y0=max(0,x-40),max(0,y-60); x1,y1=min(1920,x+w+40),min(1080,y+h+60)
        w=(x1-x0)//8*8;h=(y1-y0)//8*8; x1=x0+w;y1=y0+h
        q=1 if w*h<700000 else 2
        P=out[y0:y1,x0:x1]; Q=(M*(l==j))[y0:y1,x0:x1]
        if q==2:
            ww,hh=w//16*8,h//16*8; P=cv2.resize(P,(ww,hh),interpolation=cv2.INTER_AREA); Q=(cv2.resize(Q.astype(np.float32),(ww,hh),interpolation=cv2.INTER_AREA)>.02).astype(np.uint8)
        a=torch.from_numpy(P[...,::-1].copy()).permute(2,0,1)[None].float().cuda()/255; b=torch.from_numpy(Q.astype(np.float32))[None,None].cuda()
        with torch.inference_mode(): r=m(a,b)[0].permute(1,2,0).clamp(0,1).cpu().numpy()[:,:,::-1]*255
        if q==2: r=cv2.resize(r.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
        f=cv2.GaussianBlur((M*(l==j))[y0:y1,x0:x1].astype(np.float32),(0,0),1.2)[...,None]; f=np.maximum(f,(M*(l==j))[y0:y1,x0:x1,None].astype(np.float32))
        out[y0:y1,x0:x1]=np.round(out[y0:y1,x0:x1]*(1-f)+r*f)
    if i%20==0: print(i,time.time(),flush=True)
    cv2.imwrite(f'plate/{i:04d}.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1])
print('done')
