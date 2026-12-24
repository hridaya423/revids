"""Render built scenes in headless Chromium and diff against the source. check.py [scene...] [--at n,n] [--step k]"""
import sys, glob, re, os, json, threading, http.server, functools
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from lib import frame, WORK
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+"/.."); OUT = os.environ.get("OUT", WORK+"/shots"); os.makedirs(OUT, exist_ok=True)
def one(a):
    sc, frames = a
    from playwright.sync_api import sync_playwright
    h = open(f"{ROOT}/compositions/{sc}.html").read().replace("<template>", "").replace("</template>", "")
    f0 = int(re.search(r"source frames (\d+)-", h).group(1))
    page = f'<!doctype html><base href="file://{ROOT}/"><body style="margin:0"><script src="assets/gsap.min.js"></script><script src="js/film.js"></script>{h}'
    p = f"{ROOT}/.dev-{sc}-{frames[0]}.html"; open(p, "w").write(page); res = []
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell"))[-1], args=["--force-color-profile=srgb"]); pg = b.new_page(viewport=dict(width=1920, height=1080)); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.goto("file://"+p); pg.evaluate("Promise.all([document.fonts.ready,...[...document.querySelectorAll('image')].map(i=>i.decode?i.decode().catch(()=>0):0)])")
            for n in frames:
                pg.evaluate(f"Film.scenes['{sc}']({n-f0})"); s = pg.screenshot(); open(f"{OUT}/{n:04d}.png", "wb").write(s)
                im = cv2.imdecode(np.frombuffer(s, np.uint8), 1)[:, :, ::-1].astype(np.float32); d = np.abs(im-frame(n)).mean(-1)
                res.append((n, float(d.mean()), float((d > 40).mean()*100)))
            b.close()
            if errs: print(sc, "ERRORS", errs[:3])
    finally: os.remove(p)
    return res
if __name__ == "__main__":
    a = sys.argv[1:]; at = None; step = 1
    if "--at" in a: i = a.index("--at"); at = [int(v) for v in a[i+1].split(",")]; del a[i:i+2]
    if "--step" in a: i = a.index("--step"); step = int(a[i+1]); del a[i:i+2]
    jobs = []
    for f in sorted(glob.glob(ROOT+"/compositions/*.html")):
        sc = os.path.basename(f)[:-5]
        if a and sc not in a: continue
        r = re.search(r"source frames (\d+)-(\d+)", open(f).read()); fr = [n for n in range(int(r[1]), int(r[2])+1) if (at is None or n in at)][::step]
        k = 24
        jobs += [(sc, fr[i:i+k]) for i in range(0, len(fr), k)]
    with Pool(6) as p: R = [x for r in p.imap(one, jobs, 1) for x in r]
    print("frame:mean-abs-diff/%pixels-off  ", " ".join(f"{n}:{m:.2f}/{q:.2f}" for n, m, q in R))
    print(f"frames {len(R)}  mean {np.mean([r[1] for r in R]):.3f}  worst", [(r[0], round(r[1], 2)) for r in sorted(R, key=lambda r: -r[1])[:6]])
