from lib import *
from kit import *
import s06fit
def edge(v,lev):
    i=int(np.argmax(v<lev)); return i-(lev-v[i])/(v[i-1]-v[i])+.5
def boxes():
    B={}
    for n in range(169,236):
        f=frame(n)[...,0]; p=n<206; Y=slice(500,640) if p else slice(800,1060); X=slice(900,1100) if p else slice(1000,1700)
        r=np.median(f[Y,:],0); c=np.median(f[:,X],1); l,t=edge(r,239),edge(c,239)
        B[n]=[l,t,1920-edge(r[::-1],239)-l,1080-edge(c[::-1],239)-t] if p else [l,t,0,0]
    return B
RINGS=((0,(231,228,225)),(2.6,(247,245,241)),(6.6,(236,233,230)),(11,(232,230,226)))
def build():
    T=load("s06"); s=Scene("s06",169,235,CR,"Prompt boxes: code, content, Optimize Finances"); B=boxes(); K={}
    for n,b in B.items():
        k=1. if n<185 else b[3]/422. if n<206 else 2.3*T["c-Optimize"][str(n)][2]
        if n>=206: b[2]=1272*k; b[3]=1000
        K[n]=k
    R0=98
    for i,(o,c) in enumerate(RINGS):
        tr={n:[b[0]+o*K[n],b[1]+o*K[n],b[2]-2*o*K[n],b[3]-2*o*K[n]] for n,b in B.items()}
        rx={n:(R0-o)*K[n] for n in B}
        g={k:{n:round(v[j],2) for n,v in tr.items()} for j,k in enumerate(("x","y","width","height"))}; g["rx"]={n:round(v,2) for n,v in rx.items()}
        s.el(f"box{i}","rect",dict(fill=c),g)
    s.word("button","disc",T["disc"],(209,205,201)); s.word("arrow","arrow",T["arrow"],(247,245,242))
    for k in sorted(T):
        if k[1]=="-": s.word(k,k,T[k],(8,8,8) if k[0]!="c" else (2,2,2))
    s.word("label-code","lb-code",T["lb-code"],(10,10,10)); s.word("label-content","lb-content",T["lb-content"],(10,10,10))
    s.cels("strokes",cels("strokes",list(range(171,206))+list(range(212,233))),GR); s.write()
if __name__=="__main__": build()
