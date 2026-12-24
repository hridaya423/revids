import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import track,reg,C,Y
if __name__=='__main__':
    r=track('c2',775,(100,440,1200,630),746,829,scale=False,ks=[1.]);v=r['v'];print([ (746+i,q[1:]) for i,q in enumerate(v)][::6]);json.dump(r,open('ref/t/c2raw.json','w'))
    # grid in frame 745 and 746
    for f,rows in((745,(200,)),(746,(300,)),(795,(700,))):
        I=Y(f);h=np.median(I[:,1500:1900] if f==745 else I[:,1700:1900],1)
        d=np.convolve(h,[-.5,1,-.5],'same');print(f,'h lines',[(y,round(float(-d[y]),1)) for y in range(2,1078) if d[y]<-4])
        c=np.median(I[380:420],0) if f==745 else np.min(I[480:520],0);d=c-np.convolve(np.pad(c,12,'edge'),np.ones(25)/25,'valid');print(f,'v',[(x,round(float(-d[x]),1)) for x in range(1920) if d[x]<-3])
    # curves
    def blue(f):
        I=C(f);m=(I[:,:,0]-I[:,:,2]);o=[]
        for x in range(0,1920,20):
            col=np.clip((m[:,x]-130)/108,0,1);ys=np.where(col>.5)[0]
            if len(ys): o.append((x,round(float((col*np.arange(1080))[ys[0]-2:ys[-1]+3].sum()/col[ys[0]-2:ys[-1]+3].sum()+.5),2),len(ys)))
        return o
    b=blue(745);print('745 blue',b[14:][::4]);b=blue(829);print('829 blue',b[::6])
