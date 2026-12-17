"""Shattered-mirror theme (Silver Palace PC: 'The UE-SilverPalace Game has crashed and will close' / Fatal error). English.
Usage: shards_make.py
Look: a cold teal-black void with slowly drifting, rotating silver mirror shards (the game 'shattered'), a faint
diagonal light sweep. Ice blue + silver accents, signal red only for the error. Anton numerals, Montserrat titles,
Anonymous Pro for paths and file names.
Layout: TOP a full-width crash-dialog plate that keeps the exact error text on screen all video. MIDDLE the active fix:
huge numeral on the left, title, then a CHECKLIST whose rows tick in one by one (drawn checkmarks); the key row is
ice-gold with a breathing underline. BOTTOM a four-tab filmstrip of the fixes; the active tab lifts, done tabs get a tick.
Motion: drifting shards, light sweep, card rise, ticking rows, pulsing key row, blinking error dot.
Music: glassy minor arpeggio (bell tones) over a slow sub pulse.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "silverpalace_ue_crash_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
MON = GF + "/montserrat/Montserrat[wght].ttf"
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def mt(s): return font(MON, s, 800)
def mm(s): return font(MON, s, 600)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

W, H = 1920, 1080
ICE = (150, 214, 240); SILVER = (214, 222, 232); RED = (236, 70, 78); GOLD = (250, 214, 130); INK = (8, 14, 22); PLATE = (18, 30, 44); DIM = (110, 130, 150); GREEN = (120, 226, 170)
ERR = "The UE-SilverPalace Game has crashed and will close"
VOICE, SPEED = "af_heart", 1.17
STEPS = [
    dict(tab="Quick Fix", title="Run Quick Fix in the launcher",
         rows=["Open the Silver Palace launcher", "Game Settings (beside Start Game)", "More Actions", "Quick Fix  (also shown as One-Click Repair)"], key=3,
         why="It re-checks the game files and replaces the damaged ones.",
         say="Silver Palace closing with, the U E Silver Palace game has crashed? Fix one. In the launcher, click Game Settings beside Start Game, open More Actions, and run Quick Fix. It re-checks the game files and swaps out the damaged ones."),
    dict(tab="High performance GPU", title="Put the game on your real graphics card",
         rows=["Settings › System › Display › Graphics", "Add an app › Browse", "SilverPalaceClient-Win64-Shipping.exe", "Options › High performance › Save"], key=3,
         why="Laptops often start it on the weak built-in chip, and DirectX 12 falls over.",
         say="Fix two, mostly for laptops. Open Windows Settings, System, Display, Graphics. Add the Silver Palace client, the one ending in Shipping, and set it to High performance, so Windows stops starting the game on the weak built-in chip."),
    dict(tab="Overlays off", title="Close overlays, update the driver",
         rows=["Quit Discord overlay", "Quit MSI Afterburner / RivaTuner", "Turn off the NVIDIA or AMD overlay", "Install the newest graphics driver"], key=1,
         why="Overlays hook the game while it builds shaders, right where it crashes.",
         say="Fix three. Before you launch, close every overlay: Discord, Afterburner, the NVIDIA or A M D overlay. They hook into the game while it builds shaders, which is exactly where it dies. Update your graphics driver too."),
    dict(tab="Force DirectX 11", title="Still crashing? Force DirectX 11",
         rows=["…\\SilverPalace\\Saved\\Config\\WindowsClient\\Engine.ini", "[/Script/WindowsTargetPlatform.WindowsTargetSettings]", "DefaultGraphicsRHI=DefaultGraphicsRHI_DX11", "Save, launch, wait a few minutes"], key=2,
         why="The crash lives in the DirectX 12 path. DirectX 11 skips it.",
         say="Still crashing? Fix four: force DirectX eleven. In the game's Saved, Config, Windows Client folder, open Engine dot I N I, and add the two lines on screen. The first start takes a few minutes, so let it sit."),
]
OUTRO = "Exact lines and paths are in the guide below. Which fix worked for you?"

rng = np.random.default_rng(1218)
def _base():
    yy = np.linspace(0, 1, H)[:, None, None]; xx = np.linspace(0, 1, W)[None, :, None]
    a = np.array((7, 13, 21))[None, None, :] * (1 - yy) + np.array((16, 32, 46))[None, None, :] * yy
    a = a + 10 * np.exp(-((xx - 0.78) ** 2 * 6 + (yy - 0.3) ** 2 * 5)) * np.array((1.0, 1.6, 2.0))[None, None, :]
    a = a + rng.normal(0, 1.2, (H, W, 3))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
BASE = _base()
SH = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(26, 120), a=rng.uniform(0, 6.28), w=rng.uniform(-0.25, 0.25),
           vx=rng.uniform(-9, 9), vy=rng.uniform(-14, -3), k=rng.uniform(0.5, 1.5), al=int(rng.uniform(16, 58)), s=rng.uniform(0, 6.28)) for _ in range(34)]
def bg(tg):
    im = BASE.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for s in SH:
        x = (s["x"] + s["vx"] * tg) % (W + 240) - 120; y = (s["y"] + s["vy"] * tg) % (H + 240) - 120; a = s["a"] + s["w"] * tg
        pts = [(x + math.cos(a + o) * s["r"] * m, y + math.sin(a + o) * s["r"] * m) for o, m in ((0, 1), (2.1 * s["k"], 0.7), (4.4, 0.55 + 0.3 * s["k"]))]
        gl = 0.5 + 0.5 * math.sin(tg * 0.7 + s["s"])
        d.polygon(pts, fill=(190, 214, 232, int(s["al"] * (0.5 + 0.5 * gl)))); d.line(pts + [pts[0]], fill=(226, 238, 248, int(70 + 80 * gl)), width=2)
    sx = (tg * 150) % (W + 900) - 450
    d.polygon([(sx, 0), (sx + 120, 0), (sx - 280, H), (sx - 400, H)], fill=(180, 220, 240, 9))
    im.paste(lay, (0, 0), lay); return im

def plate(d, box, r=18, fill=PLATE, outline=None, w=2):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

def errbar(im, tg):
    d = ImageDraw.Draw(im, "RGBA")
    plate(d, (90, 46, W - 90, 206), 20, (14, 22, 34, 240), (70, 92, 112), 2)
    d.rounded_rectangle((90, 46, 108, 206), 8, fill=RED)
    d.text((140, 84), "SILVER PALACE  ·  PC  ·  FATAL ERROR", font=mm(26), fill=ICE, anchor="lm")
    p = 0.5 + 0.5 * math.sin(tg * 4.2); r = 9 + 3 * p
    d.ellipse((W - 150 - r, 84 - r, W - 150 + r, 84 + r), fill=(236, 70, 78, int(150 + 105 * p)))
    d.text((140, 150), ERR, font=fit(ERR, mt, 58, W - 300), fill=(246, 248, 252), anchor="lm")

def tabs(im, idx, tg, done_all=False):
    d = ImageDraw.Draw(im, "RGBA"); n = len(STEPS); tw = (W - 180 - 30 * (n - 1)) / n
    for i, s in enumerate(STEPS):
        act = i == idx and not done_all; done = i < idx or done_all
        x0 = 90 + i * (tw + 30); y0 = 944 - (14 if act else 0)
        plate(d, (x0, y0, x0 + tw, y0 + 92), 14, (24, 44, 62, 240) if act else (14, 22, 34, 220), ICE if act else (56, 74, 92), 3 if act else 2)
        d.text((x0 + 26, y0 + 46), str(i + 1), font=an(46), fill=ICE if act else (GREEN if done else DIM), anchor="lm")
        d.text((x0 + 70, y0 + 46), s["tab"], font=fit(s["tab"], mm, 30, tw - 140), fill=(240, 244, 250) if act else (GREEN if done else DIM), anchor="lm")
        if done: check(d, x0 + tw - 40, y0 + 46, 26, 1, GREEN, 6)

def step_frame(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, dur, tg):
        im = bg(tg); errbar(im, tg); tabs(im, i, tg)
        rise = 0 if i == 0 else int((1 - ease(t / 0.45)) * 60); fa = 1 if i == 0 else ease(t / 0.35)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        y = 250 + rise
        plate(d, (90, y, W - 90, 905 + rise), 26, (12, 20, 30, 214), (52, 72, 92), 2)
        d.text((230, y + 300), str(i + 1), font=an(400), fill=ICE, anchor="mm")
        d.text((230, y + 560), f"FIX {i + 1} OF {len(STEPS)}", font=mm(30), fill=SILVER, anchor="mm")
        d.line([(400, y + 50), (400, y + 605)], fill=(60, 84, 106), width=3)
        d.text((450, y + 78), s["title"], font=fit(s["title"], mt, 62, 1340), fill=(248, 250, 252), anchor="lm")
        for k, row in enumerate(s["rows"]):
            st = 0.25 + (dur * 0.62) * k / n if not (i == 0 and k == 0) else 0.0
            p = ease((t - st) / 0.45) if t >= st else 0
            if i == 0 and k < 2: p = max(p, 1.0 if k == 0 else ease((t - 0.3) / 0.4))
            if p <= 0: continue
            ry = y + 178 + k * 92; ox = int((1 - p) * 40); key = k == s["key"]
            col = GOLD if key else (226, 234, 242)
            f = fit(row, mono if ("\\" in row or "=" in row or "[" in row or ".exe" in row or "›" in row) else mm, 44, 1200)
            if key:
                br = 0.5 + 0.5 * math.sin(tg * 3.4)
                d.rounded_rectangle((440 + ox, ry - 40, 1790, ry + 40), 12, fill=(250, 214, 130, int(p * (22 + 26 * br))), outline=(250, 214, 130, int(p * (120 + 100 * br))), width=2)
            d.rounded_rectangle((462 + ox, ry - 22, 506 + ox, ry + 22), 8, outline=col + (int(255 * p),), width=3)
            check(d, 484 + ox, ry, 30, min(1, max(0, (t - st - 0.25) / 0.35)) if not (i == 0 and k == 0) else 1, GREEN, 6)
            d.text((530 + ox, ry), row, font=f, fill=col + (int(255 * p),), anchor="lm")
        wp = ease((t - dur * 0.7) / 0.5)
        if wp > 0: d.text((450, y + 590), "Why: " + s["why"], font=fit("Why: " + s["why"], mm, 32, 1330), fill=ICE + (int(255 * wp),), anchor="lm")
        if fa < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fa)))
        im.paste(lay, (0, 0), lay); return im
    return draw

def outro(t, dur, tg):
    im = bg(tg); errbar(im, tg); tabs(im, 9, tg, True); d = ImageDraw.Draw(im, "RGBA")
    plate(d, (90, 250, W - 90, 905), 26, (12, 20, 30, 214), (52, 72, 92), 2)
    d.text((W // 2, 330), "Which fix worked for you?", font=mt(74), fill=(248, 250, 252), anchor="mm")
    for i, s in enumerate(STEPS):
        p = ease((t - 0.2 - i * 0.3) / 0.4)
        if p <= 0: continue
        yy = 450 + i * 104
        d.text((330, yy), str(i + 1), font=an(72), fill=ICE + (int(255 * p),), anchor="mm")
        d.text((400, yy), s["title"], font=fit(s["title"], mm, 46, 1280), fill=(232, 238, 246, int(255 * p)), anchor="lm")
        check(d, 250, yy, 34, p, GREEN, 7)
    return im

def bed(tt):
    notes = (220.0, 261.63, 329.63, 392.0, 329.63, 261.63, 196.0, 246.94, 293.66, 392.0, 293.66, 246.94)
    st = 0.42; idx = (tt // st).astype(int) % len(notes); on = tt % st; f = np.array(notes)[idx] * 2
    bell = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-on * 5)
    sub = np.sin(2 * np.pi * np.where((tt // (st * 6)).astype(int) % 2 == 0, 55.0, 49.0) * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / (st * 3)) ** 2)
    return bell * 0.5 + sub * 0.55

def thumb():
    im = bg(3.0); d = ImageDraw.Draw(im, "RGBA")
    d.text((110, 150), "SILVER PALACE · PC", font=mm(54), fill=ICE, anchor="lm")
    d.text((104, 330), "UE-SilverPalace", font=fit("UE-SilverPalace", mt, 190, 1700), fill=(250, 252, 255), anchor="lm")
    d.text((104, 540), "Game has crashed", font=fit("Game has crashed", mt, 170, 1700), fill=RED, anchor="lm")
    d.rounded_rectangle((110, 720, 610, 880), 20, fill=GOLD); d.text((360, 800), "4 FIXES", font=an(110), fill=INK, anchor="mm")
    im.resize((1280, 720), Image.LANCZOS).save(f"{O}/{NAME}_thumb_pil.jpg", quality=92)

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS): segs.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.4))
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, total, starts = render(O, NAME, W, H, segs, [step_frame(i) for i in range(len(STEPS))] + [outro], bed, music_db=-31)
    thumb()
    print(out, round(total, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in starts])
