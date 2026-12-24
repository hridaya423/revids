import sys,json;sys.path.insert(0,'tools')
from track import reg
d=json.load(open('ref/t/sl3.json'));d['v']=d['v'][:38]
for f,s in((1902,1.215),(1903,1.31)):
    best=min((reg(1890,(700,430,860,190),f,(q,960*(1-q),540*(1-q)),sigmas=(8,3,.8)) for q in(s-.03,s,s+.03)),key=lambda r:r[1]);print(f,best);d['v'].append([round(best[0][0],5),round(best[0][1],2),round(best[0][2],2)])
json.dump(d,open('ref/t/sl3.json','w'))
s=open('tools/co6.py').read()
if 'above C' not in s:
    s=s.replace("    I=I.copy();I[~m]=254","    if f<1956: m[:max(0,int(y+53*s)+2),int(bx)+2:]=1  # above C\n    I=I.copy();I[~m]=254")
    open('tools/co6.py','w').write(s)
from track import Y
import json
g=json.load(open('ref/t/photoG.json'));r=reg(1974,(427,5,480,830),1953,(1,1375,0),scale=False);print(r)
if g['a']==1954 and r[0]: g={'a':1953,'v':[[1,round(r[0][1],2),0]]+g['v']};json.dump(g,open('ref/t/photoG.json','w'))
