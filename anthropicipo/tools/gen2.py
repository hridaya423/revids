import json,numpy as np,re
K=json.load(open('cur.json')); D={}
for t,n,r in json.load(open('fit2_words.json')): D.setdefault(t,{}).setdefault(n,[]).append(r)
f=lambda v,k=1:float(round(v,k)); 
def keys(fr,xoff=0):
    out=[];cur=[]
    def fl():
        if cur:
            m=lambda k:float(np.median([r[k] for _,r in cur])); w=m('w')+.25
            out.append([cur[0][0],f(m('x')+xoff),f(m('y')),f(m('s'),3),f(min(1,m('a')),2),f(w if abs(w)>.12 else 0,1),f(max(.4,m('b')-.12),1)])
    for n,r in fr:
        if cur:
            p=cur[-1][1]; q=cur[0][1]
            if max(abs(r['x']-q['x']),abs(r['y']-q['y']))>.35 or abs(r['a']-q['a'])>.035 or abs(r['s']-q['s'])>.0035 or abs(r['w']-q['w'])>.4 or abs(r['b']-q['b'])>.35: fl();cur.clear()
        cur.append((n,r))
    fl(); return out
def near(t,a,b,ref=None):
    fr=[];last=None
    for n in range(a,b+1):
        c=[r for r in D.get(t,{}).get(n,[]) if r['q']>.55 and r['a']>.12]
        if c: last=max(c,key=lambda r:r['q'])
        if last: fr.append((n,last))
    return fr
W=[]
end={'endangered?':914}
for w in K['WORDS']:
    a,b=w['in'],end.get(w['text'],w['out']); fr=near(w['text'],a,b)
    e=dict(text=w['text']); e['in']=a; e['out']=b
    if 'type' in w: e['type']=w['type']; e['align']='left'
    e['keys']=keys(fr); W.append(e)
    if fr[0][0]!=a: print('late',w['text'],fr[0][0])
    if w['text']=='an':
        for t,s in (('Map',394),('entire',None)):
            fr=near(t,394,436); W.append({'text':t,'in':fr[0][0],'out':436,'keys':keys(fr)}); print(t,fr[0][0])
    if w['text']=='unreachable?':
        for t,a,b in (('Secure',624,661),('our',648,661)):
            W.append({'text':t,'in':a,'out':b,'rough':1.1 if t=='Secure' else .6,'keys':keys(near(t,a,b))})
for w in W:
    if w['text'] in('of','Alzheimer’s?'):
        for k in w['keys']: k[5],k[6],k[4]=(3.4 if w['text']=='of' else round(3.6*k[3]/1.5,1)),1.0,(.3 if k[0]==313 else .88)
    if w['text']=='Secure':
        for k in w['keys']: k[5]=[q[4]*q[3] for q in K['SECURE'] if q[0]<=k[0]][-1]; k[5]=round(k[5],1); k[6]=.8; k[4]=.95
LV=dict(zip(range(321,334),[.87,.9,.9,.92,.69,.7,.9,.87,.9,.93,.66,.86,.85]))
for w in W:
    if w['text']=='Alzheimer’s?':
        for k in w['keys']: k[4]=LV[k[0]]
        print([k[0] for k in w['keys']])
LINES=[]
def boil(t,tag,a,b):
    fr=near(tag,a,b); LINES.append({'text':t,'in':a if a>1518 else 1511,'out':b,'keys':keys(fr)}); 
boil('What','What',1518,1676); boil('we','we',1518,1543); boil('we','we',1605,1676); boil('make of this moment,','make1',1518,1676)
for t,a in (('will',1631),('make',1633),('this',1635),('moment.',1640)): boil(t,t+'2',a,1676)
L=[]
for a,b,*l in K['LETTERS']:
    o=[]
    for i,(c,x,y,z,al) in enumerate(l):
        r=[q for n in (a,a+1,b) for q in D.get(f'L{i}{c}',{}).get(n,[]) if q['q']>.4 and abs(q['x']-x)<4]
        if r: r=max(r,key=lambda q:q['q']); x,y,al=r['x'],r['y'],al*r['a'] if al<.9 and r['a']>.7 else r['a']
        else: al*=.8
        o.append([c,f(x),f(y),z,f(min(1,al),2)])
    L.append([a,b,*o])
X=[[a,b,*[[z,x,y,t,f(al*.84,2)] for z,x,y,t,al in l]] for a,b,*l in K['EXPOSURES']]
B=[[a,b,[[x,y,f(v*.8,2)] for x,y,v in d]] for a,b,d in K['BRAILLE']]
g={n:r for t,n,r in json.load(open('fit2_giant.json'))}
G=[]
for q in K['GIANT']:
    r=g[q[0]]; ok=r['b']<9; G.append([q[0],q[1],f(r['x']),f(r['y']),f(r['s'],3),f(r['t'],2),(f(r['a'],2) if q[0]<254 else 1),(f(r['b']) if q[0]<254 else 3.2)])
A=json.load(open('braille.json')); T,Bo=A['A']['top'],A['A']['bot']; Sb=A['S']['bot']
P=[]
for n in [345]+list(range(346,394,1)):
    s=float(Sb[str(n)]); bt=T.get(str(n),{}).get('alpha',[0,0,20,.5]); bb=Bo[str(n)]['alpha']; r=[n,f(s,4),f(bt[2]),f(bt[3],2),f(bb[2]),f(bb[3],2)]
    if P and abs(P[-1][1]-r[1])<.0025 and n%2: continue
    P.append(r)
j=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
row=lambda v:'[\n  '+',\n  '.join(j(x) for x in v)+'\n]'
open('cues_new.js','w').write(f'''// Every word in the film. keys: [frame, centre x, baseline y, size, light, weight, softness].
// A key holds until the next one: the original redraws its ink every few frames.
window.WORDS = {row(W)};
// The closing line, same keys, printed in dark ink. x is the left edge.
window.LINES = {row(LINES)};
// Loose letters in flight: [first frame, last frame, [letter, left edge, baseline, size, light]...]
window.LETTERS = {row(L)};
// Two exposures of one word on the same frames: [first frame, last frame, [size, centre x, baseline y, tilt, light]...]
window.EXPOSURES = {row(X)};
// "allergies?" only shows between the tube caps: [first frame, last frame, [left, right]...]
window.CAPS = {j(K['CAPS'])};
// Braille for "see": dots [x, y, light], then the letters fade up over them.
window.BRAILLE = {j(B)};
// The braille alphabet floating over the page, one line near the lens and one further back.
window.ALPHABET = [
  {{"text":"⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍","x":-68.6,"y":188.3,"cell":180.55,"dot":[63.6,61.4],"r":20.1,"centre":[960,540]}},
  {{"text":"⠗⠎⠞⠥⠧⠺⠭⠽","x":74.5,"y":860.7,"cell":238.95,"dot":[84.2,81.8],"r":27.5,"centre":[1051,776]}}
];
// The camera pushing past it: [frame, zoom, softness and opacity of the near line, softness and opacity of the far line]
window.PUSH = {j(P)};
// The giant "second?": [first frame, last frame, centre x, baseline y, size, tilt, light, softness]
window.GIANT = {j(G)};
''')
print(len(W),sum(len(w['keys']) for w in W),sum(len(w['keys']) for w in LINES),len(P)); print(G)
