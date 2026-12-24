"""collage: clean photo stills (text removed), measured text, right edge of the grey card"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2,fit
from track import C,Y
from co1 import at
E={int(k):v for k,v in json.load(open('ref/z/co_ER.json')).items()}
for f in range(1913,1938):
    r=int(at('F',f)[0]*41.15+at('F',f)[1])-3;r=min(r,1916);v=Y(f)[295:343,:r].mean(0);k=np.where(v<249.5)[0];i=int(k[-1]) if len(k) else None
    if i: lo=v[i-6:i-2].mean();hi=v[i+4:i+8].mean() if i+4<r else 254;z=v[i-3:i+5];E[f]=round(float(i-2+ (np.clip((hi-z)/(hi-lo),0,1)).sum()-1),2)
print({f:(v,) for f,v in E.items() if v and f<1956})
from scipy.interpolate import CubicSpline
ks=[f for f in range(1922,1946) if not 1934<=f<=1937];P=CubicSpline(ks,[E[f] for f in ks])
for f in range(1934,1938): E[f]=round(float(P(f)),2)
json.dump(E,open('ref/z/co_ER.json','w'))
S='A lighter fit for longer days.'
R={'A':[((-131,622,480,84),'longer days.',(80,626,262,72)),((-130,-150,480,42),None,0)],'C':[((440,690,260,90),'Pendel',(455,695,235,75)),((1270,690,150,90),'Arc',(1285,695,125,75))],'F':[((100,775,780,95),S,(110,785,750,75))],'G':[((590,665,1030,115),S,(600,672,1000,100))]}
O={}
for k,L in R.items():
    z=np.load(f'ref/z/mos{k}.npz');im,bad=z['im'],z['bad'];ox,oy,q=z['o'];lum=im@np.array([.0722,.7152,.2126],np.float32)
    big=cv2.inpaint(np.clip(im,0,255).astype(np.uint8),bad.astype(np.uint8),3,cv2.INPAINT_TELEA) if bad.any() else im
    M=np.zeros(bad.shape,np.uint8);n=25
    th=lum-cv2.morphologyEx(cv2.GaussianBlur(lum,(3,3),0),cv2.MORPH_OPEN,np.ones((n,n)))
    for (x,y,w,h),t,_ in L:
        s=np.s_[max(0,int((y-oy)*q)):int((y+h-oy)*q),max(0,int((x-ox)*q)):int((x+w-ox)*q)];M[s]=(th[s]>42)&~bad[s]
    M=cv2.dilate(M,np.ones((9,9)));u=np.clip(im,0,255).astype(np.uint8);u[bad]=big[bad]
    bg=cv2.inpaint(u,M,6,cv2.INPAINT_TELEA);bl=cv2.GaussianBlur(bg,(0,0),3);mm=cv2.GaussianBlur(cv2.dilate(M,np.ones((3,3))).astype(np.float32),(0,0),1.5)[...,None];bg=(bg*(1-mm)+bl*mm).astype(np.uint8)
    cv2.imwrite(f'assets/co{k}.webp',bg,[cv2.IMWRITE_WEBP_QUALITY,95]);O[k]=[float(ox),float(oy),float(q),bg.shape[1],bg.shape[0]]
    bl=bg.astype(np.float32)@np.array([.0722,.7152,.2126],np.float32);a=np.clip((lum-bl)/(247-bl),0,1)*(M>0);A=np.repeat((a*255).astype(np.float32)[...,None],3,2)
    fit.C=lambda f,A=A:A
    for _,t,b in L:
        if not t: continue
        roi=[int((b[0]-ox)*q),int((b[1]-oy)*q),int(b[2]*q),int(b[3]*q)]
        r,_=fit.one((0,roi,t,'merri',{'opsz':100,'bg':(0,0,0),'col':(255,255,255)}))
        print(k,t,'x',round(r['x']/q+ox,2),'y',round(r['y']/q+oy,2),'size',round(r['size']/q,2),'ls',round(r['ls']/q,3),'w',r['w'],r['ratio'])
    cv2.imwrite(f'ref/z/cl{k}.png',cv2.resize(np.vstack([bg,A.astype(np.uint8)]),None,fx=.45,fy=.45,interpolation=3))
json.dump(O,open('ref/z/co_o.json','w'))
g=[cv2.imread(f'ref/z/cl{k}.png') for k in 'ACFG'];H=max(i.shape[0] for i in g);cv2.imwrite('ref/z/a.png',np.hstack([cv2.copyMakeBorder(i,0,H-i.shape[0],0,0,0) for i in g]))
