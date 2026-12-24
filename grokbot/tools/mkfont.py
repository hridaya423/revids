"""Trace the film's headline face from its largest frames into assets/fonts/BotSans.ttf."""
import cv2,numpy as np,subprocess,re,os,tempfile
from collections import defaultdict
from scipy import ndimage as nd
from fontTools.fontBuilder import FontBuilder
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
# frame, roi x,y,w,h, text (spaces kept), use-for-spacing group
S=[(5,(240,470,1190,150),'Introducing Grok Bot'),
(295,(60,320,1625,420),'he call at'),(274,(40,320,1480,460),'you join'),
(600,(200,480,1500,110),'Learns and makes recommendations'),
(1005,(400,480,1100,110),'Works with other bots'),(1530,(500,480,1000,120),'Knows your business'),
(2160,(260,480,1300,120),'Say hi to your new teammates'),
(1850,(420,440,1080,190),'good catch, yes'),
(740,(50,20,1100,100),'What testers mentioned'),
(740,(160,200,320,100),'Lightness'),(740,(655,200,280,80),'Comfort'),(740,(1115,200,180,80),'Price'),
(5,(1500,490,130,100),'1.0'),
(740,(40,340,130,65),'100'),(740,(40,496,130,65),'75'),(740,(40,650,130,65),'50'),
(740,(238,952,104,75),'20'),(740,(736,952,104,75),'40'),(740,(1234,952,104,75),'60'),(740,(1732,952,104,75),'80'),
(345,(910,560,780,80),'Hey, can you join the call at 10?'),(345,(230,720,300,70),'Of course.'),
(1800,(640,522,945,72),'Can you share the deck with the ad agency?'),
(1800,(330,665,800,62),'Sure. Heads up, slide 6 has sensitive'),(1800,(330,725,960,62),'financials. Want me to send it without that?')]
def alpha(f,r):
    im=cv2.imread(f'ref/f/{f:04d}.png').astype(np.float32);x,y,w,h=r;im=im[y:y+h,x:x+w]
    Y=im@np.array([.0722,.7152,.2126],np.float32);bg=np.median(Y);d=Y-bg;fg=np.percentile(d,99.5) if abs(np.percentile(d,99.5))>abs(np.percentile(d,.5)) else np.percentile(d,.5)
    return np.clip(d/fg,0,1)
def segs(a,text):
    U=8;b=cv2.resize(a,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC);m=b>.5
    lab,n=nd.label(m);bx=nd.find_objects(lab);g=[]
    for i,s in enumerate(bx):
        ar=(lab[s]==i+1).sum()
        if ar<U*U*3: continue
        g.append([s[1].start,s[1].stop,[i+1]])
    g.sort();out=[]
    for q in g:
        if out and q[0]<out[-1][1]-.55*min(q[1]-q[0],out[-1][1]-out[-1][0]): out[-1][1]=max(q[1],out[-1][1]);out[-1][2]+=q[2]
        else: out.append(q)
    r=[]
    for x0,x1,ids in out:
        mm=np.isin(lab,ids);ys=np.where(mm.any(1))[0]
        r.append((x0/U,x1/U,ys[0]/U,(ys[-1]+1)/U,mm[:, x0:x1]))
    return r,U
ref={};glyph={};pairs=[]
FLAT='nrhmiklILKWHfPBu'
for k,(f,r,t) in enumerate(S):
    g,U=segs(alpha(f,r),t);cs=t.replace(' ','')
    if len(g)!=len(cs): print('!! seg',f,repr(t),len(g),len(cs));continue
    bl=[q[3] for q,c in zip(g,cs) if c in 'nrhmikILKWHfPB1']
    base=np.median(bl) if bl else np.median([q[3] for q in g])-.4*(1 if k else 0)
    if not ref: sc=720/np.median([q[3]-q[2] for q,c in zip(g,cs) if c in 'IB'])
    else:
        rat=[ref[c]/(q[3]-q[2]) for q,c in zip(g,cs) if c in ref];sc=np.median(rat) if rat else 720/np.median([q[3]-q[2] for q in g])
    if not bl: base=np.median([q[3] for q in g])-11/sc
    px=720/sc;print(f,repr(t),'capheight px %.1f'%px)
    i=0;prev=None;sp=0
    for ch in t:
        if ch==' ': sp=1;continue
        x0,x1,y0,y1,m=g[i];i+=1
        ref.setdefault(ch,(y1-y0)*sc)
        if ch not in glyph or glyph[ch][0]<px*.8 or (glyph[ch][0]<px and px>110): glyph[ch]=(px,m,U,base,sc,x1-x0)
        if prev: pairs.append((prev[0],ch,(x0-prev[1])*sc,sp,k,px))
        prev=(ch,x1);sp=0
