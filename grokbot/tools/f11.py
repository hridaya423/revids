import numpy as np,json
from PIL import Image
p='ref/z/fitc.json';F=json.load(open('ref/z/fitc_old.json'))
a=np.mean([np.asarray(Image.open(f'ref/f/{f:04d}.png').convert('L'),float) for f in range(822,829)],0)
def cross(c,y0,y1,t):
    s=1 if y1>y0 else -1
    for y in range(y0,y1,s):
        u,v=c[y],c[y+s]
        if u>=t>v: return y+(u-t)/(u-v)*s
X=np.arange(1000,1918,13);R=[(x,cross(a[:,x-2:x+3].mean(1),985,1070,214),cross(a[:,x-2:x+3].mean(1),1070,1010,231.5)) for x in X]
def fit(i):
    q=np.array([(r[0],r[i]) for r in R if r[i]]);k=np.ones(len(q),bool)
    for _ in range(4): c=np.polyfit(q[k,0],q[k,1],4);e=abs(np.polyval(c,q[:,0])-q[:,1]);k=e<1
    print(k.sum(),len(q),e[k].max());return c
g,l=fit(1),fit(2);w=6.75
o=lambda c,x:np.interp(x,[q[0] for q in F[c]],[q[1] for q in F[c]])
print([[round(np.polyval(q,x)+s-o(c,x+682),2) for x in(1000,1050,1100,1200)] for c,q,s in(('g',g,w),('p',l,-w))])
for c,q,s in(('g',g,w),('p',l,-w)):
    F[c]=[[x,y] if x<1730 else [x,float(np.polyval(q,x-682)+s)] for x,y in F[c]]
    if F[c][-1][0]<2580: F[c].append([2590,float(np.polyval(q,1908)+s)])
json.dump(F,open(p,'w'));print(F['g'][-4:],F['p'][-4:])
