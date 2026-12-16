"""Obsidian and ember theme (Path of Exile 2 1.0 on PC: Error 403 / disconnected from patching server). English.
Usage: ember_make.py
Look: near-black obsidian wall with faint cracked veins that glow ember-orange, sparks rising slowly, heavy vignette.
Bone-white + ember accents, blood red only for the error, verdigris green for 'done'.
Anton numerals and headings, Crimson Text titles, Anonymous Pro for the patcher log.
Layout: SPLIT SCREEN, symptom vs fix. LEFT = a patcher log console whose lines are typed out (monospace); the failing
lines stay red and the newest line changes with every fix. The error slab 'ERROR 403' is bolted to the console foot and
stays on screen all video. RIGHT = a huge fix numeral that drops in, the fix title, and a CHECKLIST whose rows fade in
and get a drawn tick one after another; the key row has an ember bar that breathes. A row of four ember gems at the
bottom right lights up fix by fix. Motion: rising sparks, vein glow pulse, typed log, drawn ticks, numeral drop.
Music: low drone in D with slow deep drum hits and a sparse minor bell.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "poe2_error403_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
CT = GF + "/crimsontext/CrimsonText-SemiBold.ttf"; CTI = GF + "/crimsontext/CrimsonText-Italic.ttf"
def ct(s): return font(CT, s)
def ci(s): return font(CTI if os.path.exists(CTI) else CT, s)
def mo(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)
def dm(s): return font(GF + "/dmsans/DMSans[opsz,wght].ttf", s, 600)

W, H = 1920, 1080
BONE = (230, 220, 202); EMBER = (255, 128, 44); BLOOD = (188, 44, 36); VERD = (104, 204, 168); STONE = (30, 27, 30); DIM = (128, 118, 112)
ERR = "ERROR 403"
VOICE, SPEED = "af_heart", 1.12
STEPS = [
    dict(title="Close the client and reopen it", rows=["Close the patcher window completely", "Open Path of Exile 2 again", "The download resumes where it stopped", "Do not uninstall the game"], key=2,
         log=["> restarting client...", "> resuming patch at last file"],
         why="403 means the patch server refused you. Your files are fine.",
         say="Path of Exile two, error four oh three while patching? Fix one: close the client completely and open it again. The download picks up where it stopped. A four oh three is the patch server refusing the request, so your files are fine. Don't uninstall."),
    dict(title="Stuck at 0%? Run as administrator", rows=["Open the game's install folder", "Right-click PathOfExile.exe", "Run as administrator"], key=2,
         log=["> PathOfExile.exe (admin)", "> write access: ok"],
         why="Without write access the patcher cannot save what it downloads.",
         say="Fix two: if it sits at zero percent, open the install folder, right click Path of Exile dot e x e, and choose Run as administrator. The patcher needs permission to write what it downloads."),
    dict(title="Check the files with PackCheck", rows=["Same install folder", "Double-click PackCheck.exe", "Let it finish, then start the client"], key=1,
         log=["> PackCheck.exe", "> checking content files..."],
         why="It finds broken pieces so only those are downloaded again.",
         say="Fix three: in that same folder, run Pack Check. It scans the game files for broken pieces, so the client only downloads those again."),
    dict(title="Still refused? Install through Steam", rows=["Connect Steam on pathofexile.com first", "Install Path of Exile 2 from Steam", "Steam uses its own download servers"], key=0,
         log=["> switching download source", "> patch server bypassed"],
         why="A different download service, so the busy patch server is skipped.",
         say="Fix four: still refused? Install through Steam instead. Steam uses its own download servers, so it skips the busy one. Connect Steam on the Path of Exile website first, so your characters come with you."),
]
OUTRO = "On Epic, the login message, An unexpected problem has occurred, was fixed by a hotfix. Restart the Epic launcher. Full guide below. Which fix worked? Leave the number in the comments."

rng = np.random.default_rng(403)
def _wall():
    a = np.full((H, W, 3), 0.0) + np.array((20, 18, 21)) + rng.normal(0, 2.2, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    a *= (1 - 0.5 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
WALL = _wall()
def _veins():
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(7)
    for _ in range(9):
        x, y = r.uniform(0, W), r.uniform(0, H); ang = r.uniform(0, 6.28)
        for _ in range(26):
            ang += r.normal(0, 0.5); nx, ny = x + math.cos(ang) * 70, y + math.sin(ang) * 70
            d.line([(x, y), (nx, ny)], fill=255, width=3); x, y = nx, ny
    return im.filter(ImageFilter.GaussianBlur(1.2)), im.filter(ImageFilter.GaussianBlur(14))
VEIN, VGLOW = _veins()
SPARK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 90), rng.uniform(0, 6.28), rng.uniform(2, 5)) for _ in range(80)]
EMB = Image.new("RGB", (W, H), EMBER)

def backdrop(tg):
    im = WALL.copy(); pu = 0.55 + 0.45 * math.sin(tg * 1.1)
    im.paste(EMB, (0, 0), VGLOW.point(lambda v: int(v * 0.5 * pu))); im.paste(EMB, (0, 0), VEIN.point(lambda v: int(v * (0.35 + 0.4 * pu))))
    d = ImageDraw.Draw(im)
    for (x, y, sp, ph, r) in SPARK:
        yy = (y - tg * sp) % H; xx = (x + 24 * math.sin(tg * 0.8 + ph)) % W; b = 0.4 + 0.6 * abs(math.sin(tg * 1.7 + ph))
        d.ellipse((xx - r / 2, yy - r / 2, xx + r / 2, yy + r / 2), fill=(int(255 * b), int(140 * b), int(40 * b)))
    return im, d

LX0, LX1 = 70, 800
BASE_LOG = [("> connecting to patching server...", BONE), ("> downloading patch 1.0.0b", BONE), ("! Error 403", BLOOD), ("! disconnected from patching server", BLOOD)]
def console(d, i, t, tg, done=False):
    d.rounded_rectangle((LX0, 70, LX1, 760), 10, fill=(12, 11, 13), outline=(86, 76, 70), width=3)
    d.rectangle((LX0, 70, LX1, 122), fill=(34, 30, 32)); d.text((LX0 + 24, 96), "PATH OF EXILE 2  ·  PATCHER LOG", font=dm(24), fill=DIM, anchor="lm")
    for k in range(3): d.ellipse((LX1 - 40 - k * 30, 88, LX1 - 24 - k * 30, 104), fill=(70, 62, 60))
    lines = list(BASE_LOG)
    for k in range(i + (0 if done else 0)):
        if k < len(STEPS): lines += [(STEPS[k]["log"][-1], VERD)]
    cur = [] if done else [(l, EMBER) for l in STEPS[i]["log"]]
    if done: lines += [("> patch complete", VERD), ("> ready to play", VERD)]
    lines = lines[-9:]
    y = 160
    for (txt, col) in lines:
        d.text((LX0 + 28, y), txt, font=fit(txt, mo, 32, LX1 - LX0 - 56), fill=col, anchor="lm"); y += 52
    tt0 = 0.6 if i else 0.3; used = 0
    for (txt, col) in cur:
        n = int(max(0, (t - tt0) * 22 - used)); used += len(txt) + 8
        if n <= 0: break
        part = txt[:n]; f = fit(txt, mo, 32, LX1 - LX0 - 56)
        d.text((LX0 + 28, y), part, font=f, fill=col, anchor="lm")
        if n < len(txt) or int(tg * 2) % 2 == 0: d.rectangle((LX0 + 30 + tl(part, f), y - 16, LX0 + 46 + tl(part, f), y + 16), fill=col)
        y += 52

def slab(d, tg, done=False):
    pu = 0.5 + 0.5 * math.sin(tg * 3.0); y0 = 800
    col = (28, 84, 68) if done else tuple(int(BLOOD[k] * (0.78 + 0.22 * pu)) for k in range(3))
    d.rectangle((LX0, y0, LX1, y0 + 210), fill=col, outline=BONE, width=4)
    for (bx, by) in ((LX0 + 22, y0 + 22), (LX1 - 22, y0 + 22), (LX0 + 22, y0 + 188), (LX1 - 22, y0 + 188)): d.ellipse((bx - 9, by - 9, bx + 9, by + 9), fill=(52, 44, 42), outline=BONE, width=2)
    d.text(((LX0 + LX1) // 2, y0 + 84), "PATCHED" if done else ERR, font=an(118), fill=(255, 248, 238), anchor="mm")
    d.text(((LX0 + LX1) // 2, y0 + 172), "ready to play" if done else "disconnected from patching server", font=mo(30), fill=(255, 236, 226), anchor="mm")

RX0, RX1 = 880, 1850
def gems(d, lit, tg):
    for k in range(4):
        cx = RX1 - 60 - (3 - k) * 110; cy = 990; on = k < lit; cur = k == lit
        pu = 0.5 + 0.5 * math.sin(tg * 4 + k)
        col = VERD if on else (tuple(int(EMBER[j] * (0.5 + 0.5 * pu)) for j in range(3)) if cur else (60, 54, 54))
        d.polygon([(cx, cy - 38), (cx + 30, cy), (cx, cy + 38), (cx - 30, cy)], fill=col, outline=BONE if (on or cur) else (90, 82, 80))
        d.text((cx, cy), str(k + 1), font=an(28), fill=(16, 14, 16), anchor="mm")
    d.text((RX0, 990), "FIXES", font=dm(26), fill=DIM, anchor="lm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im, d = backdrop(tg)
        console(d, i, t, tg); slab(d, tg)
        drop = 1.0 if i == 0 else back(t / 0.5)
        ny = 190 - (1 - drop) * 260
        d.text((RX0, ny), str(i + 1), font=an(260), fill=EMBER, anchor="lm")
        d.text((RX0 + 150, ny - 78), "FIX", font=an(54), fill=BONE, anchor="lm")
        d.text((RX0 + 150, ny - 14), f"{i + 1} of 4", font=dm(30), fill=DIM, anchor="lm")
        a = 1.0 if i == 0 else ease((t - 0.2) / 0.5)
        f, lines = wrap(s["title"], ct, 78, RX1 - RX0, lines=2)
        for j, ln in enumerate(lines): d.text((RX0, 372 + j * 84), ln, font=f, fill=tuple(int(20 + (BONE[k] - 20) * a) for k in range(3)), anchor="lm")
        y0 = 372 + len(lines) * 84 + 10; n = len(s["rows"]); span = max(2.0, dur - 3.0)
        for j, r in enumerate(s["rows"]):
            t0 = (0.5 if i else 0.0) + j * span / n * 0.8
            p = ease((t - t0) / 0.4) if (i or j) else 1.0
            if p <= 0: continue
            y = y0 + j * 92; key = j == s["key"]; col = tuple(int(20 + (BONE[k] - 20) * p) for k in range(3))
            if key:
                pu = 0.5 + 0.5 * math.sin(tg * 4.2)
                d.rectangle((RX0 - 22, y + 4, RX0 - 10, y + 72), fill=tuple(int(EMBER[k] * (0.5 + 0.5 * pu) * p) for k in range(3)))
                d.rounded_rectangle((RX0, y, RX1, y + 76), 8, fill=(52, 30, 16))
            d.rounded_rectangle((RX0 + 14, y + 16, RX0 + 58, y + 60), 6, outline=col, width=3)
            check(d, RX0 + 36, y + 38, 30, min(1.0, (t - t0 - 0.5) / 0.4), VERD, 6)
            d.text((RX0 + 80, y + 36), r, font=fit(r, dm, 40, RX1 - RX0 - 100), fill=(255, 226, 190) if key else col, anchor="lm")
        pw = ease((t - dur * 0.62) / 0.6)
        if pw > 0:
            fw, wl = wrap("Why: " + s["why"], ci, 40, RX1 - RX0, lines=2)
            for j, ln in enumerate(wl): d.text((RX0, y0 + n * 92 + 36 + j * 48), ln, font=fw, fill=tuple(int(c * pw) for c in EMBER), anchor="lm")
        gems(d, i, tg)
        return im
    return draw

def outro(t, dur, tg):
    im, d = backdrop(tg)
    ok = t > 1.2
    console(d, 4, t, tg, True); slab(d, tg, ok)
    d.text((RX0, 130), "EPIC LOGIN ERROR?", font=an(70), fill=EMBER, anchor="lm")
    f, lines = wrap("\"An unexpected problem has occurred\"", ct, 60, RX1 - RX0, lines=2)
    for j, ln in enumerate(lines): d.text((RX0, 230 + j * 70), ln, font=f, fill=BONE, anchor="lm")
    y0 = 230 + len(lines) * 70 + 20
    for j, ln in enumerate(["Fixed by a hotfix on December 12", "Restart the Epic launcher to get it", "Full guide: link in the description", "Which fix worked? Comment the number"]):
        p = ease((t - 0.6 - j * 0.8) / 0.45)
        if p <= 0: continue
        y = y0 + j * 100; last = j >= 2
        d.rounded_rectangle((RX0, y, RX1, y + 80), 8, fill=(52, 30, 16) if last else (26, 23, 26), outline=EMBER if last else (96, 86, 80), width=3)
        d.text((RX0 + 30, y + 38), ln, font=fit(ln, dm, 40, RX1 - RX0 - 60), fill=tuple(int(c * p) for c in ((255, 226, 190) if last else BONE)), anchor="lm")
    gems(d, 4, tg)
    return im

def bed_deep(tt):
    f0 = 73.42
    dr = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 1.498 * tt) + 0.3 * np.sin(2 * np.pi * f0 * 2.0 * tt + 0.4 * np.sin(2 * np.pi * 0.2 * tt))) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 6.0))
    ph = tt % 2.0; drum = np.sin(2 * np.pi * (44 + 60 * np.exp(-ph * 22)) * ph) * np.exp(-ph * 4.5)
    ph2 = (tt + 1.25) % 4.0; drum2 = np.sin(2 * np.pi * (60 + 50 * np.exp(-ph2 * 26)) * ph2) * np.exp(-ph2 * 7) * 0.6
    notes = np.array((587.33, 698.46, 554.37, 440.0, 587.33, 523.25, 440.0, 349.23)); bi = (tt // 3.0).astype(int) % 8; on = tt % 3.0
    bell = (np.sin(2 * np.pi * notes[bi] * tt) + 0.5 * np.sin(2 * np.pi * notes[bi] * 2.76 * tt) * np.exp(-on * 3)) * np.exp(-on * 1.6)
    return dr * 0.34 + drum * 0.6 + drum2 * 0.5 + bell * 0.2

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_deep, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
