from prof import *
from kit import *
import s09fit
G54=(54,54,54)
def pink(n,r=FULL): x,y,w,h=r; a=frame(n)[y:y+h,x:x+w]; return np.clip((a[...,0]-a[...,1])/197,0,1)
def dl(s,g,id,x0,y0,x1,y1,P,dash,ph,w=1.95,c=G54): s.el(id,"line",dict(x1=x0,y1=y0,x2=x1,y2=y1,stroke=c,stroke_width=w,stroke_dasharray=f"{dash} {round(P-dash,3)}",stroke_dashoffset=round(-ph,2)),to=g)
def dc(s,g,id,cx,cy,r,P,dash,ph,w=1.95,c=G54): s.el(id,"circle",dict(cx=cx,cy=cy,r=r,fill="none",stroke=c,stroke_width=w,stroke_dasharray=f"{dash} {round(P-dash,3)}",stroke_dashoffset=round(-ph,2)),to=g)
def lit(n,pn,w=6.):
    """lit stretches of a path, in arc length"""
    im=frame(n); S,_=strip(im.min(-1),pn,4); M,_=strip(im.max(-1),pn,4); on=M.max(1)>125; wh=S.max(1)>125; p=pn[0]; out=[]
    inside=(p[:,0]>-6)&(p[:,0]<1926)&(p[:,1]>-6)&(p[:,1]<1086); edge=(p[:,0]<=3)|(p[:,0]>=1917)|(p[:,1]<=3)|(p[:,1]>=1077); 
    i=0; N=len(on); st=np.where(edge|~inside,2,np.where(on,1,0))
    k=0
    while k<N:
        if st[k]!=1: k+=1; continue
        a=k
        while k<N and st[k]==1: k+=1
        if wh[a:k].mean()>.55 and (k-a)>8:
            b=k
            if a>0 and st[a-1]==2: a=max(0,a-60*4)   # runs off screen: continue the stroke past the edge
            if b<N and st[b]==2: b=min(N,b+60*4)
            out.append((a*.25,b*.25))
    m=[]
    for a,b in out:
        if m and a-m[-1][1]<26: m[-1]=(m[-1][0],b)
        else: m.append((a,b))
    return m
def reveal(s,g,id,kind,geo,X,w):
    tr={}; L=(abs(geo[4]-geo[3])*np.pi/180*geo[2]) if kind=="arc" else np.hypot(geo[2]-geo[0],geo[3]-geo[1])
    for n,x in X.items():
        pn=arc(geo[0]+x,*geo[1:]) if kind=="arc" else seg(geo[0]+x,geo[1],geo[2]+x,geo[3]); d=""
        for a,b in [q for q in lit(n,pn) if "tangent" not in id or q[1]-q[0]>45]:
            a=0 if a<8 else round(a); b=L if b>L-8 else min(L,round(b))
            if kind=="arc":
                q=lambda t:np.radians(geo[3]+(geo[4]-geo[3])*t/L); P=lambda t:f"{geo[0]+geo[2]*np.cos(q(t)):.2f} {geo[1]+geo[2]*np.sin(q(t)):.2f}"; m=(a+b)/2; f=int(geo[4]>geo[3])
                d+=f"M{P(a)}A{geo[2]} {geo[2]} 0 0 {f} {P(m)}A{geo[2]} {geo[2]} 0 0 {f} {P(b)}"
            else: P=lambda t:f"{geo[0]+(geo[2]-geo[0])*t/L:.2f} {geo[1]+(geo[3]-geo[1])*t/L:.2f}"; d+=f"M{P(a)}L{P(b)}"
        tr[n]=d or None
    print(id,len(set(tr.values())),"stages",[k for k,v in tr.items() if v][:1]); i=s.nid(id); s.cel[i]=s.keys(tr,str); s.put(s.tag("path",i,dict(d="M0 0",fill="none",stroke=(243,243,243),stroke_width=w),hidden=True),g)
