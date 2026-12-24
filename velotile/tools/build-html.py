"""Writes index.html. Run from the project root after changing scene markup here."""
# Rounded down: a start that rounds up past its frame time renders that frame black.
down=lambda f: f'{f*10000//30/10000:.4f}'
def at(a,b): return f'data-start="{down(a-1)}" data-duration="{(b*10000//30-(a-1)*10000//30)/10000:.4f}"'
def clip(id,a,b,body,track=1,cls=''): return f'<section class="clip scene {cls}" id="{id}" {at(a,b)} data-track-index="{track}">\n{body}\n</section>\n'
def typed(id,chunks,size,em,cls=''):
    s=''.join(f'<i>{c}</i>' for c in chunks)
    return f'<div class="t {cls}" id="{id}" style="font-size:{size}px;letter-spacing:{em}em"><span>{s}</span></div>'
def img(id,f,cls=''): return f'<img id="{id}" class="{cls}" src="assets/img/{f}.webp" alt="">'
arrow='<g fill="none" stroke-linecap="round" stroke-width="11"><path d="M-131 0H0"/><path d="M-67 -58.5L0 0"/><path class="low" d="M0 0L-67 58.5"/></g>'
def arr(id): return f'<svg class="arrow" id="{id}" width="1" height="1">{arrow}</svg>'
snip={'echoA':'echo "Hello, World!"','echoB':'echo "Hello, World!"','doc':'document.body.style.background = "black";','xlist':'x = [i**2 for i in range(10)]','print':'print("The future is built one day at a time.")','console':'console.log(Math.floor(Math.random() * 100));'}
import html
def snips(p): return '\n'.join(f'<div class="snip" data-layout-allow-overlap id="{p}-{k}"><b>{html.escape(v,False)}</b></div>' for k,v in snip.items())
intro=f'''<canvas id="waves" width="320" height="260"></canvas>
<div class="halo" id="halo1"></div>
{arr('arrow-big')}
<div id="cursor"></div>
<div id="prompt-box"><u></u></div>
{arr('arrow-small')}
<div class="mark" id="mark-1"></div><div class="mark" id="mark-2"></div><div class="mark" id="mark-3"></div>
{typed('prompt',['Somewhere',' right',' now'],58,0)}
<div id="caret"></div>
{snips('a')}
<div id="mosaic"></div>
<div id="arrow-glow"></div>
{arr('arrow-up')}
<div id="pin-glow"></div>'''
reveal='<div id="reveal-frames"></div><div class="pin" id="pin"></div>'
mapp=f'''<div id="haze" data-layout-ignore><b></b></div><div class="zoom" id="map-zoom">{img('sky','sky')}{img('card','card')}{img('card-late','card-late')}</div>'''
garage=f'''<div class="room" id="room">{img('garage','garage')}
<div id="floor-glow"></div>
<svg id="route" width="1368" height="772"><defs><linearGradient id="route-fade" x1="0" x2="1"><stop offset=".1" stop-color="#fff" stop-opacity=".13"/><stop offset=".5" stop-color="#fff" stop-opacity=".18"/><stop offset=".67" stop-color="#fff" stop-opacity=".42"/><stop offset=".76" stop-color="#fff" stop-opacity=".6"/><stop offset=".84" stop-color="#fff" stop-opacity=".82"/><stop offset=".92" stop-color="#fff"/></linearGradient><mask id="route-mask" maskUnits="userSpaceOnUse" x="-60" y="560" width="760" height="180"><rect x="-60" y="560" width="740" height="180" fill="url(#route-fade)"/></mask><filter id="route-blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation=".7"/></filter></defs>
<path id="route-soft" d="M-44 695L246 623.5L403 615.7L465 651.5L655 604"/><g mask="url(#route-mask)"><path id="route-line" d="M-44 695L246 623.5L403 615.7L465 651.5L655 604"/></g></svg>
<div id="route-dot"></div></div>
<div id="wash"></div>
<div id="white-out"></div>
<div class="glass" id="glass-outer"><div class="room">{img('garage-outer','garage')}</div></div>
<div class="glass" id="glass-inner"><div class="room">{img('garage-inner','garage')}</div></div>
<div id="pill"><div></div></div>
{typed('someone',['Some','o','n','e',' i','s'],37.8,-.0225,'black')}
{typed('changing',['Someone is',' c','h','a','n','g','i','n','g',' e','v','e','r'],71.7,-.0254,'sweep')}
{typed('everything',['everyt','h','i','n','g'],85.44,-.0282,'sweep')}
<div id="edge-blur"></div>'''
cells='';xs=[460,500,541,586,626,668,713,753,794];ys=[190,229,268,308,347,386,424,463,502]
for j in range(9):
    for i in range(9):
        if (i,j)!=(4,4): cells+=f'<i id="cell-{j}{i}" style="left:{xs[i]}px;top:{ys[j]}px"></i>'
