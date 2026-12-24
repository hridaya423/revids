import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from track import C,Y
N={0:(476,76),1:(752,76),2:(1026,80),3:(1274,76),4:(1550,76)};rows=[]
for i in N:
    d=json.load(open(f'ref/t/p{i}.json'));x0,w=N[i];prev=None;L=[]
    for f in range(max(d['a'],1955),2029):
        _,x,y=d['v'][f-d['a']];X=x0+x
        if X+w>1916: continue
        im=cv2.warpAffine(C(f),np.float32([[1,0,-X],[0,1,-(898+y)]]),(w,64),flags=1+16*0).clip(0,255).astype(np.uint8)
        if prev is None or cv2.absdiff(im,prev)[8:56].mean()>4.5: L.append(f);o=cv2.copyMakeBorder(im,16,2,2,2,0);cv2.putText(o,str(f),(2,12),0,.42,(255,255,255),1);rows.append((i,o))
        prev=im
    print(i,L)
W=max(sum(1 for r in rows if r[0]==i) for i in N)
R=[]
for i in N:
    r=[cv2.resize(o,(84,82)) for k,o in rows if k==i];r=r[:44]
    while len(r)%22: r.append(np.zeros((82,84,3),np.uint8))
    for j in range(0,len(r),22): R.append(np.hstack(r[j:j+22]))
cv2.imwrite('ref/z/a.png',np.vstack(R))
