"""One-off: the source has no colour tag and was first sampled as BT.601. Players show untagged HD as BT.709.
Both matrices keep greys and are linear, so converting every colour and still converts the finished frame."""
import base64, glob, json, re, sys
import numpy as np
from PIL import Image

def matrix(kr, kb):
    kg = 1 - kr - kb
    return np.array([[kr, kg, kb], [-kr / (2 * (1 - kb)), -kg / (2 * (1 - kb)), .5], [.5, -kg / (2 * (1 - kr)), -kb / (2 * (1 - kr))]])
M = np.linalg.inv(matrix(.2126, .0722)) @ matrix(.299, .114)
conv = lambda a: np.clip(np.asarray(a, float) @ M.T, 0, 255)
ints = lambda a: [int(v) for v in np.rint(conv(a))]

def hexa(m):
    h = m[1]
    if len(h) != 6: return m[0]
    return '#%02x%02x%02x' % tuple(ints([int(h[i:i + 2], 16) for i in (0, 2, 4)]))
num = r'\s*([\d.]+)\s*'
def func(m):
    c = conv([float(m[2]), float(m[3]), float(m[4])])
    v = [f'{x:.1f}' for x in c] if '.' in m[2] + m[3] + m[4] else [str(int(round(x))) for x in c]
    return f'{m[1]}({",".join(v)}'
def text(p, extra=()):
    s = open(p).read()
    s = re.sub(r'#([0-9a-fA-F]{6})\b', hexa, s)
    s = re.sub(rf'(rgba?)\({num},{num},{num}', func, s)
    for a, b in extra:
        assert a in s, a
        s = s.replace(a, b)
    open(p, 'w').write(s)

text('tools/style.css')
trip = lambda t: ','.join(map(str, ints(t)))
blue = conv([.05 * 200, .505 * 200, 200]) / 200
arrow = {52: [153, 209], 64: [200, 231], 65: [214, 238], 66: [221, 242], 67: [228, 244], 68: [233, 248], 69: [239, 252]}
old = '{ ' + ', '.join(f'{k}: [{v[0]}, {v[1]}]' for k, v in arrow.items()) + ' }'
new = '{ ' + ', '.join(f'{k}: [{", ".join(map(str, ints(v + [255])))}]' for k, v in arrow.items()) + ' }'
text('js/film.js', [
    (old + ', ([r, g]) => ({ stroke: `rgb(${r},${g},255)` })', new + ', (c) => ({ stroke: `rgb(${c})` })'),
    ('"10,112,245"', f'"{trip([10, 112, 245])}"'), ('"13,108,245"', f'"{trip([13, 108, 245])}"'),
    ('b * 0.05)},${Math.round(b * 0.505)},${b})', f'b * {blue[0]:.3f})}},${{Math.round(b * {blue[1]:.3f})}},${{Math.round(b * {blue[2]:.3f})}})'),
])
text('js/mosaic.js', [('col.set([70, 150, 248]', 'col.set([%s]' % ', '.join(map(str, ints([70, 150, 248]))))])
s = open('js/motion-data.js').read()
i = s.index('"cursorC"'); j = s.index('}', i)
s = s[:i] + re.sub(r'"(\d+),(\d+),(\d+)"', lambda m: f'"{trip([int(m[k]) for k in (1, 2, 3)])}"', s[i:j]) + s[j:]
s = s.replace('"16":350.55', '"16":342.8').replace('"209":[384.63,142.73],"211"', '"209":[384.63,142.73],"210":[384.63,246.73],"211"')
open('js/motion-data.js', 'w').write(s)

s = open('js/dots-data.js').read(); k = s.index('=') + 1
d = json.loads(s[k:].rstrip().rstrip(';'))
def walk(o):
    if isinstance(o, dict): return {a: (base64.b64encode(np.rint(conv(np.frombuffer(base64.b64decode(v), np.uint8).reshape(-1, 3))).astype(np.uint8).tobytes()).decode() if a == 'c' and isinstance(v, str) else walk(v)) for a, v in o.items()}
    if isinstance(o, list):
        if len(o) == 3 and all(isinstance(v, (int, float)) for v in o): return ints(o)
        return [walk(v) for v in o]
    return o
open('js/dots-data.js', 'w').write(s[:k] + json.dumps(walk(d), separators=(',', ':')) + ';\n')

for p in glob.glob('assets/img/*.webp') + glob.glob('assets/mosaic/*.webp'):
    a = np.array(Image.open(p)); a[..., :3] = np.rint(conv(a[..., :3])); Image.fromarray(a).save(p, quality=94, method=6, exact=True)
