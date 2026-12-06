"""Aurora glass theme (Face ID not working on iPhone). English.
Usage: aurora_make.py
Look: midnight navy with soft drifting aurora blobs (teal, violet, rose), frosted-glass cards with a thin light rim,
DM Sans + Montserrat Black. Layout: CAROUSEL. Four fix cards in a horizontal row; the current card slides to the center and
scales up while the neighbours peek in, dimmed, at the edges. Inside the active card the steps appear one by one with a
checkmark tick. Symptom pill TOP-CENTER ('Face ID not working') beside a dotted scan ring that sweeps (no face drawing).
Light motion: aurora drift, scan sweep, carousel slide.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_faceid_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
DM = GF + "/dmsans/DMSans[opsz,wght].ttf"; MS = GF + "/montserrat/Montserrat[wght].ttf"
def dmb(s): return font(DM, s, 700)
def dmm(s): return font(DM, s, 500)
def msb(s): return font(MS, s, 900)

NIGHT = (8, 12, 34); TEAL = (40, 220, 200); VIO = (150, 100, 255); ROSE = (255, 110, 170); WHITE = (244, 246, 255); DIM = (150, 160, 200)

SYM = "Face ID not working"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Update iOS", lines=["Settings › General", "Software Update", "Install any update, then restart"],
         why="Face ID bugs are often fixed in iOS updates",
         say="Face ID not working on your iPhone? Start with an update. Settings, General, Software Update. Install anything waiting, because Apple often fixes Face ID bugs this way."),
    dict(title="Check Face ID settings", lines=["Settings › Face ID & Passcode", "Turn on iPhone Unlock and the apps you use", "Turn on Face ID with a Mask if you wear one"],
         why="A feature switched off looks like a broken sensor",
         say="Next, open Settings, Face ID and Passcode. Make sure iPhone Unlock and your apps are switched on, and turn on Face ID with a Mask if you wear one."),
    dict(title="Clear the camera, show your face", lines=["Remove anything covering the top of the screen", "Wipe the TrueDepth camera with a soft cloth", "Eyes, nose and mouth fully visible"],
         why="The TrueDepth camera needs a clear view",
         say="Then look at the top of the screen. Remove a case or screen protector covering the camera, wipe it with a soft cloth, and keep your eyes, nose and mouth visible."),
    dict(title="Reset Face ID and set it up again", lines=["Settings › Face ID & Passcode", "Reset Face ID", "Set Up Face ID, then restart"],
         why="A fresh scan replaces an outdated face map",
         say="Still failing? Reset it. In Face ID and Passcode, choose Reset Face ID, then set it up again and restart. A fresh scan often fixes it."),
]
OUTRO = dict(tip="If it says Face ID is not available after all this, contact Apple Support",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080
BLOBS = [(0.2, 0.3, TEAL, 0.0), (0.75, 0.25, VIO, 1.3), (0.55, 0.85, ROSE, 2.1), (0.1, 0.9, VIO, 3.0)]

def aurora(tg, W=W, H=H):
    sw, sh = W // 8, H // 8
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    arr = np.zeros((sh, sw, 3), np.float32) + np.array(NIGHT, np.float32)
    for (bx, by, col, ph) in BLOBS:
        cx = (bx + 0.08 * math.sin(tg * 0.3 + ph)) * sw; cy = (by + 0.06 * math.cos(tg * 0.25 + ph)) * sh
        r2 = ((xx - cx) / (sw * 0.35)) ** 2 + ((yy - cy) / (sh * 0.4)) ** 2
        arr += np.exp(-r2)[..., None] * np.array(col, np.float32) * 0.55
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return im

def glass(im, box, alpha=110, rim=WHITE):
    x0, y0, x1, y1 = [int(v) for v in box]
    if x1 <= x0 or y1 <= y0: return
    reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(18))
    m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, reg.width - 1, reg.height - 1), 36, fill=255)
    tint = Image.new("RGB", reg.size, (14, 16, 48))
    reg = Image.blend(reg, tint, min(0.75, alpha / 250))
    im.paste(reg, (x0, y0), m)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), 36, outline=rim, width=2)

def scanring(d, cx, cy, r, tg):
    for k in range(36):
        a = k / 36 * 2 * math.pi
        sweep = (math.sin(a - tg * 3) + 1) / 2
        rr = 4 + 4 * sweep
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        c = tuple(int(TEAL[j] * sweep + DIM[j] * (1 - sweep)) for j in range(3))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)

def pill(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    f = msb(44); txt = "Face ID working again" if ok else SYM
    w = tl(txt, f) + 180
    x0 = W / 2 - w / 2
    glass(im, (x0, 36, x0 + w, 136), 140, TEAL if ok else ROSE)
    d = ImageDraw.Draw(im)
    scanring(d, x0 + 70, 86, 30, tg)
    d.text((x0 + 125, 86), txt, font=f, fill=WHITE, anchor="lm")

def cards(im, cur, t, first, tg):
    pos = cur if first else (cur - 1) + ease(t / 0.7) if cur > 0 else cur
    for k, s in enumerate(STEPS):
        rel = k - pos
        scale = 1.0 - min(1, abs(rel)) * 0.32
        cw, ch = 900 * scale, 640 * scale
        cx = W / 2 + rel * 1020
        cy = 560
        if cx + cw / 2 < -50 or cx - cw / 2 > W + 50: continue
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        active = abs(rel) < 0.5
        glass(im, box, 150 if active else 70, VIO if active else (90, 90, 140))
        d = ImageDraw.Draw(im)
        a = 1 - min(1, abs(rel)) * 0.55
        col = tuple(int(WHITE[j] * a + NIGHT[j] * (1 - a)) for j in range(3))
        d.text((box[0] + 50 * scale, box[1] + 70 * scale), f"FIX {k + 1}", font=msb(int(36 * scale)), fill=TEAL if active else col, anchor="lm")
        d.text((box[0] + 50 * scale, box[1] + 150 * scale), s["title"], font=fit(s["title"], msb, int(56 * scale), cw - 100 * scale), fill=col, anchor="lm")
        if active:
            t0 = -10 if first else 0.9
            for j, ln in enumerate(s["lines"]):
                q = ease((t - t0 - j * 0.6) / 0.35)
                if q <= 0: continue
                y = box[1] + 270 + j * 105
                x = box[0] + 60 + int(40 * (1 - q))
                d.ellipse((x, y - 26, x + 52, y + 26), outline=TEAL, width=4)
                check(d, x + 26, y, 30, ease((t - t0 - j * 0.6 - 0.25) / 0.3) if not first else 1, TEAL, 6)
                d.text((x + 80, y), ln, font=fit(ln, dmb, 40, cw - 200), fill=tuple(int(WHITE[c] * q + NIGHT[c] * (1 - q)) for c in range(3)), anchor="lm")

def why(im, txt, t, start, pre="Why it works: "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, dmb, 38, 1500)
    w = tl(s, f) + 80
    glass(im, (W / 2 - w / 2, 935, W / 2 + w / 2, 1025), int(120 * p), TEAL)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 980), s, font=f, fill=tuple(int(WHITE[j] * p) for j in range(3)), anchor="mm")

def dots(im, cur):
    d = ImageDraw.Draw(im)
    for k in range(4):
        x = W / 2 - 90 + k * 60
        d.ellipse((x - 10, 895 - 10, x + 10, 895 + 10), fill=TEAL if k == cur else (80, 90, 130))

def step_draw(i, s, t, D, tg):
    im = aurora(tg)
    first = i == 0
    pill(im, tg)
    cards(im, i, t, first, tg)
    dots(im, i)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = aurora(tg)
    pill(im, tg, ok=t > 0.8)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        x0 = 90 + k * 445; y0 = 260 + int(40 * (1 - p))
        glass(im, (x0, y0, x0 + 410, y0 + 520), 130, VIO)
        d = ImageDraw.Draw(im)
        d.text((x0 + 205, y0 + 130), str(k + 1), font=msb(130), fill=TEAL, anchor="mm")
        f, lines = wrap(s["title"], dmb, 40, 350, lines=3)
        for j, ln in enumerate(lines):
            d.text((x0 + 205, y0 + 300 + j * 52), ln, font=f, fill=WHITE, anchor="mm")
    why(im, OUTRO["tip"], t, 1.3, pre="")
    return im

def thumb():
    TW, TH = 1280, 720
    im = aurora(2.0, TW, TH); d = ImageDraw.Draw(im)
    scanring(d, 1090, 380, 170, 0.6)
    d.line([(970, 260), (1210, 500)], fill=ROSE, width=18)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=TEAL); d.text((190, 75), "iPhone", font=msb(44), fill=NIGHT, anchor="mm")
    d.text((50, 240), "FACE ID", font=msb(150), fill=WHITE, anchor="lm")
    d.text((50, 390), "NOT WORKING?", font=msb(82), fill=ROSE, anchor="lm")
    d.rounded_rectangle((50, 490, 600, 580), 45, fill=WHITE); d.text((325, 535), "4 FIXES, IN ORDER", font=msb(46), fill=NIGHT, anchor="mm")
    d.text((50, 660), "Update, settings, camera, reset", font=dmb(40), fill=WHITE, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_glass(tt):
    notes = (523.25, 659.25, 783.99, 987.77, 880.0, 783.99, 659.25, 587.33)
    st = 0.6; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    bell = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-on * 3.5) * 0.25
    pad = (np.sin(2 * np.pi * 130.81 * tt) + np.sin(2 * np.pi * 196.0 * tt) * 0.7 + np.sin(2 * np.pi * 164.81 * tt) * 0.5) * 0.18
    return bell + pad

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_glass, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
