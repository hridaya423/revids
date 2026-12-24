from lib import *
from kit import *
def build():
    T=load("s05"); s=Scene("s05",111,168,(0,0,0),"Give agents something")
    os.makedirs("../assets/tex",exist_ok=True)
    for nm in ("hackathon","by"):
        d=shape("lb-"+nm); tr={int(n):v for n,v in T[nm].items() if v}
        if nm=="by": tr={n:v for n,v in tr.items() if n>=112}
        s.word("label-"+nm,"lb-"+nm,tr,tone(147,d,T[nm]["147"]))
    dx=T["agents"]["151"][0]-T["Give"]["151"][0]
    for n in range(152,156): T["agents"][str(n)]=[T["Give"][str(n)][0]+dx,*T["agents"]["151"][1:]]
    G={"Give":(112,113),"agents":(116,117)}
    for w,(a,b) in G.items():
        d=shape(w); f={}
        for n in (a,b):
            c=ramp(n,d,T[w][str(n)]); f[n]=s.gradient(f"{w.lower()}-warm{n}",*c)
        k={}
        if w=="agents": g=s.group("agents-wipe",clip_path=s.clip("wipe",{n:[0,0,{153:1052,154:1052,155:1040}.get(n,1920),1080] for n in range(111,169)})); k=dict(to=g)
        s.word(w.lower(),w,T[w],WT,**k,fills={n:f.get(n,WT) for n in range(111,169)})
        if k: g.close()
    s.word("something","something",T["something"],WT)
    for w,n,r in (("give",111,(400,560,460,220)),("agents",115,(880,250,660,210))):
        b=maskbox(bright(n,r)); b=[b[0]+r[0],b[1]+r[1],b[2],b[3]]; q=[int(b[0]),int(b[1]),int(b[2])+2,int(b[3])+2]
        texture(f"../assets/tex/{w}.jpg",n,q); s.pixart(w+"-pixels",[n],r,f"assets/tex/{w}.jpg",box={n:[float(v) for v in q]})
    # plugs
    PL={};col={}
    for n in range(128,156):
        a=frame(n)[...,0]/255; k=25 if n==128 else 13 if n<152 else 11; roi=(400,440,1300,220) ; c=a[roi[1]:roi[1]+roi[3],roi[0]:roi[0]+roi[2]]
        o=_open(c>.6,k); c=np.where(cv2.dilate(o.astype(np.uint8),np.ones((3,3)))>0,c,0); PL[n]=tmask(c,roi,**PIX) if o.any() else None
        core_=cv2.erode(o.astype(np.uint8),np.ones((5,5)))>0; col[n]=tuple(np.median(frame(n)[roi[1]:roi[1]+roi[3],roi[0]:roi[0]+roi[2]][core_],0).round().astype(int).tolist())
    s.cels("plugs",PL,WT,fills=col); print({n:c for n,c in col.items() if n>146})
    r=(380,390,560,310); b=maskbox(bright(168,r)); q=[int(b[0])+r[0],int(b[1])+r[1],int(b[2])+2,int(b[3])+2]; texture("../assets/tex/eye.jpg",168,q)
    s.pixart("eye",range(156,169),(300,390,640,310),"assets/tex/eye.jpg"); s.write()
from lib import _open
if __name__=="__main__": build()
