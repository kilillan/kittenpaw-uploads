"""Swiss poster theme (VALORANT VAN 1067, TPM 2.0 / Secure Boot). English.
Usage: swiss_make.py
Look: off-white paper, black grotesk type, a single hot-red accent, strict 12-column grid lines, halftone dot block;
Archivo Black + Roboto. Layout: giant step number TOP-LEFT, title set big beneath it, menu path as a ruled vertical list
on the right half; the error code runs VERTICALLY up the right edge in red. Motion: a red bar WIPES across to reveal each
title, list rows reveal with a mask wipe, key row inverts (black bar, white text); slow drift of the halftone block.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "valorant_van1067_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def arc(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
RB = GF + "/roboto/Roboto[wdth,wght].ttf"
def rob(s): return font(RB, s, 500)
def robb(s): return font(RB, s, 800)

PAPER = (242, 238, 228); BLACK = (18, 18, 18); RED = (232, 40, 48); GREY = (170, 166, 156)

CODE = "VAN 1067"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Restart the PC first", rows=["Start > Power > Restart", "Not Shut down", "Vanguard must load at boot"], key=0,
         why="Vanguard only starts when Windows boots",
         say="Valorant error van one zero six seven? First, restart the PC. Use Restart, not Shut down. Vanguard only loads while Windows boots, so a fresh restart often clears it."),
    dict(title="Turn on Secure Boot and TPM 2.0", rows=["Check: Win + R > msinfo32", "Secure Boot State should be On", "Check: Win + R > tpm.msc", "If off: enable both in BIOS / UEFI"], key=3,
         why="On Windows 11, Vanguard needs both switched on",
         say="On Windows 11, Vanguard needs Secure Boot and TPM two point oh. Check them in msinfo32 and tpm dot msc. If either is off, enable them in your BIOS, usually under Security or Boot, then save and restart."),
    dict(title="Set the vgc service to Automatic", rows=["Win + R > services.msc", "Double-click vgc", "Startup type: Automatic", "Start > OK, then restart"], key=2,
         why="If vgc is disabled, Vanguard can't run",
         say="Next, press windows R, type services dot msc, and open v g c. Set startup type to Automatic, start it, then restart. If that service is disabled, Vanguard can't run."),
    dict(title="Reinstall Riot Vanguard", rows=["Settings > Apps > Installed apps", "Riot Vanguard > Uninstall", "Restart the PC", "Open Riot Client to reinstall"], key=1,
         why="A fresh install replaces a broken driver",
         say="Still stuck? Uninstall Riot Vanguard from Settings, Apps, restart, then open the Riot Client. It reinstalls Vanguard fresh. Restart once more before you play."),
]
OUTRO = dict(tip="BIOS menus differ by motherboard",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def paper(W, H, seed=2):
    rng = np.random.default_rng(seed)
    arr = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32) + rng.normal(0, 2.0, (H, W))[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(13):
        x = 60 + k * (W - 120) / 12
        d.line([(x, 0), (x, H)], fill=(226, 221, 208), width=1)
    return im
BG = paper(int(W * 1.04), int(H * 1.04))

def halftone(im, tg):
    d = ImageDraw.Draw(im)
    ox = 1220 + 20 * math.sin(tg * 0.4); oy = 60
    for r in range(10):
        for c in range(14):
            x = ox + c * 26; y = oy + r * 26
            rad = 2 + 9 * (c / 14) * (1 - r / 12)
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=BLACK)

def vertical_code(im, tg):
    txt = f"VALORANT  {CODE}"
    f = arc(80)
    w = int(tl(txt, f)) + 40
    s = Image.new("RGBA", (w, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
    sd.rectangle((0, 0, w, 120), fill=RED)
    sd.text((20, 60), txt, font=f, fill=PAPER, anchor="lm")
    s = s.rotate(90, expand=True)
    im.paste(s, (W - 130, int((H - s.height) / 2)), s)

def wipe_text(im, xy, txt, f, col, p, anchor="lm"):
    if p <= 0: return
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).text(xy, txt, font=f, fill=col + (255,), anchor=anchor)
    bb = layer.getbbox()
    if not bb: return
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle((bb[0], bb[1], bb[0] + (bb[2] - bb[0]) * p, bb[3]), fill=255)
    im.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", im.size, 0), m))
    if p < 1:
        ImageDraw.Draw(im).rectangle((bb[0] + (bb[2] - bb[0]) * p - 14, bb[1] - 8, bb[0] + (bb[2] - bb[0]) * p + 14, bb[3] + 8), fill=RED)

def left(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else ease(t / 0.6)
    d.text((80, 250), f"{i + 1:02d}", font=arc(300), fill=BLACK, anchor="ls")
    d.rectangle((80, 290, 80 + 520 * p, 310), fill=RED)
    f, lines = wrap(s["title"], arc, 72, 760, lines=3)
    for k, ln in enumerate(lines):
        wipe_text(im, (80, 400 + k * 92), ln, f, BLACK, 1 if first else ease((t - 0.2 - k * 0.15) / 0.5))
    d.text((80, 200 + 650), "FIX", font=robb(30), fill=GREY, anchor="lm")
    for k in range(4):
        d.rectangle((150 + k * 50, 838, 186 + k * 50, 862), fill=RED if k == i else (BLACK if k < i else GREY))

def rows(im, s, t, first):
    d = ImageDraw.Draw(im)
    x0, x1 = 960, 1720
    rs = s["rows"]; n = len(rs)
    t0 = -10 if first else 0.8; per = 0.5
    d.line([(x0, 330), (x1, 330)], fill=BLACK, width=4)
    for k, r in enumerate(rs):
        y = 330 + k * 120
        q = ease((t - t0 - k * per) / 0.35)
        iskey = k == s["key"]
        kp = ease((t - t0 - n * per) / 0.4) if iskey else 0
        if kp > 0:
            d.rectangle((x0, y + 4, x0 + (x1 - x0) * kp, y + 116), fill=BLACK)
        d.line([(x0, y + 120), (x0 + (x1 - x0) * q, y + 120)], fill=BLACK, width=2)
        d.text((x0 + 10, y + 60), f"{k + 1}", font=arc(40), fill=RED, anchor="lm")
        if q > 0:
            wipe_text(im, (x0 + 80, y + 60), r, fit(r, robb, 44, x1 - x0 - 110), PAPER if kp > 0.5 else BLACK, q)

def why(im, txt, t, start, pre="WHY  "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    d.rectangle((960, 900, 960 + 760 * p, 1000), fill=RED)
    if p > 0.8:
        d.text((990, 950), pre + txt, font=fit(pre + txt, robb, 34, 710), fill=PAPER, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.03, dx=0.1, dy=0.0)
    first = i == 0
    halftone(im, tg)
    left(im, i, s, t, first)
    rows(im, s, t, first)
    vertical_code(im, tg)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.03, dx=0.1, dy=0.0)
    halftone(im, tg)
    d = ImageDraw.Draw(im)
    d.text((80, 200), "IN THIS ORDER", font=arc(110), fill=BLACK, anchor="ls")
    d.rectangle((80, 240, 900, 258), fill=RED)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        y = 330 + k * 140
        d.text((80, y + 60), f"{k + 1:02d}", font=arc(80), fill=RED, anchor="lm")
        wipe_text(im, (260, y + 60), s["title"], arc(56), BLACK, p)
    vertical_code(im, tg)
    why(im, OUTRO["tip"], t, 1.3, pre="NOTE  ")
    return im

def thumb():
    TW, TH = 1280, 720
    im = paper(TW, TH, seed=5); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 30, TH), fill=RED)
    d.text((70, 110), "VALORANT", font=arc(80), fill=BLACK, anchor="lm")
    d.text((60, 330), "VAN", font=arc(220), fill=RED, anchor="lm")
    d.text((60, 530), "1067", font=arc(220), fill=BLACK, anchor="lm")
    d.rectangle((720, 380, 1230, 470), fill=BLACK); d.text((975, 425), "TPM 2.0 + SECURE BOOT", font=robb(40), fill=PAPER, anchor="mm")
    d.rectangle((720, 490, 1230, 580), fill=RED); d.text((975, 535), "4 FIXES THAT WORK", font=arc(40), fill=PAPER, anchor="mm")
    for r in range(8):
        for c in range(10):
            x = 900 + c * 30; y = 80 + r * 30; rad = 3 + 10 * (c / 10) * (1 - r / 10)
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=BLACK)
    d.text((70, 660), "Windows 11 PC fix", font=robb(40), fill=GREY, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_drone, -34)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
