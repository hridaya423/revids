"""Trace words from a reference frame to vector letters. trace.py <key> <frame> x,y,w,h [--dark|--light] [--bg-from frame] >> js/words-sNN.js
Letters are split by horizontal gaps, sorted left to right; coordinates are source pixels relative to the box origin."""
import cv2,sys,json,re,subprocess,tempfile,os,numpy as np
key,fr,box=sys.argv[1:4];x,y,w,h=map(int,box.split(','));light='--light' in sys.argv;S=8
g=cv2.cvtColor(cv2.imread(f'ref/f/{int(fr):04d}.jpg'),cv2.COLOR_BGR2GRAY)[y:y+h,x:x+w].astype(np.float32)
bg=np.median(np.concatenate([g[0],g[-1],g[:,0],g[:,-1]]));fg=np.percentile(g,99.5 if light else .5)
cov=np.clip((g-bg)/(fg-bg),0,1);up=cv2.resize(cov,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);b=(up>.5).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8);cs=[i for i in range(1,n) if st[i][4]>S*S*1.5];cs.sort(key=lambda i:st[i][0]);groups=[]
for i in cs:
    a0,a1=st[i][0],st[i][0]+st[i][2]
    if groups and a0<groups[-1][1]-(a1-a0)*.5:groups[-1][2].append(i);groups[-1][1]=max(groups[-1][1],a1)
    else:groups.append([a0,a1,[i]])
L=[]
for a0,a1,ids in groups:
    m=np.isin(lab,ids);d=tempfile.mkdtemp();cv2.imwrite(d+'/a.pbm',(1-m.astype(np.uint8))*255);subprocess.run(['potrace','-s','-a','1.2','-O','0.4','-t','8',d+'/a.pbm','-o',d+'/a.svg'],check=True)
    v=open(d+'/a.svg').read();H=h*S;out=[]
    for p in re.findall(r'<path d="([^"]+)"',v):
        tk=re.findall(r'[a-zA-Z]|-?\d+\.?\d*',p);cmd='';i=0
        while i<len(tk):
            if tk[i].isalpha():
                cmd=tk[i];i+=1
                if cmd in 'zZ':out.append('z')
                continue
            X,Y=float(tk[i])/10/S,float(tk[i+1])/10/S;i+=2
            X,Y=(X,h-Y) if cmd.isupper() else (X,-Y);out.append((cmd if cmd!='m' or 1 else cmd)+f'{X:.2f} {Y:.2f}')
            if cmd in 'Mm':pass
    # merge curve triples
    s='';run=0;last=''
    for t in out:
        if t=='z':s+='z';last='';continue
        k,r=t[0],t[1:]
        s+=(' ' if k==last and k not in 'Mm' else k)+r;last=k
    L.append(dict(x=round(a0/S,2),w=round((a1-a0)/S,2),d=s))
print(f'WORDS[{json.dumps(key)}]='+json.dumps(dict(w=w,h=h,l=L),separators=(',',':'))+';')
print(key,len(L),'letters',file=sys.stderr)
