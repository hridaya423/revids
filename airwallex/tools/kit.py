"""Scene description -> compositions/*.html (SVG elements plus their motion tracks)."""
import json, os
from lib import shape, shift, WORK
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def rgb(c): return c if isinstance(c, str) else "#%02x%02x%02x" % tuple(int(round(v)) for v in c)
def esc(v): return str(v).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
def num(v): return round(float(v), 3) if isinstance(v, (float, __import__("numpy").floating)) else v
class Scene:
    def __init__(s, id, f0, f1, bg, title=""):
        s.id, s.f0, s.f1, s.bg, s.title = id, f0, f1, bg, title; s.body = []; s.defs = []; s.move = {}; s.attr = {}; s.cel = {}; s.lens = {}; s.dash = {}; s.names = set()
    def keys(s, tr, conv):
        """{abs frame: value|None} -> held keys; frames missing from the dict hide the element"""
        tr = {int(k): v for k, v in tr.items()}; out = []; prev = object()
        for n in range(s.f0, s.f1+1):
            v = tr.get(n); v = None if v is None else conv(v)
            if v != prev: out.append([n-s.f0, None] if v is None else [n-s.f0]+(v if isinstance(v, list) else [v]))
            prev = v
        if out and out[0][1] is None: out = out[1:]
        return out
    def nid(s, id): assert id not in s.names, id; s.names.add(id); return f"{s.id}-{id}"
    def tag(s, t, id, at, inner="", hidden=False):
        return f'<{t} id="{id}"'+"".join(f' {k.replace("_", "-")}="{esc(rgb(v) if isinstance(v, tuple) else v)}"' for k, v in at.items() if v is not None)+(' display="none"' if hidden else "")+(f">{inner}</{t}>" if inner else "/>")
    def put(s, x, to=None): (s.body if to is None else to).append(x)
    def word(s, id, name, tr, fill, to=None, fills=None, **at):
        """a traced shape moved by a track of [x, y, s] / [x, y, sx, sy] / dict"""
        i = s.nid(id); d = name if name[0] == "M" else shape(name)
        s.move[i] = s.keys(tr, lambda v: [num(float(a)) for a in v])
        if fills: s.attr.setdefault(i, {})["fill"] = s.keys(fills, rgb)
        s.put(s.tag("path", i, dict(d=d, fill=fill, **at), hidden=True), to)
    def cels(s, id, tr, fill, to=None, fills=None, **at):
        i = s.nid(id); s.cel[i] = s.keys(tr, str)
        if fills: s.attr.setdefault(i, {})["fill"] = s.keys(fills, rgb)
        s.put(s.tag("path", i, dict(d="M0 0", fill=fill, fill_rule="evenodd", **at), hidden=True), to)
    def el(s, id, t, at, keys=None, inner="", to=None, show=None):
        """any SVG element; keys = {attribute: {frame: value}}; show = frames it is visible"""
        i = s.nid(id); A = {}
        for k, tr in (keys or {}).items(): A[k.replace("_", "-")] = s.keys(tr, lambda v: num(v) if not isinstance(v, tuple) else rgb(v))
        if show is not None:
            A["display"] = [[k[0], "none" if k[1] is None else k[1]] for k in s.keys({n: "inline" for n in show}, str)]
            if A["display"] and A["display"][0][0] > 0: A["display"].insert(0, [0, "none"])
        if A: s.attr.setdefault(i, {}).update(A)
        s.put(s.tag(t, i, at, inner, hidden=show is not None), to); return i
    def rect(s, id, tr, fill, to=None, **at):
        """tr: {frame: [x, y, w, h]}"""
        K = {k: {n: (float(v[j]) if v else None) for n, v in tr.items()} for j, k in enumerate(("x", "y", "width", "height"))}
        return s.el(id, "rect", dict(fill=fill, **at), K, to=to, show=[int(n) for n, v in tr.items() if v])
    def group(s, id, to=None, **at):
        i = s.nid(id); inner = []
        class G(list): pass
        g = G(); g.close = lambda: s.put(s.tag("g", i, at, "\n".join(g) or "<g/>"), to); g.id = i; return g
    def clip(s, id, tr):
        i = s.nid(id); r = s.rect(id+"-box", tr, None, to=(b := [])); s.defs.append(f'<clipPath id="{i}">{b[0]}</clipPath>'); return f"url(#{i})"
    def html(s):
        T = json.dumps(dict(move=s.move, attr=s.attr, cels=s.cel, lens=s.lens, dash=s.dash), separators=(",", ":"))
        for q in ('"lens"', '"dash"'): T = T.replace('},'+q, '},\n'+q)
        T = T.replace('},"attr"', '},\n"attr"').replace('},"cels"', '},\n"cels"').replace(f',"{s.id}-', f',\n"{s.id}-')
        return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {rgb(s.bg)}; }}
    #root svg {{ position: absolute; inset: 0; width: 1920px; height: 1080px; display: block; }}
  </style>
  <div id="root" data-composition-id="{s.id}" data-width="1920" data-height="1080" data-duration="{(s.f1-s.f0+1)/25}">
    <!-- {s.title} (source frames {s.f0}-{s.f1}) -->
    <svg data-scene="{s.id}" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg" data-layout-ignore>
