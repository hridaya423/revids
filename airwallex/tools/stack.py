"""Fit the clipped stack of 'Scaling' copies, frames 62-100."""
from lib import *
from concurrent.futures import ProcessPoolExecutor
d=shape("Scaling"); lo,hi=bbox(d); W,H=hi
def one(n):
    c=white(n); c=np.where(c<.45,np.where(c<.36,0,c),c)  # drop grid lines
    out={}
    v,q=locate(c[380:700,300:1620],d,(300,380,1320,320),np.arange(.84,1.2,.02),avoid=None)
    r=lambda p,m=2:(int(p[0]-m),int(p[1]-m),int(W*p[2]+2*m),int(H*p[2]+2*m))
    R=r(q,4); w=np.ones((R[3],R[2]),np.float32)
    p,e=fit(c[R[1]:R[1]+R[3],R[0]:R[0]+R[2]],d,q,R,"xys",pyr=(2,0)); s=p[2]; out["c0"]=dict(p=[float(t) for t in p],e=e)
    def part(box,px,name,init):
        """box: visible window candidates (x0,y0,x1,y1) in frame px; px: portion of glyph used (x0,y0,x1,y1 in unit)"""
        a=raster(d,mat([4,4,s],"xys"),(0,0,int(W*s)+8,int(H*s)+8)); X0,Y0,X1,Y1=[int(t) for t in (px[0]*W*s+4,px[1]*H*s+4,px[2]*W*s+4,px[3]*H*s+4)]
        T=a[Y0:Y1,X0:X1]; bx=[max(0,int(box[0])),max(0,int(box[1])),min(1920,int(box[2])),min(1080,int(box[3]))]; C=c[bx[1]:bx[3],bx[0]:bx[2]]
        if C.shape[0]<=T.shape[0] or C.shape[1]<=T.shape[1]: return None
        M=cv2.matchTemplate(C,T,cv2.TM_CCOEFF_NORMED); _,sc,_,l=cv2.minMaxLoc(M)
        if sc<.8: return None
        x,y=bx[0]+l[0]-X0+4,bx[1]+l[1]-Y0+4
        RR=(int(x+X0-4),int(y+Y0-4),X1-X0,Y1-Y0); RR=(max(0,RR[0]),max(0,RR[1]),RR[2],RR[3])
        q,e=fit(c[RR[1]:RR[1]+RR[3],RR[0]:RR[0]+RR[2]],d,[x,y],RR,"xy",s,pyr=(1,0)); out[name]=dict(p=[float(q[0]),float(q[1]),float(s)],e=e,sc=sc); return q
    x,y=p[0],p[1]; h=H*s; ww=W*s
    # centre column, rows above (top slice visible) and below (bottom slice visible)
    yt=y
    for k in (1,2):
        f=.27
        t=part((x-6,yt-h*1.02,x+ww+6,yt-2),(0,0,1,f),f"c-{k}",None)
        if t is None: break
        yt=t[1]
    yb=y+h
    for k in (1,2):
        t=part((x-6,yb-h*.25,x+ww+6,yb+h*.95),(0,.74,1,1),f"c{k}",None)
        if t is None: break
        yb=t[1]+h
    # side copies
    for k in (0,-1,1,-2,2):
        if k and f"c{k}" not in out: continue
        ry=out[f"c{k}"]["p"][1]; v=(0,.02,1,.98) if k==0 else (0,0,1,.27) if k<0 else (0,.74,1,1)
        yy=(ry+h*v[1]-10,ry+h*v[3]+10)
        part((x-ww*.6,yy[0],x+ww*.05,yy[1]),(0,v[1],.09,v[3]) if k<=0 else (0,.3,.09,.74) if False else (0,v[1],.1,v[3]),f"l{k}",None)
        part((x+ww*.95,yy[0],x+ww*1.6,yy[1]),(.89,v[1],1,v[3]),f"r{k}",None)
    return n,out
if __name__=="__main__":
    with ProcessPoolExecutor(8) as ex: R=dict(ex.map(one,range(62,100)))
    save("stack",R)
    for n,o in R.items(): print(n," ".join(f"{k}:{v['p'][0]:.1f},{v['p'][1]:.1f}({v['e']:.2f})" for k,v in o.items()),"s%.4f"%o["c0"]["p"][2])
