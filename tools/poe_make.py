"""GTA6-themed (neon sunset) error-fix video: long-form, Short, thumbnail. Usage: gta_make.py <key> <JA|EN>"""
import sys, os, json, subprocess, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from poe_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/poe_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
FD = "/usr/share/fonts/opentype/noto/"
def black(s): return ImageFont.truetype(FD + "NotoSerifCJK-Black.ttc", s, index=0)
def bold(s): return ImageFont.truetype(FD + "NotoSerifCJK-Bold.ttc", s, index=0)
def med(s): return ImageFont.truetype(FD + "NotoSansCJK-Medium.ttc", s, index=0)
PINK = (255, 118, 32); CYAN = (216, 172, 84); ORANGE = (232, 190, 96); WHITE = (255, 248, 235); NIGHT = (12, 10, 9)
SR = 24000

# ---------- background: neon sunset with sun, sea grid and palms ----------
def palm(d, x, y, h, flip=1, col=(18, 6, 30)):
    pts = []
    for i in range(21):
        t = i / 20; pts.append((x + flip * 40 * math.sin(t * 1.6) * t, y - h * t))
    for i in range(len(pts) - 1):
        w = int(22 - 12 * i / 20); d.line([pts[i], pts[i + 1]], fill=col, width=w)
    tx, ty = pts[-1]
    for ang in (-160, -130, -100, -70, -40, -15, 15, 200, 230):
        a = math.radians(ang); L = h * 0.42
        p = [(tx, ty)]
        for k in range(1, 13):
            s = k / 12; droop = s * s * L * 0.55
            p.append((tx + math.cos(a) * L * s, ty + math.sin(a) * L * s * 0.6 + droop))
        for k in range(len(p) - 1):
            d.line([p[k], p[k + 1]], fill=col, width=max(3, int(16 * (1 - k / 12))))

def sunset(W, H, horizon, sun_r, sun_x, palms=True, dim=0.0):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    top, mid, low = (24, 8, 48), (120, 30, 110), (255, 120, 80)
    for y in range(horizon):
        t = y / horizon
        c = [int(top[i] + (mid[i] - top[i]) * min(1, t * 1.4)) if t < 0.7 else int(mid[i] + (low[i] - mid[i]) * ((t - 0.7) / 0.3)) for i in range(3)]
        d.line([(0, y), (W, y)], fill=tuple(c))
    for y in range(horizon, H):
        t = (y - horizon) / (H - horizon); d.line([(0, y), (W, y)], fill=(int(40 - 25 * t), int(12 - 6 * t), int(60 - 30 * t)))
    # sun with stripes
    sun = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sun)
    sd.ellipse((sun_x - sun_r, horizon - sun_r * 1.15, sun_x + sun_r, horizon + sun_r * 0.85), fill=255)
    for k in range(6):
        yy = int(horizon - sun_r * 0.05 - k * sun_r * 0.13); sd.rectangle((0, yy, W, yy + 4 + k * 2), fill=0)
    sd.rectangle((0, horizon, W, H), fill=0)
    grad = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = max(0, min(1, (y - (horizon - sun_r * 1.15)) / (sun_r * 1.15)))
        gd.line([(0, y), (W, y)], fill=(255, int(220 - 120 * t), int(90 - 10 * t)))
    glow = sun.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(Image.new("RGB", (W, H), (255, 110, 150)), im, glow.point(lambda v: v * 0.5))
    im = Image.composite(grad, im, sun); d = ImageDraw.Draw(im)
    # perspective grid
    for i in range(-30, 31):
        d.line([(W / 2 + i * 18, horizon), (W / 2 + i * W * 0.12, H)], fill=(255, 79, 163), width=2)
    y = horizon; step = 6
    while y < H:
        d.line([(0, y), (W, y)], fill=(255, 79, 163), width=2); step *= 1.28; y += step
    d.line([(0, horizon), (W, horizon)], fill=(255, 200, 220), width=3)
    if palms:
        palm(d, int(W * 0.06), horizon + 40, int(H * 0.62), 1); palm(d, int(W * 0.14), horizon + 60, int(H * 0.45), -1)
        palm(d, int(W * 0.95), horizon + 50, int(H * 0.58), -1)
    if dim: im = Image.blend(im, Image.new("RGB", (W, H), NIGHT), dim)
    return im


