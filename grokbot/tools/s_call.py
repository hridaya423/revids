import sys,json;sys.path.insert(0,'tools')
import numpy as np,cv2
from scipy.signal import savgol_filter as sg
from mkscene import mk
from ico import path
from fit import fit
from track import C
import patch
WV=(254,254,254)
def smooth(p):
    d=json.load(open(p));v=np.array(d['v'],float);s=sg(v,7,3,axis=0);k=np.abs(np.gradient(v,axis=0)).max(1)<.3;s[k]=v[k];s[:12]=v[:12];d['v']=np.round(s,2).tolist();return d
m=smooth('ref/t/mbox.json');json.dump(m,open('ref/t/mboxs.json','w'));kai=json.load(open('ref/t/mkai.json'))['v'];tb=json.load(open('ref/t/tb.json'))['v'];t2=json.load(open('ref/t/tb2.json'))['v']
# toolbar camera re-expressed relative to frame 646, where the icons are largest
S,X,Yy=.72906,549.588,288.838
json.dump({'a':410,'v':[[round(s*S,5),round(s*X+x,2),round(s*Yy+y,2)] for s,x,y in tb]},open('ref/t/tbz.json','w'))
def fill(I,x0,y0,x1,y1): I[max(0,int(y0)):max(0,int(np.ceil(y1))),max(0,int(x0)):max(0,int(np.ceil(x1)))]=WV
TB=(70,904,1014,1013)
def p1(f,I):
    K=I.copy();s,x,y=json_tbz[f-410];fill(I,TB[0]*s+x-4,TB[1]*s+y-3,TB[2]*s+x+4,TB[3]*s+y+7)
    b=m['v'][f-410];r=17;a,c,d,e=int(b[0]-1),int(b[1]-1),int(b[0]+b[2]+3),int(b[1]+b[3]+4);[cv2.rectangle(I,q0,q1,WV,-1) for q0,q1 in(((a+r,c),(d,e)),((a,c+r),(d,e)))];cv2.circle(I,(a+r,c+r),r,WV,-1,cv2.LINE_AA)
    k=kai[f-410]
    if k and 426<=f<=440: I[600:k[1]+1,:k[0]+1]=K[600:k[1]+1,:k[0]+1]
    return I
json_tbz=json.load(open('ref/t/tbz.json'))['v']
def p2(f,I):
    s,x,y=t2[f-630]
    for a,b,c,d in(TB,(277,317,1208,865),(1270,-900,1816,914)): fill(I,a*s+x-3,b*s+y-3,c*s+x+4,d*s+y+6)
    return I
