import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from track import C,Y,reg
from co1 import cross
from fit import fit
T=json.load(open('ref/t/popT.json'));A=json.load(open('ref/t/popA.json'))
fx,fy=959.1,267.4;ref=2012
def E(ref,f,s,tx,ty,roi,st=3,lim=1077):
    x,y,w,h=roi;gx,gy=np.meshgrid(np.arange(x,x+w,st,dtype=np.float32),np.arange(y,y+h,st,dtype=np.float32));mx,my=(s*gx+tx).astype(np.float32),(s*gy+ty).astype(np.float32);ok=(mx>1)&(mx<1917)&(my>1)&(my<lim)
    d=np.abs(cv2.remap(Y(f,1),mx,my,1)-cv2.remap(Y(ref,1),gx,gy,1))[ok];return d.mean() if ok.mean()>.1 else 1e9
V={T['a']+i:v for i,v in enumerate(T['v'])}
for f in(2042,2043):
    g=np.arange(2.2,3.6,.004);e=[E(ref,f,s,fx*(1-s),fy*(1-s),(535,508,850,62)) for s in g];s=float(g[int(np.argmin(e))]);print(f,s,min(e))
    p,er=reg(ref,(535,508,850,62),f,(s,fx*(1-s),fy*(1-s)),sigmas=(2,.8));print(p,er);V[f]=[round(p[0],5),round(p[1],2),round(p[2],2)] if er<6 else [s,round(fx*(1-s),2),round(fy*(1-s),2)]
P={A['a']+i:v for i,v in enumerate(A['v']) if A['a']+i<=2012};P.update({f:v for f,v in V.items() if f>2012})
json.dump({'a':1987,'v':[P[f] for f in range(1987,2044)]},open('ref/t/pop.json','w'))
H=json.load(open('ref/t/coH.json'));h={H['a']+i:v for i,v in enumerate(H['v'])};s0=1.25
G={}
for f in range(2034,2044):
    top={2034:150,2037:130,2038:125,2039:115,2040:105,2041:92,2042:72,2043:45}.get(f,130);g=np.arange(max(1.15,s0-.03),s0+.14,.001);e=[E(1984,f,s,-38.9+997.8*(1-s),-10.8*(1-s),(430,4,1345,100),lim=top) for s in g];s0=float(g[int(np.argmin(e))]);G[f]=s0;print(f,round(s0,4),round(min(e),2),h.get(f))
for f in range(2037,2044): s=G[f];h[f]=[s,round(-38.9+997.8*(1-s),2),round(-10.8*(1-s),2)]
g0=json.load(open('ref/t/coG.json'));k={g0['a']+i:v for i,v in enumerate(g0['v'])}
s,x,y=k[1984];r={f:v for f,v in k.items() if f<=1984};r.update({f:[round(v[0]*s,5),round(v[0]*x+v[1],2),round(v[0]*y+v[2],2)] for f,v in h.items() if f>1984})
json.dump({'a':1954,'v':[r[f] for f in range(1954,2044)]},open('ref/t/photoG.json','w'))
f=1990
for n,a,b,yy in((0,300,345,(915,945)),(1,580,625,(915,945)),(3,1110,1150,(915,945)),(4,1380,1425,(915,945))):
    v=Y(f)[yy[0]:yy[1]];print(n,'left',v[:,a:b].mean(0).round().tolist())
print(C(1983)[930,896],C(1983)[925,905],C(1983)[920,365])
B=(240,240,240);fit([(2012,(1488,900,72,60),'20','intert',{'bg':B}),(2012,(1217,900,76,60),'19','intert',{'bg':B}),(2012,(422,898,76,60),'22','intert',{'bg':B})])
