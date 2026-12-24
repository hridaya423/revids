import sys,io,contextlib,re,json;sys.path.insert(0,'tools')
from fit import one
S=[]
def add(k,f,oy,sc,ay,rows):
    for (x,y,x2,y2,t,fn,*o) in rows: S.append((k,f,(int(200+x/sc),int(ay+(y-oy)/sc),int((x2-x)/sc),int((y2-y)/sc)),t,fn,o[0] if o else {}))
D={'opsz':100}
add(5,1642,0,1.1993,150,[(150,62,285,112,'Pendel','merri',D),(150,160,765,262,'Launching in five','merri',D),(150,256,720,340,'markets at once.','merri',D),(150,490,835,545,'France, Germany, Japan, Korea and Spain.','merri',D),
(150,632,235,660,'Channel','intert'),(470,632,535,660,'Share','intert'),(614,632,742,660,'Lead creative','intert'),(150,680,285,712,'Pendel.com','intert'),(470,680,530,712,'42%','intert'),(614,680,940,712,'Product page and launch email','intert'),
(150,736,225,768,'Retail','intert'),(470,736,530,768,'38%','intert'),(614,736,1022,768,'In-store display, the hanging key visual','intert'),(150,793,300,826,'Marketplaces','intert'),(470,793,530,826,'20%','intert'),(614,793,935,826,'Listings and a 6-second video','intert'),(150,890,330,920,'Creative brief 2026','intert')])
add(6,1652,984,1.1993,200,[(150,1055,285,1105,'Pendel','merri',D),(150,1152,665,1250,'Year one: $8M','merri',D),(150,1250,540,1335,'in revenue.','merri',D),(990,1160,1120,1225,'$249','merri',D),(1258,1160,1375,1225,'73%','merri',D),(1525,1160,1627,1225,'32k','merri',D),
(990,1226,1050,1250,'Price','intert'),(1258,1226,1388,1252,'Gross margin','intert'),(1525,1226,1670,1252,'Units, year one','intert'),(990,1288,1535,1320,'Break-even in month 7. Launch marketing budget, $1.5M.','intert'),(150,1424,440,1455,'Cumulative revenue, year one','intert'),
(1540,1362,1650,1420,'$8M','merri',D),(1148,1524,1240,1568,'$5.1M','merri',D),(758,1628,854,1672,'$2.9M','merri',D),(375,1706,470,1750,'$1.2M','merri',D),(330,1822,370,1850,'Q1','intert'),(716,1822,756,1850,'Q2','intert'),(1100,1822,1142,1850,'Q3','intert'),(1486,1822,1527,1850,'Q4','intert'),
(150,1884,330,1912,'Creative brief 2026','intert'),(1472,1884,1706,1912,'Confidential, do not share','intert')])
r=[(160,66,305,118,'Pendel','merri',D),(160,170,1405,256,'Eight parts a cup. The battery lives in the ring.','merri',D),(1384,868,1818,898,'Three screws a cup. The pads clip off by hand.','intert'),(160,951,350,980,'Creative brief 2026','intert'),(1738,951,1820,980,'Internal','intert')]
for i,(t,x2) in enumerate([('Knit mesh pad',1585),('Pad clip ring',1568),('Fabric dust cover',1614),('Baffle plate',1560),('40 mm driver',1577),('Acoustic foam',1585),('Aluminum ring, battery and board',1758),('Smoked polycarbonate back',1714)]):
    y=346+i*66.7;r+=[(1384,y-13,1420,y+13,f'0{i+1}','intert'),(1440,y-14,x2,y+16,t,'intert')]
for i,x in enumerate((359,482,583,677,749,852,1104,1232)): r.append((x-17,925,x+17,950,f'0{i+1}','intert'))
add(4,1632,0,1.28,200,r)
add(3,1627,1052,1.28,0,[(160,1080,362,1108,'Press and creators','intert'),(160,1134,308,1162,'Claims check','intert'),(160,1190,248,1218,'Launch','intert'),(1722,1057,1816,1082,'Launch Bot','intert'),(1572,1136,1680,1160,'Research Bot','intert'),(1694,1205,1760,1229,'Launch','intert'),(487,1269,535,1290,'Today','intert',{'bg':(250,102,20),'col':(255,215,185)}),(160,1284,350,1312,'Creative brief 2026','intert'),(1738,1284,1820,1312,'Internal','intert')])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex: R=list(ex.map(one,[(s[1],s[2],s[3],s[4],s[5]) for s in S]))
    out={}
    for s,(q,t) in zip(S,R): out.setdefault(str(s[0]),[]).append([s[3],s[4],q['x'],q['y'],q['size'],q['w'],q['ls'],q['col']]);print(s[0],s[3][:26],q['x'],q['y'],q['size'],q['w'],q['ls'],q['col'],q['ratio'])
    json.dump(out,open('ref/z/deck.json','w'))
