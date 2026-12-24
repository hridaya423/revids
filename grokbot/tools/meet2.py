import sys,json;sys.path.insert(0,'tools')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from track import track,reg,Y
MB=json.load(open('ref/t/mbox.json'))['v']
def mk(f,mx,my,gx,gy): b=MB[f-410];return mx<b[0]+b[2]-5
def go(j): n,roi,b=j;return n,track(n,410,roi,410,b,maskfn=mk,ks=np.linspace(.85,1.1,11))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:
        for n,v in ex.map(go,[('dh',(1196,674,400,36),428),('dn',(1300,740,290,70),428),('db',(1555,835,240,60),428)]): 
            json.dump(v,open(f'ref/t/{n}.json','w'));print(n,v['v'][::2])
    t=json.load(open('ref/t/tb2.json'))['v'];p=json.load(open('ref/t/panel.json'))['v'];b=json.load(open('ref/t/mbox2.json'))['v']
    for i in(0,5,10,16): print(t[i],p[i],b[i], 'tile in 646 coords',[(b[i][0]-t[i][1])/t[i][0],(b[i][1]-t[i][2])/t[i][0],(b[i][1]+b[i][3]-t[i][2])/t[i][0]])
