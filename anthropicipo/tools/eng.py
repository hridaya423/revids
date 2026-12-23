import json,cv2,numpy as np,subprocess

cv2.setNumThreads(1)
K=json.load(open('cur.json')); SF,KN=K['SERIF'],K['KERN']; SP=17.9
PL={c:[np.array(p) for p in l] for c,l in json.load(open('loops.json')).items()}
def layout(s):
    x=0;prev=None;at=[]
    for ch in s:
        if ch==' ': x+=SP+(-8 if prev=='f' else 0); prev=None; at.append(x); continue
        g=SF[ch]
        if prev: x+=SF[prev][2]+g[1]+KN.get(prev+ch,0)
        at.append(x); x+=g[0]; prev=ch
    return at,x
def mask(s,x,y,size,box,wt=0,blur=.55,tilt=0,left=False,U=4):
    X0,Y0,W,H=box; U=2 if size>2 else U; at,w=layout(s); l=x if left else x-w*size/2; a=np.radians(tilt); m=np.zeros((H*U,W*U),np.uint8); P=[]
    for ch,q in zip(s,at):
        if ch==' ': continue
        g=SF[ch]; L=[]
        for p in PL[ch]:
            X=l+q*size+(p[:,0]+g[3])/32*size-x; Y=-(p[:,1]+g[4])/32*size
            L.append(np.round(((np.c_[x+X*np.cos(a)-Y*np.sin(a)-X0,y+X*np.sin(a)+Y*np.cos(a)-Y0])*U-.5)*16).astype(np.int32))
        cv2.fillPoly(m,L,255,cv2.LINE_8,4); P+=L
    if wt:
        q=abs(wt)*U; lo=int(q); fr=q-lo; col=255 if wt>0 else 0; m1=m.copy()
        if lo: cv2.polylines(m,P,True,col,lo,cv2.LINE_8,4)
        cv2.polylines(m1,P,True,col,lo+1,cv2.LINE_8,4)
        m=cv2.addWeighted(m,1-fr,m1,fr,0)
    r=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.GaussianBlur(r,(0,0),blur) if blur>.2 else r
def frames(p,a,n):
    q=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{a/25:.3f}','-i',p,'-frames:v',str(n),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for i in range(n):
        b=q.stdout.read(6220800)
        if len(b)<6220800: return
        yield a+i,np.frombuffer(b,np.uint8).reshape(1080,1920,3)
def fit(O,P,s,x,y,size,col=(255,255,255),tilt=None,blur=.55,left=False,coarse=0,it=7,al=.95,free='xysawb'):
    at,w=layout(s); wt=0.; ti=tilt or 0.; C=np.array(col,np.float32)[::-1]
    pad=16+coarse; cx=x+(w*size/2 if left else 0); hw=w*size/2+pad; O_=0; X0=int(max(0,cx-hw)); X1=int(min(1920,cx+hw)); Y0=int(max(0,y-42*size-pad)); Y1=int(min(1080,y+14*size+pad)); box=(X0,Y0,X1-X0,Y1-Y0)
    p=P[Y0:Y1,X0:X1].astype(np.float32); d=O[Y0:Y1,X0:X1].astype(np.float32)-p; k=C-p
    add=col[0]>200
    if add: k=np.full_like(p,255.); room=255-p
    else: nk=np.sqrt((k*k).sum(2))+1e-3; d=((d*k).sum(2)/nk)[...,None]; k=nk[...,None]; room=np.full_like(k,1e9)
    al=al if not add else .84
    if coarse:
        t=(d.mean(2)/np.maximum(np.minimum(room,214).mean(2),20) if add else (d*k)[...,0]/((k*k)[...,0]+300)); m0=mask(s,x,y,size,box,left=left)[pad-8:-(pad-8),pad-8:-(pad-8)]
        r=cv2.matchTemplate(np.clip(t,0,1.2).astype(np.float32),m0,cv2.TM_CCOEFF_NORMED); _,v,_,q=cv2.minMaxLoc(r); x+=q[0]-(pad-8); y+=q[1]-(pad-8)
    if coarse>8:
        pad=16; cx=x+(w*size/2 if left else 0); hw=w*size/2+pad; a0,b0=X0,Y0; X0=int(max(a0,cx-hw)); X1=int(min(X1,cx+hw)); Y0=int(max(b0,y-42*size-pad)); Y1=int(min(Y1,y+14*size+pad)); d=d[Y0-b0:Y1-b0,X0-a0:X1-a0]; k=k[Y0-b0:Y1-b0,X0-a0:X1-a0]; room=room[Y0-b0:Y1-b0,X0-a0:X1-a0]; box=(X0,Y0,X1-X0,Y1-Y0)
    e0=float((d*d).mean())
    f=lambda **o: mask(s,**{**dict(x=x,y=y,size=size,box=box,wt=wt,blur=blur,tilt=ti,left=left),**o})
    for _ in range(it):
        m=f(); G=[];N=[]
        if 'x' in free: G+=[(f(x=x+.5)-f(x=x-.5))]; N+=['x']
        if 'y' in free: G+=[(f(y=y+.5)-f(y=y-.5))]; N+=['y']
        if 's' in free: G+=[(f(size=size*1.01)-f(size=size*.99))/.02]; N+=['s']
        if 'w' in free: G+=[(f(wt=wt+.5)-f(wt=wt-.5))]; N+=['w']
        if 'b' in free: G+=[(f(blur=blur+.15)-f(blur=max(.21,blur-.15)))/.3]; N+=['b']
        if tilt is not None: G+=[(f(tilt=ti+.2)-f(tilt=ti-.2))/.4]; N+=['t']
        pr=al*m[...,None]*k; ok=(pr<room).ravel() if add else slice(None); A=[(al*g[...,None]*k).ravel()[ok] for g in G]+[(m[...,None]*k).ravel()[ok]]; N=N+['a']; A=np.stack(A,1); r=(d-np.minimum(pr,room)).ravel()[ok]
        lam=np.diag([{'x':1,'y':1,'s':10,'w':300,'b':300,'t':1,'a':10}[q] for q in N]).astype(np.float64)
        z=np.linalg.solve((A.T@A).astype(np.float64)+lam,(A.T@r).astype(np.float64)); z=dict(zip(N,z))
        c=lambda q,l: float(np.clip(z.get(q,0),-l,l)); x+=c('x',3); y+=c('y',3); size*=1+c('s',.03); wt=float(np.clip(wt+c('w',1),-6,6)); blur=float(np.clip(blur+c('b',.8),.3,14)); ti+=c('t',1); z_=max(abs(z.get('x',0)),abs(z.get('y',0)),20*abs(z.get('s',0)),abs(z['a'])*2,abs(z.get('w',0))*.3); al=float(np.clip(al+c('a',.2),0,1.02))
        if z_<.03: break
    m=f(); e=float(((d-np.minimum(al*m[...,None]*k,room))**2).mean())
    return dict(x=round(x,1),y=round(y,1),s=round(size,4),a=round(al,3),w=round(wt,2),b=round(blur,2),t=round(ti,2),q=round(1-e/max(e0,.01),3))
