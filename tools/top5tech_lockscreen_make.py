import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone Lock Screen tricks (iOS 27).
# Look: "frosted glass at dusk" - deep navy melting into glacier teal, slow drifting frosted-glass tiles (like blurred
# Lock Screen widgets) and a giant faint keyhole behind. Mint + ice white accents. Archivo Black headlines + Source
# Sans 3 UI. Layout: number sits inside a padlock at the top left whose shackle snaps shut for every item, title to
# its right, a tall phone-shaped Lock Screen fills the middle, menu path chips under it. Every trick is acted out
# (clock corner dragged so the time stretches and the font swaps, a control gets its minus tapped and a new one
# picked, a wallpaper set to shuffle and the wallpapers actually change, a notification pile collapses into a count,
# a toggle is switched off and a padlock closes). Captions: frosted navy pill, the spoken word flips to an ice chip.
# Cut: the new screen swipes up from the bottom like unlocking. Music: 100 bpm glass plucks in F with a soft shaker.
# Count-down #5 -> #1, no intro (hook is spoken over the first demo). Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_lockscreen"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
ARC = f"{GF}/archivoblack/ArchivoBlack-Regular.ttf"; SSP = f"{GF}/sourcesans3/SourceSans3[wght].ttf"
_fc = {}
def hd(sz):
    k = ("h", int(sz))
    if k not in _fc: _fc[k] = ImageFont.truetype(ARC, int(sz * S))
    return _fc[k]
def ui(sz, wg=600):
    k = ("u", int(sz), wg)
    if k not in _fc:
        f = ImageFont.truetype(SSP, int(sz * S)); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]
def anyf(path, sz):
    k = (path, int(sz))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(sz * S))
    return _fc[k]
CLOCKF = [ARC, f"{GF}/crimsontext/CrimsonText-Bold.ttf", f"{GF}/anton/Anton-Regular.ttf"]
NAVY = (6, 20, 40); DEEP = (10, 46, 70); TEAL = (22, 104, 118); MINT = (120, 255, 214); ICE = (232, 248, 255); WHITE = (255, 255, 255)
INK = (8, 24, 44); SCR = (242, 244, 248); ROW = (255, 255, 255); SEP = (214, 218, 226); SUB = (120, 128, 142); TXT = (18, 24, 38)
GREEN = (52, 199, 89); GREY = (200, 204, 212); BLUE = (20, 110, 220); RED = (236, 72, 82); SUN = (255, 206, 140)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["STRETCH", "THE CLOCK"], kind="clock", path=["Touch and hold Lock Screen", "Customize", "Drag the clock corner"],
      sents=[("Five iPhone Lock Screen tricks you scroll right past.", ["5 iPhone", "Lock Screen", "tricks you", "scroll right past."]),
             ("Five. Touch and hold the Lock Screen, tap Customize, and drag the clock's corner to stretch it.", ["Five.", "Touch and hold", "the Lock Screen,", "tap Customize,", "and drag", "the clock's", "corner to", "stretch it."])]),
 dict(n=4, title=["SWAP THE", "FLASHLIGHT"], kind="swap", path=["Touch and hold Lock Screen", "Customize", "Minus, then plus"],
      sents=[("Four. Never use that flashlight button?", ["Four.", "Never use", "that flashlight", "button?"]),
             ("In Customize, tap the minus on it, then the plus, and pick something better.", ["In Customize,", "tap the minus", "on it,", "then the plus,", "and pick", "something better."])]),
 dict(n=3, title=["WALLPAPER THAT", "CHANGES ITSELF"], kind="shuffle", path=["Settings", "Wallpaper", "Add New Wallpaper", "Photo Shuffle"],
      sents=[("Three. Bored of one wallpaper?", ["Three.", "Bored of", "one wallpaper?"]),
             ("Settings, Wallpaper, Add New Wallpaper, Photo Shuffle.", ["Settings,", "Wallpaper,", "Add New", "Wallpaper,", "Photo Shuffle."]),
             ("Set it to change On Lock.", ["Set it", "to change", "On Lock."])]),
 dict(n=2, title=["SHRINK THE", "NOTIFICATION PILE"], kind="count", path=["Settings", "Notifications", "Display As", "Count"],
      sents=[("Two. Messy notification pile?", ["Two.", "Messy", "notification pile?"]),
             ("Settings, Notifications, and under Display As, pick Count.", ["Settings,", "Notifications,", "and under", "Display As,", "pick Count."]),
             ("Now it's just a number.", ["Now it's", "just a number."])]),
 dict(n=1, title=["LOCK OUT", "CONTROL CENTER"], kind="access", path=["Settings", "Face ID & Passcode", "Allow Access When Locked", "Control Center"],
      sents=[("One, and this one protects you.", ["One,", "and this one", "protects you."]),
             ("Settings, Face I D and Passcode.", ["Settings,", "Face ID &", "Passcode."]),
             ("Under Allow Access When Locked, switch off Control Center.", ["Under Allow", "Access When", "Locked,", "switch off", "Control Center."]),
             ("Now it stays shut while your iPhone is locked.", ["Now it", "stays shut", "while your", "iPhone is locked."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-lock-screen-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.24, lang="en-us"); return trim(a.astype(np.float32))
def build(sents, lead, gap, tail):
    parts = [np.zeros(int(lead * SR), dtype=np.float32)]; caps = []; marks = []; ends = []; t = lead
    for i, (tts, chunks) in enumerate(sents):
        a = say(tts); d = len(a) / SR; marks.append(t)
        wts = [len(c.replace(" ", "")) + 2.5 * sum(c.count(p) for p in ".,?") + 1 for c in chunks]; tot = sum(wts); c0 = t
        for c, w in zip(chunks, wts):
            c1 = c0 + d * w / tot; caps.append((c0, c1, c)); c0 = c1
        parts.append(a); t += d; ends.append(t)
        g = gap if i < len(sents) - 1 else tail
        parts.append(np.zeros(int(g * SR), dtype=np.float32)); t += g
    return np.concatenate(parts), caps, marks, ends, t
TAILS = {5: 1.0, 4: 0.9, 3: 1.3, 2: 0.8, 1: 0.7}
SEGS = []
for it in ITEMS:
    a, caps, marks, ends, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.24, 0.15, TAILS[it["n"]])
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, ends=ends, d=d))
a, caps, marks, ends, d = build(OUTRO, 0.2, 0.1, 2.8); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, ends=ends, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2), [(round(s["t0"], 2), [round(m, 2) for m in s["marks"]], round(s["d"], 2)) for s in SEGS])

