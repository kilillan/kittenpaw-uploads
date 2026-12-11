"""Security-monitor theme (Rainbow Six Siege QB Anti-Cheat Error 49666). English.
Usage: cctv_make.py
Look: a surveillance monitor: cold steel-blue feed with a faint floor-plan line drawing, slow horizontal scan band,
corner brackets, blinking REC dot and a running timecode. Hazard yellow / black barricade stripe runs along the TOP with
the error code inside it (centre), game label at left. White condensed stencil-like type (Anton) + Anonymous Pro for paths.
Layout: full-width 'folder tree' in the middle: each path segment is typed out character by character on its own indented
line with elbow connectors; the key line gets a yellow target bracket that zooms in, and (for the delete step) a red
strike-through. Step number sits BOTTOM-LEFT in a big bracket with the title to its right; why-line types in under it.
Motion: scan band, REC blink, timecode, typewriter path, target-bracket zoom, strike-through, slow push-in.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "r6_error_49666_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ant(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)
def fira(s): return font(GF + "/firasans/FiraSans-Medium.ttf", s)

STEEL = (22, 34, 48); LINE = (58, 86, 110); ICE = (214, 232, 244); HAZ = (250, 204, 20); BLK = (14, 16, 20); RED = (236, 64, 52); GRN = (96, 220, 150)

CODE = "ERROR 49666"
GAME = "RAINBOW SIX SIEGE  ·  QB ANTI-CHEAT"
VOICE, SPEED = "am_michael", 1.14
STEPS = [
    dict(title="Delete the exe inside multiexe", card="Delete the exe|inside multiexe",
         tree=["Steam › Library › right-click Siege › Properties", "Installed Files › Browse", "multiexe", "RainbowSix.exe   (delete this copy only)"], key=3, strike=True,
         why="A stale copy left in multiexe blocks the new one from moving in.",
         say="Rainbow Six Siege, Q B Anti-Cheat error four nine six six six. Fix one. Close Siege, Ubisoft Connect and Steam. In the install folder, open the folder named multi e x e, and delete the Rainbow Six e x e inside. That stale copy blocks the launch."),
    dict(title="Rename the r6s folder", card="Rename the|r6s folder",
         tree=["Win + R", "%localappdata%", "Ubisoft", "r6s   ›   rename to   r6s_old"], key=3, strike=False,
         why="Siege rebuilds this folder with fresh launch settings.",
         say="Still stuck? Press Windows and R, type percent local app data percent, open Ubisoft, and rename the folder r six s to r six s old. Siege builds a clean one on the next start."),
    dict(title="Verify the game files", card="Verify the|game files",
         tree=["Steam › Siege › Properties", "Installed Files › Verify integrity of game files", "Ubisoft Connect › Siege › Properties", "Verify files"], key=1, strike=False,
         why="Rarely the cure alone, but it restores anything missing.",
         say="Then verify the files. In Steam, go to Properties, Installed Files, Verify integrity of game files. It rarely cures this alone, but it restores anything missing."),
    dict(title="Run Ubisoft Support's checks", card="Ubisoft Support's|checks",
         tree=["Steam, Ubisoft Connect and Siege", "all installed on the same drive", "Third-party antivirus", "switch off briefly to test"], key=1, strike=False,
         why="These are the checks Ubisoft Support asks for first.",
         say="Last, Ubisoft Support's checks. Keep Steam, Ubisoft Connect and Siege on one drive, and test once with third party antivirus off."),
]
OUTRO = dict(tip="Switched Ubisoft accounts? The error can return. Repeat fix 1.",
             say="After switching Ubisoft accounts, repeat fix one. Which fix worked for you? Comment below.")

W, H = 1920, 1080

def plan(Wd, Hd):
    im = Image.new("RGB", (Wd, Hd), STEEL); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(11)
    # faint floor-plan: rooms as rectangles with door gaps
    for k in range(26):
        x = int(rng.uniform(0, Wd)); y = int(rng.uniform(0, Hd)); w = int(rng.uniform(160, 520)); h = int(rng.uniform(120, 380))
        d.rectangle((x, y, x + w, y + h), outline=(34, 52, 70), width=3)
        gx = x + int(w * rng.uniform(0.2, 0.7)); d.line([(gx, y), (gx + 60, y)], fill=STEEL, width=5)
        d.arc((gx - 60, y - 60, gx + 60, y + 60), 0, 90, fill=(34, 52, 70), width=2)
    for x in range(0, Wd, 96): d.line([(x, 0), (x, Hd)], fill=(26, 40, 56), width=1)
    for y in range(0, Hd, 96): d.line([(0, y), (Wd, y)], fill=(26, 40, 56), width=1)
    return im
BG = plan(int(W * 1.08), int(H * 1.08))

def hud(im, tg):
    y = int((tg * 150) % (H + 300)) - 150
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle((0, y, W, y + 110), fill=(120, 170, 210, 20)); od.line([(0, y + 110), (W, y + 110)], fill=(160, 200, 230, 70), width=2)
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    # hazard stripe along the top
    d.rectangle((0, 0, W, 132), fill=BLK + (255,))
    off = int(tg * 24) % 80
    for x in range(-200 - off, W + 200, 80):
        d.polygon([(x, 0), (x + 40, 0), (x + 16, 24), (x - 24, 24)], fill=HAZ + (255,))
        d.polygon([(x + 24, 108), (x + 64, 108), (x + 40, 132), (x, 132)], fill=HAZ + (255,))
    cw = tl(CODE, ant(84)) + 80
    d.rectangle((W / 2 - cw / 2, 20, W / 2 + cw / 2, 112), fill=HAZ + (255,))
    d.text((W / 2, 66), CODE, font=ant(84), fill=BLK, anchor="mm")
    d.text((48, 66), "R6 SIEGE", font=ant(46), fill=ICE, anchor="lm")
    d.text((W - 48, 66), "QB ANTI-CHEAT", font=ant(46), fill=ICE, anchor="rm")
    # brackets, REC, timecode
    for (x, y, sx, sy) in ((40, 170, 1, 1), (W - 40, 170, -1, 1), (40, H - 40, 1, -1), (W - 40, H - 40, -1, -1)):
        d.line([(x, y), (x + 70 * sx, y)], fill=ICE, width=5); d.line([(x, y), (x, y + 70 * sy)], fill=ICE, width=5)
    if int(tg * 2) % 2 == 0: d.ellipse((W - 560, H - 86, W - 532, H - 58), fill=RED + (255,))
    d.text((W - 520, H - 72), "REC", font=mono(30), fill=ICE, anchor="lm")
    fr = int(tg * 30)
    d.text((W - 70, H - 72), f"CAM 04  00:{fr // 1800:02d}:{(fr // 30) % 60:02d}:{fr % 30:02d}", font=mono(28), fill=(150, 180, 200), anchor="rm")

def tree(im, s, t, tg, first):
    d = ImageDraw.Draw(im)
    X, Y = 150, 240
    cps = 46.0; t0 = -100 if first else 0.5
    used = 0
    for k, ln in enumerate(s["tree"]):
        start = t0 + used / cps + k * 0.18
        used += len(ln)
        n = int(max(0, (t - start) * cps))
        if n <= 0: continue
        x = X + k * 74; y = Y + k * 128
        if k:
            d.line([(x - 44, y - 80), (x - 44, y + 4), (x - 8, y + 4)], fill=LINE, width=5)
        txt = ln[:n]
        f = fit(ln, mono, 62, W - x - 150)
        iskey = k == s["key"]
        done = n >= len(ln)
        col = HAZ if (iskey and done) else ICE
        d.text((x, y), txt, font=f, fill=col, anchor="lm")
        if not done and int(tg * 6) % 2 == 0:
            d.rectangle((x + tl(txt, f) + 6, y - 28, x + tl(txt, f) + 30, y + 28), fill=ICE)
        if iskey and done:
            kp = ease((t - start - len(ln) / cps) / 0.45)
            w = tl(ln, f); pad = 22 + 60 * (1 - kp) + 4 * math.sin(tg * 5)
            x0, y0, x1, y1 = x - pad, y - 44 - pad * 0.3, x + w + pad, y + 44 + pad * 0.3
            L = 46
            for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                d.line([(cx, cy), (cx + L * sx, cy)], fill=HAZ, width=7); d.line([(cx, cy), (cx, cy + L * sy)], fill=HAZ, width=7)
            if s["strike"]:
                sp = ease((t - start - len(ln) / cps - 0.5) / 0.5)
                nw = tl("RainbowSix.exe", f)
                if sp > 0: d.line([(x - 6, y + 2), (x - 6 + (nw + 12) * sp, y + 2)], fill=RED, width=9)

def footer(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.45)
    y = 900
    d.line([(90, y - 110), (60, y - 110), (60, y + 110), (90, y + 110)], fill=HAZ, width=8)
    d.text((170, y - 6), str(i + 1), font=ant(int(210 * min(1.06, p))), fill=HAZ, anchor="mm")
    d.line([(250, y - 110), (280, y - 110), (280, y + 110), (250, y + 110)], fill=HAZ, width=8)
    d.text((330, y - 86), "FIX", font=ant(40), fill=(150, 180, 200), anchor="lm")
    d.text((330, y - 14), s["title"].upper(), font=fit(s["title"].upper(), ant, 88, 1500), fill=ICE, anchor="lm")
    ws = max(0.4 if first else 2.4, D * 0.55)
    n = int(max(0, (t - ws) * 60))
    if n > 0:
        d.text((330, y + 74), ("> " + s["why"])[:n], font=fit("> " + s["why"], fira, 42, 1000), fill=GRN, anchor="lm")

def base(tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.3, dy=0.2).convert("RGBA")
    return im

def step_draw(i, s, t, D, tg):
    im = base(tg); first = i == 0
    hud(im, tg); tree(im, s, t, tg, first); footer(im, i, s, t, D, tg, first)
    return im

def outro_draw(t, D, tg):
    im = base(tg); hud(im, tg); d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.15 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = 250 + k * 150; x = 150 - int(300 * (1 - p))
        d.rectangle((x, y, x + 1620, y + 122), fill=(30, 46, 64), outline=LINE, width=3)
        d.rectangle((x, y, x + 130, y + 122), fill=HAZ)
        d.text((x + 65, y + 58), str(k + 1), font=ant(92), fill=BLK, anchor="mm")
        d.text((x + 170, y + 60), s["title"].upper(), font=fit(s["title"].upper(), ant, 70, 1250), fill=ICE, anchor="lm")
        check(d, x + 1540, y + 62, 54, ease((t - 0.7 - k * 0.3) / 0.4), GRN, 10)
    n = int(max(0, (t - 1.6) * 50))
    if n > 0:
        tip = "> " + OUTRO["tip"]
        d.text((150, 920), tip[:n], font=fit(tip, mono, 52, 1620), fill=HAZ, anchor="lm")
    return im

def thumb():
    """PIL fallback thumbnail (the Canva one is used when available)."""
    TW, TH = 1280, 720
    im = plan(TW, TH); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, TW, 70), fill=BLK)
    for x in range(-100, TW + 100, 80): d.polygon([(x, 0), (x + 40, 0), (x + 16, 24), (x - 24, 24)], fill=HAZ)
    d.text((50, 180), "RAINBOW SIX SIEGE", font=ant(64), fill=ICE, anchor="lm")
    d.rectangle((40, 250, 1010, 500), fill=HAZ); d.text((525, 372), "ERROR 49666", font=ant(210), fill=BLK, anchor="mm")
    d.text((50, 590), "QB ANTI-CHEAT  ·  4 FIXES", font=ant(84), fill=ICE, anchor="lm")
    im.save(f"{O}/{NAME}_pil_thumb.jpg", quality=92)

def bed_watch(tt):
    # tense clock-tick pulse with a cold minor pad (surveillance room)
    tick = np.sin(2 * np.pi * 1900 * tt) * np.exp(-(tt % 0.5) * 90) * 0.18
    ph = tt % 2.0; thud = np.sin(2 * np.pi * (48 + 40 * np.exp(-ph * 20)) * ph) * np.exp(-ph * 5)
    chords = ((110.0, 130.81, 164.81), (98.0, 116.54, 146.83), (87.31, 110.0, 130.81), (98.0, 123.47, 146.83))
    idx = (tt // 4.0).astype(int) % 4; pad = np.zeros_like(tt)
    for j in range(3):
        f = np.array([c[j] for c in chords])[idx]
        pad += np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.0 - 1.57)) * 0.3
    hat = np.sin(2 * np.pi * 660 * tt) * np.exp(-((tt + 0.25) % 1.0) * 30) * 0.1
    return tick + thud * 0.6 + pad + hat

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_watch, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
