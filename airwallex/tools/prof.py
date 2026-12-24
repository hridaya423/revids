from lib import *
def arc(cx,cy,r,a0,a1):
    L=abs(a1-a0)*np.pi/180*r; t=np.arange(0,L,.25); a=np.radians(a0+np.sign(a1-a0)*np.degrees(t/r)); n=np.c_[np.cos(a),np.sin(a)]; return np.c_[cx,cy]+r*n,n
def seg(x0,y0,x1,y1):
    L=np.hypot(x1-x0,y1-y0); t=np.arange(0,L,.25)/L; d=np.array([x1-x0,y1-y0])/L; return np.c_[x0,y0]+t[:,None]*(L*d),np.tile([-d[1],d[0]],(len(t),1))
def strip(im,pn,w=5):
    p,n=pn; o=np.arange(-w,w+.01,.25); X=(p[:,0:1]+n[:,0:1]*o-.5).astype(np.float32); Y=(p[:,1:2]+n[:,1:2]*o-.5).astype(np.float32); return cv2.remap(im,X,Y,cv2.INTER_LINEAR,borderValue=0),o
def dash(n,pn,w=5,hi=95):
    """dash statistics along a path: period, dash, phase, width*level, normal offset"""
    S,o=strip(lum(n),pn,w); S=np.where(S>hi,0,S); v=S.sum(1)*.25; k=np.percentile(v,85); on=v/max(k,1e-6)
    i=np.where((on[1:]>=.5)&(on[:-1]<.5))[0]; j=np.where((on[1:]<.5)&(on[:-1]>=.5))[0]
    return dict(level=round(float(k),1),off=round(float((S.sum(0)*o).sum()/S.sum()),2),ups=(i*.25).round(1).tolist(),downs=(j*.25).round(1).tolist())
def per(d,e="ups"):
    u=np.array(d[e]); 
    if len(u)<4: return None
    g=np.diff(u); P=np.median(g[g>6]); k=np.round((u-u[0])/P)
    for _ in range(4):
        q=np.polyfit(k,u,1); r=u-np.polyval(q,k); w=np.abs(r)<P*.2; q=np.polyfit(k[w],u[w],1); P,a=q; k=np.round((u-a)/P)
    r=u-a-k*P; return round(float(P),3),round(float(a%P),2),round(float(np.abs(r).mean()),2)
def show(name,n,pn,**k):
    d=dash(n,pn,**k); u,v=per(d),per(d,"downs"); print(name,n,"level",d["level"],"off",d["off"],"up(P,ph,res)",u,"down",v,"dash",None if not(u and v) else round((v[1]-u[1])%u[0],2),len(d["ups"])); return d
def solid(n,pn,w=6,thr=.5,hi=None):
    a=frame(n).min(-1); S,o=strip(a,pn,w); v=S.sum(1)*.25/243; m=np.median(v[v>3]) if (v>3).any() else 0; return v,m,(S[v>3].sum(0)*o).sum()/max(1,S[v>3].sum()) if (v>3).any() else 0
