"""vsheet.py out.mp4 sheet.jpg width frames...: source | render | difference x4"""
import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
v,o,w=sys.argv[1],sys.argv[2],int(sys.argv[3])
def g(f):
  r=[]
  for p in('ref/src.mp4',v):c=cv2.VideoCapture(p);c.set(1,f);r.append(c.read()[1])
  d=np.clip(cv2.absdiff(*r).astype(int)*4,0,255).astype(np.uint8);h=np.hstack([cv2.resize(x,(w,w*9//16),interpolation=cv2.INTER_AREA) for x in(*r,d)]);cv2.putText(h,str(f),(6,20),0,.6,(0,0,255),2);return h
with ThreadPoolExecutor(6) as e:cv2.imwrite(o,np.vstack(list(e.map(g,map(int,sys.argv[4:])))),[1,88])
