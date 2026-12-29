"""Hand-drawn textures for blender/room.py (no source pixels). usage: room_tex.py <outdir>"""
import json, math, random, sys, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FONT = str(pathlib.Path(__file__).resolve().parent.parent / "assets/fonts/PatrickHand.ttf")
random.seed(7)
font = lambda s: ImageFont.truetype(FONT, s)

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def pot():
    W, H = 2048, 512
    im = Image.new("RGB", (W, H), (240, 241, 240)); d = ImageDraw.Draw(im)
    cols = 28; cw = W / cols; rows = 11; y0 = H * 0.36; rh = (H - 30 - y0) / rows
    for r in range(rows):
        t = r / (rows - 1)
        side = cw * (0.16 + 0.42 * t ** 0.9)
        col = mix((44, 56, 214), (18, 22, 186), t)
        for i in range(cols):
            x = (i + 0.5 * (r % 2)) * cw; y = y0 + r * rh + rh / 2
            d.rectangle([x - side / 2, y - min(side, rh * 1.05) / 2, x + side / 2, y + min(side, rh * 1.05) / 2], fill=col)
    d.rectangle([0, H - 30, W, H], fill=(22, 26, 184))
    im.save(OUT / "pot.png")

def petal():
    W, H = 512, 1024
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = 1 - y / (H - 1)
        for x in range(W):
            s = (x / (W - 1)) * 2 - 1
            c = (250, 244, 230)
            throat = max(0, 1 - t / 0.66) ** 1.1 * max(0, 1 - abs(s) * 0.75)
            c = mix(c, (188, 208, 82), min(1, throat * 1.35))
            c = mix(c, (196, 184, 160), max(0, abs(s) - 0.45) * 0.5 * (1 - t * 0.7))
            rib = math.exp(-(s / 0.035) ** 2) * max(0, 1 - t * 0.85)
            c = mix(c, (172, 190, 110), rib * 0.85)
            flank = math.exp(-((abs(s) - 0.09) / 0.03) ** 2) * max(0, 1 - t * 1.3)
            c = mix(c, (255, 255, 246), flank * 0.8)
            vein = (0.5 + 0.5 * math.cos(s * 38 + 2 * math.sin(t * 3))) ** 6 * max(0, 1 - t * 0.9)
            c = mix(c, (214, 218, 188), vein * 0.45)
            px[x, y] = c
    im.save(OUT / "petal.png")

def leaf():
    W, H = 256, 1024
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = 1 - y / (H - 1)
        for x in range(W):
            s = (x / (W - 1)) * 2 - 1
            c = mix((54, 108, 42), (134, 186, 68), t * 0.85)
            c = mix(c, (176, 205, 120), math.exp(-(s / 0.04) ** 2) * 0.8)
            vein = (0.5 + 0.5 * math.cos(s * 30)) ** 5
            c = mix(c, (150, 190, 92), vein * 0.3)
            px[x, y] = c
    im.save(OUT / "leaf.png")

def bud():
    W, H = 512, 512
    im = Image.new("RGB", (W, H)); px = im.load()
    for y in range(H):
        t = 1 - y / (H - 1)
        for x in range(W):
            u = x / W
            c = mix((150, 180, 98), (244, 246, 222), min(1, t * 1.1))
            line = (0.5 + 0.5 * math.cos(u * 2 * math.pi * 18)) ** 4
            c = mix(c, (128, 160, 84), line * 0.35)
            seam = (0.5 + 0.5 * math.cos(u * 2 * math.pi * 3)) ** 30
            c = mix(c, (112, 146, 70), seam * 0.6)
            px[x, y] = c
    im.save(OUT / "bud.png")

