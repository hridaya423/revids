"""every frame of the render against the source: writes ref/z/film.json, prints the mean and the worst frames per scene"""
import subprocess,numpy as np,json,sys
W,H=640,360
def rd(p): 
    q=subprocess.Popen(f'ffmpeg -v error -i {p} -vf scale={W}:{H}:flags=area:in_color_matrix=bt709 -f rawvideo -pix_fmt rgb24 -'.split(),stdout=subprocess.PIPE)
    while True:
        b=q.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.int16)
v=[];o=[];pr=None
for i,(a,b) in enumerate(zip(rd('ref/hq.mp4'),rd(sys.argv[1]))):
    v.append(float(np.abs(a-b).mean()))
json.dump(v,open('ref/z/film.json','w'));v=np.array(v);print('frames',len(v),'mean %.3f median %.3f p95 %.2f max %.2f @%d'%(v.mean(),np.median(v),np.percentile(v,95),v.max(),v.argmax()))
for l in open('scenes.txt'):
    n,a,b=l.split();a,b=int(a),int(b);s=v[a:b+1]
    if len(s): k=np.argsort(-s)[:4];print(f'{n:14s} {a:4d}-{b:4d} mean {s.mean():.2f} worst',[(int(a+j),round(float(s[j]),2)) for j in k])
