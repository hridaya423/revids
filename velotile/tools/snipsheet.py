import cv2,numpy as np,sys
exec(open('tools/snipext.py').read().split('def ext')[0])
out=sys.argv[1];cols=[]
for k,t in sn.items():
    rows=[];last=None;fr=sorted(map(int,t))
    ks=[n for n in range(fr[0],end[k])]
    ch=[]
    for n in ks:
        v=t.get(str(n)) or last; key=(v[0],v[1])
        if last is None or key!=(last[0],last[1]): ch+= [n]
        last=v
    ch=sorted(set(ch+[min(c+2,end[k]-1) for c in ch]+[end[k]-1]))
    for n in ch:
        v=[t[str(m)] for m in fr if m<=n][-1];y=int(v[2]);x=max(0,int(v[1])-10)
        if not 20<y<700: continue
        for d in('f8','fin'):
            c=cv2.imread(f'{d}/{n:04d}.png')[y-10:y+7,x:x+440]*1.0;c=np.pad(c,((0,17-c.shape[0]),(0,440-c.shape[1]),(0,0)))
            c=cv2.resize(np.clip(c*2.2,0,255).astype(np.uint8),None,fx=2.1,fy=2.1,interpolation=2)
            cv2.putText(c,f'{n}{d[1]}',(860,24),0,.5,(0,220,255) if d=='f8' else (120,255,120),1);rows.append(c)
    cols.append(np.vstack(rows))
a=[np.vstack(cols[:3]),np.vstack(cols[3:])];H=max(c.shape[0] for c in a)
cv2.imwrite(out,np.hstack([np.pad(c,((0,H-c.shape[0]),(0,8),(0,0))) for c in a]))
print(sn['console'],sn['xlist'],end)
