from s14fit import *
from kit import *
import s12
from s13 import rules, lines_dash
GN=(1,229,147); W=(255,255,255)
def edges(n):
    a=frame(n); g=np.clip(a[...,1]/229,0,1); f=(a[...,1]>200)&(a[...,2]>100); ys=np.where(f.mean(1)>.02)[0]; xs=np.where(f.mean(0)>.02)[0]
    if not len(ys): return n,None
    x0,x1,y0,y1=[int(v) for v in (xs[0],xs[-1],ys[0],ys[-1])]; out=[]; d=""
    H=a[y1-14:y1-10].mean(0); V=a[:,x0+10:x0+16].mean(1)
    def side(L,i,s):
        N=len(L); 
        if (s>0 and i==0) or (s<0 and i==N-1): return (-4 if s>0 else N+4), None
        j=i-s; e=0
        while 0<=j<N and abs(j-i)<4 and L[j][1]>8: e+=min(1,L[j][1]/229); j-=s
        E=i-e if s>0 else i+1+e; k=[i+s*q for q in range(-2,7) if 0<=i+s*q<N]; w=np.array([max(0,L[q][0]-12) for q in k]); t=w.sum()/205
        return float(E),(float((w*np.array(k)).sum()/w.sum()+.5),float(min(t,2.2))) if t>.4 else None
    l,bl=side(H,x0,1); r,br=side(H,x1,-1); t,bt=side(V,y0,1); b,bb=side(V,y1,-1)
    for q in (bl,br):
        if q: d+=f"M{q[0]-q[1]/2:.2f} {t:.2f}h{q[1]:.2f}V{b:.2f}h{-q[1]:.2f}z"
    for q in (bt,bb):
        if q: d+=f"M{l:.2f} {q[0]-q[1]/2:.2f}H{r:.2f}v{q[1]:.2f}H{l:.2f}z"
    return n,([l,t,r-l,b-t],d or None)
def dash14(n):
    a=frame(n); L=lum(n).copy(); g=cv2.dilate(((a[...,1]>120)).astype(np.uint8),np.ones((7,7)))>0; L[g]=0; return n,dashed(L),dashed(L.T.copy())
def boxes(n):
    a=frame(n)[...,0]; m=a>150; m[:100]=m[980:]=False; ys=np.where(m.sum(1)>8)[0]
    if not len(ys): return n,[]
    y=ys[0]+4; C=a[y:ys[-1]-3].max(0) if n>675 else a[y]; hi=np.median(C[C>150]); c=np.clip(C/hi,0,1); R=[]
    for i in np.where(c>.9)[0]:
        if R and i-R[-1][1]==1: R[-1][1]=i
        else: R.append([i,i])
    out=[]
    for i,j in R:
        if j-i<8: continue
        l=i-(c[i-1] if c[i-1]>.05 else 0) if n>675 or i<800 else i; r=j+1+(c[j+1] if c[j+1]>.05 else 0) if n>675 or j>1000 else j+1
        D=np.clip(a[:,i+3]/hi,0,1); q=np.where((D>.9)&(np.abs(np.arange(1080)-540)<200))[0]; t=q[0]-(D[q[0]-1]); b=q[-1]+1+D[q[-1]+1]; out.append(([float(l),float(t),float(r-l),float(b-t)],tuple(np.median(frame(n)[int(t)+2:int(t)+6,i+2:j-1].reshape(-1,3),0).astype(int).tolist())))
    return n,out
def s14():
    s=Scene("s14",620,657,(0,0,0),"Introducing T:0: the cell opens to full frame"); A=range(620,658)
    ok=lambda L:[d for d in L if d["lvl"]>8]
    P14=EX(dash14,A); grid(s,"dash-row",{n:ok(h) for n,h,_ in P14 if ok(h)},0,color=(60,60,60),level=60,minlen=2); grid(s,"dash-col",{n:ok(v) for n,_,v in P14 if ok(v)},1,color=(60,60,60),level=60,minlen=2)
    E=dict(EX(edges,A)); box={n:v[0] for n,v in E.items() if v}; s.rect("panel",box,GN)
    c=s.clip("panel-clip",box); g=s.group("title",clip_path=c); G=dict(to=g); one=lambda k,a,b:{int(n):v for n,v in T[k].items() if a<=int(n)<=b}
    s.cels("panel-border",{n:v[1] for n,v in E.items() if v},(214,255,238))
    z=one("zero",620,657); L=[]
    fl={n:tone(n,shape("t0-0"),p,GN) if n<644 else (0,0,0) for n,p in z.items()}; print(fl)
    s.word("zero","t0-0",z,(0,0,0),fills=fl,**G)
    s.word("T","t0-T",one("T",620,657),(0,0,0),**G); s.word("dot-top","t0-dot",one("dot0",620,657),(0,0,0),**G); s.word("dot-bottom","t0-dot",one("dot1",620,657),(0,0,0),**G); s.word("introducing","t0-intro",one("intro",620,657),(0,0,0),**G)
    g.close(); s.write()
