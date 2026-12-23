from eng import *; from multiprocessing import get_context; Pool=get_context("fork").Pool
J={}
def add(n,*a,**k): J.setdefault(n,[]).append((a,k))
def key(t,n):
    r=t[0]
    for k in t:
        if k[0]<=n: r=k
    return r
for i,w in enumerate(K['WORDS']):
    for n in range(w['in']-1,w['out']+2):
        if 'type' in w:
            k=key(w['keys'],n); c=key(w['type'],n)[1]; add(n,w['text'][:c],k[1]-layout(w['text'])[1]*w['size']/2,k[2],w['size'],coarse=6,left=True,tag=w['text']); continue
        k=key(w.get('keys') or w['zoom'],n); add(n,w['text'],k[1],k[2],w.get('size') or k[4],coarse=6,tag=w['text'])
for n in range(393,438): add(n,'Map',414,240,1.4,coarse=40,tag='Map'); add(n,'entire',1281,900,1.4,coarse=40,tag='entire')
for n in range(624,662):
    k=key(K['SECURE'],n); add(n,'Secure',k[1],k[2],k[3],coarse=5,tag='Secure')
    if n>645: add(n,'our',1014,586.6,1.117,coarse=5,tag='our')
for a,b,x,y,t,bl,*z in K['GIANT']:
    for n in range(a,b+1): add(n,'second?',x,y,z[0] if z else 4.36,coarse=8,tilt=t,blur=bl,tag='GIANT')
for a,b,*l in K['LETTERS']:
    for n in range(a,b+1):
        for i,(c,x,y,z,al) in enumerate(l): add(n,c,x,y,z,coarse=5,left=True,free='xyb',tag=f'L{i}{c}')
D=(29,27,22); G={1535:39.3,1536:63.2,1537:74.5,1538:81.3,1539:85.3,1540:87.7,1541:88.8,1607:89.2,1608:88.7,1609:87.6,1610:85.5,1611:83,1612:79.4,1613:75.3,1614:67.9,1615:56.5,1616:34.5}
L=lambda s: layout(s)[1]*.762
for n in range(1518,1677):
    g=13.6 if n<1535 or n>1616 else G.get(n,89); q=dict(col=D,left=True,coarse=4)
    add(n,'What',658-g-L('What'),507.4,.762,tag='What',**q); add(n,'make of this moment,',658+L('we')+g,507.4,.762,tag='make1',**q)
    if n<1544 or n>1604: add(n,'we',658,507.4,.762,tag='we',**q)
    if n>=1630:
        x=585.4
        for t in ('will','make','this','moment.'): add(n,t,x,597.2,.762,tag=t+'2',**{**q,'coarse':12}); x+=L(t)+13.6
def seg(ns):
    o=[]
    import os; R=os.environ.get('SRC'); Z=frames(R,ns[0],ns[-1]-ns[0]+1) if R else None
    for n,P in frames('plate.mp4',ns[0],ns[-1]-ns[0]+1):
        O=next(Z)[1] if R else None
        if n not in J: continue
        if not R: O=cv2.imread(f'f/{n:04d}.jpg')
        for a,k in J[n]:
            k=dict(k); t=k.pop('tag')
            try: r=fit(O,P,*a,**k)
            except Exception as e: r=dict(q=-9,err=str(e))
            o.append([t,n,r])
    return o
if __name__=='__main__':
    import sys; sel=sys.argv[1]; J={n:[q for q in v if (q[1]['tag']=='GIANT')==(sel=='giant')] for n,v in J.items()}; J={n:v for n,v in J.items() if v}
    if sel=='giant': J={n:v for n,v in J.items() if n%2==0}
    N=sorted(J); S=[];c=[]
    for n in N:
        if c and (n-c[0]>=12 or n-c[-1]>3): S.append(c); c=[]
        c.append(n)
    S.append(c)
    R=[x for q in Pool(3 if sel=='giant' else 6).imap_unordered(seg,S) for x in q]; R.sort(key=lambda r:(r[1],r[0])); json.dump(R,open(f'fit2_{sel}{"_n" if __import__("os").environ.get("SRC") else ""}.json','w'))
    import collections; g=collections.OrderedDict()
    for t,n,r in R: g.setdefault(t,[]).append((n,r))
    for t,l in g.items(): t[0]!='L' and print(t,l[0][0],l[-1][0],'q med',np.median([r['q'] for _,r in l]),'w',np.median([r.get('w',0) for _,r in l]),'b',np.median([r.get('b',0) for _,r in l]),[ (n,r['q'],r.get('a')) for n,r in l if r['q']<.8][:8])
