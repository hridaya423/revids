"""collage: photo rects in reference coordinates + edges of the product cards"""
import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import Y
T={k:json.load(open(f'ref/t/co{k}.json')) for k in 'ACFG'}
def at(k,f): return T[k]['v'][f-T[k]['a']]
def cross(p,o=0,rise=None,which=0):
    lo,hi=p.min(),p.max();m=(lo+hi)/2;s=p>m;i=np.where(s[1:]!=s[:-1])[0]
    if rise is not None: i=[k for k in i if s[k+1]==rise]
    if not len(i): return None
    i=i[which];return round(o+i+.5+(m-p[i])/(p[i+1]-p[i]),2)   # pixel-edge coordinates
def row(f,y0,y1,x0,x1,**k): return cross(Y(f)[y0:y1,x0:x1].mean(0),x0,**k)
def col(f,x0,x1,y0,y1,**k): return cross(Y(f)[y0:y1,x0:x1].mean(1),y0,**k)
if __name__=='__main__':
    inv=lambda k,f,v,ax: None if v is None else round((v-at(k,f)[1+ax])/at(k,f)[0],2)
    for f in (1903,1905,1908,1915,1925): print('A',f,'right',inv('A',f,row(f,300,560,340,520,rise=True),0),'bottom',inv('A',f,col(f,40,200,560,800,rise=True,which=-1),1))
    for f in (1905,1908,1915,1925,1935): 
        s,x,y=at('C',f);a=lambda u:int(s*u+x);b=lambda u:int(s*u+y)
        print('C',f,'left',inv('C',f,row(f,b(700),b(800),max(0,a(330)),a(450),rise=False),0),'right',inv('C',f,row(f,b(700),b(900),a(1430),min(1919,a(1540)),rise=True),0),'top',inv('C',f,col(f,a(900),a(1300),max(0,b(0)),b(110),rise=False),1))
    for f in (1918,1930,1940,1945,1955,1958):
        s,x,y=at('F',f);a=lambda u:int(s*u+x);b=lambda u:int(s*u+y)
        r=lambda *z,**k:row(*z,**k) if z[4]>z[3]+20 and z[3]<1900 else None
        print('F',f,'left',inv('F',f,r(f,b(500),b(800),max(0,a(-20)),min(1919,a(90)),rise=False),0),'right',inv('F',f,r(f,b(500),b(800),a(900),min(1919,a(1000)),rise=True),0) if a(1000)<1919 else '','bottom',inv('F',f,col(f,max(0,a(60)),min(1919,a(400)),b(860),b(960),rise=True),1))
    for f in (1960,1974,1984):
        s,x,y=at('G',f);a=lambda u:int(s*u+x);b=lambda u:int(s*u+y)
        print('G',f,'left',inv('G',f,row(f,b(700),b(820),a(390),a(470),rise=False),0),'right',inv('G',f,row(f,b(500),b(800),a(1750),a(1820),rise=True),0) if f>1960 else '','bottom',inv('G',f,col(f,a(800),a(1200),810,870,rise=True),1))