def s15():
    s=Scene("s15",658,674,(255,255,255),"T:0 on white with brush doodles"); one=lambda k:{int(n):v for n,v in T[k].items() if 658<=int(n)<=674}
    for i,k,d in (("T","T","t0-T"),("dot-top","dot0","t0-dot"),("dot-bottom","dot1","t0-dot"),("zero","zero","t0-0")): s.word(i,d,one(k),(0,0,0))
    s.cels("doodles",pcels(range(658,675),"doodle",up=4,blur=.3),(1,232,146)); s.write()
def px(n,r): return np.where(np.arange(r[3])[:,None]+r[1]<100,0,np.where(np.arange(r[3])[:,None]+r[1]>980,0,lum1(n,r)))
def pix(n,r):
    c=lum1(n,r); f=flat(n,r); return np.where(f,0,c)
def flat(n,r):
    c=(lum1(n,r)*250); m=((c>22)&(c<232)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); return m>0
def gr(a,b):
    def f(n,r): c=lum1(n,r)*250; return np.where(flat(n,r)&(c>=a)&(c<b),1.,0.)
    return f
g1,g2,g3,g4=gr(22,60),gr(60,110),gr(110,170),gr(170,232)
F.update(px=px,pix=pix,g1=g1,g2=g2,g3=g3,g4=g4,doodle=doodle)
def s16():
    s=Scene("s16",675,733,(0,0,0),"by Oct 23, then the AEH mark"); B=dict(EX(boxes,range(675,693))); print(B)
    for i,(nm,w) in enumerate((("by","oct-by"),("oct","oct-23"))):
        tr={n:list(v[i][0]) for n,v in B.items() if len(v)>1}
        if nm=="by": tr[675][2]=885-tr[675][0]
        s.rect("box-"+nm,tr,None); s.attr[f"s16-box-{nm}"]["fill"]=s.keys({n:v[i][1] for n,v in B.items() if len(v)>1},rgb)
        if nm=="by": tr[675][2]=885-tr[675][0]
        c=s.clip("clip-"+nm,tr); g=s.group("in-"+nm,clip_path=c); K={int(n):v for n,v in T[nm].items() if n in T[nm]}
        s.word(nm,w,K,(0,0,0),to=g,fills={n:tone(n,shape("oct-by"),T["by"][str(n)],np.array(B[n][0][1])) if n>687 else (0,0,0) for n,p in K.items()}); g.close()
    s.rect("divider",{675:[SEAM,DV[0],1,DV[1]]},(177,19,0))
    s.cels("pixels",pcels(range(693,734),"px",**{k:v for k,v in PIX.items() if k!="up"},up=4),W)
    for k,q in (("signtop","sign-top"),("signbot","sign-bot")): s.word(k,q,{int(n):v for n,v in T[k].items() if int(n)<705},tone(680,shape(q),T[k]["680"],0))
    s.write()
SEAM=885
DV=(464,150)
def s17():
    s=Scene("s17",734,804,(0,0,0),"Airwallex mark and wordmark"); R=range(734,755)
    for nm,c in (("g1",40),("g2",85),("g3",140),("g4",200)): s.cels("grey-"+nm,pcels(R,nm,up=3,blur=.12,alphamax=0,opt=.1,turd=3),(c,c,c))
    s.cels("pixels",pcels(R,"pix",**PIX),W); s.word("mark","mark",T["mark"],W); s.word("wordmark","wordmark",T["wordmark"],W); s.write()
def EX(f,A):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex: return list(ex.map(f,A))
if __name__=="__main__":
    import sys; T=load("s14"); a,b=T["T"],T["zero"]
    for n in ("637","638"):
        a[n]=[a["639"][0]-62,*a["639"][1:]]; r=frame(int(n))[520:600,:,0]; h=np.where(np.median(r,0)>60)[0]; h=[int(x) for x in h if 1000<x<1500]; b[n]=[h[0]+.0-(1161.2-1161.18),*b["639"][1:]]; print(n,h[0],h[-1])
    B=dict(boxes(n) for n in (687,689,690,691))
    for i,k in ((0,"by"),(1,"oct")):
        X=lambda n:B[n][i][0][0]+B[n][i][0][2]/2
        for n in (689,690,691): v=T[k]["687"]; print(k,n,T[k][str(n)],[v[0]+X(n)-X(687),v[1],1.]); 
    for k in sys.argv[1:] or ["s14","s15","s16","s17"]: globals()[k]()
