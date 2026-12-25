"""Aether sky before dawn (AION 2 on PC will not launch: 1138:100134, PURPLE file error, 0xFA000103, 0xE0000013). English.
Usage: aether_make.py [frames]
Look: a high-altitude fantasy sky in the last hour of night. Deep indigo overhead melts into teal at the horizon, faint
aurora curtains sway, a sea of cloud drifts along the foot, glowing feathers fall and small crystal shards float in
three depths. Pearl text, amber gold ONLY on the item to act on, rose red ONLY on the error, teal for finished.
Crimson Text SemiBold for titles, codes and numerals, Source Sans 3 for rows. No logos, characters or game UI.
Layout: SPLIT SCREEN with a thin beam of light between the halves. LEFT the symptom: an invented, neutral error window
holding the exact text or code of the current fix. RIGHT the fix: number, title, and the menu path. TOP CENTRE a pearl
capsule with the problem and all four codes for the whole video, the current code lit. Under the window four crystal
markers light up as fixes finish.
Motion: swaying aurora, falling feathers, crystal parallax, TYPEWRITER path text timed to the narration with a caret,
key item that zooms and glows, error window that settles in with a short shake, slow push-in on the sky.
Music: airy pad with slow swells, harp-like plucked arpeggio with long ring, one low sub note per chord. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "aion2_not_launching_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
CR = GF + "/crimsontext/CrimsonText-SemiBold.ttf"; SS = GF + "/sourcesans3/SourceSans3[wght].ttf"
def ser(s): return font(CR, s)
def sr(s): return font(SS, s, 500)
def sb(s): return font(SS, s, 700)

PEARL = (242, 240, 232); INK = (28, 30, 66); AMBER = (255, 194, 84); ROSE = (240, 92, 116); TEAL = (104, 222, 208)
MIST = (182, 196, 220); NIGHT = (14, 15, 44)
W, H = 1920, 1080
VOICE, SPEED = "af_heart", 1.14
CODES = ["1138:100134", "file error", "0xFA000103", "0xE0000013"]

# rows: (cue in narration, [(text, is_key), ...], font size)
STEPS = [
    dict(title="Restart Steam as administrator",
         win=dict(bar="Error message", big=None,
                  body="Failed to reset Steam account linking. Please check Steam's status and restart the game.(1138:100134)", hot="(1138:100134)", btn="OK"),
         rows=[("Quit Steam", [("Steam \u203a Exit", 0), ("  (gone from the system tray)", 0)], 46),
               ("Right-click", [("Right-click the Steam shortcut \u203a", 0)], 46),
               ("Right-click", [("Run as administrator", 1)], 66),
               ("sign in", [("Go online, signed in to the account you play on", 0)], 42),
               ("start the game", [("Steam Library \u203a AION 2", 0)], 46)],
         why="Why: account linking gets a clean start.",
         say="Aion two won't launch? Quit Steam fully if you see one one three eight, one zero zero one three four. "
             "Right-click the Steam shortcut, run it as administrator, sign in to the account you play on, "
             "and start the game from your Library. Account linking gets a clean start."),
    dict(title="Put the voice language back",
         win=dict(bar="PURPLE launcher message", big=None,
                  body="The game failed to run properly due to an issue with its files. Please update the game and try launching again.", hot="issue with its files.", btn="OK"),
         rows=[("Set it back", [("Set the voice language back to", 0)], 46),
               ("Set it back", [("The one you had before", 1)], 66),
               ("update", [("Update the game, then launch it again", 0)], 46),
               ("reinstall", [("Reinstall only if it still fails", 0)], 46)],
         why="Why: changing the voice language triggers it. NC plans a permanent fix for December 30.",
         say="PURPLE blames an issue with the game's files? Changing the voice language can trigger that. "
             "Set it back to the one you had before, update the game, and reinstall only if it still fails."),
    dict(title="Verify files, repair the runtime",
         win=dict(bar="NCGuard code", big="0xFA000103", label="WHAT IT MEANS",
                  body="A runtime module the game needs is missing.", hot="missing.", btn="Save",
                  foot="The saved log names the missing DLL at the bottom."),
         rows=[("In Steam", [("Steam \u203a Library \u203a right-click AION 2 \u203a Properties", 0)], 42),
               ("Installed Files", [("Installed Files \u203a ", 0), ("Verify integrity of game files", 1)], 42),
               ("Windows Installed", [("Start \u203a Settings \u203a Apps \u203a Installed apps", 0)], 42),
               ("Visual C", [("Microsoft Visual C++ 2015-2022 Redistributable", 0)], 42),
               ("choose Modify", [("\u2026 \u203a Modify \u203a ", 0), ("Repair", 1)], 54)],
         why="Then install pending Windows updates.",
         say="Zero x F A, triple zero, one zero three means a runtime module is missing. "
             "In Steam, open Properties, Installed Files, and verify the game. "
             "Next, in Windows Installed apps, find the Visual C plus plus Redistributable, choose Modify, then Repair."),
    dict(title="Give the anti-cheat a clean launch",
         win=dict(bar="NCGuard code", big="0xE0000013", label="WHAT IT MEANS",
                  body="The anti-cheat refuses the launch.", hot="refuses", btn="Close",
                  foot="Same steps for 0xE0000011."),
         rows=[("Close overlays", [("Close overlays and hooking tools first:", 0)], 46),
               ("Close overlays", [("MSI Afterburner, RivaTuner, macro, RGB, remote control", 0)], 38),
               ("launch only", [("Launch the game only from", 0)], 46),
               ("Steam or PURPLE", [("Steam or PURPLE", 1)], 66),
               ("Steam or PURPLE", [("Never the exe. Keep the NCGuard folder.", 0)], 44)],
         why="Community steps, not an official NC fix.",
         say="And zero x E, five zeros, one three? The anti-cheat refused the launch. "
             "Close overlays, macro tools and R G B software, then launch only through Steam or PURPLE, never the exe."),
]
OUTRO = dict(say="Which fix worked for you? Comment the number.")

# ---------- sky ----------
LW, LH = 480, 270
_yy = np.linspace(0, 1, LH, dtype=np.float32)[:, None]; _xx = np.linspace(0, 1, LW, dtype=np.float32)[None, :]
def _grad():
    st = [(0, (13, 12, 44)), (0.35, (24, 28, 82)), (0.68, (22, 66, 112)), (0.88, (32, 122, 138)), (1, (58, 156, 158))]
    return np.stack([np.interp(_yy, [k for k, _ in st], [c[j] for _, c in st]) * np.ones((1, LW)) for j in range(3)], -1).astype(np.float32)
SKY = _grad()
VEIL = (1 - 0.42 * np.clip((_xx - 0.30) / 0.30, 0, 1) * np.clip((_yy - 0.16) / 0.1, 0, 1))[..., None].astype(np.float32)
_r = np.random.default_rng(21)
NOISE = _r.uniform(-1.1, 1.1, (H, W, 1)).astype(np.float32)
STARS = [(_r.uniform(0, W), _r.uniform(0, 620) ** 1.0, _r.uniform(1.0, 2.6), _r.uniform(0, 6.28)) for _ in range(110)]

def sky(tg, f):
    a = SKY.copy()
    for yc, am, k, sp, ph, col, g in ((0.25, 0.055, 5.0, 0.30, 0.0, (60, 220, 190), 0.72), (0.36, 0.07, 3.6, -0.22, 1.9, (120, 120, 240), 0.55),
                                      (0.17, 0.045, 7.0, 0.4, 4.0, (90, 230, 210), 0.45)):
        c = yc + am * np.sin(_xx * k + tg * sp + ph) + 0.022 * np.sin(_xx * k * 2.7 - tg * sp * 1.7)
        dy = _yy - c
        band = np.where(dy < 0, np.exp(dy * 7.5), np.exp(-dy * 34))
        rays = 0.72 + 0.28 * np.sin(_xx * 46 + 5 * np.sin(_xx * 6 + tg * 0.35) + ph)
        fade = 0.55 + 0.45 * np.sin(_xx * 3.1 - tg * 0.17 + ph)
        a += (band * rays * fade * g)[..., None] * np.array(col, np.float32)
    for base, amp, k, sp, col, al in ((0.86, 0.02, 9, 0.05, (52, 112, 142), 0.5), (0.92, 0.022, 7, -0.08, (76, 150, 164), 0.5), (0.97, 0.018, 11, 0.12, (128, 188, 192), 0.45)):
        e = base + amp * np.sin(_xx * k + tg * sp * 4) + amp * 0.6 * np.sin(_xx * k * 2.3 - tg * sp * 3 + 1)
        m = np.clip((_yy - e) / 0.035, 0, 1) * al
        a = a * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    a *= VEIL
    z = 1 + 0.09 * f; bw, bh = LW / z, LH / z; x0, y0 = (LW - bw) * 0.5, (LH - bh) * 0.42
    ch = [np.asarray(Image.fromarray(a[..., j]).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))) for j in range(3)]
    return Image.fromarray((np.stack(ch, -1) + NOISE).clip(0, 255).astype(np.uint8)), z

def feather(sz):
    s = 3; w, h = int(sz * 0.62) * s, int(sz * 1.5) * s
    im = Image.new("RGBA", (w, h), (225, 240, 255, 0)); d = ImageDraw.Draw(im)
    L, R = [], []
    for k in range(31):
        u = k / 30; y = h * (0.12 + 0.66 * u); r = w * 0.24 * (math.sin(math.pi * u ** 0.75) ** 0.8)
        bend = w * 0.09 * math.sin(u * 3.0)
        L.append((w / 2 + bend - r, y - r * 0.5)); R.append((w / 2 + bend + r * 0.8, y - r * 0.4))
    d.polygon(L + R[::-1], fill=(226, 242, 255, 150))
    for k in range(3, 29, 2):   # barbs
        c = ((L[k][0] + R[k][0]) / 2, L[k][1] + h * 0.05)
        d.line((c, L[k]), fill=(120, 170, 215, 120), width=s); d.line((c, R[k]), fill=(120, 170, 215, 120), width=s)
    d.line([((L[k][0] + R[k][0]) / 2, L[k][1] + (R[k][1] - L[k][1]) / 2) for k in range(31)] + [(w * 0.56, h * 0.9)], fill=(255, 255, 255, 230), width=s + 1)
    gl = im.filter(ImageFilter.GaussianBlur(sz * 0.12 * s))
    return Image.alpha_composite(gl, im).resize((w // s, h // s), Image.LANCZOS)
FEATH = []
for k in range(11):
    sz = _r.uniform(46, 104)
    FEATH.append((feather(sz), (k + _r.uniform(0.1, 0.9)) * W / 11, _r.uniform(0, 1), 0.012 + sz / 104 * 0.022, _r.uniform(0, 6.28), 0.35 + 0.35 * sz / 104))

def shard(sz, col, al=1.0, lit=True, fc=(1.15, 0.85, 0.72, 0.52)):
    """faceted crystal, height about 2*sz"""
    s = 3; w, h = int(sz * 2.0) * s, int(sz * 3.0) * s; cx, cy = w / 2, h / 2; a = sz * 0.5 * s; b = sz * 1.0 * s
    im = Image.new("RGBA", (w, h), col + (0,)); d = ImageDraw.Draw(im); A = int(255 * al)
    m = lambda f: tuple(int(max(0, min(255, c * f))) for c in col) + (A,)
    top, bot, l, r, mid, m2 = (cx, cy - b), (cx, cy + b), (cx - a, cy - b * 0.25), (cx + a, cy - b * 0.25), (cx - a * 0.2, cy - b * 0.1), (cx - a * 0.2, cy - b * 0.1)
    d.polygon((top, l, mid), fill=m(fc[0])); d.polygon((top, mid, r), fill=m(fc[1])); d.polygon((l, mid, bot), fill=m(fc[2])); d.polygon((mid, r, bot), fill=m(fc[3]))
    d.line((top, l, bot, r, top), fill=(235, 250, 255, int(A * 0.8)), width=s); d.line((top, mid, bot), fill=(235, 250, 255, int(A * 0.5)), width=s)
    if lit: im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(sz * 0.16 * s)), im)
    return im.resize((w // s, h // s), Image.LANCZOS)
SHARDS = []
for x, y, sz, dep in ((60, 860, 34, 1.0), (850, 300, 17, 0.5), (1870, 250, 30, 0.9), (1882, 900, 30, 0.8), (330, 160, 20, 0.6), (880, 1030, 24, 0.7), (1590, 150, 18, 0.5), (846, 760, 15, 0.4), (36, 330, 22, 0.7), (1880, 560, 18, 0.5)):
    SHARDS.append((shard(sz, (108, 190, 224), 0.45 + 0.3 * dep), x, y, dep, _r.uniform(0, 6.28), _r.uniform(-14, 14)))

def fade(im, k):
    if k >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, k)))); return im

def backdrop(tg, centre=True):
    f = min(1.0, tg / max(1.0, STATE.get("total", 60)))
    im, z = sky(tg, f); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, ph in STARS:
        x = W / 2 + (x - W / 2) * z; y = H * 0.42 + (y - H * 0.42) * z
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 242, 255, int((90 + 70 * math.sin(tg * 1.6 + ph)) * (1 - y / 700)) if y < 690 else 0))
    for s, x, y, dep, ph, tilt in SHARDS:
        if not centre and 800 < x < 900: continue
        zz = 1 + 0.16 * f * dep
        x = W / 2 + (x - W / 2) * zz + 10 * dep * math.sin(tg * 0.3 + ph); y = H / 2 + (y - H / 2) * zz + 16 * dep * math.sin(tg * 0.7 + ph)
        r = s.rotate(tilt + 7 * math.sin(tg * 0.45 + ph), resample=Image.BICUBIC, expand=True)
        im.paste(r, (int(x - r.width / 2), int(y - r.height / 2)), r)
    for s, x, u0, sp, ph, al in FEATH:
        u = (u0 + tg * sp) % 1.0; y = -120 + u * (H + 240); sw = math.sin(tg * 0.8 + ph)
        fx = x + 60 * math.sin(tg * 0.8 + ph - 0.9)
        if 900 < fx < 1880: al *= 1 - 0.72 * ease((y - 330) / 90)   # stay quiet behind the path text
        r = fade(s, al).rotate(38 * sw + 20, resample=Image.BICUBIC, expand=True)
        im.paste(r, (int(x + 60 * math.sin(tg * 0.8 + ph - 0.9) - r.width / 2), int(y - r.height / 2)), r)
    return im

# ---------- fixed furniture ----------
def capsule(im, cur, tg, done=False):
    d = ImageDraw.Draw(im, "RGBA"); x0, y0, x1, y1 = 420, 30, 1500, 166
    for k in range(5): d.rounded_rectangle((x0 - k * 4, y0 - k * 4 + 5, x1 + k * 4, y1 + k * 4 + 5), 72 + k * 4, fill=(6, 8, 30, 26))
    d.rounded_rectangle((x0, y0, x1, y1), 68, fill=PEARL + (255,)); d.rounded_rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), 62, outline=(176, 190, 214, 255), width=2)
    d.text((W / 2, y0 + 45), "AION 2 WON'T LAUNCH", font=ser(56), fill=INK, anchor="mm")
    f = sb(31); gap = 76; ws = [tl(c, f) for c in CODES]; x = W / 2 - (sum(ws) + gap * 3) / 2; y = y0 + 98
    for k, c in enumerate(CODES):
        on = k == cur and not done
        if on: d.rounded_rectangle((x - 16, y - 21, x + ws[k] + 16, y + 22), 21, fill=(196, 44, 76, 255))
        d.text((x, y), c, font=f, fill=(255, 255, 255) if on else (74, 80, 118), anchor="lm")
        if k < 3: d.ellipse((x + ws[k] + gap / 2 - 3, y - 3, x + ws[k] + gap / 2 + 3, y + 3), fill=(120, 128, 160, 255))
        x += ws[k] + gap

MK = {k: shard(38, c, a, l, (1.12, 1.0, 0.9, 0.8) if l else (1.15, 0.85, 0.72, 0.6)) for k, (c, a, l) in dict(off=((74, 92, 140), 0.55, False), cur=((186, 210, 236), 0.95, True), done=(TEAL, 1.0, True)).items()}
def markers(im, i, t, D, tg, final=False):
    d = ImageDraw.Draw(im, "RGBA"); y = 966; xs = [190 + k * 174 for k in range(4)]
    for k in range(3): d.line((xs[k] + 34, y, xs[k + 1] - 34, y), fill=(TEAL if (k < i or final) else MIST) + (150 if (k < i or final) else 60,), width=3)
    for k in range(4):
        p = 1.0 if (k < i or final) else (ease((t - D + 0.6) / 0.4) if k == i else 0)
        m = MK["done"] if p > 0.5 else MK["cur" if k == i else "off"]
        sc = 1 + 0.35 * math.sin(math.pi * p) if 0 < p < 1 else (1 + 0.04 * math.sin(tg * 2.4) if k == i else 1)
        if abs(sc - 1) > 0.005: m = m.resize((int(m.width * sc), int(m.height * sc)), Image.BICUBIC)
        im.paste(m, (int(xs[k] - m.width / 2), int(y - m.height / 2)), m)
        d.text((xs[k], y + 4), str(k + 1), font=ser(34), fill=INK if (p > 0.5 or k == i) else MIST, anchor="mm")

BX0, BY0, BX1, BY1 = 90, 236, 812, 860
def hotwords(d, x, y, ln, f, hot, base):
    """draw a line, tinting every word that belongs to the hot phrase"""
    for w in ln.split(" "):
        cut = w.find("(") if "(" in w and w[w.find("("):] == hot else (0 if w in hot.split(" ") else len(w))
        d.text((x, y), w[:cut], font=f, fill=base, anchor="ls"); d.text((x + tl(w[:cut], f), y), w[cut:], font=f, fill=ROSE, anchor="ls")
        x += tl(w + " ", f)

def errwin(im, w, t, tg, first):
    p = 1.0 if first else ease(t / 0.4)
    q = t if first else t - 0.3
    ox = int(-60 * (1 - p)) + (int(9 * math.sin(q * 46) * math.exp(-q * 7)) if 0 < q < 0.8 else 0)
    oy = int(6 * math.sin(tg * 0.9))
    L = Image.new("RGBA", (BX1 - BX0 + 60, BY1 - BY0 + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    X0, Y0, X1, Y1 = 30, 30, BX1 - BX0 + 30, BY1 - BY0 + 30
    for k in range(6): d.rounded_rectangle((X0 - k * 4, Y0 - k * 4 + 8, X1 + k * 4, Y1 + k * 4), 24 + k * 4, outline=(6, 8, 30, 60 - k * 9), width=5)
    d.rounded_rectangle((X0, Y0, X1, Y1), 24, fill=(24, 27, 66, 246), outline=(150, 166, 206, 255), width=3)
    d.rounded_rectangle((X0 + 3, Y0 + 3, X1 - 3, Y0 + 74), 21, fill=(48, 54, 106, 255)); d.rectangle((X0 + 3, Y0 + 50, X1 - 3, Y0 + 74), fill=(48, 54, 106, 255))
    g = 0.6 + 0.4 * math.sin(tg * 4)
    d.ellipse((X0 + 28, Y0 + 26, X0 + 52, Y0 + 50), fill=tuple(int(c * g) for c in ROSE) + (255,))
    d.text((X0 + 72, Y0 + 38), w["bar"], font=sb(32), fill=PEARL, anchor="lm")
    d.line((X1 - 52, Y0 + 28, X1 - 32, Y0 + 48), fill=MIST, width=4); d.line((X1 - 52, Y0 + 48, X1 - 32, Y0 + 28), fill=MIST, width=4)
    if w["big"]:
        f = fit(w["big"], ser, 132, X1 - X0 - 90)
        d.text(((X0 + X1) / 2, Y0 + 176), w["big"], font=f, fill=ROSE, anchor="mm")
        d.line((X0 + 44, Y0 + 264, X1 - 44, Y0 + 264), fill=(110, 124, 172, 255), width=2)
        d.text((X0 + 44, Y0 + 306), w["label"], font=sb(28), fill=MIST, anchor="lm")
        f, ls = wrap(w["body"], sb, 48, X1 - X0 - 88, lines=2); y = Y0 + 374; lh = 58
    else:
        f, ls = wrap(w["body"], sb, 58, X1 - X0 - 84, lines=6); y = Y0 + 146; lh = 70
    for ln in ls: hotwords(d, X0 + 44, y, ln, f, w["hot"], PEARL); y += lh
    if w.get("foot"): d.text((X0 + 44, Y0 + 500), w["foot"], font=fit(w["foot"], sr, 32, X1 - X0 - 88), fill=MIST, anchor="lm")
    bw = tl(w["btn"], sb(32)) + 84
    d.rounded_rectangle((X1 - 40 - bw, Y1 - 84, X1 - 40, Y1 - 26), 14, fill=(62, 70, 128, 255), outline=(150, 166, 206, 255), width=2)
    d.text((X1 - 40 - bw / 2, Y1 - 56), w["btn"], font=sb(32), fill=PEARL, anchor="mm")
    L = fade(L, p); im.paste(L, (BX0 - 30 + ox, BY0 - 30 + oy), L)

def beam(im, tg):
    L = Image.new("RGBA", (40, 760), (200, 236, 255, 0)); y = np.linspace(-1, 1, 760)[:, None]; x = np.linspace(-1, 1, 40)[None, :]
    run = 0.55 + 0.45 * np.exp(-((y - (((tg * 0.22) % 1.6) * 1.6 - 1.3)) * 4) ** 2)
    a = (np.exp(-(x * 5) ** 2) * 60 + np.exp(-(x * 22) ** 2) * 190) * (1 - np.abs(y) ** 3) * run
    L.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); im.paste(L, (870, 226), L)

RX, RW = 960, 890
_glow = {}
def keytext(im, x, y, txt, f, tg, since, n):
    """amber key phrase: glow, gentle zoom, underline. n = typed characters"""
    w = int(tl(txt, f)); hh = int(f.size * 1.5); pad = 46
    k = (txt, f.size)
    if k not in _glow:
        g = Image.new("L", (w + pad * 2, hh + pad), 0); ImageDraw.Draw(g).rounded_rectangle((pad - 8, pad * 0.5 + 6, w + pad + 8, hh + pad * 0.5 - 6), 20, fill=120)
        _glow[k] = g.filter(ImageFilter.GaussianBlur(20))
    pu = 0.5 + 0.5 * math.sin(tg * 3.4); on = ease(since / 0.4)
    S = Image.new("RGBA", _glow[k].size, AMBER + (0,)); d = ImageDraw.Draw(S)
    S.putalpha(_glow[k].point(lambda v: int(v * on * (0.35 + 0.65 * pu)))); d = ImageDraw.Draw(S)
    T = Image.new("RGBA", S.size, AMBER + (0,)); d = ImageDraw.Draw(T)
    d.text((pad, S.height / 2), txt[:n], font=f, fill=AMBER, anchor="lm")
    if on > 0: d.rounded_rectangle((pad, S.height / 2 + f.size * 0.52, pad + w * on, S.height / 2 + f.size * 0.52 + 5), 2, fill=AMBER)
    S = Image.alpha_composite(S, T)
    z = 1 + on * (0.012 + 0.028 * pu); cx, cy = pad, S.height / 2
    S = S.transform(S.size, Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), Image.BICUBIC)
    im.paste(S, (int(x - pad), int(y - S.height / 2)), S)

CPS = 38
def rowtimes(s, D, lead, tail, first):
    out = []; prev = -9; n = len(s["say"])
    for cue, segs, _ in s["rows"]:
        ix = s["say"].index(cue)
        st = max(lead + ix / n * (D - lead - tail) - 0.45, prev)
        st = -0.55 if first and not out else min(st, prev + 1.7 if out else 1.1)   # never leave the panel empty
        out.append(st); prev = st + sum(len(a) for a, _ in segs) / CPS + 0.1
    return out, prev

def fixside(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im, "RGBA"); p = 1.0 if first else ease((t - 0.1) / 0.45); A = int(255 * p); dy = int(24 * (1 - p))
    d.text((RX - 4, 282 + dy), "FIX", font=sb(38), fill=TEAL + (A,), anchor="ls"); d.text((RX + 76, 286 + dy), str(i + 1), font=ser(104), fill=PEARL + (A,), anchor="ls")
    d.text((RX + 140, 282 + dy), "OF 4", font=sb(38), fill=MIST + (A,), anchor="ls")
    d.text((RX - 4, 386 + dy), s["title"], font=fit(s["title"], ser, 74, RW), fill=PEARL + (A,), anchor="ls")
    d.line((RX, 420, RX + int(RW * p), 420), fill=MIST + (110,), width=2)
    st, end = rowtimes(s, D, 0.05 if first else 0.3, 0.45, first); n = len(s["rows"])
    hs = [sz * 1.0 + 40 for _, _, sz in s["rows"]]; sp = min(24, (440 - sum(hs)) / max(1, n - 1)); y = 452
    allk = [k for k, r in enumerate(s["rows"]) if any(b for _, b in r[1])]
    for k, (cue, segs, sz) in enumerate(s["rows"]):
        cy = y + hs[k] / 2; y += hs[k] + sp
        key = k in allk; full = "".join(a for a, _ in segs)
        nc = int((t - st[k]) * CPS); 
        if nc <= 0: continue
        nc = min(nc, len(full))
        while sz > 26 and sum(tl(a, (sb if b else sr)(sz)) for a, b in segs) > RW - 40: sz -= 1
        cx = RX + 9; a = min(1, (t - st[k]) / 0.2)
        d.polygon(((cx, cy - 15), (cx + 9, cy), (cx, cy + 15), (cx - 9, cy)), fill=(AMBER if key else TEAL) + (int(255 * a),))
        x = RX + 40; left = nc
        for txt, b in segs:
            m = min(left, len(txt)); left -= m
            f = (sb if b else sr)(sz)
            if m > 0:
                if b: keytext(im, x, cy, txt, f, tg, t - st[k] - len(full) / CPS, m); d = ImageDraw.Draw(im, "RGBA")
                else: d.text((x, cy), txt[:m], font=f, fill=PEARL, anchor="lm")
            xe = x + tl(txt[:m], f)
            x += tl(txt, f)
            if left <= 0: break
        nxt = st[k + 1] if k + 1 < n else D
        if t < nxt and (nc < len(full) or (tg * 2) % 1 < 0.55): d.rectangle((xe + 7, cy - sz * 0.42, xe + 11, cy + sz * 0.42), fill=PEARL + (220,))
    p = ease((t - min(end + 0.2, D - 1.8)) / 0.5)
    if p > 0:
        d.line((RX, 928, RX + int(150 * p), 928), fill=TEAL + (int(255 * p),), width=4)
        f, ls = wrap(s["why"], sr, 38, RW, lines=2)
        for k, ln in enumerate(ls): d.text((RX, 966 + k * 46), ln, font=f, fill=(222, 232, 244, int(255 * p)), anchor="lm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); beam(im, tg)
    errwin(im, s["win"], t, tg, i == 0); fixside(im, i, s, t, D, tg, i == 0)
    capsule(im, i, tg); markers(im, i, t, D, tg)
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg, False); capsule(im, 4, tg, True); d = ImageDraw.Draw(im, "RGBA")
    p = ease(t / 0.45)
    d.text((W / 2, 300 + 20 * (1 - p)), "Which fix worked for you?", font=ser(116), fill=PEARL + (int(255 * p),), anchor="mm")
    names = ["Steam as administrator", "Voice language back", "Verify and repair", "Clean anti-cheat launch"]
    for k in range(4):
        q = ease((t - 0.15 - k * 0.14) / 0.45)
        if q <= 0: continue
        x0 = 150 + (k % 2) * 830; y0 = 430 + (k // 2) * 205 + int(40 * (1 - q)); a = int(255 * q)
        d.rounded_rectangle((x0, y0, x0 + 790, y0 + 165), 28, fill=(24, 27, 66, int(225 * q)), outline=(150, 166, 206, a), width=3)
        m = fade(MK["done"], q); mm = 1.18; m = m.resize((int(m.width * mm), int(m.height * mm)), Image.BICUBIC)
        im.paste(m, (int(x0 + 82 - m.width / 2), int(y0 + 82 - m.height / 2 + 5 * math.sin(tg * 1.8 + k))), m)
        d.text((x0 + 82, y0 + 86 + 5 * math.sin(tg * 1.8 + k)), str(k + 1), font=ser(44), fill=INK + (a,), anchor="mm")
        d.text((x0 + 158, y0 + 58), CODES[k][0].upper() + CODES[k][1:] if k == 1 else CODES[k], font=ser(58), fill=PEARL + (a,), anchor="lm")
        d.text((x0 + 158, y0 + 116), names[k], font=sr(38), fill=MIST + (a,), anchor="lm")
    q = ease((t - 0.9) / 0.5)
    d.text((W / 2, 920), "Comment 1, 2, 3 or 4", font=sb(58), fill=AMBER + (int(255 * q),), anchor="mm")
    return im

# ---------- music ----------
def bed_aether(tt):
    n = len(tt); out = np.zeros(n); bar = 5.6; T = n / SR
    ch = [(146.83, 220.0, 329.63, 369.99, 440.0), (123.47, 185.0, 293.66, 369.99, 440.0), (98.0, 196.0, 293.66, 369.99, 493.88), (110.0, 220.0, 293.66, 329.63, 493.88)]
    def add(at, w):
        a = int(at * SR)
        if 0 <= a < n: m = min(len(w), n - a); out[a:a + m] += w[:m]
    pt = np.arange(int((bar + 2.4) * SR)) / SR; pe = np.sin(np.pi * np.clip(pt / (bar + 2.4), 0, 1)) ** 1.3
    ht = np.arange(int(2.8 * SR)) / SR
    order = (0, 1, 2, 3, 4, 3, 2, 3); st = bar / 8
    for b in range(-1, int(T / bar) + 1):
        c = ch[b % 4]; w = np.zeros(len(pt))
        for j, f in enumerate(c[2:]):       # high soft pad, slightly detuned pairs
            for dt in (-0.7, 0.8): w += np.sin(2 * np.pi * (f * 2 + dt) * pt + j) * 0.05 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.31 * pt + j))
        w += np.sin(2 * np.pi * (c[0] / 2 if c[0] > 100 else c[0]) * pt) * 0.17   # sub note
        w *= pe
        s0 = int((b * bar - 1.2) * SR)
        if s0 >= 0: add(b * bar - 1.2, w)
        else: m = min(n, len(w) + s0); out[:max(0, m)] += w[-s0:-s0 + max(0, m)]
        if b < 0: continue
        for k, o in enumerate(order):       # harp pluck with a long ring
            f = c[o] * 2; v = 0.24 if k % 4 == 0 else 0.16
            add(b * bar + k * st, v * sum(np.sin(2 * np.pi * f * h * ht) * np.exp(-ht * (1.7 + 1.5 * h)) / h ** 1.5 for h in (1, 2, 3, 4)) * np.minimum(1, ht / 0.004))
    return out

def thumb(path):
    STATE["total"] = 60
    im = backdrop(12.0).resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((60, 48, 392, 126), 39, fill=PEARL); d.text((226, 86), "AION 2  \u00b7  PC", font=sb(44), fill=INK, anchor="mm")
    f = fit("1138:100134", ser, 240, 1130)
    d.rounded_rectangle((48, 176, 1232, 432), 30, fill=(24, 27, 66, 235), outline=ROSE, width=6)
    d.text((640, 300), "1138:100134", font=f, fill=ROSE, anchor="mm")
    d.text((60, 560), "4 FIXES", font=ser(200), fill=AMBER, anchor="lm")
    for k in range(4):
        m = shard(66, TEAL, fc=(1.12, 1.0, 0.9, 0.8)); im.paste(m, (800 + k * 100, 460), m)
        d.text((800 + k * 100 + m.width / 2, 460 + m.height / 2 + 4), str(k + 1), font=ser(56), fill=INK, anchor="mm")
    im.save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 57
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(0, STEPS[0], 14.0, 15, 14.0)), ("c", step_draw(1, STEPS[1], 11.0, 12, 24.0)),
                       ("d", step_draw(2, STEPS[2], 14.0, 15, 40.0)), ("e", step_draw(3, STEPS[3], 11.0, 12, 50.0)), ("f", outro_draw(2.5, 4, 56.0))):
            im.convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.6)); drawers.append(outro_draw)
    print("segments", [round(len(p) / SR, 1) for p in parts], "total", round(sum(map(len, parts)) / SR, 1), flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "tts": sys.exit()
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_aether, -25)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
