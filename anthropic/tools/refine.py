import cv2,numpy as np,json
from multiprocessing import Pool
from dissolve_fit import L,D
cv2.setNumThreads(1)
def go(i):
    r=L[i]; im=cv2.cvtColor(cv2.imread(D+r['n']+'.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32); o={}
    for f in range(r['a'],r['b']+1):
        F=cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f'f/{f:04d}.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5); M=np.array(r['m'][str(f)],float).reshape(3,2).T; a=cv2.GaussianBlur(cv2.warpAffine(im,M,(1920,1080)),(0,0),1.5)
        m=np.full((1080,1920),255,np.uint8); m[495:585,400:1520]=0; m[:4]=m[-4:]=0;m[:,:4]=m[:,-4:]=0
        try: cc,X=cv2.findTransformECC(a,F,np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,60,1e-6),m,3)
        except cv2.error: cc,X=0,np.eye(2,3)
        e=max(np.hypot(*(X@[x,y,1]-[x,y])) for x in(0,1920) for y in(0,1080)); o[f]=(round(float(cc),4),round(float(e),2),X.round(6).tolist())
    return r['n'],o
if __name__=='__main__':
    R=dict(Pool(8).map(go,range(len(L)),chunksize=1)); json.dump(R,open('refine.json','w'))
    for n,o in R.items(): print(n,min(v[0] for v in o.values()),[v[1] for v in o.values()])
