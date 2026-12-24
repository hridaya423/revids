# sheet.py out.jpg cols width frames... (a-b:step | n) [--crop x,y,w,h]
import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:];crop=None;src='ref/f/%04d.jpg'
if '--src' in a:i=a.index('--src');src=a[i+1];del a[i:i+2]
if '--crop' in a:i=a.index('--crop');crop=[int(v) for v in a[i+1].split(',')];del a[i:i+2]
out,cols,w=a[0],int(a[1]),int(a[2]);fr=[]
for t in a[3:]:
    if '-' in t:
        r,_,s=t.partition(':');p,q=map(int,r.split('-'));fr+=list(range(p,q+1,int(s or 1)))
    else: fr.append(int(t))
def f(n):
    im=cv2.imread(src%n)
    if crop: x,y,cw,h=crop;im=im[y:y+h,x:x+cw]
    im=cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA if w<im.shape[1] else cv2.INTER_CUBIC)
    cv2.putText(im,str(n),(4,16),0,.5,(0,0,255),1,cv2.LINE_AA);return cv2.copyMakeBorder(im,0,3,0,3,cv2.BORDER_CONSTANT,value=(0,0,255))
with ThreadPoolExecutor(8) as ex: t=list(ex.map(f,fr))
while len(t)%cols:t.append(np.zeros_like(t[0]))
cv2.imwrite(out,np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)]),[1,90])
