import sys,json;sys.path.insert(0,'tools')
from track import Y,C
import numpy as np
g=json.load(open('ref/t/_g2.json'));D=json.load(open('ref/t/dotg.json'));d=lambda f:D['v'][f-D['a']][1]
g1={1452:1138.83,1453:1042.82,1454:933.46,1455:810.66,1456:674.41,1457:524.74,1458:361.94,1459:186.6,1460:0,1461:-194.85,1462:-390.21}
x={int(k):v for k,v in g.items()}
for f,v in g1.items():
    if f<1462: x[f]=v+390.21+x[1462]
# lattice anchors
anc=d(1475)
def snap(f,e): k=round((e-(d(f)-anc))/50);return d(f)-anc+50*k
for f in range(1451,1446,-1): x[f]=x[f+1]+(x[f+1]-x[f+2])-12*0
out={}
for f in range(1515,1446,-1):
    e=x[f] if f>1451 else out[f+1]+(out[f+1]-out[f+2])-12.5
    s=snap(f,e);out[f]=round(s,3)
    if abs(s-e)>1.5: print('off',f,round(e,2),round(s,2))
json.dump({'a':1447,'v':[[1,out[f],0] for f in range(1447,1516)]},open('ref/t/gal.json','w'))
print({f:out[f] for f in range(1447,1465)})
def edges(f,row,th=235):
    r=Y(f)[row];m=r<th;i=np.where(np.diff(m.astype(int)))[0];return [(int(k),round(float(k+1+ ((r[k]-0)/254 if m[k+1] else 1-(r[k+1])/254)),2)) for k in i]
def e2(f,row):
    r=Y(f)[row];m=r<200;i=np.where(np.diff(m.astype(int)))[0]+1;k=[];p=None
    for a in i:
        if p is None or a-p>30: k.append(int(a))
        p=a
    return k
print('1475 row820',e2(1475,820),'1515',e2(1515,820),'1460',e2(1460,820))
for f,c in((1475,300),(1475,1000),(1475,1500),(1460,900)): r=Y(f)[:,c];m=np.where(r<200)[0];print(f,c,m[0],m[-1],r[m[0]-2:m[0]+2].round(),r[m[-1]-1:m[-1]+3].round())
for f in(1454,1455,1456,1457): 
    r=np.median(Y(f)[930:1000],0);print(f,[(i,round(float(r[i]),1)) for i in range(0,1920) if 250.4<r[i]<253.6][:12])
print(C(1430)[300:303,300],C(1456)[1000,800],C(1456)[1000,1750])
