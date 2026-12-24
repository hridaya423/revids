import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from s_canvas import M
J=json.load(open('ref/z/hp.json'));g=json.load(open('ref/t/_g2.json'))
def P(x,y,z,s,ls=-.42): return M(x,y,s,z,'',ls).replace('"#000"','"#f7f7f7"').replace("'opsz' 18","'opsz' 100").replace('weight="300"','weight="320"')
def I(x,y,s): return f'<text x="{x}" y="{y}" font-family="Inter VF" font-size="19.86" font-weight="380" letter-spacing=".2" fill="#6d6d6d">{s}</text>'
def rr(x,y,x2,y2,r,left=True): return f'M{x+r} {y}H{x2-r}a{r} {r} 0 0 1 {r} {r}V{y2-r}a{r} {r} 0 0 1 -{r} {r}H{x+r}a{r} {r} 0 0 1 -{r} -{r}V{y+r}a{r} {r} 0 0 1 {r} -{r}Z' if left else f'M{x} {y}H{x2-r}a{r} {r} 0 0 1 {r} {r}V{y2-r}a{r} {r} 0 0 1 -{r} {r}H{x}Z'
X=-(390.21+g['1462']);X4=round(1337+g['1514'])-g['1514']
def gal(p,ns=(1,2,3,4,5)):
    R=lambda n,x,y,w,h,r:f'<clipPath id="{p}{n}"><path d="{r}"/></clipPath><image href="assets/ad{n}.webp" x="{x}" y="{y}" width="{w}" height="{h}" clip-path="url(#{p}{n})"/>'
    L='A lighter fit for longer days.'
    return '\n        '.join({1:R(1,round(624+X,2),231,493,621,rr(624.6+X,231.5,1116.6+X,852.6,10,False))+P(796.3+X,291.7,35.15,'Pendel Arc')+P(682.1+X,820.3,35,L,-.22),
    2:I(113.3,249.2,'Ad · 1080×1080')+R(2,112,262,584,590,rr(112.3,262.2,695.6,852.6,10,False))+P(153.2,578.4,38.2,'Pendel',-.5)+P(599,578,38.2,'Arc',-.1),
    3:I(776.6,218.2,'Ad · 1080×1350')+R(3,767,231,499,621,rr(767.4,231.5,1265.4,852.6,10))+P(935.2,278.7,36.5,'Pendel Arc')+P(816.4,831,36.3,L,-.2),
    4:I(1345.6,314.7,'Ad · 1920×1080')+R(4,round(X4,2),327,939,525,rr(1337.3,327.5,2269,852.6,10))+P(1360.1,602.8,34.05,'Pendel Arc',-.3)+P(1855.7,602.3,34,L,-.1),5:R(5,2317.39,262,84,591,rr(2317.8,262.4,2500,852.6,10))}[n] for n in ns)
js=lambda o:json.dumps(o,separators=(",",":"))
DOT='<path id="ID" fill="none" stroke="#dbdbdb" stroke-width="4.6" stroke-linecap="round"/>'
mk('headphones',1413,1460,f'''      <g clip-path="url(#hp-c)" data-on="1413-1454"><g data-cam="hpt">{M(532.2,298.85,'A lighter fit for longer days',67.78,ls=-.06)}</g></g>
      <g clip-path="url(#hp-e)" data-on="1447-1460">{DOT.replace('ID','hp-d')}</g>
      <g data-cam="gal" data-on="1450-1460">{gal('hp',(1,2,3))}</g>''',
 defs='<clipPath id="hp-c"><path id="hp-p"/></clipPath><clipPath id="hp-e"><rect id="hp-r" y="0" width="1920" height="1080"/></clipPath>',
 html='\n    <video id="headphones-v" class="clip" muted playsinline src="assets/headphones.mp4" data-start="0" data-duration="1.6" data-media-start="0" data-track-index="0" style="position:absolute;left:0;top:0;width:1920px;height:1080px"></video>',
 pre=f'\n    const $ = (i) => document.getElementById(i), CUT = {js(J["cut"])}, EDGE = {js(J["edge"])};',
 js='''      const c = f > 1443 && CUT[f]; $("hp-p").setAttribute("d", c ? `M0 0H${c[0] + c[1] * 275}L${c[0] - c[1] * 805} 1080H0Z` : "M0 0H1920V1080H0Z");
      $("hp-r").setAttribute("x", EDGE[f] || 0); if (f > 1446) RT.dots($("hp-d"), "dotg", f);''')
mk('gallery',1461,1515,f'''      {DOT.replace('ID','ga-d')}
      <g data-cam="gal">{gal('ga')}</g>
      <g data-on="1464-1515" filter="url(#ga-s)"><g data-bot="ar5" data-fill="#01bca6" data-ring="13"/></g><g data-on="1464-1515"><g data-bot="cu5" data-fill="#01b49d" data-ring="15"/></g>''',
 defs='<filter id="ga-s" x="-40%" y="-40%" width="180%" height="200%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".22"/></filter>',
 js='      RT.dots(document.getElementById("ga-d"), "dotg", f);')
