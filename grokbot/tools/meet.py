import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from track import C,Y,reg
from bots import trace,enc
WH=(254,254,254);BL=(16,132,254)
def run(p):
    a,b,near=p;out=[];bots=[];pv=None
    for f in range(a,b+1):
        I=C(f);z=90 if f<430 else 130 if f<436 else 190 if f<600 else 280;bx=(int(near[0]-z),int(near[1]-z),2*z,2*z)
        t=trace(f,bx,BL,WH if f<434 else (233,243,254),near=near,gate=110);near=t[2];P=np.vstack(t[0]);l,r,tp,bt=P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max();cy=int((tp+bt)/2);bots.append([enc(t[0]),enc(t[1])])
        def edge(line,thr=5):   # first departure from the starting colour, then darkest pixel of the border
            d=np.abs(line-np.median(line[:4],0)).max(1);i=int(np.argmax(d>thr));s=line.sum(1);j=i+int(np.argmin(s[i:i+4]));return j
        row=lambda y,x0,x1,st:np.median(I[y-4:y+5,x0:x1:st] if st>0 else I[y-4:y+5,x0:x1:st],0)
        L=int(l)-5-edge(row(cy,int(l)-5,0,-1));Rr=1917-edge(row(cy,1917,int(r),-1)) if f<440 or True else 0
        X=Rr-40;col=lambda x,y0,y1,st:np.median(I[y0:y1:st,x-4:x+5],1)
        if f<434: T=int(bt)-200+edge(col(Rr-34,int(bt)-200,int(bt)+60,1))
        else: T=int(tp)+20-edge(col(Rr-50,int(tp)+20,200,-1))
        Bt=int(bt)+4+edge(col(int((l+r)/2)-0,int(bt)+4,1078,1))
        o=[L+.5,T+.5,Rr-L,Bt-T];k=None
        if 426<=f<=440:
            y=930; line=I[y-3:y+4,:L-3].mean(0)[::-1];d=np.abs(line-254).max(1);R=L-4-int(np.argmax(d>12))
            xs=slice(R-330,R-180);v=I[:1078,xs].mean(1).max(1)[::-1];q=1077-int(np.argmax(v<215));k=[R+1,q+1]
        c=I[Bt-60:Bt-40,Rr-70:Rr-45].reshape(-1,3).mean(0)[::-1];out.append([o,k,[round(float(v)) for v in c]]);
    return a,out,bots
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(run,[(410,440,(1238,770)),(441,490,(1350,1000-20)),(491,535,(1350,720)),(536,580,(1350,720)),(630,646,(1070,720))]))
    M=sum([r[1] for r in R[:4]],[]);B=sum([r[2] for r in R[:4]],[])
    for f in list(range(410,452,2))+[500,570,574,576,578,580]: print(f,M[f-410])
    for i,q in enumerate(R[4][1]): print(630+i,q)
    json.dump({'a':410,'v':[m[0] for m in M]},open('ref/t/mbox.json','w'));json.dump({'a':630,'v':[m[0] for m in R[4][1]]},open('ref/t/mbox2.json','w'))
    json.dump({'a':410,'v':[m[2] if i>20 else [254,254,254] for i,m in enumerate(M)]},open('ref/t/mcol.json','w'))
    json.dump({'a':410,'v':[m[1] for m in M]},open('ref/t/mkai.json','w'))
    json.dump({'a':410,'v':B},open('ref/b/meet.json','w'));json.dump({'a':630,'v':R[4][2]},open('ref/b/meet2.json','w'))
    p,e=reg(646,(80,890,930,120),500,(.735,560,295));print('tb 646->500',p,e)
