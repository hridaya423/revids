"""Tracing and motion fitting against the source frames (dev tool, not used at render time)."""
import cv2, numpy as np, subprocess, re, os, json, functools, tempfile
SP = os.environ.get("FRAMES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "frames"))
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work"); os.makedirs(WORK, exist_ok=True)

@functools.lru_cache(6)
def frame(n): return cv2.imread(f"{SP}/{n:04d}.png")[:, :, ::-1].astype(np.float32)

def cov(n, fg, bg, roi=None):
    """0..1 coverage of fg over bg."""
    im = frame(n)
    if roi: x, y, w, h = roi; im = im[y:y+h, x:x+w]
    fg, bg = np.array(fg, np.float32), np.array(bg, np.float32); d = fg - bg
    return np.clip(((im - bg) @ d) / (d @ d), 0, 1)

def potrace(mask, up, ox=0, oy=0, alphamax=1.0, turd=8, opt=1.2, nd=2):
    """bool mask at `up`x -> path string in source px."""
    with tempfile.TemporaryDirectory() as t:
        h, w = mask.shape
        with open(t+"/a.pbm", "wb") as f: f.write(b"P4\n%d %d\n" % (w, h)); f.write(np.packbits(mask, axis=1).tobytes())
        subprocess.run(["potrace", "-s", "-u", "100", "-t", str(turd), "-a", str(alphamax), "-O", str(opt), "-o", t+"/a.svg", t+"/a.pbm"], check=True)
        s = open(t+"/a.svg").read()
    out = []
    for d in re.findall(r' d="([^"]+)"', s):
        toks = re.findall(r"[a-zA-Z]|-?\d+", d); i = 0; cur = [0, 0]; cmd = None; start = [0, 0]
        def pt(p): return f"{round(p[0]/100/up+ox, nd):g} {round((h-p[1]/100)/up+oy, nd):g}"
        # potrace -s: transform translate(0,h) scale(.01,-.01) when -u 100
        while i < len(toks):
            if toks[i].isalpha(): cmd = toks[i]; i += 1
            if cmd in "zZ": out.append("Z"); cur = start[:]; continue
            n = {"m": 1, "l": 1, "c": 3}[cmd.lower()]
            pts = [[int(toks[i+2*k]), int(toks[i+2*k+1])] for k in range(n)]; i += 2*n
            if cmd.islower(): pts = [[p[0]+cur[0], p[1]+cur[1]] for p in pts]
            cur = pts[-1][:]
            if cmd in "mM": start = cur[:]; out.append("M"+pt(cur)); cmd = "l" if cmd == "m" else "L"
            else: out.append({"l": "L", "c": "C"}[cmd.lower()]+" ".join(pt(p) for p in pts))
    return "".join(out)

def trace(n, fg, bg, roi, up=8, thr=.5, **k):
    c = cov(n, fg, bg, roi); h, w = c.shape
    c = np.pad(c, 2, mode="edge") if k.pop("edge", False) else np.pad(c, 2)
    big = cv2.resize(c, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), up*.22)
    return potrace(big > thr, up, roi[0]-2, roi[1]-2, turd=k.pop("turd", up*up), **k)

