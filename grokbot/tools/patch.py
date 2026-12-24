"""patch videos: source pixels kept only where there is photography; everything the project draws itself is painted out"""
import cv2,numpy as np,json,subprocess
from concurrent.futures import ThreadPoolExecutor
def enc(name,fs,paint,crop=None,crf=12):
    def one(f):
        I=cv2.imread(f'ref/f/{f:04d}.png');I=paint(f,I);
        if crop: x,y,w,h=crop;I=I[y:y+h,x:x+w]
        return I
    h,w=one(fs[0]).shape[:2]
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {w}x{h} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic -c:v libx264 -preset medium -crf {crf} -g 6 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart -an assets/{name}.mp4'.split(),stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as ex:
        for I in ex.map(one,fs): p.stdin.write(I.tobytes())
    p.stdin.close();p.wait()
