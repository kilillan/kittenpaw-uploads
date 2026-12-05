"""Soft daylight split-screen theme (wireless earbud problems, e.g. one AirPod not working).
Usage: earbud_make.py
Look: pale lilac-white gradient with slowly drifting blurred colour blobs, rounded cards, Roboto (variable) type.
Layout: split screen. Left = 'symptom' stage: two generic earbud shapes; the silent one has a muted ring that turns to
animated sound waves once the fix ticks. Right = fix card that slides in from the right, menu path as an iOS-like
settings list (rows fade in one by one, key row gets a pulsing indigo ring and a zoom). Symptom pill top-centre,
progress dots under the stage, 'why' line under the card.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

O = f"{B}/one_airpod_EN"; os.makedirs(O, exist_ok=True)
def rob(s, w=700): return font(f"{GF}/roboto/Roboto[wdth,wght].ttf", s, w)

BG0 = (246, 244, 252); BG1 = (232, 236, 250); INK = (30, 27, 46); SUB = (110, 106, 130); IND = (88, 86, 214)
TEAL = (40, 180, 130); CORAL = (240, 96, 96); CARD = (255, 255, 255); LINE = (226, 224, 236)

SYMPTOM = "One AirPod not working: no sound on left or right"
VOICE, SPEED = "am_michael", 1.05
STEPS = [
    dict(title="Charge both for 30 seconds", short="Charge", rows=["Put both AirPods in the case", "Close the lid, wait 30 seconds", "Open the lid next to your iPhone", "Check both show as charging"], key=3,
         why="A flat bud can't connect, even if the other one works",
         say="Put both buds in the case, close the lid for thirty seconds, then open it next to your iPhone. Both should show as charging. A flat bud simply can't connect."),
    dict(title="Test the silent one on its own", short="Test alone", rows=["Silent AirPod in your ear", "Other AirPod in the case", "Close the lid", "Play some audio"], key=3,
         why="It shows whether the bud or the pairing is the problem",
         say="Next, test the silent one alone. Wear it, leave the other in the closed case, and play some audio."),
    dict(title="Center the audio balance", short="Balance", rows=["Settings", "Accessibility", "Audio & Visual", "Balance: middle"], key=3,
         why="A shifted slider can make one side almost silent",
         say="If one side is only quieter, open Settings, Accessibility, Audio and Visual, and center the Balance slider. Check the speaker mesh for wax too."),
    dict(title="Forget and reset your AirPods", short="Reset", rows=["Settings", "Bluetooth", "Info button", "Forget This Device"], key=3,
         why="A reset rebuilds the link between both buds and the case",
         say="Still nothing? In Bluetooth settings, tap the info button, Forget This Device, then reset. On AirPods Pro 3 or AirPods 4, double tap the front of the case three times as the light changes, until it flashes amber, then white. Older models: hold the back button for about fifteen seconds."),
]
HOOK = "Only one AirPod playing? Fix one."
OUTRO = dict(tip="Reconnect, then test both buds before you put them away",
             say="Which step brought your AirPod back? Let me know below.")

W, H = 1920, 1080

def soft(W, H, seed=1):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = (yy / H)[..., None]
    base = np.array(BG0, np.float32) * (1 - g) + np.array(BG1, np.float32) * g
    return Image.fromarray(base.clip(0, 255).astype(np.uint8))

BASE = soft(W, H)
BLOBS = [((180, 170, 255), 0.18, 0.3, 0.9), ((150, 230, 210), 0.75, 0.75, 1.3), ((255, 190, 200), 0.85, 0.15, 0.7)]
_glow_cache = {}
def blobs(tg):
    key = int(tg * 6)
    if key in _glow_cache: return _glow_cache[key]
    tq = key / 6
    g = Image.new("RGB", (W // 8, H // 8), (0, 0, 0)); gd = ImageDraw.Draw(g)
    for col, bx, by, sp in BLOBS:
        x = (bx + 0.05 * math.sin(tq * 0.3 * sp)) * W / 8; y = (by + 0.05 * math.cos(tq * 0.25 * sp)) * H / 8; r = 40
        gd.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int((255 - c) * 0.35) for c in col))
    g = g.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    im = Image.fromarray(np.clip(np.array(BASE).astype(np.int16) - np.array(g).astype(np.int16), 0, 255).astype(np.uint8))
    _glow_cache.clear(); _glow_cache[key] = im
    return im

def shadow_card(im, box, r=36, fill=CARD, a=255):
    x0, y0, x1, y1 = [int(v) for v in box]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14), r, fill=(60, 50, 120, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), r, fill=fill)

def bud(d, cx, cy, s, flip=False):
    # generic earbud: round head + stem
    sx = -1 if flip else 1
    d.rounded_rectangle((cx + sx * s * .05 - s * .09, cy + s * .1, cx + sx * s * .05 + s * .09, cy + s * .78), int(s * .09), fill=CARD, outline=(200, 198, 214), width=4)
    d.ellipse((cx - s * .32, cy - s * .32, cx + s * .32, cy + s * .32), fill=CARD, outline=(200, 198, 214), width=4)
    d.ellipse((cx - s * .12 + sx * s * .08, cy - s * .12, cx + s * .12 + sx * s * .08, cy + s * .12), fill=(60, 60, 70))

def waves(d, cx, cy, s, tg, col, right=True):
    for q in range(3):
        ph = (tg * 0.8 + q / 3) % 1; rr = s * (0.45 + ph * 0.45)
        c = tuple(int(col[j] * (1 - ph) + BG0[j] * ph) for j in range(3))
        a0, a1 = (-40, 40) if right else (140, 220)
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a0, a1, fill=c, width=6)

def stage(im, tg, fixed_p, idx, n=4, cta=False):
    shadow_card(im, (70, 200, 830, 900))
    d = ImageDraw.Draw(im)
    lx, rx, cy, s = 330, 610, 470, 220
    bud(d, lx, cy, s, flip=True); bud(d, rx, cy, s)
    waves(d, lx, cy, s, tg, TEAL, right=False)
    if fixed_p < 1:
        pr = 1 + 0.08 * math.sin(tg * 6)
        r = s * .48 * pr; c = CORAL
        d.arc((rx - r, cy - r, rx + r, cy + r), 0, 360, fill=c, width=6)
        ix, iy = rx + s * .62, cy - s * .2
        d.ellipse((ix - 34, iy - 34, ix + 34, iy + 34), fill=CORAL)
        d.line([(ix - 14, iy - 14), (ix + 14, iy + 14)], fill=CARD, width=7); d.line([(ix - 14, iy + 14), (ix + 14, iy - 14)], fill=CARD, width=7)
    if fixed_p > 0:
        waves(d, rx, cy, s * (0.6 + 0.4 * fixed_p), tg, TEAL)
    d.text((lx, 790), "Left", font=rob(34, 600), fill=SUB, anchor="mm"); d.text((rx, 790), "Right", font=rob(34, 600), fill=SUB, anchor="mm")
    for k in range(n):
        x = 450 - (n - 1) * 30 + k * 60; col = TEAL if (k < idx or cta) else (IND if k == idx else LINE)
        r = 14 if k == idx and not cta else 10
        d.ellipse((x - r, 850 - r, x + r, 850 + r), fill=col)

def pill(im):
    d = ImageDraw.Draw(im)
    f = fit(SYMPTOM, lambda s: rob(s, 700), 40, 1500)
    w = tl(SYMPTOM, f) + 130
    x0 = (W - w) / 2
    d.rounded_rectangle((x0, 60, x0 + w, 140), 40, fill=INK)
    d.ellipse((x0 + 30, 82, x0 + 66, 118), fill=CORAL)
    d.line([(x0 + 40, 92), (x0 + 56, 108)], fill=INK, width=5); d.line([(x0 + 40, 108), (x0 + 56, 92)], fill=INK, width=5)
    d.text((x0 + 90, 100), SYMPTOM, font=f, fill=CARD, anchor="lm")

def card(im, i, s, t, first):
    p = 1 if first else back(t / 0.5)
    ox = int(900 * (1 - p))
    x0, y0, x1, y1 = 900 + ox, 200, 1850 + ox, 900
    shadow_card(im, (x0, y0, x1, y1))
    d = ImageDraw.Draw(im)
    d.ellipse((x0 + 50, y0 + 46, x0 + 140, y0 + 136), fill=IND)
    d.text((x0 + 95, y0 + 91), str(i + 1), font=rob(56, 800), fill=CARD, anchor="mm")
    f, ll = wrap(s["title"], lambda z: rob(z, 800), 52, 720, 2)
    yy = y0 + 91 - (len(ll) - 1) * 30
    for l in ll: d.text((x0 + 170, yy), l, font=f, fill=INK, anchor="lm"); yy += 60
    # settings list
    rows = s["rows"]; ly = y0 + 200; rh = 96
    t0 = -2.0 if first else 0.55
    for k, r in enumerate(rows):
        st = t0 + k * 0.45; q = ease((t - st) / 0.35)
        if q <= 0: continue
        yk = ly + k * rh + int(20 * (1 - q))
        iskey = k == s["key"]; t_done = t0 + len(rows) * 0.45
        kp = ease((t - t_done) / 0.4) if iskey else 0
        z = 1 + 0.05 * kp
        cx0, cx1 = x0 + 50 - 10 * kp, x1 - 50 + 10 * kp
        fillc = tuple(int(CARD[j] * (1 - kp) + (238, 237, 255)[j] * kp) for j in range(3))
        d.rounded_rectangle((cx0, yk, cx1, yk + rh - 14), 22, fill=fillc, outline=LINE if not iskey else IND, width=2 if not iskey else 4)
        if kp > 0:
            pr = 6 + 4 * (0.5 + 0.5 * math.sin(t * 6))
            d.rounded_rectangle((cx0 - pr, yk - pr, cx1 + pr, yk + rh - 14 + pr), 26, outline=(180, 178, 250), width=3)
        col = tuple(int(c * q + 255 * (1 - q)) for c in INK)
        d.ellipse((cx0 + 26, yk + 26, cx0 + 56, yk + 56), fill=IND if iskey else (196, 194, 214))
        d.text((cx0 + 80, yk + (rh - 14) / 2), r, font=fit(r, lambda z_: rob(z_, 600 if not iskey else 800), int(38 * z), cx1 - cx0 - 170), fill=col, anchor="lm")
        if not iskey:
            d.text((cx1 - 30, yk + (rh - 14) / 2), "›", font=rob(44, 500), fill=(170, 168, 190), anchor="rm")
        else:
            tq = ease((t - t_done - 0.3) / 0.4)
            if tq > 0:
                bx = cx1 - 52; by = yk + (rh - 14) / 2
                d.ellipse((bx - 26, by - 26, bx + 26, by + 26), fill=TEAL); check(d, bx, by, 26, tq, CARD, 6)
    return t0 + len(rows) * 0.45 + 0.7

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    col = tuple(int(c * p + BG1[j] * (1 - p)) for j, c in enumerate(INK))
    d.text((W // 2, 990), "Why: " + txt, font=fit("Why: " + txt, lambda s: rob(s, 600), 40, 1700), fill=col, anchor="mm")

def step_draw(i, s, t, D, tg):
    im = blobs(tg).copy()
    first = i == 0
    pill(im)
    td = card(im, i, s, t, first)
    fp = 0.0 if i < 3 else 0.0
    stage(im, tg, ease((t - td) / 0.6) if i == len(STEPS) - 1 else 0.0, i)
    why(im, s["why"], t, max(0.3 if first else 1.0, min(D * 0.5, td)))
    return im

def outro_draw(t, D, tg):
    im = blobs(tg).copy()
    pill(im)
    stage(im, tg, 1.0, 4, cta=True)
    x0, y0 = 900, 200
    shadow_card(im, (x0, y0, 1850, 900))
    d = ImageDraw.Draw(im)
    d.text((x0 + 60, y0 + 80), "Quick recap", font=rob(56, 800), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = y0 + 180 + k * 120
        d.ellipse((x0 + 60, y, x0 + 130, y + 70), fill=TEAL); check(d, x0 + 95, y + 35, 34, min(1, p * 1.3), CARD, 7)
        d.text((x0 + 160 + int(30 * (1 - p)), y + 35), s["title"], font=fit(s["title"], lambda z: rob(z, 700), 44, 700), fill=INK, anchor="lm")
    why(im, OUTRO["tip"], t, 1.0)
    return im

def thumb():
    TW, TH = 1280, 720
    im = soft(TW, TH); d = ImageDraw.Draw(im)
    g = Image.new("RGB", (TW, TH), (0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse((780, 60, 1260, 540), fill=(60, 40, 90)); g = g.filter(ImageFilter.GaussianBlur(80))
    im = Image.fromarray(np.clip(np.array(im).astype(np.int16) - np.array(g).astype(np.int16) // 3, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 50, 470, 120), 35, fill=INK)
    d.text((260, 86), "AirPods fix", font=rob(44, 800), fill=CARD, anchor="mm")
    d.text((50, 250), "ONE AIRPOD", font=fit("ONE AIRPOD", lambda s: rob(s, 900), 150, 760), fill=INK, anchor="lm")
    d.text((50, 400), "NOT WORKING?", font=fit("NOT WORKING?", lambda s: rob(s, 900), 120, 760), fill=CORAL, anchor="lm")
    d.text((54, 520), "Left or right, no sound", font=rob(54, 600), fill=SUB, anchor="lm")
    lx, rx, cy, s = 990, 1150, 300, 200
    bud(d, lx, cy, s, flip=True); bud(d, rx, cy, s)
    waves(d, lx, cy, s, 0.3, TEAL, right=False)
    r = s * .48; d.arc((rx - r, cy - r, rx + r, cy + r), 0, 360, fill=CORAL, width=8)
    st = Image.new("RGBA", (430, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 426, 126), 60, fill=TEAL)
    sd.text((215, 66), "4 FIXES", font=rob(80, 900), fill=CARD, anchor="mm")
    st = st.rotate(-6, expand=True, resample=Image.BICUBIC); im.paste(st, (800, 540), st)
    im.save(f"{O}/one_airpod_EN_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + " " + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 0.9)); drawers.append(outro_draw)
    out, tot, marks = render(O, "one_airpod_EN", W, H, parts, drawers, bed_airy, -30)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
