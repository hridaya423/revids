import cv2,numpy as np,json,sys
sys.path.insert(0,'tools');import lutfit as L
from PIL import Image
D='';out={}
for n in range(74,84):
    I=L.rd(n)
    m=np.zeros((720,1280),np.uint8);m[84:636,176:1104]=255
    k=1.0;s=cv2.resize(I,(320,180),interpolation=cv2.INTER_AREA);ms=cv2.resize(m,(320,180),interpolation=cv2.INTER_NEAREST)
    s=cv2.inpaint(s.astype(np.uint8),ms,3,cv2.INPAINT_TELEA)
    Image.fromarray(s[...,::-1]).save(D+f'assets/mosaic/sky-{n}.webp',quality=90)
    J=json.load(open(f'lut{n}.json')) if n<=80 else dict(p={81:2.4,82:2,83:1.6}[n],ph=[0,0]);p=J['p'];ph=J['ph'];sub={74:3,75:3,76:3,77:2}.get(n,1);q=p/sub
    i0=int((184-ph[0])//p);j0=int((90-ph[1])//p);nx=int(np.ceil(914/p))*sub;ny=int(np.ceil(542/p))*sub;ox=ph[0]+i0*p;oy=ph[1]+j0*p
    X,Y=np.meshgrid((np.arange(nx)+.5)*q+ox-.5,(np.arange(ny)+.5)*q+oy-.5)
    t=cv2.remap(cv2.GaussianBlur(I,(0,0),q*.2),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)
    Image.fromarray(np.clip(t+.5,0,255).astype(np.uint8)[...,::-1]).save(D+f'assets/mosaic/card-{n}.webp',quality=94)
    out[n]=[round(ox,2),round(oy,2),round(nx*q,2),round(ny*q,2)]
json.dump(out,open('mosaic.json','w'));print(out)
