from lib import *
from concurrent.futures import ProcessPoolExecutor
d=shape("Scaling"); lo,hi=bbox(d); W,H=hi
def edge(src,mod,rev):
    """src/mod: 1-D ink sums along an axis; the word is visible on the low side (rev False). returns subpixel cut"""
    if rev: return len(src)-edge(src[::-1],mod[::-1],False)
    r=np.where(mod>3,np.clip(src/np.maximum(mod,1e-6),0,1),1)
    for i in range(3,len(r)-3):
        if (r[i+1:i+4]<.25).all() and r[i-2]>.75: 
            k=i-1
            while k<i+2 and r[k]>.93: k+=1
            return k+float(r[k])
    return float(len(r))
def one(a):
    n,o=a; c=white(n); c=np.where(c<.36,0,c); out={}
    for k,v in o.items():
        x,y,s=v["p"]; r=(int(x)-2,int(y)-2,int(W*s)+6,int(H*s)+6)
        x0,y0=max(0,r[0]),max(0,r[1]); r=(x0,y0,min(1920,r[0]+r[2])-x0,r[1]+r[3]-y0); m=raster(d,mat([x,y,s],"xys"),r); S=np.minimum(c[r[1]:r[1]+r[3],r[0]:r[0]+r[2]],m)
        row=int(k[1:]); e={}
        lim=slice(None) if k[0]=="c" else slice(0,int(W*s*.1)) if k[0]=="l" else slice(int(W*s*.9),None)
        if row<0: e["y1"]=r[1]+edge(S[:,lim].sum(1),m[:,lim].sum(1),False)
        if row>0: e["y0"]=r[1]+edge(S[:,lim].sum(1),m[:,lim].sum(1),True)
        q0,q1=(0,int(e.get("y1",1e4)-r[1])-1) if row<0 else (int(e.get("y0",0)-r[1])+2 if row else 0,None)
        if k[0]=="l": e["x1"]=r[0]+edge(S[q0:q1].sum(0),m[q0:q1].sum(0),False)
        if k[0]=="r": e["x0"]=r[0]+edge(S[q0:q1].sum(0),m[q0:q1].sum(0),True)
        out[k]={a:round(float(b),2) for a,b in e.items()}
    return n,out
if __name__=="__main__":
    R=load("stack")
    with ProcessPoolExecutor(8) as ex: E=dict(ex.map(one,[(int(n),o) for n,o in R.items() if 69<=int(n)<=93]))
    save("clips",E)
    for n in (73,76,79,84,88,91,93): print(n,E[n]); print("   ",[g["y"] for g in dashed(lum(n))],[g["y"] for g in dashed(lum(n).T)],"c0",[round(t,1) for t in R[str(n)]["c0"]["p"]])