def screen():
    W, H = 1024, 640
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([0, y, W, y], fill=mix((82, 70, 244), (168, 158, 255), (y / H) ** 1.4))
    def petal_(cx, cy, tx, ty, w, col):
        a = math.atan2(ty - cy, tx - cx); n = (-math.sin(a), math.cos(a)); L = math.hypot(tx - cx, ty - cy)
        side = lambda k: [(cx + (tx - cx) * t + n[0] * k * w * math.sin(math.pi * t ** 0.8) ** 0.9, cy + (ty - cy) * t + n[1] * k * w * math.sin(math.pi * t ** 0.8) ** 0.9) for t in [i / 24 for i in range(25)]]
        d.polygon(side(1) + side(-1)[::-1], fill=col)
        d.line([(cx, cy), (cx + (tx - cx) * 0.8, cy + (ty - cy) * 0.8)], fill=mix(col, (90, 88, 110), 0.3), width=5)
    d.line([(520, 560), (505, 330)], fill=(110, 110, 138), width=20)
    d.line([(525, 540), (668, 250)], fill=(130, 130, 162), width=12)
    for tx, ty, w in [(400, 500, 26), (650, 490, 26), (600, 410, 20)]:
        petal_(515, 545, tx, ty, w, (116, 114, 140))
    for tx, ty, col in [(300, 190, (188, 188, 200)), (425, 80, (232, 232, 238)), (570, 85, (210, 210, 222)), (680, 210, (172, 172, 188)), (335, 300, (158, 158, 176)), (630, 320, (142, 142, 164)), (490, 110, (246, 246, 248))]:
        petal_(495, 310, tx, ty, 52, col)
    petal_(668, 255, 770, 115, 36, (232, 232, 240))
    for x, y in [(440, 185), (505, 165), (540, 225), (452, 245), (505, 228)]:
        d.ellipse([x - 16, y - 10, x + 16, y + 10], fill=(92, 90, 112))
        d.line([(x, y), (497, 305)], fill=(150, 150, 172), width=4)
    im.save(OUT / "screen.png")

def mat():
    W, H = 1600, 700
    im = Image.new("RGB", (W, H), (100, 196, 162)); d = ImageDraw.Draw(im)
    for i in range(0, W, 40):
        d.line([i, 30, i, H - 30], fill=(180, 230, 208) if i % 200 == 0 else (140, 214, 188), width=4 if i % 200 == 0 else 2)
    for j in range(30, H - 20, 40):
        d.line([30, j, W - 30, j], fill=(142, 214, 188), width=2)
    d.rectangle([28, 28, W - 28, H - 28], outline=(170, 214, 184), width=5)
    for i in range(30, W - 30, 20):
        d.line([i, H - 28, i, H - 12], fill=(190, 226, 200), width=3)
    im.save(OUT / "mat.png")

def scribble(d, x, y, w, col, h=7):
    pts = []
    n = int(w / 7)
    for i in range(n):
        pts.append((x + i * w / n, y + random.uniform(-h, h) * 0.6))
    if len(pts) > 1:
        d.line(pts, fill=col, width=6)