def tactical(W, H, dim=0.0, **k):
    import random; random.seed(7)
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(14 + 8 * (1 - t)), int(20 + 10 * (1 - t)), int(14 + 6 * (1 - t))))
    # topographic contours
    cx, cy = W * 0.72, H * 0.45
    for r in range(60, int(W * 0.9), 46):
        pts = [(cx + r * math.cos(a / 60 * 2 * math.pi) * (1 + 0.12 * math.sin(a / 7)), cy + r * 0.62 * math.sin(a / 60 * 2 * math.pi) * (1 + 0.1 * math.cos(a / 5))) for a in range(61)]
        d.line(pts, fill=(36, 52, 34), width=2)
    for x in range(0, W, 120): d.line([(x, 0), (x, H)], fill=(28, 40, 28), width=1)
    for y in range(0, H, 120): d.line([(0, y), (W, y)], fill=(28, 40, 28), width=1)
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1) if y % 8 == 0 else None
    m = 36; L = 90; c = (157, 255, 90)
    for (x0, y0, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line([(x0, y0), (x0 + sx * L, y0)], fill=c, width=5); d.line([(x0, y0), (x0, y0 + sy * L)], fill=c, width=5)
    # crosshair
    x, y, r = int(W * 0.72), int(H * 0.45), int(min(W, H) * 0.16)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(60, 90, 50), width=3)
    d.line([(x - r - 40, y), (x - 20, y)], fill=(60, 90, 50), width=3); d.line([(x + 20, y), (x + r + 40, y)], fill=(60, 90, 50), width=3)
    d.line([(x, y - r - 40), (x, y - 20)], fill=(60, 90, 50), width=3); d.line([(x, y + 20), (x, y + r + 40)], fill=(60, 90, 50), width=3)
    if dim: im = Image.blend(im, Image.new("RGB", (W, H), NIGHT), dim)
    return im

def neon_text(im, xy, text, font, color, anchor="ls", glow=14):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text(xy, text, font=font, fill=color + (255,), anchor=anchor)
    g = lay.filter(ImageFilter.GaussianBlur(glow)); im.paste(g, (0, 0), g); im.paste(g, (0, 0), g)
    ImageDraw.Draw(im).text(xy, text, font=font, fill=WHITE if color != WHITE else color, anchor=anchor)
    lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay2).text(xy, text, font=font, fill=color + (120,), anchor=anchor)
    im.paste(lay2, (0, 0), lay2)

def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 18 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)

def panel(im, box, r=26, border=PINK):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle(box, r, fill=(17, 14, 12, 232))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle(box, r, outline=border + (255,), width=6)
    gb = g.filter(ImageFilter.GaussianBlur(10))
    im.paste(lay, (0, 0), lay); im.paste(gb, (0, 0), gb)
    ImageDraw.Draw(im).rounded_rectangle(box, r, outline=border, width=3)

def caption(im, segs, y0=930):
    d = ImageDraw.Draw(im); f = bold(40); total = sum(d.textlength(s, font=f) for s in segs)
    x0, x1 = 100, 100 + total + 70
    panel(im, (x0, y0, x1, y0 + 92), 18, CYAN)
    cx = x0 + 35
    for i, s in enumerate(segs):
        d.text((cx, y0 + 46), s, font=f, fill=WHITE if i % 2 == 0 else (255, 150, 70), anchor="lm"); cx += d.textlength(s, font=f)