# ---------- helpers ----------
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): x = cl(x); return tuple(int(round(a[i] + (b[i] - a[i]) * x)) for i in range(len(a)))
def mix(a, b, x): return a + (b - a) * cl(x)
def P(v): return int(round(v * S))
def box(x0, y0, x1, y1): return (P(x0), P(y0), P(x1), P(y1))
_dd = ImageDraw.Draw(Image.new("RGB", (1, 1)))
def tw(s, f): return _dd.textlength(s, font=f) / S
def rr(d, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
    if x1 <= x0 or y1 <= y0: return
    d.rounded_rectangle(box(x0, y0, x1, y1), P(min(r, (x1 - x0) / 2, (y1 - y0) / 2)), fill=fill, outline=outline, width=P(width) if width else 0)
def tx(d, x, y, s, f, fill, anchor="la", **kw): d.text((P(x), P(y)), s, font=f, fill=fill, anchor=anchor, **kw)
def circ(d, x, y, r, fill=None, outline=None, width=0):
    if r <= 0: return
    d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=P(width) if width else 0)
def ln(d, pts, fill, width): d.line([(P(x), P(y)) for x, y in pts], fill=fill, width=P(width), joint="curve")
def A(c, a): return tuple(c[:3]) + (int(255 * cl(a)),)
def chev(d, x, y, h, col, w=5): ln(d, [(x, y - h), (x + h * 0.8, y), (x, y + h)], col, w)
def check(d, x, y, col, s=1.0): ln(d, [(x - 16 * s, y), (x - 4 * s, y + 12 * s), (x + 18 * s, y - 14 * s)], col, 6)
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 44 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(80 * alpha)))
    circ(d, x, y, r, fill=A(WHITE, 0.55 * alpha), outline=A(INK, alpha), width=7)
    circ(d, x, y, r - 9, outline=A(MINT, alpha), width=5)
def ripple(d, x, y, p, col=MINT):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 34 + 80 * ease(p), outline=A(col, (1 - p) ** 1.5), width=8)
def glide(d, lt, t0, t1, p0, p1, hold=0.45):
    if lt < t0 or lt > t1 + hold: return
    a = cl((lt - t0) / 0.15) * (1 - cl((lt - t1 - hold + 0.2) / 0.2)); u = eio((lt - t0) / max(0.05, t1 - t0))
    finger(d, mix(p0[0], p1[0], u), mix(p0[1], p1[1], u), 1.0 if t1 <= lt < t1 + 0.18 else 0.2, a)
def badge(d, cx, cy, s, q):
    if q <= 0: return
    f = ui(36, 800); wv = tw(s, f) + 112; h = 84 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 42, fill=INK, outline=MINT, width=5)
    if q > 0.6:
        x = cx - wv / 2 + 28; circ(d, x + 18, cy, 21, fill=MINT); check(d, x + 17, cy, INK, 0.6)
        tx(d, x + 54, cy + 1, s, f, WHITE, "lm")
def toggle(d, x, y, v):
    rr(d, x, y - 27, x + 92, y + 27, 27, fill=lerp(GREY, GREEN, v)); circ(d, x + 27 + 38 * v, y, 23, fill=WHITE)
def padlock(d, cx, cy, s, body, shackle, lift=0.0, num=None, numcol=INK):
    """padlock centred on its body; lift (0..1) raises one leg of the shackle = unlocked."""
    w = 150 * s; h = 124 * s; r = 46 * s; top = cy - h / 2; ly = top - 62 * s - 26 * s * lift
    d.arc(box(cx - r, ly, cx + r, ly + 2 * r), 180, 360, fill=shackle, width=P(20 * s))
    ln(d, [(cx - r + 10 * s, ly + r), (cx - r + 10 * s, top + 10 * s)], shackle, 20 * s)
    ln(d, [(cx + r - 10 * s, ly + r), (cx + r - 10 * s, top + 10 * s - 34 * s * lift)], shackle, 20 * s)
    rr(d, cx - w / 2, top, cx + w / 2, top + h, 30 * s, fill=body)
    if num is not None and s > 0.08: tx(d, cx, cy + 3 * s, str(num), hd(96 * s), numcol, "mm")
def navbar(d, title, backlabel=None, right=None):
    d.rectangle(box(0, 0, SW, 108), fill=SCR)
    tx(d, SW / 2, 58, title, ui(38, 800), TXT, "mm")
    if backlabel: ln(d, [(46, 41), (32, 56), (46, 71)], BLUE, 5); tx(d, 64, 59, backlabel, ui(32, 600), BLUE, "lm")
    if right: tx(d, SW - 34, 59, right, ui(34, 800), BLUE, "rm")
    d.line(box(0, 108, SW, 108), fill=SEP, width=P(2))
def rows(d, y0, items, h=92, hi=None, hip=0.0):
    rr(d, 24, y0, SW - 24, y0 + h * len(items), 26, fill=ROW); pos = {}
    for i, (lab, right) in enumerate(items):
        cy = y0 + h * i + h / 2; pos[lab] = (SW / 2, cy)
        if hi == lab and hip > 0.01: rr(d, 30, cy - h / 2 + 5, SW - 30, cy + h / 2 - 5, 20, fill=A(MINT, 0.45 * hip), outline=A(TEAL, hip), width=4)
        if i: d.line(box(56, cy - h / 2, SW - 24, cy - h / 2), fill=SEP, width=P(2))
        tx(d, 56, cy + 1, lab, ui(36, 800 if hi == lab else 600), TXT, "lm")
        if right == ">": chev(d, SW - 66, cy, 12, SUB, 5)
        elif right: tx(d, SW - 56, cy + 1, right, ui(32, 600), SUB, "rm")
    return pos
def sect(d, y, s): tx(d, 52, y, s, ui(26, 800), SUB, "lm")
def pulse(lt, t_on, t_off): return cl((lt - t_on) / 0.3) * (1 - cl((lt - t_off) / 0.3)) * (0.7 + 0.3 * math.sin(lt * 8))

