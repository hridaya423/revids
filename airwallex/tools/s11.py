from kit import *
from tl import *
import s11fit
GY=(110,110,110)
def probe(n):
    C=clean(n); H=dashed(C); Vd=dashed(C.T.copy()) if n<=412 else []
    V=[]
    if n>=417:
        for v in vlines(n):
            if v["y0"]<185 and (v["y1"]-v["y0"]<45): continue
            if v["lvl"]>780: continue
            if V and abs(V[-1]["x"]-v["x"])<6: continue
            x,y0=int(v["x"]),v["y0"]; w=max(v["lvl"]/255,1); L=C; r=None
            # the white knob sits on the dashed line, on top of the vertical
            hy=H[0]["y"] if H else y0+6; b=L[max(0,int(hy)-13):int(hy)+13,max(0,x-13):x+14]; row=(b>128).sum(1); 
            if len(row) and row.max()>w+3.5:
                ys=np.where(row>w+2)[0]; r=round((row.max()+len(ys)+1)/4+.1,2); cy=max(0,int(hy)-13)+ys.mean()+.5; q=b[row.argmax()]; cx=max(0,x-13)+np.where(q>128)[0].mean()+.5; v["dot"]=(round(float(cx),2),round(float(cy),2),r); v["y0"]=cy
            if v["y1"]>=1078: v["y1"]=1080
            V.append(v)
    return n,H[:1],Vd,V
def build():
    from concurrent.futures import ProcessPoolExecutor
    T=load("s11"); s=Scene("s11",405,481,(0,0,0),"the pre-AI era, timeline 2026 to 1920")
    with ProcessPoolExecutor(8) as ex: P=list(ex.map(probe,range(405,482)))
    grid(s,"era-line",{n:h for n,h,_,_ in P},0,color=GY,level=110,minlen=2); grid(s,"era-axis",{n:v for n,_,v,_ in P if v},1,color=GY,level=110,minlen=2)
    print({n:[(v["x"],v["y0"],v["y1"],v["lvl"],v.get("dot")) for v in V] for n,_,_,V in P if n in (417,424,428,434,441,446,449,455,481)})
    S=slots({n:[dict(v,y=v["x"]) for v in V] for n,_,_,V in P},tol=230); print("vertical slots",[(min(q),max(q)) for q in S])
    for i,q in enumerate(S):
        if max(v['y1']-v['y0'] for v in q.values())<20: continue
        col=lambda v:(255,255,255) if v["peak"]>120 else (int(v["peak"]),)*3
        s.el(f"mark{i}","rect",dict(fill=(255,255,255)),{"x":{n:round(v["x"]-v["lvl"]/col(v)[0]/2,2) for n,v in q.items()},"y":{n:round(float(v["y0"]),2) for n,v in q.items()},"width":{n:round(v["lvl"]/col(v)[0],2) for n,v in q.items()},"height":{n:round(float(v["y1"]-v["y0"]),2) for n,v in q.items()},"fill":{n:col(v) for n,v in q.items()}},show=list(q))
        D={n:v["dot"] for n,v in q.items() if v.get("dot")}
        if D: s.el(f"knob{i}","circle",dict(fill=(255,255,255)),{k:{n:d[j] for n,d in D.items()} for j,k in enumerate(("cx","cy","r"))},show=list(D))
    def link(a,ref,ns,n0):
        for n in ns:
            if str(n) in T[ref] and T[ref][str(n)]: T[a][str(n)]=[T[ref][str(n)][0]+T[a][str(n0)][0]-T[ref][str(n0)][0],*T[a][str(n0)][1:]]
    from s10b import one as _
    def refit(k,n,ref,n0):
        d=shape("t-"+k); hi=bbox(d)[1]; g=T[k][str(n0)]; x0=T[ref][str(n)][0]+g[0]-T[ref][str(n0)][0]; best=(9,None)
        for dx in (0,-30,30,-60,60,-90,90):
            x=x0+dx; X0=max(0,int(x-20)); X1=min(1920,int(x+hi[0]*g[2]+20)); r=(X0,int(g[1]-20),X1-X0,int(hi[1]*g[2]+40))
            if X1-X0<6: continue
            q,e=fit(s11fit.wm(n,r),d,[x,g[1]],r,"xy",g[2],pyr=(12,4,1,0)); best=min(best,(e,[float(q[0]),float(q[1]),g[2]]),key=lambda t:t[0])
        print("refit",k,n,round(best[0],3),best[1],"from",round(x0,1)); T[k][str(n)]=best[1] if best[0]<.2 else None
    for k,n,ref,n0 in (("2026",434,"2022",433),("2026",435,"2022",433),("2026",436,"2022",433),("2020",434,"2022",435),("2022",445,"2020",444),("2022",446,"2020",444),("2022",447,"2020",444),("1920",448,"2020",449),("1920",447,"2020",449),("1920",446,"2020",449),("era",441,"2022",440)): refit(k,n,ref,n0)
    if "442" in T["era"]: T["era"].pop("443",None)
    s.cels("words",pcels(range(405,418),"wm",up=3),(243,240,238),fills={n:(243,240,238) if n<417 else (255,255,255) for n in range(405,418)})
    for w in ("2026","2022","2020","1920"): s.word("year"+w,"t-"+w,T[w],(255,255,255))
    s.word("label","t-era",T["era"],(250,250,250)); s.cels("label-scramble",pcels(range(425,428),"wm",(790,136,180,46),up=5),(250,250,250))
    s.cels("strokes",pcels(range(405,482),"green"),(1,234,146)); s.write()
if __name__=="__main__": build()
