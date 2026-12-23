import cv2,numpy as np,json,base64,os
from multiprocessing import Pool
from dissolve_fit import L,D
cv2.setNumThreads(1)
G=np.array([[-1.0128,-.0025,1902.149],[0,-1.0146,1101.226],[0,0,1]]); GW={1499:(.56,.199,.199),1500:(.264,.526,.147),1501:(.123,.73,.079),1502:(.037,.864,.026),1503:(0,.941,0)}
MW={int(k):v for k,v in json.load(open('mixw.json')).items()}; IM={}
def mat(r,f): return np.vstack([np.array(r['m'][str(f)],float).reshape(3,2).T,[0,0,1]])
def w(r,M):
    if r['n'] not in IM: IM[r['n']]=cv2.imread(D+r['n']+'.jpg').astype(np.float32)
    return cv2.warpAffine(IM[r['n']],M[:2],(1920,1080),flags=cv2.INTER_LINEAR)
def layers(f):
    for i,r in enumerate(L):
        if r['a']<=f<=r['b'] or (r['n']=='xray' and 1511<=f<=1517): return [(i,mat(r,f),1.)]
    for i,(A,B) in enumerate(zip(L,L[1:])):
        if B['k']==A['k']+1 and A['b']<f<B['a']:
            if f in GW: a,b,g=GW[f]; return [(i,mat(A,f),a),(i+1,mat(B,f),b)]+([(i,G@mat(A,f),g)] if g else [])
            if f in MW: a,b=MW[f]; return [(i,mat(A,f),min(a,1)),(i+1,mat(B,f),min(b,1))]
            return [(i,mat(A,f),1.)]
def go(f):
    q=layers(f); 
    if not q: return None
    C=sum(w(L[i],M)*a for i,M,a in q); F=cv2.imread(f'f/{f:04d}.jpg').astype(np.float32); o=[[i,[round(float(v),6) for v in M[:2].T.ravel()],round(a,3)] for i,M,a in q]
    if f>1510: return f,o,None,0,0
    p=f'mask/{f:04d}.png'; m=(cv2.dilate(cv2.imread(p,0),np.ones((5,5)))==0).astype(np.float32) if os.path.exists(p) else np.ones((1080,1920),np.float32); R=(F-C)*m[...,None]; k=(0,0)
    d=cv2.GaussianBlur(R,k,16)/np.maximum(cv2.GaussianBlur(m,k,16),.05)[...,None]; d=np.clip(cv2.resize(d,(48,27),interpolation=cv2.INTER_AREA),-32,60); E=F-C-cv2.resize(d,(1920,1080),interpolation=cv2.INTER_LINEAR)
    h=cv2.GaussianBlur(E,k,2)[m>0]; g=(F-cv2.GaussianBlur(F,k,2))[m>0].std(); g2=(C-cv2.GaussianBlur(C,k,2))[m>0].std()
    return f,o,base64.b64encode((d[...,::-1]+32).round().astype(np.uint8).tobytes()).decode(),round(float(np.abs(h).mean()),2),round(float(np.sqrt(max(0,g*g-g2*g2))),2)
if __name__=='__main__':
    r=[x for x in Pool(8).map(go,range(1053,1518)) if x]; S={}
    for i,s in enumerate(L):
        g=[x[4] for x in r if len(x[1])==1 and x[1][0][0]==i and x[2]]; S[s['n']]=round(float(np.median(g)),2)
    print('grain',S); print('worst',sorted(((x[3],x[0]) for x in r),reverse=True)[:16])
    json.dump(dict(names=[s['n'] for s in L],grain=list(S.values()),f={x[0]:[x[1],x[2]] for x in r}),open('montage.json','w'),separators=(',',':'))
