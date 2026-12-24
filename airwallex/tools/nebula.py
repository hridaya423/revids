"""Nebula plates plus the tile mosaic that uncovers them."""
from lib import *
from lib import _open
PLATES=[253,254,256,257,258,260,262,265,268,271,274,277,280,283,287]
def plates(s,frames,to=None,P=PLATES):
    for i,p in enumerate(P):
        a=P[i-1] if i else -1; b=P[i+1] if i+1<len(P) else 9999; op={}
        for n in frames:
            if n<=p and a<n and i: op[n]=round((n-a)/(p-a),3)
            elif p<=n<b or (i==0 and n<=p): op[n]=1
        if op: s.el(f"nebula{p}","image",dict(href=f"assets/nebula/{p}.jpg",width=1920,height=1080,preserveAspectRatio="none"),dict(opacity=op),to=to,show=list(op))
def R(n,r): x,y,w,h=r; return frame(n)[y:y+h,x:x+w]
def grown(m,k=5): return cv2.dilate(m.astype(np.uint8),np.ones((k,k)))>0
@functools.lru_cache(4)
def tiles(n,r=FULL,ignore=None):
    """-> {opacity of black: mask} of the half-lit tile strips, and the black coverage"""
    a=R(n,r)[...,0]; b=R(n,r)[...,2]; part=(a>12)&(a<240)&(b<110); flat=cv2.dilate(a,np.ones((3,3)))-cv2.erode(a,np.ones((3,3)))<6
    if ignore is not None: x,y,w,h=ignore; part[y:y+h,x:x+w]=False
    h=np.bincount(a[part&flat].astype(int),minlength=256); L=[]
    while len(L)<7:
        c=np.convolve(h,np.ones(9),"same"); i=int(c.argmax())
        if c[i]<45: break
        L.append(i); h[max(0,i-9):i+10]=0
    out={}; used=np.zeros(a.shape,bool)
    for v in L:
        m=_open(part&(np.abs(a-v)<9)&~used,4); 
        if m.sum()<30: continue
        m|=grown(m,3)&part&~used; used|=m; out[round(1-v/254,2)]=m
    blk=np.where(used,0,np.clip((250-a)/250,0,1)); return out,blk
def tilecels(s,frames,r=FULL,ignore=None,to=None):
    S=[{} for _ in range(7)]; A=[{} for _ in range(7)]
    f=lambda m:(lambda n,q:m[q[1]-r[1]:q[1]-r[1]+q[3],q[0]-r[0]:q[0]-r[0]+q[2]].astype(np.float32))
    B={}
    for n in frames:
        t,b=tiles(n,r,ignore)
        for i,(al,m) in enumerate(sorted(t.items())): S[i][n]=tmask(m.astype(np.float32),r,**PIX); A[i][n]=f"rgba(0,0,0,{al})"
        B[n]=tmask(b,r,**{**PIX,"edge":True}) if False else tmask(b,r,**PIX)
    for i in range(7):
        if S[i]: s.cels(f"tile-dim{i}",S[i],(0,0,0),fills=A[i],to=to)
    s.cels("tile-black",B,(0,0,0),to=to)
def palem(n,r=FULL): a=R(n,r); return _open((a[...,2]>95)&(a[...,2]<222)&(a[...,0]>235),6)
def pale(n,r=FULL): return palem(n,r).astype(np.float32)
def whites(n,r=FULL): return np.where(grown(palem(n,r),3),0,np.clip((R(n,r)[...,2]-45)/200,0,1))
