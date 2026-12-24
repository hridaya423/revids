import re
def sub(f,ps):
    s=open(f).read()
    for a,b in ps:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
s=open('tools/s_chat.py').read().split('\n')
g='#585a5e';n='#7e8084'
A=[(166.01,259.17,69.61,.404,g,'Lightness'),(662.36,259.1,69.43,.561,g,'Comfort'),(1124,259.07,69.3,.431,g,'Price')]
N1=[(49.94,390.56,67.78,.16,n,'100'),(51.48,546.09,67.77,.881,n,'75'),(50.54,697.64,67.67,.375,n,'50'),(50.38,853.78,67.97,1.298,n,'25')]
N2=[(243.43,1014.55,67.45,.578,n,'20'),(739.78,1014.53,67.41,.172,n,'40'),(1239.51,1014.75,67.52,.74,n,'60'),(1737.04,1014.7,67.32,.341,n,'80')]
j=lambda L:''.join("{T(%s,%s,%s,400,%s,'%s','%s','Bot Sans')}"%q for q in L)
for i,l in enumerate(s):
    if "{T(163,258.6" in l: s[i]='        '+j(A)
    if "{T(50,390.6" in l: s[i]='        '+j(N1)
    if "{T(242,1015.3" in l: s[i]='        '+j(N2)+"</g>'''"
open('tools/s_chat.py','w').write('\n'.join(s))
sub('tools/s_chat.py',[
("{T(663.6,120,51.3,400,.55,'#58585a','80 testers')}","{SF(663.3,119.15,51.7,420,.3,'#58585a','80 testers')}"),
("+T(x0,yy,z,400,ls,'#3a393b',n)+","+SF(x0,yy,z,370,ls,'#3a393b',n)+"),
('letter-spacing="-.8" y="{yy+(4.4 if id=="tp0" else -.9)}"','letter-spacing=".39" y="{yy+(3.6 if id=="tp0" else -.9)}"'),
('font-family="Inter VF" font-size="50.6" font-weight="500" font-feature','font-family="SF VF" style="font-variation-settings:\'opsz\' 22" font-size="50.6" font-weight="478" font-feature'),
("'Lightness',736,214.9,50.5,.3","'Lightness',735.5,213.9,52.6,-.3"),
("'Comfort',739,318.4,50.4,.64","'Comfort',738.3,317.4,52.6,-.3"),
("'Price',741,416.4,50.4,.6","'Price',740,415.4,52.6,-.3"),
("V=[-22.8","SF=lambda x,y,z,w,ls,c,s:T(x,y,z,w,ls,c,s,'SF VF',' style=\"font-variation-settings:\\'opsz\\' 19\"')\nV=[-22.8")])
sub('tools/s_call.py',[("set($(\"cl-l\"), { x: x + 34.4, y: y + h - 26.6, opacity: o }","const e = RT.at(T.mboxs, 456); set($(\"cl-l\"), { x: e[0] + 34.4, y: e[1] + e[3] - 26.6, opacity: o }")])
sub('tools/s_canvas.py',[("M(281.1,571.1,'A lighter fit for longer day',109.6,' data-on=\"1372\"',-.03)","M(281.1,570.65,'A lighter fit for longer day',109.6,' data-on=\"1372\"',.12)"),("M(x+.2,570.3,s,e=","M(x+.2,571,s,ls=.025,e=")])
sub('tools/s_titles.py',[("419.9,.95,B","419.9,1.35,B")])
