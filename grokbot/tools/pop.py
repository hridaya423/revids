import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import Y,C
from co1 import cross
for f in list(range(1984,2000))+list(range(2000,2044,2)):
    I=C(f);W=(I.min(2)>246)
    # popup: white run through column 860 (between arrow and left edge) from the photo
    G=json.load(open('ref/t/coH.json'));g=G['v'][f-G['a']] if f-G['a']<len(G['v']) else None
    c=W[:,860];r=np.where(c[:842])[0];t=int(r[0]) if len(r) else None
    if t is None: print(f,g,'none');continue
    b=t
    while b<1079 and W[b,860]: b+=1
    m=(t+b)//2;row=W[min(m,t+90)];l=860
    while l>0 and row[l]: l-=1
    q=860
    while q<1919 and row[q]: q+=1
    print(f,g,'L',l+1,'R',q,'T',t,'B',b)
