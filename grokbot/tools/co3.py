"""collage: average each photo over the frames where it is in the clear"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from track import C as IM
from co1 import at,row
E=json.load(open('ref/z/co_edges.json'));B={int(k):v for k,v in E['B'].items()}
BOX={'A':(-140,-150,415.35,717.65,1.1,1902,1934),'C':(397.68,53.05,1477.28,1200,1,1904,1954),'F':(41.15,-75,948.4,905.65,1,1914,1968),'G':(422.86,0,1784.78,840.94,1,1955,1984)}
def eR(f): return None
def mos(k):
    x0,y0,x1,y1,q,a,b=BOX[k];x0i,y0i=int(np.floor(x0))-2,int(np.floor(y0))-2;w,h=int((x1-x0i+3)*q),int((y1-y0i+3)*q)
    gx,gy=np.meshgrid((np.arange(w)+.5)/q-.5+x0i,(np.arange(h)+.5)/q-.5+y0i);S=np.zeros((h,w,3));N=np.zeros((h,w));sm=max(at(k,f)[0] for f in range(a,b+1))
    inn=(gx+.5>x0+1.5)&(gx+.5<x1-1.5)&(gy+.5>y0+1.5)&(gy+.5<y1-1.5)
    for f in range(a,b+1):
        s,x,y=at(k,f);mx=(s*gx+x).astype(np.float32);my=(s*gy+y).astype(np.float32);ok=inn&(mx>1)&(mx<1917)&(my>1)&(my<1077)
        if k=='C' and B.get(f) and B[f][0]: ok&=~((mx<B[f][0]+4)&(my<B[f][1]+4))
        if k=='F': ok&=~((mx<(ER.get(f) or 0)+4)&(my<353))
        if k=='G' and f>1979: ok&=True
        W=ok*(s/sm)**40+ok*1e-7*(s/sm)**3
        S+=cv2.remap(IM(f),mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)*W[...,None];N+=W
    out=S/np.maximum(N,1e-30)[...,None];bad=(N==0)
    np.savez_compressed(f'ref/z/mos{k}.npz',im=out.astype(np.float32),bad=bad,o=np.array([x0i,y0i,q]))
    v=np.clip(out,0,255).astype(np.uint8);v[bad]=(255,0,255);cv2.imwrite(f'ref/z/mos{k}.png',v);print(k,w,h,'uncovered',bad.mean().round(3))
from track import Y
from co1 import cross
ER={}
for f in range(1913,1969):
    if f<1938: ER[f]=E['E'][str(f)][0];continue
    tx=at('F',f)[1];p=562.34+.6436*(tx+223.56);p-=max(0,1945-f)*4
    i0=max(0,int(p-45));i1=min(1919,int(p+45))
    if i1-i0<20: ER[f]=None;continue
    v=Y(f)[322:344,i0:i1].mean(0);g=-(v[4:]-v[:-4]);j=int(np.argmax(g));z=v[max(0,j-3):j+9];ER[f]=float(cross(z,i0+max(0,j-3),rise=False) or i0+j+2)
json.dump(ER,open('ref/z/co_ER.json','w'))
if __name__=='__main__':
    print({f:(round(v,1),round(v-562.34-.6436*(at('F',f)[1]+223.56),1)) for f,v in ER.items() if v})
    from concurrent.futures import ProcessPoolExecutor
    cv2.setNumThreads(2)
    with ProcessPoolExecutor(4) as ex: list(ex.map(mos,'ACFG'))
    g=[cv2.copyMakeBorder(q,0,900-q.shape[0],0,0,0) for q in (cv2.resize(i,None,fx=.6,fy=.6,interpolation=3) for i in (cv2.imread(f'ref/z/mos{k}.png') for k in 'ACFG'))]
    cv2.imwrite('ref/z/a.png',np.hstack(g))
