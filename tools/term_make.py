"""Green-phosphor terminal theme (Discord 'Update Failed' loop). English.
Usage: term_make.py
Look: near-black CRT with phosphor green text, scanlines, soft bloom and slight barrel vignette, magenta warning accent;
Anonymous Pro (mono) throughout plus Fira Sans Black for big step titles.
Layout: LEFT vertical tab strip (fix 1-4, current tab lit). Center: terminal window where each action is TYPED as a command-like
line with a blinking block cursor (typewriter), key line gets an inverted highlight bar that zooms slightly.
Error sits TOP-RIGHT as a blinking magenta 'UPDATE FAILED' stamp with a retry counter that spins.
Light motion: scanline roll, flicker, slow zoom.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "discord_updatefailed_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)
def monor(s): return font(GF + "/anonymouspro/AnonymousPro-Regular.ttf", s)
def blk(s): return font(GF + "/firasans/FiraSans-Black.ttf", s)

BLACK = (6, 12, 8); GRN = (90, 255, 140); GDIM = (40, 120, 70); MAG = (255, 70, 170); PAPER = (12, 24, 16)

CODE = "UPDATE FAILED"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Quit fully, run as admin", rows=["Ctrl + Shift + Esc  (Task Manager)", "Discord > End task", "Right-click Discord", "Run as administrator"], key=3,
         why="admin rights let the updater replace its own files",
         say="Here's the first fix. Open Task Manager with control, shift, escape, end every Discord task, then right-click Discord and choose Run as administrator. Admin rights let the updater replace its own files."),
    dict(title="Let it past your antivirus", rows=["Open your antivirus or Windows Security", "Allow Discord / add an exclusion", "or pause protection for a minute", "Open Discord, then turn it back on"], key=1,
         why="scanners can block the new update file",
         say="Next, your antivirus. Some scanners block Discord's new update file. Allow Discord, or pause protection for a minute, launch Discord, then switch protection back on."),
    dict(title="Delete both Discord folders", rows=["Win + R  >  %appdata%", "delete the 'discord' folder", "Win + R  >  %localappdata%", "delete the 'Discord' folder"], key=3,
         why="clears the broken update cache",
         say="Still looping? Press windows R, type percent app data, and delete the discord folder. Then do the same with percent local app data. That wipes the broken update cache. You'll just sign in again."),
    dict(title="Reinstall from the official site", rows=["Browser  >  discord.com/download", "Download for Windows", "Run DiscordSetup.exe", "Sign in again"], key=1,
         why="a clean installer skips the stuck updater",
         say="Finally, download a fresh installer from discord dot com, and run it. A clean install skips the stuck updater completely."),
]
HOOK = "Discord stuck on update failed? "
OUTRO = dict(tip="your servers and messages live online, so nothing is lost",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def crt(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .5) / H) ** 2)
    arr = np.zeros((H, W, 3), np.float32) + np.array(BLACK, np.float32)
    arr += (np.exp(-r * 2.5) * 18)[..., None] * np.array([0.3, 1.0, 0.5])
    arr *= (1 - (r ** 2) * 0.9)[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = crt(int(W * 1.06), int(H * 1.06))
SCAN = Image.new("RGBA", (W, H + 8), (0, 0, 0, 0))
_sd = ImageDraw.Draw(SCAN)
for y in range(0, H + 8, 4): _sd.line([(0, y), (W, y)], fill=(0, 0, 0, 70), width=2)

def post(im, tg):
    off = int(tg * 24) % 4
    im.paste(SCAN.crop((0, off, W, off + H)), (0, 0), SCAN.crop((0, off, W, off + H)))
    # bloom
    b = im.filter(ImageFilter.GaussianBlur(8))
    im = Image.blend(im, Image.eval(b, lambda v: min(255, int(v * 1.25))), 0.22)
    fl = 1 + 0.02 * math.sin(tg * 37)
    return Image.eval(im, lambda v: min(255, int(v * fl)))

def tabs(im, cur):
    d = ImageDraw.Draw(im)
    for k in range(4):
        y = 170 + k * 190
        on = k == cur; done = k < cur
        d.rectangle((40, y, 180, y + 160), fill=GRN if on else PAPER, outline=GRN if (on or done) else GDIM, width=3)
        d.text((110, y + 60), f"{k + 1}", font=mono(80), fill=BLACK if on else (GRN if done else GDIM), anchor="mm")
        d.text((110, y + 130), "DONE" if done else "FIX", font=mono(26), fill=BLACK if on else (GRN if done else GDIM), anchor="mm")

def stamp(im, tg, t, ok=False):
    d = ImageDraw.Draw(im)
    x1, y0 = 1880, 25
    txt = "UPDATED" if ok else CODE
    col = GRN if ok else MAG
    w = tl(txt, mono(56)) + 60
    pulse = 0.5 + 0.5 * math.sin(tg * 6)
    bgc = tuple(int(c * (0.25 + 0.35 * pulse)) for c in col) if not ok else PAPER
    d.rectangle((x1 - w, y0, x1, y0 + 90), outline=col, width=4, fill=bgc)
    d.text((x1 - w / 2, y0 + 45), txt, font=mono(56), fill=(255, 220, 240) if not ok else col, anchor="mm")
    if not ok:
        n = 3 + int(tg / 2)
        d.text((x1 - w - 30, y0 + 45), f"retrying in {5 - int(tg) % 5}s ... attempt {n}", font=monor(28), fill=GDIM, anchor="rm")

def term(im, i, s, t, D, first):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 240, 170, 1880, 930
    d.rectangle((x0, y0, x1, y1), fill=PAPER, outline=GDIM, width=3)
    d.rectangle((x0, y0, x1, y0 + 50), fill=GDIM)
    d.text((x0 + 20, y0 + 25), f"kittenpaw@fix:~/discord  [{i + 1}/4]", font=mono(28), fill=BLACK, anchor="lm")
    p = 1 if first else ease(t / 0.4)
    title = s["title"]
    nch = len(title) if first else max(0, int(len(title) * min(1, t / 0.6)))
    d.text((x0 + 40, y0 + 130), "# " + title[:nch], font=blk(70), fill=GRN, anchor="lm")
    rows = s["rows"]; n = len(rows)
    t0 = -10 if first else 0.8
    per = 0.55
    for k, r in enumerate(rows):
        st = t0 + k * per
        q = (t - st) / (per * 0.85)
        if q <= 0: break
        nc = len(r) if q >= 1 else max(1, int(len(r) * q))
        y = y0 + 260 + k * 100
        iskey = k == s["key"]
        kp = ease((t - t0 - n * per) / 0.4) if iskey else 0
        if kp > 0:
            z = 6 * kp
            d.rectangle((x0 + 30 - z, y - 38 - z, x1 - 30 + z, y + 38 + z), fill=GRN)
        col = BLACK if kp > 0.4 else GRN
        d.text((x0 + 50, y), ">", font=mono(48), fill=MAG if kp <= 0.4 else BLACK, anchor="lm")
        d.text((x0 + 100, y), r[:nc], font=fit(r, mono, 50, x1 - x0 - 200), fill=col, anchor="lm")
        if q < 1 or (k == n - 1 and int(t * 2.5) % 2 == 0 and kp == 0):
            cx = x0 + 100 + tl(r[:nc], fit(r, mono, 50, x1 - x0 - 200)) + 8
            d.rectangle((cx, y - 24, cx + 26, y + 24), fill=GRN)
    return t0 + n * per

def why(im, txt, t, start):
    q = (t - start) / 1.0
    if q <= 0: return
    d = ImageDraw.Draw(im)
    s = "// why: " + txt
    nc = len(s) if q >= 1 else int(len(s) * q)
    d.text((280, 1000), s[:nc], font=fit(s, mono, 40, 1560), fill=GDIM if q < 1 else (150, 230, 170), anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.1)
    first = i == 0
    tabs(im, i)
    stamp(im, tg, t)
    td = term(im, i, s, t, D, first)
    why(im, s["why"], t, max(0.5 if first else 1.0, min(D * 0.5, td + 0.2)))
    return post(im, tg)

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.1)
    tabs(im, 4)
    stamp(im, tg, t, ok=t > 0.8)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 240, 170, 1880, 930
    d.rectangle((x0, y0, x1, y1), fill=PAPER, outline=GDIM, width=3)
    d.text((x0 + 40, y0 + 100), "$ ./fix --in-order", font=mono(60), fill=GRN, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.3)
        if p <= 0: continue
        y = y0 + 240 + k * 120
        d.text((x0 + 60, y), f"[{'OK' if p >= 1 else '..'}]", font=mono(52), fill=GRN if p >= 1 else GDIM, anchor="lm")
        d.text((x0 + 260, y), f"{k + 1}. {s['title']}", font=mono(52), fill=GRN, anchor="lm")
    why(im, OUTRO["tip"], t, 1.4)
    return post(im, tg)

def thumb():
    TW, TH = 1280, 720
    im = crt(TW, TH); d = ImageDraw.Draw(im)
    d.rectangle((50, 40, 360, 110), fill=GRN); d.text((205, 75), "DISCORD", font=mono(50), fill=BLACK, anchor="mm")
    d.text((50, 230), "UPDATE", font=blk(170), fill=GRN, anchor="lm")
    d.text((50, 400), "FAILED", font=blk(170), fill=MAG, anchor="lm")
    d.text((650, 400), "LOOP?", font=blk(110), fill=GRN, anchor="lm")
    d.rectangle((50, 520, 820, 610), outline=GRN, width=5)
    d.text((80, 565), "> 4 fixes that work", font=mono(60), fill=GRN, anchor="lm")
    d.text((50, 670), "%appdata% + %localappdata% reset", font=mono(40), fill=GDIM, anchor="lm")
    for y in range(0, TH, 4): d.line([(0, y), (TW, y)], fill=(0, 0, 0), width=1)
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_tick(tt):
    beat = 0.5; ph = tt % beat
    tick = np.random.default_rng(0).normal(0, 1, len(tt)) * np.exp(-ph * 60) * 0.15
    chords = (110.0, 130.81, 98.0, 123.47)
    f = np.array(chords)[(tt // 4.0).astype(int) % 4]
    pad = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * 0.3
    kick = np.sin(2 * np.pi * 60 * (tt % 1.0)) * np.exp(-(tt % 1.0) * 14) * 0.5
    return pad + tick + kick

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_tick, -33)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
