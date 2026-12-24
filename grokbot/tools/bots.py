"""Trace flat-colour bots to per-frame vector outlines. Polygons at 0.1 px, relative path strings scaled x10."""
import numpy as np,cv2
from skimage import measure
from track import C,Y
from scipy import ndimage as nd
def dp(p,t):
    q=cv2.approxPolyDP((p*64).astype(np.int32).reshape(-1,1,2),t*64,True).reshape(-1,2)/64.
    return q
def enc(polys):
    s=''
    for p in polys:
        q=np.round(p*10).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
        if len(q)<3: continue
        s+='M%d %dl'%tuple(q[0])+' '.join('%d %d'%tuple(d) for d in np.diff(q,axis=0))+'z'
    return s.replace(' -','-')
def alpha(f,box,fg,bg,luma=True,gate=95):
    x,y,w,h=box;im=C(f)[y:y+h,x:x+w]
    fg=np.array(fg[::-1],np.float32);bg=np.array(bg[::-1],np.float32)
    d=fg-bg
    if luma:
        k=np.array([.0722,.7152,.2126],np.float32);a=(im@k-bg@k)/(d@k)
    else: a=((im-bg)@d)/(d@d)
    a=np.clip(a,0,1);res=np.abs(im-(bg+a[...,None]*d)).max(2)
    return np.where(res>gate,0,a)
def trace(f,box,fg,bg,near=None,minarea=12,tol=.09,luma=True,sat=None,pick=True,edge=True,gate=95,grab=2):
    """returns (outer polys, hole polys, centre) in frame px; pixel centres at +0.5"""
    x,y,w,h=box;a=alpha(f,box,fg,bg,luma,gate)
    if sat is not None: a=a*sat(C(f)[y:y+h,x:x+w])
    a=np.pad(np.pad(a,3,mode='edge'),1) if edge else np.pad(a,((4,4),(4,4)));m=a>.5;lab,n=nd.label(m,np.ones((3,3)))
    if not n: return None
    ar=nd.sum(m,lab,range(1,n+1))
    if pick:
        if near is not None:
            cs=np.array(nd.center_of_mass(m,lab,range(1,n+1)));d=np.hypot(cs[:,1]-4+x-near[0],cs[:,0]-4+y-near[1]);i=int(np.argmin(d-np.sqrt(ar)*grab+(ar<minarea)*1e6))+1
        else: i=int(np.argmax(ar))+1
        if ar[i-1]<minarea: return None
        keep=nd.binary_dilation(lab==i,np.ones((3,3)));a=np.where(keep|~m,a,0)*np.where(nd.binary_dilation(nd.binary_fill_holes(lab==i),iterations=2),1,0)
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.45)
    outs=[];holes=[]
    for c in measure.find_contours(a,.5):
        if len(c)<8: continue
        p=c[:-1,::-1]-4+np.array([x,y])+.5
        A=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
        if abs(A)<4: continue
        (outs if A>0 else holes).append(dp(p,tol))
    if not outs and holes: outs,holes=holes,outs
    if not outs: return None
    big=max(outs+holes,key=lambda p:cv2.contourArea(p.astype(np.float32)))
    if any(big is h for h in holes): outs,holes=holes,outs
    P=np.vstack(outs);return outs,holes,((P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2)
def seq(name,rng,boxfn0,fg,bg,start=None,win=None,**k):
    st={'n':start}
    def boxfn(f):
        x,y,w,h=boxfn0(f)
        if not win or st['n'] is None: return x,y,w,h
        a=max(x,int(st['n'][0]-win/2));b=max(y,int(st['n'][1]-win/2));return a,b,max(20,min(x+w,a+win)-a),max(20,min(y+h,b+win)-b)
    res=[];near=start;prev=None;miss=[]
    for f in rng:
        t=trace(f,boxfn(f),fg,bg,near=near,**k)
        for _ in range(3):
            if not (win and t): break
            bb=boxfn(f);X=np.vstack(t[0]);lim=boxfn0(f);x,y,w,h=bb
            hit=(X[:,0].min()<x+2 and x>lim[0]) or (X[:,1].min()<y+2 and y>lim[1]) or (X[:,0].max()>x+w-2 and x+w<lim[0]+lim[2]) or (X[:,1].max()>y+h-2 and y+h<lim[1]+lim[3])
            if not hit: break
            st['n']=t[2];t=trace(f,boxfn(f),fg,bg,near=t[2],**k) or t
        if t is None: res.append(0);miss.append(f);prev=None;continue
        bb=boxfn(f);o,h,near=t;st['n']=near;cur=(enc(o),enc(h))
        if prev is not None:
            x,y,w,hh=bb
            if np.abs(Y(f)[y:y+hh,x:x+w]-Y(prev[0])[y:y+hh,x:x+w]).max()<14: res.append(1);continue
        res.append([cur[0],cur[1]] if cur[1] else [cur[0]]);prev=(f,)
    print(name,rng[0],rng[-1],'missing',miss[:20],'kb',sum(len(''.join(r)) for r in res if isinstance(r,list))//1024,flush=True)
    return {'a':rng[0],'v':res}
