"""Measure layer motion (scale, tx, ty relative to a reference frame) and bot outlines from the source frames."""
import cv2,numpy as np,json,sys,functools
W,H=1920,1080
@functools.lru_cache(400)
def Y(f,s=0):
    if s: return cv2.GaussianBlur(Y(f),(0,0),s)
    return cv2.imread(f'ref/f/{f:04d}.png').astype(np.float32)@np.array([.0722,.7152,.2126],np.float32)
@functools.lru_cache(60)
def C(f): return cv2.imread(f'ref/f/{f:04d}.png').astype(np.float32)
def reg(ref,roi,f,p,sigmas=(6,2,.8),scale=True,it=25,maskfn=None):
    """p=(s,tx,ty): frame_xy = s*ref_xy + t"""
    x,y,w,h=roi;st=max(1,int((w*h/60000)**.5));gx,gy=np.meshgrid(np.arange(x+.0,x+w,st),np.arange(y+.0,y+h,st));gx=gx.astype(np.float32);gy=gy.astype(np.float32)
    cx,cy=x+w/2,y+h/2;s,tx,ty=p;ux,uy=s*cx+tx,s*cy+ty
    e=1e9
    for sg in sigmas:
        T=cv2.remap(Y(ref,sg),gx,gy,1);I=Y(f,sg);Ix=cv2.Sobel(I,cv2.CV_32F,1,0,scale=1/8);Iy=cv2.Sobel(I,cv2.CV_32F,0,1,scale=1/8)
        for _ in range(it):
            mx=(s*(gx-cx)+ux).astype(np.float32);my=(s*(gy-cy)+uy).astype(np.float32)
            ok=(mx>2)&(mx<W-3)&(my>2)&(my<H-3)
            if maskfn: ok&=maskfn(f,mx,my,gx,gy)
            if ok.sum()<50: return None,1e9
            r=(cv2.remap(I,mx,my,1)-T)[ok];a=cv2.remap(Ix,mx,my,1)[ok];b=cv2.remap(Iy,mx,my,1)[ok]
            wt=1/(1+(r/12)**2)
            J=np.stack([a*(gx-cx)[ok]+b*(gy-cy)[ok],a,b],1) if scale else np.stack([a,b],1)
            A=J.T@(J*wt[:,None])+np.eye(J.shape[1])*1e-3;d=-np.linalg.solve(A,J.T@(r*wt))
            if scale: s+=np.clip(d[0],-.05,.05);d=d[1:]
            ux+=float(np.clip(d[0],-20,20));uy+=float(np.clip(d[1],-20,20))
            if abs(d).max()<.003: break
        e=float(np.abs(r).mean())
    return (float(s),float(ux-s*cx),float(uy-s*cy)),e
def coarse(ref,roi,f,ps,scales):
    """global search by template matching at 1/4 size"""
    x,y,w,h=roi;T=Y(ref,2)[y:y+h,x:x+w];I=np.pad(Y(f,2),((h//2,h//2),(w//2,w//2)),mode='edge') if False else Y(f,2);best=(1e18,None);q=.25;Iq=cv2.resize(I,None,fx=q,fy=q,interpolation=3)
    for k in scales:
        s=ps*k;Tq=cv2.resize(T,(max(4,round(w*s*q)),max(4,round(h*s*q))),interpolation=3)
        if Tq.shape[0]>=Iq.shape[0] or Tq.shape[1]>=Iq.shape[1]: continue
        m=cv2.matchTemplate(Iq,Tq,cv2.TM_SQDIFF)/Tq.size;v,_,l,_=cv2.minMaxLoc(m)
        if v<best[0]: best=(v,(s,l[0]/q-s*x,l[1]/q-s*y))
    return best[1]
def track(name,ref,roi,a,b,scale=True,maxerr=6,maskfn=None,verbose=True,search=True,ks=np.linspace(.7,1.4,29)):
    out={ref:(1.,0.,0.)};errs={ref:0}
    for rng,dr in((range(ref+1,b+1),1),(range(ref-1,a-1,-1),-1)):
        for f in rng:
            p1=out.get(f-dr);p2=out.get(f-2*dr)
            if p1 is None: break
            c=[p1]+([tuple(2*np.array(p1)-np.array(p2))] if p2 else [])
            best=(None,1e9)
            for q in c:
                r=reg(ref,roi,f,q,scale=scale,maskfn=maskfn)
                if r[0] and r[1]<best[1]: best=r
            if best[1]>maxerr and search:
                q=coarse(ref,roi,f,p1[0],ks if scale else [1.])
                if q:
                    r=reg(ref,roi,f,q,scale=scale,maskfn=maskfn)
                    if r[0] and r[1]<best[1]: best=r
            if best[0] is None: break
            out[f],errs[f]=best
    fs=sorted(out);bad=[(f,round(errs[f],1)) for f in fs if errs[f]>maxerr]
    if verbose: print(f'{name}: {fs[0]}-{fs[-1]} err med {np.median(list(errs.values())):.2f} max {max(errs.values()):.1f} bad {bad[:12]}{"..." if len(bad)>12 else ""}',flush=True)
    return {'a':fs[0],'v':[[round(out[f][0],5),round(out[f][1],2),round(out[f][2],2)] for f in fs]}
class DB:
    def __init__(s,path,var): s.path=path;s.var=var;s.d={};
    def load(s):
        try: s.d=json.loads(open(s.path).read().split('=',1)[1].rstrip(';\n'))
        except FileNotFoundError: pass
        return s
    def save(s): open(s.path,'w').write(f'window.{s.var}='+json.dumps(s.d,separators=(',',':'))+';\n')
