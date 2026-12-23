import numpy as np
import subprocess
class C709:
    def __init__(s,p,a,n):
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/25:.3f}','-i',p,'-frames:v',str(n),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def read(s):
        b=s.p.stdout.read(6220800); return (True,np.frombuffer(b,np.uint8).reshape(1080,1920,3)) if len(b)==6220800 else (False,None)
