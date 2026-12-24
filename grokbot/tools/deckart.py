import sys,json;sys.path.insert(0,'tools')
from track import C,Y
import numpy as np,cv2
W=lambda n,i:cv2.imwrite(f'assets/{n}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,97])
# slide 4: exploded cup, white elsewhere (1632 frame, x340 y425)
f=C(1632).copy();x,y,X2,Y2=340,425,1232,1012;im=f[y:Y2,x:X2].copy();m=np.zeros(im.shape[:2],bool);m[:885-y]=1;m[885-y:,960-x:1012-x]=1;im[~m]=254;W('deck4',im)
W('deck5',C(1642)[204:896,1096:1618])
a=json.load(open('ref/t/_decka.json'));a={int(k):v for k,v in a.items()};a[1690]=0
B={n:json.load(open(f'ref/b/{n}.json')) for n in('ar6','cu6')}
import re
def mask(fr):
    M=np.zeros((1080,1920),np.uint8)
    for b in B.values():
        i=fr-b['a'];
        if i>=len(b['v']): i=len(b['v'])-1
        while b['v'][i]==1:i-=1
        if not b['v'][i]: continue
        for sub in re.findall(r'M(-?\d+) (-?\d+)l([^z]*)z',b['v'][i][0]):
            d=np.array(re.findall(r'-?\d+',sub[2]),int).reshape(-1,2);p=np.cumsum(np.vstack([[int(sub[0]),int(sub[1])],d]),0)/10;cv2.fillPoly(M,[np.round(p).astype(np.int32)],255)
    return cv2.dilate(M,np.ones((33,33)))>0
H=int(1080-a[1733])-1014;acc=np.zeros((H,1428,3));n=np.zeros((H,1428,1))
for fr in [1690]+list(range(1716,1734)):
    dy=-a[fr];M=cv2.warpAffine(C(fr),np.float32([[1,0,-260],[0,1,dy-1014]]),(1428,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    k=(~mask(fr)).astype(np.float32);k[-3:]=0;k=cv2.warpAffine(k,np.float32([[1,0,-260],[0,1,dy-1014]]),(1428,H),borderValue=0)>.99
    k=k[...,None];acc+=np.where(k,M,0);n+=k
print('uncovered',int((n==0).sum()),np.argwhere(n[...,0]==0)[[0,-1]] if (n==0).any() else '')
o=np.clip(np.where(n>0,acc/np.maximum(n,1),254),0,255).astype(np.uint8);hole=(n[...,0]==0).astype(np.uint8)
if hole.any(): o=cv2.inpaint(o,hole*255,5,cv2.INPAINT_TELEA)
W('deck7',o);print(o.shape)
# chart curve from 1652
D=C(1652);k=(D[...,2]-D[...,0]);pts=[]
for xx in list(range(333,1556,6)):
    if min(abs(xx-c) for c in(599,920.4,1241.4))<8: continue
    q=k[560:890,xx].astype(float);i=int(q.argmax());w=q[max(0,i-3):i+4]-min(q[max(0,i-4)],q[min(i+4,329)]);w=np.clip(w,0,None);pts.append((xx+.5,round(560+.5+max(0,i-3)+float((w*np.arange(len(w))).sum()/w.sum()),2)))
print(len(pts),pts[:3],pts[-3:])
json.dump(pts,open('ref/z/curve.json','w'))
print('grad',[ (yy,D[yy,1540][::-1].tolist()) for yy in range(610,930,40)],D[700:704,1200][:,::-1].tolist())
v=Y(1652)[900:925,900];print(v.round());
G=C(1627)
print('gantt cols',[(i,G[160,i][::-1].tolist()) for i in range(560,1580) if abs(Y(1627)[160,i]-Y(1627)[160,i-1])>4][:60])
