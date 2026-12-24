"""Fit live text to source ink: size, tracking, weight, position, colour. usage: fit([(frame,(x,y,w,h),text,font,{opts})...])"""
import numpy as np,cv2,uharfbuzz as hb,functools
from track import C
L=np.array([.0722,.7152,.2126],np.float32)
F={'intert':('Inter.ttf','Inter VF'),'bot':('BotSans.otf','Bot Sans'),'inter':('Inter.ttf','Inter VF'),'roboto':('Roboto.ttf','Roboto VF'),'sf':('SFNS.ttf','SF VF'),'merri':('Merriweather.ttf','Merriweather VF'),'lato':('Lato-Regular.ttf','Lato'),'latob':('Lato-Bold.ttf','Lato'),'latok':('Lato-Black.ttf','Lato')}
FW={'lato':400,'latob':700,'latok':900}
@functools.lru_cache(None)
def face(n): return hb.Face(hb.Blob.from_file_path('assets/fonts/'+F[n][0]))
def shape(font,text,var,ls=0,feat=None):
    f=hb.Font(face(font));up=face(font).upem
    if var: f.set_variations(var)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(f,b,feat or ({'liga':False,'clig':False} if ls else {}))
    x=0;X0=Y0=1e9;X1=Y1=-1e9;area=0
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        P=hbpen();f.draw_glyph(i.codepoint,FUN,P)
        if P.p:
            q=np.array(P.p,float);X0=min(X0,x+p.x_offset+q[:,0].min());X1=max(X1,x+p.x_offset+q[:,0].max());Y0=min(Y0,q[:,1].min());Y1=max(Y1,q[:,1].max())
        area+=abs(P.a);x+=p.x_advance
    return X0/up,X1/up,Y0/up,Y1/up,area/up/up,len(b.glyph_infos)
class hbpen:
    def __init__(s): s.p=[];s.a=0;s.c=None
    def add(s,pts):
        for q in pts:
            s.a+=.5*(s.c[0]*q[1]-q[0]*s.c[1]);s.c=q;s.p.append(q)
def bz(c,*k):
    P=[c,*k];n=len(P)-1;out=[]
    for t in np.linspace(.1,1,10):
        q=[np.array(z,float) for z in P]
        while len(q)>1: q=[q[i]*(1-t)+q[i+1]*t for i in range(len(q)-1)]
        out.append(tuple(q[0]))
    return out
FUN=hb.DrawFuncs()
def _m(x,y,d): d.c=(x,y);d.s=(x,y);d.p.append((x,y))
FUN.set_move_to_func(_m);FUN.set_line_to_func(lambda x,y,d:d.add([(x,y)]))
FUN.set_quadratic_to_func(lambda a,b,x,y,d:d.add(bz(d.c,(a,b),(x,y))));FUN.set_cubic_to_func(lambda a,b,e,f,x,y,d:d.add(bz(d.c,(a,b),(e,f),(x,y))));FUN.set_close_path_func(lambda d:d.add([d.s]))
def ink(f,roi,bg=None,col=None):
    x,y,w,h=roi;im=C(f)[y:y+h,x:x+w];b=np.median(im.reshape(-1,3),0) if bg is None else np.array(bg[::-1],np.float32)
    D=im-b;m=np.abs(D@L);k=m>=np.sort(m.ravel())[-max(12,int(m.size*.004))]
    c=np.median(im[k],0) if col is None else np.array(col[::-1],np.float32)
    a=np.clip(((im-b)@L)/((c-b)@L),0,1);a[a<.06]=0
    r=a.max(1);q=a.max(0)
    def edge(v):
        i=np.where(v>.5)[0]
        if not len(i): return 0,0
        i0,i1=i[0],i[-1];lo=v[i0-1] if i0 else 0;hi=v[i1+1] if i1+1<len(v) else 0
        return i0-min(lo,1),i1+1+min(hi,1)
    x0,x1=edge(q);y0,y1=edge(r)
    return x+x0,x+x1,y+y0,y+y1,float(a.sum()),c[::-1],b[::-1]
def one(s):
    f,roi,text,font,*o=s;o=o[0] if o else {}
    x0,x1,y0,y1,A,c,b=ink(f,roi,o.get('bg'),o.get('col'))
    def solve(w):
        size=o.get('size') or 40
        for _ in range(4):
            var={}
            if font in('inter','intert','roboto','merri','sf'): var={'wght':w}
            if font=='sf': var['opsz']=min(max(size,17),96)
            if font=='intert': var['opsz']=14
            if font in('inter','merri'): var['opsz']=min(max(size,14),32) if font=='inter' else min(max(size,18),144)
            if font=='merri' and o.get('opsz'): var['opsz']=o['opsz']
            if font=='merri': var['wdth']=o.get('wdth',100)
            g=shape(font,text,var)
            if o.get('size'): break
            size=(y1-y0)/(g[3]-g[2])
        n=g[5];ls=((x1-x0)/size-(g[1]-g[0]))/max(1,n-1);return size,ls,g,var
    w=o.get('w')
    if font in('inter','intert','roboto','merri','sf') and not w:
        lo,hi=300 if font!='roboto' else 100,900
        for _ in range(9):
            w=(lo+hi)/2;size,ls,g,var=solve(w)
            if g[4]*size*size<A: lo=w
            else: hi=w
        w=round(w/10)*10
    w=w or FW.get(font,400);size,ls,g,var=solve(w)
    col='#%02x%02x%02x'%tuple(int(round(v)) for v in c)
    X=x0-g[0]*size;Yb=y1+g[2]*size
    r=dict(x=round(X,2),y=round(Yb,2),size=round(size,2),ls=round(ls*size,3),w=w,col=col,ratio=round(A/(g[4]*size*size),2))
    t=f'<text x="{r["x"]}" y="{r["y"]}" font-family="{F[font][1]}" font-size="{r["size"]}" font-weight="{w}" letter-spacing="{r["ls"]}" fill="{col}">{text.replace("&","&amp;")}</text>'
    return r,t
def fit(S):
    for s in S:
        r,t=one(s);print(t,'| ratio',r['ratio'],flush=True)