def paper(name, kind):
    W, H = 1000, 640
    im = Image.new("RGB", (W, H), (244, 243, 240)); d = ImageDraw.Draw(im)
    ink = (62, 58, 68)
    if kind == "story":
        d.text((40, 24), "Storytelling Path  /  storyboard", font=font(48), fill=ink)
        d.text((720, 30), "30 sec / 2D", font=font(36), fill=ink)
        for j in range(2):
            for i in range(3):
                x, y = 40 + i * 315, 110 + j * 260
                d.rectangle([x, y, x + 280, y + 170], outline=ink, width=7)
                d.ellipse([x + 90, y + 40, x + 150, y + 100], outline=ink, width=7)
                d.polygon([(x + 20, y + 160), (x + 100, y + 90), (x + 170, y + 160)], outline=ink, width=7)
                scribble(d, x + 10, y + 195, 250, ink); scribble(d, x + 10, y + 225, 170, ink)
    elif kind == "ideas":
        for x, y in [(60, 60), (380, 45), (690, 50), (40, 280), (90, 470), (400, 480), (720, 465)]:
            d.rectangle([x, y, x + 240, y + 130], outline=ink, width=6)
            scribble(d, x + 25, y + 50, 190, ink); scribble(d, x + 45, y + 90, 140, ink)
        d.text((340, 225), "Ideas I Can't Stop", font=font(72), fill=(50, 46, 56))
        d.text((390, 305), "Thinking About", font=font(72), fill=(50, 46, 56))
        d.line([360, 400, 860, 392], fill=ink, width=5)
        d.line([330, 200, 290, 170], fill=ink, width=6)
    elif kind == "key":
        for i in range(5):
            d.line([60 + i * 210, 80, 60 + i * 210, 330], fill=(170, 170, 176), width=4)
        d.text((60, 30), "Motion offers", font=font(56), fill=ink); d.text((700, 40), "100%", font=font(50), fill=ink)
        d.text((60, 140), "00", font=font(120), fill=(70, 76, 150))
        d.text((250, 420), "2 keyframes", font=font(84), fill=ink); d.text((250, 510), "ease it in", font=font(60), fill=ink)
        d.line([200, 400, 800, 395], fill=ink, width=5)
    else:
        d.text((300, 30), "My Big Idea", font=font(70), fill=ink)
        for j in range(8):
            scribble(d, 70 + random.uniform(0, 30), 150 + j * 58, random.uniform(380, 820), (128, 126, 134))
        d.rectangle([620, 380, 920, 590], outline=ink, width=5)
        d.line([620, 590, 920, 380], fill=ink, width=3)
    im.save(OUT / f"{name}.png")

def poster():
    W, H = 512, 1300
    im = Image.new("RGB", (W, H), (236, 232, 226)); d = ImageDraw.Draw(im)
    d.ellipse([70, 270, 450, 650], outline=(205, 62, 48), width=80)
    d.text((120, 760), "32B", font=font(210), fill=(58, 50, 56))
    for j in range(5):
        scribble(d, 90, 990 + j * 50, 330, (150, 132, 130))
    im.save(OUT / "poster.png")

def photo(name, kind):
    W, H = 400, 440
    im = Image.new("RGB", (W, H), (246, 244, 236)); d = ImageDraw.Draw(im)
    if kind == 0:
        d.rectangle([34, 34, 366, 340], fill=(122, 176, 232))
        d.ellipse([20, 230, 260, 420], fill=(96, 160, 76)); d.ellipse([180, 260, 420, 420], fill=(140, 186, 66))
        d.rectangle([34, 340, 366, 440], fill=(246, 244, 236))
        d.ellipse([170, 80, 260, 160], fill=(56, 140, 110)); d.polygon([(250, 110), (310, 130), (250, 140)], fill=(232, 150, 60))
        d.ellipse([150, 140, 240, 280], fill=(70, 100, 120))
    else:
        d.rectangle([34, 34, 366, 340], fill=(46, 66, 46))
        for i in range(70):
            x, y = random.uniform(60, 340), random.uniform(60, 310)
            r = random.uniform(12, 40)
            d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=random.choice([(70, 108, 58), (40, 72, 44), (104, 140, 66), (30, 46, 34)]))
    im.save(OUT / f"{name}.png")

