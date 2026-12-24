from lib import *
def wm(n,r): x,y,w,h=r; return np.clip(frame(n)[y:y+h,x:x+w].min(-1)/250,0,1)
F["wm"]=wm
if __name__=="__main__":
    J=[]
    def t(nm,n,box,a,b,roi=FULL,**k):
        d,lo,_=reg("t-"+nm,tmask(wm(n,box),box,4,blur=.3)); o=dict(init=[float(lo[0]),float(lo[1]),1.],margin=8,tol=.12,roi=roi,scales=[1,.95,.9],**k); J.extend([(nm,range(n,b+1),"t-"+nm,"wm",o),(nm,range(n-1,a-1,-1),"t-"+nm,"wm",o)])
    t("2026",428,(1265,350,490,200),418,435); t("2022",428,(375,365,485,200),421,446); t("2020",440,(330,320,520,175),434,481); t("1920",470,(740,280,480,180),448,481)
    t("era",430,(890,130,150,56),428,441)
    pool(J,"s11")
