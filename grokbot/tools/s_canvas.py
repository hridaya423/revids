import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from ico import path
G='#06b5a0';W=(254,254,254);K='#1b1b1b'
def M(x,y,s,z=110.1,e='',ls=.15): return f'<text x="{x}" y="{y}" font-family="Merriweather VF" style="font-variation-settings:\'opsz\' 18,\'wdth\' 100" font-weight="300" font-size="{z}" letter-spacing="{ls}" fill="#000"{e}>{s}</text>'
def box(l,t,r,b,hl,ht,hr,hb): return f'<rect x="{l}" y="{t}" width="{r-l:.2f}" height="{b-t:.2f}" fill="none" stroke="{G}" stroke-width="3.7"/>'+''.join(f'<rect x="{x-7.5:.2f}" y="{y-7.5:.2f}" width="15" height="15" fill="#fefefe" stroke="{G}" stroke-width="3.8"/>' for x in(hl,hr) for y in(ht,hb))
S=[('1349-1350',642,'A lighter fit'),('1351-1353',607,'A lighter fit f'),('1354-1356',556,'A lighter fit for'),('1357-1359',504,'A lighter fit for l'),('1360-1362',452,'A lighter fit for lon'),('1363-1365',400,'A lighter fit for longe'),('1366-1368',349,'A lighter fit for longer'),('1369-1371',298,'A lighter fit for longer day')]
T=lambda n:json.load(open(f'ref/t/{n}.json'))
if __name__=='__main__':
    ic=lambda r:path(1300,r,K,fg=(27,27,27),bg=W)
    mk('canvas',1278,1412,f'''      <path id="cv-d" fill="none" stroke="#d6d6d6" stroke-width="5" stroke-linecap="round"/>
      <g data-cam="cvb" data-on="1278-1383"><rect x="648.4" y="898" width="624.8" height="115.4" rx="27" fill="#fefefe" filter="url(#cv-t)"/><rect x="663.1" y="913.3" width="79.4" height="79.4" rx="14" fill="#01bca6"/>{path(1300,(676,925,52,54),'#fefefe',fg=(254,254,254),bg=(1,188,166))}
        {ic((765,930,45,45))}{ic((850,930,42,45))}{ic((932,925,50,52))}{ic((1018,930,42,45))}{ic((1104,930,46,46))}{ic((1195,930,48,45))}<rect x="1170.7" y="929" width="2.6" height="50" fill="#e4e4e4"/></g>
      <g data-on="1321-1348"><rect x="448" y="472" width="1017" height="122" fill="#01bca6" fill-opacity=".1"/></g>
      <g data-on="1279-1348">{M(453,570.3,'Sound, reimagined.')}{box(442.9,463.1,1475.1,607.7,440.7,461.4,1477.3,609.7)}</g>
      {''.join(M(x+.2,571,s,ls=.025,e=f' data-on="{o}"') for o,x,s in S)}
      {M(281.1,570.65,'A lighter fit for longer day',109.6,' data-on="1372"',.12)}
      <g data-cam="cvl" data-on="1372-1383"><g data-on="1373-1383">{M(267.9,570.4,'A lighter fit for longer days',109.6,ls=-.05)}</g><g data-on="1373-1383">{box(248.4,464,1663.3,606.8,246.5,461.8,1665.4,609)}</g><g data-on="1372">{box(248.4,464.6,1666.2,608,246.5,462.4,1668.3,610.2)}</g></g>
      <g data-cam="cvm" data-on="1384-1412">{M(527,555.9,'A lighter fit for longer days',67.63,ls=.29)}</g>
      <g data-on="1278-1348" filter="url(#cv-s)"><g data-bot="ar4" data-fill="#01bca6" data-ring="18"/></g><g data-on="1278-1348"><g data-bot="cu4" data-fill="#01b49d" data-ring="21"/></g>''',
 defs='<filter id="cv-s" x="-40%" y="-40%" width="180%" height="200%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-opacity=".22"/></filter><filter id="cv-t" x="-20%" y="-40%" width="140%" height="240%"><feDropShadow dx="0" dy="18.6" stdDeviation="16" flood-opacity=".09"/></filter>',
 js='      RT.dots(document.getElementById("cv-d"), "dots", f);')
