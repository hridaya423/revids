import cv2,numpy as np,json
from multiprocessing import Pool
cv2.setNumThreads(1)
N="GTC-triage-tool Crop-modeling-Queensland-farmers Ryan-space-hub-wormholes Verizon-network-security WHOI-oceanography MCFB-food-bank-maps Gardener-and-Son-rewilding Lake-Tahoe-lead-removal 800years-Indian-history Mingyang-cuddle-fish TerraByte-satellite-map Evidence-Action-safe-water Kiesow-rose-garden-guide AgroGuardAI-crop-pests Gorshkov-pothole-report Leo-postpartum-symptoms 53hrs-train-light-patterns Running-coach EB-Alzheimers-risk-gene Squidsoup-light-installations Avetraso-train-tracker Salmon-supply-and-demand Marathon-runner-blood-clot BK-aquarium-designs Defensive-plays-Game5 BLA-studios-robotic-welding-arm Guzman-asteroid-lab Mozilla-cyber-review SVO-universe-sim JZ-lung-cancer-drug".split()
Y0,Y1,X0,X1=500,580,420,1500; U=3
def crop(i): return cv2.imread(f'f/{i:04d}.jpg')[Y0:Y1,X0:X1].astype(np.float32)
def al(im,s,cx,cy,inv=False):
    # output at U x, text normalised to scale s=1
    if not inv:
        M=np.float32([[s/U,0,cx-X0-s*540],[0,s/U,cy-Y0-s*40]]); return cv2.warpAffine(im,M,(1080*U,80*U),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    M=np.float32([[U/s,0,U*(540-(cx-X0)/s)],[0,U/s,U*(40-(cy-Y0)/s)]]); return cv2.warpAffine(im,M,(1080,80),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
def work(k):
    n=N[k]; st=1037+16*k-(1 if k in() else 0); mid=st+9
    fr=range(st+5,st+14); C={i:crop(i) for i in range(st-2,st+19) if i<1516}
    cy=540
    def templ(sl,cy): return np.percentile(np.array([al(C[i].min(2),1+sl*(i-mid),958.95,cy) for i in fr]),20,axis=0)
    best=max(((np.abs(np.diff(templ(sl,540),axis=1)).mean(),sl) for sl in (.0070,.0073,.0075,.0077,.0080)))
    T=templ(best[1],540)
    bg=cv2.morphologyEx(T,cv2.MORPH_OPEN,np.ones((31,31))); a=np.clip((T-bg)/(250-bg+1e-3),0,1)
    ys,xs=np.nonzero(a>.6)
    cv2.imwrite(f'lab/{k:02d}.png',(a*255).astype(np.uint8))
    # opacity/frame
    op={}
    for i in C:
        A=al(a,1+best[1]*(i-mid),958.95,540,True); f=C[i].mean(2)
        # local contrast: high-pass both
        hp=lambda z:z-cv2.GaussianBlur(z,(0,0),6)
        b=cv2.inpaint(f.astype(np.uint8),(cv2.dilate(A,np.ones((5,5)))>.1).astype(np.uint8),4,cv2.INPAINT_TELEA).astype(np.float32)
        m=A>.7; op[i]=round(float(np.clip(((f-b)[m]).sum()/max(1,(255-b)[m].sum()),0,1.05)),3)
    return k,n,mid,best[1],[int(v) for v in (xs.min()//U+X0,ys.min()//U+Y0,xs.max()//U+X0,ys.max()//U+Y0)],op
if __name__=='__main__':
    R=Pool(8).map(work,range(30)); json.dump(R,open('labels.json','w'))
    for r in R: print(r[0],r[1],r[2],r[3],r[4],list(r[5].values()))
    cv2.imwrite('labs.png',np.vstack([np.hstack([cv2.resize(cv2.imread(f'lab/{k:02d}.png'),(960,71)) for k in (2*j,2*j+1)]) for j in range(15)]))
