import sys,json;sys.path.insert(0,'tools')
from track import reg,track
import cv2;cv2.setNumThreads(3)
if sys.argv[1]=='a':
    p=[None]*2000;p[1475]=0;out={1475:0}
    d=-4
    for rng in(range(1476,1516),range(1474,1461,-1)):
        v=0;x=0
        for f in rng:
            r=min((reg(1475,(780,240,470,300),f,(1,x+v+e,0),scale=False,it=12,sigmas=(6,1)) for e in(0,-15,15)),key=lambda r:r[1]);v=r[0][1]-x;x=r[0][1];out[f]=round(x,2)
            if f%5==0 or r[1]>4: print(f,round(x,2),round(r[0][2],2),round(r[1],2),flush=True)
    json.dump(out,open('ref/t/_g2.json','w'))
else:
    out={1443:(1,0,0)};p=(1,0,0);v=0
    for f in range(1442,1412,-1):
        r=min((reg(1443,(525,225,870,100),f,(p[0],p[1],p[2]+v+e),it=12,sigmas=(4,1)) for e in(0,8,16)),key=lambda r:r[1]);v=r[0][2]-p[2];p=r[0];out[f]=[round(p[0],5),round(p[1],2),round(p[2],2)]
        if f%4==0 or f<1418: print(f,out[f],round(r[1],2),flush=True)
    json.dump({'a':1413,'v':[out[f] for f in range(1413,1444)]},open('ref/t/hpt.json','w'))