<defs>{"".join(s.defs)}</defs>
<rect id="{s.id}-bg" width="1920" height="1080" fill="{rgb(s.bg)}"/>
{chr(10).join(s.body)}
    </svg>
  </div>
  <script>
Film.scene("{s.id}", {s.f1-s.f0+1}, {T});
  </script>
</template>
'''
    def write(s): open(f"{ROOT}/compositions/{s.id}.html", "w").write(s.html())

def slots(per, tol=90):
    """{frame: [detected lines]} -> [{frame: line}] one dict per physical line, single-frame gaps filled"""
    S = []
    for n in sorted(per):
        used = set()
        for d in per[n]:
            best = None
            for i, s in enumerate(S):
                if i in used: continue
                ks = [k for k in s if k < n][-2:]; last = s[ks[-1]]["y"]; v = (s[ks[-1]]["y"]-s[ks[0]]["y"])/(ks[-1]-ks[0]) if len(ks) > 1 else 0
                if n-ks[-1] > 6: continue
                e = min(abs(d["y"]-last), abs(d["y"]-last-v*(n-ks[-1])))
                if e < tol and (best is None or e < best[0]): best = (e, i)
            if best: S[best[1]][n] = d; used.add(best[1])
            else: S.append({n: d}); used.add(len(S)-1)
    for s in S:
        ks = sorted(s)
        for a, b in zip(ks, ks[1:]):
            for m in range(a+1, b): s[m] = s[a]
    return S
def grid(s, id, per, axis, to=None, color=(85, 85, 85), extent=None, minlen=1, level=85):
    """straight dashed lines; axis 0 = horizontal"""
    L = slots(per); print(f"{s.id} {id}: {len(L)} lines", [(min(l), max(l)) for l in L])
    for i, l in enumerate(L):
        if len(l) < minlen: continue
        a, b = ("y1", "y2") if axis == 0 else ("x1", "x2"); st = dict(x1=0, x2=1920) if axis == 0 else dict(y1=0, y2=1080)
        if extent: st.update(extent)
        o = 0 if not extent else float(extent.get("x1" if axis == 0 else "y1", 0))
        K = {a: {n: d["y"] for n, d in l.items()}, b: {n: d["y"] for n, d in l.items()},
             "stroke-width": {n: round(d["lvl"]/level, 2) for n, d in l.items()},
             "stroke-dasharray": {n: f"{d['dash']} {round(d['P']-d['dash'], 3)}" for n, d in l.items()},
             "stroke-dashoffset": {n: round(o-d["ph"], 2) for n, d in l.items()}}
        s.el(f"{id}{i}", "line", dict(stroke=color, **st), K, to=to, show=list(l))
def gradient(s, id, a, b):
    i = s.nid(id); s.defs.append(f'<linearGradient id="{i}"><stop offset="0" stop-color="{rgb(a)}"/><stop offset="1" stop-color="{rgb(b)}"/></linearGradient>'); return f"url(#{i})"
Scene.gradient = gradient
def pixart(s, id, frames, roi, tex, fbright=None, box=None, to=None, dark=(155, 45, 0)):
    """orange textured pixel shapes: a texture stretched over the shape's box, cut by per-frame pixel masks, plus flat dark cells"""
    import lib
    B = {n: lib.maskbox(np.maximum(lib.bright(n, roi), (lib.shade(n, roi)*1.))) for n in frames} if box is None else box
    if box is None: B = {n: [b[0]+roi[0], b[1]+roi[1], b[2], b[3]] for n, b in B.items() if b}
    dk = lib.cels(id+"-dark", frames, roi, f=lib.shaded, **lib.PIX); br = lib.cels(id+"-bright", frames, roi, f=fbright or lib.bright, **lib.PIX)
    if any(dk.values()): s.cels(id+"-dark", dk, dark, to=to)
    m = s.nid(id+"-mask"); s.cel[m] = s.keys(br, str); s.defs.append(f'<clipPath id="{m}c"><path id="{m}" d="M0 0" clip-rule="evenodd"/></clipPath>')
    K = {k: {n: round(b[j], 2) for n, b in B.items()} for j, k in enumerate(("x", "y", "width", "height"))}
    s.el(id, "image", dict(href=tex, preserveAspectRatio="none", clip_path=f"url(#{m}c)"), K, to=to, show=list(B)); return B
Scene.pixart = pixart
import numpy as np
