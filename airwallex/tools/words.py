"""Split a line of settled text into word shapes."""
from lib import *
def split(n, f, roi, names, gap=8, thr=.35, up=6, blur=.3, prefix=""):
    """trace each word of one text line in frame n; returns {name: [x, y, 1]}"""
    x, y, w, h = roi; c = f(n, roi); on = np.where(c.max(0) > thr)[0]; runs = []
    for i in on:
        if runs and i-runs[-1][1] <= gap: runs[-1][1] = i
        else: runs.append([i, i])
    if len(runs) != len(names): print("SPLIT", n, names, len(runs), [(a+x, b+x) for a, b in runs], "gaps", [b[0]-a[1] for a, b in zip(runs, runs[1:])]); return {}
    P = {}
    for nm, (a, b) in zip(names, runs):
        a, b = max(0, a-3), min(w, b+4); d, lo, sz = reg(prefix+nm, tmask(c[:, a:b], (x+a, y), up, blur=blur, turd=k_turd(up))); P[nm] = [float(lo[0]), float(lo[1]), 1.0]
    return P
def k_turd(up): return up*up*2
