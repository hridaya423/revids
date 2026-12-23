import cv2,numpy as np,json
from multiprocessing import Pool
cv2.setNumThreads(1)
# name, k (label index), clean first,last
SH=[('leaf',1,1058,1065),('pupil',2,1072,1081),('pcb',3,1087,1097),('diatom',4,1104,1113),('kiwi',5,1119,1129),('thistle',6,1136,1145),('lake',7,1153,1161),('beads',8,1168,1177),('cuttle',9,1184,1193),('terra',10,1200,1209),('rose',12,1232,1241),('beet',13,1248,1257),('gene',18,1328,1337),('blood',22,1392,1401),('aqua',23,1408,1417),('aster',26,1456,1465),('moz',27,1473,1481),('neb',28,1488,1496),('xray',29,1504,1510)]
def g(i):
    im=cv2.imread(f'f/{i:04d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_2).astype(np.float32); return cv2.GaussianBlur(im,(0,0),1.5)
def work(s):
    n,k,a,b=s; mid=(a+b)//2; r=g(mid); H,W=r.shape
    mk=cv2.resize(cv2.imread(f'mask/{mid:04d}.png',0),(W,H)); mask=np.where(mk>20,0,255).astype(np.uint8)
    P={mid:(1.,0.,0.,0.)}
    for rng in (range(mid+1,b+1),range(mid-1,a-1,-1)):
        m=np.eye(2,3,dtype=np.float32)
        for i in rng:
            _,m=cv2.findTransformECC(g(i),r,m,cv2.MOTION_AFFINE,(3,60,1e-6),mask,3)
            # frame(x)=ref(Mx) ; express as ref->frame similarity about centre
            A=np.vstack([m,[0,0,1]]); I=np.linalg.inv(A); sc=np.sqrt(np.linalg.det(I[:2,:2])); rot=np.degrees(np.arctan2(I[1,0],I[0,0])); c=I@[W/2-.25,H/2-.25,1]
            P[i]=(sc,rot,2*(c[0]-W/2+.25),2*(c[1]-H/2+.25))
    fr=np.array(sorted(P)); V=np.array([P[i] for i in fr]); x=fr-mid
    deg=[2 if n in('leaf','gene','pupil') else 1]*4
    if n in ('gene',): deg=[1,1,1,2]
    pol=[np.polyfit(x,V[:,j],deg[j]) for j in range(4)]
    res=[float(np.abs(np.polyval(pol[j],x)-V[:,j]).max()) for j in range(4)]
    return dict(n=n,k=k,a=a,b=b,mid=mid,pol=[p.tolist() for p in pol],res=res)
if __name__=='__main__':
    R=Pool(8).map(work,SH); json.dump(R,open('still.json','w'))
    for r in R: print(r['n'],r['mid'],[np.round(p,5).tolist() for p in r['pol']],np.round(r['res'],4).tolist())
