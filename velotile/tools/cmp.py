import cv2,numpy as np,sys,os
# cmp.py renderdir -> per-frame MAE table
d=sys.argv[1];v={}
for f in sorted(os.listdir(d)):
    n=int(f[:4]);a=cv2.imread(f'{d}/{f}')
    if a.shape[0]!=720:a=cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA)
    b=cv2.imread(f'f8/{n:04d}.png');v[n]=np.abs(a.astype(int)-b).mean()
k=sorted(v);print('mean',round(np.mean(list(v.values())),2));print(' '.join(f'{n}:{v[n]:.1f}' for n in k))
