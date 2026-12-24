import sys;sys.path.insert(0,'tools')
from fit import fit
G={'bg':(240,240,240)}
fit([
(1983,(482,900,66,58),'16','intert',G),(1983,(760,902,66,58),'18','intert',G),(1983,(1028,900,75,54),'44','intert',{'bg':(232,245,252)}),(1983,(1278,902,66,58),'19','intert',G),(1968,(676,900,66,58),'13'if 0 else '17','intert',G)][:7]+[
(2012,(535,508,850,62),'You, Launch Bot, Research Bot,','intert'),(2012,(490,578,940,66),'Copy Bot, Deck Bot and 45 others','intert'),(2012,(565,655,800,62),'reacted with :grok-bot-heart:','intert'),
(2003,(585,508,750,62),'You, Launch Bot, Copy Bot,','intert'),(2003,(590,580,388,56),'and 43 others','intert'),(2003,(980,580,350,56),'reacted with','intert'),(2003,(740,652,450,60),':grok-bot-heart:','intert')])
