"""python field_sky_compose.py clouds.png assets/field/sky.webp
Blue gradient, the Blender clouds graded to the reel's tones, then the sun's glare and rays."""
import sys
import numpy as np
from PIL import Image

W, H, K = 2430, 960, 1.5
Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / K
xs = [0, 250, 800, 1100, 1400, 1620]
ys = [0, 130, 260, 380, 480, 640]
grid = np.array([
    [(146, 160, 224), (148, 166, 230), (132, 160, 228), (90, 134, 214), (62, 112, 205), (48, 110, 200)],
    [(156, 180, 236), (164, 186, 238), (150, 178, 232), (108, 154, 222), (76, 134, 217), (60, 128, 212)],
    [(154, 188, 236), (170, 196, 240), (168, 196, 236), (130, 176, 230), (96, 157, 226), (82, 152, 224)],
    [(164, 202, 238), (172, 205, 240), (166, 202, 238), (148, 194, 236), (126, 185, 233), (120, 181, 233)],
    [(186, 214, 240), (184, 212, 241), (174, 208, 240), (160, 202, 238), (145, 195, 235), (142, 194, 234)],
    [(186, 214, 240), (184, 212, 241), (174, 208, 240), (160, 202, 238), (150, 198, 236), (148, 196, 235)],
], np.float32)
sky = np.empty((H, W, 3), np.float32)
for c in range(3):
    cols = np.stack([np.interp(X[0], xs, grid[j, :, c]) for j in range(len(ys))])
    for i in range(W): sky[:, i, c] = np.interp(Y[:, 0], ys, cols[:, i])

cl = np.asarray(Image.open(sys.argv[1]).convert('RGBA'), np.float32)
a = cl[..., 3] / 255
lum = cl[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
q = np.percentile(lum[a > 0.95], [1, 25, 55, 85, 99.5])
tone = [(150, 172, 198), (188, 202, 220), (217, 225, 236), (240, 241, 244), (253, 252, 251)]
col = np.stack([np.interp(lum, q, [t[c] for t in tone]) for c in range(3)], -1).astype(np.float32)
haze = np.clip((Y - 250) / 130, 0, 1) * np.where((Y < 400) & (X < 1300), 0.42, 0.0)
col = col * (1 - haze[..., None]) + sky * haze[..., None]
al = np.clip(a * 1.08, 0, 1)[..., None]
img = sky * (1 - al) + col * al

sx, sy = 512.0, 132.0
dx, dy = X - sx, Y - sy
r = np.hypot(dx, dy)
th = np.arctan2(dy, dx)
rng = np.random.default_rng(7)

def screen(amount, tint):
    global img
    m = np.clip(amount, 0, 1)[..., None]
    img = img + (np.array(tint, np.float32) - img) * m

screen(np.interp(r, [0, 30, 47, 74, 112, 170, 240, 310, 420, 600], [1, 1, 0.95, 0.8, 0.62, 0.47, 0.35, 0.2, 0.06, 0]), (250, 247, 253))
rays = np.zeros_like(r)
for n, width, reach, power in ((26, 0.04, 400, 0.36), (60, 0.012, 320, 0.2), (11, 0.085, 560, 0.62)):
    for k in range(n):
        ang = -np.pi + (k + rng.uniform(-0.35, 0.35)) * 2 * np.pi / n
        d = np.angle(np.exp(1j * (th - ang)))
        length = reach * rng.uniform(0.55, 1.15)
        rays += power * rng.uniform(0.4, 1.0) * np.exp(-(d / width) ** 2) * np.clip(1 - r / length, 0, 1) ** 1.1
rays *= np.clip((r - 30) / 50, 0, 1)
screen(rays * 1.2, (255, 253, 255))
screen(0.3 * np.exp(-(dy / 2.6) ** 2) * np.exp(-(dx / 420) ** 2), (255, 255, 255))
screen(np.exp(-(r / 44) ** 2), (255, 255, 252))
Image.fromarray(np.clip(img + rng.uniform(-0.6, 0.6, img.shape), 0, 255).astype(np.uint8)).save(sys.argv[2], quality=93, method=6)