# ---------- stage: a tall phone-shaped screen in the middle ----------
SX0, SY0, SW, SH = 110, 300, 780, 830
SFX = []
def _wall(kind):
    im = Image.new("RGB", (P(SW), P(SH))); d = ImageDraw.Draw(im, "RGBA"); hh = P(SH)
    grads = [((54, 46, 118), (246, 150, 150)), ((14, 70, 128), (130, 226, 222)), ((252, 176, 96), (124, 50, 78)), ((20, 22, 48), (90, 60, 150))]
    a, b = grads[kind]
    for y in range(hh): d.line([(0, y), (P(SW), y)], fill=lerp(a, b, y / hh))
    if kind == 0:
        circ(d, 560, 470, 70, fill=A(SUN, 0.9))
        d.polygon([(P(x), P(y)) for x, y in ((0, 620), (150, 430), (300, 590), (470, 380), (640, 560), (780, 450), (780, 830), (0, 830))], fill=(70, 50, 120))
        d.polygon([(P(x), P(y)) for x, y in ((0, 720), (200, 600), (380, 700), (560, 590), (780, 700), (780, 830), (0, 830))], fill=(38, 28, 84))
    elif kind == 1:
        for i in range(5):
            y0 = 470 + i * 78; pts = [(x, y0 + 22 * math.sin(x / 70 + i * 1.7)) for x in range(0, 800, 20)]
            d.polygon([(P(x), P(y)) for x, y in pts + [(780, 830), (0, 830)]], fill=lerp((60, 170, 190), (8, 50, 100), i / 4))
    elif kind == 2:
        circ(d, 220, 300, 90, fill=A((255, 236, 190), 0.9))
        for i in range(3):
            y0 = 520 + i * 100; pts = [(x, y0 + 46 * math.sin(x / 150 + i * 2.2)) for x in range(0, 800, 20)]
            d.polygon([(P(x), P(y)) for x, y in pts + [(780, 830), (0, 830)]], fill=lerp((214, 110, 70), (90, 34, 60), i / 2))
    else:
        rs = np.random.default_rng(3)
        for _ in range(60): circ(d, float(rs.uniform(0, 780)), float(rs.uniform(0, 600)), float(rs.uniform(1.5, 4)), fill=A(WHITE, float(rs.uniform(0.3, 0.9))))
        d.polygon([(P(x), P(y)) for x, y in ((0, 700), (260, 560), (520, 690), (780, 600), (780, 830), (0, 830))], fill=(14, 14, 36))
    return im