# spacing: gap = rsb(a)+lsb(b)+sp*space+track(sample)
chs=sorted(glyph);ix={c:i for i,c in enumerate(chs)};n=len(chs)
A=[];B=[]
for a,b,g,sp,k,px in pairs:
    w=min(px/45,1.5);r=np.zeros(2*n+1+len(S));r[ix[a]]=w;r[n+ix[b]]=w;r[2*n]=sp*w;r[2*n+1+k]=w;A.append(r);B.append(g*w)
for i in range(2*n): r=np.zeros(2*n+1+len(S));r[i]=.12;A.append(r);B.append(.12*45)
for i in range(len(S)): r=np.zeros(2*n+1+len(S));r[2*n+1+i]=.3 if i>4 else 3;A.append(r);B.append(0)
X=np.linalg.lstsq(np.array(A),np.array(B),rcond=None)[0]
kern=defaultdict(list)
for a,b,g,sp,k,px in pairs:
    if not sp: kern[a,b].append((g-X[ix[a]]-X[n+ix[b]]-X[2*n+1+k],px))
names={c:('uni%04X'%ord(c)) for c in chs}
def trace(px,m,U,base,sc,w):
    d=tempfile.mkdtemp();mm=np.pad(m,8);H=mm.shape[0]
    mm=cv2.GaussianBlur(mm.astype(np.float32),(0,0),U*.22)>.5
    with open(d+'/a.pbm','wb') as fh: fh.write(b'P4\n%d %d\n'%(mm.shape[1],H));fh.write(np.packbits(mm,axis=1).tobytes())
    subprocess.run(['potrace','-s','-a','1.1','-O','1.5','-u','100',d+'/a.pbm','-o',d+'/a.svg'],check=True)
    s=open(d+'/a.svg').read();tr=re.search(r'translate\(([\d.]+),([\d.]+)\) scale\(([\d.]+),(-[\d.]+)\)',s);tx,ty,sx,sy=map(float,tr.groups())
    vb=float(re.search(r'viewBox="0 0 ([\d.]+)',s).group(1));pt=mm.shape[1]/vb
    rec=RecordingPen()
    for p in re.findall(r'<path d="([^"]+)"',s): parse_path(p.replace('\n',' '),rec)
    k=pt/U*sc; o=8/U*sc
    return rec,(sx*k,0,0,-sy*k,tx*k-o, base*sc-(ty*k-o))
order=['.notdef','space']+[names[c] for c in chs];cmap={32:'space',160:'space',**{ord(c):names[c] for c in chs}}
if "'" not in chs and ',' in chs: pass
cs={};met={'.notdef':(500,0),'space':(int(round(X[2*n])),0)}
for c in chs:
    rec,T=trace(*glyph[c]);l=X[n+ix[c]];w=glyph[c][5]*glyph[c][4]
    p=T2CharStringPen(int(w+l+X[ix[c]]),None);rec.replay(TransformPen(p,T[:4]+(T[4]+l,T[5])));cs[names[c]]=p.getCharString();met[names[c]]=(int(round(w+l+X[ix[c]])),int(round(l)))
for g in('.notdef','space'): cs[g]=T2CharStringPen(met[g][0],None).getCharString()
fb=FontBuilder(1000,isTTF=False);fb.setupGlyphOrder(order);fb.setupCharacterMap(cmap);fb.setupCFF('BotSans-Regular',{},cs,{});fb.setupHorizontalMetrics(met)
fb.setupHorizontalHeader(ascent=950,descent=-250);fb.setupNameTable({'familyName':'Bot Sans','styleName':'Regular'});fb.setupOS2(sTypoAscender=950,sTypoDescender=-250,usWinAscent=950,usWinDescent=250,sxHeight=520,sCapHeight=720);fb.setupPost()
fea='feature kern {\n'
for (a,b),v in kern.items():
    v=np.average([q[0] for q in v],weights=[q[1] for q in v])
    if abs(v)>=2: fea+=f' pos {names[a]} {names[b]} {int(round(v))};\n'
addOpenTypeFeaturesFromString(fb.font,fea+'} kern;')
os.makedirs('assets/fonts',exist_ok=True);fb.save('assets/fonts/BotSans.otf')
print('glyphs',''.join(chs),'space',met['space'][0]);print({S[i][2][:12]:round(float(X[2*n+1+i])) for i in range(len(S))})
