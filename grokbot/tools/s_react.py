import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from ico import path
from s_canvas import M
from s_slack import L,cap,head
O=json.load(open('ref/z/co_o.json'));bot=lambda x,y,z,ls,c,s,e='':f'<text x="{x}" y="{y}" font-family="Bot Sans" font-size="{z}" letter-spacing="{ls}" fill="{c}"{e}>{s}</text>'
mk('good-catch',1833,1863,'      <g data-cam="goodcatch"><rect x="331.1" y="373.4" width="1255.8" height="332.4" rx="166.2" fill="#ff6700"/>'+path(1850,(436,464,1046,156),'#fefefe',fg=(254,254,254),bg=(255,103,0))+'</g>','#fef1e8')
def P(x,y,z,s,ls=0,w=320): return M(x,y,s,z,'',ls).replace('"#000"','"#f7f7f7"').replace("'opsz' 18","'opsz' 100").replace('weight="300"',f'weight="{w}"')
S='A lighter fit for longer days.'
BOX={'A':(-140,-155,415.35,717.65),'C':(397.68,53.05,1477.28,1202),'F':(41.15,-80,948.4,905.65),'G':(422.86,-20,1784.78,840.94)}
TX={'A':P(-248.3,668.78,52.9,S,-.4,300),'C':P(473.91,754.22,70.6,'Pendel',-.3)+P(1298.57,754.29,70.9,'Arc',-.6),'F':P(144.8,845.2,62.75,S,-.2,330),'G':P(609.6,746.8,88.95,S,-.27,325)}
def photo(k,p):
    ox,oy,q,w,h=O[k];a,b,c,d=BOX[k]
    edge=f'<image href="assets/co{k}.webp" x="{ox}" y="{oy-5}" width="{w/q:.2f}" height="{h/q:.2f}" preserveAspectRatio="none"/>'
    return f'<clipPath id="{p}{k}"><rect x="{a}" y="{b}" width="{c-a:.2f}" height="{d-b:.2f}"/></clipPath><g clip-path="url(#{p}{k})">{edge if k=="G" else ""}<image href="assets/co{k}.webp" x="{ox}" y="{oy}" width="{w/q:.2f}" height="{h/q:.2f}" preserveAspectRatio="none"/></g>{TX[k]}'
SL=f'''<g transform="translate(367.35 456.8) scale(.7716)"><svg width="178.2" height="178.2" viewBox="0 0 552 552"><clipPath id="ID-c"><rect width="552" height="552" rx="122"/></clipPath><g clip-path="url(#ID-c)"><rect width="552" height="552" fill="#8f5bff"/><circle cx="246" cy="476" r="334" fill="url(#ID-g)"/></g>{cap((246,324),(306,405),41)}<path d="M369 268C354 246 366 219 394 219C420 219 452 254 482 312C494 336 497 351 486 364C474 377 448 372 432 346C410 306 396 296 369 268Z" fill="#fefefe"/></svg>
        {head(217.8,78.65,'Launch Bot',633.3)}{L(799.2,72.6,59.34,400,.04,'#818181','10:06 AM')}{L(217.45,188.55,74.4,400,-.07,'#1a1a1a','The new headphones campaign is live')}<image href="assets/emoji/rocket.png" x="1461" y="122.7" width="74.7" height="70" preserveAspectRatio="none"/></g>'''
gr=lambda p:f'<linearGradient id="{p}-g" gradientUnits="userSpaceOnUse" x1="0" y1="190" x2="500" y2="560"><stop stop-color="#e0d2ff"/><stop offset="1" stop-color="#9c69ff"/></linearGradient>'
mk('slack-launch',1864,1903,f'''      <g data-cam="sl3">{SL.replace('ID','sk')}</g>
      <image data-on="1903" href="assets/co1903.webp" x="412" y="0" width="248" height="471"/>
      <g data-cam="coA" data-on="1902-1903">{photo('A','sk')}</g>''',defs=gr('sk'))
