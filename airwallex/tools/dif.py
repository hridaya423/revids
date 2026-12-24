"""dif.py out gain frames... source | mine | difference"""
import sys,cv2,numpy as np
from lib import frame,WORK
R=[];g=float(sys.argv[2])
for n in map(int,sys.argv[3:]):
    a=frame(n)[:,:,::-1]; b=cv2.imread(f"{WORK}/shots/{n:04d}.png").astype(np.float32)
    r=np.hstack([cv2.resize(np.clip(i,0,255).astype(np.uint8),(800,450),interpolation=cv2.INTER_AREA) for i in (a*g,b*g,np.abs(a-b)*3)]); cv2.putText(r,str(n),(6,28),0,.8,(0,0,255),2); R+=[r,np.full((4,2400,3),(255,0,255),np.uint8)]
cv2.imwrite(sys.argv[1],np.vstack(R))
