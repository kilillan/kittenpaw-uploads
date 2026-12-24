"""Forge war-table theme (Warhammer 40,000: Dawn of War IV on PC: crashing, error 0x11C7, Necron crash). English.
Usage: wartable_make.py [frames]
Look: a dark gunmetal command table in a forge hall: riveted steel plates, a huge brass cog outline that turns slowly
behind everything, a pale green auspex sweep ring in the upper right, and a slow fall of orange sparks. Gunmetal and
soot, parchment text, brass for structure, furnace orange for the thing to act on, signal red only for the fault,
auspex green only for 'done'. Cardo Bold (old-style serif) for titles and numerals, Fira Sans for rows.
No logos, characters, emblems or game art.
Layout: LEFT a CHECKLIST of all four fixes that fills in: the current row is a lit brass bar, finished rows get a
stamped green tick. RIGHT a tall 'data slate' card: the fix title, then three order lines that SLIDE in from the right
one after another; the key line gets a furnace-orange bar that pulses. The fault plate sits at the BOTTOM LEFT for the
whole video. The reason line fades in along the foot of the slate.
Motion: turning cog, auspex sweep, falling sparks, slide-ins, pulsing key bar, stamped ticks, slow push-in.
Music: low march: fifth drone, a muffled drum on beats one and three, a distant bell every second bar.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "dow4_crashing_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
CARDO = GF + "/cardo/Cardo-Bold.ttf"; FIRA = GF + "/firasans/"
def ser(s): return font(CARDO, s)
def fb(s): return font(FIRA + "FiraSans-Bold.ttf", s)
def fm(s): return font(FIRA + "FiraSans-Medium.ttf", s)

SOOT = (18, 19, 22); STEEL = (46, 50, 56); PARCH = (238, 228, 204); BRASS = (190, 150, 78); FURN = (255, 138, 40)
RED = (222, 62, 48); GREEN = (112, 214, 140); DIM = (142, 144, 148); SLATE = (28, 31, 36)

FAULT = "CRASHING ON PC"; FAULT2 = "Error 0x11C7  \u00b7  Necron crash  \u00b7  crash on startup"
VOICE, SPEED = "af_heart", 1.14
STEPS = [
    dict(short="Install Patch 2", title="Install Patch 2 first", key=0,
         rows=["Steam \u203a Library \u203a Dawn of War IV \u203a Update", "No update showing? Restart Steam", "Patch 2: December 17, 2026"],
         why="Why: Patch 2 fixed a Necron teleport crash on certain graphics cards.",
         say="Dawn of War four crashing on PC? Update first. Patch two, from December seventeenth, fixed a crash from Necron teleportation "
             "on certain graphics cards. If Steam shows no update, restart Steam."),
    dict(short="Error 0x11C7: Smart App Control", title="Error 0x11C7 when you press Play", key=2,
         rows=["Windows Security \u203a App & browser control", "Smart App Control settings", "Select Off, then start the game"],
         why="Note: on older Windows 11 builds, Off cannot be undone without a reset.",
         say="Error zero x one one C seven when you press Play points at Smart App Control blocking the game. "
             "Open Windows Security, App and browser control, Smart App Control settings, and select Off. "
             "On older Windows eleven builds, you cannot turn it back on without a reset."),
    dict(short="Let Windows manage the paging file", title="Let Windows manage the paging file", key=2,
         rows=["Windows + R \u203a sysdm.cpl \u203a Advanced", "Performance \u203a Settings \u203a Advanced \u203a Change", "Tick: Automatically manage paging file size"],
         why="Why: the game lists 16 GB of RAM as the minimum and leans on the paging file.",
         say="Crashing in the middle of a battle is often memory. Press Windows plus R, type sysdm dot C P L, "
             "then Advanced, Settings under Performance, Advanced, and Change. Tick Automatically manage paging file size, and restart."),
    dict(short="Verify files, overlay off", title="Verify files, overlay off, new driver", key=0,
         rows=["Properties \u203a Installed Files \u203a Verify integrity", "Properties \u203a General \u203a Steam Overlay off", "Install the newest graphics driver"],
         why="Why: one damaged file or an overlay hook can close the game with no message.",
         say="Still closing? In Steam, open Properties, Installed Files, and verify integrity of game files. "
             "Under General, switch the Steam Overlay off, then install the newest graphics driver."),
]
OUTRO = dict(say="Which of the four stopped your crashes? Tell me in the comments.")

W, H = 1920, 1080

def plates():
    rng = np.random.default_rng(11)
    im = Image.new("RGB", (W + 140, H + 100), SOOT); d = ImageDraw.Draw(im)
    for gy in range(0, H + 100, 270):
        for gx in range(-60 + (gy // 270 % 2) * 180, W + 140, 360):
            v = rng.uniform(-6, 6); c = tuple(int(STEEL[j] * 0.55 + v) for j in range(3))
            d.rectangle((gx + 3, gy + 3, gx + 357, gy + 267), fill=c)
            d.line((gx + 3, gy + 4, gx + 357, gy + 4), fill=tuple(k + 14 for k in c), width=2)
            for bx, by in ((gx + 22, gy + 22), (gx + 338, gy + 22), (gx + 22, gy + 248), (gx + 338, gy + 248)):
                d.ellipse((bx - 6, by - 6, bx + 6, by + 6), fill=tuple(k + 26 for k in c))
                d.ellipse((bx - 6, by - 4, bx + 4, by + 6), fill=tuple(max(0, k - 10) for k in c))
    arr = np.asarray(im).astype(np.float32)
    arr += rng.normal(0, 3.5, arr.shape[:2])[..., None]
    yy = np.linspace(0, 1, arr.shape[0])[:, None, None]; xx = np.linspace(0, 1, arr.shape[1])[None, :, None]
    arr = arr * (0.62 + 0.38 * (1 - np.abs(xx - 0.5) * 1.2)) + np.array((60, 26, 4), np.float32) * (yy ** 3)
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = plates()
_r = np.random.default_rng(4)
SPARKS = [(_r.uniform(0, W), _r.uniform(0, 1), _r.uniform(0.05, 0.11), _r.uniform(0, 6.28), _r.uniform(2, 5)) for _ in range(46)]

def cog(d, cx, cy, r, ang, col, teeth=18, w=7):
    pts = []
    for k in range(teeth * 4):
        a = ang + k * 2 * math.pi / (teeth * 4)
        rr = r if (k % 4) in (0, 1) else r * 0.9
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.line(pts + [pts[0]], fill=col, width=w, joint="curve")
    d.ellipse((cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62), outline=col, width=w)
    for k in range(6):
        a = ang + k * math.pi / 3
        d.line((cx + r * 0.2 * math.cos(a), cy + r * 0.2 * math.sin(a), cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)), fill=col, width=w)
    d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), outline=col, width=w)

def backdrop(tg):
    f = min(1.0, tg / max(1.0, STATE.get("total", 60)))
    im = pan(BG, W, H, f, zoom=0.06, dx=-0.5, dy=0.3)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    cog(d, 1500, 1010, 560, tg * 0.07, (190, 150, 78, 34), teeth=22, w=10)
    cog(d, 250, -40, 300, -tg * 0.12, (190, 150, 78, 26), teeth=14, w=8)
    # auspex ring
    ax, ay, ar = 1730, 150, 96
    d.ellipse((ax - ar, ay - ar, ax + ar, ay + ar), outline=(112, 214, 140, 90), width=3)
    d.ellipse((ax - ar * 0.55, ay - ar * 0.55, ax + ar * 0.55, ay + ar * 0.55), outline=(112, 214, 140, 60), width=2)
    sw = tg * 1.7
    for k in range(14):
        a = sw - k * 0.06
        d.line((ax, ay, ax + ar * math.cos(a), ay + ar * math.sin(a)), fill=(112, 214, 140, int(150 * (1 - k / 14))), width=4)
    for x, ph, sp, wob, sz in SPARKS:
        u = (ph + tg * sp) % 1.0
        y = -20 + u * (H + 40); xx = x + 26 * math.sin(u * 7 + wob)
        a = int(190 * math.sin(u * math.pi) * (0.6 + 0.4 * math.sin(tg * 6 + wob)))
        d.ellipse((xx - sz, y - sz, xx + sz, y + sz), fill=(255, 150, 50, max(0, a)))
    im.paste(ov, (0, 0), ov)
    return im

LX0, LX1 = 70, 800
def checklist(d, i, t, D, tg, final=False):
    d.text((LX0, 96), "WARHAMMER 40,000: DAWN OF WAR IV", font=fb(30), fill=BRASS, anchor="lm")
    d.text((LX0, 146), "PC (STEAM)  \u00b7  CRASH FIXES", font=fb(30), fill=DIM, anchor="lm")
    for k, s in enumerate(STEPS):
        cur = k == i and not final
        done = k < i or final or (cur and t > D * 0.88)
        y0 = 214 + k * 152; y1 = y0 + 128
        d.rectangle((LX0 + 5, y0 + 7, LX1 + 5, y1 + 7), fill=(8, 8, 10))
        if cur:
            g = 0.5 + 0.5 * math.sin(tg * 2.6)
            d.rectangle((LX0, y0, LX1, y1), fill=BRASS)
            d.rectangle((LX0, y0, LX1, y0 + 5), fill=(236, 204, 140))
            d.rectangle((LX0, y0, LX0 + 14, y1), fill=tuple(int(FURN[j] * (0.75 + 0.25 * g)) for j in range(3)))
        else:
            d.rectangle((LX0, y0, LX1, y1), fill=SLATE, outline=(70, 74, 82), width=3)
        cy = (y0 + y1) / 2
        d.text((LX0 + 76, cy - 4), str(k + 1), font=ser(84), fill=SOOT if cur else (DIM if not done else (92, 96, 102)), anchor="mm")
        tc = SOOT if cur else (PARCH if not done else (150, 152, 150))
        d.text((LX0 + 142, cy), s["short"], font=fit(s["short"], fb, 40, LX1 - LX0 - 250), fill=tc, anchor="lm")
        if done:
            p = 1.0 if (k < i or final) else (t - D * 0.88) / 0.35
            sc = 1.0 + 0.5 * (1 - ease(p))
            check(d, LX1 - 62, cy + 2, 54 * sc, p, (30, 90, 50) if cur else GREEN, w=12)

def fault(d, tg, ok=False):
    x0, y0, x1, y1 = LX0, 850, LX1, 1012
    d.rectangle((x0 + 5, y0 + 7, x1 + 5, y1 + 7), fill=(8, 8, 10))
    d.rectangle((x0, y0, x1, y1), fill=(34, 20, 20) if not ok else (18, 36, 26), outline=RED if not ok else GREEN, width=4)
    if ok:
        d.text((x0 + 30, y0 + 52), "ALL FOUR CHECKED", font=ser(58), fill=GREEN, anchor="lm")
        d.text((x0 + 30, y0 + 118), "Dawn of War IV  \u00b7  PC", font=fm(34), fill=PARCH, anchor="lm")
        return
    bl = 0.55 + 0.45 * math.sin(tg * 4.2)
    d.ellipse((x0 + 28, y0 + 34, x0 + 62, y0 + 68), fill=tuple(int(RED[j] * bl) for j in range(3)))
    d.text((x0 + 84, y0 + 50), FAULT, font=ser(60), fill=RED, anchor="lm")
    d.text((x0 + 30, y0 + 118), FAULT2, font=fit(FAULT2, fm, 34, x1 - x0 - 60), fill=PARCH, anchor="lm")

SX0, SX1, SY0, SY1 = 870, 1850, 250, 1012
def slate(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((SX0 + 8, SY0 + 10, SX1 + 8, SY1 + 10), fill=(6, 6, 8, 200))
    d.rectangle((SX0, SY0, SX1, SY1), fill=SLATE + (242,), outline=BRASS, width=4)
    for bx, by in ((SX0 + 22, SY0 + 22), (SX1 - 22, SY0 + 22), (SX0 + 22, SY1 - 22), (SX1 - 22, SY1 - 22)):
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=BRASS)
    q = 1.0 if first else ease(t / 0.4)
    a = int(255 * q)
    d.text((SX0 + 60, SY0 + 70), f"FIX {i + 1} OF 4", font=fb(34), fill=FURN + (a,), anchor="lm")
    f, lines = wrap(s["title"], ser, 76, SX1 - SX0 - 120, lines=2)
    for k, ln in enumerate(lines):
        d.text((SX0 + 60, SY0 + 150 + k * 84), ln, font=f, fill=PARCH + (a,), anchor="lm")
    ty = SY0 + 150 + len(lines) * 84 - 22
    d.line((SX0 + 60, ty, SX0 + 60 + int(420 * q), ty), fill=BRASS + (a,), width=4)
    base = ty + 82; last = 0
    for k, r in enumerate(s["rows"]):
        st = -9 if first else 0.55 + k * 0.85
        p = ease((t - st) / 0.5)
        if p <= 0: continue
        key = k == s["key"]
        y = base + k * (104 if len(lines) > 1 else 118); x = SX0 + 60 + int(110 * (1 - p)); al = int(255 * p)
        fr = fit(r, fb, 46, SX1 - SX0 - 170)
        if key and p >= 1:
            g = 0.5 + 0.5 * math.sin(tg * 3.6)
            d.rectangle((SX0 + 40, y - 46, SX1 - 40, y + 46), fill=FURN + (int(34 + 44 * g),), outline=FURN + (int(150 + 100 * g),), width=4)
        d.rectangle((x, y - 22, x + 12, y + 22), fill=(FURN if key else BRASS) + (al,))
        d.text((x + 36, y), r, font=fr, fill=(PARCH if not key else (255, 226, 190)) + (al,), anchor="lm")
        last = st + 0.5
    ws = max(1.0 if first else last + 0.7, D * 0.58)
    p = ease((t - ws) / 0.6)
    if p > 0:
        fw, wl = wrap(s["why"], fm, 36, SX1 - SX0 - 120, lines=2)
        for k, ln in enumerate(wl):
            d.text((SX0 + 60, SY1 - 98 + k * 46 + (0 if len(wl) > 1 else 24)), ln, font=fw, fill=(206, 200, 184, int(255 * p)), anchor="lm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im)
    checklist(d, i, t, D, tg); fault(d, tg)
    slate(im, i, s, t, D, tg, i == 0)
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
    checklist(d, 4, t, D, tg, final=True); fault(d, tg, ok=t > 0.5)
    d.rectangle((SX0, SY0, SX1, SY1), fill=SLATE + (242,), outline=BRASS, width=4)
    d.text((SX0 + 60, SY0 + 90), "WORK DOWN THE LIST", font=fb(36), fill=FURN, anchor="lm")
    d.text((SX0 + 60, SY0 + 210), "Which fix stopped", font=ser(88), fill=PARCH, anchor="lm")
    d.text((SX0 + 60, SY0 + 320), "your crashes?", font=ser(88), fill=PARCH, anchor="lm")
    p = ease((t - 0.6) / 0.5)
    d.text((SX0 + 60 + int(80 * (1 - p)), SY0 + 470), "Comment the number below", font=fb(50), fill=BRASS + (int(255 * p),), anchor="lm")
    return im.convert("RGB")

def bed_march(tt):
    beat = 0.75; ph = tt % beat; bi = (tt // beat).astype(int) % 4
    dr = np.sin(2 * np.pi * (58 + 9 * np.sin(tt * 0.21)) * tt) + 0.6 * np.sin(2 * np.pi * 87.3 * tt) + 0.3 * np.sin(2 * np.pi * 116.5 * tt)
    drum = np.sin(2 * np.pi * (44 + 60 * np.exp(-ph * 26)) * ph) * np.exp(-ph * 6) * np.isin(bi, (0, 2))
    tap = np.sin(2 * np.pi * 180 * ph) * np.exp(-ph * 30) * (bi == 3) * 0.3
    b2 = tt % (beat * 8)
    bell = (np.sin(2 * np.pi * 349.2 * b2) + 0.5 * np.sin(2 * np.pi * 698.5 * b2 + 0.4) + 0.3 * np.sin(2 * np.pi * 932.3 * b2)) * np.exp(-b2 * 1.3) * 0.16
    return dr * 0.3 * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 6.0) ** 2) + drum * 0.6 + tap + bell

def thumb(path):
    STATE["total"] = 60
    im = backdrop(9.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rectangle((48, 44, 430, 108), fill=BRASS); d.text((239, 76), "DAWN OF WAR 4  \u00b7  PC", font=fb(32), fill=SOOT, anchor="mm")
    d.text((48, 250), "CRASH FIX", font=ser(170), fill=PARCH, anchor="lm")
    d.text((48, 420), "0x11C7", font=ser(150), fill=RED, anchor="lm")
    d.rectangle((48, 540, 470, 640), fill=SLATE, outline=FURN, width=5); d.text((259, 588), "4 FIXES", font=ser(70), fill=FURN, anchor="mm")
    im.save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 3.4, 15, 19.0)),
                       ("c", step_draw(2, STEPS[2], 12.5, 14, 40.0)), ("d", step_draw(3, STEPS[3], 1.2, 12, 46.0)), ("e", outro_draw(2.5, 4, 60.0))):
            im.convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_march, -30)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
