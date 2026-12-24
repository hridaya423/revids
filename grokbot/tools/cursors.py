"""Cursor arrow + helper bot over busy UI: find both green blobs by size in each frame, then outline them."""
import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from scipy import ndimage as nd
from bots import alpha,trace,enc
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def one(a):
    f,roi,fg,A,B=a;x,y,w,h=roi;al=alpha(f,roi,fg,(254,254,254),True,110);im=cv2.GaussianBlur(cv2.imread(f'ref/f/{f:04d}.png')[y:y+h,x:x+w].astype(np.float32),(0,0),.7);l,n=nd.label((al>.55)&(np.abs(im-np.array(fg[::-1],np.float32)).max(2)<70));out=[0,0];info=[]
    for i,s in enumerate(nd.find_objects(l)):
        hh,ww=s[0].stop-s[0].start,s[1].stop-s[1].start;ar=int((l[s]==i+1).sum())
        if ar<150 or max(hh,ww)>170: continue
        fill=ar/(hh*ww);edge=s[0].stop>=h-1 or s[1].stop>=w-1 or s[0].start<1 or s[1].start<1
        info.append((ar,round(fill,2),ww,hh))
        k=0 if (A[0]<ar<A[1] and fill<.72) else 1 if (B[0]<ar<B[1] or edge and fill>.6 and ar>300) else None
        if k is None: continue
        bx=(max(0,x+s[1].start-8),max(0,y+s[0].start-8),ww+16,hh+16);bx=(bx[0],bx[1],min(bx[2],1920-bx[0]),min(bx[3],1080-bx[1]))
        t=trace(f,bx,fg,(254,254,254),near=(x+(s[1].start+s[1].stop)/2,y+(s[0].start+s[0].stop)/2),gate=130)
        if t and (not out[k] or ar>out[k][0]): out[k]=(ar,[enc(t[0]),enc(t[1])] if t[1] else [enc(t[0])])
    return f,out,info
def run(na,nb,a,b,roi,fg,A,B):
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(one,[(f,roi(f) if callable(roi) else roi,fg,A,B) for f in range(a,b+1)]))
    for k,n in enumerate((na,nb)):
        json.dump({'a':a,'v':[r[1][k][1] if r[1][k] else 0 for r in R]},open(f'ref/b/{n}.json','w'));print(n,'missing',[(r[0],r[2]) for r in R if not r[1][k]][:12])
if __name__=='__main__':
    T=json.load(open('ref/t/cvb.json'))['v'];GR=(1,188,166)
    run('ar3','cu3',1250,1277,(500,200,1000,880),GR,(1100,4300),(4301,14000))
    run('ar4','cu4',1278,1348,(lambda f:(100,60,1700,int(845+min(0,T[min(f-1278,len(T)-1)][2])))),GR,(1200,3800),(4000,14000))
    run('ar5','cu5',1464,1515,(0,150,1920,750),GR,(500,1900),(1901,12000))
    run('ar6','cu6',1655,1733,(400,300,1500,780),(255,103,0),(500,1900),(1901,12000))
