from lib import *
from kit import *
def build():
    R=load("s02"); s=Scene("s02",41,61,(0,0,0),"Scaling, seen through a bulging lens")
    k={int(n):round(r[0][3]*1e-4,7) for n,r in R.items()}
    for ax,nm in ((0,"h"),(1,"v")):
        for i,l in enumerate(slots({int(n):r[2+ax] for n,r in R.items()})):
            if len(l)<3: continue
            j=s.nid(f"grid-{nm}{i}"); s.dash[j]=s.keys(l and {n:[ax,d["y"],round(d["lvl"]/85*.88,2),d["P"],d["dash"],d["ph"],k[n]] for n,d in l.items()},list)
            s.put(s.tag("path",j,dict(d="M0 0",fill="none",stroke="#555"),hidden=True))
    j=s.nid("word"); s.lens[j]=s.keys({n:[r[0][0],r[0][1],r[0][2],k[int(n)]] for n,r in R.items()},list)
    s.put(s.tag("path",j,dict(d=shape("Scaling"),fill=CR)))
    s.cels("arrow",cels("arrow2",range(41,62)),GR); s.write()
if __name__=="__main__": build()
