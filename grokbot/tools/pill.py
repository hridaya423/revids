import json,numpy as np,cv2,sys
from track import C,Y
from bots import trace
from scipy.optimize import least_squares
# rounded bar fit: centre, half length, half height, angle
def sd(p,q):
    cx,cy,hl,hh,a=q;c,s=np.cos(a),np.sin(a);u=(p[:,0]-cx)*c+(p[:,1]-cy)*s;v=-(p[:,0]-cx)*s+(p[:,1]-cy)*c
    return np.hypot(np.maximum(np.abs(u)-(hl-hh),0),v)-hh
out={}
for f in range(148,219):
    dark=f>=176
    near=(np.interp(f,[176,200,206,210,214,218],[1400,1392,1360,1330,1270,1165]),537) if dark else (np.interp(f,[148,152,165],[1500,1465,1450]),537)
    t=trace(f,(int(near[0]-130),480,260,115),(0,0,0) if dark else (242,242,242),(254,254,254),near=near,gate=40 if dark else 300,tol=.02,edge=False)
    if not t: print(f,'x');continue
    p=np.vstack(t[0]);h=cv2.convexHull(p.astype(np.float32))[:,0].astype(float)
    # resample densely
    q=np.vstack([h,h[:1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];k=np.linspace(0,d[-1],200);h=np.c_[np.interp(k,d,q[:,0]),np.interp(k,d,q[:,1])]
    x0=[(h[:,0].min()+h[:,0].max())/2,(h[:,1].min()+h[:,1].max())/2,np.ptp(h[:,0])/2,np.ptp(h[:,1])/2,0]
    r=least_squares(lambda v:sd(h,v),x0,loss='soft_l1',f_scale=.5);out[f]=[round(float(v),3) for v in r.x]
    if f%4==0 or f in(149,177,179): print(f,out[f],round(float(np.abs(r.fun).mean()),2))
json.dump({'a':148,'v':[out.get(f) for f in range(148,219)]},open('ref/t/pillbox.json','w'))
