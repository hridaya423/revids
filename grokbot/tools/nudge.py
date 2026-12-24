"""nudge.py frame:x,y,w,h ... -> how far my render must move (dx,dy at box centre) and scale to sit on the source"""
import sys,cv2,numpy as np
K=np.array([.0722,.7152,.2126],np.float32)
def g(d,f): return cv2.imread(f'ref/{d}/{f:04d}.png').astype(np.float32)@K
for s in sys.argv[1:]:
    f,b=s.split(':');f=int(f);x,y,w,h=map(int,b.split(','));A,B=g('f',f),g('m',f)
    gx,gy=np.meshgrid(np.arange(x,x+w,dtype=np.float32),np.arange(y,y+h,dtype=np.float32));cx,cy=x+w/2,y+h/2;p=np.array([1.,1.,0,0])
    for sg in(4,1.5,.8):
        a=cv2.GaussianBlur(A,(0,0),sg);m=cv2.GaussianBlur(B,(0,0),sg);Ix=cv2.Sobel(a,5,1,0,scale=1/8);Iy=cv2.Sobel(a,5,0,1,scale=1/8);T=m[y:y+h,x:x+w]
        for _ in range(30):
            mx=((gx-cx)*p[0]+cx+p[2]).astype(np.float32);my=((gy-cy)*p[1]+cy+p[3]).astype(np.float32)
            r=(cv2.remap(a,mx,my,1)-T).ravel();u=cv2.remap(Ix,mx,my,1);v=cv2.remap(Iy,mx,my,1)
            J=np.stack([(u*(gx-cx)).ravel(),(v*(gy-cy)).ravel(),u.ravel(),v.ravel()],1);W=1/(1+(r/15)**2)
            d=np.linalg.solve((J*W[:,None]).T@J+np.diag([50,50,.01,.01]),(J*W[:,None]).T@r);p-=np.clip(d,[-.02,-.02,-5,-5],[.02,.02,5,5])
            if abs(d).max()<1e-4: break
    print(f'{s}: sx {p[0]:.4f} sy {p[1]:.4f} dx {p[2]:+.2f} dy {p[3]:+.2f} | left {p[2]-(p[0]-1)*w/2:+.2f} right {p[2]+(p[0]-1)*w/2:+.2f} | res {abs(r).mean():.2f}')
