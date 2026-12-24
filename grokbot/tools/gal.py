import sys,json;sys.path.insert(0,'tools')
from track import reg
import cv2;cv2.setNumThreads(2)
G={1452:1764,1453:1668,1454:1560,1455:1440,1456:1300,1457:1148,1458:988,1459:816,1460:624,1461:428,1462:232}
out={}
for f,g in G.items():
    best=min((reg(1460,(650,250,min(440,1900-g-30),560),f,(1,g-624+d,0),scale=False,it=15) for d in(-12,0,12)),key=lambda r:r[1]);out[f]=best;print(f,[round(x,2) for x in best[0]],round(best[1],2),flush=True)
