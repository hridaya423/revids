import cv2,numpy as np,sys
# tri.py dir out w frames... : orig | mine | diff x4
d,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3]);T=[]
for n in map(int,sys.argv[4:]):
    b=cv2.imread(f'f8/{n:04d}.png');a=cv2.resize(cv2.imread(f'{d}/{n:04d}.png'),(1280,720),interpolation=cv2.INTER_AREA)
    e=np.clip(np.abs(a.astype(int)-b)*4,0,255).astype(np.uint8);r=[cv2.resize(q,(w,w*9//16),interpolation=cv2.INTER_AREA) for q in(b,a,e)]
    cv2.putText(r[0],str(n),(4,16),0,.5,(0,255,255),1);T.append(np.hstack(r))
cv2.imwrite(out,np.vstack(T))
