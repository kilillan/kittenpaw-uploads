"""Gaslamp rooftops theme (Silver Palace PC launcher: Error -25 / download stuck at 99%). English.
Usage: gaslamp_make.py
Look: a rainy night over a gabled old-town skyline: plum-to-navy sky, two skyline layers with warm lit windows that
drift slowly, diagonal rain, soft gas-lamp glows in the top corners, a thin double silver frame with corner fans.
Silver + lamp gold accents, claret only for the error. Gelasio (serif) titles, Archivo Black numerals, DM Sans paths.
Layout: LEFT a pocket-watch dial with four marks; its hand swings to the current fix (overshoot ease) and the centre
shows the fix number. Under the dial the error plate 'ERROR -25' stays on screen for the whole video. RIGHT: the fix
title, then a vertical BREADCRUMB chain: each crumb plate slides in from the left with a silver underline sweep and a
link drawn to the next; the key crumb is gold and breathes. The 'why' line is typed out letter by letter.
BOTTOM: a slim launcher-style bar frozen at 99% with a blinking cap; it completes in the outro.
Motion: skyline drift, rain, lamp flicker, swinging hand, sliding crumbs, typewriter, bar completing.
Music: minor-key music-box waltz in 3/4 over a soft bass.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "silverpalace_error25_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
GEL = GF + "/gelasio/Gelasio[wght].ttf"; GELI = GF + "/gelasio/Gelasio-Italic[wght].ttf"; DMS = GF + "/dmsans/DMSans[opsz,wght].ttf"
def ab(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
def gs(s): return font(GEL, s, 700)
def gi(s): return font(GELI if os.path.exists(GELI) else GEL, s, 500)
def dm(s): return font(DMS, s, 600)
def dr(s): return font(DMS, s, 500)

W, H = 1920, 1080
SILVER = (206, 212, 226); GOLD = (244, 196, 104); CLARET = (196, 52, 72); INK = (18, 15, 30); PLATE = (36, 31, 54); DIM = (136, 134, 158); GREEN = (140, 214, 160)
ERR = "ERROR -25"
VOICE, SPEED = "af_heart", 1.12
STEPS = [
    dict(title="Delete the download cache", crumbs=["Game Settings (next to Start Game)", "More Actions", "Delete Download Cache", "Resume the download"], key=2,
         why="Broken download pieces get thrown out, so the launcher fetches clean ones.",
         say="Silver Palace launcher stuck on error minus twenty five? Fix one: click Game Settings next to Start Game, open More Actions, and choose Delete Download Cache. That throws out the broken pieces so the launcher fetches clean ones. Then resume."),
    dict(title="Free up space on the right drive", crumbs=["115 GB free on the install drive", "An SSD if you have one", "No OneDrive folder", "Plain English letters in the path"], key=0,
         why="The launcher unpacks as it goes, so a tight or synced folder makes it stall.",
         say="Fix two: check the drive. The P C version wants about one hundred fifteen gigabytes free. Keep the install folder out of OneDrive, and use plain English letters in the path."),
    dict(title="Run as administrator, then repair", crumbs=["Close the launcher", "Right-click › Run as administrator", "Game Settings › More Actions", "Repair Files"], key=3,
         why="Admin rights let it write files; Repair re-checks them and swaps only the bad ones.",
         say="Fix three: close the launcher, right click it, and pick Run as administrator. Then go back to More Actions and run Repair Files. It re-checks everything and replaces only what's bad."),
    dict(title="Stuck at 99%? Let it finish", crumbs=["Do not cancel at 99%", "Ctrl + Shift + Esc › Task Manager", "Performance › Disk", "Disk busy = still unpacking"], key=3,
         why="At 99% it unpacks 40+ GB, even while the speed reads 0 MB/s.",
         say="Fix four: frozen at ninety nine percent? Don't cancel. The launcher is unpacking over forty gigabytes, even at zero megabytes a second. Open Task Manager and watch the disk. If it's busy, wait."),
]
OUTRO = "If it says Failed to decompress game, uninstall and install fresh. The full guide is linked below. Which fix worked for you? Tell me in the comments."

rng = np.random.default_rng(1217)
def _sky():
    yy = np.linspace(0, 1, H)[:, None, None]
    a = np.array((22, 18, 40))[None, None, :] * (1 - yy) + np.array((58, 36, 70))[None, None, :] * yy
    a = np.repeat(a, W, axis=1) + rng.normal(0, 1.5, (H, W, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    for cx in (70, W - 70): d.ellipse((cx - 260, -200, cx + 260, 320), fill=110)
    im.paste(Image.new("RGB", (W, H), (255, 190, 110)), (0, 0), g.filter(ImageFilter.GaussianBlur(120)))
    return im
SKY = _sky()
def _skyline(seed, base, col, wincol, wmin, wmax):
    r = np.random.default_rng(seed); im = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0; wins = []
    while x < W * 2:
        w = int(r.integers(wmin, wmax)); h = int(r.integers(90, 260)); top = base - h
        d.rectangle((x, top, x + w, H), fill=col + (255,))
        kind = r.integers(0, 3)
        if kind == 0: d.polygon([(x - 6, top), (x + w / 2, top - w * 0.55), (x + w + 6, top)], fill=col + (255,))
        elif kind == 1:
            d.rectangle((x + w * 0.35, top - 70, x + w * 0.65, top), fill=col + (255,)); d.polygon([(x + w * 0.3, top - 70), (x + w / 2, top - 130), (x + w * 0.7, top - 70)], fill=col + (255,))
        else: d.rectangle((x + w * 0.7, top - 44, x + w * 0.82, top), fill=col + (255,))
        for wy in range(top + 26, base + 60, 52):
            for wx in range(x + 18, x + w - 26, 40):
                if r.random() < 0.16: d.rectangle((wx, wy, wx + 14, wy + 24), fill=wincol + (255,))
        x += w + int(r.integers(0, 8))
    return im
CITY = [(_skyline(5, 900, (30, 24, 46), (150, 112, 70), 90, 190), 9), (_skyline(6, 1010, (14, 11, 24), (168, 124, 70), 120, 240), 20)]
RAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(700, 1100), rng.uniform(14, 34)) for _ in range(110)]

SCRIM = Image.new("RGBA", (W, 220), (12, 10, 22, 190))
def backdrop(tg):
    im = SKY.copy()
    for layer, sp in CITY:
        off = int(tg * sp) % W; c = layer.crop((off, 0, off + W, H)); im.paste(c, (0, 0), c)
    d = ImageDraw.Draw(im)
    for (x, y, sp, ln) in RAIN:
        yy = (y + tg * sp) % (H + 60) - 30; xx = (x - tg * sp * 0.22) % W
        d.line([(xx, yy), (xx - ln * 0.22, yy + ln)], fill=(96, 100, 132), width=2)
    im.paste(SCRIM, (0, 860), SCRIM)
    fl = 0.8 + 0.2 * math.sin(tg * 9) * math.sin(tg * 2.3)
    for cx in (70, W - 70):
        d.ellipse((cx - 16, 44, cx + 16, 76), fill=tuple(int(c * fl) for c in (255, 214, 140)))
    d.rectangle((24, 24, W - 24, H - 24), outline=(120, 124, 146), width=2); d.rectangle((34, 34, W - 34, H - 34), outline=(74, 76, 98), width=1)
    for (cx, cy, a0) in ((34, 34, 0), (W - 34, 34, 90), (W - 34, H - 34, 180), (34, H - 34, 270)):
        for r in (30, 52, 74): d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 90, fill=(120, 124, 146), width=2)
    return im, d

DX, DY, DR = 330, 400, 230
def dial(d, idx, t, tg, done=False):
    d.ellipse((DX - DR - 16, DY - DR - 16, DX + DR + 16, DY + DR + 16), fill=(26, 22, 42), outline=SILVER, width=6)
    d.ellipse((DX - DR, DY - DR, DX + DR, DY + DR), outline=(96, 98, 122), width=2)
    d.rounded_rectangle((DX - 22, DY - DR - 58, DX + 22, DY - DR - 14), 8, fill=(26, 22, 42), outline=SILVER, width=5)
    for m in range(60):
        a = math.radians(m * 6 - 90); r0 = DR - (22 if m % 15 == 0 else 10)
        d.line([(DX + r0 * math.cos(a), DY + r0 * math.sin(a)), (DX + (DR - 4) * math.cos(a), DY + (DR - 4) * math.sin(a))], fill=SILVER if m % 15 == 0 else (90, 92, 116), width=4 if m % 15 == 0 else 2)
    for k in range(4):
        a = math.radians(k * 90 - 90); x, y = DX + (DR - 64) * math.cos(a), DY + (DR - 64) * math.sin(a)
        isd = k < idx or done; cur = k == idx and not done
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(40, 70, 56) if isd else ((84, 62, 24) if cur else PLATE), outline=GREEN if isd else (GOLD if cur else (96, 98, 122)), width=4)
        if isd: check(d, x, y, 24, 1, GREEN, 6)
        else: d.text((x, y - 2), str(k + 1), font=ab(34), fill=GOLD if cur else DIM, anchor="mm")
    prev = (idx - 1) * 90 if idx else 0
    ang = (prev + (idx * 90 - prev) * back(t / 0.7)) if not done else 360 * ease(t / 1.2)
    a = math.radians(ang - 90)
    d.line([(DX - 30 * math.cos(a), DY - 30 * math.sin(a)), (DX + (DR - 112) * math.cos(a), DY + (DR - 112) * math.sin(a))], fill=GOLD, width=8)
    d.ellipse((DX - 62, DY - 62, DX + 62, DY + 62), fill=(26, 22, 42), outline=GOLD, width=4)
    if done: check(d, DX, DY, 44, ease((t - 0.6) / 0.6), GREEN, 9)
    else:
        d.text((DX, DY - 32), "FIX", font=dm(22), fill=DIM, anchor="mm"); d.text((DX, DY + 10), str(idx + 1), font=ab(60), fill=SILVER, anchor="mm")

def errplate(d, tg, done=False):
    pu = 0.5 + 0.5 * math.sin(tg * 3.4); y0 = 690
    col = (44, 78, 60) if done else tuple(int(CLARET[i] * (0.8 + 0.2 * pu)) for i in range(3))
    d.rectangle((70, y0, 590, y0 + 150), fill=col, outline=SILVER, width=3)
    d.text((330, y0 + 34), "SILVER PALACE  ·  PC LAUNCHER", font=dm(24), fill=(244, 236, 236), anchor="mm")
    d.text((330, y0 + 96), ERR, font=ab(76), fill=(255, 250, 246), anchor="mm")

def bar(d, tg, p_done):
    x0, x1, y = 70, W - 70, 944
    d.text((x0, y - 34), "Download", font=dr(28), fill=DIM, anchor="lm")
    d.rounded_rectangle((x0, y, x1, y + 34), 17, fill=(26, 22, 42), outline=(96, 98, 122), width=2)
    frac = 0.99 + 0.01 * p_done; xe = x0 + (x1 - x0) * frac
    col = GREEN if p_done >= 1 else SILVER
    d.rounded_rectangle((x0 + 4, y + 4, xe - 4, y + 30), 13, fill=col)
    if p_done < 1 and xe - 4 < x1 - 6:
        bl = 0.5 + 0.5 * math.sin(tg * 6)
        d.rectangle((xe - 4, y + 4, x1 - 6, y + 30), fill=tuple(int(CLARET[i] * (0.4 + 0.6 * bl)) for i in range(3)))
    d.text((x1, y - 34), "100%  Ready to play" if p_done >= 1 else "99%  stuck  ·  0 MB/s", font=dm(28), fill=GREEN if p_done >= 1 else CLARET, anchor="rm")

RX0, RX1 = 690, 1850
def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im, d = backdrop(tg)
        dial(d, i, t if i else 9, tg); errplate(d, tg); bar(d, tg, 0)
        a = 1.0 if i == 0 else ease(t / 0.4)
        d.text((RX0, 120), f"FIX {i + 1} / 4", font=dm(30), fill=tuple(int(c * a) for c in GOLD), anchor="lm")
        ft, tl_ = fit(s["title"], gs, 76, RX1 - RX0), [s["title"]]
        for j, ln in enumerate(tl_): d.text((RX0, 200 + j * 84), ln, font=ft, fill=tuple(int(INK[k] + (SILVER[k] - INK[k]) * a) for k in range(3)), anchor="lm")
        y0 = 200 + len(tl_) * 84 + 24
        n = len(s["crumbs"]); span = max(2.0, dur - 3.2)
        for j, c in enumerate(s["crumbs"]):
            t0 = (0.45 if i else 0.0) + j * span / n * 0.85
            p = ease((t - t0) / 0.45) if (i or j) else 1.0
            if p <= 0: continue
            y = y0 + j * 118; x = RX0 + 40 * j - (1 - p) * 220; key = j == s["key"]
            f = fit(c, dm, 44, RX1 - RX0 - 40 * j - 150); wtx = tl(c, f)
            pu = 0.5 + 0.5 * math.sin(tg * 4.4) if key else 0
            fill = (74, 56, 22) if key else PLATE
            oc = tuple(int(GOLD[k] * (0.65 + 0.35 * pu)) for k in range(3)) if key else (110, 112, 138)
            d.rounded_rectangle((x, y, x + wtx + 124, y + 88), 12, fill=fill, outline=oc, width=5 if key else 2)
            d.text((x + 44, y + 42), str(j + 1), font=ab(34), fill=GOLD if key else DIM, anchor="mm")
            d.text((x + 92, y + 42), c, font=f, fill=(255, 244, 214) if key else SILVER, anchor="lm")
            sw = ease((t - t0 - 0.2) / 0.5) if (i or j) else 1.0
            d.rectangle((x + 14, y + 80, x + 14 + (wtx + 96) * sw, y + 83), fill=GOLD if key else SILVER)
            if j < n - 1 and p >= 1:
                d.line([(x + 30, y + 88), (x + 30, y + 118 + 2), (x + 40, y + 118 + 2)], fill=(110, 112, 138), width=3)
        tw = (t - ((0.45 if i else 0.0) + span * 0.92)) / 1.6
        if tw > 0:
            txt = "Why: " + s["why"]; shown = txt[:int(len(txt) * min(1, tw))]
            fw, wl = wrap(txt, gi, 36, RX1 - RX0, lines=2)
            cnt = 0; yb = y0 + n * 118 + 30
            d.rounded_rectangle((RX0 - 24, yb - 34, RX1, yb + 46 * len(wl) - 4), 10, fill=(16, 13, 28))
            for j, ln in enumerate(wl):
                part = shown[cnt:cnt + len(ln)]; cnt += len(ln) + 1
                d.text((RX0, y0 + n * 118 + 30 + j * 46), part, font=fw, fill=GOLD, anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im, d = backdrop(tg)
    pd = ease((t - 0.3) / 1.0)
    dial(d, 4, t, tg, True); errplate(d, tg, pd >= 1); bar(d, tg, pd)
    d.text((RX0, 120), "STILL STUCK?", font=dm(30), fill=GOLD, anchor="lm")
    d.text((RX0, 200), "\"Failed to decompress game\"", font=fit("\"Failed to decompress game\"", gs, 70, RX1 - RX0), fill=SILVER, anchor="lm")
    for j, ln in enumerate(["Uninstall in Windows Settings › Apps", "Delete leftover beta folders", "Install fresh from the launcher", "Full guide: link in the description", "Which fix worked? Comment the number"]):
        p = ease((t - 0.5 - j * 0.4) / 0.45)
        if p <= 0: continue
        y = 300 + j * 104; x = RX0 - (1 - p) * 160
        last = j >= 3
        d.rounded_rectangle((x, y, x + 1040, y + 80), 12, fill=(74, 56, 22) if last else PLATE, outline=GOLD if last else (110, 112, 138), width=3)
        d.text((x + 36, y + 38), ln, font=fit(ln, dm, 40, 960), fill=(255, 244, 214) if last else SILVER, anchor="lm")
    return im

def bed_waltz(tt):
    beat = 0.5; bar_ = beat * 3
    prog = ((110.0, (220.0, 261.63, 329.63)), (87.31, (174.61, 220.0, 261.63)), (130.81, (196.0, 261.63, 329.63)), (82.41, (207.65, 246.94, 329.63)))
    bi = (tt // bar_).astype(int) % 4; ph = tt % bar_; b = (ph // beat).astype(int); on = ph % beat
    bassf = np.array([p[0] for p in prog])[bi]
    bass = np.sin(2 * np.pi * bassf * tt) * np.exp(-ph * 2.2) * 0.9
    ch = np.zeros_like(tt)
    for j in range(3):
        f = np.array([p[1][j] for p in prog])[bi]
        ch += np.sin(2 * np.pi * f * tt) * (b > 0) * np.exp(-on * 7) * 0.22
    mel = ((659.25, 587.33, 523.25), (523.25, 440.0, 523.25), (659.25, 783.99, 659.25), (622.25, 659.25, 493.88))
    mf = np.array(mel)[bi, np.clip(b, 0, 2)]
    box = (np.sin(2 * np.pi * mf * tt) + 0.4 * np.sin(2 * np.pi * mf * 3.01 * tt) * np.exp(-on * 14)) * np.exp(-on * 5.5)
    return bass * 0.5 + ch + box * 0.42

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_waltz, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
