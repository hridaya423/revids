import sys,json;sys.path.insert(0,'tools')
import numpy as np
from track import Y,reg
from co1 import row,cross
p=json.load(open('ref/t/pop.json'));p['v'][2042-1987]=[2.43534,-1376.54,-381.34];p['v'][2043-1987]=[2.94324,-1863.58,-500.61];json.dump(p,open('ref/t/pop.json','w'))
g=json.load(open('ref/t/photoG.json'))
if g['a']==1953:
    v=Y(1952)[500:800,1750:1919].mean(0);x=cross(v,1750,rise=False);print('G left 1952',x);g={'a':1952,'v':[[1,round(float(x)-422.86,2),0]]+g['v']};json.dump(g,open('ref/t/photoG.json','w'))
F=json.load(open('ref/t/coF.json'));F['v']=F['v'][:1969-F['a']]
for f in(1969,1970,1971,1972):
    v=Y(f)[600:800,:200].mean(0);x=cross(v,0,rise=True) if v[0]<200 else None;print('F right',f,x);F['v'].append([1.0,round((x if x else -60)-948.4,2),0])
json.dump(F,open('ref/t/coF.json','w'))
s=open('tools/co6.py').read();s=s.replace("m[:max(0,int(y+53*s)+2),int(bx)+2:]=1","m[:max(0,int(y+53*s)+2),int(bx)+2:(1700 if f<1952 else 1500)]=1");open('tools/co6.py','w').write(s)
s=open('tools/s_react.py').read();s=s.replace('data-on="1911-1969"','data-on="1911-1971"').replace('data-on="1953-1986">{pills','data-on="1952-1986">{pills');open('tools/s_react.py','w').write(s)
