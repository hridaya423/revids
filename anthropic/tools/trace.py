import cv2,numpy as np,json,subprocess,re,os,sys
from multiprocessing import Pool
cv2.setNumThreads(1); U=3
TH=[.125,.375,.625,.86]; CU=[.25,.5,.75,1.]
A=cv2.imread('paperA.png').astype(np.float32); B=cv2.imread('paperB.png').astype(np.float32)
T7=np.array([[.2126,.7152,.0722]])
def rd(f): return cv2.imread(f'f/{f:04d}.jpg').astype(np.float32)
def pot(m):
    h,w=m.shape
    r=subprocess.run(['potrace','-b','svg','-t','12','-O','1.2','-u','4','-a','1.1','-o','-','-'],input=b'P4\n%d %d\n'%(w,h)+np.packbits(m,axis=1).tobytes(),capture_output=True).stdout.decode()
    return ''.join(' '.join(p.split()) for p in re.findall(r' d="([^"]+)"',r)),h
def trace(a,x0,y0,peak=None,th=TH,sm=.45):
    a=np.pad(a,4); x0-=4;y0-=4
    s=cv2.GaussianBlur(a,(0,0),sm) if sm else a
    q=a[a>.5]; p=float(np.percentile(q,60)) if q.size>30 else float(a.max()) if peak is None else peak
    if peak: p=peak
    b=cv2.resize(s,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC); o=[]
    for t in th: d,h=pot(b>t*p); o.append(d)
    return [x0,round(y0+h/U,2),round(p,3),o]
def P0(f):
    m=MIX[f]; k=min(1,max(0,m[0])); return A+(B-A)*k
LIGHT={}
def P(f):
    p=P0(f)
    if not 98<=f<=123: return p+np.float32(MIX[f][1:4])
    F=rd(f); d=((p-F)@T7.T)[...,0]; bad=cv2.dilate((d>(16 if f<118 else 20 if f<122 else 34)).astype(np.uint8),np.ones((9 if f<112 else 25,)*2)); w=(1-bad).astype(np.float32); D=(F-p)*w[...,None]; n=0;q=0
    for s,k in((16,1),(60,.02),(200,.0004)): n=n+cv2.GaussianBlur(D,(0,0),s)*k; q=q+cv2.GaussianBlur(w,(0,0),s)*k
    l=np.clip(cv2.resize(n/np.maximum(q,1e-7)[...,None],(48,27),interpolation=cv2.INTER_AREA),-32,30); LIGHT[f]=l; return p+cv2.resize(l,(1920,1080),interpolation=cv2.INTER_LINEAR)
def fitmix(f):
    F=rd(f); q=lambda X:cv2.resize(cv2.GaussianBlur(X,(0,0),3),(240,135),interpolation=cv2.INTER_AREA)
    a,b,x=q(A),q(B),q(F); m=np.ones((135,240),bool); m[35:95,15:225]=False
    if 118<=f<=123:
        m[:]=False; m[:4]=True; m[-4:]=True
        o=(x-a-(b-a)*.6)[m]; return f,[.6]+np.median(o,0).round(2).tolist()
    D=(b-a)[m]; y=(x-a)[m]; X=np.zeros((D.size,4)); X[:,0]=D.ravel()
    for c in range(3): X[c::3,c+1]=1
    k,*_=np.linalg.lstsq(X,y.ravel(),rcond=None); return f,[round(float(v),3) for v in k]
