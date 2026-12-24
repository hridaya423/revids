"""collage: product-card plate (video), card edges, reaction pill paths"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from track import C
from co1 import at
from patch import enc
E=json.load(open('ref/z/co_edges.json'));ER={int(k):v for k,v in json.load(open('ref/z/co_ER.json')).items()}
B={int(k):v for k,v in E['B'].items()};D={int(k):v for k,v in E['D'].items()}
v=[];EB=348.01
def eb(f): return E['E'].get(str(f),(0,0))[1] or 0
for f in range(1904,1987):
    b=B.get(f) or (None,None);bx,by=(b[0] or 0),(b[1] or 0);ex=0
    if f>=1938: ex=ER.get(f) or (E['E'].get(str(f),(0,0))[0] if f>=1969 else 0) or 0
    if f in(1965,1966,1967,1968,1969): ex=562.34+.6436*(at('F',f)[1]+223.56)
    v.append([round(bx,2),round(by,2),round(float(ex),2),EB if ex else 0])
print({1904+i:q for i,q in enumerate(v) if i>32 and i%2});json.dump({'a':1904,'v':v},open('ref/t/coclip.json','w'))
def paint(f,I):
    m=np.zeros(I.shape[:2],bool);bx,by,ex,ey=v[f-1904]
    if bx: m[:int(by)+3,:int(bx)+3]=1
    d=D.get(f)
    s,x,y=at('C',f) if f<1956 else (1,-3000,0)
    if d and d[0] and x+397.7*s>0: m[int(d[0])-2:,max(0,int(d[1] or 0)-2):int(x+397.7*s)+3]=1
    if f>=1938: 
        if ex: m[:352,max(0,int(x+1470*s)):int(ex)+3]=1
    elif f>=1912: m[:356,max(0,int(x+1470*s)):int(ER.get(f) or 1680)+4]=1
    if f<1956: m[:max(0,int(y+53*s)+2),int(bx)+2:(1700 if f<1952 else 1500)]=1  # above C
    I=I.copy();I[~m]=254;return I
enc('collage',list(range(1904,1983)),paint,crf=11)
I=C(1903)[0:471,412:660].astype(np.uint8);cv2.imwrite('assets/co1903.webp',I,[cv2.IMWRITE_WEBP_QUALITY,97])
P={i:json.load(open(f'ref/t/p{i}.json')) for i in range(5)};q={i:{d['a']+k:x for k,x in enumerate(d['v'])} for i,d in P.items()}
last=dict(zip(range(5),(2025,2025,2032,2025,2025)));first=dict(zip(range(5),(1955,1958,1960,1964,1968)));X0={f:q[0][f][1]+53.09 for f in range(1955,2025)}
a,b=np.polyfit(np.arange(1955,1959),np.log([X0[f] for f in range(1955,1959)]),1);X0.update({f:float(np.exp(a*f+b)) for f in(1952,1953,1954)})
for i in range(5):
    r={}
    for f in range(1954,2044):
        if f<first[i]:
            ks=range(first[i],first[i]+6);u=np.log([X0[k] for k in ks]);w=np.log([q[i][k][1]+53.05 for k in ks]);c=np.polyfit(u,w,1);r[f]=[1,round(float(np.exp(np.polyval(c,np.log(X0[f])))-53.05),2),0]
        elif f<=last[i] and f in q[i]: r[f]=[1,q[i][f][1],q[i][f][2] if i==2 else 0]
        else: r[f]=[1,-53.05,0]
    if i==2:
        h=json.load(open('ref/t/hnd.json'));g=lambda f:h['v'][f-1979][2]
        for f in range(2006,2044):
            if f>2030: r[f][2]=187.2+27*(f-2031)
        print('heart y',[(f,r[f][2],q[2].get(f)) for f in range(2024,2032)])
    json.dump({'a':1954,'v':[r[f] for f in range(1954,2044)]},open(f'ref/t/pl{i}.json','w'));print(i,[r[f][1] for f in range(1954,1972)])
h=json.load(open('ref/t/hnd.json'));h['v']=h['v'][:2031-1979]+[[1,-7.7,174],[1,-7.7,220]];json.dump(h,open('ref/t/hnd.json','w'))
