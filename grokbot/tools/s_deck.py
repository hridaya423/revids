import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from ico import path
T=json.load(open('ref/z/deck.json'));J=lambda n:{int(k):v for k,v in json.load(open(f'ref/t/_deck{n}.json')).items()}
d,c,b,a=J('d'),J('c'),J('b'),J('a');d[1632]=0;c[1642]=0;b[1690]=0;b.update(a)
def tr(n,m,p,q): json.dump({'a':p,'v':[[1,0,m[f]] for f in range(p,q+1)]},open(f'ref/t/{n}.json','w'))
tr('dkA',d,1627,1635);tr('dkB',c,1636,1643);tr('dkC',b,1644,1733)
def t(r):
    s,f,x,y,z,w,ls,col=r
    if f=='merri': st="font-variation-settings:'opsz' 100,'wdth' 100";fam='Merriweather VF'
    else: st="font-variation-settings:'opsz' 14";fam='Inter VF'
    if col[1] in 'bc' and col!='#0b0b0b': col='#dd7f45'
    if f=='intert' and len(s)==2 and s[0]=='0': st+=";font-feature-settings:'tnum','zero'";w=400;z=15.1;ls=-.1
    return f'<text x="{x}" y="{y}" font-family="{fam}" style="{st}" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{col}">{s}</text>'
sl=lambda y,h=801.6:f'<rect x="260.6" y="{y}" width="1426.6" height="{h}" fill="#fefefe" stroke="#e3e1de" stroke-width="1"/>'
ln=lambda x,y,x2,y2,c,w=1:f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{w}"/>'
im=lambda n,x,y,w,h:f'<image href="assets/{n}.webp" x="{x}" y="{y}" width="{w}" height="{h}"/>'
O=(255,103,0);PB=(254,213,186)
num=lambda f,y:path(f,(168,y,60,62),'#ff6700',fg=O,bg=PB)
arrow=lambda x,y,c:f'<path d="M{x} {y-4}L{x+7} {y}L{x} {y+4}Z" fill="{c}" stroke="#3a3a3a" stroke-width=".9"/>'
gx=[667.5+67.85*i for i in range(14)]
S3=sl(-552)+''.join(f'<rect x="{x}" y="-10" width="{w}" height="164" fill="#f4f4f4"/>' for x,w in((803.3,135.6),(1277.4,135.8)))+''.join(ln(round(x,1),-10,round(x,1),154,'#cfcfcf') for x in gx)
S3+=ln(599.9,-10,599.9,161.5,'#b0704c',1.4)+'<rect x="574.7" y="166.1" width="49.6" height="19.8" rx="9.9" fill="#fa6614"/>'+'<path d="M857 -10V30.8H1073" fill="none" stroke="#7d7d7d"/>'+arrow(1072.3,30.8,'#9a9a9a')
S3+='<rect x="1078.6" y="24.2" width="465.6" height="13.2" rx="6.6" fill="#d4d4d4"/><path d="M1263.9 -10V73.8H1276" fill="none" stroke="#e08d5c" stroke-width="1.2"/>'+arrow(1275.4,73.8,'#c77a4e')+'<rect x="1282.6" y="67" width="126.2" height="13.8" rx="6.9" fill="#d4d4d4"/><path d="M1399.4 81V105H1533" fill="none" stroke="#e07f45" stroke-width="1.2"/>'+arrow(1532.2,105,'#c77a4e')
S3+='<path d="M1549.4 94L1560.4 105L1549.4 116L1538.4 105Z" fill="#ff6700"/><circle cx="1539.8" cy="11.8" r="3.8" fill="#7d63ea"/><circle cx="1422.3" cy="73.6" r="3.8" fill="#2a7de1"/>'+''.join(map(t,T['3']))
S4=sl(211.8)+num(1632,205)+im('deck4',340,425,892,587)+''.join(ln(1286,round(448.4+52.13*i,1),1616.5,round(448.4+52.13*i,1),'#dadada') for i in range(8))+''.join(ln(round(200+x/1.28,1),889,round(200+x/1.28,1),919,'#dd9f78',1.2) for x in(358,481,582,676,748,851,1104,1231))+''.join(map(t,T['4']))
S5=sl(161.8)+num(1642,155)+im('deck5',1096,204,522,692)+''.join(ln(331.7,y,1048,y,'#dadada') for y in(705.3,752.9,800.5,848))+''.join(map(t,T['5']))
from scipy.interpolate import UnivariateSpline
import numpy as np
Q=np.array([(331.3,887.4)]+[p for p in json.load(open('ref/z/curve.json')) if p[0]>340]+[(1562.9,575.2)]);U=UnivariateSpline(Q[:,0],Q[:,1],s=len(Q)*.12)
P=[(round(x,1),round(float(U(x)),2)) for x in np.r_[331.3,np.arange(340,1560,8),1562.9]];cv='L'.join(f'{x} {y}' for x,y in P)
S6=sl(215.8)+num(1652,208)+f'<path d="M{cv}V887H331Z" fill="url(#dk-g)"/>'+ln(331,887.5,1616.7,887.5,'#dcdcdc')+''.join(ln(x,888,x,894,'#dcdcdc') for x in(652.8,974.3,1295.7))+f'<path d="M{cv}" fill="none" stroke="#e57a2c" stroke-width="2.1" stroke-linejoin="round"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="4.1" fill="#fefefe" stroke="#e57a2c" stroke-width="1.8"/>' for x,y in((599,840.4),(920.4,773.8),(1241.4,688.2)))+'<circle cx="1562.9" cy="575.2" r="5.1" fill="#ff6700"/>'+''.join(map(t,T['6']))
b52=b[1652]
g=lambda dy,s:f'<g transform="translate(0 {dy:.2f})">{s}</g>'
mk('deck',1627,1733,f'''      <g data-cam="dkA" data-on="1627-1635">{g(-d[1627],S3)}{S4}{g(870,sl(211.8)+num(1642,155).replace('scale(.1)','translate(0 50) scale(.1)'))}</g>
      <g data-cam="dkB" data-on="1636-1643">{g(-922.1,S4)}{S5}{g(816,S6)}</g>
      <g data-cam="dkC" data-on="1644-1733">{g(-891.6,S5)}{g(-b52,S6)}{sl(1013.6)}{im('deck7',260,1014,1428,272)}</g>
      <g data-on="1658-1733" filter="url(#dk-s)"><g data-bot="ar6" data-fill="#ff6700" data-ring="13"/></g><g data-on="1658-1733"><g data-bot="cu6" data-fill="#ff6700" data-ring="15"/></g>''',bg='#fed5ba',
 defs='<linearGradient id="dk-g" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="575" y2="887"><stop stop-color="#ff6700" stop-opacity=".225"/><stop offset="1" stop-color="#ff6700" stop-opacity="0"/></linearGradient><filter id="dk-s" x="-40%" y="-40%" width="180%" height="200%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".22"/></filter>')
