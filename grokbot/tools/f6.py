import sys,json;sys.path.insert(0,'tools')
import numpy as np
from bots import trace,enc
from track import reg,Y,C
b=json.load(open('ref/b/meet.json'));t=trace(441,(1140,560,420,340),(16,132,254),(233,243,254),near=(1350,720),gate=110);b['v'][31]=[enc(t[0]),enc(t[1])];json.dump(b,open('ref/b/meet.json','w'));print('bot',t[2],len(t[1]))
A=json.load(open('ref/t/m1c.json'));e={864:125,865:123,866:118,867:110,868:99,869:85,870:66,871:41,872:7};A['v']=A['v'][:34]+[[.98349,12.42,round(v-557.5,2)] for v in e.values()];json.dump(A,open('ref/t/m1c.json','w'))
c=json.load(open('ref/t/chatmsg.json'));print('chatmsg',c['a'],[(f,c['v'][f-c['a']]) for f in range(710,724) if f-c['a']<len(c['v'])])
for f in range(709,724):
    r=reg(712,(420,470,240,56),f,(1,-(f-712)*105 if f<716 else -(f-712)*95,0),sigmas=(8,3,.8),scale=False);x=c['v'][712-c['a']];print(f,r)
