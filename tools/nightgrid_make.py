"""Neon night-grid theme (Cyberpunk 2077, PC: RED4ext did not initialize properly after Patch 2.51). English.
Usage: nightgrid_make.py [frames]
Look: near-black megacity at night, three parallax tower layers with tiny lit windows, streams of traffic lights, a slow
scanline. Acid yellow for the thing to act on, cyan for 'good / new', hot magenta only for the error and for bad items.
Roboto (condensed black cut) for titles and numerals, Source Sans 3 for labels, Liberation Mono Bold for paths, versions
and the error text. Notched panel corners. No logos, characters, game art or game font.
Layout: a thin four-part progress rail along the top edge, then number block + title, then a full-width STAGE that is a
different machine for every fix: 1 version board, 2 folder path with the key folder leaving the game folder, 3 log
console with the failing plugin pulled out, 4 version wheel and branch menu. The error text is a full-width magenta
TAPE across the lower third for the whole video, the second error text runs in the line under it, the 'why' line is last.
Motion: titles glitch in as sliced strips, version digits roll like a counter, folder lifts out and zooms, log types
itself, wheel turns back; parallax city, traffic dots, scanline and pulsing outline never stop. Actions are timed to
sentence starts (each sentence is synthesised on its own, so cue times are exact).
Music: slow dark synth pulse in D minor (gated bass, detuned pad, soft kick).
"""
import sys, os, math, pickle, hashlib
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from kp_common import *
from kp_common import check as _check
def check(d, cx, cy, sz, p, col, w=10): _check(d, cx, cy, sz, min(1.0, p), col, w)

NAME = "cyberpunk_red4ext_patch251_EN"
O = f"{B}/{NAME}"; os.makedirs(O + "/tmp", exist_ok=True)
_rc = {}
def rc(s):
    s = int(s)
    if s not in _rc:
        f = ImageFont.truetype(GF + "/roboto/Roboto[wdth,wght].ttf", s)
        vals = []
        for a in f.get_variation_axes():
            n = a["name"]; n = n.decode() if isinstance(n, bytes) else n
            vals.append(900 if "eight" in n else 75)
        f.set_variation_by_axes(vals); _rc[s] = f
    return _rc[s]
def ss(s): return font(GF + "/sourcesans3/SourceSans3[wght].ttf", int(s), 700)
def mo(s): return font("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", int(s))

W, H = 1920, 1080
INK = (9, 8, 15); PANEL = (17, 16, 30); LINE = (62, 58, 92); WHITE = (240, 240, 250); GREY = (162, 160, 190)
YEL = (246, 236, 44); CYAN = (24, 222, 236); MAG = (255, 44, 118)
ERR = "RED4ext did not initialize properly"
ERR2 = "Could not attach the hook for init scripts. Detour error code: 6"
LOGLINE = "[RED4ext] (plugin name) (version: x) is incompatible with the current patch."
VOICE, SPEED = "af_heart", 1.3
STEPS = [
    dict(title="UPDATE RED4EXT FIRST", why="1.31.1 was built for 2.5, so it cannot hook the new game executable.", whycue=2, say=[
        "Cyberpunk twenty seventy-seven won't launch on patch two point five one?",
        "Fix one: update red four E X T to one point three two point zero, or newer.",
        "The old version can't hook the new game file.",
        "Then update Cyber Engine Tweaks, Archive X L, Tweak X L, and Codeware."]),
    dict(title="MOVE THE MODDED CACHE OUT", why="With the folder moved out, scripts cached before the patch are not reused.", whycue=3, say=[
        "Next, fix two, clear the script cache.",
        "In Steam, right click the game, Manage, Browse local files.",
        "Open R six, then cache, and move the modded folder out.",
        "That way, old cached scripts don't get reused.",
        "Then verify the game files in Steam."]),
    dict(title="LET THE LOG NAME THE BAD MOD", why="A plugin its author has not updated for 2.51 can still fail by itself.", whycue=2, say=[
        "Still crashing? Fix three: open the red four E X T log.",
        "Find the plugin marked incompatible, and take it out of the plugins folder.",
        "One outdated plugin can still fail on the new patch.",
        "If one point three two point three freezes, some players say one point three two point one works."]),
    dict(title="ROLL BACK TO 2.5", why="Mods from the 2.5 era match the 2.5 game file, so they can load again.", whycue=3, say=[
        "No update for a mod you need? Fix four: back up your saves.",
        "In Properties, open Game Versions and Betas, and pick two five old.",
        "Use red four E X T one point three one point one there.",
        "Old mods match the old game file."]),
]
OUTRO = ["Which fix worked for you? Comment the number.", "The full guide is on the blog."]
RECAP = [("UPDATE", "RED4ext 1.32.0+"), ("CLEAR", "r6\\cache\\modded out"), ("READ", "Check red4ext.log"), ("ROLL BACK", "Steam branch 2_5_old")]

