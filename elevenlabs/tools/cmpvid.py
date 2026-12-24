"""cmpvid.py out.mp4 [scores.json]: every frame of a render against ref/src.mp4 at half size; mean abs diff per frame, plus the match against neighbours (timing)."""
import cv2,sys,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
A,B='ref/src.mp4',sys.argv[1];N=4029;K=8
def go(r):
  a,b=cv2.VideoCapture(A),cv2.VideoCapture(B);s=max(0,r[0]-1);a.set(1,s);b.set(1,r[0]);cv2.setNumThreads(1);o={};buf={}
  h=lambda c:(lambda z:cv2.resize(z[1],(960,540),interpolation=cv2.INTER_AREA).astype(np.int16) if z[0] else None)(c.read())
  for i in range(s,r[0]):buf[i]=h(a)
  buf[r[0]]=h(a)
  for f in range(*r):
    buf[f+1]=h(a) if f+1<N else None;x=h(b);d=[None if buf.get(q) is None else round(float(np.abs(buf[q]-x).mean()),3) for q in(f-1,f,f+1)];o[f]=d;buf.pop(f-1,None)
  return o
if __name__=='__main__':
  e=[N*i//K for i in range(K+1)]
  with ProcessPoolExecutor(K) as ex:R={k:v for o in ex.map(go,zip(e,e[1:])) for k,v in o.items()}
  json.dump(R,open(sys.argv[2] if len(sys.argv)>2 else 'out/scores.json','w'));v=np.array([R[f][1] for f in range(N)])
  print('frames',len(R),'mean',v.mean().round(3),'median',np.median(v).round(3),'p95',np.percentile(v,95).round(2),'max',v.max(),int(v.argmax()))
  off=[f for f in range(1,N-1) if min(R[f][0],R[f][2])<R[f][1]*.8 and R[f][1]>.6];print('better match on a neighbour:',len(off),off[:60])
  c=[0,280,638,756,1190,1544,1791,1961,2686,3036,3463,4029]
  for i,(p,q) in enumerate(zip(c,c[1:])):print(f's{i+1:02d}',v[p:q].mean().round(2),v[p:q].max(),p+int(v[p:q].argmax()))
  w=[];z=v.copy()
  for _ in range(18):
    f=int(z.argmax());w.append((f,round(float(z[f]),2)));z[max(0,f-12):f+13]=0
  print('worst spots',w)
