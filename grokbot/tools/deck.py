import sys,json;sys.path.insert(0,'tools')
from track import reg
import cv2;cv2.setNumThreads(3)
# chain scroll with nearest-frame refs, y only
out={}
def go(ref,roi,rng,y0,v=0):
    y=0
    for f in rng:
        r=min((reg(ref,roi,f,(1,0,y+v+e),scale=False,it=14,sigmas=(6,1)) for e in(0,-14,14,-40,40)),key=lambda r:r[1]);n=r[0][2];v=n-y;y=n;out[f]=round(y0+y,2)
        if f%6==0 or r[1]>3: print(ref,f,[round(q,2) for q in r[0]],round(r[1],2),flush=True)
part=sys.argv[1]
if part=='a': go(1690,(300,150,1250,420),range(1691,1734),0)
if part=='b': go(1690,(300,150,1250,420),range(1689,1643,-1),0)
if part=='c': go(1642,(300,170,1550,740),range(1643,1647),0,-20);go(1642,(300,170,1550,560),range(1641,1635,-1),0,8)
if part=='d': go(1632,(300,220,1300,560),range(1633,1637),0,-8);go(1632,(300,220,1300,560),range(1631,1626,-1),0,12)
json.dump(out,open(f'ref/t/_deck{part}.json','w'));print(part,out if part in 'cd' else '')