def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))
def pulse(tg, sp=4.5): return 0.5 + 0.5 * math.sin(tg * sp)

# ---------- city ----------
rng = np.random.default_rng(20770)
PW = 2400
def _towers(col, wins, hmin, hmax, wmin, wmax, lit):
    im = Image.new("RGB", (PW, H), (0, 0, 0)); m = Image.new("L", (PW, H), 0); d = ImageDraw.Draw(im); dm = ImageDraw.Draw(m)
    x = 0
    while x < PW:
        w = int(rng.integers(wmin, wmax)); w = min(w, PW - x) if PW - x > wmin else PW - x; top = H - int(rng.integers(hmin, hmax))
        d.rectangle((x, top, x + w, H), fill=col); dm.rectangle((x, top, x + w, H), fill=255)
        if rng.random() < 0.6:
            sx = x + int(w * rng.uniform(0.2, 0.6)); d.rectangle((sx, top - 50, sx + 4, top), fill=col); dm.rectangle((sx, top - 50, sx + 4, top), fill=255)
            d.rectangle((sx - 1, top - 54, sx + 5, top - 48), fill=MAG); dm.rectangle((sx - 1, top - 54, sx + 5, top - 48), fill=255)
        for wy in range(top + 14, H, 17):
            for wx in range(x + 9, x + w - 9, 14):
                if rng.random() < lit: d.rectangle((wx, wy, wx + 6, wy + 5), fill=mix(col, wins[int(rng.integers(len(wins)))], rng.uniform(0.25, 0.85)))
        if rng.random() < 0.45 and w > 90:
            c = [MAG, CYAN, YEL][int(rng.integers(3))]; sx = x + w - 26; sy = top + 40
            for q in range(int(rng.integers(5, 10))): d.rectangle((sx, sy + q * 24, sx + 14, sy + q * 24 + 15), fill=mix(col, c, 0.75))
        x += w + int(rng.integers(0, 22))
    return im, m
yy = np.linspace(0, 1, H)[:, None]
sky = np.repeat((np.array([[9, 8, 18]]) * (1 - yy) + np.array([[66, 14, 66]]) * yy ** 1.7 + np.array([[4, 34, 48]]) * np.exp(-((yy - 0.55) / 0.2) ** 2))[:, None, :], W, 1)
SKY = Image.fromarray(sky.clip(0, 255).astype("uint8"))
LAYERS = [(_towers((22, 17, 44), [CYAN, (170, 120, 255)], 620, 1010, 70, 170, 0.13), 7), (_towers((15, 13, 31), [CYAN, YEL, MAG], 380, 780, 100, 230, 0.12), 15),
          (_towers((10, 9, 19), [YEL, MAG], 130, 330, 160, 330, 0.10), 30)]
CARS = [(int(rng.integers(3)), rng.uniform(0, 2200), rng.uniform(80, 260) * (1 if k % 2 else -1), k % 2) for k in range(42)]
VIG = Image.fromarray(np.repeat(np.repeat(np.clip(255 * (0.78 + 0.22 * np.abs(np.linspace(-1, 1, W))[None, :] ** 3), 0, 255), H, 0)[..., None], 3, 2).astype("uint8"))
from PIL import ImageChops
def backdrop(tg):
    im = SKY.copy()
    for (l, m), sp in LAYERS:
        o = int(tg * sp) % PW
        im.paste(l, (-o, 0), m)
        if PW - o < W: im.paste(l, (PW - o, 0), m)
    d = ImageDraw.Draw(im)
    for lane, x0, sp, c in CARS:
        x = (x0 + sp * tg) % 2200 - 140; y = (216, 792, 1062)[lane] + 5 * math.sin(tg + x0)
        col = MAG if c else (255, 240, 200); tail = -sp * 0.16
        d.line([(x + tail, y), (x, y)], fill=mix(INK, col, 0.4), width=3); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=col)
    return ImageChops.multiply(im, VIG)
def finish(im, tg):
    y = int((tg * 95) % (H + 160)) - 160
    band = im.crop((0, max(0, y), W, max(1, y + 110)))
    if band.size[1] > 1: im.paste(Image.blend(band, Image.new("RGB", band.size, CYAN), 0.045), (0, max(0, y)))
    return im

