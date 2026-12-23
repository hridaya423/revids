import cv2,numpy as np,json
from multiprocessing import Pool
cv2.setNumThreads(1)
def rd(i): return cv2.imread(f'f/{i:04d}.jpg').astype(np.float32)
def acc(a):
    L,top=a; s=0;c=0
    for i in L:
        F=rd(i); d=(top-cv2.GaussianBlur(F,(0,0),1.2)).max(2); m=(cv2.dilate((d>22).astype(np.uint8),np.ones((9,9)))==0)[...,None]; s=s+F*m; c=c+m
    return s,c
def mean(L,top):
    r=Pool(6).map(acc,[(L[k::6],top) for k in range(6)]); s=sum(x[0] for x in r);c=sum(x[1] for x in r); return s/np.maximum(c,1),c
if __name__=='__main__':
    def top(L): return np.max([cv2.GaussianBlur(rd(i),(0,0),2.5) for i in L],0)-4
    A,ca=mean(list(range(1520,1676,3))+list(range(1680,1800,3)),top([1525,1560,1640,1680,1790])); B,cb=mean(list(range(74,97)),top([1680,80])*1)
    print('uncovered',(ca==0).mean(),(cb==0).mean())
    for n,X,c in(('A',A,ca),('B',B,cb)):
        m=(c[...,0]==0).astype(np.uint8); u=np.clip(X,0,255).round().astype(np.uint8); 
        if m.any(): u=cv2.inpaint(u,m,5,cv2.INPAINT_TELEA)
        cv2.imwrite(f'paper{n}.png',u)
    a=cv2.resize(cv2.GaussianBlur(cv2.imread('paperA.png').astype(np.float32),(0,0),3),(480,270),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(cv2.imread('paperB.png').astype(np.float32),(0,0),3),(480,270),interpolation=cv2.INTER_AREA)
    m=np.ones((270,480),bool); m[70:190,30:450]=False
    for f in list(range(0,120,6))+[1518,1522,1550,1600,1650,1690,1720,1760,1799]:
        F=rd(f); x=cv2.resize(cv2.GaussianBlur(F,(0,0),3),(480,270),interpolation=cv2.INTER_AREA)
        D=(b-a)[m].ravel(); y=(x-a)[m].ravel(); X=np.c_[D,np.ones_like(D)]; k,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@k
        g=F-cv2.GaussianBlur(F,(0,0),3); print(f,'mixB %.2f off %.2f res %.2f grain %.2f'%(k[0],k[1],np.abs(r).mean(),g[20:200].std()))
