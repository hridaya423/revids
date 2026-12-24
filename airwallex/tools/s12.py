from lib import *
from kit import *
from lib import _open
import sys
RD=(251,55,0)
def L(n,r): x,y,w,h=r; return lum(n)[y:y+h,x:x+w]
def lines(n,r=FULL):
    v=L(n,r); m=(v>70).astype(np.uint8); o=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((1,70),np.uint8))|cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((70,1),np.uint8)); red=(frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2]]); o=o&(red[...,2]>60)
    fat=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),np.ones((13,13),np.uint8)); o=o*(1-fat)
    return np.where(o>0,np.clip(v/255,0,1),0)
def noline(n,r):
    v=L(n,r); return np.where(cv2.dilate((lines(n,r)>0).astype(np.uint8),np.ones((3,3)))>0,0,v)
def lv(p): return lambda n,r: np.clip(noline(n,r)/p,0,1)
def rest(n,r=FULL):
    """whatever the tracked logos leave over: small labels and cropped logos"""
    return np.clip(noline(n,r)/130,0,1)
def ink12(n,r): x,y,w,h=r; return 1-np.clip(frame(n)[y:y+h,x:x+w,0]/250,0,1)
F.update(l255=lv(250),l222=lv(222),l193=lv(193),l127=lv(127),lines=lines,ink12=ink12,smile=lambda n,r:np.clip((noline(n,r)-128)/60,0,1),rest=rest)
LOGOS=dict(visa=((285,215,200,75),"l222",222,range(482,540)),claude=((628,212,280,78),"l255",253,range(506,540)),metal=((1330,205,215,80),"l255",255,range(483,540)),coinbase=((285,560,250,55),"l255",249,range(489,540)),t0=((630,560,140,85),"l255",255,range(492,540)),aws=((994,218,150,64),"l127",127,range(507,540)),smile=((990,282,152,32),"l193",193,range(507,540)),base44=((975,558,265,75),"l255",255,range(501,540)))
def fits():
    J=[]
    for k,(box,f,_,fr) in LOGOS.items():
        d,lo,_=reg("lg-"+k,tmask(F[f](528,box),box,6,blur=.3)); o=dict(init=[float(lo[0]),float(lo[1])],mode="xy",margin=10,tol=.09)
        J+=[(k,range(528,540),"lg-"+k,f,o),(k,range(527,fr[0]-1,-1),"lg-"+k,f,o)]
    # Register button text
    for nm,box in (("register",(800,475,390,130)),("dot",(735,510,50,50))):
        d,lo,_=reg("rg-"+nm,tmask(ink12(545,box),box,6,blur=.3)); print(nm,lo)
    pool(J,"s12")
def red(n):
    a=frame(n); m=(a[...,0]>120)&(a[...,2]<70); m=_open(m,9); ys,xs=np.where(m)
    if not len(xs): return n,None
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; r=a[...,0]/251
    row=r[y0+4:y0+8].mean(0); col=np.median(r[:,x0+4:x0+12],1); return n,[float(x0+1-row[x0-1:x0+1].sum()),float(y0+1-col[y0-1:y0+1].sum()),float(x1-1+row[x1-1:x1+1].sum()),float(y1-1+col[y1-1:y1+1].sum())]
def rtext(a):
    n,b,g=a; d=shape("rg-register"); hi=bbox(d)[1]; best=(9,None); X=[int(b[0])+1,int(b[1])+1,int(b[2])-1,int(b[3])-1]; r=(X[0],X[1],X[2]-X[0],X[3]-X[1])
    for x in g:
        q,e=fit(ink12(n,r),d,[x,b[1]+38],r,"xy",pyr=(6,2,0)); best=min(best,(e,[float(q[0]),float(q[1])]),key=lambda t:t[0])
    return n,best
