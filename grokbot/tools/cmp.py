import sys,cv2,numpy as np,glob,os
# cmp.py out.png w frames...  : original | mine | diff x4, with mean abs diff
out,W=sys.argv[1],int(sys.argv[2]);a=sys.argv[3:];c=None
if ',' in a[0]: c=list(map(int,a.pop(0).split(',')))
R=[]
for f in a:
    f=int(f);A=cv2.imread(f'ref/f/{f:04d}.png');B=cv2.imread(f'ref/m/{f:04d}.png')
    D=cv2.absdiff(A,B);print(f,'mad %.2f'%D.mean(),'p99.9',int(np.percentile(D.max(2),99.9)))
    if c: x,y,w,h=c;A,B,D=[q[y:y+h,x:x+w] for q in(A,B,D)]
    D=np.clip(D.astype(int)*4,0,255).astype(np.uint8);h=round(A.shape[0]*W/A.shape[1])
    r=np.hstack([cv2.resize(q,(W,h),interpolation=3 if W<A.shape[1] else 2) for q in(A,B,D)]);cv2.putText(r,str(f),(4,16),0,.5,(0,0,255),1);R.append(r)
if W>10: cv2.imwrite(out,np.vstack(R))
