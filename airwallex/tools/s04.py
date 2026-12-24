from lib import *
from kit import *
from s03 import grids
box=lambda n,r:np.clip(frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2],0]/245,0,1)
def ink4(n,r): return 1-box(n,r)
F["ink4"]=ink4
def build():
    fr=range(101,111); B={}
    for n in fr:
        c=box(n,(0,0,1920,1080)); row=c[:,700:760].mean(1) if 0 else c[:,640]; ys=np.where(c[:,640]>.6)[0]; xs=np.where(c[ys[0]+6]>.6)[0]
        a,b=ys[0],ys[-1]; l,r=xs[0],xs[-1]
        pc=lambda v:float(np.clip((v-.18)/.82,0,1)) if v<.97 else 0
        # outer partial rows/cols
        B[n]=[float(l-c[a+20,l-1]*(c[a+20,l-1]>.36)),float(a-c[a-1,640:660].mean()*(c[a-1,640:660].mean()>.36)),0,0]; B[n][2]=float(r+1+c[a+20,r+1]*(c[a+20,r+1]>.36))-B[n][0]; B[n][3]=float(b+1+c[b+1,640:660].mean()*(c[b+1,640:660].mean()>.36))-B[n][1]
    print(B)
    b=B[110]; r=(int(b[0])+4,int(b[1])+4,int(b[2])-8,int(b[3])-8); d,lo,sz=grab("your",ink4(110,r),r)
    T={}
    for n in fr:
        b=B[n]; r=(int(b[0])+4,int(b[1])+4,int(b[2])-8,int(b[3])-8); c=ink4(n,r); q=ink(c); s=(q[2]-q[0])/sz[0]
        p,e=fit(c,d,[r[0]+q[0],r[1]+q[1],s],r,pyr=(3,0)); T[n]=[float(v) for v in p]; print(n,p.round(3),round(e,3))
    s=Scene("s04",101,110,(0,0,0),"your"); H,V=grids(fr); grid(s,"grid-h",H,0); grid(s,"grid-v",V,1)
    s.rect("card",B,CR); s.word("your","your",T,tuple(int(v) for v in frame(108)[560:566,880:884].mean((0,1))) if 0 else (0,0,0)); s.write()
if __name__=="__main__": build()
