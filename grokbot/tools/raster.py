"""fit live text by rasterising the outlines and minimising the pixel difference: size, x, y, tracking, weight for a set of optical sizes"""
import sys;sys.path.insert(0,'tools')
import numpy as np,cv2,uharfbuzz as hb
from scipy.optimize import least_squares
from fit import face,FUN,hbpen,L,F
from track import C
def ras(font,text,var,size,x,y,ls,shape,q=4):
    f=hb.Font(face(font));up=face(font).upem;f.set_variations(var) if var else None
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(f,b,{'liga':False,'clig':False,'calt':False});im=np.zeros((shape[0]*q,shape[1]*q),np.uint8);X=x;P=[];k=size/up
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        pen=Pen();f.draw_glyph(i.codepoint,FUN,pen);pen.end()
        for c in pen.cs: P.append(np.round((np.array(c)*[k,-k]+[X+p.x_offset*k,y])*q*16-8).astype(np.int32))
        X+=p.x_advance*k+ls
    nz=np.zeros(im.shape,np.uint8)
    pos=[p for p in P if area(p)*(1 if area(max(P,key=lambda z:abs(area(z))))>0 else -1)>0];neg=[p for p in P if p.tolist() not in [z.tolist() for z in pos]] if 0 else [p for p in P if area(p)*(1 if area(max(P,key=lambda z:abs(area(z))))>0 else -1)<=0]
    for p in pos: cv2.fillPoly(nz,[p.reshape(-1,1,2)],1,shift=4)
    for p in neg: cv2.fillPoly(nz,[p.reshape(-1,1,2)],0,shift=4)
    return cv2.resize(nz.astype(np.float32),(shape[1],shape[0]),interpolation=cv2.INTER_AREA)
def area(p): p=p.astype(float);return (p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)).sum()
class Pen(hbpen):
    def __init__(s): super().__init__();s.cs=[];s._k=0
    def add(s,pts):
        if s.c!=getattr(s,'last',None): s.end();s.cur=[s.c]
        s.cur+=pts;super().add(pts);s.last=s.c
    def end(s):
        if getattr(s,'cur',None) and len(s.cur)>2: s.cs.append(s.cur)
        s.cur=None;s.last=None
def go(f,roi,text,font,bg,col,opszs=(None,),w0=500,size0=58,fixed=None,tag='opsz'):
    x,y,w,h=roi;im=C(f)[y:y+h,x:x+w]@L;b=np.array(bg[::-1])@L;c=np.array(col[::-1])@L;a=np.clip((im-b)/(c-b),0,1.1);out=[]
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.9);xs=np.where(a.max(0)>.5)[0];ys=np.where(a.max(1)>.5)[0]
    for o in opszs:
        def r(u):
            p=P0+(u-1)*SC
            v={'wght':p[4]*100};
            if o is not None: v['opsz']=o
            return (cv2.GaussianBlur(ras(font,text,v,p[2],p[0],p[1],p[3],a.shape),(0,0),.9)-a).ravel()
        best=None
        for s in (size0,size0*1.04):
            T=ras(font,text,{'wght':w0,**({'opsz':o} if o else {})},s,5,a.shape[0]*.7,0,(a.shape[0],a.shape[1]+400));tx=np.where(T.max(0)>.5)[0];P0=np.array([xs[0]-tx[0]+5,ys[-1]-(12 if any(q in text for q in 'gjpqy,') else 0),s,((xs[-1]-xs[0])-(tx[-1]-tx[0]))/max(1,len(text)-1),w0/100]);SC=np.array([1,1,.6,.12,.4])
            z=least_squares(r,np.ones(5),diff_step=.2,max_nfev=30);z.p=P0+(z.x-1)*SC
            if best is None or z.cost<best.cost: best=z
        p=best.p;out.append((best.cost,o,p));print(f"{f} {text!r} {font} opsz {o}: cost {best.cost:.1f} x {p[0]+x:.2f} y {p[1]+y:.2f} size {p[2]:.2f} ls {p[3]:.3f} w {p[4]*100:.0f}",flush=True)
    return min(out,key=lambda q:q[0])
if __name__=='__main__':
    W=(254,254,254);K=(26,26,26)
    j=int(sys.argv[1]);G=(97,97,97);g=(240,240,240);n=(111,111,111);bl=(30,98,152)
    X=[(2012,(530,503,860,75),'You, Launch Bot, Research Bot,',W,K,500,60.1),(2012,(496,580,928,72),'Copy Bot, Deck Bot and 45 others',W,K,500,60.1),(2012,(562,650,800,75),'reacted with :grok-bot-heart:',W,G,420,60.1),
    (2003,(588,503,745,75),'You, Launch Bot, Copy Bot,',W,K,500,60.1),(2003,(588,578,385,60),'and 43 others',W,K,500,60.1),(2003,(980,578,350,60),'reacted with',W,G,420,60.1),(2003,(738,650,445,72),':grok-bot-heart:',W,G,420,60.1),
    (1968,(1306,896,90,62),'43',(232,245,252),bl,580,55.6),(1983,(478,898,72,60),'16',g,n,530,55.6),(1983,(756,900,72,60),'18',g,n,530,55.6),(1983,(1275,900,72,60),'19',g,n,530,55.6),(2012,(424,898,80,60),'22',g,n,530,55.6)][j]
    go(*X[:3],'sf',X[3],X[4],(22,),X[5],X[6])
