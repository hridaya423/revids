import cv2,numpy as np,json,base64
from multiprocessing import Pool
cv2.setNumThreads(1); U=1.4; W,H=1920,1080; CX,CY=958.7,540.4
def M(f): s=1+.000976*(f-975.15);t=np.radians(-.07858*(f-975)); c,n=np.cos(t)*s,np.sin(t)*s; return np.array([[c,-n,CX-c*CX+n*CY],[n,c,CY-n*CX-c*CY],[0,0,1]])
OW,OH=int(W*1.06*U),int(H*1.12*U); C=np.array([[1/U,0,W/2-OW/2/U],[0,1/U,H/2-OH/2/U],[0,0,1]])
def one(fs):
    s=0;c=0
    for f in fs:
        F=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); m=(M(f)@C)[:2]; w=np.ones((H,W),np.float32); w[:2]=w[-2:]=0;w[:,:2]=w[:,-2:]=0
        s=s+cv2.warpAffine(F*w[...,None],m,(OW,OH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); c=c+cv2.warpAffine(w,m,(OW,OH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    return s,c
if __name__=='__main__':
    L=list(range(938,1014)); r=Pool(6).map(one,[L[k::6] for k in range(6)]); s=sum(x[0] for x in r);c=sum(x[1] for x in r); S=np.clip(s/np.maximum(c,1e-3)[...,None],0,255); miss=(c<.5).astype(np.uint8); u=S.round().astype(np.uint8); print('miss',miss.mean()); u=cv2.inpaint(u,miss,3,cv2.INPAINT_TELEA)
    cv2.imwrite('./assets/still/space.jpg',u,[cv2.IMWRITE_JPEG_QUALITY,95]); o={}
    for f in list(range(934,1017)):
        F=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); R=cv2.warpAffine(u.astype(np.float32),(M(f)@C)[:2],(W,H),flags=cv2.INTER_LINEAR); D=np.clip(F-R,-40,255); d=cv2.resize(cv2.GaussianBlur(D,(0,0),14),(48,27),interpolation=cv2.INTER_AREA); up=cv2.resize(d,(W,H),interpolation=cv2.INTER_LINEAR)
        if f<950 or f>1012 or f%15==0: print(f,'field max %.1f mean %.2f resid %.2f'%(np.abs(d).max(),np.abs(d).mean(),np.abs(F-R-up).mean()))
        o[f]=base64.b64encode((np.clip(d[...,::-1]+32,0,255)).round().astype(np.uint8).tobytes()).decode()
    json.dump(dict(m={f:[round(float(v),6) for v in (M(f)@C)[:2].T.ravel()] for f in o},f=o),open('space.json','w'),separators=(',',':'))
