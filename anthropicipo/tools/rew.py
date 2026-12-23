import json,cv2,numpy as np
from multiprocessing import Pool
from trace import trace
from wt import W
OFF=json.load(open('al/off.json'))
def go(f):
    a=cv2.imread(f'al/{f:04d}.png',0).astype(np.float32)/255; x,y=OFF[str(f)]; a[a<.07]=0; o=[]; d=a.copy()
    for w,s,e,x0,y0,x1,y1,m in W:
        if s<=f<=e:
            q=np.zeros_like(a); sl=(slice(max(0,y0-6-y),y1+6-y),slice(max(0,x0-6-x),x1+6-x)); q[sl]=a[sl]; d[sl]=0
            if (q>.3).sum()>40: o.append(trace(q,x,y))
    n,l=cv2.connectedComponents(cv2.dilate((cv2.GaussianBlur(d,(0,0),1)>.1).astype(np.uint8),np.ones((5,5)))); g={}
    for k in range(1,n):
        v=d[l==k]; v=v[v>.1]
        if v.size<40: continue
        p=float(np.percentile(v,85)); g.setdefault(round(p/.05),[]).append((k,p))
    for b in g.values(): o.append(trace(d*np.isin(l,[k for k,_ in b]),x,y,peak=float(np.mean([p for _,p in b]))))
    return f,o
if __name__=='__main__':
    r=Pool(8).map(go,[f for f in range(344,394) if str(f) in OFF]); d=json.load(open('trace.json')); print([(f,[t[2] for t in o]) for f,o in r][::4])
    for f,o in r: d['word'][str(f)]=o
    json.dump(d,open('trace.json','w'),separators=(',',':'))
