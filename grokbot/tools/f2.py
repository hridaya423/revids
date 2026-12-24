import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import C,Y
from co1 import cross
# popup card edges, tile edges, pill edges (sub-pixel)
def r(f,y0,y1,x0,x1,**k): return cross(Y(f)[y0:y1,x0:x1].mean(0),x0,**k)
def c(f,x0,x1,y0,y1,**k): return cross(Y(f)[y0:y1,x0:x1].mean(1),y0,**k)
f=2012
print('card',r(f,500,560,400,450,rise=True),r(f,500,560,1470,1510,rise=False),c(f,500,800,170,205,rise=True),c(f,500,800,760,800,rise=False))
print('tile',r(f,300,400,845,870),r(f,300,400,1050,1075),c(f,900,1010,225,250),c(f,900,1010,435,460))
print('arrow rows',[(y,r(f,y,y+1,860,962,rise=True),r(f,y,y+1,958,1060,rise=False)) for y in(790,796,802,808,814,820,826,830)])
W=(C(f).min(2)>200);print('corner',[(y,int(np.where(W[y,380:960])[0][0])+380) for y in range(188,250,6)])
for f in range(2026,2044):
    v=Y(f);I=C(f);pk=(np.abs(I-np.array([236,234,253],np.float32)).max(2)<7);col=np.where(pk[:,900:1020].mean(1)>.25)[0];rows=pk[int(np.median(col))-20:int(np.median(col))+20].mean(0);x=np.where(rows>.6)[0]
    a,b=int(x[0]),int(x[-1]);ym=int(np.median(col));p=v[ym-30:ym+30].mean(0);q=v[:,900:940].mean(1)
    print(f,'x',cross(p[a-5:a+6],a-5),cross(p[b-5:b+7],b-5),'y',cross(v[max(0,col[0]-5):col[0]+6,a+60:a+120].mean(1),max(0,col[0]-5)),cross(v[col[-1]-5:col[-1]+7,a+60:a+120].mean(1),col[-1]-5))
f=1983
print('pill rows',Y(f)[930,350:372].round().tolist(),Y(f)[930,575:600].round().tolist());print('col',Y(f)[872:890,470].round().tolist(),Y(f)[975:1010,470].round().tolist())
print('heart pill',Y(f)[930,888:905].round().tolist(),Y(f)[930,1120:1136].round().tolist(),Y(f)[868:882,1010].round().tolist(),Y(f)[975:990,1010].round().tolist())
