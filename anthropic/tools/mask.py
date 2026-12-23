import cv2,numpy as np,os,json
from wt import W
from multiprocessing import Pool
cv2.setNumThreads(1)
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def sig(im,big,T=120):
    m=cv2.GaussianBlur(im.min(2),(3,3),0); k=81 if big else 25
    th=cv2.morphologyEx(m,cv2.MORPH_TOPHAT,np.ones((k,k),np.uint8))
    return ((m>T)&(th>40)).astype(np.uint8)
def work(w):
    n,a,b,x0,y0,x1,y1,mode=w; big=(y1-y0)>280 or (a>=248 and b<=274); S=[]
    for i in range(a,b+1):
        im=cv2.imread(f'f/{i:04d}.jpg')[y0:y1,x0:x1]; S.append(sig(im,big,205 if 269<=a<=274 else 212 if a==437 else 120))
    S=np.array(S); acc=S.mean(0)
    if mode=='s': acc=cv2.morphologyEx((acc>=.55).astype(np.uint8),cv2.MORPH_OPEN,K(2)); base=cv2.dilate(acc,K(13))
    for k,i in enumerate(range(a,b+1)):
        if mode=='s': m=base
        elif mode=='c': m=cv2.dilate(cv2.morphologyEx(S[k],cv2.MORPH_CLOSE,K(9)),K(11))
        else:
            c=S[k]; c=cv2.morphologyEx(c,cv2.MORPH_OPEN,K(3)) if not 375<=i<=386 and n!='unreachable?' else c; m=cv2.dilate(c,K(27 if big else 13))
        np.savez_compressed(f'mask/{i:04d}_{x0}_{y0}.npz',m=m,b=[x0,y0,x1,y1])
if __name__=='__main__':
    for f in os.listdir('mask'): os.remove('mask/'+f)
    with Pool(8) as p: p.map(work,[w for w in W if w[1]!=321])
    # special masks
    z=np.load('alz.npz'); t=(z['m']>105).astype(np.uint8); t=cv2.morphologyEx(cv2.morphologyEx(t,cv2.MORPH_OPEN,K(7)),cv2.MORPH_CLOSE,K(5)); t[:, :18]=0; t[:,1195:]=0
    t=cv2.dilate(t,K(13))
    for k,(sc,dx,dy) in enumerate(z['par']):
        M=np.float32([[1/sc,0,606-(606+dx)/sc],[0,1/sc,110-(110+dy)/sc]]); w=cv2.warpAffine(t,M,(1220,210),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
        np.savez_compressed(f'mask/{321+k:04d}_360_430.npz',m=w,b=[360,430,1580,640])
    df=json.load(open('dots_fit.json'))
    for i in range(344,394):
        M=np.zeros((1080,1920),np.uint8)
        for nm in ('top','bot'):
            h=df[nm]['h'][str(max(i,347))]; g=h[:4]; dia=h[4] or 60
            if nm=='top' and i>381: continue
            for x,y in df[nm]['R']: cv2.circle(M,(int(x*g[0]+g[1]),int(y*g[2]+g[3])),int(dia*.5+(12 if i<370 else 20)),1,-1)
        np.savez_compressed(f'mask/{i:04d}_0_0.npz',m=M,b=[0,0,1920,1080])
    for k,n,mid,sl,bb,op in json.load(open('labels.json')):
        A=cv2.imread(f'lab/{k:02d}.png',0).astype(np.float32); A/=np.percentile(A[A>60],90)
        for i,o in op.items():
            i=int(i)
            if (i<mid-8 and k) or i>mid+9 or o<.03: continue
            s=1+sl*(i-mid); M=np.float32([[3/s,0,3*(540-(958.95-420)/s)],[0,3/s,3*(40-40/s)]])
            w=cv2.warpAffine(A,M,(1080,80),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP); w=cv2.dilate((w>.22).astype(np.uint8),K(7))
            w[:12]=0; w[66:]=0
            np.savez_compressed(f'mask/{i:04d}_420_500_{k}.npz',m=w,b=[420,500,1500,580])
    # merge into full masks
    import glob
    from collections import defaultdict
    d=defaultdict(list)
    for f in glob.glob('mask/*.npz'): d[f[5:9]].append(f)
    ims=[]
    for k in sorted(d):
        M=np.zeros((1080,1920),np.uint8)
        for f in d[k]:
            z=np.load(f); x0,y0,x1,y1=z['b']; M[y0:y1,x0:x1]|=z['m']; os.remove(f)
        cv2.imwrite(f'mask/{k}.png',M*255)
    W=[w for w in W if w[1] in(269,273,296,321,573,437,601,662,674)]+[('x',345,1,0,0,1920,1080),('x',350,1,0,0,1920,1080),('x',377,1,0,0,1920,1080),('x',388,1,0,0,1920,1080),('x',1076,1,420,500,1500,580),('x',1452,1,420,500,1500,580),('x',1510,1,420,500,1500,580)]; mids=[w[1]+(1 if w[1]==273 else 2) for w in W]
    for w,i in zip(W,mids):
        im=cv2.imread(f'f/{i:04d}.jpg'); M=cv2.imread(f'mask/{i:04d}.png',0)>0; im[M]=im[M]//2+np.array([0,0,127],np.uint8)
        x0,y0,x1,y1=w[3:7]; c=im[y0:y1,x0:x1]; s=min(600/c.shape[1],260/c.shape[0]); c=cv2.resize(c,None,fx=s,fy=s); t=np.zeros((264,604,3),np.uint8); t[:c.shape[0],:c.shape[1]]=c; cv2.putText(t,str(i),(2,130),0,.4,(0,255,255),1); ims.append(t)
    while len(ims)%3: ims.append(ims[0]*0)
    cv2.imwrite('masks.png',np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)]))