# ---------- parts ----------
def notch(d, box, fill=None, outline=None, width=3, c=26):
    x0, y0, x1, y1 = box; pts = [(x0, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1), (x0 + c, y1), (x0, y1 - c)]
    if fill: d.polygon(pts, fill=fill)
    if outline: d.line(pts + [pts[0], pts[1]], fill=outline, width=width, joint="curve")
def glass(im, box, a=0.86, outline=LINE, width=3, c=26, col=PANEL):
    x0, y0, x1, y1 = [int(v) for v in box]; r = im.crop((x0, y0, x1, y1)); bl = Image.blend(r, Image.new("RGB", r.size, col), a)
    m = Image.new("L", r.size, 0); w, h = r.size; ImageDraw.Draw(m).polygon([(0, 0), (w - c, 0), (w, c), (w, h), (c, h), (0, h - c)], fill=255)
    im.paste(bl, (x0, y0), m); notch(ImageDraw.Draw(im), box, None, outline, width, c)
def arrow(d, x, y, s, col):
    d.line([(x, y), (x + s, y)], fill=col, width=9); d.polygon([(x + s - 6, y - 22), (x + s + 28, y), (x + s - 6, y + 22)], fill=col)
def glitch(im, x, y, text, f, col, el, seed=0):
    """sliced strips with magenta/cyan ghosts that snap into place"""
    p = el / 0.5
    if p <= 0: return
    if p >= 1: ImageDraw.Draw(im).text((x, y), text, font=f, fill=col, anchor="lm"); return
    bb = f.getbbox(text, anchor="lm"); w = int(bb[2]) + 10; h0 = int(bb[1]) - 6; h = int(bb[3]) - h0 + 6
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((0, -h0), text, font=f, fill=255, anchor="lm")
    r = np.random.default_rng(int(el * 18) + seed * 100); n = 7; amp = 150 * (1 - p) ** 2
    for k in range(n):
        a, b = k * h // n, (k + 1) * h // n; s = m.crop((0, a, w, b)); off = int(r.uniform(-amp, amp))
        if r.random() < (1 - p) * 0.35: continue
        im.paste(MAG, (int(x + off - 12 * (1 - p)), int(y + h0 + a)), s); im.paste(CYAN, (int(x + off + 12 * (1 - p)), int(y + h0 + a)), s); im.paste(col, (int(x + off), int(y + h0 + a)), s)
def roll(im, x, y, old, new, f, p, col, bg):
    """odometer: every digit rolls from old to new; returns width"""
    d = ImageDraw.Draw(im); adv = int(tl("0", f)); hgt = int(f.size * 1.12); cx = x
    for k, ch in enumerate(new):
        if ch == "." or old[k] == "." : w = int(tl(".", f)) if ch == "." else adv; d.text((cx, y), ch, font=f, fill=col, anchor="lm"); cx += w; continue
        a, b = int(old[k]), int(ch); v = a + ((b - a) % 10 if b != a else 0) * ease((p - k * 0.05) / 0.75)
        if v == int(v): d.text((cx, y), str(int(v) % 10), font=f, fill=col, anchor="lm")
        else:
            cell = Image.new("RGB", (adv + 4, hgt), bg); dc = ImageDraw.Draw(cell); fr = v - int(v)
            dc.text((0, hgt / 2 - fr * hgt), str(int(v) % 10), font=f, fill=col, anchor="lm"); dc.text((0, hgt / 2 + (1 - fr) * hgt), str((int(v) + 1) % 10), font=f, fill=col, anchor="lm")
            im.paste(cell, (int(cx), int(y - hgt / 2)))
        cx += adv
    return cx - x
def crumbs(im, x, y, parts, el, key, tg, size=40, gap=0.35, h=78):
    d = ImageDraw.Draw(im); f = ss(size)
    for k, s in enumerate(parts):
        w = tl(s, f) + 56; e = el - k * gap
        if e > 0:
            q = ease(e / 0.25); hot = k == key and e > 0.3
            fill = mix(INK, YEL if hot else (38, 36, 62), q); notch(d, (x, y - h / 2 * q, x + w, y + h / 2 * q), fill, YEL if hot else LINE, 3, 14)
            if q > 0.7: d.text((x + w / 2, y - 1), s, font=f, fill=INK if hot else WHITE, anchor="mm")
        x += w
        if k < len(parts) - 1:
            if e > 0.2: d.line([(x + 14, y - 14), (x + 28, y), (x + 14, y + 14)], fill=CYAN, width=6, joint="curve")
            x += 42
    return x

