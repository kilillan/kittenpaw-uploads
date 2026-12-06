"""Synthwave grid theme (Xbox controller won't connect to PC). English.
Usage: synth_make.py
Look: dusk purple sky, striped retro sun, magenta/cyan perspective grid floor that scrolls toward the viewer; Anton for big numerals,
Archivo Black for titles, DM Sans for body.
Layout (number + title LEFT, card RIGHT): huge chrome-gradient step numeral on the left with the title under it; right = dark glass
card where each instruction ZOOMS in from small and the key line gets a cyan underline sweep. Symptom runs along the BOTTOM as a
scrolling marquee ticker. Light motion: grid scroll, sun stripes shimmer, card tilts in.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "xbox_pad_pc_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ant(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def arc(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
DM = GF + "/dmsans/DMSans[opsz,wght].ttf"
def dmb(s): return font(DM, s, 700)

SKY1 = (28, 10, 58); SKY2 = (120, 30, 110); MAG = (255, 60, 190); CYAN = (60, 230, 255); SUN1 = (255, 214, 90); SUN2 = (255, 70, 140)
WHITE = (250, 246, 255); GLASS = (20, 10, 40)

SYM = "XBOX CONTROLLER NOT CONNECTING TO PC"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Plug in with USB-C", lines=["Use a USB-C cable that carries data", "Plug it straight into the PC", "Windows sets it up on its own"], key=0,
         why="A wired link skips Bluetooth completely",
         say="Xbox controller won't connect to your PC? Fix one, plug it in with a USB C cable. Make sure it's a data cable, not charge only. Windows sets it up by itself, no pairing needed."),
    dict(title="Pair it again over Bluetooth", lines=["Settings › Bluetooth & devices", "Remove the old Xbox Wireless Controller", "Add device › Bluetooth", "Hold the Pair button until the Xbox button flashes fast"], key=3,
         why="A stale pairing record blocks new connections",
         say="Want it wireless? Open Settings, Bluetooth and devices, remove the old controller, then choose Add device, Bluetooth. Hold the small pair button on top until the Xbox button flashes fast, and pick it from the list."),
    dict(title="Update the controller firmware", lines=["Microsoft Store › Xbox Accessories app", "Connect the controller with USB", "Select ... › Firmware version", "Update now"], key=2,
         why="Older firmware can't pair over Bluetooth",
         say="Still dropping? Update its firmware. Install the Xbox Accessories app from the Microsoft Store, connect the controller with USB, open the three dot menu, firmware version, and update."),
    dict(title="Fresh batteries, fewer obstacles", lines=["Put in fresh AA batteries or charge the pack", "Keep it within a few meters of the PC", "Move it away from Wi-Fi routers and USB 3 hubs"], key=0,
         why="Low power makes the controller disconnect",
         say="Last, check the power. Weak batteries cause random disconnects. Swap them, stay close to the PC, and keep it away from routers and USB 3 hubs, which can interfere with the signal."),
]
OUTRO = dict(tip="Works for Xbox Series X|S and Xbox One Bluetooth controllers",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080
HZ = 560

def sky(W, H):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = np.array(SKY1, np.float32) * (1 - yy) + np.array(SKY2, np.float32) * yy
    arr = np.repeat(arr, W, axis=1)
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(4)
    for k in range(120):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.45); r = rng.uniform(0.8, 2.2)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.uniform(60, 180))))
    return im
SKY = sky(W, H)

def sun(im, tg, cx=1380, cy=HZ - 10, R=280):
    sunim = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); sd = ImageDraw.Draw(sunim)
    for y in range(2 * R):
        f = y / (2 * R); col = tuple(int(SUN1[j] * (1 - f) + SUN2[j] * f) for j in range(3))
        sd.line([(0, y), (2 * R, y)], fill=col + (255,))
    for k in range(7):
        yy = int(R + 30 + k * 34 + (tg * 12) % 34); hh = 4 + k * 2
        sd.rectangle((0, yy, 2 * R, yy + hh), fill=(0, 0, 0, 0))
    m = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    m = Image.composite(m, Image.new("L", m.size, 0), sunim.split()[3])
    im.paste(sunim, (cx - R, cy - R), m)

def floor(im, tg):
    d = ImageDraw.Draw(im)
    d.rectangle((0, HZ, W, H), fill=(18, 6, 36))
    vx = W / 2
    for k in range(-20, 21):
        x_bottom = vx + k * 160
        d.line([(vx + k * 18, HZ), (x_bottom, H)], fill=MAG, width=2)
    off = (tg * 0.6) % 1
    for k in range(14):
        z = (k + off)
        y = HZ + (H - HZ) * (z / 14) ** 2.2
        d.line([(0, y), (W, y)], fill=CYAN if k % 3 == 0 else MAG, width=2)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, HZ - 6, W, HZ + 6), fill=MAG + (200,))
    g = g.filter(ImageFilter.GaussianBlur(10)); im.paste(g, (0, 0), g)

def backdrop(tg):
    im = SKY.copy()
    sun(im, tg)
    floor(im, tg)
    return im

def chrome_num(im, n, x, y, p):
    f = ant(int(420 * (0.85 + 0.15 * p)))
    txt = str(n)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).text((x, y), txt, font=f, fill=255, anchor="mm")
    bb = mask.getbbox()
    if not bb: return
    grad = Image.new("RGB", im.size)
    gd = ImageDraw.Draw(grad)
    for yy in range(bb[1], bb[3]):
        fz = (yy - bb[1]) / max(1, bb[3] - bb[1])
        col = (int(255 - 60 * fz), int(240 - 200 * fz), int(255 - 40 * fz)) if fz < 0.5 else (int(120 + 100 * fz), int(60 + 120 * (fz - .5)), 255)
        gd.line([(bb[0], yy), (bb[2], yy)], fill=col)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 10, y + 12), txt, font=f, fill=(0, 0, 0, 140), anchor="mm")
    im.paste(sh, (0, 0), sh)
    im.paste(grad, (0, 0), mask)
    ImageDraw.Draw(im).text((x, y), txt, font=f, fill=None, anchor="mm", stroke_width=4, stroke_fill=WHITE)

def left(im, i, s, t, first):
    p = 1 if first else ease(t / 0.5)
    chrome_num(im, i + 1, 330, 380 - int(60 * (1 - p)), p)
    d = ImageDraw.Draw(im)
    f, lines = wrap(s["title"], arc, 64, 620, lines=2)
    for k, ln in enumerate(lines):
        d.text((330, 690 + k * 78), ln, font=f, fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=SKY1)
    d.text((330, 130), f"FIX {i + 1} / 4", font=arc(40), fill=CYAN, anchor="mm")

def card(im, s, t, first):
    x0, y0, x1, y1 = 760, 150, 1860, 860
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle((x0, y0, x1, y1), 30, fill=GLASS + (215,), outline=CYAN + (255,), width=3)
    im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    rows = s["lines"]; n = len(rows)
    t0 = -10 if first else 0.6; per = 0.55
    step_h = min(150, (y1 - y0 - 80) / n)
    for k, r in enumerate(rows):
        q = ease((t - t0 - k * per) / 0.35)
        if q <= 0: continue
        y = y0 + 60 + k * step_h + step_h / 2 - 20
        size = int(46 * (0.6 + 0.4 * q))
        f = fit(r, dmb, size, x1 - x0 - 200)
        col = tuple(int(WHITE[j] * q + GLASS[j] * (1 - q)) for j in range(3))
        d.ellipse((x0 + 50, y - 26, x0 + 102, y + 26), fill=MAG)
        d.text((x0 + 76, y), str(k + 1), font=arc(30), fill=WHITE, anchor="mm")
        d.text((x0 + 130, y), r, font=f, fill=col, anchor="lm")
        if k == s["key"]:
            up = ease((t - t0 - n * per) / 0.5)
            if up > 0:
                w = tl(r, f) * up
                d.rectangle((x0 + 130, y + 34, x0 + 130 + w, y + 42), fill=CYAN)

def marquee(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    y0 = 960
    d.rectangle((0, y0, W, y0 + 80), fill=(10, 4, 22))
    d.line([(0, y0), (W, y0)], fill=MAG, width=3); d.line([(0, y0 + 80), (W, y0 + 80)], fill=MAG, width=3)
    txt = ("   CONNECTED   ///" if ok else f"   {SYM}   ///")
    f = arc(40); w = tl(txt, f)
    off = (tg * 160) % w
    x = -off
    while x < W:
        d.text((x, y0 + 40), txt, font=f, fill=CYAN if ok else WHITE, anchor="lm"); x += w

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = "WHY IT WORKS: " + txt
    f = fit(s, dmb, 36, 1040)
    d.rounded_rectangle((760, 880, 760 + int(1100 * p), 940), 30, fill=MAG)
    if p > 0.7: d.text((790, 910), s, font=f, fill=WHITE, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg)
    first = i == 0
    left(im, i, s, t, first)
    card(im, s, t, first)
    why(im, s["why"], t, max(0.6 if first else 1.3, D * 0.55))
    marquee(im, tg)
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 150), "TRY THEM IN THIS ORDER", font=arc(70), fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=SKY1)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        x = 120 + k * 430; y = 300
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((x, y + int(40 * (1 - p)), x + 390, y + 420 + int(40 * (1 - p))), 26, fill=GLASS + (220,), outline=CYAN + (255,), width=3)
        im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
        d.text((x + 195, y + 120), str(k + 1), font=ant(150), fill=MAG, anchor="mm")
        f, lines = wrap(s["title"], dmb, 38, 340, lines=3)
        for j, ln in enumerate(lines):
            d.text((x + 195, y + 260 + j * 48), ln, font=f, fill=WHITE, anchor="mm")
    marquee(im, tg, ok=t > 1.0)
    p = ease((t - 1.3) / 0.5)
    if p > 0:
        d.text((W / 2, 880), OUTRO["tip"], font=dmb(36), fill=tuple(int(c * p) for c in WHITE), anchor="mm")
    return im

def thumb():
    TW, TH = 1280, 720
    global W, H, HZ, SKY
    sv = (W, H, HZ, SKY)
    W, H, HZ = TW, TH, 400; SKY = sky(TW, TH)
    im = SKY.copy(); sun(im, 0, cx=980, cy=390, R=220); floor(im, 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 420, 110), 35, fill=MAG); d.text((235, 75), "XBOX CONTROLLER", font=arc(32), fill=WHITE, anchor="mm")
    d.text((50, 220), "WON'T", font=arc(130), fill=WHITE, anchor="lm", stroke_width=5, stroke_fill=SKY1)
    d.text((50, 360), "CONNECT", font=arc(130), fill=CYAN, anchor="lm", stroke_width=5, stroke_fill=SKY1)
    d.text((50, 490), "TO PC?", font=arc(110), fill=SUN1, anchor="lm", stroke_width=5, stroke_fill=SKY1)
    d.rounded_rectangle((50, 590, 640, 680), 45, fill=WHITE); d.text((345, 635), "USB + BLUETOOTH FIX", font=arc(42), fill=SKY1, anchor="mm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)
    W, H, HZ, SKY = sv

def bed_synth(tt):
    prog = (110.0, 87.31, 130.81, 98.0)
    bar = 2.0; idx = (tt // bar).astype(int) % 4
    f = np.array(prog)[idx]
    saw = sum(np.sin(2 * np.pi * f * h * tt) / h for h in range(1, 6)) * 0.25
    ph = tt % 0.25
    arp = np.sin(2 * np.pi * f * 4 * (1 + ((tt // 0.25).astype(int) % 3) * 0.25) * tt) * np.exp(-ph * 14) * 0.25
    kick = np.sin(2 * np.pi * 55 * (tt % 0.5)) * np.exp(-(tt % 0.5) * 16) * 0.5
    return saw + arp + kick

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_synth, -34)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
