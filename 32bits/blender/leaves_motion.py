"""tools/.venv/bin/python blender/leaves_motion.py > assets/typing/leaves.json : per-frame layer transforms from frame 215, tracked on the source frames (measurements only)."""
import cv2,json,numpy as np
d=json.load(open('assets/typing/data.json'))
R={'tl':(0,0,300,420),'bl':(0,360,420,720),'b':(300,540,960,720),'br':(820,420,1280,720),'tr':(1000,0,1280,480),'t':(560,0,1100,200)}
g=lambda n:cv2.imread(f'_ref/frames/{n:04d}.png',0)
def mask(n,k):
    m=np.zeros((720,1280),np.uint8); x0,y0,x1,y1=R[k]; m[y0:y1,x0:x1]=255
    a,b,c,e=d['card'][str(n)]
    cv2.rectangle(m,(int(a)-14,int(b)-14),(int(c)+14,int(e)+14),0,-1)
    for t in ('pr','ae'):
        T=d['tiles'][t]; v=T.get(str(n)) if isinstance(T,dict) else None
        if v: cv2.circle(m,(int(v[0]),int(v[1])),int(v[2]*1.7),0,-1)
    return m
def track(k,order):
    n0=order[0]; a=g(n0)
    p0=cv2.goodFeaturesToTrack(a,500,0.008,5,mask=mask(n0,k))
    if p0 is None: return {}
    org,cur=p0,p0; prev=n0; out={}; base=np.eye(3)
    for n in order[1:]:
        a,b=g(prev),g(n)
        q,s,_=cv2.calcOpticalFlowPyrLK(a,b,cur,None,winSize=(31,31),maxLevel=4)
        r,_,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(31,31),maxLevel=4)
        ok=(s[:,0]==1)&(np.linalg.norm((r-cur)[:,0],axis=1)<0.8)
        m=mask(n,k); xy=np.clip(q[:,0].astype(int),0,[1279,719]); ok&=m[xy[:,1],xy[:,0]]>0
        org,cur=org[ok],q[ok]
        if len(cur)>=6:
            M,inl=cv2.estimateAffinePartial2D(org,cur,ransacReprojThreshold=4)
            T=np.vstack([M,[0,0,1]])@base
        out[n]=T if len(cur)>=6 else out.get(prev,base)
        if len(cur)<45:
            base=out[n]; p=cv2.goodFeaturesToTrack(b,500,0.008,5,mask=m)
            org=cur=p
        prev=n
    return out
res={}
for k in R:
    M={215:np.eye(3)}
    M.update(track(k,list(range(215,220))))
    M.update(track(k,list(range(215,205,-1))))
    for n in range(202,206): M[n]=M[206]
    step={'tl':(-20,10),'bl':(-5,75),'b':(20,30),'br':(75,10),'tr':(20,80),'t':(0,-10)}[k]
    for n,f in ((220,1),(221,2.2),(222,3.6)):
        T=np.eye(3); T[:2,2]=(step[0]*f,step[1]*f); M[n]=T@M[219]
    res[k]={n:[round(float(v),4) for v in (M[n][0,0],M[n][1,0],M[n][0,1],M[n][1,1],M[n][0,2],M[n][1,2])] for n in range(202,223)}
    c=np.array([(R[k][0]+R[k][2])/2,(R[k][1]+R[k][3])/2,1])
    print(k,{n:(tuple(np.round((M[n]@c-c)[:2]).astype(int).tolist()),round(float(np.hypot(M[n][0,0],M[n][1,0])),3)) for n in (206,208,210,212,217,219)},file=__import__('sys').stderr)
print(json.dumps(res,separators=(',',':')))
