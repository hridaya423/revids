from lib import *
from lib import _open
def wb(n,r): x,y,w,h=r; return np.clip((frame(n)[y:y+h,x:x+w,2]-45)/200,0,1)
def gray(n,r): x,y,w,h=r; return np.clip(lum(n)[y:y+h,x:x+w]/125,0,1)
F.update(wb=wb,gray=gray)
def runs(n,roi,gap):
    x,y,w,h=roi; on=np.where(_open(wb(n,roi)>.5,3).max(0))[0]; R=[]
    for i in on:
        if R and i-R[-1][1]<=gap: R[-1][1]=i
        else: R.append([i,i])
    return [(int(a+x),int(b+x)) for a,b in R]
if __name__=="__main__":
    P={}
    for nm,n,a,b in (("to",268,440,845),("bank",271,700,1645),("on",280,1220,1685),("and",287,1190,1890)):
        roi=(a,300,b-a,500); d,lo,_=reg("n-"+nm,tmask(wb(n,roi),roi,4,blur=.35)); P[nm]=[float(lo[0]),float(lo[1]),1.]
    r=(130,300,440,460); d,lo,_=reg("wallet",tmask(wb(262,r),r,**PIX)); P["wallet"]=[float(lo[0]),float(lo[1]),1.]
    for nm,roi in (("hackathon",(895,30,120,36)),("byairwallex",(895,1005,135,36))): reg("n-"+nm,tmask(gray(246,roi),roi,6,blur=.3))
    o=lambda nm,**k:dict(margin=10,tol=.2,init=P[nm],**k)
    J=[("wallet",range(262,273),"wallet","wb",o("wallet",mode="xy")),("wallet",range(261,251,-1),"wallet","wb",o("wallet",mode="xy")),
     ("to",range(268,284),"n-to","wb",o("to")),("to",range(267,259,-1),"n-to","wb",o("to")),
     ("bank",range(271,288),"n-bank","wb",o("bank")),("bank",range(270,263,-1),"n-bank","wb",o("bank")),
     ("on",range(280,288),"n-on","wb",o("on")),("on",range(279,272,-1),"n-on","wb",o("on")),("and",[287,286],"n-and","wb",o("and"))]
    J+=[(k,range(238,247),"n-"+k,"gray",dict(mode="xy",roi=(0,y,1920,50),margin=6,tol=.3)) for k,y in (("hackathon",25),("byairwallex",1000))]
    pool(J,"s08")
