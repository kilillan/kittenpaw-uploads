"""Soft daylight phone theme (iPhone stuck on the Apple logo). English.
Usage: applelogo_make.py
Look: LIGHT background (warm white to pale sky gradient with soft floating rings), coral + cobalt accents, DM Sans.
Layout: centered-left phone mock (generic, no logos) whose screen shows the current state (frozen spinner, recovery
'computer + cable' icon, progress bar); its side buttons light up in the exact press order with numbered bubbles.
Right column: step title in a pill + instruction lines that fade/slide in. Symptom banner across the TOP with the problem text.
Bottom: horizontal 4-dot stepper that fills like a progress line. Light motion: phone gently bobbing and slow zoom.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_applelogo_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
DM = GF + "/dmsans/DMSans[opsz,wght].ttf"
def blk(s): return font(DM, s, 900)
def bld(s): return font(DM, s, 700)
def med(s): return font(DM, s, 500)

SKY = (226, 238, 252); WARM = (255, 250, 244); INK = (24, 32, 54); CORAL = (255, 110, 86); COBALT = (40, 92, 230)
DIM = (110, 120, 140); SHELL = (40, 44, 56); GLASS = (10, 12, 18); GREEN = (40, 180, 110)

CODE = "STUCK ON THE APPLE LOGO"
VOICE, SPEED = "am_michael", 1.0
# screen: frozen | recovery | update
STEPS = [
    dict(title="Force restart", screen="frozen", presses=["up", "down", "side"],
         lines=["Press and release Volume Up", "Press and release Volume Down", "Hold the Side button until the logo shows"],
         why="Cuts power to a frozen boot so it starts clean",
         say="Fix one, force restart. Press and quickly release volume up, then volume down, then hold the side button until the logo appears. On most phones that clears a frozen boot."),
    dict(title="Connect to a computer", screen="frozen", presses=[],
         lines=["Mac: open Finder", "Windows: open the Apple Devices app", "Plug the iPhone in with a cable"],
         why="Your computer can reinstall iOS for you",
         say="Still stuck? Plug the iPhone into a computer. On a Mac, open Finder. On Windows, open the Apple Devices app. Your computer can reinstall iOS for you."),
    dict(title="Enter recovery mode", screen="recovery", presses=["up", "down", "side"],
         lines=["Same button order: Up, Down, Side", "Keep holding Side past the logo", "Let go at the computer + cable screen"],
         why="Recovery mode lets the computer repair iOS",
         say="Now do the same button order, but keep holding the side button even when the logo shows. Let go when you see a computer and a cable on the screen."),
    dict(title="Choose Update, not Restore", screen="update", presses=[],
         lines=["On the computer, pick Update", "iOS is reinstalled, your data stays", "Over 15 minutes? Repeat step 3"],
         why="Update keeps your data. Restore erases it",
         say="On the computer, choose Update, not Restore. It reinstalls iOS and keeps your data. If it takes more than fifteen minutes and the phone leaves recovery mode, repeat step three."),
]
HOOK = "iPhone stuck on the Apple logo? "
OUTRO = dict(tip="Restore erases the iPhone. Use it only with a backup",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def daylight(W, H, seed=2):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H * 0.7 + xx / W * 0.3)[..., None]
    arr = np.array(WARM, np.float32) * (1 - t) + np.array(SKY, np.float32) * t
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(seed)
    for k in range(9):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(80, 340)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(40, 92, 230, 22), width=3)
    return im
BG = daylight(int(W * 1.08), int(H * 1.08))

PH = dict(x=420, y=600, w=360, h=740)

def phone(im, tg, screen, presses, t, D):
    d = ImageDraw.Draw(im)
    bob = 8 * math.sin(tg * 1.4)
    cx, cy, w, h = PH["x"], PH["y"] + bob, PH["w"], PH["h"]
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 16, y0 + 26, x1 + 16, y1 + 26), 64, fill=(30, 40, 80, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im)
    # buttons: left side up/down, right side side
    seq = {"up": (x0 - 10, y0 + 170, 120), "down": (x0 - 10, y0 + 300, 120), "side": (x1 + 10, y0 + 220, 160)}
    active = None; order = {}
    if presses:
        for k, b in enumerate(presses): order[b] = k + 1
        per = 1.1; st = 0.6
        ph = (t - st) % (per * len(presses) + 0.8) if t > st else -1
        if ph >= 0 and ph < per * len(presses): active = presses[int(ph // per)]
    for b, (bx, by, bl) in seq.items():
        on = b == active
        col = CORAL if on else SHELL
        ww = 18 if on else 12
        d.rounded_rectangle((bx - ww / 2, by, bx + ww / 2, by + bl), 6, fill=col)
        if b in order:
            lx = bx - 70 if b != "side" else bx + 70
            r = 34 if on else 28
            d.ellipse((lx - r, by + bl / 2 - r, lx + r, by + bl / 2 + r), fill=CORAL if on else COBALT)
            d.text((lx, by + bl / 2), str(order[b]), font=blk(36), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((x0, y0, x1, y1), 64, fill=SHELL)
    d.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), 52, fill=GLASS)
    d.rounded_rectangle((cx - 60, y0 + 34, cx + 60, y0 + 70), 18, fill=(0, 0, 0))
    if screen == "frozen":
        # generic glowing dot (no logo) + frozen spinner
        g = 0.5 + 0.5 * math.sin(tg * 2)
        d.ellipse((cx - 34, cy - 90, cx + 34, cy - 22), fill=(int(200 + 40 * g),) * 3)
        for k in range(8):
            a = k * math.pi / 4
            c = int(70 + 20 * k)
            d.line([(cx + 30 * math.cos(a), cy + 90 + 30 * math.sin(a)), (cx + 52 * math.cos(a), cy + 90 + 52 * math.sin(a))], fill=(c, c, c), width=8)
        d.text((cx, cy + 190), "frozen...", font=med(28), fill=(130, 130, 140), anchor="mm")
    elif screen == "recovery":
        p = ease((t - 4.0) / 0.6) if presses else 1
        if p <= 0:
            d.ellipse((cx - 34, cy - 60, cx + 34, cy + 8), fill=(230, 230, 230))
        else:
            # laptop + cable icon
            a = int(255 * p)
            d.rounded_rectangle((cx - 90, cy - 120, cx + 90, cy - 10), 10, outline=(a, a, a), width=8)
            d.rectangle((cx - 120, cy - 10, cx + 120, cy + 8), fill=(a, a, a))
            d.line([(cx, cy + 8), (cx, cy + 90)], fill=(a, a, a), width=8)
            d.rounded_rectangle((cx - 22, cy + 90, cx + 22, cy + 140), 8, outline=(a, a, a), width=8)
            d.text((cx, cy + 210), "recovery mode", font=med(28), fill=(170, 170, 180), anchor="mm")
    else:
        p = min(1, max(0, t / max(1, D - 1)))
        d.text((cx, cy - 60), "Updating iOS", font=bld(36), fill=(240, 240, 245), anchor="mm")
        d.rounded_rectangle((cx - 120, cy, cx + 120, cy + 16), 8, fill=(60, 64, 76))
        d.rounded_rectangle((cx - 120, cy, cx - 120 + 240 * (0.08 + 0.9 * p), cy + 16), 8, fill=GREEN)
        d.text((cx, cy + 80), "data kept", font=med(28), fill=GREEN, anchor="mm")

def banner(im, tg):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 40, 1860, 140
    pr = 2 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    d.rounded_rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), 50, outline=CORAL, width=3)
    d.rounded_rectangle((x0, y0, x1, y1), 46, fill=INK)
    d.text((x0 + 50, (y0 + y1) / 2), "iPhone", font=bld(40), fill=(180, 196, 255), anchor="lm")
    d.text((x0 + 220, (y0 + y1) / 2), CODE, font=blk(58), fill=(255, 255, 255), anchor="lm")
    d.text((x1 - 50, (y0 + y1) / 2), "no data loss", font=bld(36), fill=CORAL, anchor="rm")

def rightcol(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    x0 = 860
    p = 1 if first else ease(t / 0.45)
    d.rounded_rectangle((x0, 220, x0 + 200, 290), 35, fill=COBALT)
    d.text((x0 + 100, 255), f"FIX {i + 1}", font=blk(40), fill=(255, 255, 255), anchor="mm")
    d.text((x0 + int(60 * (1 - p)), 360), s["title"], font=fit(s["title"], blk, 84, 1000), fill=INK, anchor="lm")
    for k, ln in enumerate(s["lines"]):
        st = -10 if first else 0.5 + k * 0.7
        q = ease((t - st) / 0.45)
        if q <= 0: continue
        y = 480 + k * 105; x = x0 + int(50 * (1 - q))
        c = tuple(int(v * q + 250 * (1 - q)) for v in INK)
        d.ellipse((x, y - 22, x + 44, y + 22), fill=CORAL)
        d.text((x + 22, y), str(k + 1), font=blk(28), fill=(255, 255, 255), anchor="mm")
        d.text((x + 70, y), ln, font=fit(ln, bld, 46, 950), fill=c, anchor="lm")

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    y = 805
    d.rounded_rectangle((860, y, 860 + int(1000 * p), y + 76), 38, fill=(255, 236, 228))
    if p > 0.6:
        d.text((895, y + 38), txt, font=fit(txt, bld, 36, 930), fill=CORAL, anchor="lm")

def stepper(im, cur, frac):
    d = ImageDraw.Draw(im)
    xs = [960 + k * 270 for k in range(4)]; y = 980
    d.line([(xs[0], y), (xs[-1], y)], fill=(200, 210, 230), width=8)
    fill_to = xs[0] + (xs[-1] - xs[0]) * min(1, (cur + frac) / 3)
    d.line([(xs[0], y), (fill_to, y)], fill=COBALT, width=8)
    for k, x in enumerate(xs):
        done = k < cur or cur >= 4
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=COBALT if k <= cur else (255, 255, 255), outline=COBALT, width=5)
        if done: check(d, x, y, 24, 1.0, (255, 255, 255), 6)
        else: d.text((x, y), str(k + 1), font=blk(26), fill=(255, 255, 255) if k == cur else COBALT, anchor="mm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.15, dy=0.1)
    first = i == 0
    banner(im, tg)
    phone(im, tg, s["screen"], s["presses"], t, D)
    rightcol(im, i, s, t, first)
    why(im, s["why"], t, max(0.6 if first else 1.2, D * 0.55))
    stepper(im, i, min(1, t / D) * 0 if i == 3 else min(1, t / D) * 0)
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.15, dy=0.1)
    banner(im, tg)
    phone(im, tg, "update", [], 10, 10)
    d = ImageDraw.Draw(im)
    d.text((860, 270), "The order that works", font=blk(72), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 390 + k * 100; x = 860 + int(60 * (1 - p))
        d.ellipse((x, y - 30, x + 60, y + 30), fill=COBALT); check(d, x + 30, y, 26, ease((t - 0.5 - k * 0.3) / 0.4), (255, 255, 255), 6)
        d.text((x + 90, y), s["title"], font=bld(50), fill=INK, anchor="lm")
    why(im, OUTRO["tip"], t, 1.4)
    stepper(im, 4, 0)
    return im

def thumb():
    TW, TH = 1280, 720
    im = daylight(TW, TH, seed=9); d = ImageDraw.Draw(im)
    # phone mock right
    cx, cy, w, h = 1020, 380, 300, 600
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 54, fill=SHELL)
    d.rounded_rectangle((cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 12), 44, fill=GLASS)
    d.ellipse((cx - 34, cy - 70, cx + 34, cy - 2), fill=(240, 240, 240))
    d.rounded_rectangle((cx - 100, cy + 80, cx + 100, cy + 96), 8, fill=(60, 64, 76))
    d.rounded_rectangle((cx - 100, cy + 80, cx - 40, cy + 96), 8, fill=CORAL)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=COBALT); d.text((190, 75), "iPhone", font=blk(48), fill=(255, 255, 255), anchor="mm")
    d.text((50, 210), "STUCK ON", font=blk(120), fill=INK, anchor="lm")
    d.text((50, 340), "APPLE LOGO?", font=fit("APPLE LOGO?", blk, 120, 800), fill=CORAL, anchor="lm")
    d.rounded_rectangle((50, 460, 680, 560), 50, fill=INK)
    d.text((365, 510), "FIX WITHOUT DATA LOSS", font=fit("FIX WITHOUT DATA LOSS", blk, 50, 580), fill=(255, 255, 255), anchor="mm")
    d.text((50, 640), "Force restart + recovery mode Update", font=bld(40), fill=DIM, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_marimba, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
