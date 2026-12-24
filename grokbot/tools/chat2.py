import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from track import track,Y,C,reg
from bots import seq
def go(j): n,a,k=j;return n,track(n,*a,**k)
def rot(f):
    T=Y(970);best=(1e9,);x0,y0,w,h=1385,295,175,175
    gx,gy=np.meshgrid(np.arange(x0,x0+w,3.),np.arange(y0,y0+h,3.));P=T[gy.astype(int),gx.astype(int)];cx,cy=x0+w/2,y0+h/2;I=Y(f)
    def ev(a,s,dx,dy):
        c,q=np.cos(a),np.sin(a);mx=(cx+dx+s*(c*(gx-cx)-q*(gy-cy))).astype(np.float32);my=(cy+dy+s*(q*(gx-cx)+c*(gy-cy))).astype(np.float32);return float(np.abs(cv2.remap(I,mx,my,1)-P).mean())
    p=[0,1,0,0];st=[.12,.06,12,12]
    from itertools import product
    cand=min(((ev(a,s,dx,dy),(a,s,dx,dy)) for a in np.arange(-.36,.37,.06) for s in(.85,.92,1,1.04) for dx in(-8,0,8,16,24,32,40) for dy in(-10,0,10)));p=list(cand[1]);e=cand[0];st=[.03,.03,4,4]
    for _ in range(40):
        ok=False
        for i in range(4):
            for d in(1,-1):
                q=list(p);q[i]+=d*st[i];v=ev(*q)
                if v<e: e,p,ok=v,q,True
        if not ok: st=[z/2 for z in st]
    return f,[round(float(v),4) for v in p],round(e,2)
if __name__=='__main__':
    N=(330,325,560,50)
    for f,g in((860,(.97,20,-65)),(920,(2.47,-360,-549))): print(f,reg(675,N,f,g))
    print('comp860',reg(675,(60,840,820,220),860,(.97,20,0)));
    J=[('comp2',(860,(140,740,900,230),830,902),{}),('m1',(840,(400,10,900,95),830,868),{'maxerr':9}),('m2',(860,(390,390,760,90),830,884),{}),('m3',(980,(20,560,1550,240),874,994),{'maxerr':9}),('ht',(860,(375,550,85,85),838,874),{}),('hp',(860,(600,545,75,90),841,874),{}),('tp',(970,(1290,250,520,310),958,994),{})]
    with ProcessPoolExecutor(8) as ex:
        a=ex.map(go,J);r=list(ex.map(rot,range(958,964)))
        for n,v in a: json.dump(v,open(f'ref/t/{n}.json','w'));print(n,v['a'],v['v'][::max(1,len(v['v'])//7)])
    print(r)
    for n,x0,y0,k,b in(('heart',385,560,'ht',838),('phone',610,560,'hp',842)):
        t=json.load(open(f'ref/t/{k}.json'));o=[]
        for i,(s,x,y) in enumerate(t['v']):
            f=t['a']+i;X,Yy=int(s*(x0+30)+x),int(s*(y0+35)+y);o.append((f,[int(v) for v in C(f)[max(0,Yy-12):Yy+12,X-14:X+14].reshape(-1,3).min(0)[::-1]] if Yy>14 else 0))
        print(n,o[::3])