WALL = [_wall(k) for k in range(4)]
def clock_img(txt, fi, hscale, col=WHITE):
    f = anyf(CLOCKF[fi], 150); wv = int(_dd.textlength(txt, font=f)) + P(20); im = Image.new("RGBA", (wv, P(190)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((wv // 2, P(95)), txt, font=f, fill=col, anchor="mm")
    bb = im.getbbox(); im = im.crop((0, bb[1], wv, bb[3]))
    return im.resize((wv, max(4, int(im.height * hscale))), Image.LANCZOS)
def flash_icon(d, x, y, col, s=1.0):
    d.polygon([(P(x - 16 * s), P(y - 30 * s)), (P(x + 16 * s), P(y - 30 * s)), (P(x + 11 * s), P(y - 10 * s)), (P(x - 11 * s), P(y - 10 * s))], fill=col)
    rr(d, x - 10 * s, y - 8 * s, x + 10 * s, y + 30 * s, 5 * s, fill=col)
def cam_icon(d, x, y, col, bg, s=1.0):
    rr(d, x - 28 * s, y - 16 * s, x + 28 * s, y + 20 * s, 8 * s, fill=col); rr(d, x - 12 * s, y - 24 * s, x + 12 * s, y - 12 * s, 4 * s, fill=col); circ(d, x, y + 2 * s, 10 * s, fill=bg)
def timer_icon(d, x, y, col, bg, s=1.0):
    circ(d, x, y + 3 * s, 24 * s, fill=col); circ(d, x, y + 3 * s, 16 * s, fill=bg); rr(d, x - 8 * s, y - 32 * s, x + 8 * s, y - 24 * s, 3 * s, fill=col); ln(d, [(x, y + 3 * s), (x + 8 * s, y - 7 * s)], col, 5 * s)
def lockscreen(st, wp=0, hscale=1.0, fi=0, ctrl=True, clock=True, dim=0.0):
    st.paste(WALL[wp], (0, 0)); d = ImageDraw.Draw(st, "RGBA")
    if dim > 0: d.rectangle(box(0, 0, SW, SH), fill=(0, 0, 0, int(255 * dim)))
    tx(d, SW / 2, 96, "Friday, December 18", ui(34, 700), WHITE, "mm")
    cb = None
    if clock:
        ci = clock_img("9:41", fi, hscale); x0 = P(SW / 2) - ci.width // 2; y0 = P(132); st.paste(ci, (x0, y0), ci); d = ImageDraw.Draw(st, "RGBA")
        cb = (x0 / S, y0 / S, (x0 + ci.width) / S, (y0 + ci.height) / S)
    if ctrl:
        for x in (100, SW - 100): circ(d, x, SH - 104, 54, fill=(255, 255, 255, 70))
        flash_icon(d, 100, SH - 104, WHITE); cam_icon(d, SW - 100, SH - 104, WHITE, (150, 110, 150))
    rr(d, SW / 2 - 120, SH - 26, SW / 2 + 120, SH - 16, 5, fill=A(WHITE, 0.9))
    return d, cb
def editbar(d, lt):
    rr(d, 26, 22, 176, 78, 28, fill=(255, 255, 255, 80)); tx(d, 101, 51, "Cancel", ui(28, 700), WHITE, "mm")
    rr(d, SW - 156, 22, SW - 26, 78, 28, fill=A(MINT, 0.95)); tx(d, SW - 91, 51, "Done", ui(28, 800), INK, "mm")
def page(st, pg, draw, bg=SCR):
    g = Image.new("RGB", st.size, bg); e = ImageDraw.Draw(g, "RGBA"); draw(e, g)
    st.paste(g, (int(P(SW) * (1 - pg)), 0)); return ImageDraw.Draw(st, "RGBA")

# 5: touch and hold Lock Screen > Customize > drag the clock corner, tap the time for the font
def tm_clock(M, E, D):
    return 0.55, 1.75, M[1] + (E[1] - M[1]) * 0.6, E[1] - 0.1, 99.0
def demo_clock(st, lt, M, E, D):
    a0, a1, b0, b1, t_font = tm_clock(M, E, D)
    hs = 1 + 0.55 * eio((lt - a0) / (a1 - a0)) + 0.75 * eio((lt - b0) / (b1 - b0)); fi = 0 if lt < t_font + 0.9 else 1
    sheet = eio((lt - t_font) / 0.25)
    d, cb = lockscreen(st, 0, hs, fi, dim=0.12); editbar(d, lt)
    x0, y0, x1, y1 = cb[0] - 14, cb[1] - 16, cb[2] + 14, cb[3] + 18
    rr(d, x0, y0, x1, y1, 24, outline=A(WHITE, 0.9), width=4)
    hx, hy = x1 - 4, y1 - 4; g = 0.5 + 0.5 * math.sin(lt * 9)
    circ(d, hx, hy, 22 + 5 * g, fill=A(MINT, 0.35)); circ(d, hx, hy, 15, fill=MINT, outline=INK, width=4)
    rr(d, 250, y1 + 30, SW - 250, y1 + 96, 22, fill=(255, 255, 255, 60), outline=A(WHITE, 0.8), width=3); tx(d, SW / 2, y1 + 63, "+ Add Widgets", ui(28, 700), WHITE, "mm")
    drag = (a0 - 0.1 < lt < a1 + 0.25) or (b0 - 0.1 < lt < b1 + 0.25)
    if drag:
        st_ = a0 if lt < a1 + 0.3 else b0; en = a1 if lt < a1 + 0.3 else b1
        a = cl((lt - st_ + 0.1) / 0.12) * (1 - cl((lt - en - 0.1) / 0.15)); finger(d, hx + 14, hy + 14, 1.0, a)
    elif lt < a0: glide(d, lt, 0.05, a0 - 0.1, (hx + 150, hy + 300), (hx + 14, hy + 14), 0.1)
    if sheet > 0:
        yb = SH - 300 * sheet; rr(d, 16, yb, SW - 16, yb + 330, 36, fill=(250, 250, 252))
        tx(d, 56, yb + 50, "Font & Color", ui(32, 800), TXT, "lm")
        sel = 0 if lt < t_font + 0.9 else 1
        for i, fp in enumerate(CLOCKF):
            cx = 150 + i * 240; cy = yb + 164
            rr(d, cx - 104, cy - 72, cx + 104, cy + 72, 26, fill=(232, 236, 242), outline=BLUE if i == sel else None, width=6 if i == sel else 0)
            tx(d, cx, cy + 2, "941", anyf(fp, 62), TXT, "mm")
        p = (150 + 240, yb + 164); glide(d, lt, t_font + 0.3, t_font + 0.9, (p[0] + 160, p[1] - 200), p, 0.3); ripple(d, p[0], p[1], (lt - t_font - 0.9) / 0.45, BLUE)
    badge(d, SW / 2, SH - 250, "Clock stretched", back((lt - b1 - 0.15) / 0.3))
def reg_clock(T0, M, E, D):
    a0, a1, b0, b1, t_font = tm_clock(M, E, D)
    SFX.extend([(T0 + a0 + i * (a1 - a0) / 5, "tick") for i in range(6)] + [(T0 + b0 + i * (b1 - b0) / 5, "tick") for i in range(6)] + [(T0 + b1, "pop"), (T0 + b1 + 0.25, "ding")])

# 4: Customize > minus on a control > plus > pick a new one
TILES = ["Timer", "Calculator", "Magnifier", "Dark Mode", "Translate", "Alarm"]
def demo_icon(d, name, x, y, col, bg):
    if name == "Timer": timer_icon(d, x, y, col, bg)
    elif name == "Calculator":
        rr(d, x - 20, y - 28, x + 20, y + 28, 7, fill=col); rr(d, x - 13, y - 21, x + 13, y - 9, 3, fill=bg)
        for i in range(4): circ(d, x - 8 + 16 * (i % 2), y + 3 + 14 * (i // 2), 4.5, fill=bg)
    elif name == "Magnifier": circ(d, x - 5, y - 5, 19, outline=col, width=7); ln(d, [(x + 9, y + 9), (x + 25, y + 25)], col, 8)
    elif name == "Dark Mode": circ(d, x, y, 25, fill=col); circ(d, x + 11, y - 9, 20, fill=bg)
    elif name == "Translate": tx(d, x - 9, y - 5, "A", ui(40, 900), col, "mm"); tx(d, x + 14, y + 10, "a", ui(34, 900), col, "mm")
    else: circ(d, x, y + 2, 22, outline=col, width=7); ln(d, [(x, y - 10), (x, y + 3), (x + 9, y + 9)], col, 5)
def tm_swap(M, E, D):
    s = E[1] - M[1]; return M[1] + s * 0.36, M[1] + s * 0.64, M[1] + s * 0.97
def demo_swap(st, lt, M, E, D):
    t1, t2, t3 = tm_swap(M, E, D); d, cb = lockscreen(st, 0, 2.3, 0, ctrl=False, dim=0.12); editbar(d, lt)
    cy = SH - 104; lx, rx = 100, SW - 100
    circ(d, rx, cy, 54, fill=(255, 255, 255, 70)); cam_icon(d, rx, cy, WHITE, (150, 110, 150)); circ(d, rx - 40, cy - 40, 19, fill=(240, 240, 244)); rr(d, rx - 50, cy - 43, rx - 30, cy - 37, 3, fill=INK)
    gone = eio((lt - t1) / 0.2); done = back((lt - t3 - 0.3) / 0.3) if lt > t3 + 0.3 else 0
    g = pulse(lt, 0.3, t1)
    if done > 0:
        circ(d, lx, cy, 54 * min(1.1, done), fill=A(MINT, 0.95)); timer_icon(d, lx, cy, INK, MINT)
    elif gone < 1:
        circ(d, lx, cy, 54 * (1 - gone), fill=(255, 255, 255, 70))
        if gone < 0.4: flash_icon(d, lx, cy, WHITE)
        circ(d, lx - 40, cy - 40, 19 + 5 * g, fill=WHITE, outline=A(MINT, g), width=5); rr(d, lx - 50, cy - 43, lx - 30, cy - 37, 3, fill=RED)
    if gone >= 1 and done <= 0:
        g2 = 0.5 + 0.5 * math.sin(lt * 9)
        circ(d, lx, cy, 54, outline=A(WHITE, 0.9), width=4); circ(d, lx, cy, 30 + 3 * g2, fill=A(MINT, 0.9)); rr(d, lx - 16, cy - 3, lx + 16, cy + 3, 3, fill=INK); rr(d, lx - 3, cy - 16, lx + 3, cy + 16, 3, fill=INK)
    glide(d, lt, t1 - 0.8, t1, (lx + 220, cy - 260), (lx - 40, cy - 40), 0.2); ripple(d, lx - 40, cy - 40, (lt - t1) / 0.4)
    if lt < t2 + 0.3: glide(d, lt, t1 + 0.35, t2, (lx - 40, cy - 40), (lx, cy), 0.2); ripple(d, lx, cy, (lt - t2) / 0.4)
    sh = eio((lt - t2 - 0.08) / 0.28) * (1 - eio((lt - t3 - 0.12) / 0.25))
    if sh > 0:
        yb = SH - 520 * sh; rr(d, 16, yb, SW - 16, yb + 560, 36, fill=(22, 30, 48)); rr(d, SW / 2 - 40, yb + 14, SW / 2 + 40, yb + 22, 4, fill=(110, 120, 140))
        tx(d, 56, yb + 64, "Choose a control", ui(34, 800), WHITE, "lm")
        for i, nm in enumerate(TILES):
            cx = 150 + (i % 3) * 240; yy = yb + 180 + (i // 3) * 190; hi = nm == "Timer"; gg = pulse(lt, t2 + 0.4, 99) if hi else 0
            circ(d, cx, yy, 58, fill=lerp((52, 64, 90), MINT, 0.9 * gg if hi else 0)); demo_icon(d, nm, cx, yy, WHITE if gg < 0.4 else INK, lerp((52, 64, 90), MINT, 0.9 * gg if hi else 0))
            tx(d, cx, yy + 86, nm, ui(26, 700), (200, 210, 226), "mm")
        p = (150, yb + 180); glide(d, lt, t3 - 0.6, t3, (p[0] + 240, p[1] + 200), p, 0.2); ripple(d, p[0], p[1], (lt - t3) / 0.4)
    badge(d, SW / 2, SH - 250, "New control added", back((lt - t3 - 0.45) / 0.3))
def reg_swap(T0, M, E, D):
    t1, t2, t3 = tm_swap(M, E, D); SFX.extend([(T0 + t1, "tap"), (T0 + t1 + 0.1, "pop"), (T0 + t2, "tap"), (T0 + t2 + 0.1, "slide"), (T0 + t3, "tap"), (T0 + t3 + 0.35, "lock"), (T0 + t3 + 0.5, "ding")])

# 3: Settings > Wallpaper > Add New Wallpaper > Photo Shuffle > shuffle frequency On Lock
def tm_shuffle(M, E, D):
    s = E[1] - M[1]; return M[1] + s * 0.56, M[1] + s * 0.97, M[2] + (E[2] - M[2]) * 0.9
def mini(g, x, y, w, h, wp, lt=None):
    th = WALL[wp].resize((P(w), P(h)), Image.BILINEAR); m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.width - 1, th.height - 1), P(22), fill=255); g.paste(th, (P(x), P(y)), m)
def demo_shuffle(st, lt, M, E, D):
    tA, tB, tC = tm_shuffle(M, E, D); d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=SCR)
    opA = eio((lt - tA - 0.12) / 0.3); opB = eio((lt - tB - 0.12) / 0.3)
    if opA < 1:
        navbar(d, "Wallpaper", "Settings"); sect(d, 150, "CURRENT")
        mini(st, 150, 180, 210, 380, 0); mini(st, 420, 180, 210, 380, 3); d = ImageDraw.Draw(st, "RGBA")
        tx(d, 255, 590, "Lock Screen", ui(26, 700), SUB, "mm"); tx(d, 525, 590, "Home Screen", ui(26, 700), SUB, "mm")
        g = pulse(lt, 0.3, 99); rr(d, 90, 650, SW - 90, 750, 50, fill=BLUE, outline=A(MINT, g), width=7); tx(d, SW / 2, 700, "+  Add New Wallpaper", ui(38, 800), WHITE, "mm")
        p = (SW / 2 + 60, 700); glide(d, lt, tA - 0.8, tA, (p[0] + 150, p[1] - 320), p); ripple(d, p[0], p[1], (lt - tA) / 0.45, WHITE)
    if opA > 0 and opB < 1:
        def drawB(e, g):
            navbar(e, "Add New Wallpaper", None, "Cancel")
            for i, (nm, col) in enumerate((("Photos", (90, 150, 250)), ("Photo Shuffle", (60, 190, 150)), ("Emoji", (250, 190, 70)), ("Weather", (120, 170, 230)))):
                cx = 110 + i * 187; hi = i == 1; gg = pulse(lt, tA + 0.5, 99) if hi else 0
                circ(e, cx, 216, 66, fill=col, outline=A(INK, gg) if hi else None, width=7 if hi else 0)
                if i == 0: rr(e, cx - 26, cy0 := 196, cx + 26, 236, 6, fill=WHITE); circ(e, cx + 10, 208, 6, fill=col)
                elif i == 1:
                    for k in range(3): rr(e, cx - 30 + k * 10, 190 + k * 8, cx + 10 + k * 10, 226 + k * 8, 6, fill=lerp(WHITE, (190, 240, 225), k / 2), outline=col, width=2)
                elif i == 2: circ(e, cx, 216, 28, fill=WHITE); circ(e, cx - 10, 210, 4, fill=col); circ(e, cx + 10, 210, 4, fill=col); e.arc(box(cx - 14, 206, cx + 14, 232), 20, 160, fill=col, width=P(4))
                else: circ(e, cx - 8, 222, 18, fill=WHITE); circ(e, cx + 12, 216, 22, fill=WHITE); rr(e, cx - 26, 222, cx + 34, 240, 9, fill=WHITE)
                tx(e, cx, 312, nm, ui(25, 800 if hi else 600), TXT, "mm")
            sect(e, 380, "FEATURED");
            for i in range(3): mini(g, 40 + i * 240, 410, 220, 390, (1, 2, 3)[i])
            p = (110 + 187, 216); glide(e, lt, tB - 0.6, tB, (p[0] + 200, p[1] + 330), p, 0.25); ripple(e, p[0], p[1], (lt - tB) / 0.45, INK)
        d = page(st, opA, drawB)
    if opB > 0:
        ck = cl((lt - tC) / 0.12); opts = ["On Tap", "On Lock", "Hourly", "Daily"]
        def drawC(e, g):
            navbar(e, "Photo Shuffle", "Back"); sect(e, 148, "SHUFFLE FREQUENCY")
            pos = rows(e, 174, [(o, "") for o in opts], 84, "On Lock", max(ck, pulse(lt, tB + 0.5, 99) * 0.8))
            cy = pos["Daily"][1] if ck < 0.5 else pos["On Lock"][1]; check(e, SW - 80, cy, BLUE)
            k = 0 if lt < tC + 0.35 else 1 + int((lt - tC - 0.35) / 0.55) % 3; wp = (0, 1, 2, 3)[k]
            mini(g, SW / 2 - 105, 536, 210, 280, wp); e2 = ImageDraw.Draw(g, "RGBA")
            tx(e2, SW / 2, 590, "9:41", hd(46), WHITE, "mm")
            ph = ((lt - tC - 0.35) / 0.55) % 1 if lt > tC + 0.35 else 1
            if lt > tC + 0.35 and ph < 0.3: rr(e2, SW / 2 - 105, 536, SW / 2 + 105, 816, 22, fill=A(WHITE, 0.7 * (1 - ph / 0.3)))
            padlock(e2, SW / 2 + 190, 700, 0.42, BLUE, BLUE, lift=1 - cl(ph / 0.15) if lt > tC + 0.35 else 1)
            tx(e2, SW / 2 - 190, 690, "New photo", ui(26, 800), TXT, "mm"); tx(e2, SW / 2 - 190, 724, "every lock", ui(26, 800), TXT, "mm")
            p = (300, pos["On Lock"][1]); glide(e, lt, tC - 0.6, tC, (p[0] + 220, p[1] + 280), p, 0.25); ripple(e, p[0], p[1], (lt - tC) / 0.45, BLUE)
        d = page(st, opB, drawC)
def reg_shuffle(T0, M, E, D):
    tA, tB, tC = tm_shuffle(M, E, D); SFX.extend([(T0 + tA, "tap"), (T0 + tA + 0.12, "slide"), (T0 + tB, "tap"), (T0 + tB + 0.12, "slide"), (T0 + tC, "tap")] + [(T0 + tC + 0.35 + i * 0.55, "lock") for i in range(3) if tC + 0.35 + i * 0.55 < D - 0.2])

# 2: Settings > Notifications > Display As > Count
def tm_count(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.93
def demo_count(st, lt, M, E, D):
    tp = tm_count(M, E, D); d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=SCR); navbar(d, "Notifications", "Settings")
    ck = cl((lt - tp) / 0.12); sect(d, 150, "DISPLAY AS"); rr(d, 24, 174, SW - 24, 408, 26, fill=ROW)
    for i, nm in enumerate(("Count", "Stack", "List")):
        cx = 150 + i * 240; sel = (i == 0) if ck > 0.5 else (i == 1); g = pulse(lt, 0.4, 99) if i == 0 and ck < 0.5 else 0
        if g > 0.01: rr(d, cx - 104, 184, cx + 104, 398, 22, fill=A(MINT, 0.4 * g), outline=A(TEAL, g), width=4)
        rr(d, cx - 44, 200, cx + 44, 330, 16, fill=(226, 230, 238), outline=BLUE if sel else SEP, width=5 if sel else 3)
        if i == 0: rr(d, cx - 22, 304, cx + 22, 318, 7, fill=SUB)
        elif i == 1:
            for k in range(3): rr(d, cx - 30 + k * 4, 276 + k * 10, cx + 30 - k * 4, 290 + k * 10, 5, fill=lerp(SUB, GREY, k / 2))
        else:
            for k in range(4): rr(d, cx - 30, 244 + k * 20, cx + 30, 258 + k * 20, 5, fill=SUB)
        tx(d, cx, 364, nm, ui(30, 800 if sel else 600), BLUE if sel else TXT, "mm")
    # live Lock Screen preview: the pile collapses into a count
    px0, py0, pw, ph = 150, 440, 480, 372; th = WALL[0].resize((P(pw), P(ph)), Image.BILINEAR); m = Image.new("L", th.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, th.width - 1, th.height - 1), P(30), fill=255); st.paste(th, (P(px0), P(py0)), m); d = ImageDraw.Draw(st, "RGBA")
    col = eio((lt - tp - 0.2) / 0.45); apps = [((80, 200, 120), "Messages"), ((250, 140, 60), "Calendar"), ((90, 150, 250), "Mail"), ((240, 90, 120), "Music"), ((150, 120, 240), "News")]
    for i, (c, nm) in enumerate(apps):
        ap = back((lt - 0.25 - i * 0.22) / 0.25)
        if ap <= 0: continue
        y = py0 + 22 + i * 66; yt = py0 + ph - 64; yy = mix(y, yt, col); a = 1 - col
        if a > 0.02:
            rr(d, px0 + 24, yy, px0 + pw - 24, yy + 56 * min(1, ap), 16, fill=A(WHITE, 0.86 * a));
            if ap > 0.6: rr(d, px0 + 36, yy + 10, px0 + 72, yy + 46, 9, fill=A(c, a)); tx(d, px0 + 86, yy + 28, nm, ui(26, 800), A(TXT, a), "lm"); tx(d, px0 + pw - 40, yy + 28, "now", ui(22, 600), A(SUB, a), "rm")
    if col > 0.5:
        q = back((col - 0.5) / 0.5); wv = 250; cx = px0 + pw / 2; cy = py0 + ph - 46
        rr(d, cx - wv / 2 * q, cy - 28, cx + wv / 2 * q, cy + 28, 28, fill=A(WHITE, 0.9))
        if q > 0.7: tx(d, cx, cy + 1, "5 Notifications", ui(28, 800), TXT, "mm")
    p = (150, 280); glide(d, lt, tp - 0.7, tp, (p[0] + 260, p[1] + 330), p, 0.25); ripple(d, p[0], p[1], (lt - tp) / 0.45, BLUE)
def reg_count(T0, M, E, D):
    tp = tm_count(M, E, D); SFX.extend([(T0 + 0.25 + i * 0.22, "pop") for i in range(5)] + [(T0 + tp, "tap"), (T0 + tp + 0.25, "slide"), (T0 + tp + 0.65, "ding")])

# 1: Settings > Face ID & Passcode > Allow Access When Locked > Control Center off
def tm_access(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.85, M[2] + (E[2] - M[2]) * 0.92
def demo_access(st, lt, M, E, D):
    tA, tT = tm_access(M, E, D); d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=SCR); op = eio((lt - tA - 0.12) / 0.3)
    if op < 1:
        navbar(d, "Settings")
        pos = rows(d, 140, [("Notifications", ">"), ("Sounds & Haptics", ">"), ("Focus", ">"), ("Screen Time", ">"), ("Face ID & Passcode", ">"), ("Emergency SOS", ">"), ("Privacy & Security", ">")], 92, "Face ID & Passcode", pulse(lt, 0.3, 99))
        p = (330, pos["Face ID & Passcode"][1]); glide(d, lt, tA - 0.8, tA, (p[0] + 240, p[1] + 230), p); ripple(d, p[0], p[1], (lt - tA) / 0.45, BLUE)
    if op > 0:
        v = 1 - eio((lt - tT) / 0.22); lk = cl((lt - tT - 0.3) / 0.25)
        def draw(e, g):
            navbar(e, "Face ID & Passcode", "Settings"); sect(e, 150, "ALLOW ACCESS WHEN LOCKED")
            labs = ["Notification Center", "Control Center", "Lock Screen Widgets", "Live Activities"]
            pos = rows(e, 176, [(l, "") for l in labs], 92, "Control Center", max(pulse(lt, tA + 0.5, tT + 0.4), 0))
            for l in labs: toggle(e, SW - 140, pos[l][1], v if l == "Control Center" else 1.0)
            tg = (SW - 94, pos["Control Center"][1]); glide(e, lt, tT - 0.8, tT, (tg[0] - 200, tg[1] + 300), tg, 0.25); ripple(e, tg[0], tg[1], (lt - tT) / 0.45, BLUE)
            q = back((lt - tT - 0.25) / 0.3)
            if q > 0:
                y0 = 586; rr(e, 60, y0, SW - 60, y0 + 216 * min(1, q), 34, fill=INK, outline=MINT, width=5)
                if q > 0.7:
                    sh = 7 * math.sin(lt * 30) * (1 - cl((lt - tT - 0.55) / 0.5))
                    padlock(e, 170 + sh, y0 + 132, 0.66, MINT, ICE, lift=1 - lk)
                    tx(e, 280, y0 + 82, "Control Center", ui(40, 800), WHITE, "lm"); tx(e, 280, y0 + 138, "blocked when locked", ui(34, 700), MINT, "lm")
        d = page(st, op, draw)
def reg_access(T0, M, E, D):
    tA, tT = tm_access(M, E, D); SFX.extend([(T0 + tA, "tap"), (T0 + tA + 0.12, "slide"), (T0 + tT, "switch"), (T0 + tT + 0.25, "pop"), (T0 + tT + 0.5, "lock"), (T0 + tT + 0.9, "ding")])

DEMOS = dict(clock=demo_clock, swap=demo_swap, shuffle=demo_shuffle, count=demo_count, access=demo_access)
REGS = dict(clock=reg_clock, swap=reg_swap, shuffle=reg_shuffle, count=reg_count, access=reg_access)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.0, "whoosh"))
        SFX.append((sg["t0"] + 0.28, "lock"))
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["ends"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.0, "whoosh"))
for i in range(5): SFX.append((SEGS[-1]["t0"] + 0.75 + i * 0.12, "lock"))

