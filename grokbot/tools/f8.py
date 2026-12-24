import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import Y
c=json.load(open('ref/t/chatmsg.json'));c0=c['v'][715-647][1];T=Y(715)[470:530]
for f in range(716,723):
    g=c['v'][f-647][1]-c0;best=[]
    I=Y(f)[470:530]
    # columns still left of the chart panel
    pan=json.load(open('ref/t/chartx.json'));X=pan['v'][f-pan['a']][1] if isinstance(pan['v'][0],list) else pan['v'][f-pan['a']]
    for d in np.arange(g-10,g+40,.25):
        xs=np.arange(8,446);u=xs-0+0;m=(xs+d>1)&(xs+d<min(1900,700))
        lim=int(np.where(np.median(Y(f)[300:460],0)<250)[0][0]) if (np.median(Y(f)[300:460],0)<250).any() else 1900
        m=(xs+d>1)&(xs+d<lim-3)
        if m.sum()<15: continue
        src=xs[m]+d;a=np.floor(src).astype(int);w=src-a;v=I[:,a]*(1-w)+I[:,a+1]*w;best.append((np.abs(v-T[:,xs[m]]).mean(),d,int(m.sum())))
    b=min(best) if best else None;print(f,'mine',round(g,1),'best',b,'panel',X)
    if b and b[0]<8: c['v'][f-647][1]=round(c0+float(b[1]),2)
json.dump(c,open('ref/z/chatmsg_new.json','w'))
