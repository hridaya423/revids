"""hand cursor: one outline + its path"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2,functools,track
from scipy import ndimage as nd
from skimage import measure
from bots import dp,enc
C=track.C
@functools.lru_cache(300)
def A(f,s=0):
    if s: return cv2.GaussianBlur(A(f),(0,0),s)
    a=255*np.clip((160-C(f).max(2))/160*1.0,0,1);a[:850]=0;return a.astype(np.float32)
track.Y=A
R=2005
t=track.track('hnd',R,(912,908,112,134),1979,2032,scale=False,maxerr=12);json.dump(t,open('ref/t/hnd.json','w'));print([(t['a']+i,*v[1:]) for i,v in enumerate(t['v'])])
F=[f for f in range(1998,2009)];S=0
for f in F:
    _,x,y=t['v'][f-t['a']];S=S+cv2.warpAffine((254-C(f).max(2))/254,np.float32([[1,0,x],[0,1,y]]),(1920,1080),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
a=np.median([0]) if 0 else S/len(F);l,n=nd.label(a>.55);k=l[int(1035):1043,960:990];i=np.bincount(k[k>0]).argmax();m=nd.binary_dilation(l==i,iterations=2);a=np.where(m,a,0)
a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.4);o=[]
for c in measure.find_contours(a,.5):
    if len(c)>12: o.append(dp(c[:-1,::-1]+.5,.08))
o.sort(key=lambda p:-cv2.contourArea(p.astype(np.float32)));print([len(p) for p in o],o[0].min(0),o[0].max(0));json.dump([enc(o[:1]),enc(o)],open('ref/z/hand.json','w'))