NUM = re.compile(r"([MLCZ])([^MLCZ]*)")
@functools.lru_cache(4096)
def flat(d, k=8):
    """path -> list of polygons"""
    polys, cur = [], []
    for c, a in NUM.findall(d):
        v = np.array([float(t) for t in a.replace(",", " ").split()]).reshape(-1, 2) if a.strip() else None
        if c == "M":
            if len(cur) > 2: polys.append(np.array(cur))
            cur = [v[0]]
        elif c == "L": cur += list(v)
        elif c == "C":
            for j in range(0, len(v), 3):
                p0 = cur[-1]; p1, p2, p3 = v[j:j+3]; t = np.linspace(0, 1, k+1)[1:, None]
                cur += list((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3)
        elif c == "Z":
            if len(cur) > 2: polys.append(np.array(cur))
            cur = [cur[0]] if cur else []
    if len(cur) > 2: polys.append(np.array(cur))
    return polys

def bbox(d): a = np.concatenate(flat(d)); return a.min(0), a.max(0)
def shift(d, dx, dy, s=1, nd=2):
    def f(m):
        c, a = m.groups()
        if not a.strip(): return c
        v = np.array([float(t) for t in a.split()]).reshape(-1, 2)*s+[dx, dy]
        return c+" ".join(f"{round(q, nd):g}" for q in v.ravel())
    return NUM.sub(f, d)

def raster(d, M, roi, ss=4):
    x, y, w, h = roi
    img = np.zeros((h*ss, w*ss), np.uint8)
    ps = [np.round(((p @ M[:, :2].T + M[:, 2] - [x, y])*ss-.5)*16).astype(np.int32) for p in flat(d)]
    cv2.fillPoly(img, ps, 255, cv2.LINE_8, 4)
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255

def mat(p, mode):
    if mode == "xy": x, y = p; s = sy = 1; r = 0
    elif mode == "xys": x, y, s = p; sy = s; r = 0
    elif mode == "xysr": x, y, s, r = p; sy = s
    elif mode == "xyst": x, y, s, sy = p; r = 0
    c, q = np.cos(r), np.sin(r)
    return np.array([[s*c, -sy*q, x], [s*q, sy*c, y]])

def fit(target, d, p0, roi, mode="xys", scale0=None, weight=None, iters=25, pyr=(6, 2, 0)):
    """Gauss-Newton: coverage image `target` (roi sized) against path d under transform."""
    p = np.array(p0, float); size = np.ptp(np.concatenate(flat(d)), axis=0).max()
    st = {"xy": [.25, .25], "xys": [.25, .25, .5/size], "xysr": [.25, .25, .5/size, .5/size], "xyst": [.25, .25, .5/size, .5/size]}[mode]
    fixs = scale0
    def render(p):
        M = mat(p, mode)
        if mode == "xy" and fixs: M[:, :2] *= fixs
        return raster(d, M, roi)
    W = 1 if weight is None else weight
    err = None
    for sg in pyr:
        G = (lambda a: cv2.GaussianBlur(a, (0, 0), sg)) if sg else (lambda a: a)
        T = G(target); k = max(1, sg)
        for it in range(iters):
            r0 = G(render(p)); res = (T-r0)*W
            J = np.stack([((G(render(p+np.eye(len(p))[i]*st[i]*k))-G(render(p-np.eye(len(p))[i]*st[i]*k)))*W).ravel()/2 for i in range(len(p))], 1)
            H = J.T@J; H += np.eye(len(p))*(np.trace(H)*1e-6+1e-9)
            dp = np.clip(np.linalg.solve(H, J.T@res.ravel()), -6, 6)*np.array(st)*k
            p = p+dp
            if np.all(np.abs(dp/np.array(st)) < .01): break
    e = np.abs((target-render(p))*W).mean()/max(1e-6, np.abs(target*W).mean())
    return p, float(e)

def ink(c, thr=.5):
    """subpixel ink box of a coverage image"""
    cols, rows = c.max(0), c.max(1)
    def edges(v):
        i = np.where(v > thr)[0]
        if not len(i): return None
        a, b = i[0], i[-1]
        lo = a-(v[a-1] if a > 0 else 0); hi = b+1+(v[b+1] if b+1 < len(v) else 0)
        return float(lo), float(hi)
    ex, ey = edges(cols), edges(rows)
    return None if ex is None or ey is None else (ex[0], ey[0], ex[1], ey[1])

def save(name, obj): json.dump(obj, open(f"{WORK}/{name}.json", "w"), separators=(",", ":"))
def load(name): return json.load(open(f"{WORK}/{name}.json"))

FULL = (0, 0, 1920, 1080)
CR, GR, IK, BK, WT = (245, 242, 239), (1, 229, 147), (15, 15, 15), (0, 0, 0), (255, 255, 255)
def glyph(name, n, fg, bg, roi, **k):
    """trace, normalise to top-left origin, store in work/shapes.json"""
    d = trace(n, fg, bg, roi, **k); lo, hi = bbox(d); d = shift(d, -lo[0], -lo[1])
    f = WORK+"/shapes.json"; S = json.load(open(f)) if os.path.exists(f) else {}
    S[name] = d; json.dump(S, open(f, "w")); print(name, "at", lo.round(2), "size", (hi-lo).round(2), "len", len(d)); return d, lo, hi-lo
def shape(name): return json.load(open(WORK+"/shapes.json"))[name]

def near(n, col, roi, tol=60):
    x, y, w, h = roi; im = frame(n)[y:y+h, x:x+w]
    return np.abs(im-np.array(col)).max(-1) < tol
def series(frames, d, fg, bg, init, roi=FULL, mode="xys", scale=None, avoid=None, keep=None, verbose=True, pyr=(6, 2, 0), margin=14):
    """track d; init = params or {frame: params}. roi shrinks to the predicted box."""
    out = {}; p = None; lo, hi = bbox(d); prev = None
    for n in frames:
        if prev is not None and np.array_equal(frame(n), frame(prev)): out[n] = out[prev]; continue
        if isinstance(init, dict): p = init.get(n, p)
        elif p is None: p = init
        s = p[2] if mode != "xy" else (scale or 1); sy = p[3] if mode == "xyst" else s
        x0, y0 = max(roi[0], int(p[0]+lo[0]*s-margin)), max(roi[1], int(p[1]+lo[1]*sy-margin))
        x1, y1 = min(roi[0]+roi[2], int(p[0]+hi[0]*s+margin)), min(roi[1]+roi[3], int(p[1]+hi[1]*sy+margin))
        r = (x0, y0, x1-x0, y1-y0)
        w = None
        if avoid is not None:
            w = 1-cv2.dilate(near(n, avoid, r, 110).astype(np.uint8), np.ones((5, 5))).astype(np.float32)
        q, e = fit(cov(n, fg, bg, r), d, p, r, mode, scale, w, pyr=pyr)
        if verbose: print(n, np.round(q, 3), f"err {e:.3f}")
        p = q; out[n] = [round(float(v), 4) for v in q]; prev = n
    return out

def green(n, roi=FULL):
    x, y, w, h = roi; im = frame(n)[y:y+h, x:x+w]
    return np.clip((im[..., 1]-im[..., 0])/228, 0, 1)
def tmask(c, roi, up=6, thr=.5, blur=.25, **k):
    c = np.pad(c, 2, mode="edge"); big = cv2.resize(c.astype(np.float32), None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), up*blur)
    return potrace(big > thr, up, roi[0]-2, roi[1]-2, turd=k.pop("turd", up*up*2), **k)