# ---------- background: cracked charcoal stone, ember runes ----------
def rune(d, cx, cy, s, rnd, col, w):
    pts = [(cx + dx * s, cy + dy * s) for dx in (-0.5, 0, 0.5) for dy in (-1, -0.33, 0.33, 1)]
    d.line([(cx, cy - s), (cx, cy + s)], fill=col, width=w)
    for _ in range(rnd.randint(2, 4)):
        a, b = rnd.sample(pts, 2); d.line([a, b], fill=col, width=w)

def tactical(W, H, dim=0.0, **k):
    import random; rnd = random.Random(41); rs = np.random.RandomState(41)
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    base = 30 - 12 * yy + 0 * xx
    coarse = np.array(Image.fromarray((rs.rand(H // 24 + 2, W // 24 + 2) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), dtype=float) / 255
    fine = rs.rand(H, W)
    g = base + (coarse - 0.5) * 16 + (fine - 0.5) * 9
    arr = np.clip(np.stack([g * 1.05, g * 0.98, g * 0.94], -1), 0, 255).astype("uint8")
    im = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(im)
    # stone block seams
    bh = H // 4
    for r in range(5):
        y = r * bh + rnd.randint(-8, 8); d.line([(0, y), (W, y)], fill=(9, 8, 7), width=5); d.line([(0, y + 5), (W, y + 5)], fill=(46, 42, 38), width=1)
        x = rnd.randint(0, W // 3)
        while x < W:
            d.line([(x, y), (x, y + bh)], fill=(9, 8, 7), width=5); d.line([(x + 5, y), (x + 5, y + bh)], fill=(44, 40, 36), width=1); x += rnd.randint(W // 4, W // 2)
    # cracks with ember glowing inside
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    def crack(x, y, ang, n, wd):
        for i in range(n):
            ang += rnd.uniform(-0.6, 0.6); L = rnd.uniform(18, 46) * W / 1920
            x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
            d.line([(x, y), (x2, y2)], fill=(5, 4, 4), width=max(1, wd)); gd.line([(x, y), (x2, y2)], fill=(255, 96, 20), width=max(1, wd - 1))
            if wd > 2 and rnd.random() < 0.22: crack(x2, y2, ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), n // 3, wd - 2)
            x, y = x2, y2
    crack(W * 0.62, -10, 1.9, 34, 7); crack(W * 1.0, H * 0.78, 3.4, 26, 6); crack(-10, H * 0.9, -0.5, 18, 5)
    # rune ring
    cx, cy, R = W * 0.74, H * 0.47, min(W, H) * 0.36
    for rr, wd in ((R, 4), (R * 0.8, 2), (R * 1.12, 2)):
        gd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 120, 30), width=wd); d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(60, 34, 16), width=wd)
    nr = 16
    for i in range(nr):
        a = i / nr * 2 * math.pi; rx, ry = cx + math.cos(a) * R * 0.9, cy + math.sin(a) * R * 0.9
        rune(gd, rx, ry, R * 0.055, rnd, (255, 150, 50), 4)
    for i in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.uniform(1, 3.5); gd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 150, 60))
    from PIL import ImageChops
    soft = glow.filter(ImageFilter.GaussianBlur(14)); core = glow.filter(ImageFilter.GaussianBlur(1.5))
    im = ImageChops.add(im, soft.point(lambda v: int(v * 0.55))); im = ImageChops.add(im, core.point(lambda v: int(v * 0.5)))
    # vignette
    v = 1 - np.clip(((xx - 0.5) ** 2 * 1.5 + (yy - 0.5) ** 2 * 1.9), 0, 1) * 0.95
    im = Image.fromarray((np.array(im, dtype=float) * v[..., None]).astype("uint8"), "RGB")
    if dim: im = Image.blend(im, Image.new("RGB", (W, H), NIGHT), dim)
    return im

W, H = 1920, 1080
BG = tactical(W, H, dim=0.1)
n = len(S["steps"])

def header(im, idx):
    d = ImageDraw.Draw(im)
    neon_text(im, (126, 96), S["game"] + " " + S["hook"]["code"], black(58), CYAN, anchor="lm", glow=8)
    for i in range(n):
        x = 1800 - n * 120 + 22 + i * 120
        col = CYAN if i == idx else (255, 176, 46) if i < idx else (50, 70, 48)
        d.rounded_rectangle((x, 63, x + 98, 81), 9, fill=col)

def step_frame(i, s):
    im = BG.copy(); header(im, i)
    neon_text(im, (120, 350), f"FIX {i+1:02d}" if lang == "EN" else f"その{i+1}", black(150 if lang == "EN" else 140), CYAN)
    neon_text(im, (128, 470), s["title"], fit(s["title"], black, 80, 840), PINK, glow=10)
    ImageDraw.Draw(im).text((132, 560), s["sub"], font=med(36), fill=(210, 230, 200), anchor="lm")
    x0, y0, x1, y1 = 1000, 300, 1790, 650
    panel(im, (x0, y0, x1, y1), 28, ORANGE if "公式" in s["card"][0] or "Official" in s["card"][0] else PINK)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 + 40, y0 + 36, x0 + 40 + d.textlength(s["card"][0], font=bold(32)) + 40, y0 + 92), 28, fill=ORANGE)
    d.text((x0 + 60, y0 + 64), s["card"][0], font=bold(32), fill=NIGHT, anchor="lm")
    d.text((x0 + 44, y0 + 160), s["card"][1], font=fit(s["card"][1], med, 34, 700), fill=(200, 220, 190), anchor="lm")
    neon_text(im, (x0 + 44, y0 + 250), s["card"][2], fit(s["card"][2], black, 56, 700), WHITE, anchor="lm", glow=6)
    caption(im, list(s["cap"]))
    return im

