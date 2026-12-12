"""Sunset-boulevard theme (GTA V 'Social Club failed to initialize. Error code: 0'). English.
Usage: sunset_make.py
Look: a West Coast dusk: purple to magenta to orange sky, striped half sun, dark skyline and palm silhouettes
(all generic shapes), asphalt below. Archivo Black display type, DM Sans for paths.
Layout: split screen. LEFT: giant step number, title, why-line. RIGHT: a dark 'window' card where each menu-path
chip slides in from the right; the key chip gets a pulsing pink outline. The error sits BOTTOM-LEFT on a
plate-style badge with the full error text beside it. Progress pips top-right.
Motion: slow pan, chips sliding in, pulsing key chip, pips filling, sun stripes drifting.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "gta5_social_club_error_0_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
def dm(s): return font(GF + "/dmsans/DMSans[opsz,wght].ttf", s, 600)
def dmb(s): return font(GF + "/dmsans/DMSans[opsz,wght].ttf", s, 800)

NIGHT = (30, 14, 48); PINK = (255, 84, 150); SUN = (255, 196, 84); CREAM = (255, 240, 222); INK = (22, 12, 34); TEAL = (90, 230, 210)
PLATE = "ERROR CODE: 0"
ERR = "Social Club failed to initialize."
VOICE, SPEED = "af_heart", 1.16
W, H = 1920, 1080

STEPS = [
    dict(title="Reinstall the Rockstar Games Launcher",
         chips=["Settings › Apps › Installed apps", "Uninstall Rockstar Games Launcher", "Uninstall Rockstar Games Social Club", "Reinstall from rockstargames.com"], key=3,
         why="A clean install replaces an incomplete Social Club.",
         say="Social Club failed to initialize, error code zero, in G T A five. Fix one. In Windows Settings, open Apps, Installed apps, and uninstall the Rockstar Games Launcher and Rockstar Games Social Club. Then install the launcher again from rockstar games dot com. Social Club comes with it."),
    dict(title="Verify the game files",
         chips=["Steam › right-click GTA V › Properties", "Installed Files", "Verify integrity of game files", "Epic: Library › ... › Manage › Verify"], key=2,
         why="Restores any launcher file the game install is missing.",
         say="Fix two. Verify the game. On Steam, right click G T A five, Properties, Installed Files, Verify integrity of game files. On Epic, it's under Manage."),
    dict(title="Rename the Social Club folder",
         chips=["Documents", "Rockstar Games", "Social Club", "Rename to  Social Club_old"], key=3,
         why="The launcher builds a fresh one. Your old folder stays as a backup.",
         say="Still code zero? Close everything from Rockstar, open Documents, Rockstar Games, and rename the Social Club folder to Social Club old. The launcher builds a fresh one."),
    dict(title="Run as admin, allow in antivirus",
         chips=["Right-click Rockstar Games Launcher", "Run as administrator", "Antivirus › Exclusions", "Add the Rockstar Games folders"], key=1,
         why="A blocked file can stop Social Club from starting.",
         say="Fix four. Run the Rockstar Games Launcher as administrator, and add the Rockstar Games folders to your antivirus exclusions."),
]
OUTRO = dict(tip=["The 'set your PC date to 2017' trick: players report it,", "Rockstar has not confirmed it. Change the date back after."],
             say="And the trick of setting your P C date back to twenty seventeen? Players report it works, but Rockstar has not confirmed it, and a wrong date breaks sign ins. Last resort only, then set it back. Which fix worked for you? Comment below.")

def sky(Wd, Hd):
    hz = int(Hd * 0.60)
    a = np.zeros((Hd, Wd, 3), np.float32)
    stops = [(0.0, (34, 14, 66)), (0.45, (150, 36, 120)), (0.8, (244, 96, 96)), (1.0, (255, 170, 80))]
    ys = np.linspace(0, 1, hz)
    for c in range(3):
        a[:hz, :, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    a[hz:] = np.array(NIGHT, np.float32)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    # striped half sun
    cx, r = int(Wd * 0.30), int(Hd * 0.30)
    sun = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); sd = ImageDraw.Draw(sun)
    sd.ellipse((cx - r, hz - r, cx + r, hz + r), fill=(255, 214, 110, 255))
    for k in range(7):
        y = hz - int(r * (0.08 + k * 0.13)); sd.rectangle((cx - r, y, cx + r, y + 6 + k * 2), fill=(0, 0, 0, 0))
    sd.rectangle((0, hz, Wd, Hd), fill=(0, 0, 0, 0))
    im.paste(sun, (0, 0), sun)
    rng = np.random.default_rng(5)
    # skyline
    x = 0
    while x < Wd:
        w = int(rng.uniform(50, 150)); h = int(rng.uniform(40, 230) * (1.5 if rng.random() < 0.15 else 1))
        d.rectangle((x, hz - h, x + w, hz), fill=(40, 16, 60))
        for wy in range(hz - h + 14, hz - 10, 26):
            for wx in range(x + 10, x + w - 10, 22):
                if rng.random() < 0.22: d.rectangle((wx, wy, wx + 8, wy + 10), fill=(255, 190, 120))
        x += w + int(rng.uniform(0, 14))
    # palms
    for px, ph in ((int(Wd * 0.06), 520), (int(Wd * 0.13), 400), (int(Wd * 0.93), 560), (int(Wd * 0.86), 430)):
        top = (px + 30, hz - ph)
        pts = [(px + 30 * math.sin(k / 20 * 1.2), hz + 40 - (ph + 40) * k / 20) for k in range(21)]
        pts = [(px + 30 * (k / 20) ** 2, hz + 40 - (ph + 40) * k / 20) for k in range(21)]
        d.line(pts, fill=(26, 10, 40), width=16)
        for ang in (-172, -148, -122, -96, -70, -44, -18, 8):
            a0 = math.radians(ang); L = 190
            fr = [(top[0] + L * u * math.cos(a0), top[1] + L * u * math.sin(a0) * 0.75 + 150 * u * u) for u in [k / 12 for k in range(13)]]
            d.line(fr, fill=(26, 10, 40), width=14, joint="curve")
            for u in range(3, 13, 2):
                x, y = fr[u]; d.line([(x, y), (x - 8 * math.cos(a0), y + 34)], fill=(26, 10, 40), width=6)
    # asphalt grid
    for k in range(1, 9):
        y = hz + int((Hd - hz) * (k / 8) ** 1.7); d.line([(0, y), (Wd, y)], fill=(60, 30, 84), width=2)
    for k in range(-12, 13):
        d.line([(Wd / 2 + k * 60, hz), (Wd / 2 + k * 330, Hd)], fill=(60, 30, 84), width=2)
    d.line([(0, hz), (Wd, hz)], fill=PINK, width=4)
    return im
BG = sky(int(W * 1.08), int(H * 1.08))
SHADE = Image.new("RGBA", (W, H), (20, 8, 34, 96))

def rr(d, box, r, **k): d.rounded_rectangle(box, radius=r, **k)

def chrome(im, i, tg):
    d = ImageDraw.Draw(im)
    d.text((70, 62), "GTA V  ·  PC", font=blk(40), fill=CREAM, anchor="lm")
    # progress pips
    for k in range(len(STEPS)):
        x = W - 70 - (len(STEPS) - 1 - k) * 64
        if k < i: d.ellipse((x - 18, 44, x + 18, 80), fill=SUN)
        elif k == i:
            p = 4 * math.sin(tg * 4); d.ellipse((x - 20 - p, 42 - p, x + 20 + p, 82 + p), outline=PINK, width=6); d.ellipse((x - 9, 53, x + 9, 71), fill=PINK)
        else: d.ellipse((x - 18, 44, x + 18, 80), outline=CREAM, width=4)
    # plate badge bottom-left
    f = blk(74); pw = tl(PLATE, f) + 80
    rr(d, (64, H - 168, 64 + pw, H - 52), 18, fill=CREAM, outline=INK, width=6)
    rr(d, (76, H - 156, 52 + pw, H - 64), 12, outline=(40, 30, 120), width=3)
    d.text((64 + pw / 2, H - 112), PLATE, font=f, fill=(40, 30, 120), anchor="mm")
    d.text((64 + pw + 36, H - 112), ERR, font=dmb(50), fill=CREAM, anchor="lm")

def left(im, i, s, t, D, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.45)
    d.text((70, 150), "FIX", font=blk(54), fill=PINK, anchor="la")
    d.text((70 + int(-200 * (1 - min(1, p))), 190), str(i + 1), font=blk(280), fill=SUN, anchor="la", stroke_width=6, stroke_fill=INK)
    f, lines = wrap(s["title"], blk, 62, 640, lines=3)
    for k, ln in enumerate(lines):
        d.text((70, 500 + k * int(f.size * 1.12)), ln, font=f, fill=CREAM, anchor="la", stroke_width=3, stroke_fill=INK)
    ws = 0.5 if first else max(2.2, D * 0.5)
    a = ease((t - ws) / 0.6)
    if a > 0:
        y0 = 500 + len(lines) * int(f.size * 1.12) + 22
        f2, l2 = wrap(s["why"], dm, 36, 620, lines=3)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle((70, y0 + 6, 76, y0 + len(l2) * 46), fill=TEAL + (int(255 * a),))
        for k, ln in enumerate(l2): od.text((96, y0 + k * 46), ln, font=f2, fill=TEAL + (int(255 * a),), anchor="la")
        im.alpha_composite(ov)

def window(im, s, t, tg, first):
    X0, Y0, X1, Y1 = 780, 150, W - 64, H - 220
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    rr(od, (X0, Y0, X1, Y1), 30, fill=(18, 8, 32, 214), outline=(255, 255, 255, 60), width=3)
    od.rectangle((X0 + 3, Y0 + 62, X1 - 3, Y0 + 64), fill=(255, 255, 255, 40))
    for k, c in enumerate(((255, 96, 96), SUN, TEAL)): od.ellipse((X0 + 28 + k * 34, Y0 + 22, X0 + 48 + k * 34, Y0 + 42), fill=c + (255,))
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    n = len(s["chips"]); gap = (Y1 - Y0 - 64 - 40) / n
    for k, ch in enumerate(s["chips"]):
        st = (-9 if first else 0.35) + k * 0.55
        p = ease((t - st) / 0.4)
        if p <= 0: continue
        y = Y0 + 64 + 20 + k * gap; x = X0 + 36 + int(420 * (1 - p))
        box = (x, y + 8, X1 - 36 + int(420 * (1 - p)), y + gap - 12)
        iskey = k == s["key"]
        rr(d, box, 20, fill=(PINK if iskey else (60, 30, 84)))
        d.text((x + 86, (box[1] + box[3]) / 2), ch, font=fit(ch, dmb, 46, X1 - X0 - 190), fill=(INK if iskey else CREAM), anchor="lm")
        d.ellipse((x + 22, (box[1] + box[3]) / 2 - 22, x + 66, (box[1] + box[3]) / 2 + 22), fill=(INK if iskey else SUN))
        d.text((x + 44, (box[1] + box[3]) / 2), str(k + 1), font=blk(28), fill=(SUN if iskey else INK), anchor="mm")
        if iskey and p >= 1:
            g = 8 + 6 * math.sin(tg * 5)
            rr(d, (box[0] - g, box[1] - g, box[2] + g, box[3] + g), 26, outline=SUN, width=6)

def base(tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.4, dy=0.1).convert("RGBA")
    im.alpha_composite(SHADE); return im

def step_draw(i, s, t, D, tg):
    im = base(tg); first = i == 0
    chrome(im, i, tg); window(im, s, t, tg, first); left(im, i, s, t, D, first)
    return im

def outro_draw(t, D, tg):
    im = base(tg); chrome(im, len(STEPS), tg); d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.1 - k * 0.25) / 0.4)
        if p <= 0: continue
        y = 150 + k * 122; x = 70 + int(-300 * (1 - p))
        rr(d, (x, y, x + 1150, y + 104), 22, fill=(18, 8, 32), outline=(120, 70, 150), width=3)
        d.text((x + 60, y + 50), str(k + 1), font=blk(64), fill=SUN, anchor="mm")
        d.text((x + 120, y + 52), s["title"], font=fit(s["title"], dmb, 44, 900), fill=CREAM, anchor="lm")
        check(d, x + 1090, y + 54, 44, ease((t - 0.6 - k * 0.25) / 0.4), TEAL, 9)
    a = ease((t - 1.6) / 0.6)
    if a > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        rr(od, (70, 650, W - 70, 830), 24, fill=PINK + (int(240 * a),))
        for k, ln in enumerate(OUTRO["tip"]): od.text((110, 700 + k * 62), ln, font=fit(ln, dmb, 48, W - 220), fill=INK + (int(255 * a),), anchor="lm")
        im.alpha_composite(ov)
    return im

def thumb():
    """PIL fallback thumbnail (the Canva one is used when available)."""
    TW, TH = 1280, 720
    im = sky(TW, TH).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (TW, TH), (20, 8, 34, 90))); d = ImageDraw.Draw(im)
    d.text((60, 70), "GTA V  ·  SOCIAL CLUB", font=blk(54), fill=CREAM, anchor="lm")
    rr(d, (50, 150, 1010, 400), 26, fill=CREAM, outline=INK, width=8)
    d.text((530, 272), "ERROR CODE: 0", font=blk(112), fill=(40, 30, 120), anchor="mm")
    d.text((60, 480), "FAILED TO INITIALIZE", font=blk(84), fill=SUN, anchor="lm", stroke_width=5, stroke_fill=INK)
    d.text((60, 600), "4 FIXES ON PC", font=blk(84), fill=PINK, anchor="lm", stroke_width=5, stroke_fill=INK)
    im.convert("RGB").save(f"{O}/{NAME}_pil_thumb.jpg", quality=92)

def bed_dusk(tt):
    # laid-back west coast groove: soft kick, off-beat pluck, warm pad
    bpm = 92; beat = 60 / bpm
    ph = tt % beat; kick = np.sin(2 * np.pi * (46 + 60 * np.exp(-ph * 30)) * ph) * np.exp(-ph * 7)
    chords = ((146.83, 174.61, 220.0), (130.81, 164.81, 196.0), (116.54, 146.83, 174.61), (130.81, 155.56, 196.0))
    idx = (tt // (beat * 4)).astype(int) % 4; pad = np.zeros_like(tt)
    for j in range(3):
        f = np.array([c[j] for c in chords])[idx]
        pad += np.sin(2 * np.pi * f * tt) * 0.28 + np.sin(2 * np.pi * f * 2 * tt) * 0.06
    ph2 = (tt + beat / 2) % beat; f2 = np.array([c[2] for c in chords])[idx] * 2
    pluck = np.sin(2 * np.pi * f2 * tt) * np.exp(-ph2 * 9) * 0.3
    hat = np.sin(2 * np.pi * 5200 * tt) * np.exp(-((tt + beat / 4) % (beat / 2)) * 60) * 0.04
    return kick * 0.7 + pad + pluck + hat

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_dusk, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
