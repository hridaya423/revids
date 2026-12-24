from s10 import *
def one(a):
    k,n,x,ys=a; d=shape("k-"+k); lo,hi=bbox(d); best=(None,9)
    if x>1905 or x+hi[0]<8: return k,n,None,0
    for y in ys:
        x0,y0=max(0,int(x-12)),max(0,int(y-12)); r=(x0,y0,min(1920,int(x+hi[0]+12))-x0,min(1080,int(y+hi[1]+12))-y0)
        q,e=fit(gw(n,r),d,[x,y],r,"xy",pyr=(6,1,0),iters=15)
        if e<best[1]: best=([round(float(v),3) for v in q],e)
        if e<.03: break
    return k,n,best[0],best[1]
if __name__=="__main__":
    from multiprocessing import Pool
    T=load("s10"); C={}
    for n in range(343,372): C[n]=(T["zero"][str(n)][0] if 348<=n<=370 else T["one"][str(n)][0]+418)
    C[347]=T["one"]["347"][0]+418
    for n in (372,373,374): C[n]=T["zero"][str(n)][0]
    z={375:921,376:749,377:749,378:617,379:617,380:527,381:437,382:347,383:346}
    for n in range(375,405): C[n]=(z.get(n) or T["zero2"][str(n)][0])-831
    J=[]
    for k,off in (("one",-418),("zero",0),("zero2",831),("k",1661.5)):
        for n in range(343,405):
            y=[T[k][m][1] for m in (str(n),str(n-1),str(n+1),str(n+2),str(n-2)) if m in T[k]]; J.append((k,n,C[n]+off,([85.5]+y+[100,115,130,145,160,175,200,230])[:]))
    N={k:{} for k in ("one","zero","zero2","k")}
    with Pool(8) as p:
        for k,n,v,e in p.imap_unordered(one,J,4):
            if v: N[k][str(n)]=v
            if e>.05: print("bad",k,n,v,round(e,3))
    for k in N: T[k]=N[k]
    top={int(n):v[0] for n,v in T["label-top"].items()}; B=T["label-bottom"]
    for n in range(352,376):
        if abs(B[str(n)][1]-1019.83)>.4: B[str(n)]=[top[n-5],1019.83] if n-5 in top else None
    T["label-bottom"]={n:v for n,v in B.items() if v}; save("s10",T)