def hook_frame():
    im = tactical(W, H); h = S["hook"]
    neon_text(im, (120, 300), S["game"], black(120), PINK)
    neon_text(im, (120, 470), h["code"], black(150), CYAN)
    neon_text(im, (126, 580), h["sub"], fit(h["sub"], black, 64, 1100), WHITE, glow=8)
    st = Image.new("RGBA", (560, 160), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((8, 8, 552, 152), 20, fill=(216, 172, 84), outline=NIGHT, width=6)
    sd.text((280, 80), h["stamp"], font=black(76), fill=NIGHT, anchor="mm")
    st = st.rotate(-7, expand=True, resample=Image.BICUBIC); im.paste(st, (120, 690), st)
    return im

def outro_frame():
    im = BG.copy()
    neon_text(im, (130, 230), S["outro"]["title"], fit(S["outro"]["title"], black, 96, 1600), PINK)
    for i, s in enumerate(S["steps"]):
        y = 360 + i * 120
        neon_text(im, (140, y), f"{i+1:02d}", black(64), CYAN, anchor="lm", glow=8)
        ImageDraw.Draw(im).text((280, y), s["title"], font=black(58), fill=WHITE, anchor="lm")
    return im


ROMAN = ["I", "II", "III", "IV", "V", "VI"]
def plaque(im, cx, y, text, f, pad=44):
    d = ImageDraw.Draw(im); w = d.textlength(text, font=f); h = f.size
    box = (cx - w / 2 - pad, y - h * 0.75, cx + w / 2 + pad, y + h * 0.75)
    panel(im, box, 6, CYAN)
    neon_text(im, (cx, y), text, f, PINK, anchor="mm", glow=10)
    return box

def header(im, idx):
    d = ImageDraw.Draw(im)
    plaque(im, W // 2, 104, S["game"] + "  ·  " + S["hook"]["code"], black(54))
    for i in range(n):
        x = W // 2 - n * 46 + i * 92 + 46; col = PINK if i == idx else CYAN if i < idx else (62, 54, 46)
        d.regular_polygon((x, 196, 15), 4, rotation=45, fill=col)

def step_frame(i, s):
    im = BG.copy(); header(im, i); d = ImageDraw.Draw(im)
    neon_text(im, (250, 420), ROMAN[i], fit(ROMAN[i], black, 230, 300), CYAN, anchor="mm", glow=14)
    d.text((250, 560), f"FIX {i+1} OF {n}", font=bold(34), fill=CYAN, anchor="mm")
    d.line([(430, 300), (430, 600)], fill=CYAN, width=3)
    neon_text(im, (480, 370), s["title"], fit(s["title"], black, 92, 1300), PINK, anchor="lm", glow=10)
    d.text((484, 470), s["sub"], font=fit(s["sub"], med, 40, 1300), fill=(226, 212, 190), anchor="lm")
    x0, y0, x1, y1 = 130, 660, 1790, 900
    panel(im, (x0, y0, x1, y1), 8, PINK)
    d = ImageDraw.Draw(im)
    tw = d.textlength(s["card"][0], font=bold(32))
    d.rectangle((x0 + 40, y0 - 30, x0 + 80 + tw, y0 + 30), fill=CYAN); d.text((x0 + 60, y0), s["card"][0], font=bold(32), fill=NIGHT, anchor="lm")
    d.text((x0 + 50, y0 + 88), s["card"][1], font=fit(s["card"][1], med, 46, 1560), fill=(226, 212, 190), anchor="lm")
    neon_text(im, (x0 + 50, y0 + 172), s["card"][2], fit(s["card"][2], black, 64, 1560), WHITE, anchor="lm", glow=6)
    caption(im, list(s["cap"]), 940)
    return im

def hook_frame():
    im = tactical(W, H); h = S["hook"]
    al = np.clip((1500 - np.arange(W)) / 700, 0, 1) * 150; lay = Image.new("RGB", im.size, (8, 6, 5)); im.paste(lay, (0, 0), Image.fromarray(np.tile(al.astype("uint8"), (H, 1)), "L"))
    neon_text(im, (110, 250), "PATH OF EXILE 2", fit("PATH OF EXILE 2", black, 96, 1040), CYAN, anchor="lm", glow=8)
    neon_text(im, (104, 440), h["code"], fit(h["code"], black, 210, 1200), PINK, anchor="lm", glow=16)
    ImageDraw.Draw(im).text((112, 600), h["sub"], font=fit(h["sub"], bold, 66, 1200), fill=WHITE, anchor="lm")
    st = Image.new("RGBA", (520, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle((6, 6, 514, 144), fill=CYAN, outline=NIGHT, width=6); sd.text((260, 75), h["stamp"], font=black(74), fill=NIGHT, anchor="mm")
    st = st.rotate(-5, expand=True, resample=Image.BICUBIC); im.paste(st, (110, 720), st)
    return im

# ---------- TTS ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
G = None
if lang == "JA":
    from misaki import ja; G = ja.JAG2P()
def say(t):
    if G:
        r = G(t); ph = r[0] if isinstance(r, tuple) else r
        a, _ = K.create(ph, voice=S["voice"], speed=S["speed"], is_phonemes=True)
    else:
        a, _ = K.create(t, voice=S["voice"], speed=S["speed"], lang="en-us")
    return a

ZOOM = True
def img_size(p):
    w, h = Image.open(p).size; return f"{w}x{h}"
def run(c): subprocess.run(c, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def clip(png, dur, out, fade=True):
    nf = int(dur * 30) + 1
    zoom = f"scale=iw*2:ih*2,zoompan=z='1+0.035*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s={img_size(png)}:fps=30," if ZOOM else ""
    vf = f"{zoom}format=yuv420p,loop=-1:1,trim=duration={dur:.4f}" + (",fade=t=in:st=0:d=0.25" if fade else "")
    run(["ffmpeg", "-y", "-framerate", "30", "-i", png, "-vf", vf, "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out)

def assemble(parts, name, music_db=-32):
    lst = open(f"{T}/{name}.txt", "w"); aud = []; marks = []; t = 0
    for j, (img, a, lead, tail, fade) in enumerate(parts):
        seg = np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(tail * SR))]); aud.append(seg)
        p = f"{T}/{name}_{j}.png"; img.save(p); dur = len(seg) / SR; clip(p, dur, f"{T}/{name}_{j}.mp4", fade)
        lst.write(f"file '{T}/{name}_{j}.mp4'\n"); marks.append(t); t += dur
    lst.close()
    v = np.concatenate(aud); tt = np.arange(len(v)) / SR
    pad = sum(np.sin(2 * np.pi * f * tt) for f in (98, 146.83, 196, 246.94)) / 4 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * tt)) * 10 ** (music_db / 20)
    env = np.minimum(1, np.minimum(tt / 1.2, (tt[-1] - tt) / 1.2)); m = v * 0.95 + pad * env; m = m / np.abs(m).max() * 0.89
    sf.write(f"{T}/{name}.wav", m, SR)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/{name}.txt", "-c", "copy", f"{T}/{name}_v.mp4"])
    out = f"{O}/{name}.mp4"
    run(["ffmpeg", "-y", "-i", f"{T}/{name}_v.mp4", "-i", f"{T}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out); return out, t, marks

# long-form
parts = []
for i, s in enumerate(S["steps"]):
    txt = (S["hook"]["say"] + " " + s["say"]) if i == 0 else s["say"]
    parts.append((step_frame(i, s), say(txt), 0.05 if i == 0 else 0.25, 0.35, i != 0))
parts.append((outro_frame(), say(S["outro"]["say"]), 0.2, 0.7, True))
lo, ltot, lmarks = assemble(parts, f"{key}_{lang}")
hook_frame().resize((1280, 720), Image.LANCZOS).save(f"{O}/{key}_{lang}_thumb.jpg", quality=92)

# Short (vertical)
SW, SH = 1080, 1920
SBG = tactical(SW, SH, dim=0.2)
sh = S["short"]
def short_frame(k, cta=False):
    im = SBG.copy(); d = ImageDraw.Draw(im)
    neon_text(im, (SW // 2, 200), "PATH OF EXILE 2", black(84), CYAN, anchor="mm")
    neon_text(im, (SW // 2, 340), S["hook"]["code"], fit(S["hook"]["code"], black, 120, 980), PINK, anchor="mm")
    d.text((SW // 2, 450), S["hook"]["sub"], font=fit(S["hook"]["sub"], bold, 54, 980), fill=WHITE, anchor="mm")
    y = 640
    for i in range(k):
        panel(im, (80, y - 70, SW - 80, y + 70), 30, CYAN if i == k - 1 and not cta else PINK)
        neon_text(im, (150, y), str(i + 1), black(70), CYAN, anchor="mm", glow=6)
        lab = sh["items"][i][0]; ImageDraw.Draw(im).text((220, y), lab, font=fit(lab, black, 56, 740), fill=WHITE, anchor="lm")
        y += 175
    if cta:
        st = Image.new("RGBA", (920, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((6, 6, 914, 254), 30, fill=(216, 172, 84))
        sd.text((460, 62), sh["cta"][0], font=bold(44), fill=NIGHT, anchor="mm")
        sd.text((460, 140), sh["cta"][1], font=fit(sh["cta"][1], black, 92, 860), fill=(120, 34, 8), anchor="mm")
        sd.text((460, 215), sh["cta"][2], font=bold(36), fill=NIGHT, anchor="mm")
        im.paste(st, (80, 1340 if len(sh["items"]) < 4 else 1420), st)
    return im
sp = [(short_frame(0), say(sh["intro"]), 0.05, 0.2, False)]
for i, it in enumerate(sh["items"]): sp.append((short_frame(i + 1), say(it[1]), 0.05, 0.2, False))
sp.append((short_frame(len(sh["items"]), True), say(sh["end"]), 0.05, 0.9, False))
so, stot, _ = assemble(sp, f"short_{key}_{lang}", music_db=-30)
json.dump({"long": lo, "long_dur": round(ltot, 1), "marks": [round(x, 1) for x in lmarks], "short": so, "short_dur": round(stot, 1)}, open(f"{O}/info.json", "w"))
print(key, lang, round(ltot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in lmarks], "short", round(stot, 1))
