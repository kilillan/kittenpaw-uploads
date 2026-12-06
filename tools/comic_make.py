"""Pop comic theme (Chrome 'Aw, Snap!' / STATUS_ACCESS_VIOLATION). English.
Usage: comic_make.py
Look: sunny yellow halftone background, thick black ink outlines, cyan + magenta flats, Archivo Black for captions and
Comic Relief for body text. Layout: COMIC STRIP. The error is a big jagged speech bubble TOP-LEFT ('Aw, Snap!' plus the code).
Each fix fills a row of up to 4 panels that POP in one after another (scale overshoot), each panel holding one step; the key
panel gets a starburst 'zap' behind it. Caption box with the fix title sits top-right. Light motion: halftone drift, wobble.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "chrome_awsnap_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def arc(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
def com(s): return font(GF + "/comicrelief/ComicRelief-Bold.ttf", s) if os.path.exists(GF + "/comicrelief/ComicRelief-Bold.ttf") else font(GF + "/comicrelief/ComicRelief-Regular.ttf", s)

YEL = (255, 216, 64); INK = (20, 20, 24); CYAN = (60, 200, 240); MAG = (240, 70, 150); WHITE = (255, 255, 255)

CODE = "STATUS_ACCESS_VIOLATION"
VOICE, SPEED = "am_michael", 1.03
STEPS = [
    dict(title="Reload and close extra tabs", panels=["Click Reload", "Close tabs you don't need", "Quit Chrome fully and reopen"], key=1,
         why="Too many heavy tabs can run Chrome out of memory",
         say="Chrome showing aw snap, or status access violation? Fix one, reload the page, close the tabs you don't need, then quit Chrome fully and reopen it. Too many heavy tabs can run it out of memory."),
    dict(title="Test without extensions", panels=["Open an Incognito window", "Page works there?", "Menu > Extensions > Manage", "Turn them off one by one"], key=3,
         why="A broken extension is a top cause of crashes",
         say="If it keeps crashing, open the page in an incognito window. If it works there, an extension is the culprit. Go to Extensions, Manage extensions, and turn them off one at a time."),
    dict(title="Update Chrome", panels=["Menu > Help", "About Google Chrome", "Let it update, then Relaunch"], key=2,
         why="Crash bugs are fixed in new versions",
         say="Next, update Chrome. Open the menu, Help, About Google Chrome. It updates on its own. Then click Relaunch."),
    dict(title="Clear cache, then try a new profile", panels=["Ctrl + Shift + Delete", "Cached images and files", "Clear data", "Still crashing? Add a new profile"], key=2,
         why="Damaged cache or profile data can crash pages",
         say="Last, press control shift delete, clear cached images and files. If it still crashes, add a new Chrome profile. Damaged profile data can crash every page."),
]
OUTRO = dict(tip="Edge shows the same codes. The same fixes work there",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def halftone_bg(W, H, tg=0.0):
    im = Image.new("RGB", (W, H), YEL); d = ImageDraw.Draw(im)
    off = (tg * 10) % 32
    for y in range(-32, H + 32, 32):
        for x in range(-32, W + 32, 32):
            xx = x + (16 if (y // 32) % 2 else 0) + off
            r = 3 + 3 * (x / W)
            d.ellipse((xx - r, y - r, xx + r, y + r), fill=(244, 196, 40))
    return im
BGS = [halftone_bg(W, H, k * 0.4) for k in range(8)]

def jag_bubble(d, cx, cy, rw, rh, n, col, wob):
    pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi
        r = 1.0 if k % 2 == 0 else 0.8
        r += 0.03 * math.sin(wob + k)
        pts.append((cx + rw * r * math.cos(a), cy + rh * r * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=8)

def bubble(im, tg):
    d = ImageDraw.Draw(im)
    jag_bubble(d, 370, 190, 330, 170, 14, WHITE, tg * 3)
    d.text((370, 150), "Aw, Snap!", font=arc(78), fill=MAG, anchor="mm", stroke_width=4, stroke_fill=INK)
    d.text((370, 240), CODE, font=fit(CODE, arc, 34, 470), fill=INK, anchor="mm")

def caption(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.5)
    x0, y0 = 780, 70
    w = 1080
    yo = int(-120 * (1 - min(1, p)))
    d.rectangle((x0 + 12, y0 + 12 + yo, x0 + w + 12, y0 + 200 + yo), fill=INK)
    d.rectangle((x0, y0 + yo, x0 + w, y0 + 200 + yo), fill=CYAN, outline=INK, width=8)
    d.text((x0 + 40, y0 + 55 + yo), f"FIX #{i + 1}", font=arc(40), fill=INK, anchor="lm")
    d.text((x0 + 40, y0 + 135 + yo), s["title"], font=fit(s["title"], arc, 64, w - 80), fill=WHITE, anchor="lm", stroke_width=4, stroke_fill=INK)

def starburst(d, cx, cy, r, tg):
    pts = []
    for k in range(32):
        a = k / 32 * 2 * math.pi + tg * 0.5
        rr = r * (1.0 if k % 2 == 0 else 0.7)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=MAG, outline=INK)

def panels(im, s, t, tg, first):
    ps = s["panels"]; n = len(ps)
    gap = 36; pw = (W - 120 - gap * (n - 1)) / n; ph = 440
    y0 = 380
    t0 = -10 if first else 0.7; per = 0.6
    for k, txt in enumerate(ps):
        q = (t - t0 - k * per) / 0.4
        if q <= 0: continue
        sc = back(min(1, q)) if q < 1 else 1
        x0 = 60 + k * (pw + gap)
        cw, ch = pw * sc, ph * sc
        cx, cy = x0 + pw / 2, y0 + ph / 2
        iskey = k == s["key"]
        kp = ease((t - t0 - n * per) / 0.4) if iskey else 0
        pan_im = Image.new("RGBA", (int(pw) + 40, ph + 40), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan_im)
        if kp > 0:
            starburst(pd, pw / 2 + 20, ph / 2 + 20, (pw / 2 + 10) * kp, tg)
        pd.rectangle((32, 32, pw + 12, ph + 12), fill=INK)
        pd.rectangle((20, 20, pw, ph), fill=WHITE, outline=INK, width=8)
        pd.ellipse((40, 40, 110, 110), fill=CYAN if not iskey else MAG, outline=INK, width=5)
        pd.text((75, 75), str(k + 1), font=arc(40), fill=INK, anchor="mm")
        f, lines = wrap(txt, com, 50, pw - 80, lines=3)
        for j, ln in enumerate(lines):
            pd.text((pw / 2 + 10, ph / 2 + 50 + (j - (len(lines) - 1) / 2) * 62), ln, font=f, fill=INK, anchor="mm")
        rot = (-1.5 + k) * 0.8 * (1 if k % 2 else -1)
        pan_im = pan_im.rotate(rot, expand=True, resample=Image.BICUBIC)
        if sc != 1: pan_im = pan_im.resize((max(1, int(pan_im.width * sc)), max(1, int(pan_im.height * sc))), Image.BICUBIC)
        im.paste(pan_im, (int(cx - pan_im.width / 2), int(cy - pan_im.height / 2)), pan_im)

def why(im, txt, t, start, pre="WHY? "):
    p = ease((t - start) / 0.4)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, com, 40, 1600)
    w = tl(s, f) + 80
    x0 = W / 2 - w / 2
    yo = int(60 * (1 - p))
    d.rectangle((x0 + 10, 900 + 10 + yo, x0 + w + 10, 1000 + 10 + yo), fill=INK)
    d.rectangle((x0, 900 + yo, x0 + w, 1000 + yo), fill=WHITE, outline=INK, width=6)
    d.text((W / 2, 950 + yo), s, font=f, fill=INK, anchor="mm")

def step_draw(i, s, t, D, tg):
    im = BGS[int(tg * 6) % 8].copy()
    first = i == 0
    bubble(im, tg)
    caption(im, i, s, t, first)
    panels(im, s, t, tg, first)
    why(im, s["why"], t, max(0.6 if first else 1.6, D * 0.6))
    return im

def outro_draw(t, D, tg):
    im = BGS[int(tg * 6) % 8].copy()
    bubble(im, tg)
    d = ImageDraw.Draw(im)
    d.rectangle((792, 82, 1872, 282), fill=INK); d.rectangle((780, 70, 1860, 270), fill=MAG, outline=INK, width=8)
    d.text((1320, 170), "TRY IN THIS ORDER", font=arc(64), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=INK)
    fake = dict(panels=[s["title"] for s in STEPS], key=-1)
    panels(im, fake, t + 0.0, tg, False)
    why(im, OUTRO["tip"], t, 1.6, pre="")
    return im

def thumb():
    TW, TH = 1280, 720
    im = halftone_bg(TW, TH); d = ImageDraw.Draw(im)
    jag_bubble(d, 420, 260, 400, 220, 16, WHITE, 0.5)
    d.text((420, 220), "Aw, Snap!", font=arc(110), fill=MAG, anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((420, 330), "CHROME CRASH?", font=arc(48), fill=INK, anchor="mm")
    d.rectangle((62, 532, 712, 642), fill=INK); d.rectangle((50, 520, 700, 630), fill=CYAN, outline=INK, width=8)
    d.text((375, 575), "4 FIXES THAT WORK", font=arc(52), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=INK)
    d.rectangle((842, 112, 1242, 572), fill=INK); d.rectangle((830, 100, 1230, 560), fill=WHITE, outline=INK, width=8)
    d.text((1030, 230), "STATUS_", font=arc(54), fill=INK, anchor="mm")
    d.text((1030, 300), "ACCESS_", font=arc(54), fill=INK, anchor="mm")
    d.text((1030, 370), "VIOLATION", font=arc(54), fill=MAG, anchor="mm")
    d.text((1030, 470), "Chrome + Edge", font=com(40), fill=INK, anchor="mm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_bounce(tt):
    notes = (392.0, 523.25, 659.25, 523.25, 440.0, 587.33, 698.46, 587.33)
    st = 0.25; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    pl = np.sin(2 * np.pi * f * tt) * np.exp(-on * 14) * 0.3
    bass = np.sin(2 * np.pi * np.array((98.0, 110.0, 87.31, 98.0))[(tt // 1.0).astype(int) % 4] * tt) * np.exp(-(tt % 0.5) * 6) * 0.5
    return pl + bass

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_bounce, -33)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
