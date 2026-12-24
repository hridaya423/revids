from lib import *
from words import split
def tx(n,r): x,y,w,h=r; m=frame(n)[y:y+h,x:x+w].max(-1); return np.clip((232-m)/(232-10),0,1)
def lab(n,r): x,y,w,h=r; m=frame(n)[y:y+h,x:x+w].max(-1); return np.clip((245-m)/(245-10),0,1)
def disc(n,r):
    x,y,w,h=r; m=frame(n)[y:y+h,x:x+w,0]; c=np.clip((231.5-m)/(231.5-209),0,1); return cv2.morphologyEx(c,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
def arrow(n,r): x,y,w,h=r; return np.clip((frame(n)[y:y+h,x:x+w,0]-209)/(247-209),0,1)
F.update(tx=tx,lab=lab,disc=disc,arrow=arrow)
C="M0 60C0 26.863 26.863 0 60 0C93.137 0 120 26.863 120 60C120 93.137 93.137 120 60 120C26.863 120 0 93.137 0 60Z"
if __name__=="__main__":
    J=[]; A={}
    def words(sc,n,roi,names,frames,gap=12,**k):
        P=split(n,tx,roi,names,gap=gap,prefix=sc+"-",**k)
        for nm,p in P.items():
            fr=frames(nm) if callable(frames) else frames
            lo,hi=bbox(shape(sc+"-"+nm)); g={"a":5,"b":13,"c":40}[sc]; o=dict(roi=(int(p[0])-g,int(p[1])-14,int(hi[0])+2*g,int(hi[1])+50)) if sc=="a" else dict()
            J.append((sc+"-"+nm,fr[::-1],sc+"-"+nm,"tx",dict(init=p,avoid="green",margin=g if sc!="a" else 30,tol=.1 if sc=="c" else .3,**o)))
    words("a",172,(380,400,960,78),["Add","a1","new","table","to1","our","db","to2","store"],range(169,185))
    words("a",184,(380,480,1160,62),["user","preferences","and","implement","a2","settings"],lambda w:range(169 if w=="user" else 170 if w in("preferences","and") else 171,185))
    words("a",184,(380,545,300,75),["page"],range(171,185))
    words("b",189,(320,390,1120,90),["Create","blog","posts","ad","creatives"],lambda w:range(dict(Create=185,blog=186,posts=187,ad=188,creatives=189)[w],206),gap=16)
    words("c",210,(420,440,1440,200),["Optimize","Finances"],lambda w:range(206 if w=="Optimize" else 207,236),gap=30)
    for nm,n,roi,fr in (("code",178,(290,250,140,60),range(169,185)),("content",196,(1540,850,220,70),range(186,206))):
        d,lo,_=grab("lb-"+nm,lab(n,roi),roi,6,blur=.3); J.append(("lb-"+nm,fr,"lb-"+nm,"lab",dict(init=[*map(float,lo),1.],margin=14)))
    S=json.load(open(WORK+"/shapes.json")); S["disc"]=C; json.dump(S,open(WORK+"/shapes.json","w"))
    roi=(1475,615,50,75); grab("arrow",arrow(178,roi),roi,6,blur=.3)
    J+=[("disc",range(169,206),"disc","disc",dict(roi=(1380,560,400,240),scales=[1.15,1.27])),("arrow",range(169,206),"arrow","arrow",dict(roi=(1440,600,300,130),margin=5,scales=[1,1.1]))]
    pool(J,"s06")