def synth(kind):
    rng = np.random.default_rng({"tap": 1, "tick": 2, "pop": 3, "ding": 4, "slide": 5, "switch": 7, "lock": 8, "whoosh": 10}[kind])
    if kind == "tap":
        n = int(0.06 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1180 * x) * np.exp(-x * 90) + rng.normal(0, 1, n) * np.exp(-x * 260) * 0.3) * 0.2
    if kind == "tick":
        n = int(0.04 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 2600 * x) * np.exp(-x * 190) + rng.normal(0, 1, n) * np.exp(-x * 600) * 0.3) * 0.1
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 380 + 560 * np.exp(-x * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.28
    if kind == "ding":                                                                     # glassy two-note ping
        n = int(0.8 * SR); x = np.arange(n) / SR; out = (np.sin(2 * np.pi * 1396.9 * x) + 0.4 * np.sin(2 * np.pi * 2793.8 * x)) * np.exp(-x * 8) * 0.09
        k = int(0.09 * SR); out[k:] += (np.sin(2 * np.pi * 2093 * x[:-k]) + 0.3 * np.sin(2 * np.pi * 4186 * x[:-k])) * np.exp(-x[:-k] * 8) * 0.08; return out
    if kind == "switch":
        n = int(0.09 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 620 * x) * np.exp(-x * 70) + rng.normal(0, 1, n) * np.exp(-x * 320) * 0.5) * 0.24
    if kind == "lock":                                                                     # metallic double click of a latch
        n = int(0.14 * SR); x = np.arange(n) / SR; out = np.zeros(n)
        for k0, f, g in ((0, 3100, 0.16), (int(0.055 * SR), 1900, 0.22)):
            xx = x[:n - k0]; out[k0:] += (np.sin(2 * np.pi * f * xx) * np.exp(-xx * 120) + rng.normal(0, 1, n - k0) * np.exp(-xx * 380) * 0.5) * g
        return out
    if kind == "whoosh":
        n = int(0.4 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(40) / 40, mode="same") * np.sin(np.pi * x / x[-1]) ** 2 * 1.1
    n = int(0.26 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
    nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(26) / 26, mode="same") * e * 0.8
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 100 bpm, F major (F - Dm - Bb - C). Glass plucks in a dotted pattern, airy pad, sub bass, soft shaker.
BPM = 100; beat = 60 / BPM; mus = np.zeros(N + 4 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
_rm = np.random.default_rng(21)
xs = np.arange(int(0.07 * SR)) / SR; shaker = np.diff(_rm.normal(0, 1, len(xs) + 1)) * np.exp(-xs * 70)
xk = np.arange(int(0.3 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(42 + 50 * np.exp(-xk * 24)) / SR) * np.exp(-xk * 11)
CH = [[174.61, 220.0, 261.63, 349.23], [146.83, 174.61, 220.0, 293.66], [116.54, 146.83, 174.61, 233.08], [130.81, 164.81, 196.0, 261.63]]
PAT = [(0, 3), (0.75, 2), (1.5, 1), (2.0, 3), (2.75, 2), (3.5, 0)]
xa = np.arange(int(beat * 1.6 * SR)) / SR; xp = np.arange(int(beat * 4 * SR)) / SR
def glass(f): return (np.sin(2 * np.pi * f * xa) + 0.45 * np.sin(2 * np.pi * f * 2.76 * xa) * np.exp(-xa * 16) + 0.15 * np.sin(2 * np.pi * f * 5.4 * xa) * np.exp(-xa * 30)) * np.minimum(1, xa * 800) * np.exp(-xa * 4.5)
for bar in range(int(TOT / (beat * 4)) + 1):
    t0 = bar * beat * 4; c = bar % 4
    add(t0, kick * 0.4); add(t0 + 2.5 * beat, kick * 0.28)
    for b in range(8): add(t0 + b * beat / 2, shaker * (0.05 if b % 2 else 0.028))
    for (bt, k) in PAT: add(t0 + bt * beat, glass(CH[c][k] * 2) * 0.095)
    pad = sum(np.sin(2 * np.pi * f * 2 * xp + i) for i, f in enumerate(CH[c][:3])) * np.sin(np.pi * xp / xp[-1]) ** 0.6; add(t0, pad * 0.028)
    add(t0, np.sin(2 * np.pi * CH[c][0] / 2 * xp) * np.exp(-xp * 1.4) * np.minimum(1, xp * 100) * 0.17)
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max(); mpart = mus * env * duck * 0.62; fpart = fx * 0.36
mx = np.tanh((vn + mpart + fpart) * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
sp = vabs > 0.02
def db(x): return round(20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2))))), 1)
print("voice dB", db(vn[sp]), "music under voice dB", db(mpart[sp]), "mix rms dB", db(mx), "peak", round(float(np.abs(mx).max()), 2))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H))); _bd = ImageDraw.Draw(BG)
for y in range(P(H)):
    u = y / P(H); _bd.line([(0, y), (P(W), y)], fill=lerp(NAVY, DEEP, u / 0.5) if u < 0.5 else lerp(DEEP, TEAL, ((u - 0.5) / 0.5) ** 1.3))
