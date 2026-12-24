"""Text-free plates of the nebula footage, filled from neighbouring frames."""
from lib import *
def valid(n):
    a=frame(n); v=(a[...,2]<120)&(a[...,0]>215)&(a[...,1]>60)
    v=cv2.erode(v.astype(np.uint8),np.ones((11,11)))>0; return v
def plate(n,near):
    a=frame(n); out=a.copy(); have=valid(n)
    for m in sorted(near,key=lambda m:abs(m-n)):
        if have.all(): break
        v=valid(m)&~have; 
        if not v.any(): continue
        out[v]=frame(m)[v]; have|=v
    # soften seams inside the filled area only
    hole=~valid(n); f=cv2.GaussianBlur(hole.astype(np.float32),(0,0),3)[...,None]; b=cv2.GaussianBlur(out,(0,0),3); out=out*(1-f*hole[...,None])+b*(f*hole[...,None])
    return out,1-have.mean()
if __name__=="__main__":
    import sys
    os.makedirs("../assets/nebula",exist_ok=True); P=[]
    for n in () if "342" in sys.argv else (253,254,256,257,258,260,262,265,268,271,274,277,280,283,287):
        o,miss=plate(n,range(253,288)); cv2.imwrite(f"../assets/nebula/{n}.jpg",o[:,:,::-1],[1,93]); print(n,"unfilled",round(float(miss),5)); P.append(o)
    acc=np.zeros((1080,1920,3)); cnt=np.zeros((1080,1920,1))
    for n in range(340,352):
        a=frame(n); v=(a[...,2]<100)&(a[...,0]>225)&(a[...,1]>60); v=cv2.erode(v.astype(np.uint8),np.ones((5,5)),borderValue=1)>0; acc[v]+=a[v]; cnt[v]+=1
    m=cnt[...,0]==0; o=np.where(m[...,None],0,acc/np.maximum(cnt,1)); _,lab=cv2.distanceTransformWithLabels(m.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(~m); lut=np.zeros((lab.max()+1,2),int); lut[lab[ys,xs]]=np.stack([ys,xs],1); q=lut[lab]; f=o[q[...,0],q[...,1]].astype(np.float32); f=np.where(m[...,None],cv2.GaussianBlur(f,(0,0),5),f)
    cv2.imwrite("../assets/nebula/342.jpg",f[:,:,::-1].astype(np.uint8),[1,93]); print("342 uncovered",m.mean())
