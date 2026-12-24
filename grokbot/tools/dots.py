import sys,json;sys.path.insert(0,'tools')
from track import Y
import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
def fitl(f):
    d=np.clip(252.5-cv2.GaussianBlur(Y(f),(0,0),.8),0,60);m=(d>6).astype(np.uint8);n,l,s,c=cv2.connectedComponentsWithStats(m);P=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<70 and 3<w<11 and 3<h<11 and x>1 and y>1 and x+w<1919 and y+h<1079:
            q=l[y:y+h,x:x+w]==i;yy,xx=np.where(q);ww=d[y:y+h,x:x+w][q];P.append(((xx*ww).sum()/ww.sum()+x+.5,(yy*ww).sum()/ww.sum()+y+.5,ww.sum()))
    P=np.array(P);Z=lambda q,p:abs(np.exp(2j*np.pi*q/p[:,None]).mean(1));p=np.arange(48,95,.03);p=float(p[np.argmax(Z(P[:,0]-960,p)+Z(P[:,1]-540,p))])
    ax=np.angle(np.exp(2j*np.pi*(P[:,0]-960)/p).mean())/2/np.pi*p+960;ay=np.angle(np.exp(2j*np.pi*(P[:,1]-540)/p).mean())/2/np.pi*p+540
    for k in range(6):
        ix=np.round((P[:,0]-ax)/p);iy=np.round((P[:,1]-ay)/p);g=(abs(P[:,0]-ax-ix*p)<4)&(abs(P[:,1]-ay-iy*p)<4)
        A=np.r_[np.c_[ix[g],np.ones(g.sum()),0*ix[g]],np.c_[iy[g],0*ix[g],np.ones(g.sum())]];p,ax,ay=np.linalg.lstsq(A,np.r_[P[g,0],P[g,1]],rcond=None)[0]
    e=np.abs(A@[p,ax,ay]-np.r_[P[g,0],P[g,1]]).mean()
    return [round(float(p),4),round(float(ax),3),round(float(ay),3)],round(float(e),3),int(g.sum()),round(float(np.median(P[g,2])))
if __name__=='__main__':
    a,b,n=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(fitl,range(a,b+1)))
    json.dump({'a':a,'v':[r[0] for r in R]},open(f'ref/t/{n}.json','w'))
    for i in range(0,len(R),max(1,len(R)//14)): print(a+i,R[i])
