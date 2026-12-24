import sys,json;sys.path.insert(0,'tools')
import numpy as np
from mkscene import mk
from ico import path
F=json.load(open('ref/z/fitc.json'));k,tx,ty=F['k'],F['tx'],F['ty']
def curve(P,x1=2626.8):
    P=[p for p in P]+[[x1,P[-1][1]-.2]];d='M%.1f %.1f'%tuple(P[0])
    for i in range(len(P)-1):
        a,b=P[max(0,i-1)],P[i];c=P[i+1];e=P[min(len(P)-1,i+2)]
        d+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6,c[0],c[1])
    return d
b,g,p=[curve(F[c]) for c in 'bgp']
T=lambda x,y,z,w,ls,c,s,f='Inter VF',e='':f'<text x="{x}" y="{y}" font-family="{f}" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{c}"{e}>{s}</text>'
SF=lambda x,y,z,w,ls,c,s:T(x,y,z,w,ls,c,s,'SF VF',' style="font-variation-settings:\'opsz\' 19"')
V=[-22.8+662.36*i for i in range(5)]
B1081=1081.5
def chart(i):
    H=[464.67,672.2,873.4,B1081]
    grid=''.join(f'<path d="M-101 {y}H2627" stroke="#000" stroke-opacity=".077" stroke-width="5.2"/>' for y in H)
    dash=''.join(f'<path d="M{x:.1f} 464.7V{B1081}" stroke="#000" stroke-opacity=".077" stroke-width="5" stroke-dasharray="17.5 23.7" stroke-dashoffset="8.6"/>' for x in V)
    g0=f'''<g class="axis" transform="translate({tx:.3f} {ty:.3f}) scale({k:.5f})">{T(48.4,116.4,97.3,400,.19,'#0b0c0f','What testers mentioned','Bot Sans',' stroke="#0b0c0f" stroke-width="0.8"')}
        <rect x="49.5" y="227.8" width="80" height="16" rx="8" fill="#1084fe"/><rect x="548" y="227.8" width="80" height="16" rx="8" fill="#b1b5bc"/><rect x="1008" y="227.8" width="80" height="16" rx="8" fill="#dadee2"/>
        {T(166.01,259.17,69.61,400,0.404,'#585a5e','Lightness','Bot Sans')}{T(662.36,259.1,69.43,400,0.561,'#585a5e','Comfort','Bot Sans')}{T(1124,259.07,69.3,400,0.431,'#585a5e','Price','Bot Sans')}
        {T(49.94,390.56,67.78,400,0.16,'#7e8084','100','Bot Sans')}{T(51.48,546.09,67.77,400,0.881,'#7e8084','75','Bot Sans')}{T(50.54,697.64,67.67,400,0.375,'#7e8084','50','Bot Sans')}{T(50.38,853.78,67.97,400,1.298,'#7e8084','25','Bot Sans')}
        {T(243.43,1014.55,67.45,400,0.578,'#7e8084','20','Bot Sans')}{T(739.78,1014.53,67.41,400,0.172,'#7e8084','40','Bot Sans')}{T(1239.51,1014.75,67.52,400,0.74,'#7e8084','60','Bot Sans')}{T(1737.04,1014.7,67.32,400,0.341,'#7e8084','80','Bot Sans')}</g>'''
    return f'''{grid}{dash}
      <path d="{b}V{B1081}H-22.8z" fill="url(#{i}-a)"/>
      <path d="{p}" fill="none" stroke="#d6d9df" stroke-width="13.5" stroke-linecap="round"/><path d="{g}" fill="none" stroke="#b3b7be" stroke-width="13.5" stroke-linecap="round"/>
      <path d="{b}" fill="none" stroke="#1084fe" stroke-opacity=".2" stroke-width="12" transform="translate(0 24)" filter="url(#{i}-g)"/>
      <path d="{b}" fill="none" stroke="#1084fe" stroke-width="14" stroke-linecap="round"/>
      <circle cx="2625" cy="547" r="86" fill="#1084fe" fill-opacity=".15"/><circle cx="2625" cy="547" r="32" fill="#1084fe"/>{g0}'''
