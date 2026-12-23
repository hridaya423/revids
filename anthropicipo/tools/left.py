from eng import *; from multiprocessing import get_context
import sys; SRC=sys.argv[1] if len(sys.argv)>1 else ''
W={}
for t,n,r in json.load(open('fit2_words.json')):
    if r['q']>.6 and r['a']>.5 and n<1000 and t[0]!='L' and t not in('Secure','our'): W.setdefault(n,[]).append((t,r))
for w in K['WORDS']:   # fill any frames whose fit failed
    for n in range(w['in'],w['out']+1):
        if not any(t==w['text'] for t,_ in W.get(n,[])):
            k=[k for k in (w.get('keys') or w['zoom']) if k[0]<=n][-1]; W.setdefault(n,[]).append((w['text'],dict(x=k[1],y=k[2],s=w.get('size') or k[4],w=0)))
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def seg(ns):
    o=[]; new={166:'p0166',345:'p0345',394:'p0394',409:'p0409',433:'p0433',591:'p0591'}
    for n,P in frames(SRC,ns[0],ns[-1]-ns[0]+1):
        for t,r in W.get(n,[]):
            if t=='systems?': continue
            X=int(max(0,r['x']-640)); Y=int(max(0,r['y']-120)); b=[X,Y,min(1280,1920-X),min(170,1080-Y)]; m=mask(t,r['x'],r['y'],r['s'],b,blur=0); Q=P[Y:Y+b[3],X:X+b[2]].min(2)
            th=Q.astype(int)-cv2.morphologyEx(cv2.GaussianBlur(Q,(5,5),0),cv2.MORPH_OPEN,E(25)); hot=(Q>165)&(th>60); near=cv2.dilate((m>.3).astype(np.uint8),E(9))>0; far=(cv2.dilate((m>.3).astype(np.uint8),E(41))>0)&~near
            a,c=hot[near].mean(),hot[far].mean(); o.append((n,t,round(float(a),3),round(float(c),3)))
    return o
if __name__=='__main__':
    N=sorted(W); S=[];c=[]
    for n in N:
        if c and (n-c[0]>=20 or n-c[-1]>3): S.append(c);c=[]
        c.append(n)
    S.append(c); A=sorted(x for q in get_context('fork').Pool(6).map(seg,S) for x in q)
    print([x for x in A if x[2]>.006 and x[2]>1.8*x[3]])
