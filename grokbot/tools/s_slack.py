import sys;sys.path.insert(0,'tools')
from mkscene import mk
def L(x,y,z,w,ls,c,s,e=''): return f'<text x="{x}" y="{y}" font-family="Lato" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{c}"{e}>{s}</text>'
def cap(a,b,r): return f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="#fefefe" stroke-width="{2*r}" stroke-linecap="round"/>'
def avatar(x,y,bg,g,cloud,eyes,s=1): return f'<svg x="{x}" y="{y}" width="{178.2*s}" height="{178.2*s}" viewBox="0 0 552 552"><clipPath id="{g}-c"><rect width="552" height="552" rx="122"/></clipPath><g clip-path="url(#{g}-c)"><rect width="552" height="552" fill="{bg}"/><path d="{cloud}" fill="url(#{g})"/></g>{eyes}</svg>'
BLUE=lambda x,y,g='sg-b',s=1: avatar(x,y,'#1084fe',g,'M0 165Q51 135 111 135Q151 135 183 146Q226 118 278 118C356 118 416 168 437 238Q511 258 552 345V552H0Z',cap((184,337),(223,435),39)+cap((358,283),(402,382),33),s)
GREEN=lambda x,y,g='sg-g',s=1: avatar(x,y,'#01bca6',g,'M0 187Q13 160 58 119Q88 77 136 77Q208 77 253 147Q283 124 318 124C388 124 436 182 436 239Q436 267 425 289C478 302 516 357 516 412C516 487 458 537 413 554H0Z',cap((190,341),(227,414),32)+cap((317,307),(354,380),32),s)
def grad(i,a,b): return f'<linearGradient id="{i}" x1="0" y1=".12" x2=".95" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
DEFS=grad('sg-b','#e4eaff','#2f7beb')+grad('sg-g','#c4f0ea','#14c1ac')
def head(x,y,name,bx): return L(x,y,74.42,900,-.07,'#1a1a1a',name)+f'<rect x="{bx}" y="{y-65.6}" width="125.5" height="74" rx="14" fill="#ececec"/>'+L(bx+15,y-9.9,49.7,700,-.3,'#5a5a5a','APP')
if __name__=='__main__':
    K='#1a1a1a';U='#165a8e'
    mk('slack-ask',1037,1162,f'''      <g data-cam="sl1">{BLUE(185.8,166.8)}{head(403.34,245.4,'Research Bot',881.9)}{L(1047.13,239.2,59.34,400,.075,'#818181','11:02 AM')}
        {L(403.7,355.33,74.4,400,0,U,'@marketing')}{L(810.31,355.35,74.4,400,-.07,K,'Can we work this feedback',' data-on="1061-1162"')}{L(403.65,464.251,74.4,400,-.08,K,'into the ad concepts?<tspan data-on="1075-1162"> cc</tspan>',' data-on="1069-1162"')}
        {L(1206.95,464.256,74.4,400,-.07,U,'@Copy Bot',' data-on="1075-1162"')}</g>
      <g data-cam="sl2" data-on="1111-1162"><g transform="translate(-.75 -2) scale(1.0042)">{GREEN(173.5,597)}{head(391.4,674.9,'Copy Bot',740.1)}{L(905.9,669.3,59.34,400,.075,'#818181','11:02 AM')}{L(392.12,784.8,74.4,400,0,K,'I’m on it.')}</g></g>
      <g data-cam="slr" data-on="1132-1162"><rect x="395.3" y="831.5" width="210" height="114.5" rx="57" fill="#e8f5fc" stroke="#2597ca" stroke-width="5"/><image href="assets/emoji/thumb.png" x="435.8" y="853" width="63.8" height="69.7" preserveAspectRatio="none"/>{L(527.82,910.4,60.1,700,0,'#115d99','1')}</g>''',defs=DEFS)
