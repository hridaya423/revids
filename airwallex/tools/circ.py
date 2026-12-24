from lib import *
def pts(n,kind):
    L=lum(n); br=cv2.dilate((L>90).astype(np.uint8),np.ones((9,9)))>0
    if kind=="dash": m=(L>10)&(L<90)&~br
    else: a=frame(n); m=(L>90)&(a.min(-1)>90)
    ys,xs=np.where(m); return np.c_[xs+.5,ys+.5],L[ys,xs]
def circles(n,kind,r0=452,tol=40):
    P,w=pts(n,kind); out=[]
    if kind=="solid":
        # drop text: keep pixels far from filled blobs
        L=lum(n); fat=cv2.dilate(cv2.morphologyEx((L>90).astype(np.uint8),cv2.MORPH_OPEN,np.ones((11,11))),np.ones((25,25)))>0; k=~fat[P[:,1].astype(int),P[:,0].astype(int)]; P,w=P[k],w[k]
    rng=np.random.default_rng(1)
    for _ in range(3):
        if len(P)<250: break
        best=(0,None)
        for t in range(500):
            a=P[rng.choice(len(P),3,False)]; A=np.c_[2*a,np.ones(3)]
            try: s=np.linalg.solve(A,(a**2).sum(1))
            except Exception: continue
            r=np.sqrt(max(0,s[2]+s[0]**2+s[1]**2))
            if abs(r-r0)>tol or abs(s[1]-540)>25: continue
            q=(np.abs(np.hypot(P[:,0]-s[0],P[:,1]-s[1])-r)<2.5).sum()
            if q>best[0]: best=(q,(s[0],s[1],r))
        if best[0]<200: break
        c=np.array(best[1])
        for i in range(12):
            d=np.hypot(P[:,0]-c[0],P[:,1]-c[1]); k=np.abs(d-c[2])<(4 if kind=="solid" else 2.5); Q=P[k]; ww=np.sqrt(w[k]); A=np.c_[2*Q,np.ones(len(Q))]*ww[:,None]; s=np.linalg.lstsq(A,(Q**2).sum(1)*ww,rcond=None)[0]; c=np.array([s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)])
        out.append((*np.round(c,2).tolist(),int(k.sum()))); d=np.hypot(P[:,0]-c[0],P[:,1]-c[1]); k=np.abs(d-c[2])>6; P,w=P[k],w[k]
    return out
def f(n): return n,circles(n,"dash"),circles(n,"solid")
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(8) as p:
        for r in p.imap(f,[236,237]+list(range(288,340))): print(r[0],"D",r[1],"S",r[2],flush=True)
