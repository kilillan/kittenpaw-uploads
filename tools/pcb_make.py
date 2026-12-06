"""Circuit-board theme (DirectX 12 is not supported on your system). English.
Usage: pcb_make.py
Look: deep green PCB with copper traces, gold pads and solder-mask sheen; pulses of light travel along the traces; Fira Sans
Extra Bold + Anonymous Pro labels. Layout: VERTICAL TIMELINE down the middle with four nodes; the current fix's card pops out
to alternating sides (left/right) with a slide + scale, its menu path written as silkscreen-style lines; the error code sits
BOTTOM-RIGHT printed on an IC chip package with a blinking status LED. Light motion: trace pulses, node glow, slow zoom.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "dx12_not_supported_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
FS = GF + "/firasans/"
def xb(s): return font(FS + "FiraSans-ExtraBold.ttf", s)
def sb(s): return font(FS + "FiraSans-SemiBold.ttf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

PCB = (10, 64, 40); PCB2 = (14, 84, 52); COPPER = (206, 132, 64); GOLD = (240, 196, 90); SILK = (236, 240, 230); LED = (80, 255, 120); REDL = (255, 70, 60)
CHIP = (24, 24, 28)

CODE = "DX12 NOT SUPPORTED"
MSG = "DirectX 12 is not supported on your system"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Update your graphics driver", lines=["NVIDIA: NVIDIA app > Drivers", "AMD: AMD Software > Check for updates", "Intel: Intel Driver & Support Assistant", "Restart the PC"], key=0,
         why="Old drivers often hide DirectX 12 support",
         say="DirectX 12 is not supported on your system? First, update your graphics driver, straight from NVIDIA, AMD or Intel, then restart. An old or generic driver often hides DirectX 12 support the card actually has."),
    dict(title="Make the game use the right GPU", lines=["Settings > System > Display > Graphics", "Add the game's .exe", "Options > High performance > Save"], key=2,
         why="Laptops may launch games on the weaker chip",
         say="On a laptop, the game might be starting on the built-in graphics. Open Settings, System, Display, Graphics, add the game, and set it to High performance."),
    dict(title="Update Windows", lines=["Settings > Windows Update", "Check for updates", "Install all, including optional driver updates"], key=1,
         why="DirectX 12 ships with Windows, not separately",
         say="DirectX 12 itself comes with Windows, so install every Windows update, including optional driver updates, and restart."),
    dict(title="Check your GPU really supports it", lines=["Win + R > dxdiag", "Display tab > Feature Levels", "12_0 or higher = DX12 ready"], key=2,
         why="Below 12_0 means the card is too old for the game",
         say="Finally, check the hardware. Press windows R, type d x diag, and open the display tab. If feature levels show twelve underscore zero or higher, you're good. If not, the card is too old for this game."),
]
OUTRO = dict(tip="If the game offers a DirectX 11 mode, try it as a fallback",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080
CX = 960

def board(W, H, seed=8):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    arr = np.zeros((H, W, 3), np.float32) + np.array(PCB, np.float32)
    arr += (np.sin(xx / 70 + yy / 140) * 4)[..., None]
    r = ((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2
    arr *= (1 - r * 0.8)[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    traces = []
    for k in range(46):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        pts = [(x, y)]
        for s in range(4):
            if rng.random() < 0.5: x += rng.choice([-1, 1]) * rng.uniform(80, 300)
            else:
                dd = rng.uniform(60, 220) * rng.choice([-1, 1]); x += dd; y += dd
            pts.append((x, y))
        d.line(pts, fill=COPPER + (90,), width=5)
        for p in (pts[0], pts[-1]):
            d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=GOLD + (140,))
        traces.append(pts)
    return im, traces
BG, TRACES = board(int(W * 1.06), int(H * 1.06))

def pulses(im, tg, sc_off):
    d = ImageDraw.Draw(im, "RGBA")
    for k, pts in enumerate(TRACES[:24]):
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        L = [math.dist(a, b) for a, b in segs]; tot = sum(L)
        pos = ((tg * 260 + k * 137) % tot)
        for (a, b), l in zip(segs, L):
            if pos <= l:
                f = pos / l; x = a[0] + (b[0] - a[0]) * f - sc_off[0]; y = a[1] + (b[1] - a[1]) * f - sc_off[1]
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 230, 150, 200)); break
            pos -= l

def timeline(im, cur, t, tg, done_all=False):
    d = ImageDraw.Draw(im)
    ys = [150 + k * 215 for k in range(4)]
    d.line([(CX, 90), (CX, 860)], fill=GOLD, width=8)
    for k, y in enumerate(ys):
        active = k == cur and not done_all; done = k < cur or done_all
        if active:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0)); r = 60 + 8 * math.sin(tg * 5)
            ImageDraw.Draw(g).ellipse((CX - r, y - r, CX + r, y + r), fill=LED + (120,)); g = g.filter(ImageFilter.GaussianBlur(14)); im.paste(g, (0, 0), g)
            d = ImageDraw.Draw(im)
        d.ellipse((CX - 42, y - 42, CX + 42, y + 42), fill=LED if done else (GOLD if active else PCB2), outline=GOLD, width=6)
        if done: check(d, CX, y + 2, 36, 1.0, PCB, 7)
        else: d.text((CX, y), str(k + 1), font=xb(44), fill=PCB if active else GOLD, anchor="mm")

def card(im, i, s, t, first):
    side = -1 if i % 2 == 0 else 1
    p = 1 if first else back(t / 0.55)
    w, h = 820, 680
    y0 = 140
    x0 = CX + 90 if side > 0 else CX - 90 - w
    off = int((1 - min(1, p)) * 300) * side
    c = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((26, 30, w + 26, h + 30), 24, fill=(0, 0, 0, 110))
    c = c.filter(ImageFilter.GaussianBlur(10)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((10, 10, w + 10, h + 10), 24, fill=(18, 40, 30, 245), outline=GOLD + (255,), width=4)
    for (px, py) in ((40, 40), (w - 20, 40), (40, h - 20), (w - 20, h - 20)):
        cd.ellipse((px - 10, py - 10, px + 10, py + 10), fill=GOLD + (255,))
    cd.text((60, 90), f"FIX {i + 1}", font=mono(40), fill=LED + (255,), anchor="lm")
    f, lines = wrap(s["title"], xb, 60, w - 100, lines=2)
    for k, ln in enumerate(lines):
        cd.text((60, 160 + k * 68), ln, font=f, fill=SILK + (255,), anchor="lm")
    t0 = -10 if first else 0.7
    base = 170 + len(lines) * 68 + 40
    n = len(s["lines"])
    for k, ln in enumerate(s["lines"]):
        q = ease((t - t0 - k * 0.5) / 0.35)
        if q <= 0: continue
        y = base + k * 78
        iskey = k == s["key"]
        kp = ease((t - t0 - n * 0.5) / 0.4) if iskey else 0
        if kp > 0:
            cd.rounded_rectangle((40, y - 32, w - 20, y + 32), 12, fill=GOLD + (int(230 * kp),))
        ff = fit(ln, mono, 36, w - 140)
        col = PCB if kp > 0.4 else SILK
        cd.text((60 + int(30 * (1 - q)), y), "> " + ln, font=ff, fill=col + (int(255 * q),), anchor="lm")
    sc = 0.85 + 0.15 * min(1, p)
    c = c.resize((int(c.width * sc), int(c.height * sc)), Image.BICUBIC)
    im.paste(c, (x0 + off + int((w - c.width) / 2 * (1 if side > 0 else 1)), y0), c)

def chip(im, tg):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 1300, 900, 1880, 1050
    for k in range(10):
        x = x0 + 30 + k * 54
        d.rectangle((x, y0 - 14, x + 20, y0), fill=(200, 200, 205)); d.rectangle((x, y1, x + 20, y1 + 14), fill=(200, 200, 205))
    d.rounded_rectangle((x0, y0, x1, y1), 10, fill=CHIP, outline=(70, 70, 76), width=3)
    d.ellipse((x0 + 20, y0 + 20, x0 + 36, y0 + 36), fill=(60, 60, 66))
    on = int(tg * 2.5) % 2 == 0
    d.ellipse((x1 - 46, y0 + 20, x1 - 22, y0 + 44), fill=REDL if on else (90, 30, 28))
    d.text((x0 + 40, y0 + 78), CODE, font=fit(CODE, xb, 54, x1 - x0 - 90), fill=SILK, anchor="lm")
    d.text((x0 + 40, y0 + 124), MSG, font=fit(MSG, mono, 24, x1 - x0 - 60), fill=(160, 166, 170), anchor="lm")

def why(im, txt, t, start, pre="WHY: "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, sb, 38, 1160)
    d.rounded_rectangle((40, 950, 40 + int((tl(s, f) + 60) * p), 1030), 40, fill=GOLD)
    if p > 0.7: d.text((70, 990), s, font=f, fill=PCB, anchor="lm")

def step_draw(i, s, t, D, tg):
    f = tg / STATE["total"]
    bg = BG.copy(); pulses(bg, tg, (0, 0))
    im = pan(bg, W, H, f, zoom=0.04, dx=0.1, dy=0.1)
    first = i == 0
    timeline(im, i, t, tg)
    card(im, i, s, t, first)
    chip(im, tg)
    why(im, s["why"], t, max(0.6 if first else 1.3, D * 0.55))
    return im

def outro_draw(t, D, tg):
    bg = BG.copy(); pulses(bg, tg, (0, 0))
    im = pan(bg, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.1)
    timeline(im, 4, t, tg, done_all=True)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 150 + k * 215
        side = -1 if k % 2 == 0 else 1
        txt = s["title"]
        f = fit(txt, xb, 46, 760)
        if side < 0: d.text((CX - 80 - int(40 * (1 - p)), y), txt, font=f, fill=SILK, anchor="rm")
        else: d.text((CX + 80 + int(40 * (1 - p)), y), txt, font=f, fill=SILK, anchor="lm")
    chip(im, tg)
    why(im, OUTRO["tip"], t, 1.3, pre="TIP: ")
    return im

def thumb():
    TW, TH = 1280, 720
    im, _ = board(TW, TH, seed=3); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 360, 110), 14, fill=GOLD); d.text((205, 75), "PC GAMES", font=xb(44), fill=PCB, anchor="mm")
    d.text((50, 230), "DIRECTX 12", font=xb(150), fill=SILK, anchor="lm", stroke_width=4, stroke_fill=PCB)
    d.text((50, 380), "NOT SUPPORTED?", font=xb(110), fill=GOLD, anchor="lm", stroke_width=4, stroke_fill=PCB)
    d.rounded_rectangle((50, 480, 640, 580), 16, fill=LED); d.text((345, 530), "4 FIXES THAT WORK", font=xb(54), fill=PCB, anchor="mm")
    x0, y0 = 860, 470
    d.rounded_rectangle((x0, y0, x0 + 360, y0 + 200), 10, fill=CHIP, outline=(70, 70, 76), width=3)
    for k in range(6):
        d.rectangle((x0 + 30 + k * 55, y0 - 14, x0 + 50 + k * 55, y0), fill=(200, 200, 205)); d.rectangle((x0 + 30 + k * 55, y0 + 200, x0 + 50 + k * 55, y0 + 214), fill=(200, 200, 205))
    d.text((x0 + 180, y0 + 100), "DX12", font=xb(90), fill=SILK, anchor="mm")
    d.ellipse((x0 + 310, y0 + 20, x0 + 336, y0 + 46), fill=REDL)
    d.text((50, 660), "Driver, GPU choice, Windows, dxdiag", font=sb(40), fill=SILK, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_pcb(tt):
    st = 0.18; idx = (tt // st).astype(int); on = tt % st
    seq = np.array((440.0, 659.25, 554.37, 739.99, 493.88, 659.25, 587.33, 880.0))
    f = seq[idx % 8]
    blip = np.sign(np.sin(2 * np.pi * f * tt)) * np.exp(-on * 30) * 0.12
    pad = (np.sin(2 * np.pi * 110 * tt) + np.sin(2 * np.pi * 164.81 * tt) * 0.6) * 0.25 * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 4))
    return blip + pad

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_pcb, -33)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
