"""Night arcade match-screen theme (MARVEL Tokon: Fighting Souls on PC will not launch: 0xc0000142). English.
Usage: neonround_make.py [frames|voice]
Look: a dark arcade hall after midnight. Plum-black wall panels, one hot magenta and one yellow neon tube crossing
behind the action, both mirrored in a wet floor. Anton (slanted) for titles and numerals, Fira Sans for rows.
Magenta is the room and the error, YELLOW is only for the item to act on, mint is only for "good / done".
No logos, characters, game art or game UI.
Layout: like the top of a match screen. TOP CENTRE a round-timer dial with the fix number, its ring running down with the
step. Two slanted meters either side of it (fixes 1-2 left, 3-4 right) that fill as fixes finish. TOP RIGHT, under the
meter, a neon sign box with the error code for the whole video. MIDDLE a command list where each menu path is typed, plus a
small machine that acts out the fix. LOWER THIRD a full-width slanted banner: title, an honesty tag (developer's fix /
standard step / player report) and the "why it works" line.
Motion: neon flicker, rising sparks, slow push-in, typewriter paths timed to the voice (each sentence is synthesised on
its own), key item zooming and glowing, a two-colour slash across the screen between fixes.
Music: driving 16th-note arcade bass in E minor at 132 bpm, kick and hat, bright off-beat brass-like stabs.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from kp_common import *

NAME = "marvel_tokon_0xc0000142_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
FS = GF + "/firasans/FiraSans-"
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def fb(s): return font(FS + "Bold.ttf", s)
def fx(s): return font(FS + "ExtraBold.ttf", s)
def fm(s): return font(FS + "Medium.ttf", s)
def fi_(s): return font(FS + "BlackItalic.ttf", s)

W, H = 1920, 1080
INK = (18, 6, 24); PANEL = (26, 9, 36); WHITE = (255, 250, 253); DIM = (204, 178, 214)
MAG = (255, 44, 142); YEL = (255, 222, 52); MINT = (92, 240, 176); PLUM = (84, 30, 104)
CODE = "0xc0000142"; GAME = "MARVEL Tōkon: Fighting Souls"
VOICE, SPEED, GAP = "af_heart", 1.1, 0.17

# rows: (crumbs, index of the key crumb or None, cue text in the narration where typing starts)
STEPS = [
    dict(short="UPDATE", title="UPDATE THE GAME", tag="DEVELOPER'S FIX", tcol=MINT,
         why="The December 14, 2026 patch fixes this exact launch crash.",
         rows=[(["Steam", "Exit", "reopen Steam"], None, None), (["Library", GAME], None, "Marvel"),
               (["Update"], 0, "update the game")],
         note=("Epic: restart the launcher, then update the game", "On Epic"),
         say=["Marvel Tokon error zero x c, four zeros, one four two?", "Fix one: update the game.",
              "The December fourteenth patch fixes this exact crash.",
              "Exit Steam fully, reopen it, find the game in your Library, and hit Update.",
              "On Epic, restart the launcher and update there."]),
    dict(short="VERIFY", title="VERIFY THE GAME FILES", tag="STANDARD STEAM STEP", tcol=DIM,
         why="Only missing or damaged files get replaced. Saves are not touched.",
         rows=[(["Library", "right-click the game"], None, "Already"), (["Properties", "Installed Files"], None, "open Properties"),
               (["Verify integrity of game files"], 0, "then Verify")],
         note=("Then restart the PC and launch the game", "so your saves"),
         say=["Already up to date?", "Right-click the game, open Properties, Installed Files, then Verify integrity of game files.",
              "Steam replaces only what's missing or damaged, so your saves stay safe."]),
    dict(short="PC SDK", title="REINSTALL THE PC SDK", tag="PLAYER REPORT: MIXED RESULTS", tcol=YEL,
         why="The game uses it at startup. Reinstalling the game won't repair it.",
         rows=[(["Settings", "Apps", "Installed apps"], None, "Fix three"), (["PlayStation PC SDK", "Uninstall"], 0, "Uninstall"),
               (["Right-click the game", "Manage", "Browse local files"], None, "in Windows"),
               (["MTFS", "Binaries", "Win64", "Prerequisites", "PSPCRUNTIME"], None, "Then, inside"),
               ([".bat file", "Run as administrator"], 1, "run the dot")],
         note=None,
         say=["Fix three is a player tip, with mixed results.", "Uninstall PlayStation PC S D K in Windows.",
              "Then, inside this game folder, run the dot bat file as administrator.",
              "The game uses that runtime at startup, and reinstalling the game won't repair it."]),
    dict(short="VISUAL C++", title="REPAIR VISUAL C++", tag="STANDARD WINDOWS STEP", tcol=DIM,
         why="A broken runtime can stop an app before it even opens.",
         rows=[(["Settings", "Apps", "Installed apps"], None, "Last"), (["Microsoft Visual C++ 2015-2022 Redistributable"], None, "In Installed"),
               (["Three dots", "Modify", "Repair"], 2, "click its")],
         note=("Do x64 and x86 if both are listed, then restart the PC", "then restart"),
         say=["Last, repair Visual C plus plus.", "In Installed apps, click its three dots, Modify, Repair, then restart the PC.",
              "A broken runtime can stop an app before it even opens."]),
]
OUTRO = ["So, which fix got you into the fight?", "Tell us in the comments."]
OUT_ROWS = ["Update the game", "Verify the game files", "Reinstall the PC SDK", "Repair Visual C++"]

rng = np.random.default_rng(142)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))
def scale(im, k): return im.point(lambda v: min(255, int(v * k)))
def shear(im, k=0.16):
    """Slant a drawing to the right around its bottom edge."""
    w, h = im.size
    return im.transform((w + int(h * k), h), Image.AFFINE, (1, k, -h * k, 0, 1, 0), Image.BICUBIC)

# ---------- room ----------
BW, BH = 2120, 1192; FY = 850       # floor line
def _tube(pts, col, w=13):
    """Neon tube on black: wide haze, tight halo, hot core. Mirrored in the floor."""
    def ln(width, blur, div):
        m = Image.new("L", (BW // div, BH // div), 0); d = ImageDraw.Draw(m)
        q = [(x / div, y / div) for x, y in pts]; d.line(q, fill=255, width=max(1, int(width / div)), joint="curve")
        return m.filter(ImageFilter.GaussianBlur(blur / div)).resize((BW, BH), Image.BICUBIC)
    a = np.zeros((BH, BW, 3), float); c = np.array(col, float)
    a += np.asarray(ln(120, 120, 8), float)[..., None] / 255 * c * 0.62
    a += np.asarray(ln(34, 20, 4), float)[..., None] / 255 * c * 0.75
    core = np.asarray(ln(w, 1.6, 1), float)[..., None] / 255
    a = a * (1 - core) + core * (c * 0.35 + 255 * 0.65)
    a[FY:] = 0
    n = BH - FY; mir = Image.fromarray(a[FY - n:FY][::-1].clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(9))
    fade = np.linspace(0.55, 0.12, n)[:, None, None]
    a[FY:] = np.asarray(mir, float) * fade
    return Image.fromarray(a.clip(0, 255).astype("uint8"))
def _room():
    y = np.linspace(0, 1, BH)[:, None, None]
    arr = np.array((15, 5, 22.)) + (np.array((44, 14, 58.)) - np.array((15, 5, 22.))) * np.clip(y * 1.35, 0, 1)
    arr = np.repeat(arr, BW, 1); arr[FY:] = np.array((16, 5, 23.)) + rng.normal(0, 2.2, (BH - FY, BW, 1))
    im = Image.fromarray((arr + rng.normal(0, 1.2, (BH, BW, 1))).clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for k, x in enumerate(range(-40, BW, 212)):          # wall panels with bolts
        d.rectangle((x, 0, x + 204, FY - 8), outline=(58, 22, 74), width=2)
        for yy in range(90, FY, 250): d.ellipse((x + 12, yy, x + 20, yy + 8), fill=(70, 28, 88)); d.ellipse((x + 184, yy, x + 192, yy + 8), fill=(70, 28, 88))
    d.rectangle((0, FY - 8, BW, FY), fill=(66, 24, 82))
    for k in range(-14, 15): d.line((BW / 2 + k * 90, FY, BW / 2 + k * 330, BH), fill=(34, 12, 44), width=2)
    for k in range(1, 6): d.line((0, FY + k * k * 13, BW, FY + k * k * 13), fill=(34, 12, 44), width=2)
    return im
ROOM = _room()
T_MAG = _tube([(-40, 640), (640, 640), (1010, 250), (1010, -40)], MAG)
T_YEL = _tube([(BW + 40, 660), (1500, 660), (1110, 270), (1110, -40)], YEL)
SPK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.4, 4.2), rng.uniform(0, 6.28), rng.uniform(24, 90), int(rng.integers(0, 2))) for _ in range(80)]

def flick(tg, ph):
    v = 0.92 + 0.05 * math.sin(tg * 2.3 + ph) + 0.02 * math.sin(tg * 31 + ph)
    q = (tg + ph * 1.7) % 6.1
    if q < 0.05 or 0.11 < q < 0.17: v *= 0.62
    return v
def backdrop(tg):
    f = tg / max(1.0, STATE.get("total", 57.0)); z = 1.10 - 0.09 * ease(f)
    ox = (BW - W * z) * (0.5 + 0.4 * math.sin(tg * 0.13)); oy = (BH - H * z) * 0.5
    m = lambda s: s.transform((W, H), Image.AFFINE, (z, 0, ox, 0, z, oy), Image.BILINEAR)
    im = ImageChops.add(ImageChops.add(m(ROOM), scale(m(T_MAG), flick(tg, 0))), scale(m(T_YEL), flick(tg, 2.1) * 0.8))
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, ph, v, c in SPK:
        yy = (y - tg * v) % (H + 40) - 20; xx = x + 26 * math.sin(tg * 0.8 + ph); a = int(110 + 100 * math.sin(tg * 3.1 + ph))
        col = MAG if c else YEL
        d.ellipse((xx - r * 2.4, yy - r * 2.4, xx + r * 2.4, yy + r * 2.4), fill=col + (int(max(0, a) * 0.22),)); d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=col + (max(30, a),))
    return im

# ---------- static furniture ----------
_gl = {}
def glow_box(im, box, col, k=1.0, r=16, blur=18, w=10):
    x0, y0, x1, y1 = [int(v) for v in box]; p = 60; key = (x1 - x0, y1 - y0, r, blur, w)
    if key not in _gl:
        m = Image.new("L", (x1 - x0 + 2 * p, y1 - y0 + 2 * p), 0)
        ImageDraw.Draw(m).rounded_rectangle((p, p, p + x1 - x0, p + y1 - y0), r, outline=255, width=w); _gl[key] = m.filter(ImageFilter.GaussianBlur(blur))
    m = _gl[key]; im.paste(col, (x0 - p, y0 - p), m.point(lambda v: min(255, int(v * 1.9 * k))))

SX0, SY0, SX1, SY1 = 1262, 122, 1864, 262          # sign box
def _sign():
    im = Image.new("RGBA", (SX1 - SX0 + 120, SY1 - SY0 + 120), (0, 0, 0, 0)); w, h = SX1 - SX0, SY1 - SY0
    f = fit(CODE, fx, 112, w - 56)
    g = Image.new("L", im.size, 0); d = ImageDraw.Draw(g)
    d.rounded_rectangle((60, 60, 60 + w, 60 + h), 22, outline=255, width=9); d.text((60 + w / 2, 58 + h / 2), CODE, font=f, fill=120, anchor="mm")
    g = g.filter(ImageFilter.GaussianBlur(17)).point(lambda v: min(255, int(v * 1.7)))
    back_ = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(back_).rounded_rectangle((60, 60, 60 + w, 60 + h), 22, fill=(30, 4, 26, 255))
    halo = Image.new("RGBA", im.size, MAG + (0,)); halo.putalpha(g)
    im = Image.alpha_composite(back_, halo); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 60, 60 + w, 60 + h), 22, outline=(255, 176, 216, 255), width=5)
    d.text((60 + w / 2, 58 + h / 2), CODE, font=f, fill=WHITE + (255,), anchor="mm", stroke_width=2, stroke_fill=(255, 60, 150, 255))
    return im
SIGN = _sign()
def sign(im, tg):
    im.paste(SIGN, (SX0 - 60, SY0 - 60), SIGN)
    k = 0.5 + 0.5 * math.sin(tg * 3.2); ImageDraw.Draw(im, "RGBA").rounded_rectangle((SX0 - 9, SY0 - 9, SX1 + 9, SY1 + 9), 30, outline=MAG + (int(50 + 150 * k),), width=4)

DX, DY, DR = 960, 132, 112
def dial(im, idx, frac, t, last=False):
    S = 2; n = (DR + 14) * 2 * S; a = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(a); c = n / 2
    def ci(r, **k): d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), **k)
    ci(DR + 8, fill=(255, 250, 253, 255)); ci(DR + 2, fill=INK + (255,))
    end = -90 + 360 * (1 - max(0.0, min(1.0, frac)))
    r = DR - 4
    if end > -89: d.arc((c - r * S, c - r * S, c + r * S, c + r * S), -90, end, fill=YEL + (255,), width=17 * S)
    for k in range(60):
        an_ = k * math.pi / 30; d.line((c + (DR - 22) * S * math.sin(an_), c - (DR - 22) * S * math.cos(an_), c + (DR - 4) * S * math.sin(an_), c - (DR - 4) * S * math.cos(an_)), fill=INK + (255,), width=3 * S)
    pop = 1.0 if (idx == 0 and not last) else 1 + 0.55 * (1 - ease(t / 0.35))
    if last: d.text((c, c - 4 * S), "GO!", font=an(int(92 * S * pop)), fill=YEL + (255,), anchor="mm")
    else:
        d.text((c, c - 56 * S), "FIX", font=an(33 * S), fill=DIM + (255,), anchor="mm")
        d.text((c, c + 19 * S), str(idx + 1), font=an(int(112 * S * min(pop, 1.3))), fill=WHITE + (255,), anchor="mm")
    a = a.resize((n // S, n // S), Image.LANCZOS); im.paste(a, (DX - n // (2 * S), DY - n // (2 * S)), a)

MY0, MY1 = 34, 104
def meters(im, idx, frac, tg):
    d = ImageDraw.Draw(im, "RGBA"); k_ = 0.22
    for side in (0, 1):
        x0, x1 = (56, 836) if side == 0 else (1084, 1864)
        def par(a, b, y0, y1, **kw):
            s = k_ if side == 0 else -k_            # meters lean toward the dial
            d.polygon([(a + s * (y0 - MY0), y0), (b + s * (y0 - MY0), y0), (b + s * (y1 - MY0), y1), (a + s * (y1 - MY0), y1)], **kw)
        par(x0 - 6, x1 + 6, MY0 - 6, MY1 + 6, fill=WHITE + (255,)); par(x0, x1, MY0, MY1, fill=(40, 12, 50, 255))
        for j in range(2):
            s = side * 2 + j; a = x0 + j * 390; b = a + (384 if j == 0 else 390)
            p = 1.0 if s < idx else frac if s == idx else 0.0
            if p > 0: par(a, a + (b - a) * p, MY0, MY1, fill=(MINT if p >= 1 else MAG) + (255,)); par(a, a + (b - a) * p, MY0, MY0 + 14, fill=(255, 255, 255, 90))
            if j == 0: par(b, b + 6, MY0, MY1, fill=WHITE + (255,))
            txt = f"{s + 1}  {STEPS[s]['short']}"; done = p >= 1
            d.text(((a + b) / 2 + (7 if side == 0 else -7), (MY0 + MY1) / 2 + 1), txt, font=fx(39), fill=INK if done else WHITE, anchor="mm", stroke_width=0 if done else 3, stroke_fill=INK)
    d.text((56, 168), GAME, font=fb(47), fill=WHITE, anchor="lm", stroke_width=4, stroke_fill=INK)
    d.text((56, 226), "PC (Steam, Epic): game won't start", font=fm(38), fill=DIM, anchor="lm", stroke_width=4, stroke_fill=INK)

# ---------- banner ----------
BY0, BY1 = 738, 1046
def _banner():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, BY0 + 26), (W, BY0 - 14), (W, BY1 - 14), (0, BY1 + 14)], fill=(255, 44, 142, 255))
    d.polygon([(0, BY0 + 38), (W, BY0 - 2), (W, BY1 - 26), (0, BY1 + 2)], fill=(20, 6, 28, 255))
    d.polygon([(0, BY0 + 38), (30, BY0 + 37), (30, BY1 + 1), (0, BY1 + 2)], fill=YEL + (255,))
    return im
BAN = _banner()
_ti = {}
def title_im(txt, size, maxw):
    if txt not in _ti:
        f = fit(txt, an, size, maxw); w = int(tl(txt, f)); h = int(size * 1.5)
        m = Image.new("RGBA", (w + 20, h), WHITE + (0,)); ImageDraw.Draw(m).text((8, h / 2), txt, font=f, fill=WHITE + (255,), anchor="lm"); _ti[txt] = shear(m)
    return _ti[txt]
def banner(im, s, t, first, why_at):
    im.paste(BAN, (0, 0), BAN); p = 1.0 if first else ease((t - 0.12) / 0.35)
    ti = title_im(s["title"], 122, 1060); m = ti.getchannel("A").point(lambda v: int(v * p))
    im.paste(WHITE, (56 - int(160 * (1 - p)), 858 - ti.size[1] // 2), m)
    d = ImageDraw.Draw(im, "RGBA"); f = fit(s["tag"], fx, 42, 560); w = tl(s["tag"], f) + 56; x1 = 1864
    if p > 0.5:
        d.polygon([(x1 - w + 14, 818), (x1 + 0, 818), (x1 - 14, 890), (x1 - w, 890)], fill=s["tcol"] + (255,))
        d.text((x1 - w / 2, 854), s["tag"], font=f, fill=INK, anchor="mm")
    q = ease((t - why_at) / 0.4)
    if q > 0:
        d.text((68, 984), "WHY:", font=fx(50), fill=YEL + (int(255 * q),), anchor="lm")
        d.text((206 + int(40 * (1 - q)), 984), s["why"], font=fit(s["why"], fb, 53, 1650), fill=WHITE + (int(255 * q),), anchor="lm")

# ---------- command list ----------
LX0, LY0, LX1, LY1 = 56, 292, 1222, 700
def commands(im, i, t, D, tg):
    s = STEPS[i]; ov = Image.new("RGBA", (LX1 - LX0, LY1 - LY0), PANEL + (232,)); im.paste(ov, (LX0, LY0), ov)
    d = ImageDraw.Draw(im, "RGBA"); d.rectangle((LX0, LY0, LX1, LY1), outline=PLUM + (255,), width=4); d.rectangle((LX0, LY0, LX0 + 10, LY1), fill=MAG)
    rows = s["rows"]; n = len(rows) + (1 if s["note"] else 0); pitch = (LY1 - LY0 - 24) / n; base = 57 if n < 5 else 47
    for j, (cr, key, cue) in enumerate(rows):
        t0 = cue_time(i, cue) if cue else -9; y = LY0 + 12 + pitch * (j + 0.5)
        if t < t0: continue
        x0 = LX0 + 104; size = base
        def width(z): return sum(tl(c, fb(z)) for c in cr) + (len(cr) - 1) * z * 0.95 + (56 if key is not None else 0)
        while x0 + width(size) > LX1 - 34: size -= 1
        f = fb(size); p = ease((t - t0) / 0.2)
        d.ellipse((LX0 + 34, y - 25, LX0 + 84, y + 25), fill=(MAG if key is None else YEL) + (int(255 * p),))
        d.text((LX0 + 59, y), str(j + 1), font=fx(36), fill=WHITE if key is None else INK, anchor="mm")
        cnt = (t - t0) * 34 + 1; seen = 0; x = x0
        for k, c in enumerate(cr):
            w = tl(c, f)
            if cnt <= seen: break
            if k == key:
                zt = (cnt - seen) / 34; e = 12 * (1 - ease(zt / 0.45)); g = 0.5 + 0.5 * math.sin(tg * 5)
                bx = (x - e, y - size * .7 - e, x + w + 56 + e, y + size * .7 + e)
                if zt > 0.5: glow_box(im, (x, y - size * .7, x + w + 56, y + size * .7), YEL, 0.55 + 0.45 * g, r=12); d = ImageDraw.Draw(im, "RGBA")
                d.rounded_rectangle(bx, 14, fill=YEL)
                zf = fx(int(size * (1 + 0.22 * (1 - ease(zt / 0.45)))))
                zf = zf if tl(c, zf) < w + 50 else f
                d.text((x + 28 + w / 2, y - 1), c, font=zf, fill=INK, anchor="mm"); x += w + 56
            else:
                vis = c[:int(cnt - seen)]; d.text((x, y - 1), vis, font=f, fill=WHITE, anchor="lm")
                if len(vis) < len(c): q = x + tl(vis, f) + 4; d.rectangle((q, y - size * .42, q + size * .3, y + size * .38), fill=YEL)
                x += w
            seen += len(c)
            if k < len(cr) - 1:
                if cnt > seen: d.text((x + size * .475, y - 3), "›", font=f, fill=MAG, anchor="mm")
                x += size * 0.95
    if s["note"]:
        txt, cue = s["note"]; p = ease((t - cue_time(i, cue)) / 0.4); y = LY0 + 12 + pitch * (n - 0.5)
        if p > 0: d.line((LX0 + 34, y - pitch * .5, LX0 + 34 + (LX1 - LX0 - 68) * p, y - pitch * .5), fill=PLUM, width=3); d.text((LX0 + 38, y), txt, font=fit(txt, fm, 46, LX1 - LX0 - 76), fill=DIM + (int(255 * p),), anchor="lm")

# ---------- little machines ----------
RX0, RY0, RX1, RY1 = 1262, 292, 1864, 700; RC = (RX0 + RX1) // 2
def cab(im, tg):
    ov = Image.new("RGBA", (RX1 - RX0, RY1 - RY0), (16, 5, 24, 240)); im.paste(ov, (RX0, RY0), ov)
    d = ImageDraw.Draw(im, "RGBA"); d.rectangle((RX0, RY0, RX1, RY1), outline=YEL + (170,), width=4); return d
def tick_badge(d, x, y, r, p):
    if p <= 0: return
    r = r * back(p); d.ellipse((x - r, y - r, x + r, y + r), fill=MINT); check(d, x, y, r * 0.95, min(1, p), INK, 9)

def m_update(im, t, D, tg):
    d = cab(im, tg); t0 = cue_time(0, "hit Update"); p = ease((t - t0 - 0.4) / 1.9)
    d.text((RC, RY0 + 58), "PATCH", font=an(52), fill=DIM, anchor="mm"); d.text((RC, RY0 + 132), "DEC 14, 2026", font=an(80), fill=WHITE, anchor="mm")
    for k in range(3):      # arrows falling into the tray
        yy = RY0 + 196 + ((tg * 70 + k * 34) % 102); a = int(255 * math.sin(math.pi * (yy - RY0 - 196) / 102))
        d.line([(RC - 46, yy), (RC, yy + 26), (RC + 46, yy)], fill=(MINT if p >= 1 else YEL) + (max(0, a),), width=12, joint="curve")
    d.rounded_rectangle((RX0 + 46, RY1 - 78, RX1 - 46, RY1 - 34), 10, outline=WHITE, width=4)
    if p > 0.02: d.rectangle((RX0 + 54, RY1 - 70, RX0 + 54 + (RX1 - RX0 - 108) * p, RY1 - 42), fill=MINT if p >= 1 else YEL)
    tick_badge(d, RX1 - 74, RY1 - 142, 42, (t - t0 - 2.3) / 0.4)
def m_verify(im, t, D, tg):
    d = cab(im, tg); t0 = cue_time(1, "then Verify"); p = (t - t0) / 3.4; bad = (6, 13); n = 18
    for k in range(n):
        x = RX0 + 48 + (k % 6) * 86; y = RY0 + 38 + (k // 6) * 96; q = p * n - k
        fixed = ease((t - t0 - 3.7 - (0.4 if k == 13 else 0)) / 0.4) if k in bad else 0
        col = mix(PLUM, MAG, q) if k in bad else mix(PLUM, MINT, q)
        if fixed > 0: col = mix(MAG, MINT, fixed)
        dy = -10 * math.sin(math.pi * fixed)
        d.polygon([(x, y + dy), (x + 46, y + dy), (x + 66, y + 20 + dy), (x + 66, y + 76 + dy), (x, y + 76 + dy)], fill=col)
        d.polygon([(x + 46, y + dy), (x + 66, y + 20 + dy), (x + 46, y + 20 + dy)], fill=mix(col, WHITE, 0.5))
        if k in bad and q > 1 and fixed <= 0: d.text((x + 33, y + 46), "!", font=fx(54), fill=WHITE, anchor="mm")
    if 0 < p < 1:
        xx = RX0 + 48 + (p * 18 % 6) * 86; r = int(p * 3); d.rectangle((xx - 4, RY0 + 30 + r * 96, xx + 4, RY0 + 122 + r * 96), fill=YEL)
    st = "CHECKING..." if t < t0 + 3.7 else "FILES REPAIRED"
    d.text((RC, RY1 - 50), st if t > t0 else "GAME FILES", font=an(60), fill=MINT if t > t0 + 3.7 else WHITE, anchor="mm")
def m_sdk(im, t, D, tg):
    d = cab(im, tg); a = ease((t - cue_time(2, "Uninstall")) / 0.7); b = ease((t - cue_time(2, "run the dot") - 0.8) / 0.7)
    x0, x1, y = RX0 + 60, RX1 - 60, RY0 + 236
    d.text((RC, RY0 + 52), "STARTUP RUNTIME", font=an(54), fill=DIM, anchor="mm")
    for xa, xb, tx in ((x0, x0 + 130, "GAME"), (x1 - 130, x1, "START")):
        d.rounded_rectangle((xa, y - 80, xb, y + 80), 12, fill=PLUM, outline=WHITE, width=4); d.text(((xa + xb) / 2, y), tx, font=an(42), fill=WHITE, anchor="mm")
    d.rectangle((x0 + 130, y - 8, x0 + 164, y + 8), fill=MINT if b >= 1 else DIM); d.rectangle((x1 - 164, y - 8, x1 - 130, y + 8), fill=MINT if b >= 1 else DIM)
    def block(yy, col, al, tc):
        if al > 0: d.rounded_rectangle((RC - 74, yy - 66, RC + 74, yy + 66), 12, fill=col + (int(255 * al),), outline=WHITE + (int(255 * al),), width=4); d.text((RC, yy), "SDK", font=an(66), fill=tc + (int(255 * al),), anchor="mm")
    d.rounded_rectangle((RC - 76, y - 68, RC + 76, y + 68), 12, outline=DIM + (150,), width=3)
    if a < 1: block(y + 90 * a, MAG, 1 - a, WHITE)
    if b > 0: block(y - 90 * (1 - b), MINT, b, INK)
    st = "OLD COPY" if a <= 0 else "REMOVED" if b <= 0 else "FRESH INSTALL"
    d.text((RC, RY1 - 48), st, font=an(56), fill=MINT if b > 0 else WHITE, anchor="mm")
def m_vc(im, t, D, tg):
    d = cab(im, tg); t0 = cue_time(3, "click its") + 1.3
    d.text((RC, RY0 + 52), "VISUAL C++ RUNTIME", font=an(50), fill=DIM, anchor="mm")
    for k, s in enumerate(("x64", "x86")):
        cx = RC - 136 + 272 * k; cy = RY0 + 204; p = ease((t - t0 - k * 0.7) / 1.5); r = 92
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=PLUM, width=20)
        if p > 0: d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=MINT if p >= 1 else YEL, width=20)
        for q in range(8):
            g = q * math.pi / 4 + tg * (0.7 if k else -0.7) * (1 + 0); d.line((cx + 58 * math.cos(g), cy + 58 * math.sin(g), cx + 68 * math.cos(g), cy + 68 * math.sin(g)), fill=DIM, width=9)
        d.text((cx, cy - 1), s, font=fx(52), fill=WHITE, anchor="mm"); tick_badge(d, cx + 74, cy - 70, 32, (t - t0 - 1.5 - k * 0.7) / 0.35)
    dn = t > t0 + 2.2; d.text((RC, RY1 - 48), "REPAIRED" if dn else "REPAIR", font=an(56), fill=MINT if dn else WHITE, anchor="mm")
MACH = [m_update, m_verify, m_sdk, m_vc]

def slash(im, t):
    if t > 0.5: return
    p = t / 0.5; d = ImageDraw.Draw(im); x = -900 + (W + 1500) * ease(p)
    for off, w, c in ((0, 330, MAG), (350, 120, YEL)): d.polygon([(x + off + 260, 0), (x + off + 260 + w, 0), (x + off + w - 160, H), (x + off - 160, H)], fill=c)

def step_drawer(i):
    s = STEPS[i]
    def draw(t, D, tg):
        im = backdrop(tg); fr = min(1, t / D)
        commands(im, i, t, D, tg); MACH[i](im, t, D, tg); banner(im, s, t, i == 0, cue_time(i, WHY[i]))
        if i: slash(im, t)
        meters(im, i, fr, tg); dial(im, i, fr, t); sign(im, tg); return im
    return draw
WHY = ["The December", "Steam replaces", "The game uses", "A broken"]

def outro(t, D, tg):
    im = backdrop(tg); hot = int(t / 0.45) % 4
    for k, l in enumerate(OUT_ROWS):
        x = 56 + (k % 2) * 914; y = 304 + (k // 2) * 200; p = ease((t + 0.15 - k * 0.1) / 0.3); on = k == hot
        if p <= 0: continue
        x -= int(80 * (1 - p)); d = ImageDraw.Draw(im, "RGBA")
        if on: glow_box(im, (x, y, x + 894, y + 172), YEL, 0.9); d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((x, y, x + 894, y + 172), 16, fill=PANEL + (int(245 * p),), outline=(YEL if on else PLUM) + (255,), width=6)
        d.text((x + 82, y + 84), str(k + 1), font=an(118), fill=YEL if on else MAG, anchor="mm"); d.text((x + 160, y + 85), l, font=fit(l, fx, 70, 700), fill=WHITE, anchor="lm")
    im.paste(BAN, (0, 0), BAN); ti = title_im("WHICH FIX WORKED FOR YOU?", 132, 1700); im.paste(WHITE, (68, 862 - ti.size[1] // 2), ti.getchannel("A"))
    ImageDraw.Draw(im).text((72, 984), "Comment below: fix number, and Steam or Epic", font=fb(54), fill=YEL, anchor="lm")
    slash(im, t); meters(im, 4, 1, tg); dial(im, 4, 0, t, True); sign(im, tg); return im

# ---------- voice with exact sentence times ----------
TIMES = {}
def trim(a):
    on = np.where(np.abs(a) > 0.012)[0]; return a[max(0, on[0] - int(.02 * SR)):on[-1] + int(.07 * SR)]
def voice(i, sents, lead, tail):
    parts = [np.zeros(int(lead * SR))]; T = []; n = len(parts[0])
    for k, s in enumerate(sents):
        a = trim(say(s, VOICE, SPEED, "EN")); T.append((s, n / SR, len(a) / SR)); g = np.zeros(int((GAP if k < len(sents) - 1 else tail) * SR)); parts += [a, g]; n += len(a) + len(g)
    TIMES[i] = T; return np.concatenate(parts)
def cue_time(i, cue):
    for s, t0, d in TIMES[i]:
        if cue in s: return t0 + d * s.index(cue) / len(s)
    raise KeyError(cue)

# ---------- music ----------
def bed_match(tt):
    st = 60 / 132 / 4; bar = st * 16; ph = tt % st; k = (tt // st).astype(int); b = (tt // bar).astype(int) % 4
    root = np.array((82.41, 82.41, 65.41, 73.42))[b]                    # E E C D
    pat = np.array((1, 1, 2, 1, 1, 2, 1, 1.5, 1, 1, 2, 1, 1.5, 1, 2, 1.782))[k % 16]
    acc = np.array((1, .6, .85, .6, .9, .8, .6, .8, 1, .6, .85, .6, .9, .6, .8, .8))[k % 16]
    f = root * pat; e = np.minimum(1, ph / 0.003) * np.exp(-ph * 9) * np.minimum(1, (st - ph) / 0.008)
    bass = sum(np.sin(2 * np.pi * f * h * ph) / h * np.exp(-ph * 5 * (h - 1)) for h in (1, 2, 3, 4, 5, 7)) * e * acc
    bt = tt % (st * 4); kick = np.sin(2 * np.pi * (48 * bt + 3.2 * (1 - np.exp(-bt * 32)))) * np.exp(-bt * 13)
    nz = np.random.default_rng(3).normal(0, 1, len(tt)); hp = np.diff(nz, prepend=0)
    hat = hp * np.exp(-((tt + st * 2) % (st * 4)) * 55); sn = nz * np.exp(-((tt + st * 4) % (st * 8)) * 24)
    chords = np.array(((329.63, 392.0, 493.88), (329.63, 392.0, 587.33), (329.63, 392.0, 523.25), (293.66, 369.99, 440.0)))[b]
    hit = np.isin(k % 16, (3, 6, 11)); L = st * 2; sp = np.where(hit, ph, np.where(np.isin((k - 1) % 16, (3, 6, 11)), ph + st, 9.0))
    se = np.minimum(1, sp / 0.006) * np.exp(-sp * 11) * (sp < L) * np.clip((L - sp) / 0.02, 0, 1)
    stab = sum(np.sin(2 * np.pi * chords[:, j] * h * np.minimum(sp, L)) / h for j in range(3) for h in (1, 2, 3, 4)) * se
    return bass * 0.62 + kick * 0.7 + hat * 0.05 + sn * 0.09 + stab * 0.2

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    segs = [voice(i, s["say"], 0.04 if i == 0 else 0.26, 0.3) for i, s in enumerate(STEPS)] + [voice(4, OUTRO, 0.24, 1.1)]
    D = [len(a) / SR for a in segs]; print("segments", [round(x, 1) for x in D], round(sum(D), 1)); print("fix 1 starts at", round(TIMES[0][1][1], 2))
    if mode == "voice": sf.write(f"{O}/voice.wav", np.concatenate(segs), SR); sys.exit()
    dr = [step_drawer(i) for i in range(4)] + [outro]
    if mode == "frames":
        for nm_, i, q in (("a", 0, 0), ("b", 0, .96), ("c", 1, .55), ("d", 1, .97), ("e", 2, .5), ("f", 2, .98), ("g", 3, .97), ("h", 4, .6), ("i", 3, .02)):
            dr[i](D[i] * q, D[i], sum(D[:i]) + D[i] * q).convert("RGB").save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, dr, bed_match, -25)
    print(out, round(tot, 2), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
