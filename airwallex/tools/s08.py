from lib import *
from kit import *
from lib import _open
import s08fit, nebula as N
def build():
    T=load("s08"); s=Scene("s08",238,287,(0,0,0),"Wallet, tile mosaic, to bank on"); M=range(247,288); E=range(247,264)
    N.plates(s,M)
    N.tilecels(s,E)
    r=(380,260,800,500); q=(630,300,560,470); b=maskbox(bright(246,q)); b=[int(b[0])+q[0],int(b[1])+q[1],int(b[2])+2,int(b[3])+2]
    texture("../assets/tex/wallet.jpg",246,b); s.pixart("wallet-pixels",range(238,247),r,"assets/tex/wallet.jpg")
    tex=cv2.imread("../assets/tex/wallet.jpg")[:,:,::-1].astype(np.float32); near_={}; dk={}
    for n in range(247,253):
        x,y,w,h=b; a=frame(n)[y:y+h,x:x+w]; p=cv2.imread("../assets/nebula/253.jpg")[y:y+h,x:x+w,::-1].astype(np.float32)
        m=(cv2.blur(np.abs(a-tex).mean(-1),(7,7))<cv2.blur(np.abs(a-p).mean(-1),(7,7)))&(a[...,0]>225)&(a[...,2]<110); m=_open(m,7); near_[n]=tmask(N.grown(m,3).astype(np.float32)*(a[...,0]>200),b,**PIX)
        e=(b[0]-30,b[1]-30,b[2]+60,b[3]+60); A=frame(n)[e[1]:e[1]+e[3],e[0]:e[0]+e[2]]; k=_open((np.abs(A[...,0]-155)<9)&(A[...,2]<30),5); dk[n]=tmask(N.grown(k,3).astype(np.float32)*(A[...,0]>90)*(A[...,0]<200),e,**PIX)
    m=s.nid("wallet-rest-mask"); s.cel[m]=s.keys(near_,str); s.defs.append(f'<clipPath id="{m}c"><path id="{m}" d="M0 0" clip-rule="evenodd"/></clipPath>')
    s.el("wallet-rest","image",dict(href="assets/tex/wallet.jpg",x=b[0],y=b[1],width=b[2],height=b[3],preserveAspectRatio="none",clip_path=f"url(#{m}c)"),show=range(247,253)); s.cels("wallet-rest-dark",dk,(155,45,0))
    W={int(k):v for k,v in T["wallet"].items() if 253<=int(k)<=271}; s.word("wallet","wallet",W,WT)
    s.rect("wallet-slot-left",{253:[723.6,627.6,42,12.2]},(255,112,24)); s.rect("wallet-slot-left-shade",{253:[765.6,627.6,20.4,12.2]},(155,46,1))
    s.rect("wallet-slot",{253:[1050,627.6,68.6,12.2]},(253,83,18)); s.rect("wallet-slot-shade",{253:[1118.6,627.6,21,12.2]},(155,46,1))
    dx=T["to"]["276"][0]-T["bank"]["276"][0]
    for n in range(277,284): T["to"][str(n)]=[T["bank"][str(n)][0]+dx,*T["to"]["276"][1:]] if n<281 else None
    for w in ("to","bank","on","and"): s.word(w,"n-"+w,T[w],WT)
    wh=cels("white",range(248,253),f=N.whites,**PIX)
    for a,b,roi in ((257,259,(1000,560,560,460)),(262,263,(1190,200,730,330)),(272,272,(1580,640,340,400)),(285,285,(1500,250,420,330))): wh.update(cels("white",range(a,b+1),roi,f=N.whites,**PIX))
    s.cels("white-pixels",wh,WT)
    s.cels("tile-pale",cels("pale",E,f=N.pale,**PIX),(255,200,160))
    s.rect("pale-shade",{253:[849,384.8,21.6,43]},(232,170,130)); s.rect("pale-bar",{253:[1049.3,427.5,28.7,12.5]},(248,178,146))
    for k in ("hackathon","byairwallex"):
        d=shape("n-"+k); L={int(n):v for n,v in T[k].items()}; L.update({n:L[246] for n in range(247,253)}); s.word("label-"+k,"n-"+k,L,WT,fills={n:tone(n,d,v) for n,v in L.items()})
    s.write()
if __name__=="__main__":
    a=frame(253); m=N.palem(253); print("pale",np.median(a[m],0),np.median(frame(249)[N.palem(249)],0)); build()
