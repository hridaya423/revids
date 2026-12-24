import sys,json;sys.path.insert(0,'tools')
from track import reg,track
from concurrent.futures import ThreadPoolExecutor
comp=lambda a,b:[a[0]*b[0],a[0]*b[1]+a[1],a[0]*b[2]+a[2]]
inv=lambda p:[1/p[0],-p[1]/p[0],-p[2]/p[0]]
T=lambda n:json.load(open(f'ref/t/{n}.json'))
def out(n,t,M): v=[[round(q,5) for q in comp(x,M)] for x in t['v']];json.dump({'a':t['a'],'v':v},open(f'ref/t/{n}.json','w'));return v
if __name__=='__main__':
    A2=reg(675,(330,325,560,50),860,(.9916,17.3,-46.7))[0]
    best=min((reg(675,(330,325,560,50),920,(s,488.9-343.9*s,358.9-367.8*s),sigmas=(3,1)) for s in(2.44,2.46,2.48,2.5,2.52,2.54,2.56)),key=lambda r:r[1]);print('920',best)
    m2=T('m2')
    for i in range(882-830,len(m2['v'])): m2['v'][i]=[1,0,-500]
    out('m2c',m2,A2);out('m1c',T('m1'),[.98348,12.427,-421.87]);out('c2c',T('comp2'),[.98353,12.40,-9.098])
    m3=T('m3');R=m3['v'][920-874];M=comp(inv(R),best[0]);e={'a':874,'v':[(1,0,d) for d in (218,111.19,74.52,53.26,38.81,28.2,19.96,13.45,8.12,3.72,0)]};i884=m3['v'][10]
    for i,v in enumerate(e['v']):
        f=e['a']+i
        if f>=874: m3['v'][f-874]=comp(v,i884)
    print(out('m3c',m3,M)[::3][:6]);b=m2['v']
    for n in('ht','hp'):
        t=T(n)
        q=track(n,876,(370,150,430,90) if n=='ht' else (590,150,200,90),874,901,maxerr=9);k=b[876-830][2];g=dict((q['a']+i,x) for i,x in enumerate(q['v']))
        v=[t['v'][f-t['a']] if f<866 else [1,0,b[f-830][2]] if f<874 else [g[f][0],g[f][1],g[f][2]+g[f][0]*k] for f in range(t['a'],902)];json.dump({'a':t['a'],'v':v},open(f'ref/t/{n}c.json','w'));print(n,v[-30::5])
    h=T('htc');H=lambda f:h['v'][f-h['a']];m=T('m2c');base=comp(inv(H(876)),m['v'][876-830])
    m['v']=m['v'][:47]+[[round(q,5) for q in comp(H(f),base)] for f in range(877,902)];json.dump(m,open('ref/t/m2c.json','w'))

# ride with the second message once the first one leaves the top edge
A=json.load(open('ref/t/m1c.json'));B=json.load(open('ref/t/m2c.json'));o=864-830
for i in range(o+1,len(A['v'])): A['v'][i]=[.98349,12.42,round(A['v'][o][2]+(B['v'][i][2]-B['v'][o][2])*.9919,3)]
json.dump(A,open('ref/t/m1c.json','w'))
