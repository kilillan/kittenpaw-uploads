"""Field-ops theme (military shooter anticheat errors, e.g. Battlefield 6 EA Javelin).
Usage: bf6_make.py
Look: dark olive field map with drifting topographic contour lines and dust, sand/khaki stencil type (Anton + Fira Sans + Anonymous Pro).
Layout: full-width step banner on top (stencil FIX chip, title, 4 progress pips); menu path as a chain of 'waypoint' boxes
that slide in one by one, the key waypoint zooms and pulses signal orange then gets a tick; error code on a hazard-striped
alert card in the right column with a blinking red LED; 'why' strip at the bottom with a rotating radar sweep.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

O = f"{B}/bf6_javelin_EN"; os.makedirs(O, exist_ok=True)
def anton(s): return font(f"{GF}/anton/Anton-Regular.ttf", s)
def fira(s): return font(f"{GF}/firasans/FiraSans-Bold.ttf", s) if os.path.exists(f"{GF}/firasans/FiraSans-Bold.ttf") else font(f"{GF}/dmsans/DMSans[opsz,wght].ttf", s, 700)
def mono(s): return font(f"{GF}/anonymouspro/AnonymousPro-Bold.ttf", s) if os.path.exists(f"{GF}/anonymouspro/AnonymousPro-Bold.ttf") else font("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", s)

OLIVE = (34, 40, 26); OLIVE2 = (52, 60, 38); INK = (14, 16, 10); SAND = (226, 210, 170); KHAKI = (168, 156, 112)
SIGNAL = (255, 128, 32); RED = (226, 54, 44); GREEN = (120, 200, 90); DIM = (110, 112, 86)

CODE = "EA Javelin anticheat encountered an error (94)"
VOICE, SPEED = "am_michael", 1.05
STEPS = [
    dict(title="Run the EA app as administrator", short="Admin", rows=[["EA app", "Right-click", "Run as administrator"], ["Library", "Battlefield 6", "Play"]], key=(0, 2),
         why="The anticheat service needs admin rights to start",
         say="Close the game and the EA app. Right-click the EA app, choose Run as administrator, and launch Battlefield from there, even if you own it on Steam. The anticheat needs admin rights to start."),
    dict(title="Reinstall EA Javelin anticheat", short="Reinstall", rows=[["C:\\Program Files\\EA\\AC"], ["EAAntiCheat.Installer.exe", "Run as administrator"], ["Battlefield 6", "Uninstall", "Install"]], key=(2, 2),
         why="A fresh install replaces a damaged anticheat service",
         say="Next, reinstall the anticheat. In C, Program Files, E A, A C, run the installer as administrator, pick Battlefield 6, Uninstall, then Install, and restart."),
    dict(title="Repair the game files", short="Repair", rows=[["EA app: Library", "Battlefield 6", "Manage", "Repair"], ["Steam: Properties", "Installed Files", "Verify integrity"]], key=(0, 3),
         why="One broken file is enough to stop the check",
         say="Then repair the game. In the EA app: Library, Battlefield 6, Manage, Repair. On Steam, verify integrity of game files."),
    dict(title="Secure Boot on, blocked tools off", short="Secure Boot", rows=[["Win + R", "msinfo32", "Secure Boot State: On"], ["Close", "AutoHotkey / Interception / reWASD"]], key=(0, 2),
         why="Battlefield 6 checks Secure Boot and blocks key remappers",
         say="Finally, run m s info 32 and check that Secure Boot State says On. And close AutoHotkey, Interception or re WASD, which the anticheat blocks."),
]
HOOK = "Battlefield 6 says E A Javelin anticheat encountered an error, ninety four? Fix one."
OUTRO = dict(title="Admin  ›  Reinstall  ›  Repair  ›  Secure Boot", tip="Launch from the EA app every time while you test",
             say="Which fix got you back into a match? Tell me in the comments.")

W, H = 1920, 1080

def field(W, H, seed=5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(seed)
    z = np.zeros((H, W), np.float32)
    for _ in range(6):
        fx, fy = rng.uniform(1.5, 4.5, 2); px, py = rng.uniform(0, 6.28, 2)
        z += np.sin(xx / W * fx * 6.28 + px) * np.cos(yy / H * fy * 6.28 + py) / 6
    r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .5) / H) ** 2)
    base = np.array(OLIVE2, np.float32) * (1 - r[..., None]) + np.array(INK, np.float32) * r[..., None]
    lines = (np.abs(((z * 9) % 1) - 0.5) < 0.035).astype(np.float32)
    base += lines[..., None] * np.array((26, 30, 18), np.float32)
    base += rng.integers(-3, 4, (H, W))[..., None]
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.line([(x, 0), (x, H)], fill=(44, 50, 34), width=1)
    for y in range(0, H, 120): d.line([(0, y), (W, y)], fill=(44, 50, 34), width=1)
    return im

BG = field(int(W * 1.12), int(H * 1.12))
DUST = np.random.default_rng(2).uniform(0, 1, (70, 3))

def dust(im, tg):
    d = ImageDraw.Draw(im)
    for x, y, s in DUST:
        px = ((x + tg * 0.012 * (0.5 + s)) % 1) * W; py = ((y + math.sin(tg * 0.5 + x * 9) * 0.01) % 1) * H
        r = 1.2 + s * 2.2; d.ellipse((px - r, py - r, px + r, py + r), fill=(120, 116, 84))

def hazard(d, x0, y0, x1, y1):
    w, h = int(x1 - x0), int(y1 - y0)
    st = Image.new("RGB", (w, h), SIGNAL); sd = ImageDraw.Draw(st)
    k = -h
    while k < w:
        sd.polygon([(k, h), (k + 22, h), (k + 22 + h, 0), (k + h, 0)], fill=INK); k += 44
    d._image.paste(st, (int(x0), int(y0)))

def alert(im, tg, ok=0.0):
    x0, y0, x1, y1 = 1390, 230, 1840, 660
    lay = Image.new("RGBA", (x1 - x0, y1 - y0 + 40), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rectangle((0, 0, x1 - x0, y1 - y0), fill=(20, 22, 14, 236), outline=KHAKI + (255,), width=3)
    hazard(ld, 0, 0, x1 - x0, 34)
    ld.rectangle((0, 0, x1 - x0, 34), outline=KHAKI + (255,), width=3)
    blink = 0.35 + 0.65 * (math.sin(tg * 6) > -0.2)
    ld.ellipse((26, 62, 50, 86), fill=tuple(int(c * blink) for c in RED) + (255,))
    ld.text((64, 74), "ANTICHEAT ALERT", font=fira(28), fill=SAND + (255,), anchor="lm")
    f, ll = wrap(CODE, mono, 40, x1 - x0 - 52, 4)
    yy = 130
    for l in ll: ld.text((26, yy), l, font=f, fill=(255, 236, 200, 255), anchor="lm"); yy += int(f.size * 1.25)
    ld.text((26, y1 - y0 - 30), "Battlefield 6 · PC", font=fira(26), fill=KHAKI + (255,), anchor="lm")
    im.paste(lay, (x0, y0), lay)

def banner(im, i, title, t, first):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 170), fill=(18, 20, 12)); d.rectangle((0, 168, W, 174), fill=SIGNAL)
    p = 1 if first else ease(t / 0.4)
    ox = int(-300 * (1 - p))
    d.rectangle((60 + ox, 38, 300 + ox, 132), fill=SAND)
    d.text((180 + ox, 85), f"FIX {i + 1}/4", font=anton(58), fill=INK, anchor="mm")
    f = fit(title.upper(), anton, 84, 1220)
    d.text((340 + ox + int(60 * (1 - p)), 86), title.upper(), font=f, fill=SAND, anchor="lm")
    for k in range(4):
        cx = 1690 + k * 50; col = GREEN if k < i else (SIGNAL if k == i else DIM)
        d.rectangle((cx - 16, 70, cx + 16, 102), fill=col)

def waypoints(im, rows, key, t, t0, area=(70, 250, 1340, 840), per=0.42):
    """chain of boxes; each box slides in, key box zooms and pulses; returns finish time."""
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = area
    nrows = len(rows); gap = 34; arrow = 46
    fz = 46
    while fz > 22 and max(sum(tl(c, mono(fz)) + 56 for c in r) + arrow * (len(r) - 1) for r in rows) > (x1 - x0): fz -= 2
    f = mono(fz); bh = int(fz * 2.1)
    total_h = nrows * bh + (nrows - 1) * (gap + 30)
    yy = y0 + ((y1 - y0) - total_h) // 2
    idx = 0; t_done = t0 + sum(len(r) for r in rows) * per
    for ri, r in enumerate(rows):
        xx = x0
        d.text((x0 - 4, yy - 20), f"ROUTE {ri + 1}", font=fira(22), fill=DIM, anchor="lb")
        for ci, c in enumerate(r):
            st = t0 + idx * per; p = ease((t - st) / 0.3)
            w = tl(c, f) + 56
            if p > 0:
                iskey = (ri, ci) == tuple(key)
                kp = ease((t - t_done) / 0.4) if iskey else 0
                z = 1 + 0.10 * kp + 0.025 * math.sin(t * 6) * kp
                cx = xx + w / 2 - 40 * (1 - p); cy = yy + bh / 2
                fill = SIGNAL if kp > 0.5 else (30, 34, 22)
                d.rectangle((cx - w * z / 2, cy - bh * z / 2, cx + w * z / 2, cy + bh * z / 2), fill=fill, outline=SAND if not iskey else SIGNAL, width=3)
                d.text((cx, cy), c, font=f, fill=INK if kp > 0.5 else SAND, anchor="mm")
                if kp > 0:
                    tx = cx + w * z / 2 + 34; tq = ease((t - t_done - 0.3) / 0.4)
                    if tq > 0 and ci == len(r) - 1:
                        d.rectangle((tx - 24, cy - 24, tx + 24, cy + 24), fill=GREEN); check(d, tx, cy, 26, tq, INK, 6)
                if ci < len(r) - 1 and p >= 1:
                    ax = xx + w + 8
                    d.polygon([(ax, cy - 14), (ax + 22, cy), (ax, cy + 14)], fill=SIGNAL)
            xx += w + arrow; idx += 1
        yy += bh + gap + 30
    return t_done

def radar(im, cx, cy, r, tg):
    d = ImageDraw.Draw(im)
    for k in (1, 0.66, 0.33): d.ellipse((cx - r * k, cy - r * k, cx + r * k, cy + r * k), outline=(80, 110, 60), width=2)
    a = tg * 2.2
    for q in range(14):
        aa = a - q * 0.06; c = tuple(int(v * (1 - q / 14)) for v in GREEN)
        d.line([(cx, cy), (cx + r * math.cos(aa), cy + r * math.sin(aa))], fill=c, width=3)

def why(im, txt, t, start, tg):
    p = ease((t - start) / 0.5)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 900, W, H), fill=(18, 20, 12)); d.rectangle((0, 898, W, 902), fill=KHAKI)
    radar(im, 120, 990, 62, tg)
    if p > 0:
        col = tuple(int(c * p + 18 * (1 - p)) for c in SAND)
        d.text((220, 960), "WHY IT WORKS", font=fira(26), fill=tuple(int(c * p + 18 * (1 - p)) for c in SIGNAL), anchor="lm")
        d.text((220 + int(30 * (1 - p)), 1012), txt, font=fit(txt, fira, 44, 1600), fill=col, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.3, dy=0.15); dust(im, tg)
    first = i == 0
    t0 = -3.2 if first else 0.5
    td = waypoints(im, s["rows"], s["key"], t, t0)
    banner(im, i, s["title"], t, first)
    alert(im, tg)
    why(im, s["why"], t, max(1.2 if not first else 0.3, min(D * 0.55, td + 0.3)), tg)
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.3, dy=0.15); dust(im, tg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 170), fill=(18, 20, 12)); d.rectangle((0, 168, W, 174), fill=GREEN)
    d.text((W // 2 - 220, 86), "MISSION CHECKLIST", font=anton(80), fill=SAND, anchor="mm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.35) / 0.35)
        if p <= 0: continue
        y = 270 + k * 140; x = 90 + int(-200 * (1 - p))
        d.rectangle((x, y, x + 1180, y + 110), fill=(30, 34, 22), outline=SAND, width=3)
        d.rectangle((x + 20, y + 20, x + 90, y + 90), fill=GREEN); check(d, x + 55, y + 55, 40, min(1, p * 1.4), INK, 7)
        d.text((x + 120, y + 55), f"{k + 1}. {s['title']}", font=fit(f"{k + 1}. {s['title']}", fira, 50, 1030), fill=SAND, anchor="lm")
    alert(im, tg)
    why(im, OUTRO["tip"], t, 1.0, tg)
    return im

def thumb():
    TW, TH = 1280, 720
    im = field(TW, TH, seed=9); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, TW, 96), fill=(18, 20, 12)); d.rectangle((0, 94, TW, 100), fill=SIGNAL)
    d.text((40, 50), "BATTLEFIELD 6  ·  PC", font=anton(58), fill=SAND, anchor="lm")
    f = fit("JAVELIN", anton, 250, 760)
    d.text((48, 268), "JAVELIN", font=f, fill=INK, anchor="lm"); d.text((40, 260), "JAVELIN", font=f, fill=SAND, anchor="lm")
    d.text((44, 450), "ANTICHEAT ERROR", font=fit("ANTICHEAT ERROR", anton, 120, 760), fill=SIGNAL, anchor="lm")
    hazard(d, 40, 540, 760, 566)
    d.text((44, 630), "4 fixes that work", font=fira(56), fill=SAND, anchor="lm")
    # generic shield with crack
    cx, cy = 1030, 330
    pts = [(cx - 170, cy - 200), (cx + 170, cy - 200), (cx + 170, cy + 10), (cx, cy + 210), (cx - 170, cy + 10)]
    d.polygon(pts, fill=(30, 34, 22), outline=SAND); d.line(pts + [pts[0]], fill=SAND, width=10)
    d.line([(cx - 20, cy - 190), (cx + 30, cy - 80), (cx - 30, cy), (cx + 20, cy + 110)], fill=RED, width=12)
    st = Image.new("RGBA", (400, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle((4, 4, 396, 136), fill=GREEN, outline=SAND, width=6)
    sd.text((200, 72), "FIXED", font=anton(100), fill=INK, anchor="mm")
    st = st.rotate(8, expand=True, resample=Image.BICUBIC); im.paste(st, (820, 520), st)
    im.save(f"{O}/bf6_javelin_EN_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + " " + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 0.9)); drawers.append(outro_draw)
    out, tot, marks = render(O, "bf6_javelin_EN", W, H, parts, drawers, bed_drone, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
