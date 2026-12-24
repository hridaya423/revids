import sys,json,os
from concurrent.futures import ProcessPoolExecutor
import cv2,numpy as np; cv2.setNumThreads(1)
from bots import seq
BL,OR,GR,RD,PU,BK=(16,132,254),(255,103,0),(1,188,166),(255,39,61),(141,92,255),(0,0,0)
FULL=(0,0,1920,1080);WH=(254,254,254)
def bx(*b): return lambda f:b
PK=(253,234,236);CH=(240,246,253)
J={'av2':(830,934,(0,0,480,1080),BL,WH,None,{'gate':90,'pick':False}),'cu1':(701,745,(20,300,1900,780),BL,CH,(216,538),{'gate':90,'win':150}),'ar1':(701,745,(20,300,1900,780),BL,CH,(280,585),{'grab':.2,'gate':90,'win':110}),'cu2':(746,829,(100,300,1700,700),BL,CH,(663,877),{'gate':90,'win':240}),'ar2':(746,829,(100,300,1700,700),BL,CH,(770,780),{'gate':90,'win':200}),'av':(647,700,(40,280,560,420),BL,WH,None,{'gate':90,'pick':False}),
'cu3':(1250,1277,(500,200,1000,880),GR,WH,(890,1090),{'gate':130,'win':190}),'ar3':(1250,1277,(500,200,1000,880),GR,WH,(780,1045),{'grab':.2,'gate':130,'win':130}),
'cu4':(1278,1349,(300,150,1500,700),GR,WH,(860,665),{'gate':130,'win':190}),'ar4':(1278,1349,(300,150,1500,700),GR,WH,(795,600),{'grab':.1,'gate':130,'win':130}),
'r_blue':(2179,2230,(300,380,1000,320),BL,WH,(664,540),{'gate':65,'win':220}),'r_orange':(2182,2230,(400,380,1000,320),OR,WH,(850,540),{'gate':65,'win':220}),
'r_green':(2188,2230,(600,380,1000,320),GR,WH,(1218,540),{'gate':65,'win':220}),'r_red':(2190,2230,(600,380,1100,320),RD,WH,(1400,540),{'gate':65,'win':220}),
'r_black':(2185,2372,(400,350,1000,380),BK,WH,(1030,540),{'gate':60,'win':280,'grab':1}),
'hb':(2044,2083,(300,100,1300,900),RD,PK,None,{'gate':70}),'ph':(1987,2043,(560,190,800,560),RD,PK,(948,480),{'gate':170,'win':420}),
'pillh':(1975,1975,(900,860,220,120),RD,(232,245,252),(1040,920),{'gate':170}),
'hand':(381,409,(820,480,300,370),BK,WH,None,{'gate':70}),
 # name: first,last, box, fg,bg,start,(kw)
'a_blue':(0,0,(1150,180,300,280),BL,WH,None,{}),'a_purple':(0,0,(1470,260,170,170),PU,WH,None,{}),'a_green':(0,0,(1650,270,250,240),GR,WH,None,{}),
'a_red':(0,0,(1270,640,240,230),RD,WH,None,{}),'a_orange':(0,0,(1630,590,220,220),OR,WH,None,{}),'a_black':(0,0,(0,640,700,440),BK,WH,None,{}),
'b_black':(176,219,(900,180,800,300),BK,WH,(1222,456),{'gate':60,'win':280}),'b_green':(176,219,(900,180,800,300),GR,WH,(1351,425),{'gate':65,'win':320}),
'b_blue219':(219,219,(500,330,700,420),BL,WH,(805,534),{'gate':65}),'b_blue':(176,218,(300,200,1500,560),BL,WH,(1500,412),{'gate':65,'win':340}),'b_red':(176,218,(900,590,700,300),RD,WH,(1289,622),{'gate':65,'win':260}),'b_orange':(177,219,(900,590,900,300),OR,WH,(1450,660),{'gate':65,'win':280}),
}
def run(k):
    a,b,box,fg,bg,st,kw=J[k];return k,seq(k,range(a,b+1),bx(*box),fg,bg,st,**kw)
if __name__=='__main__':
    os.makedirs('ref/b',exist_ok=True)
    ks=sys.argv[1:] or [k for k in J if not os.path.exists(f'ref/b/{k}.json')]
    with ProcessPoolExecutor(8) as ex:
        for k,v in ex.map(run,ks): json.dump(v,open(f'ref/b/{k}.json','w'))
