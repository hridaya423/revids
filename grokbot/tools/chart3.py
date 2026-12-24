import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import C,Y
def cent(l,i,w=6): s=l[i-w:i+w+1];b=(s[0]+s[-1])/2;d=np.clip(b-s,0,None);return float((d*np.arange(i-w,i+w+1)).sum()/d.sum()+.5)
l=np.sort(Y(745)[380:440],0)[8:28].mean(0);D=[cent(l,x) for x in(285,783,1281,1780)];print('dash745',D)
l=np.sort(Y(746)[472:545],0)[8:30].mean(0);E=[cent(l,x) for x in(640,1302)];print('dash746',E)
v=np.median(Y(745)[:,int(D[0])-1:int(D[0])+2],1);print('dash rows745',[int(y) for y in range(370,840) if v[y]<240 and v[y-1]>=240][:12]);
v=np.median(Y(746)[:,1300:1304],1);print('dash rows746',[int(y) for y in range(450,560) if (v[y]<238)!=(v[y-1]<238)])
OFF=dict((746+i,q[1]) for i,q in enumerate(json.load(open('ref/z/off.json'))['v']))
def curves(f,xs,ys,test,wmax=26):  # follow local extremum of darkness per curve
    I=C(f)[:,:,::-1];P=[]
    for x in xs:
        a=I[:,max(0,x-1):x+2].mean(1);P.append(a)
    return P
def follow(f,x0,x1,y,step,kind):
    I=C(f);out=[]
    for x in range(x0,x1,step):
        a=I[:,x-2:x+3].mean(1);y0=int(y)
        if kind=='b': d=np.clip((a[:,0]-a[:,2]-130)/108,0,1)
        else:
            g=a@np.array([.1,.6,.3]);lo=np.minimum(g[:-28],g[28:]);d=np.zeros(1080);d[14:-14]=np.clip(lo-g[14:-14],0,60)
        s=slice(max(0,y0-14),min(1080,y0+15));w=d[s]
        if w.max()<(.4 if kind=='b' else 3): continue
        w=np.where(w>w.max()*.4,w,0);y=float((w*np.arange(s.start,s.stop)).sum()/w.sum()+.5);out.append((x+.5,round(y,2)))
    return out
if __name__=='__main__':
    k=float((E[1]-E[0])/((D[3]-D[0])/3));print('k',k)
    B1=follow(746,4,420,985,16,'b');print('b746',B1[:3],B1[-1]);
    B2=follow(746,820,1916,682,16,'b');B3=follow(829,1160,1840,562,20,'b')
    c=OFF[746]*0;s=-OFF[829]
    b=B1+B2+[(x+s,y) for x,y in B3 if x+s>1930]
    G1=follow(746,340,560,887,16,'g');G2=follow(746,760,1916,915,16,'g');G3=follow(829,1160,1700,1007,20,'g')
    P1=follow(746,200,560,984,16,'g');P2=follow(746,760,1916,1000,16,'g');P3=follow(829,1160,1700,1037,20,'g')
    for n,q in(('b',b),('g',G1+G2+[(x+s,y) for x,y in G3 if x+s>1930]),('p',P1+P2+[(x+s,y) for x,y in P3 if x+s>1930])): print(n,len(q),q[::10],q[-1]);globals()['_'+n]=q
    # start of curves from frame 745 mapped to 746 world
    tx=E[0]-k*D[1];ty=464.67-k*369.05;print('map',k,tx,ty)
    a=follow(745,290,500,770,16,'b');print('745 blue mapped',[(round(x*k+tx,1),round(y*k+ty,1)) for x,y in a][::3]);g=follow(745,290,480,679,24,'g');p=[];print([(round(x*k+tx,1),round(y*k+ty,1)) for x,y in g+p])
    for n,q,st in(('b',_b+[(x*k+tx,y*k+ty) for x,y in a[:6]],0),('g',_g+[(x*k+tx,y*k+ty) for x,y in g[:5]],0),('p',_p,0)):
        q=np.array(q);u=(q[:,0]-1200)/1300;w=np.ones(len(q))
        for _ in range(12): cf=np.polyfit(u,q[:,1],7,w=w);r=np.abs(np.polyval(cf,u)-q[:,1]);w=1/(1+(r/.8)**2)
        xs=np.linspace(-22.8,2529,45);ys=np.polyval(cf,(xs-1200)/1300);print(n,'res',np.median(r),r.max(),'ys',ys[::6].round(1));globals()['F'+n]=np.c_[xs,ys].round(2).tolist()
    json.dump(dict(b=Fb,g=Fg,p=Fp,k=k,tx=tx,ty=ty),open('ref/z/fitc.json','w'))
    json.dump(dict(b=_b,g=_g,p=_p,k=k,tx=tx,ty=ty,a=[(x*k+tx,y*k+ty) for x,y in a],g0=[(x*k+tx,y*k+ty) for x,y in g],p0=[(x*k+tx,y*k+ty) for x,y in p]),open('ref/z/curves.json','w'))