BG = BG.convert("RGBA")
_rs = np.random.default_rng(11); GLASS = [(float(_rs.uniform(-80, 1000)), float(_rs.uniform(0, 1900)), float(_rs.uniform(120, 260)), float(_rs.uniform(0, 6)), float(_rs.uniform(8, 22))) for _ in range(9)]
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y, sz, ph, sp_) in GLASS:                                                      # frosted tiles drifting up
        yy = (y - t * sp_) % 2100 - 150; xx = x + 26 * math.sin(t * 0.4 + ph)
        rr(d, xx, yy, xx + sz, yy + sz * 0.62, 34, fill=A(ICE, 0.055), outline=A(ICE, 0.16), width=3)
    cx, cy = 880, 1500; g = 0.5 + 0.5 * math.sin(t * 0.8)                                  # giant faint keyhole
    circ(d, cx, cy, 190, outline=A(MINT, 0.10 + 0.05 * g), width=14)
    d.polygon([(P(cx - 50), P(cy + 120)), (P(cx + 50), P(cy + 120)), (P(cx + 96), P(cy + 420)), (P(cx - 96), P(cy + 420))], outline=A(MINT, 0.12))
    im.alpha_composite(lay); return im

CAPX = 500
def captions(d, caps, lt, y=1396):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            s = chunk.upper(); fs = 84; f = hd(fs)
            while tw(s, f) > 770: fs -= 3; f = hd(fs)
            wv = tw(s, f); p = ease((lt - c0) / 0.12); x = CAPX - wv / 2; yy = y + 14 * (1 - p); hh = fs * 0.78
            rr(d, x - 34, yy - hh, x + wv + 34, yy + hh, 34, fill=A(INK, 0.86), outline=A(ICE, 0.7), width=4)
            words = s.split(" "); n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                cur = i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1); ww = tw(w, f)
                if cur: rr(d, x - 12, yy - hh * 0.78, x + ww + 12, yy + hh * 0.78, 18, fill=ICE)
                tx(d, x, yy + 2, w, f, INK if cur else WHITE, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt):
    s = "5 IPHONE LOCK SCREEN TRICKS"; f = ui(34, 900); wv = tw(s, f)
    rr(d, 60, 38, 60 + wv + 48, 100, 31, fill=MINT); tx(d, 84, 70, s, f, INK, "lm")
    for i in range(5):                                                                     # five progress bars
        done = i < 5 - it["n"]; cur = i == 5 - it["n"]; x = 640 + i * 62; v = 1.0 if done else (eio((lt - 0.2) / 0.25) if cur else 0.0)
        rr(d, x, 58, x + 50, 80, 11, fill=lerp((40, 76, 104), ICE if cur else MINT, v))
    lift = 1 - eio((lt - 0.18) / 0.14); q = back(lt / 0.3) if lt < 0.3 else 1; jig = 7 * math.sin(lt * 44) * cl((lt - 0.3) / 0.02) * (1 - cl((lt - 0.3) / 0.35))
    padlock(d, 150 + jig, 228, 0.86 * min(1.06, q), ICE, MINT, lift=lift, num=it["n"])
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(68)
        while tw(line, ft) > 650: ft = hd(int(ft.size / S) - 3)
        tx(d, 262 + (1 - q) * 70, 168 + i * 80, line, ft, A(WHITE if i == 0 else MINT, q), "lm", stroke_width=P(4), stroke_fill=A(INK, q))
    f = ui(29, 800); x = 60; y = 1196; n = len(it["path"])                                 # menu path chips
    for i, ch in enumerate(it["path"]):
        wv = tw(ch, f) + 36; last = i == n - 1
        if x + wv > 944: x = 60; y += 70
        q = back((lt - 0.4 - i * 0.16) / 0.25)
        if q > 0:
            rr(d, x, y - 29 * min(1, q), x + wv, y + 29 * min(1, q), 14, fill=MINT if last else A(INK, 0.78), outline=None if last else A(ICE, 0.9), width=0 if last else 3)
            if q > 0.6: tx(d, x + 18, y + 1, ch, f, INK if last else ICE, "lm")
        x += wv + 8
        if not last:
            if q > 0.6 and x + 24 + tw(it["path"][i + 1], f) + 36 <= 944: chev(d, x + 2, y, 11, ICE, 5)
            x += 24

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(64), fill=255)
def stage_img(sg, lt):
    st = Image.new("RGB", (P(SW), P(SH)), SCR); DEMOS[sg["it"]["kind"]](st, lt, sg["marks"], sg["ends"], sg["d"]); return st
