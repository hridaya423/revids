# per-frame mean abs difference (0-255, RGB, BT.709 on both sides), full res and lightly blurred, plus SSIM on half-size luma
import cv2,numpy as np,json,sys
from concurrent.futures import ThreadPoolExecutor
R=sys.argv[1]; N=1800
import subprocess
class C709:
    def __init__(s,p,a,n):
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/25:.3f}','-i',p,'-frames:v',str(n),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def read(s):
        b=s.p.stdout.read(6220800); return (True,np.frombuffer(b,np.uint8).reshape(1080,1920,3)) if len(b)==6220800 else (False,None)
def ssim(a,b):
    g=lambda x:cv2.GaussianBlur(x,(11,11),1.5); ma,mb=g(a),g(b); va,vb,c=g(a*a)-ma*ma,g(b*b)-mb*mb,g(a*b)-ma*mb
    return float((((2*ma*mb+6.5)*(2*c+58.5))/((ma*ma+mb*mb+6.5)*(va+vb+58.5))).mean())
def seg(k):
    a=k*100; A=C709('ref.mp4',a,100);B=C709(R,a,100); o=[]
    for i in range(a,a+100):
        x,F=A.read();y,G=B.read()
        if not(x and y): break
        h=[cv2.resize(z,(960,540),interpolation=cv2.INTER_AREA).astype(np.float32) for z in(F,G)]
        o.append((i,round(float(cv2.absdiff(F,G).mean()),2),round(float(np.abs(cv2.GaussianBlur(h[0]-h[1],(0,0),2)).mean()),2),round(ssim(*[cv2.cvtColor(z,cv2.COLOR_BGR2GRAY) for z in h]),4)))
    return o
with ThreadPoolExecutor(9) as e: r=[x for q in e.map(seg,range(18)) for x in q]
json.dump(r,open(R+'.json','w')); a=np.array(r); print(len(r),'mean abs %.2f  blurred %.2f  ssim %.4f'%tuple(a[:,1:].mean(0)),'min ssim',a[:,3].min())
S=[0,45,98,113,124,142,166,202,224,235,249,269,289,313,334,345,394,409,433,462,480,501,526,556,573,591,612,624,662,691,706,724,741,772,793,820,845,868,934,1017,1037]+list(range(1053,1518,16))+[1518,1535,1602,1677,1720,1800]
for s,t in zip(S,S[1:]):
    q=a[(a[:,0]>=s)&(a[:,0]<t)]; w=q[q[:,3].argmin()]; print(s,t-1,'abs %.2f blur %.2f ssim %.3f'%tuple(q[:,1:].mean(0)),'worst',int(w[0]),w[1:])
