"""Scrapyard workshop theme (Rust new engine test on PC: not launching, Bootstrap Tier0, CChromaEditorLibrary64). English.
Usage: sheetmetal_make.py [voice|frames]   (voice = make the narration and print timings, frames = test stills)
Look: dark oxidised corrugated sheet with rivet rows and rust streaks, iron plates hanging on chains, burnt orange paint.
Headlines are a stencil cut by code from Archivo Black (bridges sliced through the counters, then condensed); plate text
is Roboto Condensed, the launch option is DejaVu Sans Mono. Hazard yellow ONLY for the thing to click, rust red ONLY for
the error strings, dull green ONLY for done / safe. No logos, characters or game art.
Layout: TOP full-width step banner: stamped number, stencil title, four hex bolts that get ticked. MIDDLE the menu path as
metal plates on chains, with a second row for the detail (driver plates, launch option, two settings, what you keep).
BOTTOM LEFT a riveted warning plate that keeps the game and both error strings on screen, BOTTOM RIGHT the reason plate.
Motion: plates drop from behind the banner and bounce exactly when the narration names them (each sentence is voiced on
its own, so cues are measured), chains sway, plates fall away at the end of a step, a weld arc crawls along the seam and
throws sparks, dust drifts, the sheet pans slowly, the number is stamped in.
Music: low plucked strings (Karplus-Strong) in E minor over a slow thud, with a far off metal clank now and then.
"""
import sys, os, math, pickle
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
from kp_common import *

NAME = "rust_new_engine_crash_EN"
O = f"{B}/{NAME}"; os.makedirs(f"{O}/tmp", exist_ok=True)
W, H = 1920, 1080
VOICE, SPEED = "af_heart", 1.2
CREAM = (240, 229, 208); SAND = (190, 168, 138); ORANGE = (226, 112, 38); YEL = (250, 200, 30); RED = (255, 92, 62)
GREEN = (138, 176, 92); INK = (22, 15, 11); IRON = (66, 62, 60); BROWN = (74, 46, 32); ENAMEL = (30, 24, 21)

_rc = {}
def rc(s, wght=700, wdth=75):
    k = (s, wght, wdth)
    if k not in _rc:
        f = ImageFont.truetype(GF + "/roboto/Roboto[wdth,wght].ttf", s)
        names = [a["name"] for a in f.get_variation_axes()]
        f.set_variation_by_axes([wght if n in (b"Weight", "Weight") else wdth for n in names]); _rc[k] = f
    return _rc[k]
def mono(s): return font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)

# say: sentences, voiced one by one. cue = (sentence, fraction inside it).
STEPS = [
    dict(title="UPDATE YOUR GPU DRIVER",
         say=["Rust's new engine won't launch? Fix your graphics driver first.",
              "On NVIDIA, do a clean driver install, then right-click Rust in Steam, open Properties, Installed Files, and verify.",
              "On AMD, grab the newest Adrenalin.",
              "The engine only runs on Vulkan, so a broken driver stops it cold."],
         crumbs=[("Steam", ""), ("Rust", "right-click"), ("Properties", ""), ("Installed Files", ""), ("Verify integrity of game files", "")],
         cues=[(1, .36), (1, .42), (1, .62), (1, .73), (1, .90)], why_cue=(3, .0),
         why="The new engine only runs on Vulkan. An old or broken driver stops it cold."),
    dict(title="SWITCH OFF RGB EFFECTS",
         say=["Chroma Editor Library error?",
              "In Properties, stay on General and find Launch Options.",
              "Add this line: minus, r g b effects, dot enabled, false.",
              "That turns off RGB lighting, the Razer part the error names."],
         crumbs=[("Steam", ""), ("Rust", "right-click"), ("Properties", ""), ("General", ""), ("Launch Options", "")],
         cues=[(0, .0), (0, .35), (1, .12), (1, .45), (1, .74)], det_cue=(1, .95), why_cue=(3, .0),
         why="This turns off RGB lighting. The library in the error is the Razer Chroma one."),
    dict(title="AMD: TWO SETTINGS TO NONE",
         say=["Crashing on AMD?",
              "In game, open Settings, Screen, and set Anti-Aliasing and Upscaling to None.",
              "Like the other fixes here, this comes from players of a test build, so it won't save everyone."],
         crumbs=[("In game", ""), ("Settings", ""), ("Screen", "")],
         cues=[(1, .0), (1, .18), (1, .34)], det_cue=(1, .54), det2_cue=(1, .74), strip_cue=(2, .55), why_cue=(2, .0),
         why="Facepunch is looking into an AMD shader bug. This is only a workaround."),
    dict(title="GO BACK TO NORMAL RUST",
         say=["Nothing helped, or your processor is old?",
              "Open Properties, Game Versions and Betas, Default Public Version.",
              "Same servers, same wipe, and your base stays.",
              "The new engine probably needs AVX2, which old chips lack."],
         crumbs=[("Steam", ""), ("Rust", "right-click"), ("Properties", ""), ("Game Versions & Betas", ""), ("Default Public Version", "")],
         cues=[(0, .2), (0, .6), (1, .05), (1, .28), (1, .70)], det_cue=(2, .0), strip_cue=(3, .0), why_cue=(3, .0),
         why="The new engine probably needs AVX2. Intel chips from before 2013 lack it."),
]
OUTRO = ["F7 in game sends a crash report.", "Which fix worked for you? Tell me in the comments."]