def cels(name, frames, roi=FULL, f=green, under=None, up=2, blur=.3, grow=4, **k):
    """per-frame vector drawings; `under` = coverage of whatever sits on top, the drawing is continued beneath it"""
    out = {}; prev = None
    for n in frames:
        if prev is not None and np.array_equal(frame(n), frame(prev)): out[n] = out[prev]; continue
        prev = n; c = f(n, roi)
        if under:
            u = under(n, roi) > .02; g = cv2.dilate((c > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*grow+1,)*2)) > 0; c = np.where(u & g, 1, c)
        ys, xs = np.where(c > .3)
        if not len(ys): out[n] = None; continue
        x0, x1, y0, y1 = max(0, xs.min()-3), xs.max()+4, max(0, ys.min()-3), ys.max()+4
        d = tmask(c[y0:y1, x0:x1], (roi[0]+x0, roi[1]+y0), up, blur=blur, turd=k.get("turd", 6), opt=k.get("opt", 1.0), nd=1); out[n] = d or None
    print(name, len(set(out.values())), "cels", sum(len(v or "") for v in set(out.values())), "bytes"); return out
def dark(n, roi=FULL):
    """ink coverage where the backdrop is cream or green"""
    x, y, w, h = roi; im = frame(n)[y:y+h, x:x+w]; m = im.max(-1); g = green(n, roi); hi = 245-16*g
    return np.clip((hi-m)/(hi-15), 0, 1)
