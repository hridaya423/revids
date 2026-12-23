from led4 import *
PR=json.load(open('ledp.json'))
def run(f):
    F=src(f); o={'b':[],'a':[]}; M=np.zeros_like(F)
    for ch in range(3):
        b=max(0,float(np.percentile(F[...,ch],10))-1); a,_=solve(F[...,ch],(k:=K(f,ch,PR[ch])),b,22); u=np.clip(a/2,0,255).round().astype(np.uint8); o['b'].append(round(b,2)); o['a'].append(base64.b64encode(u.tobytes()).decode()); M[...,ch]=(k@(u*2.)).reshape(1080,1920)+b
    d=cv2.resize(cv2.GaussianBlur(F-np.clip(M,0,255),(0,0),7),(96,54),interpolation=cv2.INTER_AREA); d=np.clip(d,-32,90); o['l']=base64.b64encode((d[...,::-1]+32).round().astype(np.uint8).tobytes()).decode()
    return f,o,round(float(np.abs(F-M).mean()),2),round(float(np.abs(F-M-cv2.resize(d,(1920,1080))).mean()),2)
if __name__=='__main__':
    r=Pool(6).map(run,range(202,224),chunksize=1); print([(x[0],x[2],x[3]) for x in r]); json.dump(dict(p=PR,ni=NI,nj=NJ,rat=RAT,f={x[0]:x[1] for x in r}),open('led.json','w'),separators=(',',':'))