def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))
def bounce(p):
    p = max(0.0, min(1.0, p)); n, d = 7.5625, 2.75
    if p < 1 / d: return n * p * p
    if p < 2 / d: p -= 1.5 / d; return n * p * p + .75
    if p < 2.5 / d: p -= 2.25 / d; return n * p * p + .9375
    p -= 2.625 / d; return n * p * p + .984375

# ---------- stencil lettering ----------
_st = {}
CUT = {"A": .5, "B": .47, "D": .46, "O": .5, "P": .46, "Q": .5, "R": .44, "0": .5, "6": .5, "8": .5, "9": .5}
def stencil(txt, size, col, squash=0.80):
    k = (txt, size, col, squash)
    if k in _st: return _st[k]
    f = font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", size * 2); x = 10
    m = Image.new("L", (int(tl(txt, f) + len(txt) * size * .10) + 60, int(size * 2.2)), 0); d = ImageDraw.Draw(m)
    for ch in txt:
        d.text((x, size * 1.75), ch, font=f, fill=255, anchor="ls"); a = tl(ch, f)
        if ch in CUT:
            c = x + a * CUT[ch]; w = size * .085; d.rectangle((c - w, 0, c + w, m.height), fill=0)
        x += a + size * .06
    m = m.crop((0, 0, int(x) + 10, m.height)).resize((int((x + 10) * squash / 2), int(size * 1.1)), Image.LANCZOS)
    # worn paint
    wear = Image.fromarray((np.clip(FINE[:m.height, :m.width] * 60 + 235, 120, 255)).astype("uint8"))
    im = Image.new("RGBA", m.size, col + (0,)); im.putalpha(ImageChops.multiply(m, wear)); _st[k] = im
    return im
def stencil_fit(txt, size, col, maxw):
    while stencil(txt, size, col).width > maxw: size -= 4
    return stencil(txt, size, col)