def white(n, roi=FULL):
    """white coverage over black or green"""
    x, y, w, h = roi; return np.clip(frame(n)[y:y+h, x:x+w, 0]/245, 0, 1)

def reg(name, d):
    lo, hi = bbox(d); d = shift(d, -lo[0], -lo[1])
    f = WORK+"/shapes.json"; S = json.load(open(f)) if os.path.exists(f) else {}
    S[name] = d; json.dump(S, open(f, "w")); print(name, "at", lo.round(2), "size", (hi-lo).round(2), "len", len(d)); return d, lo, hi-lo
def grab(name, c, roi, up=3, blur=.4, **k): return reg(name, tmask(c, roi, up, blur=blur, **k))
def track(frames, d, f, init, roi=FULL, mode="xys", scale=None, avoid=None, pyr=(6, 2, 0), margin=14, verbose=True, pad=5):
    """like series, but f(n, roi) gives the coverage image"""
    out = {}; p = None; lo, hi = bbox(d); prev = None
    for n in frames:
        if prev is not None and np.array_equal(frame(n), frame(prev)): out[n] = out[prev]; continue
        if isinstance(init, dict): p = init.get(n, p)
        elif p is None: p = init
        s = p[2] if mode != "xy" else (scale or 1); sy = p[3] if mode == "xyst" else s
        x0, y0 = max(roi[0], int(p[0]+lo[0]*s-margin)), max(roi[1], int(p[1]+lo[1]*sy-margin))
        x1, y1 = min(roi[0]+roi[2], int(p[0]+hi[0]*s+margin)), min(roi[1]+roi[3], int(p[1]+hi[1]*sy+margin))
        r = (x0, y0, x1-x0, y1-y0); w = None
        if avoid is not None: w = 1-cv2.dilate((avoid(n, r) > .1).astype(np.uint8), np.ones((pad, pad))).astype(np.float32)
        q, e = fit(f(n, r), d, p, r, mode, scale, w, pyr=pyr)
        if verbose: print(n, np.round(q, 3), f"err {e:.3f}")
        p = q; out[n] = [round(float(v), 4) for v in q]; prev = n
    return out

def locate(c, d, roi, scales, q=4, avoid=None):
    """coarse search: best (x, y, s) of path d in coverage image c"""
    best = (-9, None); lo, hi = bbox(d); C = cv2.resize(c, None, fx=1/q, fy=1/q, interpolation=cv2.INTER_AREA)
    for s in scales:
        w, h = (hi-lo)*s; W, H = int(w/q)+3, int(h/q)+3
        px, py = W//2, H//2
        P = cv2.copyMakeBorder(C, py, py, px, px, cv2.BORDER_CONSTANT, value=0)
        if P.shape[0] < H or P.shape[1] < W: continue
        T = raster(d, np.array([[s/q, 0, 1-lo[0]*s/q], [0, s/q, 1-lo[1]*s/q]]), (0, 0, W, H))
        R = cv2.matchTemplate(P, T, cv2.TM_CCOEFF_NORMED); _, v, _, l = cv2.minMaxLoc(R)
        if v > best[0]: best = (v, [roi[0]+(l[0]-px+1)*q-lo[0]*s, roi[1]+(l[1]-py+1)*q-lo[1]*s, s])
    return best
