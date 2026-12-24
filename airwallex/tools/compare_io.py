import subprocess, numpy as np, threading, queue
W,H=960,540
def rd(f):
    p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-vf",f"scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=area,format=rgb24","-fps_mode","passthrough","-f","rawvideo","-"],stdout=subprocess.PIPE); q=queue.Queue(8)
    def go():
        while len(b:=p.stdout.read(W*H*3))==W*H*3: q.put(np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.int16))
        q.put(None)
    threading.Thread(target=go,daemon=True).start(); return q
