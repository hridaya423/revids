"""Writes index.html from the scene files."""
import re, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H=[]; FPS=25; N=805
for f in sorted(os.listdir(R+"/compositions")):
    t=open(f"{R}/compositions/{f}").read(); a,b=map(int,re.search(r"source frames (\d+)-(\d+)",t).groups()); i=f[:-5]
    H.append((a,b,i,re.search(r"<!-- (.*?) \(source",t)[1]))
assert H[0][0]==0 and H[-1][1]==N-1 and all(x[1]+1==y[0] for x,y in zip(H,H[1:])), H
# HyperFrames runtimes before 0.10 snap time down to a 30 fps grid (up to 33.3 ms back). Scenes start LEAD early, under one 25 fps frame, and film.js subtracts it.
LEAD=.0345
at=lambda n: 0 if n==0 else n/FPS if n==N else round(n/FPS-LEAD,4)
hosts="\n".join(f'    <div id="{i}" class="clip" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-lead="{0 if a==0 else LEAD}" data-start="{at(a):g}" data-duration="{at(b+1)-at(a):.4f}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" data-label="{t}"></div>' for a,b,i,t in H)
open(R+"/index.html","w").write(f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Airwallex x T:0</title>
  <script src="assets/gsap.min.js"></script>
  <script src="js/film.js"></script>
  <style>
    html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
    #film {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
    #film > .clip {{ position: absolute; inset: 0; width: 1920px; height: 1080px; }}
  </style>
</head>
<body>
  <div id="film" data-composition-id="main" data-start="0" data-duration="{N/FPS:g}" data-width="1920" data-height="1080" data-fps="{FPS}">
{hosts}
    <audio id="soundtrack" src="assets/soundtrack.m4a" data-start="0" data-duration="{N/FPS:g}" data-track-index="10" data-volume="1"></audio>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = gsap.timeline({{ paused: true }}).to({{}}, {{ duration: {N/FPS:g} }});
  </script>
</body>
</html>
'''); print(len(H),"scenes")
