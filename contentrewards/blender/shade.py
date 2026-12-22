"""Lights the Blender geometry buffers.
python shade.py fit  <exr dir> <reference png dir>   -> light.npz (smooth light tables per surface)
python shade.py draw <exr dir> <out dir>             -> RGBA button frames"""
import sys,os,json,cv2,numpy as np,OpenEXR
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__));J=json.load(open(D+'/cameras.json'));S=J['shape'];F=J['frames'];BAD={20:19,133:132,134:135,142:141,143:144,153:152,154:155,157:156,167:166}
FR=sorted(k for k in map(int,F) if 'h' in F[str(k)] and (k<45 or k>104))
TAB=[('top',84,84),('bevel',240,12),('side',240,8),('floor',84,84),('wall',6,60),('ctop',240,5),('cside',240,4),('btop',240,8),('bbev',240,6),('bside',420,14),('bot',60,4)]
def buf(d,fr,step=1):
  c=OpenEXR.File(f'{d}/{fr:04d}.exr').parts;g={}
  for p in c:
    for k,v in p.channels.items():g[k.split('.',1)[1]]=v.pixels[step//2::step,step//2::step]
  N=np.dstack([g['Normal.'+k] for k in'XYZ']);P=np.dstack([g['Position.'+k] for k in'XYZ']);return N/(np.linalg.norm(N,axis=2,keepdims=True)+1e-9),P,g['Material Index.X'],g['Combined'][...,3]
def param(fr,N,P,M):
  h=F[str(fr)]['h'];R1=S['R1'];Rc=R1*S['kc'];Rb=R1*S['kb'];z1=-h[0];z2=z1-h[1];z3=z2-h[2]
  x=P[...,0]-S['ox'];y=P[...,1]-S['oy'];z=P[...,2];r=np.hypot(x,y);az=(np.arctan2(y,x)/(2*np.pi))%1;nz=N[...,2];red=np.abs(M-1)<.5;st=M>1.2
  naz=(np.arctan2(N[...,1],N[...,0])/(2*np.pi))%1
  part=np.full(r.shape,-1,np.int8);u=np.zeros(r.shape,np.float32);v=u.copy()
  sid=np.argmin(np.stack([np.hypot(P[...,0]-np.mean([q[0] for q in s]),P[...,1]-np.mean([q[1] for q in s])) for s in J['stars']]),0)
  def put(i,m,a,b):part[m]=i;u[m]=a[m];v[m]=np.clip(b[m],0,1)
  xy=((x/R1+1)/2,(y/R1+1)/2)
  put(2,red&(r>R1-.07),az,(z-z1)/(-z1));put(1,red&(r>R1-.07)&(nz>.08)&(z>-.06),naz,nz);put(0,red&(nz>.97)&(z>-.02),*xy)
  inn=red&(r<R1-.05)&(z<-.004);put(4,inn&(nz<.7),(sid+.5)/6,naz);put(3,inn&(nz>=.7),*xy)
  col=st&(r<Rc+.004)&(z>z2+.004);put(6,col,az,(z-z2)/h[1]);put(5,col&(nz>.5),az,(r-R1)/(Rc-R1))
  bas=st&~col;put(9,bas,az,(z-z3)/h[2]);put(8,bas&(nz>.08)&(r>Rb-.03),naz,nz);put(7,bas&(nz>.985),az,(r-Rc)/(Rb-Rc));put(10,bas&(nz<-.7),az,(r-R1)/(Rb-R1))
  return part,u,v
def look(T,i,u,v):
  n,a,b=TAB[i];wrap=n not in('top','floor','wall')
  X=u*a-.5;Y=v*b-.5
  if n=='wall':X=np.round(X)
  T=np.pad(T,((1,1),(1,1),(0,0)),'edge')
  if wrap:T[0]=T[-2];T[-1]=T[1]
  if n=='wall':T[:,0]=T[:,-2];T[:,-1]=T[:,1]
  return cv2.remap(T.astype(np.float32),(Y+1).astype(np.float32),(X+1).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
def fill(s,w,wrap):
  def G(a,k):
    if wrap:a=np.concatenate([a[-24:],a,a[:24]],0)
    a=cv2.GaussianBlur(a,(0,0),k,borderType=cv2.BORDER_REPLICATE);return a[24:-24] if wrap else a
  out=None
  for k in(16,8,4,2,1,.55):
    ws=G(w,k);ss=np.dstack([G(s[...,c],k) for c in range(3)]);m=np.clip(ws/.5,0,1)[...,None];e=ss/np.maximum(ws,1e-6)[...,None]
    out=e if out is None else out*(1-m)+e*m
  return out
def fitone(a):
  d,ref,fr=a;im=cv2.imread(f'{ref}/{fr:04d}.png').astype(np.float32);N,P,M,A=buf(d,fr,2);part,u,v=param(fr,N,P,M);part[A<.99]=-1
  mx=im.max(2);mn=im.min(2);no=np.zeros(part.shape,bool)
  if 40<=fr<=44:no[475:625,540:1380]=cv2.dilate((mn[475:625,540:1380]>40).astype(np.uint8),np.ones((15,15)))>0
  if 134<=fr<=147:
    y0,y1,x0,x1=480,625,700,1240;q=im[y0:y1,x0:x1];no[y0:y1,x0:x1]=cv2.dilate(((q[...,1]>70)&(np.abs(q[...,2]-q[...,1])<90)&np.isin(part[y0:y1,x0:x1],(1,2))).astype(np.uint8),np.ones((17,17)))>0
  if 105<=fr<=133:
    g=cv2.GaussianBlur(im[...,1],(0,0),2)[850:1010,850:1150].mean(1);hp=g-cv2.GaussianBlur(g[:,None],(0,0),18)[:,0];Y=850+int(hp.argmax());no[Y-62:Y+24]=1
    no[:,:250]|=False
  T={}
  for i,(n,x,y) in enumerate(TAB):
    m=(np.isin(part,(0,3)) if i in(0,3) else part==i).astype(np.uint8);k=5 if i in(0,2,7,9) else 3;e=m if i==4 else cv2.erode(m,np.ones((k,k)));w=(e*1.+m*.03)*(~no)
    s=w>0;q=np.clip((u[s]*x).astype(int),0,x-1)*y+np.clip((v[s]*y).astype(int),0,y-1)
    W=np.bincount(q,w[s],x*y);C=np.stack([np.bincount(q,w[s]*im[...,c][s],x*y) for c in range(3)],1)
    sc=np.minimum(1,3/np.maximum(W,1e-6));T[n]=fill((C*sc[:,None]).reshape(x,y,3).astype(np.float32),(W*sc).reshape(x,y).astype(np.float32),n not in('top','floor','wall')).astype(np.float16)
  return fr,T
def shade(d,fr,L):
  N,P,M,A=buf(d,fr);part,u,v=param(fr,N,P,M);o=np.zeros(part.shape+(3,),np.float32)
  for i,(n,_,_) in enumerate(TAB):
    m=part==i
    if m.any():o[m]=look(L[n],i,u,v)[m]
  a=np.clip(A,0,1);w=(a*(part>=0)).astype(np.float32);R=lambda q:cv2.resize(q,(1920,1080),interpolation=cv2.INTER_AREA)
  c=R(o*w[...,None]);k=R(w);c+=cv2.blur(c,(3,3))*.02;k+=cv2.blur(k,(3,3))*.02
  return np.dstack([np.clip(c/np.maximum(k,1e-5)[...,None],0,255),R(a.astype(np.float32))*255])
def drawone(a):
  d,out,fr=a;z=np.load(D+'/light.npz');cv2.imwrite(f'{out}/{fr:04d}.webp',np.round(shade(d,fr,{n:z[f'{n}_{fr}'].astype(np.float32) for n,_,_ in TAB})).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,96])
if __name__=='__main__':
  mode,d,o=sys.argv[1:4]
  with Pool(5) as p:
    if mode=='fit':
      R=dict(p.map(fitone,[(d,o,f) for f in FR if f not in BAD]));np.savez_compressed(D+'/light.npz',**{f'{n}_{f}':R[BAD.get(f,f)][n] for f in FR for n,_,_ in TAB})
    else:os.makedirs(o,exist_ok=True);p.map(drawone,[(d,o,f) for f in FR])
