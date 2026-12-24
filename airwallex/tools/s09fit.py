from prof import *
import circ
def wm(n,r): x,y,w,h=r; return np.clip(frame(n)[y:y+h,x:x+w].min(-1)/244,0,1)
F["wm"]=wm
def cam(n):
    D,S=circ.circles(n,"dash"),circ.circles(n,"solid"); g=lambda L,lo,hi:[c for c in L if lo<c[2]<hi]
    return n,D,S
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(8) as p: R={n:(D,S) for n,D,S in p.map(cam,range(288,340))}
    X={}
    for n,(D,S) in R.items():
        if n<=299: X[n]=(min(S)[0]+1333.2) if n!=290 else S[0][0]+1333.2
        elif n<=317: X[n]=[s for s in S if abs(s[2]-464.8)<.15][0][0]-7.35
        elif n<=325: X[n]=min((d for d in D if d[3]>1000),key=lambda d:d[0])[0]+(1.6 if n<324 else 1.8)
        else: X[n]=[s for s in S if abs(s[2]-463.2)<.4][0][0]-1355.3
    X={n:round(float(v),2) for n,v in X.items()}; print(X); save("s09cam",X)
    P={}
    for nm,n,roi in (("are",288,(312,440,360,190)),("run",301,(733,440,300,180)),("by",314,(753,440,300,250)),("you",332,(590,440,380,250))):
        r=roi; d,lo,_=reg("d-"+nm,tmask(wm(n,r),r,4,blur=.3)); P[nm]=[float(lo[0]),float(lo[1]),1.]
    o=lambda nm:dict(init=P[nm],margin=9,tol=.25)
    J=[("are",range(288,305),"d-are","wm",o("are")),("run",range(301,326),"d-run","wm",o("run")),("run",range(300,289,-1),"d-run","wm",o("run")),("by",range(314,340),"d-by","wm",o("by")),("by",range(313,306,-1),"d-by","wm",o("by")),("you",range(332,340),"d-you","wm",o("you")),("you",range(331,316,-1),"d-you","wm",o("you"))]
    pool(J,"s09")
    r=(850,390,1000,260); d,lo,_=reg("finances",tmask(wm(236,r),r,4,blur=.3)); pool([("finances",[236,237],"finances","wm",dict(init=[float(lo[0]),float(lo[1]),1.],roi=(800,300,1120,400)))],"s07")
