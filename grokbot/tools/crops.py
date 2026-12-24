import sys,cv2,numpy as np
# usage: crops.py out width f:x,y,w,h ...
out,W=sys.argv[1],int(sys.argv[2]);r=[]
for s in sys.argv[3:]:
    p=s.split(':');f=p[0];d=p[2] if len(p)>2 else 'ref/f';x,y,w,h=map(int,p[1].split(','))
    im=cv2.imread(f'{d}/{int(f):04d}.png')[y:y+h,x:x+w];im=cv2.resize(im,(W,round(h*W/w)),interpolation=cv2.INTER_CUBIC)
    cv2.putText(im,s,(4,14),0,.45,(0,0,255),1,cv2.LINE_AA);r.append(im);r.append(np.full((3,W,3),(200,200,0),np.uint8))
cv2.imwrite(out,np.vstack(r))
