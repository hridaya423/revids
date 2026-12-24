from lib import *
from lib import _open
from kit import *
from tl import clean
import s12, sys, re
G=(110,110,110)
def I(n,r): x,y,w,h=r; return frame(n)[y:y+h,x:x+w]
def wht(n,r): return np.clip((I(n,r).min(-1))/243,0,1)
F.update(wht=wht)
def dl(im,w): return cv2.dilate(im.astype(np.uint8),np.ones((w,w)))>0
def rules(n,r=FULL):
    """solid white table rules"""
    a=I(n,r); v=a.min(-1)*(np.ptp(a,axis=-1)<45); m=(v>75).astype(np.uint8); o=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((1,45),np.uint8))|cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((45,1),np.uint8))
    fat=dl(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((8,8),np.uint8)),11); return np.where((o>0)&~fat,np.clip(v/250,0,1),0)
def hand_white(n,r):
    a=I(n,r); return np.clip((a.min(-1)-60)/190,0,1)
F.update(rules=rules,hand_white=hand_white)
CO=[(534,813),(813,1089),(1089,1373)]
def geo(n):
    """header top and column lines"""
    a=frame(n)
    if n>=605: t=416.9
    else:
        L=a.min(-1)[380:480,600:760]; row=L.mean(1); k=np.where(row>100)[0]; t=380+float((row[k[0]:k[0]+3]*np.arange(k[0],k[0]+3)).sum()/row[k[0]:k[0]+3].sum())+.5 if len(k) else 416.9
    return t
def cells(n):
    a=frame(n); t=geo(n); out={}; pk=(a[...,0]>235)&(a[...,2]>95)&(a[...,2]<235)&(a[...,0]-a[...,1]>38); pk=_open(pk,5); ys,xs=np.where(pk)
    if not len(ys): return n,out
    X0,X1,Y0,Y1=xs.min(),xs.max(),ys.min(),ys.max()
    for r in range(1,7):
        for c,(x0,x1) in enumerate(CO):
            y0=t+98.9*r; y1=y0+98.9; cx,cy=(x0+x1)/2,(y0+y1)/2; lo,hi=max(x0,X0)+0,min(x1,X1); lt,hb=max(y0,Y0),min(y1,Y1)
            if hi-lo<4 or hb-lt<4: continue
            sx=int(np.clip(cx-92,lo+2,hi-2)); sy=int(np.clip(cy+(28 if (r,c)==(5,1) and n<=596 else -28),lt+2,hb-2)); C=np.median(a[sy-1:sy+2,sx-1:sx+2].reshape(-1,3),0)
            if C[0]<200 or C[0]-C[1]<38: continue
            hz=np.abs(a[sy]-C).max(-1)<22; vt=np.abs(a[:,sx]-C).max(-1)<22; l=sx
            while l>0 and hz[l-1] and l>x0-6: l-=1
            q=sx+1
            while q<1920 and hz[q] and q<x1+6: q+=1
            u=sy
            while u>0 and vt[u-1] and u>y0-6: u-=1
            b=sy+1
            while b<1080 and vt[b] and b<y1+6: b+=1
            if c==1 and n<=600 and r>3 and 975<q<1075 and x1-q>6 and (x1-q)-(l-x0)>4: q=int(round(x1-(l-x0)))
            e=np.median(np.concatenate([a[u:b,max(0,l-1)],a[u:b,min(1919,q)]]),0) if b>u else C
            
            if n>=616: e=C*.8
            box=a[max(0,int(cy-14)):min(1080,int(cy+15)),int(cx-30):int(cx+31)]; out[(r,c)]=([l,u,q-l,b-u],tuple(C.round().astype(int).tolist()),tuple(e.round().astype(int).tolist()),(cx,cy))
    return n,out
