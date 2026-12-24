from lib import *
from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor
ps=flat(shape("Scaling"))
INIT={}
def one(a):
    n,ini=a
    im=frame(n); g=cv2.dilate((green(n)>.1).astype(np.uint8),np.ones((5,5)))==0; c=white(n)
    c=np.where(c<.4,0,c)
    if ini:
        q=np.concatenate([lens(z*ini[2]+ini[:2],ini[3]*1e-4) for z in ps]); b=[*np.maximum(q.min(0)-20,16),*q.max(0)+20]
    else: b=ink(c*g)
    roi=(max(0,int(b[0])-15),max(0,int(b[1])-15),int(min(1905,b[2])-b[0])+30,int(b[3]-b[1])+30); x,y,w,h=roi; w=min(w,1920-x); roi=(x,y,w,h); c=c[y:y+h,x:x+w]; G=g[y:y+h,x:x+w]
    s=(b[3]-b[1])/216*1.03
    def res(p,sg=1.):
        m=raster_polys([lens(z*p[2]+p[:2],p[3]*1e-4) for z in ps],roi,3); return cv2.GaussianBlur((m-c)*G,(0,0),sg)[::2,::2].ravel()
    p=ini or [960-(960-b[0])*1.04-6*s,540-(540-b[1])*1.04,s,6.5]
    XS=np.array([5,5,.01,.3]); p=np.array(p)
    for sg in (8,3,.8): p=least_squares(lambda u:res(u*XS,sg),p/XS,diff_step=1e-2,max_nfev=25).x*XS
    m=raster_polys([lens(z*p[2]+p[:2],p[3]*1e-4) for z in ps],roi); e=float(abs((m-c)*G).mean()/c.mean())
    k=p[3]*1e-4
    # rectify, then read the dashed grid
    X,Y=np.meshgrid(np.arange(1920)+.5,np.arange(1080)+.5); q=lens(np.stack([X.ravel(),Y.ravel()],1),k); L=cv2.remap(lum(n)*(1-green(n)),(q[:,0]-.5).reshape(1080,1920).astype(np.float32),(q[:,1]-.5).reshape(1080,1920).astype(np.float32),cv2.INTER_CUBIC)
    return n,[round(float(v),4) for v in p],round(e,3),dashed(L),dashed(L.T)
if __name__=="__main__":
    with ProcessPoolExecutor(8) as ex:
        R={r[0]:r[1:] for r in ex.map(one,[(n,None) for n in range(41,62)])}
        ok=sorted(n for n in R if R[n][1]<.03); bad=[n for n in R if n not in ok]
        J=[(n,[float(np.interp(n,ok,[R[m][0][j] for m in ok])) for j in range(4)]) for n in bad]
        for r in ex.map(one,J): R[r[0]]=r[1:]
    save("s02",R)
    for n in bad: print(n,R[n][0],R[n][1],[(d["y"],d["P"]) for d in R[n][2]+R[n][3]])