TY0, TY1 = 812, 908
def tape(im, tg, t, cleared=False):
    d = ImageDraw.Draw(im); j = 0
    if 0 < (tg % 4.7) < 0.16: j = int(9 * math.sin(tg * 90))
    d.rectangle((0, TY0, W, TY1), fill=MAG)
    o = int(tg * 26) % 56
    for x0, x1 in ((0, 236), (W - 236, W)):
        c = Image.new("RGB", (x1 - x0, TY1 - TY0), INK); dc = ImageDraw.Draw(c)
        for q in range(-4, 9): dc.polygon([(q * 56 + o, 96), (q * 56 + o + 28, 96), (q * 56 + o + 84, 0), (q * 56 + o + 56, 0)], fill=YEL)
        im.paste(c, (x0, TY0))
    f = fit(ERR, mo, 66, W - 520); cy = (TY0 + TY1) // 2
    if j: d.text((W / 2 + j, cy), ERR, font=f, fill=CYAN, anchor="mm")
    d.text((W / 2, cy), ERR, font=f, fill=(12, 4, 14), anchor="mm")
    d.rectangle((0, TY1, W, TY1 + 62), fill=INK); d.line([(0, TY1 + 62), (W, TY1 + 62)], fill=MAG, width=2)
    d.text((W / 2, TY1 + 31), ERR2, font=mo(38), fill=(255, 128, 172), anchor="mm")
def whyline(im, text, el, tag="WHY"):
    if el <= 0: return
    d = ImageDraw.Draw(im); f = fit(text, ss, 42, 1560); w = tl(text, f); x = (W - w - 130) / 2; y = 1022
    d.rectangle((x - 20, y - 34, x + 130 + w + 20, y + 34), fill=INK)
    d.rectangle((x, y - 24, x + 104, y + 24), fill=CYAN); d.text((x + 52, y), tag, font=rc(36), fill=INK, anchor="mm")
    n = int(len(text) * min(1, el / 0.9)); d.text((x + 130, y - 1), text[:n], font=f, fill=WHITE, anchor="lm")
def head(im, idx, title, el, tg, frac):
    d = ImageDraw.Draw(im)
    for k in range(4):
        x0 = 8 + k * 478; d.rectangle((x0, 10, x0 + 470, 20), fill=(44, 40, 66)); p = 1 if k < idx else (frac if k == idx else 0)
        if p > 0: d.rectangle((x0, 10, x0 + 470 * p, 20), fill=YEL)
    if idx < 4:
        d.polygon([(80, 52), (300, 52), (340, 92), (340, 196), (120, 196), (80, 156)], fill=YEL)
        d.text((102, 124), "FIX", font=rc(62), fill=INK, anchor="lm"); d.text((284, 122), str(idx + 1), font=rc(146), fill=INK, anchor="mm")
        glitch(im, 384, 126, title, fit(title, rc, 124, 1440), WHITE, el, idx)
    else: glitch(im, 80, 126, title, fit(title, rc, 124, 1740), YEL, el, idx)