def words():
    J=[]
    for nm,n,box,a,b in (("by",575,(625,55,245,245),555,576),("hand",575,(880,115,500,225),555,579)):
        d,lo,_=reg("h-"+nm,tmask(wht(n,box),box,4,blur=.3)); print(nm,lo); o=dict(init=[float(lo[0]),float(lo[1]),1.],margin=8,tol=.12); J+=[(nm,range(n,b+1),"h-"+nm,"wht",o),(nm,range(n-1,a-1,-1),"h-"+nm,"wht",o)]
    box=(985,905,90,70); a=I(590,box); w=cv2.morphologyEx((a.min(-1)>200).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); k,lab,st,_=cv2.connectedComponentsWithStats(w); i=1+st[1:,4].argmax(); m=dl(lab==i,3)
    d,lo,_=reg("cursor",tmask(np.where(m,hand_white(590,box),0),box,6,blur=.3)); o=dict(init=[float(lo[0]),float(lo[1]),1.],margin=5,tol=.2,scales=[.8,1])
    dk=np.clip((190-a.max(-1))/160,0,1); dk=np.where(dl(lab==i,9),np.maximum(dk,0),0); e=tmask(np.where(cv2.morphologyEx(((dk>.4)|(lab==i)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0,1.,dk),box,6,blur=.3)
    S=load("shapes"); S["cursor-back"]=shift(e,-lo[0],-lo[1]); save("shapes",S)
    F["cur"]=cur; J+=[("cursor",range(590,601),"cursor","cur",o),("cursor",range(589,554,-1),"cursor","cur",o)]
    pool(J,"s13")
def cur(n,r):
    c=hand_white(n,r); return np.where(rules(n,r)>.2,0,c)
F["cur"]=cur
def chipfull(n,r=FULL):
    g=green(n,r); m=_open(g>.6,15); return cv2.morphologyEx(np.where(dl(m,3),g,0),cv2.MORPH_CLOSE,np.ones((45,45),np.uint8))
def chip(n,r=FULL):
    g=green(n,r); m=_open(g>.6,9); return np.where(dl(m,41),g,0)
def bars(n):
    a=frame(n); a=a.min(-1).astype(float)*(np.ptp(a,axis=-1)<60); R=rules(n); d=""
    for ax in (0,1):
        A=a if ax==0 else a.T; M=R if ax==0 else R.T; o=cv2.morphologyEx((M>.25).astype(np.uint8),cv2.MORPH_OPEN,np.ones((1,24),np.uint8)); k,lab,st,_=cv2.connectedComponentsWithStats(o,connectivity=8)
        for i in range(1,k):
            x,y,w,h,ar=st[i]
            if h>4 or w<24: continue
            y0,y1=max(0,y-1),min(A.shape[0],y+h+1); p=np.median(A[y0:y1,x+2:x+w-2],1); p=np.where(p>25,p,0); t=min(p.sum()/250,2.2)
            if p.max()<90: continue
            c=(p*np.arange(y0,y1)).sum()/p.sum()+.5; X,Y,W,H=(x,c-t/2,w,t) if ax==0 else (c-t/2,x,t,w); d+=f"M{X:.2f} {Y:.2f}h{W:.2f}v{H:.2f}h{-W:.2f}z"
    return n,d or None
def lines_dash(n):
    L=clean(n); L[rules(n)>.15]=0; a=frame(n); L[dl(np.ptp(a,axis=-1)>30,7)]=0; L[L>130]=0; return n,dashed(L),dashed(L.T.copy())
F.update(chipfull=chipfull,chip=chip)
def rot(d,v):
    x,y,t=v; c,q=np.cos(t),np.sin(t)
    def f(m):
        if not m[2].strip(): return m[1]
        P=np.array(m[2].split(),float).reshape(-1,2)-[19,21]; P=np.c_[P[:,0]*c-P[:,1]*q+x,P[:,0]*q+P[:,1]*c+y]; return m[1]+" ".join(f"{z:.2f}" for z in P.ravel())
    return re.sub(r"([MLCZz])([^MLCZz]*)",f,d)
def turn():
    from scipy.optimize import minimize
    out={}; p=[1005.3+19,926.5+21,0.]
    G0={591:(1025,948),592:(1025,950),593:(1025,949),594:(1025,948),595:(1027,955),596:(1030,965),597:(1030,972),598:(1036,996),599:(1053,1044),600:(1053,1044)}
    for n in range(591,601):
        gx,gy=G0[n]; r=(gx-45,gy-45,90,90); a=cv2.copyMakeBorder(frame(n),0,120,0,0,cv2.BORDER_REPLICATE)[r[1]:r[1]+90,r[0]:r[0]+90]; tgt=np.clip((a[...,1]-215)/40,0,1); dk=np.clip((150-a[...,0])/120,0,1); best=None
        def cost(v):
            w=raster(rot(shape("cursor"),v),np.array([[1,0,0],[0,1,0]],float),r); b=raster(rot(shape("cursor-back"),v),np.array([[1,0,0],[0,1,0]],float),r); ring=np.clip(b-w,0,1); return ((w-tgt)**2*(b>.05)).sum()+((ring-dk)**2*(b>.05)).sum()*.5
        for th in (p[2],p[2]-.1,p[2]-.25):
            for dx in (-3,3):
                m=minimize(cost,[gx+dx,gy,th],method="Nelder-Mead",options=dict(initial_simplex=[[gx+dx,gy,th],[gx+dx+5,gy,th],[gx+dx,gy+5,th],[gx+dx,gy,th-.12]],maxiter=120))
                if best is None or m.fun<best.fun: best=m
        out[n]=best.x.tolist(); p=out[n]; print(n,np.round(p,2),round(best.fun,1))
    return out
def build():
    if "fit" in sys.argv: save("s13turn",turn())
    TURN={int(k):v for k,v in load("s13turn").items()}
    from concurrent.futures import ProcessPoolExecutor
    T=load("s13"); s=Scene("s13",555,619,(0,0,0),"thing by hand: the spreadsheet table"); ALL=range(555,620)
    with ProcessPoolExecutor(8) as ex: P=list(ex.map(lines_dash,ALL)); C=dict(ex.map(cells,range(580,620))); B=list(ex.map(bars,ALL))
    ok=lambda L:[d for d in L if d["lvl"]>45]
    hz=lambda n,L:[d for d in ok(L) if not(n<592 and (635<d["y"]<690 or 540<d["y"]<585)) and not(n<=579 and 440<d["y"]<475)]
    grid(s,"dash-row",{n:hz(n,h) for n,h,_ in P if hz(n,h)},0,color=G,level=110,minlen=2); grid(s,"dash-col",{n:ok(v) for n,_,v in P if ok(v)},1,color=G,level=110,minlen=2)
    TXT=[]; U={}
    for n in range(602,620):
        q=[v[0] for v in C[n].values()]
        if q: x0,y0,x1,y1=min(v[0] for v in q),min(v[1] for v in q),max(v[0]+v[2] for v in q),max(v[1]+v[3] for v in q); U[n]=[x0,y0,x1-x0,y1-y0]
    s.rect("cell-seams",U,(196,84,116)); print({n:U[n] for n in U if n>615})
    box=(int(951-34),int(0),68,34)
    t=geo(604); cy=t+98.9*4.5; b=(916,int(cy-17),74,36); a=I(604,b); bg=np.array([254,57,120.]); m=np.clip((bg[0]-a[...,0])/215,0,1); d,lo,hi=reg("hash",tmask(m,b,6,blur=.3)); ctr=[27.,12.6]; print("hash",lo,hi)
    for r in range(1,7):
        for c in range(3):
            q={n:v[(r,c)] for n,v in C.items() if (r,c) in v}
            if not q: continue
            i=f"r{r}c{c}"; s.rect("cell-"+i,{n:[v[0][0]-.5,v[0][1]-.5,v[0][2]+1,v[0][3]+1] for n,v in q.items()},None,stroke_width=1); s.attr["s13-cell-"+i]["fill"]=s.keys({n:v[1] for n,v in q.items()},rgb); s.attr["s13-cell-"+i]["stroke"]=s.keys({n:v[2] for n,v in q.items()},rgb)
            K={};fl={}
            for n,v in q.items():
                cx,cy=v[3]; X0,Y0,W,H=v[0]; x0,x1,y0,y1=int(cx-40),int(cx+41),int(max(cy-24,Y0+3)),int(min(cy+36,Y0+H-3))
                if y1-y0<30 or x0<X0+2 or x1>X0+W-2: continue
                m=np.abs(frame(n)[y0:y1,x0:x1]-np.array(v[1])).max(-1); pk=np.percentile(m,99.5)
                if pk<9: continue
                m=np.where(m>.3*pk,m,0); 
                ys,xs=np.where(m>.5*pk); w=xs.max()-xs.min()+1
                if w<30 or w>62: continue
                k=w/54; px=(m*np.arange(m.shape[1])).sum()/m.sum()+x0+.5; py=(m*np.arange(m.shape[0])[:,None]).sum()/m.sum()+y0+.5
                K[n]=[px-ctr[0]*k,py-ctr[1]*k,k]; px12=frame(n)[y0:y1,x0:x1].reshape(-1,3)[np.argsort(-m.ravel())[:12]]; fl[n]=tuple(np.median(px12,0).round().astype(int).tolist())
            for n in K:
                rr,mk=core(n,d,K[n]); A=I(n,rr)-np.array(q[n][1]); fl[n]=tuple(np.clip(np.array(q[n][1])+(A*mk[...,None]).sum((0,1))/(mk*mk).sum()*1.04,0,255).round().astype(int).tolist())
            if K: TXT.append((i,K,fl))
    for i,K,fl in TXT: s.word("hash-"+i,"hash",K,(0,0,0),fills=fl)
    s.rect("last-frame",{616:[747,726.9,412,229],619:[813.7,830.2,276.4,99]},"none",stroke="#ececec",stroke_width=1.7)
    s.cels("table-rules",dict(B),(250,250,250))
    s.cels("chip-back",pcels(range(555,580),"chipfull",up=3,blur=.2),(0,0,0)); s.cels("chip",pcels(range(555,580),"chip",up=4,blur=.25),(1,229,147))
    for w in ("by","hand"): s.word(w,"h-"+w,T[w],(243,240,238))
    BX={n:[(T[k][str(n)],bbox(shape(q))[1]) for k,q in (("by","h-by"),("hand","h-hand"),("cursor","cursor")) if T[k].get(str(n)) and not (k=="cursor" and n>590)] for n in ALL}
    def left(n,r):
        m=np.where(dl(rules(n,r)>.1,3),0,wht(n,r)); m[dl(np.ptp(I(n,r),axis=-1)>30,9)]=0; m[m<.3]*=.5
        for p,hi in BX[n]: x,y=int(p[0]-4-r[0]),int(p[1]-4-r[1]); m[max(0,y):max(0,int(y+hi[1]*p[2]+9)),max(0,x):max(0,int(x+hi[0]*p[2]+9))]=0
        if n>580: m[max(0,int(geo(n)+97-r[1])):]=0
        return m
    F["left"]=left; s.cels("letters",pcels(ALL,"left",threads=True,up=3,turd=12),(243,241,240))
    for nm,col in (("cursor-back",(28,28,28)),("cursor",(255,255,255))):
        s.word(nm,nm,{k:v for k,v in T["cursor"].items() if int(k)<=590},col); s.cels(nm+"-turn",{n:rot(shape(nm),v) for n,v in TURN.items()},col)
    s.write()
if __name__=="__main__":
    if "fit" in sys.argv: words()
    build()
