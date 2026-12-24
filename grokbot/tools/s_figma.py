import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from ico import path
import cv2
def cut(f,cx,cy,out,r=154):
    x,y=int(cx-r-4),int(cy-r-4);n=int(2*r+9);cv2.imwrite(out,cv2.imread(f'ref/f/{f:04d}.png')[y:y+n,x:x+n],[cv2.IMWRITE_WEBP_QUALITY,96]);return x,y,n
T=lambda n:json.load(open(f'ref/t/{n}.json'))
a=T('av2t');c=T('chv');b=T('avb')
json.dump({'a':1163,'v':[[1,round(q[0]*1358.6+q[1]-1358.6,2),p[2]] for p,q in zip(a['v'],c['v'])]},open('ref/t/chvc.json','w'))
json.dump({'a':1175,'v':b['v'][:20]+a['v'][32:]},open('ref/t/avbc.json','w'))
p=T('pa');p['v'][41]=[1,0,-543.24];json.dump(p,open('ref/t/pac.json','w'))
x1,y1,n=cut(1195,560.2,507.4,'assets/av1.webp');x2,y2,n=cut(1174,905.15,507.8,'assets/av2.webp')
def row(p,m=''):
    cam=lambda n:f' data-cam="{n}"' if m else ''
    o='M560.2 351a156.3 156.3 0 1 0 .01 0z'
    return f'''<g{cam('av1t')}><clipPath id="{p}1"><circle cx="560.2" cy="507.3" r="156.3"/></clipPath><image href="assets/av1.webp" x="{x1}" y="{y1}" width="{n}" height="{n}" clip-path="url(#{p}1)"/></g>
      <g{cam('av2t')}><clipPath id="{p}2"><circle cx="826.2" cy="507.3" r="156.3"/></clipPath><circle cx="826.2" cy="507.3" r="174.5" fill="#fefefe"/><image href="assets/av2.webp" x="{x2-78.95}" y="{y2-.43}" width="{n}" height="{n}" clip-path="url(#{p}2)"/></g>
      <g{cam('avbc')}{' data-on="1175-1209"' if m else ''}><clipPath id="{p}3"><circle cx="1092.1" cy="508.2" r="154"/></clipPath><circle cx="1092.1" cy="508.2" r="174.5" fill="#fefefe"/><circle cx="1092.1" cy="508.2" r="156.3" fill="#01bca6"/><g clip-path="url(#{p}3)">{path(1195,(950,370,245,280),'#fefefe',fg=(254,254,254),bg=(1,188,166))}</g></g>
      <g{cam('chvc')}><circle cx="1358.6" cy="508.4" r="169.2" fill="#f0f0f0"/><path d="M1316.1 493.2L1358.4 535.2L1400.6 493.2" fill="none" stroke="#1d1d1d" stroke-width="15.6" stroke-linecap="round" stroke-linejoin="round"/></g>'''
mk('avatars',1163,1209,'      '+row('ava',1))
K='#1b1b1b'
def I(x,y,s,w=400,c=K,ls=.17,z=89.5): return f'''<text x="{x}" y="{y}" font-family="SF VF" style="font-variation-settings:'opsz' 89.5" font-size="{z}" font-weight="{dict([(400,370),(500,485),(600,560)])[w]}" letter-spacing="{ls}" fill="{c}">{s}</text>'''
line=lambda y:f'<rect y="{y}" width="1920" height="7.7" fill="#e5e5e5"/>'
G='#727272'
ico=lambda f,r,c,**k:path(f,r,c,**k)
W=(254,254,254)
hash_=ico(1275,(85,250,95,95),K,fg=(27,27,27),bg=W)
mk('figma',1210,1277,f'''      <g data-cam="pac" data-on="1210-1251"><g transform="matrix(.61572 0 0 .61572 -174.69 -171.9)">{row('fg')}</g>
        {ico(1230,(1080,70,95,125),K,fg=(27,27,27),bg=W)}{ico(1230,(1210,105,65,50),K,fg=(27,27,27),bg=W)}
        <rect x="1406" y="22.3" width="418.3" height="226.5" rx="47" fill="#023b35"/>{I(1503,166.9,'Share',500,'#fefefe',.3)}
        <rect x="63.2" y="378.7" width="405" height="193" rx="38" fill="#f0f0f0"/>{I(127.2,506,'Design',600)}{I(500.4,506,'Prototype',400,G)}{I(1548.6,506,'50%')}{ico(1230,(1765,455,60,45),G,fg=(114,114,114),bg=W)}
        {line(652.6)}{I(95,837.4,'Frame',600,K,.5)}{ico(1230,(390,785,70,55),G,fg=(114,114,114),bg=W)}{line(951.7)}
        {I(95.1,1152.8,'Position',600)}<rect x="1749.5" y="1114.3" width="69.4" height="13" rx="5" fill="#737373"/>
        <rect x="95" y="1250.4" width="837" height="195" rx="38" fill="#f5f5f5"/><rect x="996.2" y="1250.4" width="837" height="195" rx="38" fill="#f5f5f5"/>
        {I(160.6,1379.2,'X',400,G)}{I(265,1379.2,'0')}{I(1060.9,1379.2,'Y',400,G)}{I(1164,1379.2,'0')}{line(1557.6)}</g>
      <g data-cam="pb" data-on="1252-1277">{I(145.4,-255.9,'Video')}{line(-108.2)}{I(79.6,94.6,'Layers',600,K,.6)}
        {hash_}{I(226.8,323.4,'Ad · 1080×1350',500)}<rect x="-8" y="422.3" width="1936" height="261.4" rx="40" fill="#d4f4f0"/>{ico(1275,(210,505,95,85),'#131a1a',fg=(20,26,26),bg=(212,244,240))}{I(356.9,584.2,'Headline',400,'#131a1a')}
        {ico(1275,(205,765,105,95),K,fg=(27,27,27),bg=W)}{I(357,845.2,'Arc_render_002')}<g transform="translate(130 782)">{hash_}{I(226.8,323.4,'Ad · 1080×1350',500)}</g></g>
      <g data-on="1250-1277" filter="url(#fg-s)"><g data-bot="ar3" data-fill="#01bca6" data-ring="18"/></g><g data-on="1250-1277"><g data-bot="cu3" data-fill="#01b49d" data-ring="21"/></g>''',
 defs='<filter id="fg-s" x="-40%" y="-40%" width="180%" height="200%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-opacity=".22"/></filter>')
