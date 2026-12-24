"""side2.py out gain frames... full frames: source | mine"""
import sys,cv2,numpy as np
from lib import frame,WORK
R=[]
g=float(sys.argv[2])
for n in map(int,sys.argv[3:]):
    a=frame(n)[:,:,::-1]; b=cv2.imread(f"{WORK}/shots/{n:04d}.png").astype(np.float32)
    r=np.hstack([cv2.resize(np.clip(i*g,0,255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA) for i in (a,b)]); r[:,958:962]=(255,0,255); cv2.putText(r,str(n),(6,28),0,1,(0,0,255),2); R+=[r,np.full((4,1920,3),(255,0,255),np.uint8)]
cv2.imwrite(sys.argv[1],np.vstack(R))