words=''.join(typed(k,[w],65.05,0,'black '+('sweep' if k=='knows' else '')) for k,w in (('and','AND'),('nobody','NOBODY'),('knows','KNOWS'),('it','IT')))
grid=f'<div id="cells">{cells}</div><div id="square"></div>{words}'
import json
R={"tea":[495.43,430.8,289.24,144.75],"gates":[493.47,598.79,293.06,194.57],"duo":[490.66,813.94,298.64,167.93],"laptopc":[498.03,1000.01,283.33,188.26],"trio":[512.37,1202.62,281.94,168.69],"apple":[529.49,1387.49,273.92,206.89],"recline":[543.93,1607.48,298.62,168.06],"floor":[569.5,1790.4,300.87,201.42],"rocket":[603.33,2006.21,286.51,202.14],"musk90":[621.32,2230.89,303.93,159.5],"tee":[656.5,2412.43,286.73,193.82],"last":[687.83,2625.11,330.65,26.89]}
strip='<div id="strip">'+''.join(f'<img id="s-{k}" src="assets/img/{k if k in ("gates","duo","laptopc","trio","rocket","musk90") else "strip-"+k}.webp" alt="" style="left:{v[0]}px;top:{v[1]}px;width:{v[2]}px;height:{v[3]}px">' for k,v in R.items())+'</div>'+typed('the',['The',' ones'],56,-.0172,'black')+typed('who',['who',' won'],56,-.0172,'black')
won=f'''<div class="halo" id="halo2"></div>{snips('b')}
{typed('won',['who won',' didn’t',' just',' build'],56,-.0176,'sweep')}'''
coll='<div id="stack">'+''.join(img('c-'+k,k,'photo') for k in('trio','rocket','gates','duo','laptopc','musk90'))+'</div>'
world=''.join(img('full-'+k,'full-'+k,'full') for k in('apple','laptop','floor','recline'))+'<div id="world">'+''.join(typed('w-'+w.lower(),[w],133.3,-.0498) for w in('THEY','MADE','THE','WORLD'))+'</div>'
believe=f'''<div id="ember"></div>
{typed('believe',['Beli','e','v','e','.'],49.75,-.0185,'sweep')}
{typed('sell',['Sell',' your',' story',' to',' the',' world.'],49.75,-.0229,'sweep')}'''
import math
def fillet(P,r):
    o=[]
    for i,(x,y,*q) in enumerate(P):
        rr=q[0] if q else r;a=P[i-1];b=P[(i+1)%len(P)]
        u=(a[0]-x,a[1]-y);v=(b[0]-x,b[1]-y);lu=math.hypot(*u);lv=math.hypot(*v);u=(u[0]/lu,u[1]/lu);v=(v[0]/lv,v[1]/lv)
        t=rr/math.tan(math.acos(u[0]*v[0]+u[1]*v[1])/2);sw=1 if u[0]*v[1]-u[1]*v[0]<0 else 0
        o.append(f"{'L' if o else 'M'}{x+u[0]*t:.2f} {y+u[1]*t:.2f}A{rr} {rr} 0 0 {sw} {x+v[0]*t:.2f} {y+v[1]*t:.2f}")
    return ''.join(o)+'Z'
mark=fillet([(0,0),(49.4,0),(49.4,66.3),(84.7,0),(131,0),(131,50.3),(116.3,50.3),(89.6,100.1),(48.6,100.1),(48.6,50.3),(0,50.3)],5.3)
logo=f'''<svg id="logo" width="133" height="102" viewBox="0 0 133 102"><path id="logo-path" d="{mark}"/></svg>'''+typed('velo',['Velotile'],83.13,-.0243)
body=(clip('intro',1,73,intro)+clip('reveal',74,83,reveal)+clip('map',84,97,mapp)+clip('garage-scene',98,181,garage)+clip('grid',182,225,grid,cls='light')+clip('strip-scene',226,267,strip,cls='light')+clip('who-won',268,303,won)+clip('collage',304,333,coll,cls='light')+clip('they-made',334,400,world)+clip('believe-scene',401,516,believe)+clip('logo-scene',517,603,logo))
css=open('tools/style.css').read()
open('index.html','w').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>Velotile promo, rebuilt in HyperFrames</title>
<style>
{css}</style>
</head>
<body>
<div id="root" data-composition-id="velotile" data-start="0" data-duration="20.1" data-width="1920" data-height="1080" data-fps="30">
<div id="stage">
{body}</div>
<audio id="soundtrack" src="assets/soundtrack.m4a" data-start="0" data-duration="20.1" data-track-index="9" data-volume="1"></audio>
</div>
<script src="assets/gsap.min.js"></script>
<script src="js/dots-data.js"></script>
<script src="js/motion-data.js"></script>
<script src="js/mosaic.js"></script>
<script src="js/film.js"></script>
</body>
</html>
''')
