"""Usage: python -I field_maps.py ne_10m_admin_1_states_provinces.geojson js/scenes/02-field.js
Natural Earth 1:10m admin-1 (public domain), simplified to the MAPS table of the field scene."""
import json, sys, re
import numpy as np

def simplify(p, eps):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; d = b - a; L = np.hypot(*d)
    q = p[1:-1] - a
    dist = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / L if L > 1e-9 else np.hypot(q[:, 0], q[:, 1])
    i = int(np.argmax(dist))
    if dist[i] <= eps: return np.array([a, b])
    return np.vstack([simplify(p[:i + 2], eps)[:-1], simplify(p[i + 1:], eps)])

def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [np.array(p[0], float) for p in polys]

def area(r): return abs(np.dot(r[:, 0], np.roll(r[:, 1], 1)) - np.dot(r[:, 1], np.roll(r[:, 0], 1))) / 2

def path(rs, eps, min_area):
    out = []
    for r in rs:
        if area(r) < min_area: continue
        h = len(r) // 2
        s = np.vstack([simplify(r[:h + 1], eps)[:-1], simplify(r[h:], eps)[:-1]])
        out.append("M" + " ".join(f"{x:.2f},{-y:.2f}" for x, y in s) + "Z")
    return "".join(out)

sys.setrecursionlimit(10000)
feats = json.load(open(sys.argv[1]))["features"]
br = [f for f in feats if f["properties"]["adm0_a3"] == "BRA"]
code = lambda f: f["properties"]["iso_3166_2"][3:]
states = {code(f): rings(f["geometry"]) for f in br}
near = ["SP", "RJ", "MG", "PR", "MS", "GO", "ES", "SC"]
table = {
    "coarse": {k: path(v, 0.22, 0.15) for k, v in states.items()},
    "fine": {k: path(states[k], 0.012, 0.002) for k in near},
}
js = open(sys.argv[2]).read()
block = "  // Natural Earth 1:10m admin-1 (public domain), written by blender/field_maps.py.\n  const GEO = " + json.dumps(table, separators=(",", ":")) + ";\n"
if "const GEO = " in js:
    js = re.sub(r"  // Natural Earth[^\n]*\n  const GEO = [^\n]*\n", lambda m: block, js)
else:
    js = js.replace("  const W0 = 640, H0 = 360;\n", "  const W0 = 640, H0 = 360;\n" + block)
open(sys.argv[2], "w").write(js)
for k, v in table.items(): print(k, len(json.dumps(v)))