defs=lambda i:f'<linearGradient id="{i}-a" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="464" y2="1081"><stop stop-color="#1084fe" stop-opacity=".226"/><stop offset="1" stop-color="#1084fe" stop-opacity="0"/></linearGradient><filter id="{i}-g" filterUnits="userSpaceOnUse" x="-100" y="400" width="2900" height="760"><feGaussianBlur stdDeviation="16"/></filter><filter id="{i}-s" x="-40%" y="-40%" width="180%" height="200%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-opacity=".22"/></filter>'
W=(254,254,254)
R=lambda x,y,z,w,ls,c,s:T(x,y,z,w,ls,c,s,'Roboto VF')
def cur(on,a,bd,i): return f'''<g{f' data-on="{on}"' if on else ''} filter="url(#{i}-s)"><g data-bot="{a}" data-fill="#1084fe" data-ring="RING"/><g data-bot="{bd}" data-fill="#1084fe" data-ring="RING"/></g>'''
if __name__=='__main__':
    c=json.load(open('ref/t/comp.json'))['v'];h=json.load(open('ref/t/chart.json'))['v'];o=json.load(open('ref/z/secx.json'))
    # one camera for the pan: chat until the chart section arrives, then the chart
    cam=[list(q) for q in c];s=c[-1][0]
    for f in range(700,746): cam[f-647:f-646]=[[c[53][0] if f>700 else c[53][0],o[str(f)],c[53][2]]]
    json.dump({'a':647,'v':cam},open('ref/t/chatcam.json','w'))
    ch=json.load(open('ref/t/chat.json'))['v'];__import__('os').path.exists('ref/z/chatmsg_new.json') or json.dump({'a':647,'v':[[ch[min(i,48)][0] if i<49 else cam[i][0],cam[i][1],ch[i][2] if i<49 else ch[48][2]] for i in range(len(cam))]},open('ref/t/chatmsg.json','w'))
    s0=cam[-1][0]
    mk('chat',647,745,f'''      <g data-cam="chatcam">
        <rect x="103.6" y="-900" width="1713.5" height="2050" rx="92" fill="none" stroke="#e1e1e1" stroke-width="4"/>
        <g opacity=".34"><rect x="160" y="791" width="152" height="229" rx="76" fill="#d3e3fd"/><rect x="352" y="757" width="1181" height="300" rx="132" fill="#f7f8fa"/><rect x="1562" y="791" width="180" height="229" rx="76" fill="#f7f8fa"/></g>
        {path(675,(205,875,64,64),'#b0b7c4',fg=(172,176,188),bg=(238,243,254))}{R(469.9,928.3,67.1,400,-.1,'#d3d3d5','History is on')}{path(675,(1215,868,72,84),'#c6c6c6',fg=(196,196,196),bg=(252,252,252))}{path(675,(1390,894,60,24),'#c6c6c6',fg=(196,196,196),bg=(252,252,252))}{path(675,(1608,866,90,80),'#ebebeb',fg=(233,233,233),bg=(252,252,252))}</g>
      <g data-cam="chatmsg"><circle cx="253.8" cy="375.2" r="52" fill="#1084fe" data-on="701-716"/>
        {R(343.9,367.8,47.65,500,-.05,'#1f1f1f','Research Bot')}{R(650.8,367.8,48.3,500,-.19,'#1f1f1f','10:02 AM')}
        <path d="M352 397H1532A85.5 85.5 0 0 1 1532 568H422Q335 564 335 480V414Q335 397 352 397Z" fill="#eaeef7"/>{R(391.8,503.9,64.05,400,-.08,'#1f1f1f','Let me look up the latest tester feedback.')}</g>
      <g id="chat-ch" data-on="714-745"><rect x="-93" y="-20" width="3000" height="1120" fill="#f5f7fb"/><g transform="translate({-tx/k:.3f} {-ty/k:.3f}) scale({1/k:.5f})">{chart('chat')}</g></g>
      <g data-on="647-700" data-bot="av" data-even="" data-fill="#1084fe"/>
      {cur('701-745','ar1','cu1','chat').replace('RING','13.5')}''',defs=defs('chat'),pre='\n    const ch = document.getElementById("chat-ch");',js='      if (f >= 714) ch.setAttribute("transform", `translate(${RT.at(RT.T.chartx, f)} 0)`);')
    # percentages on the tooltip, frame by frame as counted in the film
    tip=lambda y,cl,n,x0,yy,z,ls,id: f'<circle cx="688.7" cy="{y}" r="18.6" fill="{cl}"/>'+SF(x0,yy,z,370,ls,'#3a393b',n)+f'<text id="{id}" x="1249.6" letter-spacing=".39" y="{yy+(3.6 if id=="tp0" else -.9)}" text-anchor="end" font-family="SF VF" style="font-variation-settings:\'opsz\' 22" font-size="50.6" font-weight="478" font-feature-settings="&quot;tnum&quot;" fill="#0b0c0f"></text>'
    mk('chart',746,829,f'''      <g data-cam="off1">{chart('chart')}</g>
      <g data-on="756-829"><path id="tp-l" stroke="#000" stroke-opacity=".045" stroke-width="6"/><circle id="tp-d1" r="24.5" fill="#fefefe" stroke="#b3b7be" stroke-width="13"/><circle id="tp-d0" r="24.2" fill="#fefefe" stroke="#1084fe" stroke-width="15.6"/>
      <g data-cam="tip"><rect x="604" y="13" width="711" height="474" rx="54" fill="#fefefe" stroke="#e4e5e9" stroke-width="4"/>{SF(663.3,119.15,51.7,420,.3,'#58585a','80 testers')}
      {tip(200,'#1084fe','Lightness',735.5,213.9,52.6,-.3,'tp0')}{tip(299,'#b5b8bf','Comfort',738.3,317.4,52.6,-.3,'tp1')}{tip(397.5,'#dfe1e5','Price',740,415.4,52.6,-.3,'tp2')}</g></g>
      {cur('','ar2','cu2','chart').replace('RING','18')}''',bg='#f5f7fb',defs=defs('chart'),pre='''
    const $ = (i) => document.getElementById(i), T = RT.T, C = T.chartc;''',js='''      if (f < 756) return;
      const q = RT.at(T.tip, f), x = 960.4 + q[1], X = x - RT.at(T.off1, f)[1], y = (c) => RT.val(C[c], X), n = T.pct.v[Math.min(f, 792) - 756];
      $("tp-l").setAttribute("d", `M${x} ${Math.min(464, 487 + q[2])}V1081.5`); [0, 1, 2].forEach((i) => { $("tp" + i).textContent = n[i] + "%"; });
      $("tp-d0").setAttribute("transform", `translate(${x} ${568.4 + (f > 815 ? .46 : q[2])})`); $("tp-d1").setAttribute("transform", `translate(${x} ${y("g") - 1.5})`);''')
    json.dump({c:F[c] for c in 'bg'},open('ref/t/chartc.json','w'))
    L=dict(zip(range(756,793),[75,76,76,77,77,78,78,79,79,80,80,80,81,81,82,82,82,83,83,84,84,84,85,85,85,86,86,86,87,87,87,88,88,88,88,89,89]))
    M=[43,42,42,42,41,41,41,40,40,40,39,39,39,39,38,38,38,37,37,37,37,36,36,36,36,35,35,35,35,34,34,34,34,34,34,33,33]
    N=[35,35,34,34,34,34,33,33,33,33,33,33,33,32,32,32,32,32,32,32,32,31,31,31,31,31,31,31,31,31,31,30,30,30,30,30,30]
    json.dump({'a':756,'v':[list(q) for q in zip(L.values(),M,N)]},open('ref/t/pct.json','w'))
    v=json.load(open('ref/z/off.json'));json.dump({'a':746,'v':[[1,q[1]-v['v'][0][1],0] for q in v['v']]},open('ref/t/off1.json','w'))
    json.dump({'a':712,'v':[o['c%d'%f] for f in range(712,746)]},open('ref/t/chartx.json','w'))
