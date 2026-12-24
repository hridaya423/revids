import sys,json,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
from track import C,Y
from bots import trace,enc
WH=(254,254,254)
def circ(p):
    A=np.c_[2*p,np.ones(len(p))];s=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0];return [round(float(s[0]),2),round(float(s[1]),2),round(float(np.sqrt(s[2]+s[0]**2+s[1]**2)),2)]
def run(a):
    f,cfg=a;fg=cfg['fg'];yc=cfg['yc'](f);L,R=cfg['x'];o={}
    row=slice(int(yc-75),int(yc+75))
    # card
    if cfg.get('bg'):
        t=trace(f,(L-60,max(0,int(yc-230)),R-L+120,1000),WH,cfg['bg'],tol=.05,edge=False,gate=60)
        p=np.vstack([q for q in t[0] if cv2.contourArea(q.astype(np.float32))>9e3]);o['card']=[round(float(v),2) for v in (p[:,0].min(),p[:,1].min(),np.ptp(p[:,0]),np.ptp(p[:,1]))]
    else:
        r=Y(f)[int(yc)-8:int(yc)+8].mean(0);l=L-60+int(np.argmin(r[L-60:cfg['lx'](f)]));q=cfg['rx'](f);e=q+int(np.argmin(r[q:R+60]))
        c=Y(f)[int(yc-160):int(yc-60),(l+e)//2-40:(l+e)//2+40].mean(1);top=int(yc-160)+int(np.argmin(c));o['card']=[l+.5,top+.5,e-l,0]
    x0=o['card'][0];x1=x0+o['card'][2]
    # red button
    yt=o['card'][1] if cfg.get('bg') else yc-90
    t=trace(f,(int(x1-260),int(yt),260,250 if cfg.get('bg') else 180),(232,56,62),WH,tol=.05,gate=70,edge=False);red=None
    if t and cv2.contourArea(max(t[0],key=len).astype(np.float32))>300:
        red=circ(np.vstack(t[0]));yc=red[1];g=trace(f,(int(red[0]-red[2]*.7),int(red[1]-red[2]*.7),int(red[2]*1.4),int(red[2]*1.4)),(254,254,254),(232,56,62),pick=False,tol=.08,gate=200,edge=False);o['x']=enc(g[0]+g[1]) if g else ''
    o['red']=red
    # grey buttons
    xs=x1-(100 if red else 20);B=[];reg=(int(x0+190),int(yc-90),int((red[0]-red[2]-2 if red else x1-40)-x0-190),180);x,y,w,h=reg
    im=cv2.GaussianBlur(Y(f)[y:y+h,x:x+w],(0,0),1);sat=C(f)[y:y+h,x:x+w];s=sat.max(2)-sat.min(2)
    m=((im<248.3)&(s<30)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n):
        if st[i,4]<900 or abs(st[i,2]-st[i,3])>12: continue
        c,_=cv2.findContours((lab==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=c[0][:,0].astype(float)+.5+[x,y];q=circ(c);q[2]=round(q[2]+.5,2);B.append(q)
    B.sort()
    if red and cfg.get('dx') and len(B)!=3: B=[[round(red[0]+d,2),red[1],round(red[2]*(1 if red[2]>70 else 1.1),2)] for d in cfg['dx']];o['syn']=1
    o['btn']=B
    ic=[]
    for q in B:
        k=q[2]*.62;g=trace(f,(int(q[0]-k),int(q[1]-k),int(2*k),int(2*k)),(82,84,85),(242,242,242),pick=False,tol=.07,edge=False,gate=90);ic.append(enc(g[0]+g[1]) if g else '')
    o['ic']=ic
    # bot + wave
    lim=B[0][0]-B[0][2]-4 if B else x1-60
    t=trace(f,(int(x0+15),int(yc-85),int(min(220,lim-x0-15)),170),fg,WH,tol=.08,gate=65,edge=False)
    if t:
        o['bot']=[enc(t[0]),enc(t[1])];bx=np.vstack(t[0])[:,0].max()+3
        g=trace(f,(int(bx),int(yc-60),int(lim-bx),120),cfg['wave'],WH,pick=False,tol=.05,gate=120,edge=False);o['wave']=enc(g[0]+g[1]) if g else ''
    if cfg.get('tall'):
        cx,cy,cw,ch=o['card'];y0=int(yc+85);h=int(cy+ch-y0)
        if h>12:
            t=trace(f,(int(cx+20),y0,int(cw-22),h),fg,WH,tol=.05,edge=False,gate=60)
            if t and cv2.contourArea(max(t[0],key=len).astype(np.float32))>900:
                p=np.vstack(t[0]);o['bub']=[round(float(v),2) for v in (p[:,0].min(),p[:,1].min(),np.ptp(p[:,0]),np.ptp(p[:,1]))]
            yb=int(o['bub'][1]+85) if 'bub' in o else y0
            if cy+ch-yb>14 and cfg.get('grey',0)<=f:
                im=Y(f)[yb:int(cy+ch-3),int(cx+8):int(cx+cw-10)];m=(cv2.GaussianBlur(im,(0,0),1)<250.6).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(m)
                if n>1:
                    i=1+int(np.argmax(st[1:,4]))
                    if st[i,4]>1500 and st[i,0]<80: o['gb']=[int(st[i,0]+cx+8),int(st[i,1]+yb),int(st[i,2]),int(st[i,3])]
    return f,o
def go(name,a,b,cfg):
    fs=list(range(a,b+1))
    with ProcessPoolExecutor(8) as ex: R=dict(ex.map(work,[(name,f) for f in fs],chunksize=4))
    V=[R[f] for f in fs]
    import re
    def rel(p,c): return re.sub(r'M(-?\d+) ?(-?\d+)',lambda m:'M%d %d'%(int(m[1])-round(c[0]*10),int(m[2])-round(c[1]*10)),p)
    for o in V:
        o['ic']=[rel(p,b) for p,b in zip(o['ic'],o['btn'])]
        if o['red'] and o.get('x'): o['x']=rel(o['x'],o['red'])
    ok=cfg['ok']
    for i in range(3):
        m=R[ok[i]]['ic'][i] if ok[i] else None
        for f in fs:
            if m and f>=(ok[i] if name in('w1','w3') else a+(30 if i==0 and name=='w2' else 0)) and i<len(R[f]['ic']): R[f]['ic'][i]=m
    mx=R[fs[-1] if name!='w3' else 1625]['x']
    for f in fs:
        if R[f]['red'] and R[f]['red'][2]>70: R[f]['x']=mx
    prev=None
    for f in fs:   # hold a shape while its pixels do not change
        o=R[f]
        if prev and 'bot' in o and 'bot' in R[prev]:
            c=o['card'];x,y=int(c[0]+20),int(o['btn'][0][1]-70);d=np.abs(Y(f)[y:y+140,x:x+190]-Y(prev)[y:y+140,x:x+190]).max()
            if d<16: o['bot']=R[prev]['bot'];o['wave']=o['wave'] if len(o.get('wave',''))!=len(R[prev].get('wave','')) else R[prev]['wave'];continue
        prev=f
    json.dump({'a':a,'v':V},open(f'ref/t/{name}.json','w'),separators=(',',':'));print(name,len(json.dumps(V))//1024,'kb')
    print('synth',[f for f in fs if 'syn' in R[f]],'nobub',[f for f in fs if 'bub' not in R[f]][-3:],'gb',[f for f in fs if 'gb' in R[f] and 'bub' in R[f]][:14])
    for f in fs[::max(1,len(fs)//3)]: o=R[f];print(f,o['card'],o['red'],o['btn'],'bot' in o,len(o.get('wave','')),o.get('bub'),o.get('gb'))
I=np.interp
CFG={'w1':(220,268,dict(ok=(0,262,262),fg=(16,132,254),wave=(16,120,240),yc=lambda f:541,x=(250,1700),lx=lambda f:int(I(f,[220,221,222,225,240,268],[620,480,420,330,300,290])),rx=lambda f:int(I(f,[220,221,222,223,225,240,250,268],[1400,1520,1500,1560,1590,1600,1620,1600])))),
'w2':(301,380,dict(grey=325,ok=(345,345,345),dx=(-639.8,-426.4,-213.1),fg=(16,132,254),wave=(16,120,240),bg=(231,243,253),tall=1,yc=lambda f:float(I(f,[301,302,304,310,324,328,332,380],[430,400,394,385,378,345,325,321])),x=(150,1780))),
'w3':(1537,1626,dict(grey=9999,ok=(1625,1580,1580),dx=(-523.7,-349,-174.4),fg=(255,103,0),wave=(245,80,30),bg=(254,240,232),tall=1,yc=lambda f:float(I(f,[1537,1585,1590,1595,1626],[540,540,500,480,478])),x=(250,1680))),
'w4':(1734,1832,dict(ok=(1800,1800,1800),dx=(-523.7,-349,-174.4),fg=(255,103,0),wave=(245,80,30),bg=(254,240,232),tall=1,yc=lambda f:float(I(f,[1734,1738,1745,1800,1832],[400,370,365,340,330])),x=(250,1680)))}
def work(a): n,f=a;return run((f,CFG[n][2]))
if __name__=='__main__':
    for n in sys.argv[1:]: go(n,*CFG[n])
