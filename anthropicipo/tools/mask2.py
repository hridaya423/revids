from eng import *
from multiprocessing import get_context
B=json.load(open('braille.json')); E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); full=(0,0,1920,1080)
W={(t,n):r for t,n,r in json.load(open('fit2_words.json'))}
def sc(n):
    s=B['S']['bot']; ks=sorted(map(int,s)); v=s[str(n)] if n<392 else 1.87
    d=1-1.0297/v; return v,1/(1-1.3*d)
CELL=lambda text,x0,y0,p,dx,dy:[(x0+i*p+(j//3)*dx,y0+(j%3)*dy) for i,ch in enumerate(text) for j in range(6) if (ord(ch)-0x2800)>>j&1]
TOP=CELL('⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍',112-180.55,188.3,180.55,63.6,61.4); BOT=CELL('⠗⠎⠞⠥⠧⠺⠭⠽',74.5,860.7,238.95,84.2,81.8)
def go(n):
    m=np.zeros((1080,1920),np.uint8)
    def put(s,x,y,z,k,**o): 
        q=(mask(s,x,y,z,full,**o)>.15).astype(np.uint8); m[:]=np.maximum(m,cv2.dilate(q,E(k)))
    for a,b,*l in K['LETTERS']:
        if a<=n<=b:
            for c,x,y,z,al in l: put(c,x,y,z,23,left=True)
    for a,b,*l in K['EXPOSURES']:
        if a<=n<=b:
            for z,x,y,t,al in l: put('unreachable?',x,y,z,21,tilt=t)
    if 394<=n<=436:
        g=lambda t:min((abs(k-n),r['x'],r['y'],r['s']) for (w,k),r in W.items() if w==t and r['q']>.9)[1:]
        put('Map',*g('Map'),25); put('an',*g('an'),25)
        if n>=399: put('entire',*g('entire'),25)
    if 445<=n<=479: r=W['brain?',n]; put('brain?',r['x'],r['y'],r['s'],21)
    if 345<=n<=393:
        sb,st=sc(n)
        for P,(cx,cy),s,r in ((TOP,(960,540),st,20.4),(BOT,(1051,776),sb,27.7)):
            sg=float(np.interp(n,[345,350,360,368,372,376,384,391,393],[3,3.6,6,7.3,11,12.5,13.5,14,20]))
            for x,y in P: cv2.circle(m,(int(round(cx+(x-cx)*s)),int(round(cy+(y-cy)*s))),int(r*s+2.3*sg+3),1,-1)
        w=next((w for w in K['WORDS'] if w['in']<=n<=w['out']),None)
        if w: k=w['keys'][0]; put(w['text'],k[1],k[2],w['size'],23)
        for a,b,d in K['BRAILLE']:
            if a<=n<=b:
                for x,y,_ in d: cv2.circle(m,(int(x),int(y)),12,1,-1)
    cv2.imwrite(f'mask2/{n:04d}.png',m*255); return m.mean()
N=list(range(175,191))+list(range(364,394))+list(range(406,414))+list(range(437,480))+list(range(591,601))
if __name__=='__main__':
    print(len(N),max(get_context('fork').Pool(7).map(go,N)))
    T=[]
    for n in (178,184,376,384,392,406,412,439,445,460,595,599):
        a=cv2.imread(f'f/{n:04d}.jpg'); a[cv2.imread(f'mask2/{n:04d}.png',0)>0]//=3; T.append(cv2.resize(a,(480,270)))
    cv2.imwrite('mk.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,12,4)]))
