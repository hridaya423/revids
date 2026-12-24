import json,base64,cv2,numpy as np
P='js/dots-data.js'
t=open(P).read();o=json.loads(t[12:].rstrip().rstrip(';'));D=json.load(open('dots.json'))
RS=[0,.13,.22,.31,.40,.5,.62]
def cells(L): c=np.frombuffer(base64.b64decode(L['c']),np.uint8).reshape(-1,7,3).astype(int);return [(tuple(a),q) for a,q in zip(L['ij'],c)]
def store(n,l,C):
    if l not in o[n]: return
    o[n][l]['ij']=base64.b64encode(bytes(v+4 for a,_ in C for v in a)).decode();o[n][l]['c']=base64.b64encode(np.array([q for _,q in C],np.uint8).tobytes()).decode()
false=lambda q:all(q[s][2]<218 and q[s][2]-q[s][1]<76 for s in(3,4))
for n in('64','65','66','67','68','69'):
    I=cv2.imread(f'f/{int(n):04d}.png').astype(float)[...,::-1];F=D[n];M=F['main'];p=M['p']
    keep=[];drop=0;C0=cells(M)
    if n=='65':
        C1=[]
        for a,q in C0:
            x,y=a[0]*p+M['x'],a[1]*p+M['y']
            if x<335 and q[3][2]<200 and 0<=int(x)<1280:
                m=np.median(I[max(0,int(y)-5):int(y)+6,max(0,int(x)-5):int(x)+6].reshape(-1,3),0);q=np.tile(m.round().astype(int),(7,1)) if m[2]<150 else np.array([m.round().astype(int)]*2+[[20,136,250]]*5)
            C1.append((a,q))
        C0=C1
    for a,q in C0:
        y=a[1]*p+M['y'];x=a[0]*p+M['x']
        if y>440 and false(q): drop+=1
        else: keep.append((a,q))
    store(n,'main',keep)
    W=F['white'];wp=W['p'];have=cells(W);add=[]
    have=[(a,q) for a,q in have if not(a[1]*wp+W['y']<450 and 540<a[0]*wp+W['x']<740)]
    S={a for a,_ in have};mc=np.array([(a[0]*p+M['x'],a[1]*p+M['y']) for a,_ in keep])
    if drop>10:
        YY,XX=np.mgrid[0:720,0:1280]+.5
        for j in range(int((440-W['y'])/wp),int((740-W['y'])/wp)+1):
            for i in range(-1,int((1300-W['x'])/wp)+1):
                x,y=i*wp+W['x'],j*wp+W['y']
                if (i,j) in S or y<440 or y>735 or not -8<x<1290: continue
                if np.hypot(*(mc-[x,y]).T).min()<.55*p: continue
                x0,x1,y0,y1=max(0,int(x-wp)),min(1280,int(x+wp)),max(0,int(y-wp)),min(720,int(y+wp));d=np.hypot(XX[y0:y1,x0:x1]-x,YY[y0:y1,x0:x1]-y)/wp;R=I[y0:y1,x0:x1]
                c=R[d<.33];k=R[(d>.62)&(d<.72)]
                if len(c)<20 or len(k)<5: continue
                m=np.median(c,0)
                if m.sum()-np.percentile(k.sum(1),25)<30 or m[0]<35: continue
                add.append(((i,j),np.tile(m.round(),(7,1))))
    store(n,'white',have+add)
    if 'btn' in F: store(n,'btn',[(a,q) for a,q in cells(F['btn']) if not(q[3].sum()-q[0].sum()>60 or a[0]*F['btn']['p']+F['btn']['x']<1105)])
    pd=0
    if 'panel' in F:
        C=cells(F['panel']);K=[]
        for a,q in C:
            if q[3].sum()-q[0].sum()>60 or q[4].sum()-q[0].sum()>90 or q[0].sum()>380:
                x,y=a[0]*F['panel']['p']+F['panel']['x'],a[1]*F['panel']['p']+F['panel']['y'];m=np.median(I[max(0,int(y)-4):int(y)+5,max(0,int(x)-4):int(x)+5].reshape(-1,3),0);pd+=1
                if m[1]>95: continue
                q=np.tile(m.round().astype(int),(7,1))
            K.append((a,q))
        store(n,'panel',K)
    print(n,'main false',drop,'white added',len(add),'panel dropped',pd)
open(P,'w').write('window.DOTS='+json.dumps(o,separators=(',',':'))+';\n')
