from lib import *
def clean(n):
    a=frame(n); L=lum(n).copy(); g=(np.ptp(a,axis=-1)>40); b=(L>150).astype(np.uint8)
    fat=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((15,15))),np.ones((21,21)))>0; L[fat|(cv2.dilate(g.astype(np.uint8),np.ones((9,9)))>0)]=0; return L
def vlines(n,minlen=12):
    L=clean(n); on=L>14; out=[]; W=on.sum(0); cols=[x for x in range(1920) if W[x]>=minlen]; g=[]
    for x in cols:
        if g and x-g[-1][-1]<=1: g[-1].append(x)
        else: g.append([x])
    for c in g:
        x0,x1=max(0,c[0]-2),min(1920,c[-1]+3); s=L[:,x0:x1].sum(1); lv=np.percentile(s[s>10],60) if (s>10).any() else 0
        k=np.where(s>lv*.5)[0]
        if not len(k) or lv<8: continue
        m=np.median(L[k][:,x0:x1],0); fill=len(k)/(k[-1]-k[0]+1); out.append(dict(x=round(float((m*np.arange(x0,x1)).sum()/m.sum()+.5),2),lvl=round(float(m.sum()),1),peak=round(float(m.max())),y0=int(k[0]),y1=int(k[-1]+1),fill=round(fill,2)))
    return out
if __name__=="__main__":
    for n in (405,406,408,411,413,414,416,418,424,425,428,429,435,440,446,448,455,470,481):
        d=[{k:v for k,v in q.items() if k in("y","lvl","P","dash","ph","n")} for q in dashed(clean(n))]; print(n,"H",d,"\n   V",[tuple(v.values()) for v in vlines(n)])
