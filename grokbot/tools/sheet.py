import sys,cv2,numpy as np,argparse
a=argparse.ArgumentParser();a.add_argument('frames');a.add_argument('-c',default='0,0,1920,1080');a.add_argument('-n',type=int,default=5);a.add_argument('-w',type=int,default=480);a.add_argument('-o',default='ref/z/a.png');a.add_argument('-d',default='ref/f')
a=a.parse_args();fr=[]
for p in a.frames.split(','):
    if '-' in p:
        r,*s=p.split(':');b,e=map(int,r.split('-'));fr+=range(b,e+1,int(s[0]) if s else 1)
    else: fr.append(int(p))
x,y,w,h=map(int,a.c.split(','));out=[]
for f in fr:
    im=cv2.imread(f'{a.d}/{f:04d}.png');im=im[y:y+h,x:x+w]
    im=cv2.resize(im,(a.w,round(h*a.w/w)),interpolation=cv2.INTER_AREA if a.w<w else cv2.INTER_CUBIC)
    cv2.putText(im,str(f),(4,16),0,.5,(0,0,255),1,cv2.LINE_AA);out.append(cv2.copyMakeBorder(im,1,1,1,1,0,value=(200,200,0)))
while len(out)%a.n: out.append(np.zeros_like(out[0]))
cv2.imwrite(a.o,np.vstack([np.hstack(out[i:i+a.n]) for i in range(0,len(out),a.n)]))
