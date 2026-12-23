import cv2,numpy as np,json
from multiprocessing import Pool
cv2.setNumThreads(1)
L=json.load(open('stillmeta.json')); D='./assets/still/'
def w(r,f):
    im=cv2.GaussianBlur(cv2.imread(D+r['n']+'.jpg').astype(np.float32),(0,0),1.6); return cv2.warpAffine(im,np.array(r['m'][str(f)],float).reshape(3,2).T,(1920,1080))
def go(p):
    A,B=p; o={}
    for f in range(A['b']-1,B['a']+2):
        if str(f) not in A['m'] or str(f) not in B['m']: continue
        F=cv2.GaussianBlur(cv2.imread(f'f/{f:04d}.jpg').astype(np.float32),(0,0),1); a,b=w(A,f),w(B,f); m=np.zeros((1080,1920),bool); m[90:470:8,150:1770:8]=m[600:990:8,150:1770:8]=True
        X=np.c_[a[m].ravel(),b[m].ravel()]; c,*_=np.linalg.lstsq(X,F[m].ravel(),rcond=None); o[f]=[round(float(np.clip(v,0,1.05)),3) for v in c]+[round(float(np.abs(X@c-F[m].ravel()).mean()),1)]
    return A['n'],B['n'],o
if __name__=='__main__':
    r=Pool(6).map(go,[(a,b) for a,b in zip(L,L[1:]) if b['k']==a['k']+1]); W={}
    for a,b,o in r: print(a,b,o); W.update({f:v[:2] for f,v in o.items()})
    json.dump(W,open('mixw.json','w'))
    Q=json.load(open('labels.json')); print({k:v for k,v in Q[5][5].items()})
