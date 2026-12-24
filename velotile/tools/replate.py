import cv2,numpy as np
from PIL import Image
D='assets/img/'
dy=[3.3,3.1,2.9,2.5,2.2,1.7,1.2,.6,0,-.7,-1.7,-2.6,-3.8,-5.4,-7,-9.1,-11.6,-15.1,-22.7]
for nm,a,b in(('apple',334,349),('laptop',350,365),('floor',366,381),('recline',382,400)):
    H=750 if nm=='recline' else 720;num=np.zeros((H,1280,3));den=np.zeros((H,1280));clean=np.zeros((H,1280))
    for n in range(a,b+1):
        I=cv2.imread(f'f7/{n:04d}.png').astype(np.float32);A=cv2.resize(cv2.imread(f'rt/{n:04d}.jpg',0),(1280,720),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        k=np.ones((7,7),np.uint8);lo=cv2.erode(A,k);hi=cv2.dilate(A,k);w=np.where(hi<.03,1.,np.where((lo>.44)&(hi<.53),.03,1e-6))
        P=(I-255*A[...,None])/np.maximum(1-A,.4)[...,None]
        if nm=='recline':
            M=np.float32([[1,0,0],[0,1,4-dy[n-382]]]);P=cv2.warpAffine(P,M,(1280,H),flags=cv2.INTER_CUBIC);w=cv2.warpAffine(w.astype(np.float32),M,(1280,H))
        num+=P*w[...,None];den+=w;clean+=(w>.9)
    R=(num/np.maximum(den,1e-9)[...,None]);bad=(den<.02);print(nm,'never clean %',round(100*(clean==0).mean(),2),'inpaint %',round(100*bad.mean(),2))
    R=np.clip(R,0,255).astype(np.uint8);old=cv2.resize(cv2.imread(D+f'full-{nm}.webp'),(1280,H),interpolation=cv2.INTER_AREA)
    R=cv2.inpaint(R,bad.astype(np.uint8),4,cv2.INPAINT_TELEA)
    cv2.imwrite(f'pl/new-{nm}.png',R);Image.fromarray(cv2.resize(R,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC)[...,::-1]).save(D+f'full-{nm}.webp',quality=92)
