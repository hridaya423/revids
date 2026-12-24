from lib import *
from kit import *
from concurrent.futures import ProcessPoolExecutor
def gd(n): L=lum(n); return n,dashed(L),dashed(L.T)
def grids(fr):
    with ProcessPoolExecutor(8) as ex: G=list(ex.map(gd,fr))
    return {n:h for n,h,v in G},{n:v for n,h,v in G}
def build():
    s=Scene("s03",62,100,(0,0,0),"The word multiplies into a clipped stack, with labels")
    H,V=grids(range(62,101)); grid(s,"grid-h",H,0); grid(s,"grid-v",V,1)
    R=load("stack"); E=load("clips"); fr=range(75,94)
    for k in ("c-2","c2","l-2","r-2","l2","r2","c-1","c1","l-1","r-1","l1","r1","l0","r0","c0"):
        tr={};cl={}
        for n in fr:
            o=R[str(n)].get(k); e=E[str(n)]
            if not o: continue
            if k=="r-2" and n in (73,74): o=dict(p=[o["p"][0],R[str(n)]["l-2"]["p"][1],o["p"][2]])
            tr[n]=o["p"]; r=int(k[1:]); x0,y0,x1,y1=0,0,1920,1080
            if k[0]=="l": x1=e["l0"]["x1"]
            if k[0]=="r": x0=e["r0"]["x0"]
            side=k[0]!="c"
            if r==-1: y1=e["r-1"]["y1"] if side else e["c-1"]["y1"]
            if r==1: y0=e["l1"]["y0"] if side else e["c1"]["y0"]
            if r==-2: y1=e["r-2"]["y1"] if side else e["c-2"]["y1"]
            if r==2: y0=(e["r2"]["y0"] if "r2" in e else e["c2"]["y0"]-1) if side else e["c2"]["y0"]
            cl[n]=[x0,y0,x1-x0,y1-y0]
        nm="copy-"+k.replace("-","u") if k!="c0" else "word"
        if k=="c0":
            for n in (62,63,64): tr[n]=R[str(n)]["c0"]["p"]
            s.word(nm,"Scaling",tr,CR); continue
        g=s.group(nm+"-window",clip_path=s.clip(nm+"-clip",cl)); s.word(nm,"Scaling",tr,CR,to=g); g.close()
    L=load("labels")
    for i,(k,tr) in enumerate(L.items()):
        name=k[3:]; tr={n:v for n,v in tr.items() if v and .97<v[2]<1.03 and 76<=int(n)<=93}
        s.word("label-"+name.replace(" ","-").replace("$",""),k,tr,WT)
    s.cels("stack-in",cels("stack-in",range(65,75),f=white,blur=.35),CR)
    s.cels("stack-out",cels("stack-out",range(94,101),f=white,blur=.35),CR)
    s.cels("arrow",cels("a62",[62]),GR)
    r0,r1=(250,0,1350,95),(250,915,1350,165)
    def faint(n,r):  # leftovers of the bent grid
        L=lum(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2]]*(1-green(n,r)); 
        for g in dashed(lum(n).T): L[:,int(g["y"])-4-r[0]:int(g["y"])+4-r[0]]=0
        return np.clip(L/85,0,1)
    s.cels("bent-top",cels("bt",[62],r0,f=faint,turd=2),(85,85,85)); s.cels("bent-bottom",cels("bb",[62],r1,f=faint,turd=2),(85,85,85)); s.write()
if __name__=="__main__": build()
