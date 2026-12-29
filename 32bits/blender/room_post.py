"""Bloom, sun rays, rose haze and colour grade for the room renders, then write assets/room.
usage: room_post.py"""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RAW = pathlib.Path("/tmp/room/raw")
ASSETS = ROOT / "assets/room"
K = 1.5
BOXES = {"a": (-100, -20, 1700, 940), "c": (0, 0, 1500, 880), "b0": (-60, -20, 1620, 920), "b": (-60, -20, 1620, 920), "flower": (500, 150, 530, 610), "bare": (500, 150, 530, 610), "bloom": (500, 150, 530, 610), "closed": (0, 0, 1500, 880)}
STATE = {"a": "a", "c": "c", "b0": "b", "b": "b", "flower": "b", "bare": "b", "bloom": "b", "closed": "c"}
SUN = {"a": (905, -40), "c": (915, -60), "b": (915, -90)}
RAYS = {"a": 0.6, "c": 0.62, "b": 0.6}
BANDS = {"a": [(1.95, 0.035, 0.34), (2.11, 0.05, 0.46), (2.28, 0.025, 0.36), (2.45, 0.04, 0.24)],
         "c": [(1.93, 0.035, 0.34), (2.10, 0.05, 0.46), (2.29, 0.025, 0.36), (2.46, 0.04, 0.24)],
         "b": [(1.98, 0.04, 0.30), (2.16, 0.06, 0.40), (2.36, 0.03, 0.28)]}
HAZE = {
    "a": [(1330, 80, 400, 380, (232, 172, 166), 0.30), (-40, 760, 470, 320, (226, 138, 134), 0.36), (900, 80, 280, 280, (255, 254, 250), 0.66), (690, 260, 280, 220, (232, 250, 244), 0.34), (482, 180, 90, 260, (255, 214, 196), 0.42)],
    "c": [(1330, 80, 400, 380, (232, 172, 166), 0.30), (-40, 760, 470, 330, (226, 138, 134), 0.36), (890, 80, 290, 300, (255, 254, 250), 0.66), (680, 260, 280, 220, (232, 250, 244), 0.34), (448, 180, 90, 260, (255, 214, 196), 0.42)],
    "b": [(1350, 60, 470, 440, (240, 194, 188), 0.46), (-60, 760, 600, 420, (214, 140, 140), 0.50), (930, 60, 440, 460, (255, 248, 238), 0.60), (640, 300, 520, 340, (250, 244, 240), 0.14), (60, 120, 400, 360, (246, 206, 190), 0.16), (640, 720, 760, 300, (188, 236, 214), 0.2)],
}
GRADE = {"a": {"lift": 0.015, "gamma": (1.0, 1.0, 0.99), "sat": 1.0}, "c": {"lift": 0.015, "gamma": (1.0, 1.0, 0.99), "sat": 1.0},
         "b": {"lift": 0.04, "gamma": (0.97, 0.98, 0.97), "sat": 1.08}}

CREAM = {"flower": (0.86, 0.87, 0.82), "bloom": (0.86, 0.87, 0.82), "closed": (0.82, 0.82, 0.82)}


def screen(a, col, k):
    return 1 - (1 - a) * (1 - np.asarray(col, np.float32) / 255 * k[..., None])


def grids(shape, box):
    """Source-frame coordinates of every render pixel."""
    h, w = shape
    x0, y0, bw, _ = box
    s = bw / w
    xs = x0 + (np.arange(w) + 0.5) * s - 110
    ys = y0 + (np.arange(h) + 0.5) * s - 80
    return np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))


def blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    small = im.resize((max(1, im.width // 4), max(1, im.height // 4)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
    return np.asarray(small.resize(im.size, Image.BILINEAR), np.float32) / 255


def light(rgb, name, cut=False):
    st, box = STATE[name], BOXES[name]
    X, Y = grids(rgb.shape[:2], box)
    px = rgb.shape[1] / box[2]
    if not cut:
        hot = np.clip((rgb - 0.78) / 0.22, 0, 1)
        rgb = 1 - (1 - rgb) * (1 - blur(hot, 10 * px) * 0.3) * (1 - blur(hot, 50 * px) * 0.2)
    sx, sy = SUN[st]
    ang = np.arctan2(Y - sy, X - sx)
    dist = np.hypot(X - sx, Y - sy)
    rng = np.random.default_rng(3)
    beam = np.zeros_like(ang)
    for centre in np.linspace(0.1, math.pi - 0.15, 26):
        c = centre + rng.uniform(-0.05, 0.05)
        width, gain = rng.uniform(0.008, 0.032), rng.uniform(0.25, 1.0)
        gain *= 1.0 if c < 1.35 else 0.6
        beam += gain * np.exp(-(((ang - c) / width) ** 2))
    fall = np.clip((dist - 60) / 160, 0, 1) * np.exp(-((dist / 620) ** 2))
    k = np.clip(beam * fall, 0, 1) * RAYS[st] * (0.55 if cut else 1)
    rgb = screen(rgb, (255, 242, 234), k)
    inside = np.clip((X - 500) / 60, 0, 1) * np.clip((1010 - X) / 90, 0, 1) * np.clip((420 - Y) / 30, 0, 1) if st != "b" else np.clip((X - 320) / 80, 0, 1) * np.clip((1010 - X) / 90, 0, 1) * np.clip((450 - Y) / 40, 0, 1)
    band = sum(g * np.exp(-(((ang - a) / w) ** 2)) for a, w, g in BANDS[st])
    rgb = screen(rgb, (250, 255, 240), np.clip(band * inside * np.clip((dist - 80) / 120, 0, 1), 0, 1) * (0.5 if cut else 1))
    for cx, cy, rx, ry, col, strength in HAZE[st]:
        d = np.hypot((X - cx) / rx, (Y - cy) / ry)
        m = np.clip(1 - d, 0, 1) ** 1.3 * strength * (0.5 if cut else 1)
        rgb = rgb * (1 - m[..., None]) + np.asarray(col, np.float32) / 255 * m[..., None]
    return rgb


def curve(rgb, g):
    lum = rgb @ np.array([0.3, 0.55, 0.15], np.float32)
    rgb = np.clip(lum[..., None] + (rgb - lum[..., None]) * g["sat"], 0, 1)
    return np.clip(g["lift"] + (1 - g["lift"]) * rgb ** np.array(g["gamma"], np.float32), 0, 1)


def load(name):
    im = np.asarray(Image.open(RAW / f"{name}.png").convert("RGBA"), np.float32) / 255
    return im[..., :3], im[..., 3]


def finished(name, cut=False):
    rgb, alpha = load(name)
    rgb = curve(light(rgb, name, cut), GRADE[STATE[name]])
    rgb = rgb ** np.array(CREAM.get(name, (1, 1, 1)), np.float32)
    rgb = np.clip(rgb + (np.random.default_rng(5).random(rgb.shape[:2], np.float32)[..., None] - 0.5) / 255, 0, 1)
    return np.dstack([rgb, alpha])


def image(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def save(a, name, alpha=False):
    image(a if alpha else a[..., :3]).save(ASSETS / f"{name}.webp", quality=93, method=6, alpha_quality=100)


def over(dst, src):
    a = src[..., 3:]
    return np.dstack([src[..., :3] * a + dst[..., :3] * (1 - a), np.maximum(dst[..., 3], src[..., 3])])


def scene_grid(key, frame):
    text = (ROOT / "js/scenes/08-room.js").read_text().split("\n")
    line = next(l for l in text if l.lstrip().startswith("const D = "))
    return np.array(json.loads(line[line.index("{") : line.rindex("}") + 1])[key][str(frame)], np.float32).reshape(10, 17, 2)


def through(cut, origin, size, pos, grid):
    """Resample a plate-space RGBA cut into a frame-space still placed at source-frame pos."""
    w, h = size
    fx = ((pos[0] + (np.arange(w * 2) + 0.5) / 2) * 1.5) / 120
    fy = ((pos[1] + (np.arange(h * 2) + 0.5) / 2) * 1.5) / 120
    X, Y = np.meshgrid(np.clip(fx, 0, 15.999), np.clip(fy, 0, 8.999))
    i, j = X.astype(int), Y.astype(int)
    s, t = (X - i)[..., None], (Y - j)[..., None]
    plate = (grid[j, i] * (1 - s) + grid[j, i + 1] * s) * (1 - t) + (grid[j + 1, i] * (1 - s) + grid[j + 1, i + 1] * s) * t
    k = cut.shape[1] / size_of[origin][0]
    u = (plate[..., 0] - origin[0]) * k - 0.5
    v = (plate[..., 1] - origin[1]) * k - 0.5
    pre = np.dstack([cut[..., :3] * cut[..., 3:], cut[..., 3]])
    pre = np.pad(pre, ((1, 1), (1, 1), (0, 0)))
    u = np.clip(u + 1, 0, pre.shape[1] - 1.001); v = np.clip(v + 1, 0, pre.shape[0] - 1.001)
    i, j = u.astype(int), v.astype(int)
    s, t = (u - i)[..., None], (v - j)[..., None]
    out = (pre[j, i] * (1 - s) + pre[j, i + 1] * s) * (1 - t) + (pre[j + 1, i] * (1 - s) + pre[j + 1, i + 1] * s) * t
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
    return image(out).resize((round(w * 1.5), round(h * 1.5)), Image.LANCZOS)


size_of = {(500, 150): (530, 610), (0, 0): (1500, 880)}

if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for name in ("a", "c", "b0"):
        save(finished(name), name)
    flower = finished("flower", cut=True)
    image(flower).save(ASSETS / "flower.webp", quality=95, method=6, alpha_quality=100)
    b0 = finished("b")
    k = b0.shape[1] / BOXES["b"][2]
    x, y = round((500 - BOXES["b"][0]) * k), round((150 - BOXES["b"][1]) * k)
    b = b0.copy()
    h, w = flower.shape[:2]
    b[y : y + h, x : x + w] = over(b[y : y + h, x : x + w], flower)
    save(b, "b")
    image(finished("bare", cut=True)).save(ASSETS / "flower0.webp", quality=95, method=6, alpha_quality=100)
    through(finished("bloom", cut=True), (500, 150), (364, 307), (427, 107), scene_grid("gridB", 183)).save(ASSETS / "lily.webp", quality=95, method=6, alpha_quality=100)
    through(finished("closed", cut=True), (0, 0), (180, 212), (516, 162), scene_grid("gridC", 180)).save(ASSETS / "bud.webp", quality=95, method=6, alpha_quality=100)
    print("assets written")