def build():
    from concurrent.futures import ProcessPoolExecutor
    T=load("s12"); s=Scene("s12",482,554,(0,0,0),"Partner cards and Register by Oct 23"); ALL=range(482,555)
    s.cels("cards",pcels(range(482,540),"lines",up=3,blur=.12,alphamax=0,opt=.1,turd=6),(255,255,255))
    for k,(box,f,c,fr) in LOGOS.items(): s.word("logo-"+k,"lg-"+k,{n:v for n,v in T[k].items() if int(n) in fr},(c,c,c))
    # anything not covered by a tracked logo
    global REST
    REST={}
    for n in ALL:
        boxes=[]
        for k,(box,f,c,fr) in LOGOS.items():
            if n in fr and T[k].get(str(n)): x,y=T[k][str(n)][:2]; hi=bbox(shape("lg-"+k))[1]; boxes.append((int(x)-3,int(y)-3,int(x+hi[0])+4,int(y+hi[1])+4))
        REST[n]=boxes
    def part(f): 
        def g(n,r):
            m=f(n,r).copy()
            for a,b,c,d in REST[n]: m[max(0,b-r[1]):max(0,d-r[1]),max(0,a-r[0]):max(0,c-r[0])]=0
            a=frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2]]; q=cv2.dilate(((a[...,0]>60)&(a[...,2]<40)).astype(np.uint8),np.ones((5,5)))>0; m[q]=0; return m
        return g
    F.update(p1=part(F["rest"]),p2=part(lambda n,r:np.clip((noline(n,r)-150)/60,0,1)),p3=part(lambda n,r:np.clip((noline(n,r)-205)/45,0,1)))
    s.cels("labels",pcels(ALL,"p1",threads=True,up=3,turd=3,opt=2),(130,130,130)); s.cels("logo-parts-light",pcels(range(482,540),"p2",threads=True,up=4,turd=20),(193,193,193)); s.cels("logo-parts-white",pcels(range(482,540),"p3",threads=True,up=4,turd=20),(255,255,255))
    with ProcessPoolExecutor(8) as ex:
        B={n:b for n,b in ex.map(red,ALL) if b}; print({n:np.round(b,1).tolist() for n,b in B.items() if n in(513,520,539,540,545,552,553,554)})
        D=bbox(shape("rg-register"))[1]; R=dict(ex.map(rtext,[(n,b,[b[0]+41]+([b[0]+110] if n>=540 else [])) for n,b in B.items() if n<553]))
    print("text",{n:(round(e,3),np.round(p,1).tolist()) for n,(e,p) in R.items() if e>.08 or n in (513,530,545)})
    s.rect("button",{n:[b[0],b[1],b[2]-b[0],b[3]-b[1]] for n,b in B.items()},RD); c=s.clip("button-clip",{n:[b[0],b[1],b[2]-b[0],b[3]-b[1]] for n,b in B.items()})
    g=s.group("button-text",clip_path=c); s.word("register","rg-register",{n:[*p,1] for n,(e,p) in R.items()},(0,0,0),to=g); g.close()
    F["blk"]=lambda n,r:np.where(cv2.erode(np.pad((np.ones((r[3],r[2]))).astype(np.uint8),1),np.ones((3,3)))[1:-1,1:-1]>0,ink12(n,r),0)
    s.cels("button-dot",pcels(range(540,553),"blk",threads=True,rois={n:(int(B[n][0])+4,int(B[n][1])+4,84,int(B[n][3]-B[n][1])-8) for n in range(540,553)},up=4,turd=20),(0,0,0))
    s.cels("by-date",pcels(range(553,555),"blk",threads=True,rois={n:(int(B[n][0])+2,int(B[n][1])+2,int(B[n][2]-B[n][0])-4,int(B[n][3]-B[n][1])-4) for n in (553,554)},up=4,turd=20),(0,0,0))
    s.el("divider","rect",dict(x=888.6,y=464,width=1,height=151,fill=(205,45,0)),show=range(553,555)); s.write()
if __name__=="__main__":
    if "fit" in sys.argv: fits()
    build()
