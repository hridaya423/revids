import cv2,numpy as np
# remove the logo's soft edge that leaked into texture B: refill a wide band around the letters, then restore fine texture
B=cv2.imread('paperB.png').astype(np.float32); L=np.max([cv2.GaussianBlur(cv2.imread(f'f/{f:04d}.jpg').astype(np.float32),(0,0),1)[...,1]*-1 for f in range(72,98,4)],0)*-1
m=cv2.dilate((L<185).astype(np.uint8),np.ones((27,27))); m[:440]=0;m[620:]=0; w=(1-m).astype(np.float32); acc=0
n=sum(cv2.GaussianBlur(B*w[...,None],(0,0),q)*k for q,k in((14,1),(45,.01))); s=n/sum(cv2.GaussianBlur(w,(0,0),q)*k for q,k in((14,1),(45,.01)))[...,None]; tex=B-cv2.GaussianBlur(B,(0,0),6); tex=np.roll(tex,-150,0); f=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; f=np.maximum(f,m[...,None]); cv2.imwrite('paperB.png',np.clip(B*(1-f)+(s+tex)*f,0,255).round().astype(np.uint8))
