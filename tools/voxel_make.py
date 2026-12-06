"""Voxel quest-log theme (Roblox Error Code 279, failed to connect). English.
Usage: voxel_make.py
Look: sky-blue gradient with chunky isometric voxel cubes (grass, dirt, stone) drifting, bright primary accents, chunky
Archivo Black + DM Sans. No logos, characters or avatars. Layout: game HUD. Error modal TOP-CENTER ('Disconnected',
Error Code: 279). LEFT = 'QUEST LOG' panel listing the 4 fixes with an XP progress bar that fills step by step; the current
quest expands with its objectives that tick in; a '+25 XP' pop floats up when an objective completes. RIGHT = a voxel island
that gains blocks as the fixes progress. Light motion: cubes bob, XP pops, bar fills.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "roblox_279_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def arc(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
DM = GF + "/dmsans/DMSans[opsz,wght].ttf"
def dmb(s): return font(DM, s, 700)

SKY1 = (120, 200, 255); SKY2 = (200, 236, 255); INK = (24, 30, 48); GREEN = (90, 200, 80); DIRT = (150, 100, 60); STONE = (150, 156, 168)
GOLD = (255, 200, 40); RED = (240, 70, 70); WHITE = (255, 255, 255); PANEL = (30, 38, 64)

CODE = "Error Code: 279"
VOICE, SPEED = "am_michael", 1.03
STEPS = [
    dict(title="Check your connection", obj=["Restart your router and PC", "Use Ethernet if you can", "Turn off VPN or proxy"],
         why="279 means the game server never answered",
         say="Roblox error code two seven nine means you couldn't connect to the game server. Start with your connection. Restart the router and PC, use Ethernet if you can, and switch off any VPN or proxy."),
    dict(title="Allow Roblox through the firewall", obj=["Windows Security", "Firewall & network protection", "Allow an app through firewall", "Tick Roblox: Private + Public"],
         why="A blocked app can't reach the server at all",
         say="Next, the firewall. In Windows Security, open Firewall and network protection, Allow an app through firewall, and tick Roblox for private and public networks."),
    dict(title="Switch app or browser, drop add-ons", obj=["Try the Roblox app instead of the browser", "Or a different browser", "Turn off ad-blocker add-ons"],
         why="Add-ons can block the game's connection",
         say="Still failing? Try joining from the Roblox app, or a different browser, and turn off ad blockers. Some add-ons block the connection."),
    dict(title="Open the Roblox UDP ports", obj=["Router settings > Port forwarding", "UDP 49152 to 65535", "Save, then restart the router"],
         why="Roblox uses this UDP range for game traffic",
         say="Last, if you manage your router, allow U D P ports four nine one five two to six five five three five. That's the range Roblox uses for game traffic."),
]
OUTRO = dict(tip="Only one game fails? Its server may be down",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def sky(W, H):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = np.array(SKY1, np.float32) * (1 - yy) + np.array(SKY2, np.float32) * yy
    return Image.fromarray(np.repeat(arr, W, axis=1).clip(0, 255).astype(np.uint8))
SKY = sky(W, H)

def cube(d, cx, cy, s, top, side=None):
    side = side or tuple(int(c * 0.75) for c in top)
    side2 = tuple(int(c * 0.6) for c in top)
    h = s * 0.5
    T = [(cx, cy - h), (cx + s, cy), (cx, cy + h), (cx - s, cy)]
    L = [(cx - s, cy), (cx, cy + h), (cx, cy + h + s), (cx - s, cy + s)]
    R = [(cx + s, cy), (cx, cy + h), (cx, cy + h + s), (cx + s, cy + s)]
    d.polygon(L, fill=side, outline=INK); d.polygon(R, fill=side2, outline=INK); d.polygon(T, fill=top, outline=INK)

rng = np.random.default_rng(7)
DRIFT = [(rng.uniform(0, W), rng.uniform(0, 500), rng.uniform(18, 40), rng.uniform(0, 6), [GREEN, STONE, GOLD][k % 3]) for k in range(10)]

def drift(im, tg):
    d = ImageDraw.Draw(im)
    for (x, y, s, ph, col) in DRIFT:
        xx = (x + tg * 20 * (s / 30)) % (W + 100) - 50
        cube(d, xx, y + 10 * math.sin(tg + ph), s, col)

def island(im, level, tg):
    d = ImageDraw.Draw(im)
    bx, by, s = 1480, 640, 46
    blocks = []
    for gx in range(-3, 4):
        for gy in range(-3, 4):
            if abs(gx) + abs(gy) > 4: continue
            blocks.append((gx, gy, 0))
    extra = [(0, 0, 1), (1, 0, 1), (0, 1, 1), (-1, 0, 1), (0, -1, 1), (1, 1, 1), (0, 0, 2), (1, 0, 2), (0, 0, 3)]
    n_extra = int(len(extra) * level)
    blocks += extra[:n_extra]
    blocks.sort(key=lambda b: (b[0] + b[1], b[2]))
    bob = 6 * math.sin(tg * 1.2)
    for (gx, gy, gz) in blocks:
        cx = bx + (gx - gy) * s; cy = by + (gx + gy) * s * 0.5 - gz * s + bob
        top = GREEN if gz == 0 else (STONE if gz < 3 else GOLD)
        cube(d, cx, cy, s, top, DIRT if gz == 0 else None)

def modal(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 640, 30, 1280, 200
    d.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), 26, fill=(0, 0, 0))
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=PANEL, outline=GOLD if ok else RED, width=6)
    if ok:
        d.text(((x0 + x1) / 2, 115), "Connected!", font=arc(64), fill=GREEN, anchor="mm")
    else:
        pr = 0.5 + 0.5 * math.sin(tg * 4)
        d.text(((x0 + x1) / 2, 82), "Disconnected", font=arc(48), fill=(255, int(120 + 80 * pr), 120), anchor="mm")
        d.text(((x0 + x1) / 2, 150), CODE, font=arc(44), fill=WHITE, anchor="mm")

def questlog(im, cur, t, first, done_all=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 50, 240, 1080, 1040
    d.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), 30, fill=(0, 0, 0))
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=PANEL, outline=INK, width=4)
    d.text((x0 + 40, y0 + 50), "QUEST LOG", font=arc(44), fill=GOLD, anchor="lm")
    # xp bar
    prog = (4 if done_all else cur + (min(1, t / 3) if not first else 0.2)) / 4
    d.rounded_rectangle((x0 + 420, y0 + 30, x1 - 40, y0 + 72), 21, fill=(60, 70, 100))
    d.rounded_rectangle((x0 + 420, y0 + 30, x0 + 420 + (x1 - 40 - x0 - 420) * prog, y0 + 72), 21, fill=GREEN)
    d.text(((x0 + 420 + x1 - 40) / 2, y0 + 51), f"XP {int(prog * 100)}%", font=arc(26), fill=WHITE, anchor="mm")
    y = y0 + 110
    for k, s in enumerate(STEPS):
        active = k == cur and not done_all; done = k < cur or done_all
        hh = 90
        if active: hh = 90 + 70 * len(s["obj"])
        d.rounded_rectangle((x0 + 30, y, x1 - 30, y + hh - 12), 18, fill=(48, 60, 96) if active else (38, 48, 78), outline=GOLD if active else None, width=4)
        bx = x0 + 60
        d.rounded_rectangle((bx, y + 18, bx + 44, y + 62), 8, fill=GREEN if done else (GOLD if active else (70, 80, 110)))
        if done: check(d, bx + 22, y + 40, 32, 1.0, WHITE, 6)
        else: d.text((bx + 22, y + 40), str(k + 1), font=arc(28), fill=INK, anchor="mm")
        d.text((bx + 70, y + 40), s["title"], font=fit(s["title"], arc, 38, x1 - x0 - 200), fill=WHITE if (active or done) else (150, 160, 190), anchor="lm")
        if active:
            t0 = -10 if first else 0.6
            for j, o in enumerate(s["obj"]):
                q = ease((t - t0 - j * 0.6) / 0.35)
                if q <= 0: continue
                yy = y + 110 + j * 70
                tick = ease((t - t0 - j * 0.6 - 0.35) / 0.3) if not first else 1
                d.rounded_rectangle((bx + 70, yy - 20, bx + 110, yy + 20), 6, outline=WHITE, width=3)
                if tick > 0: check(d, bx + 90, yy, 28, tick, GREEN, 5)
                d.text((bx + 130 + int(30 * (1 - q)), yy), o, font=fit(o, dmb, 34, 760), fill=WHITE, anchor="lm")
                if not first and 0 < (t - t0 - j * 0.6 - 0.6) < 0.8:
                    pp = (t - t0 - j * 0.6 - 0.6) / 0.8
                    d.text((x1 - 110, yy - 50 * pp), "+25 XP", font=arc(30), fill=GOLD, anchor="mm")
        y += hh + 6

def why(im, txt, t, start, pre="WHY: "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, dmb, 32, 700)
    x0 = 1130; y0 = 940 + int(40 * (1 - p))
    d.rounded_rectangle((x0, y0, 1880, y0 + 90), 24, fill=GOLD, outline=INK, width=4)
    d.text((x0 + 30, y0 + 45), s, font=f, fill=INK, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = SKY.copy()
    drift(im, tg)
    first = i == 0
    island(im, (i + min(1, t / D)) / 4, tg)
    modal(im, tg)
    questlog(im, i, t, first)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = SKY.copy()
    drift(im, tg)
    island(im, 1.0, tg)
    modal(im, tg, ok=t > 0.8)
    questlog(im, 4, t, False, done_all=True)
    why(im, OUTRO["tip"], t, 1.3, pre="TIP: ")
    return im

def thumb():
    TW, TH = 1280, 720
    im = sky(TW, TH); d = ImageDraw.Draw(im)
    for (gx, gy) in [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        cube(d, 1010 + (gx - gy) * 50, 470 + (gx + gy) * 25, 50, GREEN, DIRT)
    cube(d, 1010, 420, 50, STONE); cube(d, 1010, 370, 50, GOLD)
    d.rounded_rectangle((50, 40, 330, 110), 20, fill=PANEL); d.text((190, 75), "ROBLOX", font=arc(44), fill=GOLD, anchor="mm")
    d.text((50, 220), "ERROR", font=arc(140), fill=INK, anchor="lm")
    d.text((50, 390), "CODE 279", font=arc(140), fill=RED, anchor="lm", stroke_width=6, stroke_fill=WHITE)
    d.rounded_rectangle((50, 500, 640, 590), 24, fill=PANEL); d.text((345, 545), "FAILED TO CONNECT FIX", font=arc(40), fill=WHITE, anchor="mm")
    d.text((50, 660), "4 fixes for Windows PC", font=dmb(44), fill=INK, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_marimba, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
