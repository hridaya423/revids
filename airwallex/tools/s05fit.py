from lib import *
def gray(n,r): x,y,w,h=r; return np.clip(lum(n)[y:y+h,x:x+w]/115,0,1)
F["gray"]=gray
def wht(n,r): x,y,w,h=r; return np.clip(frame(n)[y:y+h,x:x+w].min(-1)/255,0,1)
def pale(n,r):  # tinted words (112, 116)
    return np.clip(frame(n)[r[1]:r[1]+r[3],r[0]:r[0]+r[2],0]/255,0,1)
F.update(wht=wht,pale=pale)
if __name__=="__main__":
    print("label peak",lum(147)[:60].max(),lum(147)[1000:].max())
    b=ink(pale(121,(0,300,1920,450)));print(b)
    c=pale(121,(400,400,430,300));grab("Give",c,(400,400,430,300))
    c=pale(121,(850,400,650,300));grab("agents",c,(850,400,650,300))
    r=(1040,480,560,140);grab("something",pale(164,r),r)
    r=(850,20,180,40);grab("lb-hackathon",gray(147,r),r,4,blur=.3); r=(850,1010,200,40);grab("lb-by",gray(147,r),r,4,blur=.3)
    sc=[1,.8,.505]
    pool([("Give",range(112,125),"Give","pale",dict(scales=sc)),("Give",range(125,140),"Give","pale",dict(scales=[.505,.49],roi=(300,480,500,160))),("Give",range(140,156),"Give","pale",dict(scales=[.505,.49],roi=(300,480,700,160))),
     ("agents",range(116,128),"agents","pale",dict(scales=[1])),("agents",[128],"agents","pale",dict(scales=[1],init=[940,440,1])),("agents",range(129,152),"agents","pale",dict(scales=[.505,.49],roi=(420,470,700,160))),
     ("something",range(156,169),"something","pale",dict(scales=[1],roi=(900,480,800,140))),
     ("hackathon",range(111,140),"lb-hackathon","gray",dict(mode="xy",roi=(0,20,1920,40),margin=6,tol=.25)),("hackathon",range(140,169),"lb-hackathon","gray",dict(mode="xy",roi=(0,20,1920,40),margin=6,tol=.25)),
     ("by",range(112,140),"lb-by","gray",dict(mode="xy",roi=(0,1010,1920,40),margin=6,tol=.25)),("by",range(140,169),"lb-by","gray",dict(mode="xy",roi=(0,1010,1920,40),margin=6,tol=.25))],"s05")
