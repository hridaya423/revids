"""tools/.venv/bin/python blender/leaves_pack.py RENDERDIR : turns the PNGs of leaves.py into assets/typing."""
import sys
from PIL import Image

src = sys.argv[1]
for n in ["back", "tl", "bl", "b", "br", "tr", "t", "p"]:
    Image.open(f"{src}/{n}.png").convert("RGBA").save(f"assets/typing/leaf-{n}.webp", quality=90, method=4, alpha_quality=92)
