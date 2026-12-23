import trace as T,json,base64,numpy as np
from multiprocessing import Pool
if __name__=='__main__':
    d=json.load(open('trace.json')); OFF=json.load(open('al/off.json')); fr=list(range(98,124))
    with Pool(8) as p: MIX=dict(p.map(T.fitmix,fr))
    with Pool(8,T.init,(MIX,d['ink_bgr'],OFF)) as p: r=p.map(T.ink,fr,chunksize=1)
    d['light']={}
    for f,t,w,l in r:
        d['light'][str(f)]=base64.b64encode((l[...,::-1]+32).round().astype(np.uint8).tobytes()).decode()
        d['ink'][str(f)]=t or 0; d['mix'][str(f)]=MIX[f]
        if w: d['win'][str(f)]=w
    json.dump(d,open('trace.json','w'),separators=(',',':')); print({f:(None if not t else round(t[0])) for f,t,*_ in r},len(json.dumps(d['win']))//1000)