def build():
    X={int(k):v for k,v in load("s09cam").items()}; T=load("s09"); T["run"].update({str(n):[T["by"][str(n)][0]-517.8,483.13,1.] for n in range(326,337)}); s=Scene("s09",288,339,(0,0,0),"are run by you: circle diagram")
    g=s.group("camera"); s.move[g.id]=s.keys({n:[x,0,1] for n,x in X.items()},lambda v:[num(float(a)) for a in v])
    P2=round(2*np.pi*453.69/72,3)
    dc(s,g,"ring1",-1333.2,538.87,454.2,P2,19.6,30); dl(s,g,"ring1-top",-1577,37.6,-1335,86,39.37,19.4,21.6-19.4+0); dl(s,g,"ring1-bottom",-1577,1048.8,-1335,1000.2,39.37,19.4,1.8)
    dc(s,g,"ring2",0,538.86,453.69,P2,19.7,30); dl(s,g,"ring2-axis",-1.6,0,-1.6,1080,40,19.7,10.2)
    dc(s,g,"ring3",1355,539.06,463.5,25.962,12.8,21.7); dl(s,g,"ring3-axis",1352,80,1352,1000,26.51,12.9,14.9)
    dl(s,g,"ring3-top",1355.7,75.9,1702.7,6,26.79,13.3,17.54); dl(s,g,"ring3-bottom",1355.7,1008.6,1702.7,1079.7,26.79,13.3,18.09)
    s.cels("arrows",cels("arrows",range(288,333)),GR)
    X1={n:x for n,x in X.items() if n<=305}
    s.el("half1","path",dict(d=f"M-1331.8 {539.19-453.82-2.9:.2f}V{539.19+453.82+2.9:.2f}",stroke=(243,243,243),stroke_width=6.5),to=g); reveal(s,g,"arc1","arc",(-1333.2,539.19,453.82,-90,90),X1,5.9)
    reveal(s,g,"axis2","line",(3.95,1080,3.95,0),X,7.5); reveal(s,g,"arc2-left","arc",(7.35,539.07,464.8,270,90),{n:x for n,x in X.items() if n>294},6); reveal(s,g,"arc2-right","arc",(.6,541.07,464.66,90,-90),{n:x for n,x in X.items() if n>314},6)
    reveal(s,g,"axis3","line",(1352.85,1005.2,1352.85,73),{n:x for n,x in X.items() if n>316},6)
    Y={n:x for n,x in X.items() if n>316}; reveal(s,g,"arc3-right","arc",(1355.3,539.11,463.15,-90,90),Y,6); reveal(s,g,"arc3-left","arc",(1355.3,539.11,463.15,90,270),Y,6)
    reveal(s,g,"tangent-top","line",(1355.3,76.95,2355.3,-123.05),Y,6); reveal(s,g,"tangent-bottom","line",(1355.3,1010.6,2355.3,1210.6),Y,6)
    g.close()
    for w in ("are","run","by","you"): s.word(w,"d-"+w,T[w],(243,240,238))
    s.cels("cross",cels("cross",range(326,340),f=pink),(254,57,118)); s.write()
    T=load("s07"); s=Scene("s07",236,237,(0,0,0),"finances"); g=s.group("camera"); s.move[g.id]=s.keys({236:[489.74,0,1],237:[498.96,0,1]},lambda v:v)
    k=dict(w=1.35,c=(50,50,50)); dc(s,g,"ring",0,539.25,301.61,26.317,12.9,19.87,**k); dl(s,g,"axis",.3,238,.3,841,26.257,12.95,19.02,**k)
    q=26.14; dl(s,g,"top",0,238.6,-520,134.6,q,12.6,round((np.hypot(489.74,98)-23.1-12.5)%q,2),**k); dl(s,g,"bottom",0,844.5,-520,948.5,q,12.7,round((np.hypot(489.74,98)-22.4-12.7)%q,2),**k)
    g.close(); s.word("finances","finances",T["finances"],(243,240,238)); s.write()
if __name__=="__main__": build()
