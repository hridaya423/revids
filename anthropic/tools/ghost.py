import cv2,numpy as np,json
from dissolve_fit import L,w,D
A=[r for r in L if r['n']=='neb'][0];B=[r for r in L if r['n']=='xray'][0]
im=cv2.imread(D+'neb.jpg').astype(np.float32); hp=lambda x:np.clip(cv2.GaussianBlur(x,(0,0),2.5)-cv2.GaussianBlur(x,(0,0),12),0,40).astype(np.float32)
f=1499; F=cv2.imread(f'f/{f}.jpg').astype(np.float32); a,b=w(A,f),w(B,f); R=np.clip((F-.40*a-.25*b)[...,2],0,None); hR=hp(R); hR[(hp(a[...,2])>4)]=0
best=[]
for sx in(1,-1):
  for sy in(1,-1):
    for s in np.arange(.8,1.7,.02):
        W0=np.float32([[s*sx,0,960-960*s*sx],[0,s*sy,540-540*s*sy]]); t=hp(cv2.warpAffine(a[...,2],W0,(1920,1080)))
        d,r=cv2.phaseCorrelate(t[::2,::2].astype(np.float64),hR[::2,::2].astype(np.float64)); best.append((round(r,3),sx,sy,round(float(s),2),round(d[0]*2,1),round(d[1]*2,1)))
print(sorted(best)[::-1][:5])
r,sx,sy,s,dx,dy=max(best); W0=np.float32([[s*sx,0,960-960*s*sx+dx],[0,s*sy,540-540*s*sy+dy]]); inv=cv2.invertAffineTransform(W0).astype(np.float32); cc,X=cv2.findTransformECC(hR,hp(a[...,2]),inv,cv2.MOTION_AFFINE,(3,200,1e-7),None,5); G=cv2.invertAffineTransform(X); print(cc,G.round(4).tolist())
from scipy.optimize import minimize
for f in range(1499,1504):
    F=cv2.GaussianBlur(cv2.imread(f'f/{f}.jpg').astype(np.float32),(0,0),1); m=np.zeros((1080,1920),bool); m[90:470:8,150:1770:8]=m[600:990:8,150:1770:8]=True
    a,b=w(A,f),w(B,f); g=cv2.warpAffine(a,G,(1920,1080)); l=lambda z:(np.clip(z[m],0,255)/255)**2.2; q=[l(a),l(b),l(g)]; o=minimize(lambda c:np.abs(255*np.maximum(sum(k*z for k,z in zip(c,q)),0)**(1/2.2)-F[m]).mean(),(.4,.4,.1),method='Nelder-Mead'); print(f,o.x.round(3),round(o.fun,2))