F = {}
def job(a):
    key, frames, name, fn, o = a; o = dict(o)
    d = name if name[0] == "M" else shape(name); f = F.get(fn) or globals()[fn]; roi = tuple(o.get("roi", FULL)); mode = o.get("mode", "xys")
    av = o.get("avoid"); av = globals()[av] if av else None; scales = o.get("scales", [1]); m = o.get("margin", 12); tol = o.get("tol", .06)
    p = o.get("init"); out = {}; errs = {}; prev = None; lo, hi = bbox(d)
    for n in frames:
        if prev is not None and np.array_equal(frame(n), frame(prev)): out[n] = out[prev]; errs[n] = errs[prev]; continue
        def run(p, pyr):
            s = p[2] if mode != "xy" else o.get("scale", 1); sy = p[3] if mode == "xyst" else s; e = m+(s*max(hi-lo)*.25 if mode == "xysr" else 0)
            x0, y0 = max(roi[0], int(p[0]+lo[0]*s-e)), max(roi[1], int(p[1]+lo[1]*sy-e))
            x1, y1 = min(roi[0]+roi[2], int(p[0]+hi[0]*s+e)), min(roi[1]+roi[3], int(p[1]+hi[1]*sy+e))
            if x1-x0 < 4 or y1-y0 < 4: return p, 9
            r = (x0, y0, x1-x0, y1-y0); c = f(n, r)
            w = 1-cv2.dilate((av(n, r) > .1).astype(np.uint8), np.ones((5, 5))).astype(np.float32) if av else None
            try: return fit(c, d, p, r, mode, o.get("scale"), w, pyr=pyr)
            except Exception: return p, 9
        best = (None, 9)
        if p is not None: best = run(p, (2, 0))
        if best[1] > tol and p is not None and len(out) > 1:
            k = list(out)[-2:]; v = np.array(out[k[1]])*2-np.array(out[k[0]]); b = run(v, (6, 2, 0)); best = min(best, b, key=lambda t: t[1])
        if best[1] > tol:
            v, q = locate(f(n, roi), d, roi, scales)
            if q is not None:
                q = q[:2] if mode == "xy" else q+[0] if mode == "xysr" else q+[q[2]] if mode == "xyst" else q
                best = min(best, run(q, (4, 1, 0)), key=lambda t: t[1])
        if best[0] is None: out[n] = None; errs[n] = 9; prev = n; continue
        p = best[0]; out[n] = [round(float(v), 4) for v in p]; errs[n] = round(best[1], 3); prev = n
    return key, out, errs
def pool(jobs, scene=None, procs=8, show=True):
    from concurrent.futures import ProcessPoolExecutor
    f = f"{WORK}/{scene}.json"; T = json.load(open(f)) if scene and os.path.exists(f) else {}
    with ProcessPoolExecutor(procs) as ex:
        for key, out, errs in ex.map(job, jobs):
            T.setdefault(key, {}).update({str(k): v for k, v in out.items()})
            bad = {n: e for n, e in errs.items() if e > .06}
            print(f"{key}: {len(out)} frames, median err {np.median(list(errs.values())):.3f}", "BAD "+str(bad) if bad else "")
            if show:
                k = list(out); print("   ", k[0], out[k[0]], "...", k[-1], out[k[-1]])
    if scene: json.dump(T, open(f, "w"), separators=(",", ":"))
    return T

def affine(v):
    x, y, s = v[:3]; sy = v[3] if len(v) > 3 else s; r = np.radians(v[4]) if len(v) > 4 else 0; c, q = np.cos(r), np.sin(r)
    return np.array([[s*c, -sy*q, x], [s*q, sy*c, y]])
LENS = {"atan": lambda r, k: np.arctan(r*k)/k, "div": lambda r, k: r/(1+(k*r)**2), "poly": lambda r, k: r*(1-(k*r)**2), "sqrt": lambda r, k: r/np.sqrt(1+(k*r)**2), "sin": lambda r, k: np.sin(np.minimum(r*k,1.57))/k}
def lens(P, k, kind="atan", c=(960, 540)):
    v = P-np.array(c); r = np.maximum(np.hypot(v[:, 0], v[:, 1]), 1e-6); return v*(LENS[kind](r, k)/r)[:, None]+np.array(c)
def raster_polys(ps, roi, ss=4):
    x, y, w, h = roi; img = np.zeros((h*ss, w*ss), np.uint8)
    cv2.fillPoly(img, [np.round(((p-[x, y])*ss-.5)*16).astype(np.int32) for p in ps], 255, cv2.LINE_8, 4)
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255

