"""Blueprint schematic theme (Windows error 0xc000007b). English.
Usage: blueprint_make.py
Look: deep blueprint blue with fine white grid, dimension ticks and a title block; chalk-white lines, safety-orange highlights;
Bitter (slab serif) for headings, Roboto for labels.
Layout: error dialog strip TOP-CENTER (code always visible). Left = CHECKLIST of the 4 fixes that fills in (box ticks when done,
current row expands with its sub-steps). Right = schematic: GAME.EXE block wired to component blocks (x86 runtime, x64 runtime,
DirectX, system files); the component the current fix repairs lights orange and its wire 'draws' itself, then flips white with a tick.
Light motion: slow drift of the grid, dashed wires flowing, pulsing highlight.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win_0xc000007b_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
BT = GF + "/bitter/Bitter[wght].ttf"; RB = GF + "/roboto/Roboto[wdth,wght].ttf"
def slab(s): return font(BT, s, 800)
def rob(s): return font(RB, s, 600)
def robb(s): return font(RB, s, 800)

BLUE = (16, 58, 120); BLUE2 = (24, 76, 150); LINE = (210, 228, 255); WHITE = (245, 250, 255); ORNG = (255, 140, 40); DIMW = (120, 160, 214)

CODE = "0xc000007b"
MSG = "The application was unable to start correctly"
VOICE, SPEED = "am_michael", 1.02
STEPS = [
    dict(title="Restart, then run as administrator", sub=["Restart the PC", "Right-click the game .exe", "Run as administrator"], comp=0,
         why="Clears locked files and gives the game full access",
         say="Error zero x c, zero zero zero zero zero seven b? Start simple. Restart the PC, then right-click the game and choose Run as administrator. That clears locked files and gives it full access."),
    dict(title="Install BOTH Visual C++ runtimes", sub=["Microsoft: latest supported Visual C++ downloads", "Install the x64 package", "Install the x86 package too", "Restart"], comp=1,
         why="A 64-bit game loading a 32-bit DLL causes this code",
         say="Most of the time, this code means a 64-bit program loaded a 32-bit file, or the other way round. Install the latest Visual C++ redistributable from Microsoft, both the x64 and the x86 package, then restart."),
    dict(title="Install the DirectX runtime", sub=["Microsoft: DirectX End-User Runtime Web Installer", "Run dxwebsetup.exe", "Restart"], comp=2,
         why="Older games need DirectX 9 files Windows skips",
         say="Older games also need legacy DirectX files that Windows doesn't include. Run Microsoft's DirectX end user runtime web installer, then restart."),
    dict(title="Repair game and system files", sub=["Steam: Properties > Installed Files > Verify", "Terminal (Admin): sfc /scannow", "Reinstall the game if it still fails"], comp=3,
         why="Replaces a damaged DLL with a clean copy",
         say="Still failing? Verify the game files in your launcher, and run s f c scan now in an admin terminal. Both swap damaged files for clean copies."),
]
COMPS = ["Restart + admin", "VC++ x86 + x64", "DirectX runtime", "Game + system files"]
OUTRO = dict(tip="Never download single DLL files from random sites",
             say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def bp(W, H):
    im = Image.new("RGB", (W, H), BLUE); d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 30): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14 if x % 150 else 34), width=1)
    for y in range(0, H, 30): d.line([(0, y), (W, y)], fill=(255, 255, 255, 14 if y % 150 else 34), width=1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 0.8
    arr = (np.asarray(im).astype(np.float32) * v[..., None]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(arr)
BG = bp(int(W * 1.06), int(H * 1.06))

def dialog(im, tg):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 420, 30, 1500, 150
    pr = 2 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    d.rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), outline=ORNG, width=3)
    d.rectangle((x0, y0, x1, y1), fill=(10, 36, 80))
    d.ellipse((x0 + 30, y0 + 30, x0 + 90, y0 + 90), fill=(220, 60, 60)); d.text((x0 + 60, y0 + 60), "x", font=robb(40), fill=WHITE, anchor="mm")
    d.text((x0 + 120, y0 + 42), MSG, font=fit(MSG, rob, 30, x1 - x0 - 150), fill=LINE, anchor="lm")
    d.text((x0 + 120, y0 + 92), f"({CODE})", font=robb(52), fill=ORNG, anchor="lm")

def checklist(im, cur, t, first):
    d = ImageDraw.Draw(im)
    x0, y = 60, 210
    for k, s in enumerate(STEPS):
        active = k == cur; done = k < cur
        h = 360 if active else 92
        if active:
            p = 1 if first else ease(t / 0.45)
            h = int(92 + (360 - 92) * p)
        d.rectangle((x0, y, x0 + 880, y + h), outline=ORNG if active else DIMW, width=3 if active else 2, fill=(20, 66, 138) if active else None)
        bx, by = x0 + 30, y + 22
        d.rectangle((bx, by, bx + 48, by + 48), outline=WHITE, width=4)
        if done or (cur >= 4):
            check(d, bx + 24, by + 26, 40, 1.0, ORNG, 7)
        d.text((bx + 80, by + 24), f"{k + 1}. {s['title']}", font=fit(s['title'], slab, 40, 700), fill=WHITE if (active or done) else DIMW, anchor="lm")
        if active and h > 150:
            t0 = -10 if first else 0.6
            for j, sb in enumerate(s["sub"]):
                q = ease((t - t0 - j * 0.45) / 0.35)
                if q <= 0: continue
                yy = y + 120 + j * 60
                if yy > y + h - 30: continue
                xs = bx + 80 + int(30 * (1 - q))
                d.line([(bx + 24, yy), (xs - 16, yy)], fill=DIMW, width=2)
                d.text((xs, yy), sb, font=fit(sb, rob, 34, 740), fill=tuple(int(LINE[c] * q + BLUE[c] * (1 - q)) for c in range(3)), anchor="lm")
        y += h + 18

def schematic(im, cur, t, tg):
    d = ImageDraw.Draw(im, "RGBA")
    ex0, ey0, ex1, ey1 = 1040, 470, 1300, 610
    d.rectangle((ex0, ey0, ex1, ey1), outline=WHITE, width=4, fill=(20, 66, 138))
    d.text(((ex0 + ex1) / 2, (ey0 + ey1) / 2 - 16), "GAME.EXE", font=robb(40), fill=WHITE, anchor="mm")
    d.text(((ex0 + ex1) / 2, (ey0 + ey1) / 2 + 28), "64-bit", font=rob(28), fill=DIMW, anchor="mm")
    for k, name in enumerate(COMPS):
        cx0, cy0 = 1460, 230 + k * 190
        cx1, cy1 = 1860, cy0 + 120
        active = k == cur; done = k < cur or cur >= 4
        # wire
        sx, sy = ex1, (ey0 + ey1) / 2; tx, ty = cx0, (cy0 + cy1) / 2
        mx = (sx + tx) / 2
        pts = [(sx, sy), (mx, sy), (mx, ty), (tx, ty)]
        col = ORNG if active else (WHITE if done else DIMW)
        prog = ease((t - 0.8) / 1.0) if active else (1 if done else 1)
        seglens = [abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1]) for i in range(3)]
        L = sum(seglens) * prog; acc = 0
        for i in range(3):
            if acc >= L: break
            a, b = pts[i], pts[i + 1]; sl = seglens[i]
            f = min(1, (L - acc) / sl) if sl else 1
            e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            if active or done:
                d.line([a, e], fill=col, width=5)
            else:
                # dashed idle wire
                n = int(sl / 20)
                for j in range(n):
                    if (j + int(tg * 6)) % 2: continue
                    p0 = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
                    p1 = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
                    d.line([p0, p1], fill=DIMW, width=3)
            acc += sl
        glow = active and t > 1.8
        pulse = 0.5 + 0.5 * math.sin(tg * 5)
        if glow:
            g = 8 + 6 * pulse
            d.rectangle((cx0 - g, cy0 - g, cx1 + g, cy1 + g), outline=(255, 140, 40, 120), width=4)
        d.rectangle((cx0, cy0, cx1, cy1), outline=col, width=4, fill=(255, 140, 40, 60) if glow else (20, 66, 138, 255))
        d.text((cx0 + 24, cy0 + 40), f"0{k + 1}", font=robb(30), fill=col, anchor="lm")
        d.text((cx0 + 24, cy0 + 85), name, font=fit(name, slab, 36, 330), fill=WHITE, anchor="lm")
        if done or (active and t > 2.6):
            check(d, cx1 - 40, cy0 + 40, 34, 1.0 if done else ease((t - 2.6) / 0.4), ORNG if active else WHITE, 6)

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    y = 1000
    d.line([(60, y - 40), (60 + 1800 * p, y - 40)], fill=DIMW, width=2)
    d.text((60, y), "NOTE  ", font=robb(32), fill=ORNG, anchor="lm")
    d.text((180, y), txt, font=fit(txt, slab, 38, 1680), fill=tuple(int(WHITE[c] * p + BLUE[c] * (1 - p)) for c in range(3)), anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.15, dy=-0.1)
    first = i == 0
    dialog(im, tg)
    checklist(im, i, t, first)
    schematic(im, i, t if not first else t + 1.0, tg)
    why(im, s["why"], t, max(0.6 if first else 1.3, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.15, dy=-0.1)
    dialog(im, tg)
    checklist(im, 4, t, False)
    schematic(im, 4, t, tg)
    why(im, OUTRO["tip"], t, 1.2)
    return im

def thumb():
    TW, TH = 1280, 720
    im = bp(TW, TH); d = ImageDraw.Draw(im)
    d.rectangle((50, 40, 370, 110), fill=ORNG); d.text((210, 75), "WINDOWS", font=robb(46), fill=BLUE, anchor="mm")
    d.text((50, 230), CODE, font=fit(CODE, slab, 190, 1180), fill=WHITE, anchor="lm")
    d.text((50, 370), "Unable to start correctly", font=slab(70), fill=ORNG, anchor="lm")
    d.rectangle((50, 470, 760, 570), outline=WHITE, width=5)
    d.text((80, 520), "4 FIXES THAT WORK", font=robb(62), fill=WHITE, anchor="lm")
    d.text((50, 650), "Games and apps on PC, Windows 10 and 11", font=rob(38), fill=DIMW, anchor="lm")
    for k in range(4):
        x = 860 + k * 100
        d.rectangle((x, 470, x + 80, 570), outline=ORNG if k < 2 else WHITE, width=5)
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_bp(tt):
    notes = (293.66, 349.23, 440.0, 523.25, 440.0, 349.23)
    st = 0.42; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    ar = np.sin(2 * np.pi * f * tt) * np.exp(-on * 5) * 0.35
    bass = np.sin(2 * np.pi * np.array((73.42, 87.31, 65.41, 98.0))[(tt // 2.52).astype(int) % 4] * tt) * 0.45
    return ar + bass

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_bp, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
