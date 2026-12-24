# scene id, first frame, last frame
S=[l.split() for l in open('scenes.txt') if l.strip()]
h=''.join(f'''      <div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-start="{int(a)/30:.6f}" data-duration="{(int(b)-int(a)+1)/30:.6f}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
''' for i,a,b in S)
face=lambda n,f,w:f'@font-face {{ font-family: "{n}"; src: url("assets/fonts/{f}"); font-weight: {w}; }}'
F='\n      '.join([face('Bot Sans','BotSans.otf','400'),face('Inter VF','Inter.ttf','100 900'),face('SF VF','SFNS.ttf','100 900'),face('Roboto VF','Roboto.ttf','100 900'),face('Merriweather VF','Merriweather.ttf','300 900'),face('Lato','Lato-Regular.ttf','400'),face('Lato','Lato-Bold.ttf','700'),face('Lato','Lato-Black.ttf','900')])
import os
aud='      <audio id="soundtrack" src="assets/soundtrack.m4a" data-start="0" data-duration="79.1" data-track-index="1" data-volume="1"></audio>\n'
open('index.html','w').write(f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Grok Bot film</title>
    <style>
      {F}
      html, body {{ margin: 0; background: #000; -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision; font-optical-sizing: none; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
    </style>
    <script src="assets/gsap.min.js"></script>
    <script src="assets/tracks.js"></script>
    <script src="assets/bots.js"></script>
    <script src="assets/rt.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="79.1" data-width="1920" data-height="1080" data-fps="30">
{h}{aud}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
