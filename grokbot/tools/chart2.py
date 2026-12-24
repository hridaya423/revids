import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import C,Y
def cent(l,i,w=5): s=l[i-w:i+w+1];b=(s[0]+s[-1])/2;d=np.clip(b-s,0,None);return float((d*np.arange(i-w,i+w+1)).sum()/d.sum()+.5)
h=np.median(Y(745)[:,1500:1900],1)
H=[cent(h,i) for i in(368,525,834)];h2=np.median(Y(746)[:,40:300],1);print('745',H)
for f,x in((746,(1720,1900)),(795,(1500,1700))):
    q=np.median(Y(f)[:,x[0]:x[1]],1);print(f,cent(q,466),cent(q,672) )
P=662.45;off=[];prev=639.8
for f in range(746,830):
    l=np.median(Y(f)[472:560:1],0);l=(np.sort(Y(f)[495:545],0)[5:18].mean(0) if f>=768 else np.sort(Y(f)[472:545],0)[8:30].mean(0));b=np.convolve(np.pad(l,20,'edge'),np.ones(41)/41,'valid');d=np.clip(b-l-1,0,9)
    d[600 if f<768 else 935:1340 if f<768 else 990]*=(f<756)
    o=np.arange(-75 if f<775 else -25,4,.25)+prev;s=[sum(np.interp(o_+k*P,np.arange(1920)+.5,np.convolve(d,np.ones(7)/7,'same'),0,0) for k in range(-1,4)) for o_ in o]
    prev=float(o[int(np.argmax(s))]);off.append((f,round(prev-639.8,2),round(max(s),1)))
print(off[::3])
json.dump({'a':746,'v':[[1.3333,o[1],0] for o in off]},open('ref/z/off.json','w'))
