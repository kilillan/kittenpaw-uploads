"""Graphite-and-amber hard drive theme (Steam disk write error). English.
Usage: diskwrite_make.py
Look: graphite workshop background with a faint brushed-metal grain and blueprint ticks, amber + teal accents, Fira Sans + Anonymous Pro.
Layout: SPLIT SCREEN. Left = symptom panel: mock error dialog with the exact message (always visible, error sits LEFT-MIDDLE)
and a spinning drive platter whose read head sweeps. Right = fix panel: giant outlined step number, title rises from below,
menu path as a vertical list where each item slides in from the right and gets a teal checkmark tick; key item pulses amber.
Light motion: slow pan over the grain, spinning platter, pulsing key item.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "steam_diskwrite_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
FS = GF + "/firasans/"
def blk(s): return font(FS + "FiraSans-Black.ttf", s)
def bld(s): return font(FS + "FiraSans-Bold.ttf", s)
def med(s): return font(FS + "FiraSans-Medium.ttf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

GRAPH = (30, 32, 36); PANEL = (42, 45, 51); INK = (238, 236, 230); AMBER = (255, 176, 46); TEAL = (40, 200, 180)
DIM = (130, 134, 142); RED = (236, 84, 70)

CODE = "DISK WRITE ERROR"
MSG = "An error occurred while updating"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Clear the download cache", rows=["Steam menu (top left)", "Settings", "Downloads", "Clear Download Cache", "Clear Cache"], key=3,
         why="Throws away half-written download chunks",
         say="Fix one: clear the download cache. Open the Steam menu, Settings, Downloads, then Clear Download Cache. That throws away half-written download chunks that keep failing."),
    dict(title="Repair the library folder", rows=["Steam menu", "Settings", "Storage", "pick the drive", "... menu", "Repair Folder"], key=5,
         why="Resets Steam's permissions on that folder",
         say="Still failing? Go to Settings, Storage, choose the drive the game lives on, open the three dot menu and pick Repair Folder. Steam resets its permissions on that folder."),
    dict(title="Verify integrity of game files", rows=["Library", "right-click the game", "Properties", "Installed Files", "Verify integrity of game files"], key=4,
         why="Replaces only the files that are broken",
         say="Third, verify the game itself. Right-click it in your Library, Properties, Installed Files, Verify integrity of game files. Only the broken files get downloaded again."),
    dict(title="Admin rights + antivirus exclusion", rows=["Right-click Steam", "Run as administrator", "Windows Security", "Virus & threat protection", "Exclusions: add Steam folder"], key=4,
         why="Antivirus often locks files mid-write",
         say="Last, run Steam as administrator, and add your Steam folder to the exclusions in Windows Security. Antivirus scanners often lock a file right while Steam is writing it."),
]
HOOK = "Steam says disk write error? "
OUTRO = dict(tip="Also check the drive has free space for the full update",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def grain(W, H, seed=21):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H, W)).astype(np.float32)
    k = np.ones(31, np.float32) / 31
    n = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, n) * 6
    arr = np.zeros((H, W, 3), np.float32) + np.array(GRAPH, np.float32) + n[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    arr += (np.exp(-(((xx - W * .75) / W) ** 2 + ((yy - H * .3) / H) ** 2) * 5) * 16)[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 60):
        d.line([(x, H - 18), (x, H)], fill=(255, 255, 255, 30), width=2)
        d.line([(x, 0), (x, 12 if x % 300 else 26)], fill=(255, 255, 255, 30), width=2)
    return im
BG = grain(int(W * 1.08), int(H * 1.08))

def platter(im, cx, cy, r, tg, heat):
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), fill=(24, 26, 30))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 126, 136))
    for k in range(10):
        rr = r * (0.3 + 0.07 * k); a = 40 + 10 * (k % 3)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, a), width=2)
    ang = tg * 4.0
    for k in range(3):
        a0 = math.degrees(ang) + k * 120
        d.pieslice((cx - r, cy - r, cx + r, cy + r), a0, a0 + 18, fill=(255, 255, 255, 40))
    d.ellipse((cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18), fill=(60, 64, 72))
    # read head sweep
    sw = 0.35 + 0.25 * math.sin(tg * 1.6)
    px, py = cx + r * 1.1, cy + r * 0.95
    hx = cx + r * (0.35 + sw * 0.6) * math.cos(-0.6); hy = cy + r * (0.35 + sw * 0.6) * math.sin(-0.6)
    d.line([(px, py), (hx, hy)], fill=(200, 204, 212), width=14)
    d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(80, 84, 92))
    col = RED if heat else TEAL
    d.ellipse((hx - 12, hy - 12, hx + 12, hy + 12), fill=col)

def dialog(im, tg, fixed):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 90, 780, 400
    pr = 3 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    d.rounded_rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), 22, outline=AMBER, width=3)
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=PANEL)
    d.rounded_rectangle((x0, y0, x1, y0 + 56), 18, fill=(56, 60, 68)); d.rectangle((x0, y0 + 30, x1, y0 + 56), fill=(56, 60, 68))
    d.text((x0 + 24, y0 + 28), "Steam - Error", font=med(26), fill=DIM, anchor="lm")
    for k, c in enumerate((RED, AMBER, TEAL)):
        d.ellipse((x1 - 110 + k * 32, y0 + 18, x1 - 90 + k * 32, y0 + 38), fill=c)
    d.text((x0 + 30, y0 + 110), MSG, font=med(34), fill=INK, anchor="lm")
    d.text((x0 + 30, y0 + 160), "[your game]", font=med(34), fill=DIM, anchor="lm")
    f = fit(CODE, blk, 84, x1 - x0 - 60)
    d.text((x0 + 30, y0 + 245), CODE, font=f, fill=TEAL if fixed else AMBER, anchor="lm")

def left(im, tg, fixed=False):
    dialog(im, tg, fixed)
    platter(im, 410, 720, 230, tg, not fixed)

def right(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    x0 = 880
    p = 1 if first else ease(t / 0.5)
    # giant outlined number
    num = str(i + 1)
    d.text((x0 + 10, 230 - 30 * (1 - p)), num, font=blk(300), fill=None, stroke_width=5, stroke_fill=AMBER, anchor="lm")
    d.text((x0 + 230, 160 - 40 * (1 - p)), f"FIX {i + 1} OF 4", font=bld(34), fill=AMBER, anchor="lm")
    f, lines = wrap(s["title"], blk, 74, 1860 - x0 - 230, lines=2)
    for k, ln in enumerate(lines):
        c = tuple(int(v * p + GRAPH[j] * (1 - p)) for j, v in enumerate(INK))
        d.text((x0 + 230, 235 + k * 80 + 40 * (1 - p)), ln, font=f, fill=c, anchor="lm")

def pathlist(im, s, t, t0):
    d = ImageDraw.Draw(im)
    rows = s["rows"]; n = len(rows)
    x0, y0 = 880, 420 if n <= 5 else 400
    step_h = 92 if n <= 5 else 80
    per = 0.36; t_done = t0 + n * per
    for k, r in enumerate(rows):
        q = ease((t - t0 - k * per) / 0.3)
        if q <= 0: continue
        y = y0 + k * step_h
        x = x0 + int(160 * (1 - q))
        iskey = k == s["key"]
        kp = ease((t - t_done) / 0.4) if iskey else 0
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        box = (x, y, x + 900, y + step_h - 14)
        fill = tuple(int(AMBER[j] * kp + PANEL[j] * (1 - kp)) for j in range(3)) if iskey else PANEL
        if kp > 0:
            d.rounded_rectangle((box[0] - 4 - 4 * pulse, box[1] - 4 - 4 * pulse, box[2] + 4 + 4 * pulse, box[3] + 4 + 4 * pulse), 18, outline=AMBER, width=3)
        d.rounded_rectangle(box, 14, fill=fill)
        d.text((x + 30, y + (step_h - 14) / 2), f"{k + 1:02d}", font=mono(30), fill=GRAPH if kp > 0.4 else DIM, anchor="lm")
        d.text((x + 100, y + (step_h - 14) / 2), r, font=fit(r, bld, 40, 660), fill=GRAPH if kp > 0.4 else INK, anchor="lm")
        cq = ease((t - t0 - k * per - 0.25) / 0.3)
        if cq > 0:
            check(d, x + 850, y + (step_h - 14) / 2, 34, cq, GRAPH if kp > 0.4 else TEAL, 7)
    return t_done

def whybar(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    y = 960 + int(40 * (1 - p))
    d.rounded_rectangle((880, y, 1860, y + 80), 40, fill=tuple(int(TEAL[j] * p + GRAPH[j] * (1 - p)) for j in range(3)))
    d.text((920, y + 40), "WHY: " + txt, font=fit("WHY: " + txt, bld, 36, 900), fill=GRAPH, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=-0.1)
    first = i == 0
    left(im, tg)
    right(im, i, s, t, first)
    td = pathlist(im, s, t, -10 if first else 0.5)
    whybar(im, s["why"], t, max(0.5 if first else 1.0, min(D * 0.5, td + 0.2)))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=-0.1)
    left(im, tg, fixed=True)
    d = ImageDraw.Draw(im)
    d.text((880, 170), "Try them in this order", font=blk(70), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 280 + k * 140; x = 880 + int(80 * (1 - p))
        d.rounded_rectangle((x, y, x + 980, y + 112), 18, fill=PANEL)
        d.text((x + 40, y + 56), str(k + 1), font=blk(64), fill=AMBER, anchor="lm")
        d.text((x + 120, y + 56), s["title"], font=fit(s["title"], bld, 44, 760), fill=INK, anchor="lm")
        check(d, x + 920, y + 56, 40, ease((t - 0.5 - k * 0.3) / 0.4), TEAL, 8)
    whybar(im, OUTRO["tip"], t, 1.5)
    return im

def thumb():
    TW, TH = 1280, 720
    im = grain(TW, TH, seed=3); d = ImageDraw.Draw(im)
    platter(im, 1010, 450, 200, 0.7, True)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 330, 110), 16, fill=AMBER); d.text((190, 75), "STEAM", font=blk(52), fill=GRAPH, anchor="mm")
    d.text((50, 230), "DISK WRITE", font=blk(150), fill=INK, anchor="lm")
    d.text((50, 380), "ERROR", font=blk(150), fill=AMBER, anchor="lm")
    d.rounded_rectangle((50, 500, 660, 600), 20, fill=TEAL)
    d.text((355, 550), "4 FIXES THAT WORK", font=blk(54), fill=GRAPH, anchor="mm")
    d.text((50, 660), "Install or update stuck? Fix it on PC", font=bld(40), fill=DIM, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_drone, -33)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
