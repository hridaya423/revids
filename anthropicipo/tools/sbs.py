import cv2,numpy as np,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
R,o=sys.argv[1],sys.argv[2]; w=int(sys.argv[4]) if len(sys.argv)>4 else 480
def at(i):
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{i/25:.3f}','-i',R+'.mp4','-frames:v','1','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout; return np.frombuffer(b,np.uint8).reshape(1080,1920,3)
def t(s):
    p=s.split(':'); i=int(p[0]); A=cv2.imread(f'f/{i:04d}.jpg'); B=at(i)
    if len(p)>1: x,y,c,d=map(int,p[1].split(',')); A=A[y:y+d,x:x+c]; B=B[y:y+d,x:x+c]
    q=lambda z:cv2.resize(z,(w,int(z.shape[0]*w/z.shape[1])),interpolation=cv2.INTER_AREA if z.shape[1]>w else cv2.INTER_CUBIC)
    a,b=q(A),q(B); d=np.clip(np.abs(cv2.GaussianBlur(a.astype(np.float32)-b,(0,0),1))*4,0,255).astype(np.uint8); r=np.hstack([a,b,d]); r=r.copy(); cv2.putText(r,str(i),(5,18),0,.6,(0,0,255),2); return r
with ThreadPoolExecutor(6) as e: T=list(e.map(t,sys.argv[3].split()))
H=max(x.shape[0] for x in T); T=[cv2.copyMakeBorder(x,0,H-x.shape[0],0,0,cv2.BORDER_CONSTANT) for x in T]; k=2 if len(T)>4 else 1; T+= [np.zeros_like(T[0])]*(-len(T)%k); cv2.imwrite(o,np.vstack([np.hstack(T[i:i+k]) for i in range(0,len(T),k)]))
