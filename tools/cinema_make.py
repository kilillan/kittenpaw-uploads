"""Dark projection-room theme (Attack on Titan 3 on Steam: cutscenes won't play). English.
Usage: cinema_make.py
Look: a grim stone-wall projection room: charcoal brick wall, warm vignette, slow rising embers; bone white, rust red
and ember orange. Anton numerals, Bitter (slab serif) titles, DM Sans for menu paths. No game art.
Layout: LEFT a film strip scrolls down the edge beside a big 16:9 'screen' that stays black with a spinning loader and
the symptom text ('Cutscenes won't play') under it on a rust plate, always visible; a projector beam flickers across it
and the screen warms up a little with each fix, then shows a play mark in the outro. RIGHT a CHECKLIST of the four
fixes: the current one expands (rows grow open), its menu-path lines fade and drop in one by one, the key line has a
pulsing rust outline, finished fixes collapse and get a drawn tick. Thin progress rail along the bottom.
Motion: film strip scroll, embers, beam flicker, slow zoom, expanding rows, drawn ticks.
Music: slow war-drum pulse under a low minor string ostinato.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "aot3_cutscenes_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
BIT = GF + "/bitter/Bitter[wght].ttf"; DMS = GF + "/dmsans/DMSans[opsz,wght].ttf"
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def bt(s): return font(BIT, s, 800)
def bm(s): return font(BIT, s, 600)
def dm(s): return font(DMS, s, 600)
def dr(s): return font(DMS, s, 500)

W, H = 1920, 1080
CHAR = (20, 18, 18); BRICK = (46, 40, 37); MORTAR = (28, 25, 24); BONE = (230, 218, 194); RUST = (190, 70, 42)
EMBER = (240, 150, 64); GREEN = (132, 196, 128); DIMC = (140, 130, 118); PANEL = (30, 27, 26)
SYMPTOM = "Cutscenes won't play"
VOICE, SPEED = "af_heart", 1.13
STEPS = [
    dict(title="Install VP9 Video Extensions", lines=["Open the Microsoft Store", "Search: VP9 Video Extensions", "Install (free), then restart the game"], key=1,
         why="The game's movies use the VP9 codec. This is Koei Tecmo's official fix.",
         say="Attack on Titan 3 cutscenes won't play on PC? Fix one: open the Microsoft Store, search V P nine Video Extensions, and install it. It's free. The game's movies need that codec, and this is Koei Tecmo's official fix. Then restart the game."),
    dict(title="Reset scaling and resolution", lines=["Right-click desktop › Display settings", "Scale: 100%", "Change resolution, then change it back", "Two monitors? Launch with only one"], key=1,
         why="Scaled or multi-display setups can stop the movie layer from drawing.",
         say="Fix two: right click the desktop, open Display settings, and set Scale to one hundred percent. Change the resolution, then switch it straight back. Two monitors? Launch with only one."),
    dict(title="Verify the game files", lines=["Steam Library › right-click the game", "Properties › Installed Files", "Verify integrity of game files"], key=2,
         why="Steam re-downloads any movie file that arrived damaged.",
         say="Fix three: in Steam, right click the game, choose Properties, Installed Files, and click Verify integrity of game files. Steam replaces any damaged movie file."),
    dict(title="Force the high performance GPU", lines=["Display settings › Graphics", "Add the game's .exe › Options", "High performance › Save", "Update your graphics driver"], key=2,
         why="On laptops the game can start on the weak built-in graphics chip.",
         say="Fix four: in Display settings, open Graphics, add the game, click Options, and pick High performance, so it runs on your real graphics card. Update its driver too."),
]
OUTRO = "Still black? More official steps are in the full guide, linked below. Which fix worked for you? Tell me in the comments."

# ---------- wall ----------
rng = np.random.default_rng(1210)
def _wall():
    im = Image.new("RGB", (W, H), MORTAR); d = ImageDraw.Draw(im)
    bw, bh = 150, 62
    for r in range(H // bh + 2):
        off = (bw // 2) if r % 2 else 0
        for c in range(-1, W // bw + 2):
            j = rng.integers(-7, 8); col = tuple(max(0, min(255, v + j)) for v in BRICK)
            d.rectangle((c * bw + off + 3, r * bh + 3, c * bw + off + bw - 3, r * bh + bh - 3), fill=col)
    a = np.asarray(im).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1.0 - 0.62 * np.clip(((xx - W * 0.42) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2, 0, 1)
    a *= vig[:, :, None]; a += rng.normal(0, 2.2, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
WALL = _wall()
EMB = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(18, 52), rng.uniform(1.5, 4.0), rng.uniform(0, 6.28)) for _ in range(46)]
SX0, SY0, SX1, SY1 = 190, 150, 1010, 611   # the screen (16:9)

def embers(d, tg):
    for (x, y, sp, r, ph) in EMB:
        yy = (y - tg * sp) % H; xx = x + 22 * math.sin(tg * 0.7 + ph)
        b = 0.45 + 0.55 * math.sin(tg * 2.2 + ph) ** 2
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=tuple(int(c * b) for c in EMBER))

def filmstrip(d, tg):
    d.rectangle((54, 0, 150, H), fill=(10, 9, 9)); d.line([(54, 0), (54, H)], fill=(70, 62, 56), width=2); d.line([(150, 0), (150, H)], fill=(70, 62, 56), width=2)
    off = (tg * 70) % 90
    for y in np.arange(-90 + off, H + 90, 90):
        for x in (62, 128): d.rounded_rectangle((x, y, x + 14, y + 26), 3, fill=(64, 57, 52))
        d.rectangle((82, y + 8, 122, y + 78), outline=(48, 43, 40), width=2)

def screen(im, d, tg, lit, playing):
    # frame
    d.rectangle((SX0 - 14, SY0 - 14, SX1 + 14, SY1 + 14), fill=(12, 11, 11), outline=BONE, width=4)
    fl = 0.5 + 0.5 * math.sin(tg * 23) * math.sin(tg * 7.3)
    base = int(6 + 26 * lit + 5 * fl)
    d.rectangle((SX0, SY0, SX1, SY1), fill=(base + 4, base + 1, base))
    cx, cy = (SX0 + SX1) // 2, (SY0 + SY1) // 2 - 20
    if playing > 0:
        r = 86 * back(playing)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREEN, width=8)
        d.polygon([(cx - r * 0.3, cy - r * 0.45), (cx - r * 0.3, cy + r * 0.45), (cx + r * 0.5, cy)], fill=GREEN)
        d.text((cx, SY1 - 70), "Cutscenes playing again", font=bt(40), fill=GREEN, anchor="mm")
    else:
        a0 = (tg * 220) % 360
        d.arc((cx - 70, cy - 70, cx + 70, cy + 70), 0, 360, fill=(60, 54, 50), width=10)
        d.arc((cx - 70, cy - 70, cx + 70, cy + 70), a0, a0 + 90, fill=BONE, width=10)
        d.text((cx, SY1 - 78), "black screen during movies", font=dr(34), fill=DIMC, anchor="mm")
    # symptom plate under the screen (always visible)
    pu = 0.5 + 0.5 * math.sin(tg * 3.0)
    d.rectangle((SX0 - 14, 660, SX1 + 14, 800), fill=tuple(int(RUST[i] * (0.82 + 0.18 * pu)) for i in range(3)) if playing <= 0 else (58, 52, 48))
    d.text((SX0 + 14, 700), "ATTACK ON TITAN 3  ·  PC (STEAM)", font=dm(28), fill=BONE, anchor="lm")
    d.text((SX0 + 12, 754), SYMPTOM, font=fit(SYMPTOM, bt, 62, 800), fill=(255, 246, 232), anchor="lm")

def rail(d, idx, p, done_all):
    d.text((SX0 - 14, 872), "FIX", font=an(40), fill=DIMC, anchor="lm")
    x0, x1 = 270, 1024; d.rectangle((x0, 868, x1, 876), fill=(54, 48, 44))
    frac = 1.0 if done_all else (idx + ease(p)) / 4
    d.rectangle((x0, 868, x0 + (x1 - x0) * frac, 876), fill=EMBER)
    for k in range(5):
        x = x0 + (x1 - x0) * k / 4; d.rectangle((x - 3, 858, x + 3, 886), fill=BONE if k / 4 <= frac + 1e-6 else (84, 76, 70))
    d.text((SX0 - 14, 950), "Official steps from Koei Tecmo support, easiest first", font=dr(30), fill=DIMC, anchor="lm")

LX0, LX1, LY0 = 1090, 1860, 120
RH = 96; EH = 560; GAP = 16

def checklist(d, idx, t, dur, tg, outro=False):
    # heights animate from the previous layout to the current one
    e = 1.0 if (idx == 0 or outro) and t >= 0 and idx == 0 else ease(t / 0.55)
    hs = []
    for k in range(4):
        prev = EH if (k == idx - 1) else RH
        cur = EH if (k == idx and not outro) else RH
        if outro: prev = EH if k == 3 else RH; cur = RH
        hs.append(prev + (cur - prev) * (1.0 if idx == 0 and not outro else e))
    y = LY0
    for k in range(4):
        h = hs[k]; s = STEPS[k]
        done = k < idx or outro; cur = (k == idx and not outro)
        d.rectangle((LX0, y, LX1, y + h), fill=PANEL, outline=EMBER if cur else (70, 62, 56), width=4 if cur else 2)
        d.rectangle((LX0, y, LX0 + 96, y + min(h, RH)), fill=RUST if cur else ((52, 46, 42) if not done else (40, 58, 40)))
        d.text((LX0 + 48, y + 46), str(k + 1), font=an(62), fill=BONE, anchor="mm")
        d.text((LX0 + 122, y + 48), s["title"], font=fit(s["title"], bt, 44 if cur else 38, 560), fill=BONE if (cur or done) else DIMC, anchor="lm")
        if done:
            tp = 1.0 if (k < idx - 1 or (outro and k < 3)) else ease((t - 0.3) / 0.5)
            check(d, LX1 - 58, y + 48, 34, tp, GREEN, 8)
        if cur and h > RH + 60:
            vis = (h - RH) / (EH - RH)
            n = len(s["lines"]); span = max(1.5, dur - 2.4)
            for j, ln in enumerate(s["lines"]):
                t0 = 0.35 + j * span / n * 0.8
                p = ease((t - t0) / 0.4) * (1 if vis > 0.9 else 0)
                if p <= 0: continue
                ly = y + RH + 62 + j * 88 - (1 - p) * 22
                col = tuple(int(PANEL[i] + (BONE[i] - PANEL[i]) * p) for i in range(3))
                f = fit(ln, dm, 40, 640)
                if j == s["key"]:
                    pu = 0.5 + 0.5 * math.sin(tg * 5)
                    wtx = tl(ln, f)
                    d.rounded_rectangle((LX0 + 100, ly - 36, LX0 + 140 + wtx + 16, ly + 36), 8, fill=(62, 34, 26), outline=tuple(int(RUST[i] + (EMBER[i] - RUST[i]) * pu) for i in range(3)), width=4)
                    col = tuple(int(PANEL[i] + (255 - PANEL[i]) * p) for i in range(3))
                d.text((LX0 + 56, ly), "›", font=an(44), fill=tuple(int(c * p) for c in EMBER), anchor="mm")
                d.text((LX0 + 122, ly), ln, font=f, fill=col, anchor="lm")
            pw = ease((t - (0.35 + span * 0.85)) / 0.6)
            if pw > 0 and vis > 0.9:
                fw, wl = wrap("Why: " + s["why"], dr, 30, 700, lines=2)
                for j, ln in enumerate(wl):
                    d.text((LX0 + 40, y + h - 78 + j * 38), ln, font=fw, fill=tuple(int(PANEL[i] + (EMBER[i] - PANEL[i]) * pw) for i in range(3)), anchor="lm")
        y += h + GAP

def step_drawer(i):
    def draw(t, dur, tg):
        f = tg / max(1e-6, STATE.get("total", 60))
        im = pan(WALL, W, H, f, zoom=0.05, dx=0.0, dy=0.0); d = ImageDraw.Draw(im)
        embers(d, tg); filmstrip(d, tg)
        screen(im, d, tg, i / 4 + ease(t / dur) / 4 * 0.6, 0)
        rail(d, i, t / dur, False)
        checklist(d, i, t, dur, tg)
        return im
    return draw

def outro(t, dur, tg):
    f = tg / max(1e-6, STATE.get("total", 60))
    im = pan(WALL, W, H, f, zoom=0.05, dx=0.0, dy=0.0); d = ImageDraw.Draw(im)
    embers(d, tg); filmstrip(d, tg)
    screen(im, d, tg, 1.0, ease((t - 0.3) / 0.6))
    rail(d, 4, 1, True)
    checklist(d, 4, t, dur, tg, outro=True)
    p = ease((t - 0.7) / 0.6)
    if p > 0:
        y = LY0 + 4 * (RH + GAP) + 30
        d.rectangle((LX0, y, LX1, y + 330), fill=PANEL, outline=EMBER, width=4)
        d.text((LX0 + 40, y + 70), "Still black?", font=bt(58), fill=tuple(int(PANEL[i] + (BONE[i] - PANEL[i]) * p) for i in range(3)), anchor="lm")
        for j, ln in enumerate(["More official steps: full guide, link below", "DirectX runtime, antivirus exclusion, reinstall", "Which fix worked? Comment the number"]):
            d.text((LX0 + 40, y + 150 + j * 58), ln, font=fit(ln, dm, 34, 690), fill=tuple(int(PANEL[i] + ((EMBER if j == 2 else BONE)[i] - PANEL[i]) * p) for i in range(3)), anchor="lm")
    return im

def bed_war(tt):
    # slow war drum + low D-minor string ostinato
    bar = 2.4; ph = tt % bar
    drum = np.zeros_like(tt)
    for hit, g in ((0.0, 1.0), (1.2, 0.7), (1.8, 0.5)):
        o = ph - hit; m = o >= 0
        drum += m * np.sin(2 * np.pi * (48 + 40 * np.exp(-np.maximum(o, 0) * 18)) * np.maximum(o, 0)) * np.exp(-np.maximum(o, 0) * 5) * g
    notes = (146.83, 146.83, 174.61, 146.83, 130.81, 130.81, 164.81, 130.81)
    st = 0.6; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    strg = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3, 4)) * (0.55 + 0.45 * np.exp(-on * 3)) * np.minimum(1, on / 0.05)
    drone = np.sin(2 * np.pi * 73.42 * tt) * 0.5
    return drum * 0.8 + strg * 0.22 + drone * 0.3

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS):
        segs.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3))
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    drawers = [step_drawer(i) for i in range(4)] + [outro]
    out, tot, marks = render(O, NAME, W, H, segs, drawers, bed_war, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
