import cv2,numpy as np,json,re
s=open('js/motion-data.js').read()
i=s.index('"snip":')+7;sn,_=json.JSONDecoder().raw_decode(s[i:])
end=json.loads(re.search(r'"snipEnd":(\{[^}]*\})',s)[1])
def ext(d,n,x,y):
    im=cv2.imread(f'{d}/{n:04d}.png')[:,:,1].astype(int)
    b=im[max(0,round(y)-9):round(y)+4]
    if b.size==0:return None
    c=(b>45).any(0);xs=np.where(c)[0];xs=xs[(xs>x-6)&(xs<x+330)]
    if not len(xs):return None
    e=xs[0]
    for v in xs:
        if v-e>14:break
        e=v
    return int(xs[0]),int(e)
for k,t in sn.items():
    for sh in(-250,0):
        out=[]
        for n in range(min(map(int,t)),end[k]):
            v=t.get(str(n)) or v
            if n+sh<1 or not 0<v[2]<720 :continue
            a,b=ext('f8',n+sh,v[1],v[2]),ext('fin',n+sh,v[1],v[2])
            if a is None and b is None: continue
            if a is None or b is None or abs(a[1]-b[1])>3 or abs(a[0]-b[0])>3: out.append((n+sh,v,a,b))
        print(k,sh,out)
