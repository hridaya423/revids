import sys,json;sys.path.insert(0,'tools')
import numpy as np
from co1 import at,row,col,cross
from track import Y
out={'B':{},'D':{},'E':{}}
for f in range(1904,1954):
    s,x,y=at('C',f);a=lambda u:int(round(s*u+x));b=lambda u:int(round(s*u+y))
    # B right edge on C: rows b(100)..b(400), between a(420) and a(900)
    x0=max(0,a(402));r=row(f,b(80),b(330),max(0,a(300)),a(1100),rise=False) if a(1100)>5 else None
    lo=max(0,a(405));bt=None
    if r and r-6>lo+12: bt=col(f,lo+3,int(r)-6,b(330),b(700),rise=False)
    # D top / left on page
    l=a(397.7)-6
    d=None
    if l>30: 
        p=Y(f)[840:940,:l].mean(1);d0=cross(p[:],840) if p.min()<252 else None
        q=Y(f)[int(d0)+8:1080,:l].min(0) if d0 else None
        q2=np.where(Y(f)[int(d0)+8:1080,:l].mean(0)<248)[0] if d0 else []
        d=(d0,int(q2[0]) if len(q2) else None)
    out['B'][f]=(r,bt);out['D'][f]=d
for f in range(1911,1986):
    s,x,y=at('C',f) if f<1956 else (1,-9999,0);cr=s*1477.3+x
    # E bottom/right
    if f<1938:
        l=max(0,int(cr)+6); p=Y(f)[150:420,l:l+30].mean(1);q=(None,None)
        i=np.where(p<249)[0]
        if len(i): bt=150+int(i[-1]);z=np.where(Y(f)[60:bt-5,l:min(1919,l+260)].mean(0)<249)[0];q=(l+int(z[-1])+1 if len(z) else None,bt+1)
        out['E'][f]=q
    elif f<1970:
        S,X,V=at('F',f);r=row(f,V.__int__()+355 if 0 else 300,340,max(0,int(X+300)),max(40,min(1919,int(X+900))),rise=False) if X+300>0 or X+900>40 else None
        c0=max(0,int(X+60));out['E'][f]=(r,col(f,c0,max(c0+10,int((r or 900))-10),300,400,rise=False))
    else:
        z=np.where(Y(f)[60:330,:200].mean(0)<249)[0];w=np.where(Y(f)[200:420,:4].mean(1)<249)[0];out['E'][f]=(int(z[-1])+1 if len(z) else None,201+int(w[-1]) if len(w) else None)
for k in out: print(k,out[k])
json.dump(out,open('ref/z/co_edges.json','w'))
