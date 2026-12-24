import sys,json;sys.path.insert(0,'tools')
from mkscene import mk
from ico import path
from s_chat import R,T,tx,k
W=(254,254,254)
def msg(cam,on,text,w,x=391.8,h=171,z=64.05,y=503.9,l=-.08): return f'''<g data-cam="{cam}" data-on="{on}">{R(343.9,367.8,47.65,500,-.05,'#1f1f1f','Research Bot')}{R(650.45,367.8,47.6,500,-.09,'#1f1f1f','10:02 AM')}
          <path d="M352 397H{w}a{h/2} {h/2} 0 0 1 0 {h}H{422 if h<180 else 440}Q335 {397+h-4} 335 {397+h*.49:.1f}V414Q335 397 352 397Z" fill="#eaeef7"/>{R(x,y,z,400,l,'#1f1f1f',text)}</g>'''
em=lambda n,x,y,w,h,e='':f'<image href="assets/emoji/{n}.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none"{e}/>'
mk('chat-react',830,994,f'''      <g data-on="830"><rect width="1920" height="79" fill="#f5f7fb"/><text id="cr-t" x="-1019" y="128.1" font-family="Bot Sans" font-size="129.4" letter-spacing=".25" fill="#0b0c0f" clip-path="url(#cr-c)">What testers mentioned</text></g>
      <g data-cam="c2c" data-on="830-906"><rect x="103.6" y="-900" width="1713.5" height="2050" rx="92" fill="#fefefe" stroke="#e1e1e1" stroke-width="4"/></g>
      {msg('m1c','830-872','Let me look up the latest tester feedback.',1532)}
      {msg('m2c','830-901','Testers love how light the headphones are.',1569)}
      <g data-cam="htc" data-on="838-901"><rect x="347.2" y="534.3" width="204.5" height="119" rx="59" fill="#eaeef7"/>{em('heart',383.4,563.2,64,62.8)}<text id="cr-n" x="474.5" y="614.3" font-family="Roboto VF" font-size="59" font-weight="500" fill="#444746">1</text></g>
      <g data-cam="hpc" data-on="841-901"><rect x="570.5" y="534.8" width="204" height="119" rx="59" fill="#eaeef7"/>{em('phones',609,563.4,59,64.6)}{R(697.8,615,59,500,0,'#444746','1')}</g>
      {msg('m3c','874-994','Want me to ping marketing?',1140.6,384.1,189.2,64.05,513.2)}
      <g data-bot="av2" data-even="" data-fill="#1084fe" data-on="830-934"/>
      <g data-cam="c2c" data-on="830-906"><rect x="110" y="555" width="1700" height="560" fill="url(#cr-f)"/>
        <g opacity=".34"><rect x="160" y="791" width="152" height="229" rx="76" fill="#d3e3fd"/><rect x="352" y="757" width="1181" height="300" rx="132" fill="#f7f8fa"/><rect x="1562" y="791" width="180" height="229" rx="76" fill="#f7f8fa"/></g>
        {path(675,(205,875,64,64),'#b0b7c4',fg=(172,176,188),bg=(238,243,254))}{R(469.9,928.3,67.1,400,-.1,'#d3d3d5','History is on')}{path(675,(1215,868,72,84),'#c6c6c6',fg=(196,196,196),bg=(252,252,252))}{path(675,(1390,894,60,24),'#c6c6c6',fg=(196,196,196),bg=(252,252,252))}{path(675,(1608,866,90,80),'#ebebeb',fg=(233,233,233),bg=(252,252,252))}</g>
      <g data-cam="tp" data-on="958-994"><rect x="1292.5" y="267.5" width="518" height="286" rx="143" fill="#d3e3fd" stroke="#3d78d8" stroke-width="10.5"/><g id="cr-th">{em('thumb',1391,325,164,168.5)}</g>{R(1612.7,461.1,147.9,700,0,'#041e49','1')}</g>''',
 defs='<linearGradient id="cr-f" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#fefefe" stop-opacity="0"/><stop offset=".29" stop-color="#fefefe" stop-opacity=".66"/><stop offset="1" stop-color="#fefefe" stop-opacity=".66"/></linearGradient><clipPath id="cr-c"><rect width="1920" height="79"/></clipPath>',
 pre='\n    const $ = (i) => document.getElementById(i), spin = [.0654, .1297, .078, .0504, .0317, .0194, .012, .007, .004, .002];',
 js='''      $("cr-n").textContent = f < 846 ? "1" : "2";
      $("cr-th").setAttribute("transform", `rotate(${((spin[f - 958] || 0) * 180) / Math.PI} 1473 409)`);''')