INKF=list(range(0,124))+list(range(1518,1800))
MIX={}
def ink(f):
    F=rd(f); 
    if 120<=f<124: F=cv2.imread(f'plate7/{f:04d}.png').astype(np.float32)
    p=P(f); L=(p-F)@T7.T; I=(p-np.float32(INK[1] if 1000<f<1677 else INK[0]))@T7.T; D=np.clip((L/I)[...,0],0,1); r={}
    win=None
    if f>1519 or 1<=f<100:
        q=rd(f-1); dv=((cv2.GaussianBlur(F-q,(0,0),.7)@T7.T)[...,0]/I[...,0]); m0=(D>.3)|(cv2.GaussianBlur(p-q,(0,0),.7)[...,1]/I[...,0]>.3)
        if np.abs(dv)[m0].mean()<.035: return f,None,None
    if 104<=f<=123:
        e={**{i:4 for i in range(104,112)},112:5,113:6,114:7,115:9,116:11,117:13,118:15,119:18,120:20,121:22,122:26,123:30}[f]
        pad=80; g=cv2.copyMakeBorder((D>.28).astype(np.uint8),pad,pad,pad,pad,cv2.BORDER_REPLICATE); 
        g[:pad]=0;g[-pad:]=0
        gc=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((5 if f<112 else 9 if f<117 else 61,)*2)) 
        n,l,st,_=cv2.connectedComponentsWithStats(gc); fill=[]
        best=1+int(np.argmax(st[1:,4])); w=(l==best).astype(np.uint8)
        c,_=cv2.findContours(w,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); w=cv2.drawContours(w*0,c,-1,1,-1)
        inn=cv2.erode(w,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*e+1,)*2))[pad:-pad,pad:-pad]; out=cv2.dilate(w,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*(e if f<118 else int(e*1.7))+1,)*2))[pad:-pad,pad:-pad]
        # nearest interior colour, mirrored
        d,li=cv2.distanceTransformWithLabels(1-inn,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); py,px=np.where(inn==1); lut=np.zeros((li.max()+1,2),np.int32); lut[li[py,px]]=np.c_[py,px]; by,bx=lut[li][...,0],lut[li][...,1]
        Y,X=np.mgrid[0:1080,0:1920]; my=np.clip(2*by-Y,0,1079);mx=np.clip(2*bx-X,0,1919); ok=inn[my,mx]==1; V=np.where(ok[...,None],F[my,mx],F[by,bx])
        Vb=np.where(inn[...,None]==1,F,V); s=cv2.GaussianBlur(Vb,(0,0),4); V=np.where(inn[...,None]==1,F,s)
        dd=(p-V); a=np.clip(((p-F)*dd).sum(2)/np.maximum((dd*dd).sum(2),100),0,1); a=np.where(a<.3,cv2.GaussianBlur(a.astype(np.float32),(0,0),e/4),a); a=np.clip((a-.035)/.965,0,1); a[inn==1]=1; a[out==0]=0
        cv2.imwrite(f'wpl/{f:04d}.png',np.clip(V,0,255).round().astype(np.uint8))
        y,x=np.where(out); x0,y0,x1,y1=x.min(),y.min(),x.max()+1,y.max()+1
        ap=cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_REPLICATE); th=[(k+.5)/16 for k in range(16)]
        win=trace(ap,-60,-60,peak=1.,th=th,sm=.6); D=D*(out==0)
    n,l,st,_=cv2.connectedComponentsWithStats((D>.3).astype(np.uint8)); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>=6]).astype(np.uint8)
    D=D*(cv2.dilate(keep,np.ones((9,9) if f<113 or f>1000 else (31,31)))>0); y,x=np.where(D>.05); t=None
    if len(x)>40:
        x0,y0,x1,y1=x.min(),y.min(),x.max()+1,y.max()+1; t=trace(D[y0:y1,x0:x1],int(x0),int(y0),peak=1. if f<113 or f>1000 else None,sm=.45)
        if f>=113 and f<1000:
            q=8; t=trace(D[y0:y1,x0:x1],int(x0),int(y0),peak=1.,th=[.06,.18,.31,.44,.56,.69,.82,.94])
    return (f,t,win,LIGHT[f]) if f in LIGHT else (f,t,win)
def word(f):
    a=cv2.imread(f'al/{f:04d}.png',0).astype(np.float32)/255; x,y=OFF[str(f)]
    g=str(f-1)
    if OFF.get(g)==[x,y]:
        b=cv2.imread(f'al/{f-1:04d}.png',0).astype(np.float32)/255
        if b.shape==a.shape and np.abs(cv2.GaussianBlur(a-b,(0,0),.7))[(a>.3)|(b>.3)].mean()<.035: return f,None
    a[a<.07]=0; return f,trace(a,x,y)
def sec(f):
    F=rd(f); r=[]
    for x0,y0,x1,y1 in((520,360,900,480),)+(((915,495,1115,610),) if f>=647 else ()):
        a=((F[y0:y1,x0:x1]@T7.T)[...,0]-13)/(242.); a=np.clip(a,0,1); a[a<.06]=0; r.append(trace(a,x0,y0))
    return f,r
def init(m,i,o):
    global MIX,INK,OFF; MIX,INK,OFF=m,i,o
if __name__=='__main__':
    os.makedirs('wpl',exist_ok=True); os.makedirs('plate7',exist_ok=True)
    def Mx(kr,kb):
        kg=1-kr-kb; return np.array([[kr,kg,kb],[-kr/(2*(1-kb)),-kg/(2*(1-kb)),.5],[.5,-kg/(2*(1-kr)),-kb/(2*(1-kr))]])
    M=np.linalg.inv(Mx(.2126,.0722))@Mx(.299,.114)
    for f in range(120,124): x=cv2.imread(f'plate/{f:04d}.png').astype(np.float64)[...,::-1]@M.T; cv2.imwrite(f'plate7/{f:04d}.png',np.clip(x[...,::-1],0,255).round().astype(np.uint8))
    with Pool(9) as p: MIX=dict(p.map(fitmix,INKF))
    F=rd(1660); L=F@T7.T; INK=np.median(F[(cv2.erode((L[...,0]<60).astype(np.uint8),np.ones((3,3))))>0],0); F=rd(60);L=F@T7.T; I2=np.median(F[(cv2.erode((L[...,0]<60).astype(np.uint8),np.ones((5,5))))>0],0); print('ink',INK,I2); INK=[I2.tolist(),INK.tolist()]
    OFF=json.load(open('al/off.json'))
    with Pool(9,init,(MIX,INK,OFF)) as p:
        i=p.map_async(ink,INKF,chunksize=4); w=p.map_async(word,[int(k) for k in OFF],chunksize=8); s=p.map_async(sec,range(624,662))
        i=i.get();w=w.get();s=s.get()
    json.dump(dict(ink={f:t for f,t,_ in i},win={f:v for f,_,v in i if v},word=dict(w),sec=dict(s),mix=MIX,ink_bgr=INK),open('trace.json','w'),separators=(',',':'))
    d=json.load(open('trace.json')); print({k:len(json.dumps(v))//1000 for k,v in d.items()})
