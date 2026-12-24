"""headphone shot: text cut line per frame, panel edge, clean photo stills, clean plate video"""
import sys,json;sys.path.insert(0,'tools')
from track import Y,C
from patch import enc
from fit import fit
import numpy as np,cv2
g=json.load(open('ref/t/_g2.json'));g1={1452:1138.83,1453:1042.82,1454:933.46,1455:810.66,1456:674.41,1457:524.74,1458:361.94,1459:186.6,1460:0,1461:-194.85}
x={int(k):v for k,v in g.items()};x.update({f:v+390.21+x[1462] for f,v in g1.items()})
def left(f,row=400):
    r=Y(f)[row-40:row+40].mean(0);m=np.where(r<200)[0];m=m[m>1650];return m[0]+ (r[m[0]]-130)/254 if len(m) else None
l0=[left(f) for f in(1450,1451,1452)];print('left',l0);x[1451]=x[1452]+l0[1]-l0[2];x[1450]=x[1452]+(l0[0] or 1935)-l0[2]
pan=[[1,round(x[f],2),0] for f in range(1450,1516)];json.dump({'a':1450,'v':pan},open('ref/t/gal.json','w'))
E={}
for f in range(1444,1461):
    r=np.median(np.r_[Y(f)[5:200],Y(f)[860:1075]],0);r=np.convolve(np.pad(r,12,mode='edge'),np.ones(25)/25,'valid')
    k=np.where(r<252.1)[0];E[f]=int(k[-1])+1 if len(k) else 0
print('edge',E)
tb=(520,228,880,95);tx,ty,tw,th=tb;ink=lambda f:Y(f)[ty:ty+th,tx:tx+tw]<150
T=ink(1441)&ink(1443);cut={}
yy,xx=np.nonzero(T)
for f in range(1443,1456):
    I=ink(f)[yy,xx];best=None
    for b in np.arange(-.3,.31,.03):
        u=xx+b*(yy-47);o=np.argsort(u);s=I[o].astype(int);score=np.r_[0,np.cumsum(s)]+np.r_[np.cumsum((1-s)[::-1])[::-1],0];k=int(score.argmax())
        c=(u[o][k-1]+(u[o][min(k,len(o)-1)]))/2 if k else u[o][0]
        if best is None or score[k]>best[0]: best=(int(score[k]),float(c),float(b))
    cut[f]=(round(best[1]+tx,1),round(best[2],2));print(f,cut[f],best[0],len(xx))
json.dump({'edge':E,'cut':cut},open('ref/z/hp.json','w'))
H=json.load(open('ref/t/hpt.json'))
def paint(f,I):
    I=I.copy()
    if f>=1446: I[:,E[f]:]=254
    if f>1454: return I
    dy=H['v'][f-1413][2] if f<=1443 else 0
    m=np.zeros(I.shape[:2],np.uint8);a=int(ty+dy)-6
    L=Y(f)[a:a+th+12,tx-6:tx+tw+6];k=(L<244)
    if f>1443:
        c,b=cut[f];X,Yy=np.meshgrid(np.arange(tx-6,tx+tw+6),np.arange(a,a+th+12));k&=(X+b*(Yy-ty-47))<c+2
    else:
        pass
    m[a:a+th+12,tx-6:tx+tw+6]=k*255
    if f<1420: # keep the band: only near the text line
        pass
    m=cv2.dilate(m,np.ones((7,7)));return cv2.inpaint(I,m,5,cv2.INPAINT_TELEA)
enc('headphones',range(1413,1461),paint,crf=13)
def still(f,box,out,rows,skip=None):
    X,y,w,h=box;im=cv2.imread(f'ref/f/{f:04d}.png')[y:y+h,X:X+w];l=im.astype(float)@[.0722,.7152,.2126];m=np.zeros((h,w),np.uint8)
    for (a,b,c,d) in rows:
        s=l[b:d,a:c];bg=cv2.medianBlur(s.astype(np.uint8),31).astype(float);m[b:d,a:c]=(s-bg>14)*255
    m=cv2.dilate(m,np.ones((5,5)));cv2.imwrite(out,cv2.inpaint(im,m,4,cv2.INPAINT_TELEA),[cv2.IMWRITE_WEBP_QUALITY,97])
still(1460,(624,231,493,621),'assets/ad1.webp',[(160,25,340,70),(50,550,450,605)])
still(1475,(112,262,584,590),'assets/ad2.webp',[(35,275,155,325),(480,275,550,325)])
still(1475,(767,231,499,621),'assets/ad3.webp',[(160,10,340,60),(40,560,460,612)])
still(1514,(int(round(1337+x[1514])),327,1920-int(round(1337+x[1514])),525),'assets/ad4.webp',[(15,235,185,290),(510,235,900,295)])
print('ad4 x',1337+x[1514],1337+x[1515])
fit([(1441,(525,235,870,85),'A lighter fit for longer days','merri',{'opsz':18}),(1413,(525,340,870,95),'A lighter fit for longer days','merri',{'opsz':18})])
W=(255,255,255)
fit([(1460,(790,255,180,45),'Pendel Arc','merri',{'opsz':18,'col':W,'bg':(85,120,155)}),(1475,(140,540,130,45),'Pendel','merri',{'opsz':18,'col':W}),(1475,(590,540,75,45),'Arc','merri',{'opsz':18,'col':W}),(1475,(930,240,175,50),'Pendel Arc','merri',{'opsz':18,'col':W}),(1475,(800,790,430,55),'A lighter fit for longer days.','merri',{'opsz':18,'col':W}),(1512,(1090,565,170,45),'Pendel Arc','merri',{'opsz':18,'col':W}),(1475,(110,228,155,28),'Ad · 1080×1080','inter'),(1475,(772,196,158,28),'Ad · 1080×1350','inter'),(1475,(1342,293,158,28),'Ad · 1920×1080','inter')])
