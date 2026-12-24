from lib import *
if __name__=="__main__":
    L={"team size":(330,60,100,40),"valuation":(300,135,170,40),"$1m":(250,170,80,40),"$10m":(160,230,110,40),"$50m":(125,292,115,40),"$10m ARR":(810,230,110,40),"$5m ARR":(815,292,110,40),"$100k MRR":(780,360,130,35),"revenue":(725,395,90,36),"raised funds":(505,455,130,36)}
    n=88; W=white(n); W=np.where(W<.3,0,W)
    # exact boxes from the frame: label ink is isolated from the big words
    B={"team size":(660,110,190,50),"valuation":(300,265,165,42),"$1m":(250,350,80,45),"$10m":(165,470,105,45),"$50m":(130,595,115,45),"$10m ARR":(1640,470,185,45),"$5m ARR":(1645,595,180,45),"$100k MRR":(1580,725,200,45),"revenue":(1458,800,145,45),"raised funds":(1020,920,225,45)}
    for k,r in B.items():
        c=W[r[1]:r[1]+r[3],r[0]:r[0]+r[2]]; grab("lb "+k,c,r,4,blur=.35)
    fr=range(76,100)
    pool([("lb "+k,fr,"lb "+k,"white",dict(scales=[1.05,1.03,1.01,1],roi=(max(0,r[0]-60),max(0,r[1]-50),r[2]+120,r[3]+100),tol=.2)) for k,r in B.items()],"labels",show=True)