HP=json.load(open('ref/b/pillh.json'))['v'][0]
N=[(361.2,878.8,'rocket',(400.6,896.2,64,61),[(1954,12),(1963,13),(1970,14),(1975,15),(1980,16),(1984,17),(1989,18),(1994,19),(1998,20),(2003,21),(2008,22)]),
(639,880.8,'phones',(677.5,898.4,56,62.8),[(1954,17),(1973,18),(2000,19),(2028,20)]),None,
(1158.3,880.8,'hundred',(1198.2,901,54,57.9),[(1954,18),(1969,19)]),(1436,880.8,'goat',(1471.1,902.3,57.4,55.6),[(1954,17),(1970,18),(1984,19),(2004,20),(2024,21)])]
HN=[(1954,42),(1966,43),(1975,44),(1985,45),(1995,46),(2005,47),(2011,46),(2013,45),(2015,48),(2017,49),(2020,50),(2023,51),(2026,52),(2029,53)]
def num(x,y,L,c,a,b,w):
    o=''
    for i,(f,n) in enumerate(L):
        e=(L[i+1][0]-1 if i+1<len(L) else 2043);f=max(f,a);e=min(e,b)
        if f>e: continue
        k=[(f,e,c)]
        if x>1200 and x<1400: k=[z for z in((f,min(e,1972),'#165a9e'),(max(f,1973),e,c)) if z[0]<=z[1]]
        o+=''.join(f'<text data-on="{p}-{q}" x="{x}" y="{y}" font-family="SF VF" style="font-variation-settings:\'opsz\' 22" font-size="55.4" font-weight="{w}" letter-spacing="{-1.8 if str(n)[0]=="1" else 1.6 if n<30 else -.2}" fill="{t}">{n}</text>' for p,q,t in k)
    return o
def pills(p,a,b):
    o=''
    for i in(0,1,3,4,2):
        if i==2:
            o+=f'<g data-cam="pl2"><rect x="901" y="902" width="222" height="94" rx="47" fill="#000" fill-opacity=".085" filter="url(#{p}-s)"/><rect x="896.1" y="874.7" width="231.9" height="105.4" rx="52.7" fill="#e8f5fc" stroke="#1e6298" stroke-width="4"/><g transform="translate(-94.5 0)"><g transform="scale(.1)"><path d="{HP[0]}" fill="#ff273d"/><path d="{HP[1]}" fill="#fdf0f3"/></g></g>{num(1028.4,946.4,HN,"#1e6298",a,b,570)}</g>';continue
        x,y,e,(ex,ey,ew,eh),n=N[i]
        o+=f'<g data-cam="pl{i}"><rect x="{x+5}" y="{y+27}" width="217" height="91" rx="45" fill="#000" fill-opacity=".085" filter="url(#{p}-s)"/><rect x="{x-1.7:.1f}" y="{y-1.7:.1f}" width="230.4" height="104.8" rx="52.4" fill="#f0f0f0" stroke="#fefefe" stroke-width="3.6"/><image href="assets/emoji/{e}.png" x="{ex}" y="{ey}" width="{ew}" height="{eh}" preserveAspectRatio="none"/>{num(round(x+122.4,2),948.55 if i==0 else 950.45,n,"#6f6f6f",a,b,548)}</g>'
    return o
H=json.load(open('ref/z/hand.json'));hand=f'<g data-cam="hnd" data-on="1979-2032"><g transform="scale(.1)"><path d="{H[0]}" fill="#fefefe"/><path d="{H[1]}" fill="#000" fill-rule="evenodd"/></g></g>'
sh=lambda p:f'<filter id="{p}-s" x="-40%" y="-90%" width="180%" height="300%"><feGaussianBlur stdDeviation="22"/></filter>'
CL=lambda i:f'<clipPath id="co-c{i}"><path id="co-p{i}" clip-rule="evenodd"/></clipPath>'
mk('collage',1904,1986,f'''      <g data-cam="coA" data-on="1904-1936">{photo('A','co')}</g>
      <g clip-path="url(#co-c0)" data-on="1904-1955"><g data-cam="coC">{photo('C','co')}</g></g>
      <g clip-path="url(#co-c1)" data-on="1911-1971"><g data-cam="coF">{photo('F','co')}</g></g>
      <g data-on="1951-1986"><g data-on="1952-1986">{pills('co',1954,1986)}</g><g data-cam="photoG">{photo('G','co')}</g>{hand.replace("1979-2032","1979-1986")}</g>''',defs=CL(0)+CL(1)+sh('co'),
 html='\n    <video id="collage-v" class="clip" muted playsinline src="assets/collage.mp4" data-start="0" data-duration="2.6333" data-media-start="0" data-track-index="0" style="position:absolute;left:0;top:0;width:1920px;height:1080px"></video>',
 js='      const k = RT.at(RT.T.coclip, f); for (let i = 0; i < 2; i++) document.getElementById("co-p" + i).setAttribute("d", `M0 0H1920V1080H0Z` + (k[2 * i] ? `M0 0V${k[2 * i + 1]}H${k[2 * i]}V0Z` : ""));')
