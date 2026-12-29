"""Solve the three room cameras (frames 172, 178, 186) from points measured on the source frames."""
import json, os, numpy as np
from scipy.optimize import least_squares

FRAMES = (172, 178, 186)
P = {
    "clock":      ("wall", [(1118, 180), (1132, 166), (1215, 115)]),
    "photo_a":    ("wall", [(368, 142), (305, 115), (181, 50)]),
    "photo_b":    ("wall", [(427, 150), (371, 122), (268, 60)]),
    "note_pink":  ("wall", [(285, 234), (213, 222), (58, 196)]),
    "board_br":   ("wall", [(467, 277), (418, 273), (342, 262)]),
    "lamp_shade": ("lamp", [(388, 232), (330, 210), (180, 163)]),
    "sill_pot":   ("sill", [(541, 385), (502, 388), (436, 398)]),
    "frame_l":    ("sill", [(506, 200), (466, 185), (378, 150)]),
    "pot_rim":    ("pot",  [(651, 470), (647, 478), (642, 515)]),
    "pot_base":   ("pot",  [(651, 565), (647, 592), (643, 668)]),
    "phone_r":    ("hp",   [(1058, 405), (1082, 400), (1205, 378)]),
}
names = list(P)

def unpack(v):
    f, Yw, H = v[:3]
    cams = [(np.array([0, 0, 0.0]), np.array(v[3:5]))]
    cams.append((np.array(v[5:8]), np.array(v[8:10])))
    cams.append((np.array(v[10:13]), np.array(v[13:15])))
    d = {"lamp": v[15], "sill": v[16], "pot": v[17], "hp": v[18]}
    pts = v[19:].reshape(-1, 2)
    return f, Yw, H, cams, d, pts

def world(v):
    f, Yw, H, cams, d, pts = unpack(v)
    out = {}
    for (x, z), n in zip(pts, names):
        kind = P[n][0]
        y = Yw if kind == "wall" else d[kind]
        out[n] = np.array([x, y, z])
    return out

def project(f, cam, X):
    C, c = cam
    r = X - C
    return np.array([c[0] + f * r[0] / r[1], c[1] - f * r[2] / r[1]])

def res(v):
    f, Yw, H, cams, d, pts = unpack(v)
    W = world(v)
    out = []
    for n in names:
        for cam, obs in zip(cams, P[n][1]):
            out.extend((project(f, cam, W[n]) - obs) / 4.0)
    pot_h = W["pot_rim"][2] - W["pot_base"][2]
    out.append((f - 1400) / 60)
    out.append((pot_h - 0.135) / 0.008)
    out.append((W["pot_base"][2] + H) / 0.004)
    out.append((Yw - 3.3) / 0.15)
    out.append((cams[0][1][0] - 640) / 15)
    for cam in cams[1:]:
        out.append((cam[1][0] - 640) / 30)
        out.append((cam[1][1] - cams[0][1][1]) / 60)
    for k, prior, s in (("lamp", Yw - 0.45, 0.2), ("sill", Yw - 0.06, 0.08), ("hp", 2.45, 0.2), ("pot", 1.9, 0.15)):
        out.append((d[k] - prior) / s)
    return np.array(out)

v0 = [1400, 3.3, 0.6, 640, 80, 0, .2, 0, 640, 80, 0, .7, 0, 640, 80, 2.85, 3.24, 1.9, 2.45]
for n in names:
    kind = P[n][0]
    y = {"wall": 3.3, "sill": 3.24, "lamp": 2.85, "pot": 1.9, "hp": 2.45}[kind]
    u, w = P[n][1][0]
    v0 += [(u - 640) * y / 1400, -(w - 80) * y / 1400]
sol = least_squares(res, np.array(v0, float), loss="soft_l1", f_scale=2)
f, Yw, H, cams, d, pts = unpack(sol.x)
W = world(sol.x)
print("f %.0f wall %.3f desk %.3f" % (f, Yw, H), d)
for i, cam in enumerate(cams):
    print(FRAMES[i], np.round(cam[0], 3), np.round(cam[1], 1))
for n in names:
    print(n, np.round(W[n], 3), [np.round(project(f, c, W[n]) - o).astype(int).tolist() for c, o in zip(cams, P[n][1])])
json.dump({"f": f, "wall": Yw, "desk": -H, "cams": {str(k): {"pos": c[0].tolist(), "pp": c[1].tolist()} for k, c in zip(FRAMES, cams)}},
          open(os.path.join(os.path.dirname(__file__), "room_cams.json"), "w"), indent=1)