def dashed(im, lo=10, hi=150, minrun=.22):
    """find horizontal dashed lines in a luminance image: [(y centre, integrated level, period, dash, first dash start)]"""
    H, W = im.shape; ok = (im > lo) & (im < hi); fr = ok.mean(1); out = []
    rows = [y for y in range(1, H-1) if fr[y] > minrun and fr[y] > .8*fr[max(0, y-2):y+3].max()]
    grp = []
    for y in rows:
        if grp and y-grp[-1][-1] <= 2: grp[-1].append(y)
        else: grp.append([y])
    for g in grp:
        y0, y1 = max(0, g[0]-2), min(H, g[-1]+3); b = im[y0:y1]; good = b.max(0) < hi
        p = np.where(good, b.sum(0), np.nan); lvl = np.nanpercentile(p, 80)
        if lvl < 12: continue
        on = np.nan_to_num(p, nan=0)/lvl
        ups = [x-(on[x]-.5)/(on[x]-on[x-1]+1e-9)+.5 for x in range(1, W) if on[x] >= .5 > on[x-1] and good[x-1] and good[x]]
        dns = [x-(.5-on[x])/(on[x-1]-on[x]+1e-9)+.5 for x in range(1, W) if on[x] < .5 <= on[x-1] and good[x-1] and good[x]]
        if len(ups) < 6 or len(dns) < 6: continue
        def lin(e):
            e = np.array(e); P = np.median(np.diff(e)[np.diff(e) > 5]) if (np.diff(e) > 5).any() else 20
            for _ in range(4):
                # robust phase + period
                c = np.exp(2j*np.pi*e/P).mean(); a = np.angle(c)/(2*np.pi)*P; k = np.round((e-a)/P); r = e-a-k*P; w = np.abs(r) < P*.2
                if w.sum() < 4: return None
                q = np.polyfit(k[w], e[w], 1); P = q[0]
            return q[0], q[1], np.abs(e[w]-np.polyval(q, k[w])).mean(), w.mean()
        a, d = lin(ups), lin(dns)
        if a is None or d is None: continue
        P = (a[0]+d[0])/2; ln = (d[1]-a[1]) % P
        cols = on > .8; yy = (b[:, cols].mean(1)*np.arange(y0, y1)).sum()/b[:, cols].mean(1).sum()+.5
        pk = b[:, cols].mean(1)
        out.append(dict(y=round(float(yy), 2), lvl=round(float(lvl), 1), P=round(float(P), 3), dash=round(float(ln), 2), ph=round(float(a[1] % P), 2), q=round(float(a[2]), 2), n=round(float(a[3]), 2), rows=pk.round(0).tolist()))
    return out
def lum(n): return frame(n) @ np.array([.2126, .7152, .0722], np.float32)

# --- pixel art over black -------------------------------------------------
def _open(m, k): return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8)) > 0
def redish(n, roi=FULL):
    """1 on the orange texture, its dark shade, white excluded"""
    x, y, w, h = roi; a = frame(n)[y:y+h, x:x+w]; return a
def shade(n, roi=FULL):
    x, y, w, h = roi; a = frame(n)[y:y+h, x:x+w]; m = (a[..., 0] > 100) & (a[..., 0] < 200) & (a[..., 2] < 60) & (a[..., 1] < 90); return _open(m, 4)
def bright(n, roi=FULL):
    x, y, w, h = roi; a = frame(n)[y:y+h, x:x+w]; s = cv2.dilate(shade(n, roi).astype(np.uint8), np.ones((5, 5))) > 0
    lo = np.where(s, 155, 0); return np.clip((a[..., 0]-lo)/(255-lo), 0, 1)
def shaded(n, roi=FULL):
    s = shade(n, roi); c = np.clip(frame(n)[roi[1]:roi[1]+roi[3], roi[0]:roi[0]+roi[2], 0]/155, 0, 1); return np.where(cv2.dilate(s.astype(np.uint8), np.ones((5, 5))) > 0, c, 0)