def T(x,y,s,w,c,a,b,ls=0,mid=''): return f'<text data-on="{a}-{b}" x="{x}" y="{y}"{mid} font-family="SF VF" style="font-variation-settings:\'opsz\' 22" font-size="{60 if w>500 else 60.6}" font-weight="{w}" letter-spacing="{ls}" fill="{c}">{s}</text>'
K,G='#1a1a1a','#616161';Y=(559.25,633.05,706.9);md=' text-anchor="middle"'
q=json.load(open('ref/t/pop.json'));q=q['v'][2003-q['a']];U=lambda x:round((x-q[1])/q[0],2)
PT=T(959.4,Y[0],'You,<tspan dx="-1.7"> L</tspan><tspan dx="-.9" letter-spacing="-.55">aunch</tspan><tspan> Bot and 43 others</tspan>',530,K,1987,1992,-.1,md)+T(959.4,Y[1],'reacted with :grok-bot-heart:',438,G,1987,1992,-.2,md)+T(U(594.12),Y[0],'You,<tspan dx="-1.7"> L</tspan><tspan dx="-.9" letter-spacing="-.55">aunch</tspan><tspan> Bot, Copy Bot,</tspan>',530,K,1993,2007,-.08)+T(U(594.08),Y[1],'and 43 others',530,K,1993,2007)+T(U(988.91),Y[1],'reacted with',435,G,1993,2007,.3)+T(U(743.97),Y[2],':grok-bot-heart:',438,G,1993,2007)+T(537.1,Y[0],'You,<tspan dx="-1.7"> L</tspan><tspan dx="-.9" letter-spacing="-.55">aunch</tspan><tspan> Bot, Research Bot,</tspan>',525,K,2008,2043,-.1)
for a,b,n in((2008,2011,44),(2012,2014,45),(2015,2017,46),(2018,2020,47),(2021,2023,48),(2024,2028,49),(2029,2043,50)): PT+=T(496.4,Y[1],f'Copy Bot, Deck Bot and {n} others',532,K,a,b)
PT+=T(570.3,Y[2],'reacted with :grok-bot-heart:',438,G,2008,2043,-.12)
TI=[[833.97,230.9,467.47],[830.1,229.9,471.19],[825.7,228.58,475.21],[820.46,226.9,480.03],[815.02,225.58,485.61],[808,223.99,491.83],[800.02,221.97,498.87],[790.65,219.71,507.14],[779.51,216.86,516.95],[766.15,213.94,528.25],[749.97,210.16,541.8],[729.97,205.8,558.6],[704.32,200.61,578.2],[670.92,193.97,603.27],[625.38,184.99,635.99],[559.3,172.67,681.34],[452.13,154.3,749.99],[239.69,129.15,884.24]]
json.dump({'a':2026,'v':TI},open('ref/t/tile.json','w'))
mk('reactions',1987,2043,f'''      {pills('re',1987,2043)}
      <g data-cam="photoG" data-layout-allow-overlap>{photo('G','re')}</g>
      <g data-cam="pop"><path d="M910.7 784.5L955.8 834.8Q959.2 838 962.6 834.8L1007.7 784.5Z" fill="#fefefe"/><rect x="418.8" y="185.97" width="1082.96" height="598.9" rx="62" fill="#fefefe"/><rect data-on="1987-2025" x="854.55" y="237.26" width="210.6" height="210.4" rx="34" fill="#fdeaec"/>{PT}</g>
      <rect id="re-t" data-on="2026-2043" fill="#fdeaec"/><g data-bot="ph" data-fill="#ff273d" data-eye="#fdeaec"/>
      {hand.replace("1979","1987")}''',defs=sh('re'),
 js='      if (f > 2025) { const [x, y, b] = RT.at(RT.T.tile, f), t = document.getElementById("re-t"); t.setAttribute("x", x); t.setAttribute("rx", 34 * RT.at(RT.T.pop, f)[0]); t.setAttribute("y", y); t.setAttribute("width", 2 * (959.93 - x)); t.setAttribute("height", b - y); }')
mk('heart',2044,2083,'      <g data-bot="hb" data-fill="#ff273d" data-eye="#fdeaec"/>','#fdeaec')
g=lambda n,c,a:f'      <g data-bot="r_{n}" data-fill="{c}" data-eye="#fefefe" data-on="{a}-2230"/>'
mk('teammates',2179,2230,'\n'.join([g('blue','#1084fe',2179),g('orange','#ff6700',2182),g('black','#000',2185),g('green','#01bca6',2188),g('red','#ff273d',2191)]))
mk('logo',2231,2372,'      <g data-bot="r_black" data-fill="#000" data-eye="#fefefe"/>\n      <g data-cam="endG" stroke="#000" stroke-width="1" data-on="2263-2372">'+bot(796.1,578.95,119.5,1.35,'#000','Grok')+'</g>\n      <g data-cam="endB" stroke="#000" stroke-width="1" data-on="2267-2372">'+bot(1081,578.95,119.5,1.4,'#000','Bot')+'</g>')
