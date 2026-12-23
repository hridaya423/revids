import json,sys,cv2,numpy as np
sys.path.insert(0,'.'); from clips import C; from cur import out
P='./'; J=lambda x:json.dumps(x,separators=(',',':')); D=json.load(open('trace.json'))
rgb=lambda b:'rgb(%d,%d,%d)'%tuple(round(v) for v in b[::-1])
def w(n,s): open(P+'js/'+n,'w').write(s)
w('ink.js','window.INK='+J(dict(ink=D['ink'],mix=D['mix'],light=D['light'],logo=rgb(D['ink_bgr'][0]),dark=rgb(D['ink_bgr'][1])))+';window.WIN='+J(D['win'])+';')
w('words.js','window.WORDS='+J(D['word'])+';')
w('pixel.js','window.PIXEL='+J(dict(scene=json.load(open('px.json')),text=D['sec']))+';')
w('led.js','window.LED='+open('led.json').read()+';'); w('space.js','window.SPACE='+open('space.json').read()+';')
w('montage.js','window.MONTAGE='+open('montage.json').read()+';window.LABELS='+open('lab.json').read()+';')
rng=np.random.default_rng(7)
def noise(s): return cv2.GaussianBlur(np.tile(rng.normal(size=(512,512,3)).astype(np.float32),(3,3,1)),(0,0),s)[512:1024,512:1024]
z=noise(.95); z/=z.std(); g=z.mean(2,keepdims=True); g/=g.std(); z=.8*g+.6*z; z/=z.std()
for q,v in(('up',z),('down',-z)): cv2.imwrite(P+f'assets/still/grain-{q}.png',np.clip(v*8*1.35,0,255).round().astype(np.uint8))
CL=[(104,123)]+C
v='\n'.join(f'      <video id="shot-{a:04d}" class="clip" data-start="{a/25:g}" data-duration="{(b-a+1)/25:g}" data-track-index="1" src="assets/plates/p{a:04d}.mp4" muted playsinline></video>' for a,b in CL)
open(P+'index.html','w').write(f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>What we make of this moment</title>
    <style>
      html, body {{ margin: 0; background: #000; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      video {{ position: absolute; inset: 0; width: 1920px; height: 1080px; z-index: 1; }}
      #film {{ position: absolute; inset: 0; width: 1920px; height: 1080px; z-index: 2; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="72" data-width="1920" data-height="1080" data-fps="25">
{v}
      <canvas id="film" class="clip" data-start="0" data-duration="72" data-track-index="2" width="1920" height="1080"></canvas>
      <audio id="soundtrack" src="assets/soundtrack.m4a" data-start="0" data-duration="72" data-track-index="3" data-volume="1"></audio>
    </div>
    <script src="assets/gsap.min.js"></script>
'''+''.join(f'    <script src="js/{x}.js"></script>\n' for x in('ink','words','led','pixel','space','montage','film'))+'''  </body>
</html>
''')
