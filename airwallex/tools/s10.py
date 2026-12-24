import sys
from lib import *
from lib import _open
from kit import *
import nebula as N
def gw(n,r): x,y,w,h=r; return np.clip((frame(n)[y:y+h,x:x+w].min(-1))/255,0,1)
def lb(n,r): x,y,w,h=r; return np.clip(lum(n)[y:y+h,x:x+w]/125,0,1)
def lay(t):
    return lambda n,r: np.clip((frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2]].min(-1)*(np.ptp(frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2]],axis=-1)<40)-t+40)/80,0,1)
GREY=((28,42),(60,72),(88,100),(118,137),(145,153),(168,182),(198,212),(224,237),(248,255))
F.update(gw=gw,lb=lb,**{f"gray{i}":lay(t) for i,(t,c) in enumerate(GREY)})
def fits():
    J=[]
    def t(nm,n,box,rng,px=True,mode="xy",f="gw",tol=.2,margin=10,**k):
        d,lo,_=reg("k-"+nm,tmask(gw(n,box) if f=="gw" else lb(n,box),box,*( [] if px else [6]),**(PIX if px else dict(blur=.3)))); i=[float(lo[0]),float(lo[1])]+([] if mode=="xy" else [1.])
        a,b=rng; o=dict(init=i,mode=mode,tol=tol,margin=margin,**k); J.append((nm,range(n,b+1),"k-"+nm,f,o)); J.append((nm,range(n-1,a-1,-1),"k-"+nm,f,o))
    t("one",366,(890,80,275,925),(343,375)); t("zero",372,(566,78,665,925),(348,384)); t("zero2",384,(266,99,665,925),(371,404)); t("k",384,(1097,117,664,925),(375,404))
    t("from",402,(1046,494,222,78),(388,404),px=False,mode="xys"); t("a",402,(1272,510,60,62),(390,404),px=False,mode="xys"); t("pool-of",402,(1350,497,312,96),(394,404),px=False,mode="xys")
    t("label-top",372,(712,28,104,32),(348,404),px=False,f="lb",margin=5,roi=(0,24,1920,40),tol=.4); t("label-bottom",390,(44,1012,104,32),(352,404),px=False,f="lb",margin=5,roi=(0,1008,1920,40),tol=.4)
    pool(J,"s10")
def build():
    T=load("s10"); s=Scene("s10",340,404,(0,0,0),"and $100K from a pool of")
    M=range(340,353); r=(0,0,1290,1080)
    # everything right of the dollar sign's left edge belongs to the glyphs, not the nebula
    s.el("nebula","image",dict(href="assets/nebula/342.jpg",width=1920,height=1080,preserveAspectRatio="none"),show=M)
    left={n:1290 for n in M}
    for n in M:
        a=frame(n); g=(np.ptp(a,axis=-1)<8)&(a[...,0]>195)&(a[...,0]<225); g=_open(g,9); c=np.where(g.any(0))[0]; left[n]=int(c.min())-14 if len(c) else 1290
    print(left); blk={}; wh={}
    for n in M:
        a=frame(n); c=np.clip((a[...,0]-a[...,2])/190,0,1); x=left[n]; c[:,:x]=np.clip(a[:,:x,0]/240,0,1); blk[n]=tmask(1-c,FULL,2,**{k:v for k,v in PIX.items() if k!="up"})
        q=(0,0,x,1080); wh[n]=tmask(np.clip((a[:,:x,2]-60)/190,0,1),q,2,blur=.3) or None
    s.cels("tile-black",blk,(0,0,0)); s.cels("and",wh,WT)
    R={}
    for n in range(340,373):
        x0=left.get(n,0); x1=int(T["one"][str(n)][0])-6 if str(n) in T["one"] else 1920
        if x1>x0+8: R[n]=(x0,0,x1-x0,1080)
    for i,(t,c) in enumerate(GREY): s.cels(f"dollar{i}",pcels(R,f"gray{i}",R,**PIX),(c,c,c))
    for w in ("one","zero","zero2","k","from","a","pool-of"): s.word(w,"k-"+w,T[w],WT)
    for w,n in (("label-top",372),("label-bottom",390)): s.word(w,"k-"+w,T[w],tone(n,shape("k-"+w),T[w][str(n)]))
    s.write()
def retrace():
    box=(1046,494,222,78); reg("k-from",tmask(lb(402,box) if 0 else gw(402,box),box,6,blur=.3))
if __name__=="__main__":
    if "retrace" in sys.argv: retrace()
    import sys
    if "fit" in sys.argv: fits()
    build()