def frame(t):
    si = next((i for i, s in enumerate(SEGS) if s["t0"] <= t < s["t0"] + s["d"]), len(SEGS) - 1)
    sg = SEGS[si]; lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 22, SX0 + SW - 4, SY0 + SH + 30), P(64), fill=(0, 6, 16, 210))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(18))))
        d = ImageDraw.Draw(L); rr(d, SX0 - 12, SY0 - 12, SX0 + SW + 12, SY0 + SH + 12, 74, fill=(14, 18, 28))
        st = stage_img(sg, lt).convert("RGBA")
        up = it["n"] != 5 and lt < 0.4
        if up:                                                                             # swipe up, like unlocking
            prev = SEGS[si - 1]; old = stage_img(prev, prev["d"] - 0.03).convert("RGBA"); u = eio(lt / 0.4)
            comp = Image.new("RGBA", st.size, (0, 0, 0, 255)); comp.paste(old, (0, -int(P(SH) * u * 0.35))); comp.paste(st, (0, int(P(SH) * (1 - u)))); st = comp
        st.putalpha(RMASK); L.alpha_composite(st, (P(SX0), P(SY0))); d = ImageDraw.Draw(L)
        if it["kind"] in ("clock", "swap"): rr(d, SX0 + SW / 2 - 84, SY0 + 16, SX0 + SW / 2 + 84, SY0 + 50, 17, fill=(8, 10, 16))
        header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        captions(d, sg["caps"], lt)
        tx(d, 60, 1506, "Illustration, not a real screen", ui(24, 600), A(ICE, 0.75), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 500, 230 + i * 138 + (1 - q) * 50, line, hd(112), A(MINT if i == 2 else WHITE, q), "mm", stroke_width=P(6), stroke_fill=A(INK, q))
        for i in range(5):                                                                 # five padlocks click shut
            tk = 0.75 + i * 0.12; v = eio((lt - tk) / 0.14); x = 180 + i * 160
            padlock(d, x, 760, 0.6, lerp((40, 76, 104), ICE, v), lerp((70, 110, 140), MINT, v), lift=1 - v, num=5 - i, numcol=lerp((120, 150, 176), INK, v))
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 500 - 320, 880, 500 + 320, 880 + 106 * min(1, q), 22, fill=MINT)
            if q > 0.6: tx(d, 500, 934, "COMMENT BELOW", hd(52), INK, "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:                                                                          # the link on a frosted card
            y0 = 1070 + (1 - q) * 40
            rr(d, 62, y0, 938, y0 + 340, 40, fill=A(ICE, 0.95 * q), outline=A(MINT, q), width=7)
            padlock(d, 846, y0 + 96, 0.5, A(INK, q), A(TEAL, q), lift=0.5 + 0.5 * math.sin(lt * 4))
            tx(d, 104, y0 + 82, "Full guide:", hd(58), A(TEAL, q), "lm")
            u1, u2 = URL.split("/", 1); f = ui(56, 900)
            while max(tw(u1, f), tw("/" + u2, f)) > 790: f = ui(int(f.size / S) - 1, 900)
            tx(d, 104, y0 + 180, u1, f, A(INK, q), "lm"); tx(d, 104, y0 + 262, "/" + u2, f, A(INK, q), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "thumb":                                       # PIL fallback only; the real thumbnail is made in Canva
        frame(SEGS[0]["t0"] + SEGS[0]["d"] - 0.6).save(f"{O}/thumb_fallback.jpg", quality=92); sys.exit()
    nf = int(TOT * FPS); NP = 4
    part = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "part" else None
    if part is None:
        procs = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "part", str(k)]) for k in range(NP)]
        for p in procs: p.wait()
        open("list.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(NP)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
        print("done", O + "/out.mp4")
    else:
        rng_ = range(nf * part // NP, nf * (part + 1) // NP)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