def orange(n, roi=FULL):
    x, y, w, h = roi; a = frame(n)[y:y+h, x:x+w]; w_ = np.clip((a[..., 2]-60)/195, 0, 1); return np.clip(bright(n, roi)-w_, 0, 1)
PIX = dict(up=3, blur=.15, alphamax=0, opt=.1, turd=3)
def texture(path, n, roi, f=bright, thr=.97):
    """crop of the textured pixels, holes filled outward so any mask can sit on it"""
    x, y, w, h = roi; a = frame(n)[y:y+h, x:x+w].astype(np.uint8); m = cv2.erode((f(n, roi) > thr).astype(np.uint8), np.ones((3, 3))) == 0
    _, lab = cv2.distanceTransformWithLabels(m.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(~m); lut = np.zeros((lab.max()+1, 2), int); lut[lab[ys, xs]] = np.stack([ys, xs], 1)
    q = lut[lab]; o = a[q[..., 0], q[..., 1]]; b = cv2.GaussianBlur(o, (0, 0), 4); o = np.where(m[..., None], b, o); cv2.imwrite(path, o[:, :, ::-1], [1, 94]); print(path, o.shape)
def maskbox(c, thr=.5):
    b = ink(c, thr); return None if b is None else [b[0], b[1], b[2]-b[0], b[3]-b[1]]
def core(n, d, p):
    x0, y0 = [int(v)-2 for v in p[:2]]; hi = bbox(d)[1]; s = p[2] if len(p) > 2 else 1
    a, b = max(0, x0), max(0, y0); r = (a, b, min(1920, int(x0+hi[0]*s+5))-a, min(1080, int(y0+hi[1]*s+5))-b)
    return r, raster(d, mat([p[0], p[1], s], "xys"), r)
def tone(n, d, p, bg=0):
    """colour that best explains a small shape's pixels over a flat backdrop"""
    r, m = core(n, d, p); a = frame(n)[r[1]:r[1]+r[3], r[0]:r[0]+r[2]]; return tuple(np.clip((((a-bg)*m[..., None]).sum((0, 1))/(m*m).sum()+bg), 0, 255).round().astype(int).tolist())
def ramp(n, d, p, parts=2):
    """colours along x inside a shape"""
    r, m = core(n, d, p); a = frame(n)[r[1]:r[1]+r[3], r[0]:r[0]+r[2]]; k = m > .98; xs = np.where(k)[1]; e = np.linspace(xs.min(), xs.max()+1, parts*3+1); X = np.arange(m.shape[1])[None, :]
    return [tuple(np.median(a[k & (X >= e[i]) & (X < e[i+1])], 0).round().astype(int).tolist()) for i in (0, -2+len(e)-0)] if parts == 2 else None
def _pt(a):
    c, roi, k = a; c = c.astype(np.float32)/255; ys, xs = np.where(c > .3)
    if not len(ys): return None
    x0, x1, y0, y1 = max(0, xs.min()-3), xs.max()+4, max(0, ys.min()-3), ys.max()+4
    return tmask(c[y0:y1, x0:x1], (roi[0]+x0, roi[1]+y0), **k) or None
def _ptf(a):
    n, f, roi, k = a; return n, _pt(((np.clip((F.get(f) or globals()[f])(n, roi), 0, 1)*255).astype(np.uint8), roi, k))
def pcels(frames, fname, rois=FULL, procs=8, threads=False, **k):
    """parallel cels: fname registered in F; rois = roi or {frame: roi}"""
    from concurrent.futures import ProcessPoolExecutor
    kw = dict(up=2, blur=.3, turd=6, opt=1.0, nd=1); kw.update(k); J = [(n, fname, rois[n] if isinstance(rois, dict) else rois, kw) for n in frames]
    from concurrent.futures import ThreadPoolExecutor
    with (ThreadPoolExecutor if threads else ProcessPoolExecutor)(procs) as ex: out = dict(ex.map(_ptf, J))
    print(fname, sum(v is not None for v in out.values()), "cels", sum(len(v or "") for v in out.values()), "bytes"); return out