def book():
    W, H = 1200, 700
    im = Image.new("RGB", (W, H), (244, 232, 196)); d = ImageDraw.Draw(im)
    for x in range(560, 640):
        d.line([x, 0, x, H], fill=mix((244, 232, 196), (176, 156, 120), 1 - abs(x - 600) / 40))
    ink = (112, 92, 78)
    d.text((70, 60), "Lilium", font=font(84), fill=ink)
    for j in range(8):
        scribble(d, 70, 210 + j * 55, random.uniform(300, 440), (150, 132, 112))
    d.rectangle([680, 60, 1130, 620], fill=(238, 222, 180))
    d.line([(800, 610), (860, 430), (905, 300)], fill=(88, 120, 70), width=18)
    for a, c in ((-2.7, (236, 150, 110)), (-1.95, (250, 246, 236)), (-1.2, (236, 150, 110)), (-0.45, (250, 246, 236)), (0.35, (226, 126, 92))):
        tx, ty = 905 + math.cos(a) * 190, 300 + math.sin(a) * 190
        nx, ny = -math.sin(a) * 52, math.cos(a) * 52
        mx, my = 905 + math.cos(a) * 100, 300 + math.sin(a) * 100
        d.polygon([(905, 300), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)], fill=c, outline=ink, width=5)
    d.polygon([(740, 470), (862, 440), (826, 540)], fill=(84, 108, 76))
    d.ellipse([882, 278, 930, 322], fill=(120, 62, 50))
    im.save(OUT / "book.png")

def deskshade():
    cams = json.loads((pathlib.Path(__file__).resolve().parent / "room_cams.json").read_text())
    cam = cams["cams"]["172"]; (cx, cy, cz), (ppx, ppy) = cam["pos"], cam["pp"]
    f, desk = cams["f"], cams["desk"]
    def world(u, v):
        y = cy + (cz - desk) * f / (v - ppy)
        return cx + (u - ppx) * (y - cy) / f, y
    W, H = 1600, 1200
    px = lambda p: ((p[0] + 1.2) / 2.4 * W, (2.8 - p[1]) / 1.8 * H)
    im = Image.new("RGB", (W, H), (176, 171, 173)); d = ImageDraw.Draw(im)
    for poly in ([(372, 652), (548, 642), (512, 668), (640, 662), (712, 700), (392, 700)],
                 [(830, 652), (975, 626), (1112, 640), (1215, 700), (905, 700)],
                 [(455, 492), (612, 472), (590, 500), (480, 516)],
                 [(278, 546), (372, 538), (340, 590), (246, 596)],
                 [(940, 528), (990, 524), (1180, 640), (1105, 646)],
                 [(742, 500), (772, 500), (628, 640), (596, 640)],
                 [(806, 510), (822, 510), (712, 620), (694, 620)],
                 [(180, 640), (300, 622), (270, 655), (130, 668)],
                 [(520, 560), (548, 556), (448, 640), (420, 640)]):
        d.polygon([px(world(u, v)) for u, v in poly], fill=(255, 254, 250))
    im.filter(ImageFilter.GaussianBlur(2)).save(OUT / "deskshade.png")

def sky():
    W, H = 1024, 1024
    base = Image.new("RGB", (W, H)); px = base.load()
    for y in range(H):
        for x in range(W):
            c = mix((104, 176, 250), (204, 236, 255), min(1, y / H * 1.5))
            glow = max(0, 1 - math.hypot((x - 900) / 520, (y - 40) / 420))
            px[x, y] = mix(c, (255, 255, 252), min(1, glow * 1.3))
    cl = Image.new("L", (W, H), 0); c = ImageDraw.Draw(cl)
    for cx, cy, s in [(300, 300, 150), (600, 230, 170), (500, 400, 130), (850, 330, 160), (200, 140, 80), (390, 110, 60), (700, 450, 110), (240, 470, 100)]:
        for i in range(30):
            x = cx + random.gauss(0, s * 0.5); y = cy + random.gauss(0, s * 0.17); r = random.uniform(s * 0.16, s * 0.4)
            c.ellipse([x - r, y - r * 0.75, x + r, y + r * 0.75], fill=random.randint(200, 255))
    cl = cl.filter(ImageFilter.GaussianBlur(7))
    base.paste((255, 255, 255), (0, 0), cl)
    base.save(OUT / "sky.png")

pot(); petal(); leaf(); bud(); screen(); mat(); paper("story", "story"); paper("ideas", "ideas"); paper("key", "key"); paper("notes", "notes"); poster(); photo("photo_a", 0); photo("photo_b", 1); sky(); book(); deskshade()
