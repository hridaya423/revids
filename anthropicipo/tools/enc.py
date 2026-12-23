import numpy as np,cv2,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from clips import C
os.makedirs('out',exist_ok=True)
D=np.random.default_rng(3).uniform(-.5,.5,(1080,1920,1)).astype(np.float32)
def go(c):
    a,b=c; cap=cv2.VideoCapture('ref.mp4'); cap.set(1,a)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-vf','scale=out_color_matrix=bt601:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv','-c:v','libx264','-preset','slow','-crf','14','-bf','0','-g','10','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',f'out/p{a:04d}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b+1):
        ok,F=cap.read(); q=f'plate/{i:04d}.png'
        if os.path.exists(q): F=cv2.imread(q)
        F=np.clip(F.astype(np.float32)+(np.float32([1.8,.7,1.7])+D)*np.clip((F.max(2,keepdims=True).astype(np.float32)-3)/12,0,1),0,255).round().astype(np.uint8); p.stdin.write(F.tobytes())
    p.stdin.close(); return p.wait()
with ThreadPoolExecutor(7) as e: print(set(e.map(go,C)))
