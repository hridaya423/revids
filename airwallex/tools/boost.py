"""boost.py out cols w gain frames...  dark detail viewer"""
import sys,cv2,numpy as np
from lib import frame
o,c,w,g=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); I=[]
for n in map(int,sys.argv[5:]):
    a=np.clip(frame(n)[:,:,::-1]*g,0,255).astype(np.uint8); a=cv2.resize(a,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(a,str(n),(6,30),0,1,(0,0,255),2); I.append(cv2.copyMakeBorder(a,0,4,0,4,cv2.BORDER_CONSTANT,value=(255,0,255)))
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
