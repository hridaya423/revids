"""python field_webp.py renderdir assets/field
Turns the meadow renders into the scene's WebP files; the foreground gets the reel's veil of sunlight."""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
def load(name):
    return np.asarray(Image.open(f"{src}/{name}.png").convert("RGBA"), np.float32)

def veil(a, colour, amount):
    a[..., :3] += (np.array(colour, np.float32) - a[..., :3]) * amount

def save(a, name):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if name != "flower": im = im.convert("RGBa").filter(ImageFilter.GaussianBlur(0.7)).convert("RGBA")
    im.save(f"{dst}/{name}.webp", quality=92, method=6)

for name in ("grassA", "grass", "grassC"):
    a = load(name)
    veil(a, (192, 196, 228), 0.11)
    save(a, name)
a = load("flower")
veil(a, (204, 204, 236), 0.14)
save(a, "flower")