# ---------- stages ----------
SX0, SX1 = 80, 1840
def stage1(im, t, tg, c):
    p = (t - c[1] - 1.1) / 1.6; up = p > 0.6
    glass(im, (SX0, 236, SX1, 500), 0.9, YEL if up else LINE, 4 + (int(3 * pulse(tg)) if up else 0)); d = ImageDraw.Draw(im)
    d.text((126, 290), "INSTALL FIRST", font=ss(34), fill=CYAN, anchor="lm"); d.text((126, 392), "RED4ext", font=rc(130), fill=WHITE, anchor="lm")
    d.text((660, 290), "MADE FOR 2.5", font=ss(34), fill=GREY, anchor="lm"); d.text((660, 392), "1.31.1", font=mo(84), fill=MAG, anchor="lm")
    q = ease(p / 0.3)
    if q > 0: d.line([(648, 396), (648 + 330 * q, 396)], fill=MAG, width=9)
    arrow(d, 1030, 392, 90, YEL if up else LINE)
    d.text((1200, 290), "MADE FOR 2.51", font=ss(34), fill=CYAN if up else GREY, anchor="lm")
    bg = im.getpixel((1700, 470))
    if p <= 0: d.text((1200, 392), "?.??.?", font=mo(136), fill=(70, 66, 100), anchor="lm")
    else: roll(im, 1200, 392, "1.31.1", "1.32.0", mo(136), p, YEL, PANEL)
    if up: ImageDraw.Draw(im).text((1712, 400), "or\nnewer", font=ss(38), fill=WHITE, anchor="lm", spacing=2)
    d = ImageDraw.Draw(im)
    for k, (n, v) in enumerate((("Cyber Engine Tweaks", "1.39.2"), ("ArchiveXL", "1.29.0"), ("TweakXL", "1.13.0"), ("Codeware", "1.22.0"))):
        x0 = SX0 + k * 446; x1 = x0 + 422; e = t - c[3] - 0.5 - (0, 1.0, 1.7, 2.4)[k]; on = e > 0.35; hit = max(0, 1 - e / 0.6) if e > 0 else 0
        glass(im, (x0, 530, x1, 768), 0.88, mix(LINE, CYAN, 1 if on else 0), 4, 22); d = ImageDraw.Draw(im)
        d.text((x0 + 30, 582), n, font=fit(n, ss, 42, 360), fill=WHITE, anchor="lm"); d.text((x1 - 30, 736), str(k + 2), font=rc(44), fill=(96, 92, 130), anchor="rm")
        sq = abs(1 - 2 * ease(e / 0.45)) if 0 < e < 0.45 else 1   # flip like a board
        s = v if e > 0.22 else "update"; f = mo(80 if e > 0.22 else 56); w = int(tl(s, f)) + 4
        cell = Image.new("L", (w, 100), 0); ImageDraw.Draw(cell).text((0, 50), s, font=f, fill=255, anchor="lm"); hh = max(2, int(100 * sq)); cell = cell.resize((w, hh))
        im.paste(mix(CYAN, WHITE, hit) if e > 0.22 else (104, 100, 140), (x0 + 30, 668 - hh // 2), cell)
def folder(d, x, y, w, h, col, edge):
    d.polygon([(x, y - 22), (x + w * 0.34, y - 22), (x + w * 0.42, y), (x + w, y), (x + w, y + h), (x, y + h)], fill=col); d.line([(x, y), (x + w, y)], fill=edge, width=4)
    d.line([(x, y - 22), (x + w * 0.34, y - 22), (x + w * 0.42, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y - 22)], fill=edge, width=4)
def stage2(im, t, tg, c):
    glass(im, (SX0, 236, SX1, 334), 0.9, LINE, 3, 20)
    crumbs(im, 110, 285, ["Steam", "Right-click Cyberpunk 2077", "Manage", "Browse local files"], t - c[1] - 0.2, 3, tg, 40, 0.6, 68)
    glass(im, (SX0, 356, 1240, 640), 0.88, LINE, 4); d = ImageDraw.Draw(im); d.text((116, 396), "GAME FOLDER", font=ss(34), fill=GREY, anchor="lm")
    e = t - c[2]; mv = ease((e - 2.3) / 0.9); d.text((880, 396), "r6 stays where it is", font=ss(32), fill=CYAN if mv > 0.9 else (90, 88, 120), anchor="lm")
    hot = e > 1.5; outl = mix(LINE, YEL, mv)
    glass(im, (1290, 356, SX1, 640), 0.8, outl, 4); d = ImageDraw.Draw(im); d.text((1326, 396), "OUTSIDE THE GAME FOLDER", font=ss(34), fill=YEL if mv > 0.5 else GREY, anchor="lm")
    for k, (n, st) in enumerate((("r6", 0.2), ("cache", 0.9))):
        x = 130 + k * 370; on = e > st; folder(d, x, 470, 290, 134, (44, 42, 74) if on else (26, 24, 42), CYAN if on else LINE)
        d.text((x + 145, 540), n, font=mo(62), fill=WHITE if on else GREY, anchor="mm")
        d.text((x + 330, 540), "\\", font=mo(62), fill=CYAN if on else LINE, anchor="mm")
    z = 1 + 0.10 * ease((e - 1.5) / 0.4) + 0.03 * pulse(tg) * (1 if hot else 0); w, h = 310 * z, 134 * z
    x = 870 + (1405 - 870) * mv - (w - 310) / 2; y = 470 - (h - 134) / 2 - 80 * math.sin(math.pi * mv)
    if mv > 0: d.rectangle((870, 470, 1180, 604), outline=(80, 76, 110), width=3)
    folder(d, x, y, w, h, YEL if hot else (26, 24, 42), YEL if hot else LINE); d.text((x + w / 2, y + h / 2 + 3), "modded", font=mo(62 * z), fill=INK if hot else GREY, anchor="mm")
    v = t - c[4]; glass(im, (SX0, 662, SX1, 776), 0.9, CYAN if v > 0.5 else LINE, 4, 20)
    crumbs(im, 110, 719, ["Properties", "Installed Files", "Verify integrity of game files"], v + 0.2, 2, tg, 40, 0.25, 68)
    d = ImageDraw.Draw(im); bx0, bx1 = 1350, 1720; d.rectangle((bx0, 706, bx1, 732), fill=(40, 38, 62)); q = ease((v - 0.7) / 0.7)
    if q > 0: d.rectangle((bx0, 706, bx0 + (bx1 - bx0) * q, 732), fill=CYAN)
    check(d, 1776, 719, 44, (v - 1.4) / 0.25, CYAN, 10)
def stage3(im, t, tg, c):
    glass(im, (SX0, 236, SX1, 548), 0.93, LINE, 4); d = ImageDraw.Draw(im); d.rectangle((84, 240, 1810, 296), fill=(36, 34, 58))
    d.text((112, 268), "red4ext\\logs\\red4ext.log", font=mo(38), fill=CYAN, anchor="lm"); e = t - c[1]
    r = np.random.default_rng(5); y = 326
    for k in range(5):
        if k == 2: y = 494; continue
        x = 116; p = ease((t - 0.25 * k) / 0.5)
        for q in range(6):
            w = int(r.integers(50, 260)); d.rectangle((x, y - 7, x + w * p, y + 7), fill=(58, 55, 88)); x += w + 18
        y += 28 if k != 1 else 0
    ly = 436; el = t - 1.2
    if el > 0:
        hot = e > 0.8; n = int(len(LOGLINE) * min(1, el / 1.5)); f = fit(LOGLINE, mo, 40, 1660); d.rectangle((100, ly - 36, 1820, ly + 36), fill=mix((36, 30, 50), MAG, 0.55 + 0.2 * pulse(tg) if hot else 0), outline=MAG if hot else LINE, width=4)
        d.text((124, ly), LOGLINE[:n], font=f, fill=WHITE, anchor="lm")
        if n < len(LOGLINE): cx = 124 + tl(LOGLINE[:n], f); d.rectangle((cx + 4, ly - 20, cx + 24, ly + 20), fill=YEL)
    glass(im, (SX0, 572, 1000, 776), 0.9, LINE, 4); d = ImageDraw.Draw(im); d.text((112, 610), "red4ext\\plugins", font=mo(38), fill=CYAN, anchor="lm")
    mv = ease((e - 2.6) / 0.8)
    for k in range(3):
        if k == 1: continue
        x = 116 + k * 292; notch(d, (x, 652, x + 268, 744), (34, 44, 66), CYAN, 3, 16); d.text((x + 134, 697), "updated", font=ss(42), fill=WHITE, anchor="mm")
    x = 408 + (1072 - 408) * mv; y = 652 - 60 * math.sin(math.pi * mv); bad = e > 1.4
    if mv > 0: d.rectangle((408, 652, 676, 744), outline=(80, 76, 110), width=3)
    if mv > 0.02: d.text((1206, 610), "TAKEN OUT", font=ss(34), fill=mix(INK, MAG, mv), anchor="mm")
    notch(d, (x, y, x + 268, y + 92), MAG if bad else (34, 44, 66), MAG if bad else CYAN, 3, 16); d.text((x + 134, y + 45), "incompatible" if bad else "plugin", font=ss(38), fill=INK if bad else WHITE, anchor="mm")
    n = t - c[3]; q = ease(n / 0.4)
    if q > 0:
        h = 102 * q; glass(im, (1400, 674 - h, SX1, 674 + h), 0.92, YEL, 4, 20); d = ImageDraw.Draw(im)
        if q > 0.8:
            d.text((1430, 612), "Some players report", font=ss(36), fill=GREY, anchor="lm"); d.text((1430, 676), "1.32.3", font=mo(40), fill=WHITE, anchor="lm"); arrow(d, 1592, 676, 12, YEL); d.text((1656, 676), "1.32.1", font=mo(40), fill=YEL, anchor="lm"); d.text((1430, 736), "works better for them", font=ss(34), fill=GREY, anchor="lm")
def stage4(im, t, tg, c):
    glass(im, (SX0, 236, 640, 640), 0.92, YEL, 4); d = ImageDraw.Draw(im); d.text((360, 282), "GAME VERSION", font=ss(36), fill=GREY, anchor="mm")
    p = ease((t - c[1] - 3.2) / 0.9); wh = Image.new("RGB", (500, 250), (10, 9, 18)); dw = ImageDraw.Draw(wh)
    for k, s in enumerate(("2.51", "2.5")):
        dw.text((250, 125 + (p - k) * 210), s, font=rc(200), fill=mix(MAG if k == 0 else YEL, (90, 86, 120), 0 if (p > 0.5) == (k == 1) else 0.7), anchor="mm")
    im.paste(wh, (110, 318)); d.rectangle((110, 318, 610, 568), outline=LINE, width=3)
    d.text((360, 604), "patch rolled back" if p > 0.9 else "current patch", font=ss(36), fill=CYAN if p > 0.9 else GREY, anchor="mm")
    b = t - c[1]; glass(im, (670, 236, SX1, 640), 0.9, LINE, 4)
    crumbs(im, 700, 296, ["Properties", "Game Versions and Betas"], b - 0.3, 1, tg, 42, 1.0, 72)
    d = ImageDraw.Draw(im); q = ease((b - 1.7) / 0.5)
    d.rectangle((704, 360, 1806, 416), fill=(36, 34, 58), outline=LINE, width=3); d.rectangle((728, 381, 990, 395), fill=(88, 84, 122)); d.polygon([(1758, 380), (1782, 380), (1770, 398)], fill=CYAN)
    if q > 0:
        d.rectangle((704, 416, 1806, 416 + 206 * q), fill=(22, 21, 38), outline=LINE, width=3)
        if q > 0.95:
            d.rectangle((728, 440, 1010, 454), fill=(58, 55, 88)); hot = b > 2.6; g = 6 * pulse(tg) if hot else 0
            d.rectangle((716 - g, 478 - g / 2, 1794 + g, 566 + g / 2), fill=YEL if hot else (36, 34, 58)); d.text((748, 522), "2_5_old", font=mo(64), fill=INK if hot else WHITE, anchor="lm")
            if hot: check(d, 1730, 524, 46, (b - 2.9) / 0.35, INK, 11)
            d.rectangle((728, 588, 930, 602), fill=(58, 55, 88))
    s = t - 1.9; on = s > 0; glass(im, (SX0, 662, 1300, 776), 0.92, CYAN if on else LINE, 4, 20); d = ImageDraw.Draw(im)
    d.text((116, 694), "BACK UP SAVES FIRST", font=ss(32), fill=CYAN if on else GREY, anchor="lm"); path = "%USERPROFILE%\\Saved Games\\CD Projekt Red\\Cyberpunk 2077"; n = int(len(path) * max(0, min(1, s / 1.2)))
    d.text((116, 742), path[:n], font=fit(path, mo, 38, 1090), fill=WHITE, anchor="lm"); check(d, 1256, 720, 40, (s - 1.3) / 0.3, CYAN, 9)
    e = t - c[2]; on = e > 0.1; glass(im, (1326, 662, SX1, 776), 0.92, YEL if on else LINE, 4, 20); d = ImageDraw.Draw(im)
    d.text((1360, 694), "USE WITH", font=ss(32), fill=YEL if on else GREY, anchor="lm"); d.text((1360, 742), "RED4ext 1.31.1", font=mo(48), fill=WHITE if on else (90, 88, 120), anchor="lm")
STAGES = [stage1, stage2, stage3, stage4]

CUES = [None] * 5
def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); head(im, i, s["title"], 9 if i == 0 else t + 0.12, tg, t / dur)
        STAGES[i](im, t, tg, CUES[i]); tape(im, tg, t); whyline(im, s["why"], t - CUES[i][s["whycue"]]); return finish(im, tg)
    return draw
def outro(t, dur, tg):
    im = backdrop(tg); head(im, 4, "WHICH FIX WORKED? COMMENT THE NUMBER", t + 0.12, tg, 1)
    for k, (a, b) in enumerate(RECAP):
        e = t - 0.15 - k * 0.22; q = back(e / 0.4) if e > 0 else 0
        if q <= 0.05: continue
        x0 = SX0 + k * 446; cy = 506; h = 262 * q; hot = int(tg * 1.6) % 4 == k
        glass(im, (x0, cy - h, x0 + 422, cy + h), 0.92, YEL if hot else CYAN, 6 if hot else 4)
        if q > 0.9:
            d = ImageDraw.Draw(im); d.text((x0 + 36, 378), str(k + 1), font=rc(230), fill=YEL, anchor="lm"); check(d, x0 + 330, 340, 64, (e - 0.5) / 0.4, CYAN, 12)
            d.text((x0 + 36, 590), a, font=fit(a, rc, 84, 356), fill=WHITE, anchor="lm"); d.text((x0 + 36, 682), b, font=fit(b, ss, 40, 356), fill=CYAN, anchor="lm")
    tape(im, tg, t); whyline(im, "Full guide with Steam, GOG and Epic steps on the blog", t - CUES[4][1], "MORE"); return finish(im, tg)

def bed_nightpulse(tt):
    bar = 5.6; roots = np.array((36.71, 36.71, 29.14, 32.70))[(tt // bar).astype(int) % 4]; ph = tt % bar
    st = 0.35; on = tt % st; n = (tt // st).astype(int) % 16; acc = np.array((1, .35, .6, .35, .9, .35, .6, .5) * 2)[n]
    f = roots * 2 * np.array((1, 1, 1, 1, 1, 1, 1.5, 1, 1, 1, 1, 1, 1, 1, 1.2, 1))[n]; g = np.minimum(1, on / 0.012) * np.exp(-on * 7) * np.minimum(1, (st - on) / 0.02)
    bass = sum(np.sin(2 * np.pi * f * h * on) / h * np.exp(-on * 5 * h) for h in range(1, 7)) * g * acc
    env = np.minimum(1, ph / 0.9) * np.minimum(1, (bar - ph) / 0.9); swell = 0.65 + 0.35 * np.sin(2 * np.pi * tt / 11.2)
    pad = sum(np.sin(2 * np.pi * roots * r * dt * ph) for r in (4, 6, 9) for dt in (0.997, 1.003)) / 6 * env * swell
    kp = tt % 1.4; kick = np.sin(2 * np.pi * (44 * kp + 2.2 * (1 - np.exp(-kp * 28)))) * np.exp(-kp * 8)
    return bass * 0.55 + pad * 0.5 + kick * 0.55

def thumb(path):
    im = backdrop(12.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    lab = "CYBERPUNK 2077 · PATCH 2.51 · PC"; d.rectangle((40, 34, 40 + tl(lab, ss(38)) + 40, 96), fill=CYAN); d.text((60, 64), lab, font=ss(38), fill=INK, anchor="lm")
    d.polygon([(0, 128), (1280, 112), (1280, 470), (0, 486)], fill=MAG)
    for k, l in enumerate(("RED4ext did not", "initialize properly")): d.text((640, 214 + k * 166), l, font=fit("initialize properly", rc, 190, 1190), fill=INK if k == 0 else WHITE, anchor="mm", stroke_width=0 if k == 0 else 4, stroke_fill=INK)
    d.polygon([(330, 520), (910, 520), (950, 560), (950, 690), (370, 690), (330, 650)], fill=YEL); d.text((640, 606), "4 FIXES", font=rc(160), fill=INK, anchor="mm")
    im.save(path, quality=93)

def voice():
    """each sentence on its own so cue times are exact; cached for quick frame tests"""
    alls = [s["say"] for s in STEPS] + [OUTRO]; key = hashlib.md5(repr((alls, VOICE, SPEED)).encode()).hexdigest()[:10]; fn = f"{O}/tmp/voice_{key}.pkl"
    if os.path.exists(fn): return pickle.load(open(fn, "rb"))
    segs, cues = [], []
    for i, ls in enumerate(alls):
        lead = 0.05 if i == 0 else 0.22; parts = [np.zeros(int(lead * SR))]; cs = []; n = len(parts[0])
        for q, l in enumerate(ls):
            a = say(l, VOICE, SPEED, "EN"); ix = np.where(np.abs(a) > 0.008)[0]; a = a[max(0, ix[0] - 700):ix[-1] + 1600]
            g = np.zeros(int((0.14 if q < len(ls) - 1 else (0.28 if i < 4 else 1.0)) * SR)); cs.append(n / SR); parts += [a, g]; n += len(a) + len(g)
        segs.append(np.concatenate(parts)); cues.append(cs)
    pickle.dump((segs, cues), open(fn, "wb")); return segs, cues

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    segs, cs = voice(); CUES[:] = cs; durs = [len(a) / SR for a in segs]; dr = [step_drawer(i) for i in range(4)] + [outro]
    print("durations", [round(x, 2) for x in durs], "total", round(sum(durs), 2)); print("cues", [[round(x, 2) for x in c] for c in cs])
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for i in range(5):
            for q, fr in enumerate((0.0 if i == 0 else 0.03, 0.5, 0.95)): dr[i](durs[i] * fr, durs[i], sum(durs[:i]) + durs[i] * fr).save(f"{O}/tmp/test_{i + 1}{'abc'[q]}.jpg", quality=85)
        sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, dr, bed_nightpulse, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
