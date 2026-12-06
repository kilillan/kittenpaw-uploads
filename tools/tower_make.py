"""Night radio-tower theme (iPhone Personal Hotspot not working). English.
Usage: tower_make.py
Look: deep night teal sky with sodium-orange glow on the horizon, a lattice radio tower on the right broadcasting rings
that grow stronger as fixes progress; Montserrat + DM Sans. Layout: LEFT = a generic settings list card (rows with chevrons
and toggles) that the camera ZOOMS INTO, centring the key row for each fix (zoom on the key menu item), the key row flips its
toggle or highlights. Fix title + number stacked on the right under the tower. Symptom chip BOTTOM-RIGHT ('Hotspot: no
connection'). Light motion: ring pulses, twinkling windows, the zoom itself.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_hotspot_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
MS = GF + "/montserrat/Montserrat[wght].ttf"; DM = GF + "/dmsans/DMSans[opsz,wght].ttf"
def msb(s): return font(MS, s, 900)
def dmb(s): return font(DM, s, 700)
def dmm(s): return font(DM, s, 500)

NIGHT = (8, 30, 44); NIGHT2 = (16, 56, 70); SODIUM = (255, 150, 60); WHITE = (245, 248, 250); CARD = (250, 250, 252); INK = (24, 28, 36)
GREEN = (52, 199, 89); BLUE = (10, 132, 255); DIM = (140, 150, 160)

SYM = "Hotspot: no connection"
VOICE, SPEED = "am_michael", 1.02
# rows of the generic settings list; each step zooms to a row
ROWS = [("Settings", None), ("Personal Hotspot", ">"), ("Allow Others to Join", "toggle"), ("Maximize Compatibility", "toggle"),
        ("Wi-Fi Password", ">"), ("General", ">"), ("Software Update", ">"), ("Transfer or Reset iPhone", ">"), ("Reset Network Settings", "!")]
STEPS = [
    dict(title="Turn on Allow Others to Join", row=2, sub="Settings › Personal Hotspot",
         why="If it's off, nothing can see the hotspot",
         say="iPhone hotspot not working? Open Settings, Personal Hotspot, and make sure Allow Others to Join is on. Keep that screen open while the other device connects."),
    dict(title="Turn on Maximize Compatibility", row=3, sub="Same screen, iPhone 12 and later",
         why="Switches to 2.4 GHz that older devices can see",
         say="Next, turn on Maximize Compatibility on the same screen. It switches the hotspot to two point four gigahertz, which older laptops and consoles can actually see."),
    dict(title="Restart both devices and update", row=6, sub="Settings › General › Software Update",
         why="Fresh start plus the latest carrier fixes",
         say="Then restart the iPhone and the device you're connecting, and install any iOS update. Updates also bring the latest carrier settings."),
    dict(title="Reset Network Settings", row=8, sub="General › Transfer or Reset iPhone › Reset",
         why="Clears broken network settings. Wi-Fi passwords too",
         say="Last resort, reset network settings. General, Transfer or Reset iPhone, Reset, Reset Network Settings. You'll need to rejoin Wi-Fi networks afterwards."),
]
OUTRO = dict(tip="Still nothing? Ask your carrier if hotspot is in your plan",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def skybg(W, H):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = np.array(NIGHT, np.float32) * (1 - yy) + np.array(NIGHT2, np.float32) * yy
    arr = np.repeat(arr, W, axis=1)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    glow = np.exp(-((yy - 1.0) ** 2) / 0.03) * (0.6 + 0.4 * np.exp(-((xx - 0.75) ** 2) / 0.1))
    arr += glow * np.array(SODIUM, np.float32) * 0.45
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    x = 0
    while x < W:
        bw = rng.uniform(60, 160); bh = rng.uniform(80, 260)
        d.rectangle((x, H - bh, x + bw, H), fill=(6, 20, 30))
        for wy in range(int(H - bh + 15), H - 10, 26):
            for wx in range(int(x + 10), int(x + bw - 10), 22):
                if rng.random() < 0.3: d.rectangle((wx, wy, wx + 8, wy + 12), fill=(255, 200, 120))
        x += bw + 4
    return im
BG = skybg(W, H)

def tower(im, tg, strength):
    d = ImageDraw.Draw(im, "RGBA")
    bx, top, base = 1480, 120, 560
    for k in range(5):
        r = ((tg * 120 + k * 90) % 450) + 30
        a = int((1 - r / 480) * 200 * strength)
        d.arc((bx - r, top - r * 0.6, bx + r, top + r * 0.6), 200, 340, fill=(255, 170, 80, a), width=6)
    d.line([(bx - 90, base), (bx, top)], fill=(200, 210, 220, 255), width=8)
    d.line([(bx + 90, base), (bx, top)], fill=(200, 210, 220, 255), width=8)
    for k in range(1, 7):
        f = k / 7; y = top + (base - top) * f; w = 90 * f
        d.line([(bx - w, y), (bx + w, y)], fill=(200, 210, 220, 255), width=4)
        if k < 6:
            f2 = (k + 1) / 7; y2 = top + (base - top) * f2; w2 = 90 * f2
            d.line([(bx - w, y), (bx + w2, y2)], fill=(200, 210, 220, 200), width=3)
    on = int(tg * 2) % 2 == 0
    d.ellipse((bx - 14, top - 14, bx + 14, top + 14), fill=(255, 60, 60, 255) if on else (120, 30, 30, 255))

def settings_card(key_row, toggles):
    cw, ch = 900, 1300
    c = Image.new("RGB", (cw, ch), (242, 242, 247)); d = ImageDraw.Draw(c)
    y = 40
    for k, (label, kind) in enumerate(ROWS):
        if kind is None:
            d.text((75, y + 40), label, font=msb(60), fill=INK, anchor="lm"); y += 110; continue
        d.rounded_rectangle((30, y, cw - 30, y + 110), 22, fill=CARD)
        hl = k == key_row
        if hl: d.rounded_rectangle((30, y, cw - 30, y + 110), 22, fill=(226, 238, 255), outline=BLUE, width=5)
        col = (220, 50, 50) if kind == "!" else INK
        d.text((70, y + 55), label, font=dmb(42), fill=col, anchor="lm")
        if kind == "toggle":
            on = toggles.get(k, 0)
            x0 = cw - 190; yy = y + 30
            cc = tuple(int(GREEN[j] * on + 220 * (1 - on)) for j in range(3))
            d.rounded_rectangle((x0, yy, x0 + 110, yy + 56), 28, fill=cc)
            kx = x0 + 28 + 54 * on
            d.ellipse((kx - 24, yy + 4, kx + 24, yy + 52), fill=WHITE)
        elif kind == ">":
            d.text((cw - 80, y + 55), "›", font=dmb(56), fill=DIM, anchor="mm")
        y += 128
        if k in (4,): y += 40
    return c, [None] * 0

def row_center(idx):
    y = 40
    for k, (label, kind) in enumerate(ROWS):
        if kind is None:
            if k == idx: return y + 40
            y += 110; continue
        if k == idx: return y + 55
        y += 128
        if k in (4,): y += 40
    return y

def zoomed(im, i, s, t, first):
    toggles = {2: 1.0 if i > 0 else (1.0 if first else ease((t - 1.6) / 0.4)), 3: 1.0 if i > 1 else (ease((t - 1.6) / 0.4) if i == 1 else 0.0)}
    if i == 0 and first: toggles[2] = ease((t - 1.2) / 0.4)
    card, _ = settings_card(s["row"], toggles)
    prev_row = STEPS[i - 1]["row"] if i > 0 else 2
    p = 1 if first else ease(t / 0.9)
    ry = row_center(prev_row) * (1 - p) + row_center(s["row"]) * p
    z = 1.0 + 0.25 * (0.5 + 0.5 * math.sin(min(1, p) * math.pi)) * 0 + 1.15
    vw, vh = 810, 684
    y0 = max(0, min(card.height - vh, ry - vh / 2))
    crop = card.crop((40, int(y0), 40 + vw, int(y0 + vh))).resize((900, 760), Image.BICUBIC)
    m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 899, 759), 40, fill=255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((80, 190, 980, 950), 40, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); im.paste(sh, (12, 16), sh)
    im.paste(crop, (80, 180), m)
    ImageDraw.Draw(im).rounded_rectangle((80, 180, 980, 940), 40, outline=(255, 255, 255), width=4)

def rightcol(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else ease(t / 0.5)
    c = tuple(int(WHITE[j] * p + NIGHT[j] * (1 - p)) for j in range(3))
    d.text((1060, 640), f"FIX {i + 1}", font=msb(44), fill=SODIUM, anchor="lm")
    f, lines = wrap(s["title"], msb, 60, 800, lines=2)
    for k, ln in enumerate(lines):
        d.text((1060 + int(40 * (1 - p)), 715 + k * 70), ln, font=f, fill=c, anchor="lm")
    d.text((1060, 715 + len(lines) * 70 + 10), s["sub"], font=fit(s["sub"], dmm, 34, 800), fill=(180, 200, 210), anchor="lm")

def chip(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    txt = "Hotspot connected" if ok else SYM
    f = dmb(34); w = tl(txt, f) + 110
    x1 = 1880; x0 = x1 - w; y0 = 40
    d.rounded_rectangle((x0, y0, x1, y0 + 76), 38, fill=(16, 24, 30), outline=GREEN if ok else (255, 90, 90), width=3)
    d.ellipse((x0 + 24, y0 + 22, x0 + 56, y0 + 54), fill=GREEN if ok else (255, 90, 90))
    d.text((x0 + 76, y0 + 38), txt, font=f, fill=WHITE, anchor="lm")

def why(im, txt, t, start, pre="Why: "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, dmb, 34, 1700)
    w = tl(s, f) + 70
    d.rounded_rectangle((80, 980, 80 + w * p, 1050), 35, fill=SODIUM)
    if p > 0.7: d.text((115, 1015), s, font=f, fill=INK, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = BG.copy()
    first = i == 0
    tower(im, tg, 0.3 + 0.7 * (i + min(1, t / D)) / 4)
    zoomed(im, i, s, t, first)
    rightcol(im, i, s, t, first)
    chip(im, tg)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = BG.copy()
    tower(im, tg, 1.0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 180, 980, 940), 40, fill=(242, 242, 247))
    d.text((130, 260), "Check in this order", font=msb(54), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 360 + k * 140
        d.rounded_rectangle((120, y, 940, y + 112), 22, fill=CARD)
        d.ellipse((150, y + 26, 210, y + 86), fill=GREEN); check(d, 180, y + 56, 30, ease((t - 0.5 - k * 0.3) / 0.4), WHITE, 6)
        d.text((240, y + 56), s["title"], font=fit(s["title"], dmb, 40, 680), fill=INK, anchor="lm")
    chip(im, tg, ok=t > 0.8)
    why(im, OUTRO["tip"], t, 1.3, pre="")
    return im

def thumb():
    TW, TH = 1280, 720
    im = skybg(TW, TH)
    global_tower = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    bx, top, base = 1050, 140, 520
    for k in range(4):
        r = 80 + k * 70
        d.arc((bx - r, top - r * 0.6, bx + r, top + r * 0.6), 200, 340, fill=(255, 170, 80, 220 - k * 40), width=8)
    d.line([(bx - 80, base), (bx, top)], fill=(220, 225, 230), width=10); d.line([(bx + 80, base), (bx, top)], fill=(220, 225, 230), width=10)
    d.line([(bx - 160, 150), (bx + 160, 470)], fill=(255, 80, 80), width=18)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=SODIUM); d.text((190, 75), "iPhone", font=msb(44), fill=INK, anchor="mm")
    d.text((50, 230), "HOTSPOT", font=msb(140), fill=WHITE, anchor="lm")
    d.text((50, 380), "NOT WORKING?", font=msb(86), fill=SODIUM, anchor="lm")
    d.rounded_rectangle((50, 480, 620, 570), 45, fill=WHITE); d.text((335, 525), "4 FIXES, IN ORDER", font=msb(44), fill=INK, anchor="mm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_airy, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
