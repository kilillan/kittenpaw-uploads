"""Orbital mission-briefing theme (HELLDIVERS 2 on PC: crash / error 0xc0000142 after the Easy Anti-Cheat update). English.
Usage: dropbrief_make.py [frames|voice]
Look: a briefing terminal on a ship in orbit. Olive-black space with a slow starfield, the lit rim of a dark planet
turning along the bottom left, and thin drop streaks that fall diagonally now and then. Sliding hazard stripes top and
bottom. Bone white text, hazard YELLOW only for the item to act on, signal red only for the error, green for done.
Anton for titles, numerals and the code, Fira Sans for menu names. No logos, characters, skulls, flags or game UI.
Layout: RIGHT a tall status panel with the exact error code and Windows message for the whole video and four status
lamps that turn green as fixes finish. LEFT, full height: an outlined two-digit fix number, the title, then the menu
path as CHEVRON arrows that wipe in left to right across two rows; the key chevron is yellow and pulses. Under them
a TYPED 'why' line with a caret. Bottom left a small source tag.
Motion: drifting stars, turning planet rim, falling streaks, sliding hazard stripes, chevron wipes, pulsing key
chevron, typed reason line, blinking error lamp.
Music: slow march: low brass-like pulses in D minor, a soft kick on 1 and 3, a brushed noise snare on 2 and 4.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "helldivers2_eac_0xc0000142_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
AN = GF + "/anton/Anton-Regular.ttf"; FS = GF + "/firasans/FiraSans-"
def an(s): return font(AN, s)
def fb(s): return font(FS + "Bold.ttf", s)
def fx(s): return font(FS + "ExtraBold.ttf", s)
def fm(s): return font(FS + "Medium.ttf", s)

W, H = 1920, 1080
BG0 = (10, 12, 8); BG1 = (26, 30, 18); BONE = (236, 232, 214); DIM = (146, 148, 122); LINE = (74, 78, 56)
YEL = (255, 214, 0); RED = (255, 64, 48); GRN = (120, 220, 110); PANEL = (16, 18, 12); INK = (14, 14, 8)
CODE = "0xc0000142"
MSG = ["The application was", "unable to start correctly"]
VOICE, SPEED = "af_heart", 1.18

STEPS = [
    dict(title="RESTART, DON'T SHUT DOWN", key=2, span=(0.50, 0.72),
         path=["Start", "Power", "Restart"],
         why="Arrowhead calls a full Restart the main fix for 0xc0000142.",
         say="Helldivers 2 crashing with error zero x c, zero zero zero zero one four two, after the Easy Anti-Cheat update? "
             "Restart your PC. Start, Power, Restart, not Shut down. "
             "Arrowhead calls this the main fix for that code."),
    dict(title="REMOVE THE OLD ANTI-CHEAT", key=4, span=(0.20, 0.66),
         path=["Steam Library", "Right-click HELLDIVERS 2", "Manage", "Browse local files", "Run GGuninst.exe", "Delete bin \\ GameGuard"],
         why="Arrowhead lists this for crashes after the anti-cheat switch.",
         say="Fix two. Clear out the old anti-cheat. In Steam, right-click Helldivers 2, Manage, Browse local files, "
             "and run G G uninst dot e x e. If a GameGuard folder is still inside bin, delete it."),
    dict(title="PURGE MODS + APPDATA FOLDER", key=3, span=(0.18, 0.70),
         path=["Remove every mod file", "Press Win + R", "%appdata%\\Arrowhead", "Delete the Helldivers2 folder"],
         why="Uninstalled mods can leave files behind. Settings reset.",
         say="Fix three. Remove every mod file, even from mods you uninstalled. "
             "Then press Windows and R, type percent appdata percent, backslash Arrowhead, and delete the Helldivers 2 folder. "
             "Your settings will reset."),
    dict(title="VERIFY, THEN REBUILD BIN + DATA", key=3, span=(0.14, 0.66),
         path=["Right-click HELLDIVERS 2", "Properties", "Installed Files", "Verify integrity of game files", "Still crashing: delete bin + data", "Verify again"],
         why="Steam downloads clean copies of whatever is missing.",
         say="Fix four. Right-click the game, Properties, Installed Files, Verify integrity of game files. "
             "Still crashing? Delete the bin and data folders, then verify again, so Steam downloads clean copies."),
]
OUTRO = "All four come from Arrowhead's support page. Which one worked for you? Tell me in the comments."

rng = np.random.default_rng(1231)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

def _base():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    q = np.clip(1.1 - ((x - 0.25) ** 2 * 1.2 + (y - 1.05) ** 2 * 2.0), 0, 1)[..., None]
    arr = np.array(BG0, float) + (np.array(BG1, float) - np.array(BG0, float)) * q + rng.normal(0, 1.2, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.6), rng.uniform(3, 14), rng.uniform(0, 6.28)) for _ in range(150)]
PR = 1500
def _planet():
    n = 900; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, n - 6, n - 6), fill=(12, 15, 9, 255))
    for k in range(60):
        a = rng.uniform(0, 360); r = rng.uniform(0.80, 0.985) * (n / 2 - 6); ln = rng.uniform(4, 22)
        d.arc((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), a, a + ln, fill=(56, 66, 34, 255), width=int(rng.uniform(2, 7)))
    d.ellipse((6, 6, n - 6, n - 6), outline=(214, 196, 60, 255), width=3)
    return im
PLAN = _planet()
GLOW = None
def _glow():
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g); cx, cy = 420, 1080 + PR - 130
    d.ellipse((cx - PR - 14, cy - PR - 14, cx + PR + 14, cy + PR + 14), outline=150, width=22)
    return g.filter(ImageFilter.GaussianBlur(26))
GLOW = _glow()

def stripes(d, y0, y1, tg, alpha=255):
    off = (tg * 40) % 80
    for k in range(-2, W // 80 + 3):
        x = k * 80 + off; d.polygon([(x, y1), (x + 40, y1), (x + 40 + (y1 - y0), y0), (x + (y1 - y0), y0)], fill=YEL + (alpha,))

def backdrop(tg):
    im = BASE.copy(); im.paste((150, 140, 40), (0, 0), GLOW.point(lambda v: int(v * 0.55)))
    cx, cy = 420, 1080 + PR - 130
    p = PLAN.rotate(-tg * 1.2, Image.BICUBIC).resize((PR * 2, PR * 2), Image.BILINEAR).crop((0, 0, PR * 2, 300))
    im.paste(p, (cx - PR, cy - PR), p)
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, s, v, ph in STARS:
        xx = (x - tg * v) % W
        if y > 860 and xx < 1300: continue
        al = int(120 + 100 * math.sin(tg * 1.3 + ph)); d.ellipse((xx - s, y - s, xx + s, y + s), fill=(236, 232, 214, max(30, al)))
    for j in range(3):
        ph = (tg * 0.22 + j * 0.37) % 1.0
        if ph < 0.25:
            q = ph / 0.25; x = 300 + j * 420 + 420 * q; y = -60 + 900 * q
            d.line((x, y, x - 70, y - 150), fill=(255, 190, 80, int(200 * (1 - q))), width=4)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 230, 160, int(255 * (1 - q))))
    d.rectangle((0, 0, W, 30), fill=INK + (255,)); stripes(d, 0, 30, tg)
    d.rectangle((0, H - 22, W, H), fill=INK + (255,)); stripes(d, H - 22, H, -tg)
    return im, d

# ---------- status panel (right) ----------
PX0, PX1 = 1490, 1872
def panel(d, idx, t, tg, final=False):
    d.rectangle((PX0, 70, PX1, 1016), fill=PANEL + (232,), outline=LINE + (255,), width=3)
    d.rectangle((PX0, 70, PX1, 78), fill=RED + (255,))
    g = 0.5 + 0.5 * math.sin(tg * 5.0)
    d.ellipse((PX0 + 30, 112, PX0 + 58, 140), fill=mix((90, 24, 18), RED, g) + (255,))
    d.text((PX0 + 74, 126), "ERROR", font=an(44), fill=RED, anchor="lm")
    d.text(((PX0 + PX1) / 2, 222), CODE, font=fit(CODE, an, 110, PX1 - PX0 - 44), fill=BONE, anchor="mm")
    for j, l in enumerate(MSG):
        d.text(((PX0 + PX1) / 2, 312 + j * 40), l, font=fit(l, fm, 30, PX1 - PX0 - 40), fill=DIM, anchor="mm")
    d.line((PX0 + 24, 392, PX1 - 24, 392), fill=LINE + (255,), width=2)
    d.text((PX0 + 30, 428), "HELLDIVERS 2 · PC", font=an(36), fill=YEL, anchor="lm")
    d.text((PX0 + 30, 472), "after the Easy Anti-Cheat update", font=fit("after the Easy Anti-Cheat update", fm, 26, PX1 - PX0 - 56), fill=DIM, anchor="lm")
    for k in range(4):
        y = 560 + k * 110; cur = (k == idx) and not final; done = k < idx or final
        col = GRN if done else (YEL if cur else LINE)
        d.rectangle((PX0 + 28, y - 40, PX1 - 28, y + 40), outline=col + (255,), width=4 if cur else 2, fill=(30, 34, 20, 200) if cur else None)
        d.text((PX0 + 64, y - 2), f"0{k + 1}", font=an(48), fill=col, anchor="mm")
        lab = "DONE" if done else ("ACTIVE" if cur else "STANDBY")
        d.text((PX0 + 110, y - 2), "FIX  " + lab, font=an(32), fill=BONE if cur else col, anchor="lm")
        if done:
            pd = ease(t / 0.7) if (k == idx - 1 or (final and k == 3)) else 1.0
            check(d, PX1 - 62, y, 30, pd, GRN, 6)
        elif cur:
            gg = 0.5 + 0.5 * math.sin(tg * 6); d.ellipse((PX1 - 74, y - 12, PX1 - 50, y + 12), fill=mix((110, 90, 0), YEL, gg) + (255,))

# ---------- chevrons ----------
def chevron(d, x, y, w, h, fill, outline=None, wipe=1.0):
    if wipe <= 0: return
    t = 26; ww = w * wipe
    pts = [(x, y), (x + max(t, ww) - t, y), (x + max(t, ww), y + h / 2), (x + max(t, ww) - t, y + h), (x, y + h), (x + t * min(1, ww / t), y + h / 2)]
    d.polygon(pts, fill=fill)
    if outline: d.line(pts + [pts[0]], fill=outline, width=3)

LX0, LX1 = 70, 1430
def layout(path):
    """Place chevrons on rows; returns [(x, y, w, f)]."""
    out = []; x = LX0; y = 452; h = 84
    for c in path:
        f = fit(c, fb, 42, 560); w = tl(c, f) + 96
        if x + w > LX1: x = LX0; y += h + 24
        out.append((x, y, w, f)); x += w + 6
    return out, h

def step_drawer(i):
    s = STEPS[i]; n = len(s["path"]); pos, ch = layout(s["path"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg); panel(d, i, t, tg)
        p = 1.0 if first else ease(t / 0.4)
        num = f"0{i + 1}"; f = an(300)
        d.text((LX0 - 6 - int(60 * (1 - p)), 230), num, font=f, fill=(0, 0, 0, 0), anchor="lm", stroke_width=5, stroke_fill=YEL + (int(255 * p),))
        tx = LX0 + 340
        d.text((tx, 150), f"FIX {i + 1} OF 4", font=an(46), fill=DIM + (int(255 * p),), anchor="lm")
        d.text((tx + int(50 * (1 - p)), 262), s["title"], font=fit(s["title"], an, 96, LX1 - tx), fill=BONE + (int(255 * p),), anchor="lm")
        a, b = s["span"]
        for k, c in enumerate(s["path"]):
            tk = (b * D * k / max(1, n - 1)) if first else a * D + (b - a) * D * k / max(1, n - 1)
            q = 1.0 if (first and k == 0) else (ease(min(1, (t - tk) / 0.45)) if t >= tk else 0)
            if q <= 0: continue
            x, y, w, f = pos[k]; key = k == s["key"]
            if key:
                g = 0.5 + 0.5 * math.sin(tg * 4.6)
                chevron(d, x - 8, y - 8, w + 16, ch + 16, (0, 0, 0, 0), YEL + (int(60 + 180 * g),), q)
                chevron(d, x, y, w, ch, YEL + (255,), None, q)
            else:
                chevron(d, x, y, w, ch, (44, 48, 30, 245), DIM + (255,), q)
            if q > 0.75:
                al = int(255 * (q - 0.75) / 0.25)
                d.text((x + 52, y + ch / 2 - 3), c, font=fx(f.size) if key else f, fill=(INK if key else BONE) + (al,), anchor="lm")
        tw = D * min(0.86, b + 0.06); q = (t - tw)
        if q > 0:
            y = 836; txt = s["why"]; nchar = int(min(len(txt), q * 34)); shown = txt[:nchar]
            d.rectangle((LX0, y - 44, LX0 + 150, y + 44), fill=(RED if "reset" in txt else GRN) + (255,))
            d.text((LX0 + 75, y - 2), "NOTE" if "reset" in txt else "WHY", font=an(50), fill=INK, anchor="mm")
            f = fit(txt, fb, 44, LX1 - LX0 - 190)
            d.text((LX0 + 176, y - 2), shown, font=f, fill=BONE, anchor="lm")
            if nchar < len(txt) or int(tg * 2.5) % 2 == 0:
                cx = LX0 + 176 + tl(shown, f) + 6; d.rectangle((cx, y - 24, cx + 14, y + 24), fill=YEL + (255,))
        d.text((LX0, 916), "SOURCE: ARROWHEAD SUPPORT ARTICLE, UPDATED DEC 27, 2026", font=fm(26), fill=DIM, anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); panel(d, 4, t, tg, True)
    d.text((LX0, 250), "WHICH FIX WORKED?", font=an(170), fill=BONE, anchor="lm")
    d.text((LX0, 390), "All four steps are from Arrowhead's support page", font=fb(46), fill=DIM, anchor="lm")
    hot = int(t / 0.7) % 4
    for k in range(4):
        q = back(min(1, max(0, (t - 0.2 - k * 0.15) / 0.4)))
        if q <= 0: continue
        x = LX0 + k * 336; y = 500; on = k == hot
        chevron(d, x, y, 320, 220, (YEL if on else (44, 48, 30)) + (255,), None if on else DIM + (255,), q)
        if q > 0.8: d.text((x + 150, y + 104), f"0{k + 1}", font=an(130), fill=INK if on else BONE, anchor="mm")
    d.text((LX0, 820), "COMMENT BELOW", font=an(80), fill=YEL, anchor="lm")
    return im

def bed_march(tt):
    beat = 0.6; roots = np.array((73.42, 73.42, 58.27, 65.41))  # D, D, Bb, C
    bar = beat * 4; idx = (tt // bar).astype(int) % 4; f = roots[idx]; on = tt % beat; b = (tt // beat).astype(int) % 4
    brass = np.zeros_like(tt)
    for h, a in ((1, 1.0), (2, 0.5), (3, 0.33), (4, 0.2), (5, 0.12)):
        brass += a * np.sin(2 * np.pi * f * h * tt)
    env = np.minimum(1, on / 0.03) * np.exp(-on * 2.4); brass *= env
    fifth = np.sin(2 * np.pi * f * 3 * tt) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / (bar * 4)))
    kick = np.where((b % 2) == 0, np.sin(2 * np.pi * (46 + 70 * np.exp(-on * 28)) * on) * np.exp(-on * 8), 0)
    nz = np.random.default_rng(7).standard_normal(len(tt))
    sn = np.where((b % 2) == 1, nz * np.exp(-on * 16) * 0.5, 0)
    roll = np.where(b == 3, nz * np.exp(-((tt % (beat / 4))) * 40) * 0.18 * (on > beat / 2), 0)
    return brass * 0.42 + fifth * 0.2 + kick * 0.55 + sn * 0.3 + roll

def thumb(path):
    im, d = backdrop(4.0)
    d.rectangle((560, 120, 1360, 230), fill=YEL); d.text((960, 172), "HELLDIVERS 2 · PC", font=an(80), fill=INK, anchor="mm")
    d.text((960, 480), CODE, font=an(380), fill=BONE, anchor="mm", stroke_width=6, stroke_fill=RED)
    d.text((960, 800), "CRASH AFTER EAC UPDATE · 4 FIXES", font=an(110), fill=YEL, anchor="mm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 55
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 14), ("b", step_drawer(0), 13.0, 14), ("c", step_drawer(1), 12.5, 14), ("d", step_drawer(2), 14.0, 15), ("e", step_drawer(3), 13.5, 15), ("f", outro, 3.0, 6)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.2, 0.25) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_march, -31)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
