"""Reads flower positions, sizes and colours from the source frames into blender/field_flowers.json
(grass-image coordinates, 1560x430). Run from the project root; only numbers are kept, no pixels."""
import json
import numpy as np, cv2
from scipy import ndimage

src = open('js/scenes/02-field.js').read()
G = np.array(eval('[' + src.split('const GRASS = [')[1].split('];')[0] + ']'))

def warp(n):
    im = cv2.imread(f'_ref/frames/{n:04d}.png')
    Y, X = np.mgrid[0:430, 0:1560].astype(np.float32)
    x, y = X - 240, Y + 360 - 40
    H = np.append(G[n - 20], 1)
    w = H[6] * x + H[7] * y + H[8]
    u, v = (H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w
    ok = (u >= 1) & (u < 1278) & (v >= 1) & (v < 718)
    return cv2.remap(im, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR), ok

Y, X = np.mgrid[0:430, 0:1560]
horizon = np.interp(X, [0, 240, 500, 700, 900, 1100, 1300, 1560], [38, 40, 62, 78, 92, 112, 130, 140])
img = np.zeros((430, 1560, 3), np.uint8)
have = np.zeros((430, 1560), bool)
for n, x0, x1 in [(20, 620, 1270), (30, 240, 620), (30, 1270, 1520), (20, 100, 1400), (30, 620, 1270), (41, 1300, 1560), (25, 0, 300)]:
    a, ok = warp(n)
    m = ok & ~have & (X >= x0) & (X < x1)
    if (n, x0) == (30, 620): m &= Y > 348
    img[m] = a[m]; have |= m

b, g, r = [img[..., i].astype(int) for i in range(3)]
green = (g > r + 6) & (g > b + 14)
dark = (r + g + b) < 150
sky = (b > r + 30) & (b > 190) & (g > 150)
mask = have & ~green & ~dark & (Y > horizon - 6) & ~(sky & (Y < horizon + 45))
mask = ndimage.binary_opening(mask, iterations=1)

lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
pix = lab[mask].astype(np.float32)
cv2.setRNGSeed(3)
_, labels, centres = cv2.kmeans(pix, 11, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 3, cv2.KMEANS_PP_CENTERS)
cls = np.full(mask.shape, -1); cls[mask] = labels.ravel()
size = lambda v: float(np.interp(v, [40, 130, 260, 430], [21, 27, 38, 52]))

found = []
for k in range(len(centres)):
    cc, num = ndimage.label(cls == k)
    for i, sl in enumerate(ndimage.find_objects(cc), 1):
        ys, xs = np.nonzero(cc[sl] == i); ys += sl[0].start; xs += sl[1].start
        d = size(ys.mean()); typical = 0.55 * d * d
        if len(ys) < 0.18 * typical: continue
        parts = max(1, int(round(len(ys) / typical)))
        pts = np.stack([xs, ys], 1).astype(np.float32)
        if parts > 1:
            _, pl, _ = cv2.kmeans(pts, parts, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 2, cv2.KMEANS_PP_CENTERS)
            pl = pl.ravel()
        else: pl = np.zeros(len(pts), int)
        for j in range(parts):
            p = pts[pl == j]
            if len(p) < 20: continue
            c = p.mean(0); ev, vec = np.linalg.eigh(np.cov((p - c).T))
            major, minor = 4 * np.sqrt(max(ev[1], 1)), 4 * np.sqrt(max(ev[0], 1))
            col = img[p[:, 1].astype(int), p[:, 0].astype(int)].astype(float)
            sat = col.max(1) - col.min(1); col = col[sat >= np.percentile(sat, 40)].mean(0)
            major = float(np.clip(major, 0.6 * d, 1.45 * d))
            found.append([round(float(c[0]), 1), round(float(c[1]), 1), round(major, 1), round(float(np.clip(minor / major, 0.35, 1)), 2),
                          round(float(np.arctan2(vec[1, 1], vec[0, 1])), 2), int(col[2]), int(col[1]), int(col[0])])
json.dump(found, open('blender/field_flowers.json', 'w'), separators=(',', ':'))
grass = img[have & green & (Y > horizon + 40)]
print(len(found), 'flowers; grass percentiles rgb', [np.percentile(grass, q, axis=0)[::-1].astype(int).tolist() for q in (5, 25, 50, 75, 95)])
S = np.zeros((430, 1560, 3), np.uint8); S[:] = (80, 150, 60)
for x, y, d, ar, ang, R, Gc, B in found:
    cv2.ellipse(S, (int(x), int(y)), (int(d / 2), int(d * ar / 2)), float(np.degrees(ang)), 0, 360, (B, Gc, R), -1)
cv2.imwrite('out/field-shots/measure.png', np.vstack([img, S]))