if __name__=='__main__':
    if 'v' in sys.argv: patch.enc('call',list(range(410,581)),p1);patch.enc('call-chat',list(range(630,647)),p2)
    fit([(646,(320,794,232,46),'Research Bot','bot',{}),(646,(1384,776,130,44),'History is on','roboto',{})])
    G='#f1f3f4';D='#3c4043';Z=646
    cx=[215,373.5,465,556,647.5,738.5,830]
    circ=''.join(f'<circle cx="{c}" cy="959.6" r="36.6" fill="{G}"/>' for c in cx)
    icons=''.join(path(Z,(int(c)-22,938,45,44),D,bg=(241,243,244)) for c in cx)+path(Z,(105,946,42,26),D,bg=WV)+path(Z,(280,946,30,28),D,bg=WV)+path(Z,(912,941,54,36),'#fff',fg=(255,255,255),bg=(217,48,37))
    tool=f'<rect x="71" y="906.5" width="941.5" height="105.8" rx="40" fill="#fefefe" stroke="#000" stroke-opacity=".10" stroke-width="1.4"/>{circ}<rect x="884.5" y="923" width="110" height="73" rx="36" fill="#d93025"/>{icons}'
    sh='<rect x="71" y="910" width="941.5" height="105" rx="40" fill="#000" fill-opacity=".10" filter="url(#tb-b)"/>'
    blur='<filter id="tb-b" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>'
    I=lambda x,y,z,w,ls,c,s:f'<text x="{x}" y="{y}" font-family="Inter VF" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{c}">{s}</text>'
    vid=lambda n,d:f'\n    <video id="{n}-v" class="clip" muted playsinline src="assets/{n}.mp4" data-start="0" data-duration="{d/30:.4f}" data-media-start="0" data-track-index="0" style="position:absolute;left:0;top:0;width:1920px;height:1080px"></video>'
    mk('call',410,580,f'''      <g id="cl-tbc" clip-path="url(#cl-k)"><g data-cam="tbz">{sh}{tool}</g></g>
      <rect id="cl-box" stroke="#000" stroke-opacity=".12" stroke-width="1.4"/>
      <g clip-path="url(#cl-c)">
        <g data-on="410-428" data-cam="dh">{path(410,(1196,674,40,34),'#202124',bg=WV)}{I(1242.9,700.2,24.5,520,-.34,'#202124','Someone wants to join this call')}</g>
        <g data-on="410-427" data-cam="dn">{I(1305,771.7,30.4,550,.11,'#202124','Research Bot')}{I(1305.6,801,18.93,400,.14,'#5f6368','Asking to join · Launch kickoff')}</g>
        <g data-on="410-428" data-cam="db">{I(1563.4,875.2,24.3,560,-.45,'#1a5fc8','View all')}<rect x="1680.5" y="840.5" width="109" height="51" rx="25.5" fill="#e8f0fe"/>{I(1701.6,875.6,24.3,560,-.45,'#1a5fc8','Admit')}</g>
      </g>
      <text id="cl-l" font-family="Inter VF" font-size="26" letter-spacing="-.8" fill="#6a747e">Research Bot</text>
      <g data-bot="meet" data-fill="#1084fe" data-eye="#fefefe"/>''',html=vid('call',171),
     defs=blur+'<clipPath id="cl-c"><rect id="cl-cr"/></clipPath><clipPath id="cl-k"><path id="cl-kp" clip-rule="evenodd"/></clipPath>',
     pre='''
    const $ = (i) => document.getElementById(i), set = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); }, T = RT.T, M = T.mkai.v;''',
     js='''      const [x, y, w, h] = RT.at(T.mboxs, f), k = RT.val([[410, 20], [428, 18], [446, 29]], f), c = RT.at(T.mcol, f);
      set($("cl-box"), { x, y, width: w, height: h, rx: k, fill: `rgb(${c})` }); set($("cl-cr"), { x, y, width: w, height: h, rx: k });
      const q = f >= 426 && f <= 440 ? M[f - 410] : null; $("cl-kp").setAttribute("d", "M0 0H1920V1080H0z" + (q ? `M0 0H${q[0]}V${q[1] - 22}q0 22-22 22H0z` : ""));
      const o = RT.val([[440, 0], [442, .2], [446, .5], [448, .66], [450, .8], [456, 1]], f); const e = RT.at(T.mboxs, 456); set($("cl-l"), { x: e[0] + 34.4, y: e[1] + e[3] - 26.6, opacity: o });''')
    R=lambda x,y,z,w,ls,c,s:f'<text x="{x}" y="{y}" font-family="Roboto VF" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{c}">{s}</text>'
    i6=lambda r,c='#202124',b=WV:path(646,r,c,bg=b)
    s0,x0,y0=t2[0]
    mk('call-panel',630,646,f'''      <g data-cam="tb2">{sh}{tool}
        <rect x="279.4" y="319.4" width="925" height="542" rx="40" fill="#e8f3fe" stroke="#000" stroke-opacity=".12" stroke-width="1.8"/><text x="327" y="829" font-family="Inter VF" font-size="35.7" letter-spacing="-1.1" fill="#6a747e">Research Bot</text>
        <rect x="1273.6" y="-265.5" width="537.6" height="1130.5" rx="38" fill="#fefefe" stroke="#000" stroke-opacity=".09" stroke-width="1.8"/>
        {i6((1462,204,28,28))}{R(1500.6,220.3,17.1,600,.2,'#202124','HISTORY IS ON')}{R(1373.4,251.2,19,400,-.14,'#747775','Messages sent with history on are saved')}{R(1516.1,295,19,400,-.2,'#747775','Today')}
        <rect x="1291" y="745" width="48" height="72" rx="24" fill="#d3e3fd"/>{i6((1300,762,30,28),'#1f1f1f',(211,227,253))}
        <rect x="1351" y="735" width="371" height="96" rx="42" fill="#f0f4f9"/>{i6((1620,758,28,36),'#444746',(240,244,249))}{path(646,(1676,768,24,12),'#444746',bg=(240,244,249),thr=.3)}<rect x="1732" y="745" width="56" height="72" rx="24" fill="#f0f4f9"/>{path(646,(1744,762,32,28),'#b7bbbf',bg=(240,244,249))}
        {R(1388.6,787.5,21.4,400,-.17,'#747775','History is on')}
        <g transform="translate({-x0/s0:.3f} {-y0/s0:.3f}) scale({1/s0:.5f})"><circle cx="1507" cy="119.5" r="11" fill="#b7b7b7"/>{R(1524.6,127.2,21,500,-1.1,'#1f1f1f','Launch kickoff')}{path(630,(1650,106,26,26),'#444746',bg=WV)}{path(630,(1828,108,24,24),'#747775',bg=WV)}<path d="M1475 149.3H1869" stroke="#000" stroke-opacity=".1"/></g>
      </g>
      <g data-bot="meet2" data-fill="#1084fe" data-eye="#fefefe"/>''',html=vid('call-chat',17).replace('id="call-chat-v"','id="call-panel-v"'),defs=blur)
