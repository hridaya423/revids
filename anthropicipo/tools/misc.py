import cv2,numpy as np,json
from trace import trace
L=json.load(open('labels.json')); o=[]
for k,n,mid,sl,bb,op in L:
    a=cv2.imread(f'lab/{k:02d}.png',0).astype(np.float32)/255; pk=float(np.percentile(a[a>.5*a.max()],60)); b=cv2.resize(a,None,fx=1/1.0,fy=1/1.0); t=trace(b/pk,0,0,peak=1.,sm=1.2); o.append(dict(k=k,n=n,mid=mid,sl=sl,pk=round(pk,3),t=t,op=op))
json.dump(o,open('lab.json','w'),separators=(',',':')); print('labels KB',len(json.dumps(o))//1000, o[0]['op'])
meta={r['n']:r for r in json.load(open('stillmeta.json'))}['xray']; X=cv2.imread('./assets/still/xray.jpg').astype(np.float32); P=cv2.imread('f/1519.jpg').astype(np.float32); print(sorted(map(int,meta['m']))[-1])
for f in range(1509,1519):
    if str(f) not in meta['m']: M=None; 
    else: M=np.array(meta['m'][str(f)],float).reshape(3,2).T
    if M is None: break
    x=cv2.warpAffine(X,M,(1920,1080)); F=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); m=np.zeros((1080,1920),bool); m[60:400:3,60:1860:3]=m[650:1020:3,60:1860:3]=True
    A=np.c_[x[m].ravel(),P[m].ravel()]; c,*_=np.linalg.lstsq(A,F[m].ravel(),rcond=None); print(f,c.round(3),np.abs(A@c-F[m].ravel()).mean().round(2))
