import sys,json;sys.path.insert(0,'tools')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from track import C,Y,reg
from bots import trace,enc
# tooltip y follows curve: register its white card + text (scale fixed)
def go(f):
    best=None
    lo=f>=818
    for tx,ty in([(0,t) for t in range(-10,-480,-24)] if lo else [(x,y) for x in((-60,-40,-20,0) if f<766 else (0,)) for y in range(-20,100,12)]):
        r=reg(795,(610,330,690,160) if lo else (610,20,690,460),f,(1.,float(tx),float(ty)),sigmas=(6,.8),scale=False,it=12)
        if r[0] and(best is None or r[1]<best[1]): best=r
    return f,[1.0,round(best[0][1],2),round(best[0][2],2)],round(best[1],2)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: R=list(ex.map(go,range(756,830)))
    print(R[:12],R[60:]);json.dump({'a':756,'v':[r[1] for r in R]},open('ref/t/tip.json','w'))
