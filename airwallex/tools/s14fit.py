from lib import *
import lib
GO=1,229,147
def P(n,r): x,y,w,h=r; return frame(n)[y:y+h,x:x+w]
def ink14(n,r): g=P(n,r)[...,1]; return np.clip(1-g/(229 if n<658 else 255),0,1)
def zero14(n,r):
    a=P(n,r)
    if n<642: return np.where(a[...,1]>180,np.clip((a[...,0]-1)/101,0,1),0)
    if n<644:
        k=np.percentile(frame(n)[400:680,1000:1500][...,1],3); return np.clip((229-a[...,1])/(229-k),0,1)
    return ink14(n,r)
def lum1(n,r): return np.clip(P(n,r).min(-1)/250,0,1)
def tiny(n,r): return np.clip(P(n,r).min(-1)/85,0,1)
def red(n,r): return np.clip(P(n,r)[...,0]/250,0,1)
def inside(n):
    m=(frame(n)[...,0]>200).astype(np.uint8); m[:100]=m[980:]=0; k,lab,st,_=cv2.connectedComponentsWithStats(m); o=np.zeros_like(m)
    for x,y,w,h,A in st[1:]:
        if h>50 and w>50: o[y+1:y+h-1,x+1:x+w-1]=1
    if n==675: o[:,883:888]=0
    return o
def boxink(n,r):
    x,y,w,h=r; a=frame(n)[...,0]; i=inside(n)
    if not i.any(): return np.zeros((h,w))
    hi=np.median(a[i>0]); lo=np.percentile(a[i>0],1.); return np.where(i>0,np.clip((hi-a)/(hi-lo),0,1),0)[y:y+h,x:x+w]
def doodle(n,r): a=P(n,r); return np.clip((a[...,1]-a[...,0])/200,0,1)
lib.doodle=doodle
F.update(ink14=ink14,zero14=zero14,lum1=lum1,tiny=tiny,red=red,boxink=boxink)
def comps(c,minarea=40):
    k,_,st,_=cv2.connectedComponentsWithStats((c>.5).astype(np.uint8)); return [tuple(int(v) for v in s) for s in st[1:] if s[4]>=minarea]
def main():
    S={}
    def tr(nm,n,f,roi,up=6,**k): d,lo,sz=reg(nm,tmask(f(n,roi),roi,up,blur=.3,**k)); S[nm]=(lo,sz); return lo
    tr("t0-T",657,ink14,(640,350,265,390)); tr("t0-dot",654,ink14,(915,410,85,130)); tr("t0-0",654,ink14,(1030,340,290,400)); tr("t0-intro",657,ink14,(495,755,225,46))
    tr("oct-by",680,boxink,(704,470,130,120)); tr("oct-23",680,boxink,(925,480,300,110)); tr("sign-top",676,tiny,(915,30,90,40)); tr("sign-bot",676,tiny,(915,1010,90,40))
    tr("mark",756,lum1,(835,450,255,180)); tr("wordmark",804,lum1,(722,470,680,140))
    J=[]
    for n in range(637,675):
        c=ink14(n,FULL)
        if n<644: a=frame(n); c[~cv2.dilate((a[...,1]>200).astype(np.uint8),np.ones((9,9))).astype(bool)]*=1; g=a[...,1]>200; ys,xs=np.where(g); c[:ys.min()+3]=0; c[ys.max()-2:]=0; c[:,:xs.min()+3]=0; c[:,xs.max()-2:]=0
        C=comps(c,20); big=[b for b in C if b[3]>140]; 
        if not big: continue
        t=min(big); 
        if n>637+1: s=t[2]/S["t0-T"][1][0]
        else: s=t[2]/S["t0-T"][1][0]
        J.append(("T",[n],"t0-T","ink14",dict(init=[t[0],(t[1]+t[3])-S["t0-T"][1][1]*s,s],margin=8,tol=.2,avoid="doodle" if n>657 else None)))
        dots=[b for b in C if b not in big and .6<b[2]/b[3]<1.6 and b[2]>.6*66*s and b[0]>t[0]+t[2] and b[0]<t[0]+t[2]+150*s]
        dots.sort(key=lambda b:b[1])
        for i,b in enumerate(dots[:2]): z=b[2]/S["t0-dot"][1][0]; J.append((f"dot{i}",[n],"t0-dot","ink14",dict(init=[b[0],b[1],z],margin=8,tol=.2,avoid="doodle" if n>657 else None)))
        q=comps(zero14(n,FULL)*(1 if n>=642 or n<642 else 1),2000); q=[b for b in q if 230*s*.8<b[2]<260*s and b[0]>t[0]+t[2] and b[0]+b[2]<1900]
        if q: b=max(q,key=lambda b:b[4]); J.append(("zero",[n],"t0-0","zero14",dict(init=[b[0],b[1]+b[3]-S["t0-0"][1][1]*s,s],margin=8,tol=.2,avoid="doodle" if n>657 else None)))
        print(n,"T",t,"dots",len(dots),"zero",len(q))
        if n<658:
            w=[b for b in C if b[3]<60 and b[0]+b[2]<=t[0]+60 and b[1]>560 and b not in dots]
            if len(w)>4: x0=min(b[0] for b in w);x1=max(b[0]+b[2] for b in w);y0=min(b[1] for b in w); J.append(("intro",[n],"t0-intro","ink14",dict(init=[x0,y0,(x1-x0)/S["t0-intro"][1][0]],margin=5,tol=.2)))
    o=lambda k,**q: dict(init=[*[float(v) for v in S[k][0]],1.],margin=10,tol=.2,**q)
    for nm,k in (("by","oct-by"),("oct","oct-23")): J+=[(nm,range(680,692),k,"boxink",o(k)),(nm,range(679,674,-1),k,"boxink",o(k))]
    for nm,k,y in (("signtop","sign-top",0),("signbot","sign-bot",960)): J+=[(nm,range(676,707),k,"tiny",o(k,mode="xy",roi=(0,y,1920,120))),(nm,[675],k,"tiny",o(k,mode="xy",roi=(0,y,1920,120)))]
    J+=[("mark",range(756,776),"mark","lum1",o("mark")),("mark",[755],"mark","lum1",dict(init=[827,450,1.17],margin=8,tol=.2)),("mark",range(804,775,-1),"mark","lum1",dict(init=[531,481,.77],margin=8,tol=.2))]
    J+=[("wordmark",range(804,774,-1),"wordmark","lum1",o("wordmark"))]
    pool(J,"s14")
if __name__=="__main__": main()
