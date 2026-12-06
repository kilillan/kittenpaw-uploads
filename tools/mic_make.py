"""Sunset studio theme (Windows 11 microphone not working). English.
Usage: mic_make.py
Look: warm sunset gradient (tangerine to rose to deep plum) with soft concentric sound-wave rings, white frosted cards,
Montserrat (variable weights). Layout: BREADCRUMB bar across the top (menu path chips, current one highlighted and zoomed);
center = a mock settings panel card where the relevant toggle slides ON / dropdown opens / slider rises (per step);
symptom sits BOTTOM-LEFT as a 'MIC NOT WORKING' tile with a live input meter that stays flat until the outro.
Step number as a big translucent numeral behind the card. Light motion: rings expand slowly, gradient drifts.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win11_mic_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
MS = GF + "/montserrat/Montserrat[wght].ttf"
def blk(s): return font(MS, s, 900)
def bld(s): return font(MS, s, 700)
def med(s): return font(MS, s, 500)

TANG = (255, 150, 70); ROSE = (236, 82, 120); PLUM = (70, 28, 82); WHITE = (255, 255, 255); INK = (40, 22, 48)
ON = (0, 120, 212); DIM = (140, 120, 150); CARD = (255, 250, 247); OKG = (30, 170, 100)

CODE = "MIC NOT WORKING"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Allow microphone access", path=["Settings", "Privacy & security", "Microphone"], ui="toggles",
         items=["Microphone access", "Let apps access your microphone", "Let desktop apps access your microphone"],
         why="If access is off, every app hears silence",
         say="When your mic isn't working on Windows 11, check privacy first. Settings, Privacy and security, Microphone. Turn on microphone access, and let desktop apps use it too, or every app just hears silence."),
    dict(title="Pick the right input device", path=["Settings", "System", "Sound", "Input"], ui="dropdown",
         items=["Choose a device for speaking or recording"],
         why="Windows may be listening to the wrong mic",
         say="Next, Settings, System, Sound. Under Input, choose the microphone you're actually using. Windows often grabs a webcam or headset mic you forgot about."),
    dict(title="Raise the input volume", path=["Sound", "Input", "your mic", "Input volume"], ui="slider",
         items=["Input volume"],
         why="At zero, the mic is on but silent",
         say="Open that mic's properties and check the input volume. If it sits at zero, the mic is on, but nobody hears you. Talk, and watch the test bar move."),
    dict(title="Update or reinstall the driver", path=["Right-click Start", "Device Manager", "Audio inputs and outputs", "Update driver"], ui="driver",
         items=["Update driver", "Uninstall device, then restart"],
         why="A fresh driver fixes a mic Windows lost track of",
         say="Last, right-click Start, open Device Manager, expand Audio inputs and outputs, and update your mic's driver. Still nothing? Uninstall the device and restart. Windows reinstalls it clean."),
]
HOOK = ""
OUTRO = dict(tip="Also check the app's own mic setting, like Discord or Zoom",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def sunset(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H * 0.75 + xx / W * 0.25)
    a = np.array(TANG, np.float32); b = np.array(ROSE, np.float32); c = np.array(PLUM, np.float32)
    t3 = t[..., None]
    arr = np.where(t3 < 0.5, a * (1 - t3 * 2) + b * (t3 * 2), b * (1 - (t3 - 0.5) * 2) + c * ((t3 - 0.5) * 2))
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = sunset(int(W * 1.08), int(H * 1.08))

def rings(im, tg):
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = 1700, 820
    for k in range(7):
        r = ((tg * 40 + k * 120) % 840) + 40
        a = int(60 * (1 - r / 880))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, a), width=4)

def crumbs(im, s, t, first):
    d = ImageDraw.Draw(im)
    path = s["path"]; n = len(path)
    x = 60; y = 60
    d.rounded_rectangle((40, 40, 1880, 140), 50, fill=None, outline=(255, 255, 255), width=3)
    per = 0.35; t0 = -10 if first else 0.2
    for k, p in enumerate(path):
        q = ease((t - t0 - k * per) / 0.3)
        if q <= 0: break
        cur = k == n - 1
        kp = ease((t - t0 - n * per) / 0.4) if cur else 0
        f = blk(int(40 * (1 + 0.1 * kp))) if cur else bld(38)
        w = tl(p, f) + 56
        yy = y + 40 + int(-20 * (1 - q))
        d.rounded_rectangle((x, yy - 32 - 4 * kp, x + w, yy + 32 + 4 * kp), 32, fill=WHITE if cur and kp > 0.3 else (255, 255, 255))
        if cur and kp > 0.3:
            d.rounded_rectangle((x, yy - 36, x + w, yy + 36), 36, fill=ON)
        d.text((x + 28, yy), p, font=f, fill=WHITE if (cur and kp > 0.3) else INK, anchor="lm")
        x += w + 16
        if k < n - 1:
            d.text((x + 10, yy), "›", font=blk(48), fill=WHITE, anchor="mm"); x += 36

def toggle(d, x, y, p):
    w, h = 96, 48
    col = tuple(int(ON[j] * p + 200 * (1 - p)) for j in range(3))
    d.rounded_rectangle((x, y, x + w, y + h), 24, fill=col if p > 0.05 else CARD, outline=col if p > 0.05 else INK, width=3)
    kx = x + 24 + (w - 48) * p
    d.ellipse((kx - 14, y + 10, kx + 14, y + 38), fill=WHITE if p > 0.05 else INK)

def panel(im, i, s, t, D, first):
    d = ImageDraw.Draw(im)
    num = str(i + 1)
    d.text((1770, 540), num, font=blk(520), fill=(255, 255, 255, 60) if False else (255, 205, 190), anchor="mm")
    x0, y0, x1, y1 = 520, 200, 1640, 860
    p = 1 if first else ease(t / 0.45)
    oy = int(40 * (1 - p))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24 + oy, x1 + 10, y1 + 24 + oy), 36, fill=(60, 10, 40, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(20)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0 + oy, x1, y1 + oy), 36, fill=CARD)
    d.text((x0 + 50, y0 + 70 + oy), f"FIX {i + 1}", font=blk(36), fill=ROSE, anchor="lm")
    d.text((x0 + 50, y0 + 140 + oy), s["title"], font=fit(s["title"], blk, 64, x1 - x0 - 100), fill=INK, anchor="lm")
    d.line([(x0 + 50, y0 + 200 + oy), (x1 - 50, y0 + 200 + oy)], fill=(236, 222, 226), width=3)
    ui = s["ui"]; base = y0 + 260 + oy
    ts = -10 if first else 1.2
    if ui == "toggles":
        for k, it in enumerate(s["items"]):
            y = base + k * 120
            d.rounded_rectangle((x0 + 40, y - 10, x1 - 40, y + 90), 20, fill=(248, 240, 238))
            d.text((x0 + 80, y + 40), it, font=fit(it, bld, 38, 760), fill=INK, anchor="lm")
            q = ease((t - (0.3 if first else ts) - k * 0.6) / 0.35)
            toggle(d, x1 - 180, y + 16, q)
            d.text((x1 - 200, y + 40), "On" if q > 0.5 else "Off", font=bld(30), fill=ON if q > 0.5 else DIM, anchor="rm")
    elif ui == "dropdown":
        d.text((x0 + 80, base + 10), s["items"][0], font=bld(36), fill=INK, anchor="lm")
        opts = ["Webcam microphone", "Headset microphone", "USB microphone"]
        q = ease((t - ts) / 0.4) if not first else 1
        sel = 2 if t > ts + 1.6 else 0
        y = base + 70
        d.rounded_rectangle((x0 + 80, y, x1 - 80, y + 80), 16, fill=WHITE, outline=ON, width=3)
        d.text((x0 + 110, y + 40), opts[sel], font=bld(38), fill=INK, anchor="lm")
        d.text((x1 - 120, y + 40), "v", font=blk(36), fill=DIM, anchor="mm")
        if q > 0 and t < ts + 2.4:
            for k, o in enumerate(opts):
                yy = y + 95 + k * 80 * q
                hl = k == 2 and t > ts + 1.0
                d.rounded_rectangle((x0 + 80, yy, x1 - 80, yy + 72), 12, fill=(220, 236, 252) if hl else (246, 244, 248))
                d.text((x0 + 110, yy + 36), o, font=bld(34), fill=ON if hl else INK, anchor="lm")
        else:
            check(d, x1 - 200, y + 40, 40, ease((t - ts - 2.4) / 0.4), OKG, 8)
    elif ui == "slider":
        d.text((x0 + 80, base + 20), "Input volume", font=bld(40), fill=INK, anchor="lm")
        v = 0 if t < ts else min(1, (t - ts) / 1.6) * 0.75
        sx0, sx1, sy = x0 + 80, x1 - 220, base + 120
        d.rounded_rectangle((sx0, sy - 6, sx1, sy + 6), 6, fill=(220, 210, 216))
        d.rounded_rectangle((sx0, sy - 6, sx0 + (sx1 - sx0) * v, sy + 6), 6, fill=ON)
        kx = sx0 + (sx1 - sx0) * v
        pr = 22 + 4 * math.sin(t * 6)
        d.ellipse((kx - pr, sy - pr, kx + pr, sy + pr), fill=ON, outline=WHITE, width=4)
        d.text((x1 - 100, sy), f"{int(v * 100)}", font=blk(56), fill=ON if v > 0 else ROSE, anchor="mm")
        d.text((x0 + 80, base + 220), "Test your microphone", font=bld(34), fill=INK, anchor="lm")
        for k in range(30):
            lv = (0.5 + 0.5 * math.sin(t * 9 + k * 0.7)) * v
            hh = 8 + 70 * lv
            bx = x0 + 80 + k * 30
            d.rounded_rectangle((bx, base + 340 - hh, bx + 18, base + 340), 4, fill=OKG if v > 0.1 else (220, 210, 216))
    else:
        y = base
        d.text((x0 + 80, y + 10), "v  Audio inputs and outputs", font=bld(38), fill=INK, anchor="lm")
        d.rounded_rectangle((x0 + 120, y + 60, x1 - 80, y + 130), 12, fill=(220, 236, 252))
        d.text((x0 + 150, y + 95), "Microphone (your device)", font=bld(36), fill=INK, anchor="lm")
        q = ease((t - ts) / 0.4) if not first else 1
        if q > 0:
            mx, my = x0 + 560, y + 150
            d.rounded_rectangle((mx, my, mx + 480, my + 60 + 70 * len(s["items"]) * q), 14, fill=WHITE, outline=(220, 210, 216), width=2)
            for k, it in enumerate(s["items"]):
                yy = my + 30 + k * 70 * q
                hl = (k == 0 and t < ts + 2.5) or (k == 1 and t >= ts + 2.5)
                if hl: d.rounded_rectangle((mx + 10, yy - 5, mx + 470, yy + 60), 10, fill=ON)
                d.text((mx + 30, yy + 28), it, font=bld(34), fill=WHITE if hl else INK, anchor="lm")

def symptom(im, tg, fixed=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 40, 900, 760, 1040
    pr = 2 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    col = OKG if fixed else ROSE
    d.rounded_rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), 30, outline=WHITE, width=3)
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=PLUM)
    # mic glyph
    d.rounded_rectangle((x0 + 40, y0 + 25, x0 + 80, y0 + 85), 20, fill=col)
    d.arc((x0 + 28, y0 + 45, x0 + 92, y0 + 105), 0, 180, fill=col, width=6)
    d.line([(x0 + 60, y0 + 105), (x0 + 60, y0 + 120)], fill=col, width=6)
    if not fixed:
        d.line([(x0 + 30, y0 + 25), (x0 + 92, y0 + 115)], fill=WHITE, width=6)
    d.text((x0 + 120, y0 + 45), "MIC WORKING" if fixed else CODE, font=blk(46), fill=WHITE, anchor="lm")
    for k in range(24):
        lv = (0.5 + 0.5 * math.sin(tg * 9 + k)) if fixed else 0.02
        hh = 4 + 34 * lv
        bx = x0 + 120 + k * 24
        d.rounded_rectangle((bx, y0 + 115 - hh, bx + 14, y0 + 115), 3, fill=col)
    if not fixed: d.text((x0 + 120, y0 + 82), "Windows 11", font=med(26), fill=(230, 200, 220), anchor="lm")

def why(im, txt, t, start, pre="Why: "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    x = 820 + int(60 * (1 - p))
    d.rounded_rectangle((x, 920, x + 1060, 1020), 50, fill=WHITE)
    d.text((x + 40, 970), pre + txt, font=fit(pre + txt, bld, 36, 980), fill=ROSE, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=0.1)
    rings(im, tg)
    first = i == 0
    crumbs(im, s, t, first)
    panel(im, i, s, t, D, first)
    symptom(im, tg)
    why(im, s["why"], t, max(0.6 if first else 1.2, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=0.1)
    rings(im, tg)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 520, 200, 1640, 860
    d.rounded_rectangle((x0, y0, x1, y1), 36, fill=CARD)
    d.text((x0 + 50, y0 + 90), "Check in this order", font=blk(60), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = y0 + 210 + k * 130
        toggle(d, x0 + 60, y - 24, p)
        d.text((x0 + 200, y), f"{k + 1}. {s['title']}", font=fit(s['title'], bld, 44, 820), fill=INK, anchor="lm")
    symptom(im, tg, fixed=t > 0.8)
    why(im, OUTRO["tip"], t, 1.3, pre="Tip: ")
    return im

def thumb():
    TW, TH = 1280, 720
    im = sunset(TW, TH); d = ImageDraw.Draw(im, "RGBA")
    for k in range(6):
        r = 90 + k * 80
        d.ellipse((1100 - r, 380 - r, 1100 + r, 380 + r), outline=(255, 255, 255, 70 - k * 10), width=5)
    d = ImageDraw.Draw(im)
    cx, cy = 1100, 360
    d.rounded_rectangle((cx - 70, cy - 150, cx + 70, cy + 60), 70, fill=WHITE)
    d.arc((cx - 120, cy - 60, cx + 120, cy + 140), 0, 180, fill=WHITE, width=16)
    d.line([(cx, cy + 140), (cx, cy + 200)], fill=WHITE, width=16)
    d.line([(cx - 150, cy - 170), (cx + 150, cy + 200)], fill=PLUM, width=22)
    d.rounded_rectangle((50, 40, 420, 110), 35, fill=PLUM); d.text((235, 75), "WINDOWS 11", font=blk(40), fill=WHITE, anchor="mm")
    d.text((50, 230), "MIC NOT", font=blk(124), fill=WHITE, anchor="lm")
    d.text((50, 380), "WORKING?", font=blk(118), fill=PLUM, anchor="lm")
    d.rounded_rectangle((50, 500, 640, 590), 45, fill=WHITE)
    d.text((345, 545), "4 FIXES, IN ORDER", font=blk(48), fill=ROSE, anchor="mm")
    d.text((50, 660), "Privacy access, input device, volume, driver", font=bld(34), fill=WHITE, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_airy, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