# ---------- metal ----------
rng = np.random.default_rng(1218)
def fbm(h, w, base, octs=5, sx=1.0):
    out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octs):
        c = max(1, base // 2 ** o); g = rng.random((h // c + 3, int(w / (c * sx)) + 3)) * 255
        out += amp * np.asarray(Image.fromarray(g.astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255; tot += amp; amp *= .55
    return out / tot
TW, TH = 2300, 1240
FINE = rng.normal(0, .5, (900, 2400))
RUST = fbm(TH, TW, 260, 6); STREAK = fbm(TH, TW, 400, 5, sx=.06)

def _sheet():
    x = np.arange(TW)[None, :]; y = np.arange(TH)[:, None]
    ph = 2 * np.pi * x / 58.0
    shade = .74 + .26 * np.sin(ph) + .10 * np.sin(2 * ph + .8)
    r = np.clip((RUST * .6 + STREAK * .55 - .47) * 4.2, 0, 1)[..., None]
    col = np.array((62, 58, 57), float) * (1 - r) + np.array((112, 56, 28), float) * r
    dk = np.clip((STREAK - .56) * 4, 0, 1)[..., None]; col = col * (1 - .45 * dk)
    arr = col * shade[..., None] * .78 + rng.normal(0, 2.0, (TH, TW, 1))
    for sx in (610, 1250, 1880):       # overlapping sheets
        q = np.exp(-np.clip(x - sx, 0, None) / 22.0) * (x >= sx); arr *= (1 - .6 * q)[..., None]
        arr[:, sx - 3:sx] *= 1.5
    q = ((x / TW - .5) ** 2 * 1.5 + (y / TH - .45) ** 2 * 1.3)[..., None]; arr *= np.clip(1.05 - q * 1.5, .4, 1)
    im = Image.fromarray(arr.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im, "RGBA")
    for yy in (300, 640, 960):
        for xx in range(30, TW, 116): rivet(d, xx, yy, 8, (92, 70, 56))
    return im
def rivet(d, x, y, r, col=(120, 108, 98)):
    d.ellipse((x - r + 2, y - r + 4, x + r + 3, y + r + 5), fill=(0, 0, 0, 120))
    d.ellipse((x - r, y - r, x + r, y + r), fill=mix(col, (0, 0, 0), .45) + (255,))
    d.ellipse((x - r + 1, y - r + 1, x + r - 2, y + r - 2), fill=col + (255,))
    d.ellipse((x - r * .5, y - r * .6, x + r * .1, y), fill=mix(col, (255, 255, 255), .4) + (255,))
SHEET = _sheet()

def slab(w, h, base=IRON, rust=.5, seed=0, riv=9, edge=None):
    """one metal plate as RGBA: base paint, rust patches, bevel, rivets"""
    r0 = np.random.default_rng(seed + w * 7 + h); oy = int(r0.integers(0, TH - h)); ox = int(r0.integers(0, TW - w))
    n = RUST[oy:oy + h, ox:ox + w]; s = STREAK[oy:oy + h, ox:ox + w]
    yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    r = np.clip((n * .7 + s * .4 - .53) * 5 + np.exp(-e / 16.0) * 1.1, 0, 1)[..., None] * rust
    arr = np.array(base, float) * (1 - r) + np.array((128, 62, 30), float) * r
    arr *= (1.12 - .24 * yy / h)[..., None]; arr += r0.normal(0, 2.4, (h, w, 1))
    arr[e < 3] *= .55; arr[(e >= 3) & (e < 6) & ((yy < 7) | (xx < 7))] *= 1.45
    im = Image.fromarray(arr.clip(0, 255).astype("uint8")).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 12, fill=255); im.putalpha(m)
    d = ImageDraw.Draw(im, "RGBA")
    if edge: d.rounded_rectangle((7, 7, w - 8, h - 8), 9, outline=edge + (255,), width=4)
    if riv:
        for a, b in ((22, 22), (w - 22, 22), (22, h - 22), (w - 22, h - 22)): rivet(d, a, b, riv)
    return im
def shadow(w, h, a=150, bl=14):
    im = Image.new("L", (w + 60, h + 60), 0); ImageDraw.Draw(im).rounded_rectangle((30, 30, w + 30, h + 30), 14, fill=a)
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.putalpha(im.filter(ImageFilter.GaussianBlur(bl))); return s
_sh = {}
def put(im, pl, x, y):
    k = pl.size
    if k not in _sh: _sh[k] = shadow(*k)
    im.paste(_sh[k], (int(x) - 24, int(y) - 18), _sh[k]); im.paste(pl, (int(x), int(y)), pl)

def chains(im, xs, top, bot):
    d = ImageDraw.Draw(im, "RGBA")
    for x in xs:
        y = bot; k = 0
        while y > top:
            c = (118, 104, 92) if k % 2 else (84, 72, 62)
            if k % 2: d.ellipse((x - 7, y - 24, x + 7, y), outline=c + (255,), width=4)
            else: d.line((x, y - 24, x, y), fill=c + (255,), width=5)
            y -= 19; k += 1

BAN = 186                  # banner height
_hg = {}
class Hang:
    """a plate on two chains that drops from behind the banner and sways"""
    def __init__(s, pl, x, y, glow=False, seed=0):
        s.w, s.h = pl.size; s.x, s.y, s.seed, s.glow = x, y, seed, glow; s.pad = 40; L = y - BAN + 30; s.L = L
        im = Image.new("RGBA", (s.w + 2 * s.pad, L + s.h + s.pad), (0, 0, 0, 0))
        chains(im, (s.pad + 34, s.pad + s.w - 34), 0, L + 8)
        im.alpha_composite(shadow(s.w, s.h), (s.pad - 24, L - 18)); im.alpha_composite(pl, (s.pad, L)); s.im = im
        if glow:
            g = Image.new("L", (s.w + 120, s.h + 120), 0); ImageDraw.Draw(g).rounded_rectangle((52, 52, s.w + 68, s.h + 68), 20, fill=255)
            g = g.filter(ImageFilter.GaussianBlur(20)); s.g = g
    def draw(s, im, t, t0, tg, exit_p=0.0):
        if t < t0: return
        p = bounce((t - t0) / .55); dy = -(1 - p) * (s.y + s.h - BAN + 60) + exit_p ** 2 * 1100
        dec = math.exp(-max(0, t - t0 - .2) * 1.6)
        ang = (.45 + 1.8 * dec) * math.sin(tg * (1.7 + .13 * s.seed) + s.seed * 1.9) + exit_p * (6 if s.seed % 2 else -6)
        if s.glow:
            a = .45 + .45 * math.sin(tg * 5.0); a = max(0, a) * p
            im.paste(YEL, (int(s.x) - 60, int(s.y + dy) - 60), s.g.point(lambda v: int(v * a)))
        r = s.im.rotate(ang * .45, Image.BICUBIC, center=(s.im.width / 2, 0))
        im.paste(r, (int(s.x) - s.pad, int(round(s.y + dy)) - s.L), r)

# ---------- plates ----------
def crumb_plate(txt, cap, w, h, key, seed):
    pl = slab(w, h, YEL if key else IRON, .38 if key else .62, seed, 8); d = ImageDraw.Draw(pl)
    col = INK if key else CREAM
    f, ls = wrap(txt, lambda z: rc(z, 800), 56, w - 56, 3 if w < 330 and len(txt) > 24 else 2)
    lh = f.size * 1.08; y0 = h / 2 + (16 if cap else 0) - (len(ls) - 1) * lh / 2
    for k, l in enumerate(ls): d.text((w / 2, y0 + k * lh), l, font=f, fill=col, anchor="mm")
    if cap: d.text((w / 2, 42), cap, font=rc(34, 600), fill=ORANGE, anchor="mm")
    return pl
def crumb_row(crumbs, y, h, key_idx, gap=50, x0=60, x1=1860, equal=False):
    wt = [1.0 if equal else (1.0 + .042 * max(0, max(len(q) for q in c[0].split()) + (len(c[0]) * .35) - 6)) for c in crumbs]
    tot = (x1 - x0) - gap * (len(crumbs) - 1); out = []; x = x0
    for k, (t, c) in enumerate(crumbs):
        w = int(tot * wt[k] / sum(wt)); out.append(Hang(crumb_plate(t, c, w, h, k == key_idx, k + 3), x, y, k == key_idx, k)); x += w + gap
    return out
def text_plate(w, h, head, body, hc=ORANGE, base=IRON, seed=0, size=50):
    pl = slab(w, h, base, .6, seed, 9); d = ImageDraw.Draw(pl)
    hw = tl(head, rc(68, 900)); d.text((52, h / 2), head, font=rc(68, 900), fill=hc, anchor="lm")
    f, ls = wrap(body, lambda z: rc(z, 700), size, w - hw - 130, 2); lh = f.size * 1.12
    for k, l in enumerate(ls): d.text((52 + hw + 34, h / 2 + (k - (len(ls) - 1) / 2) * lh), l, font=f, fill=CREAM, anchor="lm")
    return pl
def setting_plate(w, h, name, seed):
    pl = slab(w, h, IRON, .6, seed, 9); d = ImageDraw.Draw(pl)
    d.text((52, h / 2), name, font=rc(66, 800), fill=CREAM, anchor="lm")
    bx = w - 290; d.rounded_rectangle((bx, 26, w - 44, h - 26), 10, fill=YEL, outline=INK, width=4)
    d.text(((bx + w - 44) / 2, h / 2), "None", font=rc(68, 900), fill=INK, anchor="mm"); return pl
def strip(w, h, txt, seed=0, col=CREAM, base=ENAMEL):
    pl = slab(w, h, base, .35, seed, 7); d = ImageDraw.Draw(pl)
    d.text((w / 2, h / 2), txt, font=fit(txt, lambda z: rc(z, 650), 50, w - 100), fill=col, anchor="mm"); return pl
def option_plate(w, h):
    pl = slab(w, h, ENAMEL, .3, 5, 10, ORANGE); d = ImageDraw.Draw(pl)
    d.text((w / 2, 50), "Paste this into Launch Options, exactly like this:", font=rc(42, 600), fill=SAND, anchor="mm")
    s = "-rgbeffects.enabled false"; f = fit(s, mono, 104, w - 140); d.text((w / 2, h / 2 + 32), s, font=f, fill=CREAM, anchor="mm"); return pl
def keep_plate(w, h, txt, seed):
    pl = slab(w, h, IRON, .55, seed, 9); d = ImageDraw.Draw(pl)
    d.text((132, h / 2), txt, font=fit(txt, lambda z: rc(z, 800), 58, w - 170), fill=CREAM, anchor="lm"); return pl

WX, WY, WW, WH = 40, 852, 720, 204
def warning():
    pl = slab(WW, WH, ENAMEL, .55, 11, 9); d = ImageDraw.Draw(pl)
    s = stencil_fit("RUST NEW ENGINE", 46, ORANGE, 470); pl.alpha_composite(s, (46, 14))
    d.text((WW - 48, 41), "test build", font=rc(34, 600), fill=SAND, anchor="rm")
    d.text((48, 100), "Bootstrap Tier0", font=mono(44), fill=RED, anchor="lm")
    d.text((48, 158), "CChromaEditorLibrary64", font=mono(44), fill=RED, anchor="lm"); return pl
WARN = warning()
def why_plate(head, txt, hc=ORANGE):
    w, h = 1080, WH; pl = slab(w, h, BROWN, .5, 23, 9); d = ImageDraw.Draw(pl)
    s = stencil_fit(head, 64, hc, 270); pl.alpha_composite(s, (46, int(h / 2 - s.height / 2)))
    x = 46 + s.width + 36; d.line((x - 14, 38, x - 14, h - 38), fill=(20, 12, 8), width=4)
    f, ls = wrap(txt, lambda z: rc(z, 650), 48, w - x - 60, 3); lh = f.size * 1.16
    for k, l in enumerate(ls): d.text((x + 12, h / 2 + (k - (len(ls) - 1) / 2) * lh), l, font=f, fill=CREAM, anchor="lm")
    return pl

def _banner():
    n = RUST[200:200 + BAN, :W]; s = STREAK[100:100 + BAN, :W]; r = np.clip((n * .6 + s * .5 - .56) * 4, 0, 1)[..., None] * .55
    arr = np.array((48, 43, 41), float) * (1 - r) + np.array((104, 52, 27), float) * r
    y = np.arange(BAN)[:, None, None]; arr = arr * (1.15 - .4 * y / BAN); arr[-8:] *= .35; arr[-11:-8] *= 1.6
    im = Image.fromarray(arr.clip(0, 255).astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for x in range(26, W, 98): rivet(d, x, BAN - 24, 6, (110, 92, 78))
    return im
BANNER = _banner()
BSH = Image.new("RGBA", (W, 40)); BSH.putalpha(Image.fromarray(np.repeat(np.linspace(170, 0, 40)[:, None], W, 1).astype("uint8")))

def hexbolt(d, cx, cy, r, col, a=.3):
    pt = [(cx + r * math.cos(a + k * math.pi / 3), cy + r * math.sin(a + k * math.pi / 3)) for k in range(6)]
    d.polygon([(x + 4, y + 6) for x, y in pt], fill=(0, 0, 0, 130)); d.polygon(pt, fill=mix(col, (0, 0, 0), .35) + (255,))
    pt = [(cx + (r - 6) * math.cos(a + k * math.pi / 3), cy + (r - 6) * math.sin(a + k * math.pi / 3)) for k in range(6)]
    d.polygon(pt, fill=col + (255,)); d.ellipse((cx - r * .62, cy - r * .62, cx + r * .62, cy + r * .62), outline=mix(col, (0, 0, 0), .3) + (255,), width=3)

def banner(im, idx, t, tg, title, done_p=0.0, first=False):
    im.paste(BSH, (0, BAN), BSH); im.paste(BANNER, (0, 0)); d = ImageDraw.Draw(im, "RGBA")
    p = 1.0 if first else min(1, t / .22)
    # stamped number on a round plate
    cx, cy = 122, 82
    d.ellipse((cx - 72, cy - 72, cx + 72, cy + 72), fill=(18, 13, 11, 255), outline=ORANGE + (255,), width=5)
    n = stencil(str(idx + 1) if idx < 4 else "?", 128, ORANGE, .95); z = 1 + 1.5 * (1 - ease(p))
    nn = n if z < 1.01 else n.resize((int(n.width * z), int(n.height * z)), Image.BILINEAR)
    if z >= 1.01: nn = nn.copy(); nn.putalpha(nn.getchannel("A").point(lambda v: int(v * p)))
    im.paste(nn, (int(cx - nn.width / 2 + 2), int(cy - nn.height / 2 - 2 * z)), nn)
    ts = stencil_fit(title, 104, CREAM, 1210); q = 1.0 if first else ease((t - .08) / .3)
    if q > 0:
        tt = ts if q >= 1 else ts.copy()
        if q < 1: tt.putalpha(ts.getchannel("A").point(lambda v: int(v * q)))
        im.paste(tt, (226 - int(40 * (1 - q)), int(80 - ts.height / 2)), tt)
    for k in range(4):
        bx = 1552 + k * 92; done = k < idx or (k == idx and done_p > 0); cur = k == idx and not done
        c = mix((92, 82, 74), ORANGE, .5 + .3 * math.sin(tg * 3)) if cur else (92, 82, 74)
        turn = .3 + (done_p * 2.1 if k == idx else 0)
        hexbolt(d, bx, 80, 38, c, turn)
        if done: check(d, bx, 78, 50, done_p if k == idx else 1, (18, 12, 9), 16); check(d, bx, 78, 50, done_p if k == idx else 1, (168, 210, 112), 10)
        else: d.text((bx, 80), str(k + 1), font=rc(38, 900), fill=INK if cur else (34, 28, 25), anchor="mm")

# ---------- living background ----------
SEAM = 826
SP = np.random.default_rng(77).random((900, 5)); DU = np.random.default_rng(78).random((60, 4))
AG = Image.new("L", (520, 520), 0); _y, _x = np.mgrid[-260:260, -260:260]
AG = Image.fromarray((np.clip(1 - np.hypot(_x, _y) / 260, 0, 1) ** 2.4 * 255).astype("uint8"))
def weld_x(tg):
    u = (tg / 26.0) % 2; return 90 + 1740 * (u if u < 1 else 2 - u)
def arc_on(tg): return ease(((tg % 6.0) - .2) / .3) * (1 - ease(((tg % 6.0) - 4.3) / .5))
def backdrop(tg):
    f = tg / 60.0; x = (TW - W) * (.15 + .7 * f); y = (TH - H) * (.5 + .35 * math.sin(tg * .11))
    im = SHEET.transform((W, H), Image.AFFINE, (1, 0, x, 0, 1, y), Image.BILINEAR); d = ImageDraw.Draw(im, "RGBA")
    # weld seam: old bead, then the hot part near the arc
    wx = weld_x(tg); back_dir = -1 if (tg / 26.0) % 2 < 1 else 1
    d.line((0, SEAM, W, SEAM), fill=(16, 11, 9, 255), width=12)
    for k in range(0, W, 15):
        dist = (k - wx) * back_dir; hot = math.exp(-dist / 210.0) if dist > 0 else 0
        d.ellipse((k - 9, SEAM - 6, k + 7, SEAM + 6), fill=mix((74, 62, 54), (255, 126, 30), hot) + (255,))
    on = arc_on(tg)
    if on > .02:
        fl = on * (.72 + .14 * math.sin(tg * 9) + .08 * math.sin(tg * 14.3))
        im.paste((255, 176, 96), (int(wx) - 260, SEAM - 260), AG.point(lambda v: int(v * .8 * fl)))
        d.ellipse((wx - 9 * fl, SEAM - 9 * fl, wx + 9 * fl, SEAM + 9 * fl), fill=(255, 250, 226, 255))
    for k in range(int((tg - 1.3) * 110), int(tg * 110) + 1):     # sparks, 110 a second, each lives up to 1.3 s
        if k < -140: continue
        tb = k / 110.0; r = SP[k % 900]; life = .45 + .85 * r[2]; a = tg - tb
        if a < 0 or a > life or r[4] > arc_on(tb): continue
        an = -math.pi * (.05 + .9 * r[0]); v = 170 + 420 * r[1]; x0 = weld_x(tb)
        def pos(s): return x0 + math.cos(an) * v * s, SEAM + math.sin(an) * v * s + 460 * s * s
        x1, y1 = pos(a); x2, y2 = pos(max(0, a - .035)); q = 1 - a / life
        d.line((x2, y2, x1, y1), fill=mix((190, 60, 16), (255, 226, 150), q) + (int(255 * min(1, q * 1.6)),), width=3 if r[3] > .4 else 2)
    for r in DU:
        x = (r[0] * W + tg * (8 + 16 * r[2])) % W; y = (r[1] * H - tg * (5 + 9 * r[3])) % H; s = 1.5 + 2.2 * r[2]
        d.ellipse((x - s, y - s, x + s, y + s), fill=(222, 178, 128, int(40 + 45 * math.sin(tg * .8 + r[3] * 6) ** 2)))
    return im

# ---------- steps ----------
def build(i):
    s = STEPS[i]
    if i == 0:
        top = [Hang(text_plate(875, 176, "NVIDIA", "Clean driver install, then verify Rust's files", seed=1), 60, 268, seed=1),
               Hang(text_plate(875, 176, "AMD", "Newest Adrenalin driver and the latest game build", seed=2), 985, 268, seed=2)]
        return dict(top=top, crumbs=crumb_row(s["crumbs"], 545, 200, 4))
    r = dict(crumbs=crumb_row(s["crumbs"], 262, 196, {1: 4, 2: -1, 3: 4}[i], equal=(i == 2)))
    if i == 1: r["det"] = [Hang(option_plate(1560, 240), 180, 530, seed=2)]
    if i == 2:
        r["det"] = [Hang(setting_plate(860, 138, "Anti-Aliasing", 4), 60, 510, seed=1), Hang(setting_plate(860, 138, "Upscaling", 8), 1000, 510, seed=2)]
        r["strip"] = Hang(strip(1800, 92, "Dies after 5 to 40 min? Lower the preset and global illumination, restart between long sessions", 3), 60, 694, seed=4)
    if i == 3:
        r["det"] = [Hang(keep_plate(566, 130, x, 5 + k), 60 + k * 617, 516, seed=k) for k, x in enumerate(("Same servers", "Same wipe", "Your base stays"))]
        r["strip"] = Hang(strip(1800, 92, "About 34 GB to download on Windows. Do not switch in the hour before a wipe.", 6), 60, 694, seed=4)
    return r
BUILT = {}
def seps(im, row, cues, t, ex):
    d = ImageDraw.Draw(im, "RGBA")
    for a, b, c in zip(row[:-1], row[1:], cues[1:]):
        q = ease((t - c - .35) / .2) * (1 - ex)
        if q > 0: d.text(((a.x + a.w + b.x) / 2, b.y + b.h / 2 - 8), "›", font=rc(96, 900), fill=ORANGE + (int(255 * q),), anchor="mm")

def lower(im, tg, why, q):
    put(im, WARN, WX, WY)
    if q > 0: put(im, why, 800, WY + int((H - WY + 40) * (1 - back(q))))

def step_drawer(i, C):
    s = STEPS[i]
    def draw(t, D, tg):
        if i not in BUILT: BUILT[i] = build(i); BUILT[i]["why"] = why_plate("WHY?", s["why"])
        b = BUILT[i]; im = backdrop(tg); ex = max(0, min(1, (t - D + .32) / .32))
        cue = lambda c: C[i][c[0]][0] + C[i][c[0]][1] * c[1]
        cs = [cue(c) - .12 for c in s["cues"]]
        if "strip" in b: b["strip"].draw(im, t, cue(s["strip_cue"]), tg, ex)
        for k, h in enumerate(b.get("det", [])):
            t0 = cue(s["det2_cue"]) if k and "det2_cue" in s else cue(s["det_cue"]) + (k * [.0, .0, .0, .62][i])
            h.draw(im, t, t0 - .1, tg, ex)
            if i == 3:
                p = ease((t - t0 - .45) / .35)
                if p > 0 and ex == 0: check(ImageDraw.Draw(im), h.x + 82, h.y + h.h / 2, 48, p, GREEN, 13)
        for h, c in zip(b["crumbs"], cs): h.draw(im, t, c, tg, ex)
        seps(im, b["crumbs"], cs, t, ex)
        for k, h in enumerate(b.get("top", [])): h.draw(im, t + 5, 0, tg, ex)
        lower(im, tg, b["why"], ease((t - cue(s["why_cue"])) / .4) if t < D - .32 else 1 - ex)
        banner(im, i, t, tg, s["title"], max(0, min(1, (t - D + .75) / .45)), first=i == 0)
        return im
    return draw

def outro_drawer(C):
    def draw(t, D, tg):
        if 4 not in BUILT:
            f7 = slab(330, 250, YEL, .35, 9, 10); d = ImageDraw.Draw(f7)
            d.text((165, 104), "F7", font=rc(150, 900), fill=INK, anchor="mm"); d.text((165, 204), "press in game", font=rc(42, 700), fill=INK, anchor="mm")
            inf = slab(1330, 250, IRON, .55, 13, 10); d = ImageDraw.Draw(inf)
            d.text((60, 76), "Sends a crash report from inside the game", font=rc(62, 800), fill=CREAM, anchor="lm")
            d.text((60, 146), "Some AMD cards still had no fix on Dec 23 (RX 6700 XT, 7700 XT, 7800 XT).", font=rc(40, 600), fill=SAND, anchor="lm")
            d.text((60, 196), "For those, going back to the default version is the way out.", font=rc(40, 600), fill=SAND, anchor="lm")
            four = [Hang(strip(412, 150, x, 20 + k, base=IRON), 60 + k * 463, 598, seed=k + 1) for k, x in
                    enumerate(("1  GPU driver", "2  RGB effects off", "3  AA + upscaling", "4  Default version"))]
            BUILT[4] = dict(f7=Hang(f7, 90, 280, True, 1), inf=Hang(inf, 480, 280, seed=2), four=four,
                            why=why_plate("TELL US", "Which one got you back in game? Your comment helps the next player."))
        b = BUILT[4]; im = backdrop(tg); c1 = C[4][1][0]
        for k, h in enumerate(b["four"]): h.draw(im, t, .35 + k * .16, tg)
        b["f7"].draw(im, t, .05, tg); b["inf"].draw(im, t, .25, tg)
        lower(im, tg, b["why"], ease((t - c1) / .4))
        banner(im, 4, t, tg, "WHICH FIX WORKED?"); return im
    return draw

# ---------- music ----------
def bed_scrap(tt):
    from scipy.signal import lfilter
    n = len(tt); out = np.zeros(n + SR * 6); r = np.random.default_rng(5)
    def pluck(f, dur=4.0, br=.5):
        N = int(SR / f); L = int(dur * SR); ex = np.zeros(L); ex[:N] = r.uniform(-1, 1, N); ex = lfilter([1 - br, br], [1], ex)
        a = np.zeros(N + 2); a[0] = 1; a[N] = -.4985; a[N + 1] = -.4985; return lfilter([1], a, ex)
    def clank(f):
        x = np.arange(int(2.2 * SR)) / SR
        return sum(g * np.sin(2 * np.pi * f * m * x) * np.exp(-x * d) for m, g, d in ((1, 1, 3), (2.76, .6, 5), (5.4, .35, 8), (8.93, .2, 12)))
    beat = .82; E = 82.41
    pat = [(0, 1.0, 1), (1.5, 1.5, .6), (2.5, 1.2, .5), (4, 1.0, .9), (5, 1.782, .6), (6.5, 1.5, .5), (8, .794, 1), (9.5, 1.189, .6), (10.5, 1.587, .5),
           (12, .891, 1), (13, 1.335, .6), (14.5, 1.0, .45)]
    end = tt[-1]; t0 = 0.0
    while t0 < end:
        for b, m, g in pat:
            t = t0 + b * beat
            if t < end:
                w = pluck(E * m) * g; k = int(t * SR); out[k:k + len(w)] += w[:len(out) - k]
        for b in (3, 11):
            t = t0 + b * beat
            if t < end: w = clank(415 if b == 3 else 370) * .10; k = int(t * SR); out[k:k + len(w)] += w[:len(out) - k]
        t0 += 16 * beat
    ph = tt % (beat * 2); thud = np.sin(2 * np.pi * (46 * ph + 3 * (1 - np.exp(-ph * 26)))) * np.exp(-ph * 6)
    o = out[:n]; return o / np.abs(o).max() * 1.1 + thud * .3

def thumb(path):
    im = backdrop(3.4).convert("RGB"); im = ImageEnhance.Brightness(im).enhance(1.15)
    a = stencil_fit("RUST NEW ENGINE", 210, CREAM, 1760); im.paste(a, (80, 50), a)
    b = stencil_fit("CRASHING?", 330, ORANGE, 1200); im.paste(b, (80, 270), b)
    p = slab(1250, 300, ENAMEL, .5, 3, 14); d = ImageDraw.Draw(p)
    d.text((60, 95), "Bootstrap Tier0", font=mono(82), fill=RED, anchor="lm"); d.text((60, 205), "CChromaEditorLibrary64", font=mono(82), fill=RED, anchor="lm"); put(im, p, 80, 690)
    y = slab(440, 560, YEL, .35, 4, 14); d = ImageDraw.Draw(y); s = stencil("4", 380, INK, .95); y.alpha_composite(s, (int(220 - s.width / 2), 20))
    s = stencil_fit("FIXES", 130, INK, 370); y.alpha_composite(s, (int(220 - s.width / 2), 400)); put(im, y, 1400, 400)
    im.resize((1280, 720), Image.LANCZOS).save(path, quality=92)

# ---------- voice (sentence by sentence, so the cues are measured) ----------
def trim(a, th=.008):
    k = np.where(np.abs(a) > th)[0]; return a[max(0, k[0] - int(.03 * SR)):k[-1] + int(.07 * SR)]
def voice():
    path = f"{O}/tmp/voice.pkl"; key = repr([s["say"] for s in STEPS] + [OUTRO, VOICE, SPEED])
    if os.path.exists(path):
        k, segs, C = pickle.load(open(path, "rb"))
        if k == key: return segs, C
    segs, C = [], []
    for i, ss in enumerate([s["say"] for s in STEPS] + [OUTRO]):
        parts = [np.zeros(int((.05 if i == 0 else .22) * SR))]; cues = []; t = len(parts[0])
        for j, x in enumerate(ss):
            a = trim(say(x, VOICE, SPEED, "EN")); cues.append((t / SR, len(a) / SR)); gap = np.zeros(int(.14 * SR))
            parts += [a, gap]; t += len(a) + len(gap)
        parts.append(np.zeros(int((1.0 if i == 4 else .22) * SR))); segs.append(np.concatenate(parts)); C.append(cues)
    pickle.dump((key, segs, C), open(path, "wb")); return segs, C

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    segs, C = voice(); D = [len(a) / SR for a in segs]; st = [sum(D[:k]) for k in range(5)]
    for i, c in enumerate(C): print(f"seg {i + 1} start {st[i]:.2f} len {D[i]:.2f}", [(round(a, 2), round(b, 2)) for a, b in c])
    print("total", round(sum(D), 2))
    if mode == "voice": sys.exit()
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    dr = [step_drawer(i, C) for i in range(4)] + [outro_drawer(C)]
    if mode == "frames":
        for i, fs in enumerate(((0.0, .985), (.01, .42), (.36, .93), (.58, .93), (.03, .95))):
            for f in fs: dr[i](D[i] * f, D[i], st[i] + D[i] * f).save(f"{O}/tmp/test_{i + 1}_{int(f * 100):02d}.jpg", quality=88)
        sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, dr, bed_scrap, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
