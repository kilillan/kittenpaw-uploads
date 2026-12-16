import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone screenshot tricks.
# Look: "screen capture" - cobalt blue to deep indigo field, hot pink (the Markup pen) and lemon accents, white
# crop-corner brackets and dashed selection boxes drifting behind. Anton condensed headlines + DM Sans UI.
# The number sits inside a set of crop brackets on the right that snap in around it, progress is a filmstrip of
# five small screenshot thumbnails. A light generic phone screen fills the stage and every trick is acted out
# (Photos list tapped and a grid fills in, a wobbly circle is drawn and snaps perfect, Full Page tab stretches the
# capture into a long strip, a settings toggle is switched off and the small thumbnail returns, a phone back gets
# tapped twice and flashes). Captions: indigo pill, the spoken word turns lemon with a pink marker stroke under it.
# Cut: a white camera flash and the brackets snap. Music: 104 bpm plucked synth in C with claps. Shutter clicks.
# Count-down #5 -> #1, no intro (hook is spoken over the first demo). Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_screenshot"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
ANT = f"{GF}/anton/Anton-Regular.ttf"; DMS = f"{GF}/dmsans/DMSans[opsz,wght].ttf"
_fc = {}
def hd(sz):
    k = ("h", sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(ANT, int(sz * S))
    return _fc[k]
def ui(sz, wg=600):
    k = ("u", sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(DMS, int(sz * S)); vals = []
        for a in f.get_variation_axes():
            nm = str(a.get("name", b"")).lower()
            v = wg if ("weight" in nm or "wght" in nm) else 14
            vals.append(min(max(v, a["minimum"]), a["maximum"]))
        f.set_variation_by_axes(vals); _fc[k] = f
    return _fc[k]
COB = (34, 70, 240); IND = (18, 16, 84); PINK = (255, 56, 146); LEM = (255, 226, 60); WHITE = (255, 255, 255)
INK = (16, 18, 48); PAPER = (244, 246, 252); ROW = (255, 255, 255); SEP = (218, 222, 234); SUB = (120, 126, 150)
BLUE = (0, 122, 255); GREEN = (52, 199, 89); GREY = (200, 204, 214)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["FIND EVERY", "SCREENSHOT"], kind="find", path=["Photos", "Collections", "Media Types", "Screenshots"],
      sents=[("Five iPhone screenshot tricks nobody showed you.", ["5 iPhone", "screenshot tricks", "nobody", "showed you."]),
             ("Five. Lost one? Open Photos, Collections, Media Types, Screenshots.", ["Five.", "Lost one?", "Open Photos,", "Collections,", "Media Types,", "Screenshots."]),
             ("Every single one, in one place.", ["Every single one,", "in one place."])]),
 dict(n=4, title=["PERFECT", "CIRCLES"], kind="shape", path=["Screenshot", "Markup", "Draw, then pause"],
      sents=[("Four. Wobbly circles? Tap Markup and draw it in one stroke.", ["Four.", "Wobbly circles?", "Tap Markup", "and draw it", "in one stroke."]),
             ("Then pause. It snaps into a perfect shape.", ["Then pause.", "It snaps into", "a perfect shape."])]),
 dict(n=3, title=["CAPTURE THE", "WHOLE PAGE"], kind="full", path=["Safari", "Screenshot", "Full Page"],
      sents=[("Three. Screenshot a web page, then tap Full Page.", ["Three.", "Screenshot", "a web page,", "then tap", "Full Page."]),
             ("You get all of it, top to bottom.", ["You get", "all of it,", "top to bottom."])]),
 dict(n=2, title=["SMALL PREVIEW", "IS BACK"], kind="prev", path=["Settings", "General", "Screen Capture", "Full-Screen Previews"],
      sents=[("Two. Hate the giant preview? Settings, General, Screen Capture.", ["Two.", "Hate the", "giant preview?", "Settings,", "General,", "Screen Capture."]),
             ("Switch off Full-Screen Previews, and the little thumbnail returns.", ["Switch off", "Full-Screen", "Previews,", "and the little", "thumbnail returns."])]),
 dict(n=1, title=["TAP THE BACK", "TO SCREENSHOT"], kind="back", path=["Settings", "Accessibility", "Touch", "Back Tap"],
      sents=[("One, and it feels like a cheat.", ["One,", "and it feels", "like a cheat."]),
             ("Settings, Accessibility, Touch, Back Tap.", ["Settings,", "Accessibility,", "Touch,", "Back Tap."]),
             ("Set Double Tap to Screenshot, then tap the back of your phone twice.", ["Set Double Tap", "to Screenshot,", "then tap", "the back of", "your phone", "twice."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-screenshot-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.15, lang="en-us"); return trim(a.astype(np.float32))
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
TAILS = {5: 0.9, 4: 1.0, 3: 1.1, 2: 1.1, 1: 1.6}
SEGS = []
for it in ITEMS:
    a, caps, marks, ends, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.22, 0.16, TAILS[it["n"]])
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, ends=ends, d=d))
a, caps, marks, ends, d = build(OUTRO, 0.2, 0.1, 2.9); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, ends=ends, d=d))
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
def tx(d, x, y, s, f, fill, anchor="la"): d.text((P(x), P(y)), s, font=f, fill=fill, anchor=anchor)
def circ(d, x, y, r, fill=None, outline=None, width=0):
    if r <= 0: return
    d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=P(width) if width else 0)
def ln(d, pts, fill, width): d.line([(P(x), P(y)) for x, y in pts], fill=fill, width=P(width), joint="curve")
def A(c, a): return tuple(c[:3]) + (int(255 * cl(a)),)
def brackets(d, x0, y0, x1, y1, L, col, w):
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        ln(d, [(cx + sx * L, cy), (cx, cy), (cx, cy + sy * L)], col, w)
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 44 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(70 * alpha)))
    circ(d, x, y, r, fill=A((255, 255, 255), 0.55 * alpha), outline=A(PINK, alpha), width=7)
def ripple(d, x, y, p, col=PINK):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 34 + 80 * ease(p), outline=A(col, (1 - p) ** 1.5), width=7)
def glide(d, lt, t0, t1, p0, p1, hold=0.45):
    """finger glides from p0 to p1, arriving and pressing at t1."""
    if lt < t0 or lt > t1 + hold: return
    a = cl((lt - t0) / 0.15) * (1 - cl((lt - t1 - hold + 0.2) / 0.2)); u = eio((lt - t0) / max(0.05, t1 - t0))
    finger(d, mix(p0[0], p1[0], u), mix(p0[1], p1[1], u), 1.0 if t1 <= lt < t1 + 0.18 else 0.2, a)
def badge(d, cx, cy, s, q):
    if q <= 0: return
    f = ui(36, 800); wv = tw(s, f) + 114; h = 80 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 40, fill=PINK)
    if q > 0.6:
        x = cx - wv / 2 + 30; circ(d, x + 18, cy, 21, fill=WHITE); ln(d, [(x + 8, cy), (x + 16, cy + 9), (x + 30, cy - 9)], PINK, 6)
        tx(d, x + 54, cy - 1, s, f, WHITE, "lm")
def toggle(d, x, y, v):
    rr(d, x, y - 27, x + 92, y + 27, 27, fill=lerp(GREY, GREEN, v)); circ(d, x + 27 + 38 * v, y, 23, fill=WHITE)
def navbar(d, title, backlabel=None):
    d.rectangle(box(0, 0, SW, 104), fill=PAPER)
    tx(d, SW / 2, 54, title, ui(40, 800), INK, "mm")
    if backlabel: tx(d, 28, 52, "‹", ui(60, 500), BLUE, "lm"); tx(d, 60, 54, backlabel, ui(34, 600), BLUE, "lm")
    d.line(box(0, 104, SW, 104), fill=SEP, width=P(2))
def rows(d, y0, items, h=98, hi=None, hip=0.0):
    """white grouped list. items: [(label, right_text)] -> returns row centres."""
    rr(d, 28, y0, SW - 28, y0 + h * len(items), 28, fill=ROW); pos = {}
    for i, (lab, right) in enumerate(items):
        cy = y0 + h * i + h / 2; pos[lab] = (SW / 2, cy)
        if hi == lab and hip > 0.01: rr(d, 34, cy - h / 2 + 5, SW - 34, cy + h / 2 - 5, 22, fill=A(LEM, 0.85 * hip))
        if i: d.line(box(64, cy - h / 2, SW - 28, cy - h / 2), fill=SEP, width=P(2))
        tx(d, 64, cy - 1, lab, ui(38, 700 if hi == lab else 500), INK, "lm")
        if right == ">": tx(d, SW - 60, cy - 3, "›", ui(50, 500), SUB, "rm")
        elif right: tx(d, SW - 60, cy - 1, right, ui(34, 500), SUB, "rm")
    return pos

# ---------- stage (local coords 0..SW, 0..SH) ----------
SX0, SY0, SW, SH = 60, 590, 880, 750
SFX = []
def base(st, col=PAPER):
    d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=col); return d
TILES = [(255, 196, 120), (150, 214, 255), (196, 170, 255), (160, 232, 190), (255, 170, 190), (250, 236, 150)]
def mini_shot(d, x, y, w, h, k, a=1.0):
    """a tiny generic screenshot: coloured header + text bars."""
    rr(d, x, y, x + w, y + h, 12, fill=A(WHITE, a), outline=A(SEP, a), width=2)
    rr(d, x + 8, y + 8, x + w - 8, y + h * 0.36, 8, fill=A(TILES[k % 6], a))
    for j in range(3): rr(d, x + 10, y + h * (0.46 + j * 0.16), x + w * (0.86 - 0.2 * ((j + k) % 3)), y + h * (0.46 + j * 0.16) + 8, 4, fill=A(GREY, a))

# 5: Photos > Collections > Media Types > Screenshots
def tm_find(M, E, D):
    t_tap = 1.5; return t_tap   # tapped during the hook so the demo is moving inside 2 seconds
def demo_find(st, lt, M, E, D):
    t_tap = tm_find(M, E, D); d = base(st); open_ = eio((lt - t_tap - 0.15) / 0.3)
    if open_ < 1:
        navbar(d, "Collections"); tx(d, 44, 158, "Media Types", ui(44, 800), INK, "lm")
        hip = cl((lt - 0.5) / 0.3) * (0.7 + 0.3 * math.sin(lt * 8))
        pos = rows(d, 202, [("Videos", "214"), ("Selfies", "96"), ("Live Photos", "1,032"), ("Portrait", "58"), ("Screenshots", "312")], 100, "Screenshots", hip)
        px, py = pos["Screenshots"]; px = 300
        glide(d, lt, max(0.3, t_tap - 0.9), t_tap, (px + 240, py - 240), (px, py)); ripple(d, px, py, (lt - t_tap) / 0.45)
    if open_ > 0:
        g = Image.new("RGBA", st.size, (0, 0, 0, 0)); e = ImageDraw.Draw(g); e.rectangle(box(0, 0, SW, SH), fill=PAPER)
        navbar(e, "Screenshots", "Media Types")
        scr = 26 * max(0, lt - t_tap - 1.4)                                                # the album slowly scrolls
        for i in range(40):
            r_, c_ = divmod(i, 5); q = back((lt - t_tap - 0.35 - min(i, 15) * 0.045) / 0.25)
            if q <= 0: continue
            cx = 28 + c_ * 168 + 78; cy = 130 + r_ * 200 + 92 - scr; w2, h2 = 78 * min(q, 1.08), 92 * min(q, 1.08)
            if cy < -100 or cy > SH + 100: continue
            mini_shot(e, cx - w2, cy - h2, w2 * 2, h2 * 2, i)
        navbar(e, "Screenshots", "Media Types")
        off = int(P(SW) * (1 - open_)); st.paste(g.convert("RGB"), (off, 0)); d = ImageDraw.Draw(st, "RGBA")
    badge(d, SW / 2, SH - 70, "All 312 in one album", back((lt - t_tap - 1.0) / 0.3))
def reg_find(T0, M, E, D):
    t_tap = tm_find(M, E, D); SFX.extend([(T0 + t_tap, "tap"), (T0 + t_tap + 0.15, "slide")] + [(T0 + t_tap + 0.35 + i * 0.09, "tick") for i in range(8)] + [(T0 + t_tap + 1.0, "ding")])

# 4: Markup, draw in one stroke, pause -> perfect shape
def shot_canvas(d, markup_on=0.0):
    """a screenshot open in the editor: generic receipt-like page."""
    d.rectangle(box(0, 0, SW, SH), fill=(30, 32, 44))
    ln(d, [(40, 36), (68, 64)], WHITE, 5); ln(d, [(68, 36), (40, 64)], WHITE, 5); rr(d, SW - 150, 22, SW - 30, 80, 29, fill=LEM); tx(d, SW - 90, 50, "Done", ui(32, 800), INK, "mm")
    px, py, pw, ph = 150, 104, 580, 520; rr(d, px, py, px + pw, py + ph, 18, fill=WHITE)
    rr(d, px + 30, py + 28, px + 270, py + 60, 8, fill=COB); tx(d, px + 30, py + 106, "Order summary", ui(36, 800), INK, "lm")
    for i, (a_, b_) in enumerate((("Headphones", "$129"), ("Case", "$24"), ("Cable", "$19"))):
        y = py + 176 + i * 62; tx(d, px + 30, y, a_, ui(30, 500), SUB, "lm"); tx(d, px + pw - 30, y, b_, ui(30, 600), INK, "rm")
    d.line(box(px + 30, py + 352, px + pw - 30, py + 352), fill=SEP, width=P(2))
    tx(d, px + 30, py + 420, "Total", ui(40, 800), INK, "lm"); tx(d, px + pw - 40, py + 420, "$172", ui(48, 800), INK, "rm")
    # tool bar
    rr(d, 190, 650, 690, 730, 40, fill=(54, 56, 72))
    mx = 250; g = markup_on
    circ(d, mx, 690, 30, fill=lerp((54, 56, 72), PINK, g)); ln(d, [(mx - 12, 702), (mx + 10, 680)], WHITE, 6); ln(d, [(mx - 14, 704), (mx - 8, 698)], WHITE, 9)
    for i, c in enumerate(((255, 255, 255), LEM, COB, GREEN)): circ(d, 370 + i * 84, 690, 18, fill=c)
    return (px + pw - 96, py + 420), (mx, 690)
def tm_shape(M, E, D):
    t_mk = M[0] + (E[0] - M[0]) * 0.52; d0 = M[0] + (E[0] - M[0]) * 0.68; d1 = E[0] + 0.05; t_snap = M[1] + (E[1] - M[1]) * 0.45; return t_mk, d0, d1, t_snap
def demo_shape(st, lt, M, E, D):
    t_mk, d0, d1, t_snap = tm_shape(M, E, D); d = ImageDraw.Draw(st, "RGBA")
    (cx, cy), (mx, my) = shot_canvas(d, cl((lt - t_mk) / 0.15))
    glide(d, lt, t_mk - 0.5, t_mk, (mx + 200, my - 200), (mx, my), 0.3); ripple(d, mx, my, (lt - t_mk) / 0.45)
    rx, ry = 122, 62; prog = cl((lt - d0) / (d1 - d0)); sn = eio((lt - t_snap) / 0.16)
    def pt(u, wob):
        a = -2.3 + u * 2 * math.pi * 1.04
        r1 = 1 + wob * (0.13 * math.sin(a * 3 + 1) + 0.09 * math.sin(a * 5 + 2) + 0.10 * (u - 0.5))
        return (cx + rx * r1 * math.cos(a) + wob * 10 * math.sin(a * 2), cy + ry * r1 * math.sin(a) * (1 + 0.16 * wob * math.cos(a * 2)))
    if prog > 0:
        n = max(2, int(70 * prog)); pts = [pt(i / 69, 1 - sn) for i in range(n)]
        if sn >= 1: d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), outline=PINK, width=P(9))
        else: ln(d, pts, PINK, 9)
        if lt < t_snap:
            fx_, fy_ = pts[-1]; hold = prog >= 1
            if hold: d.arc(box(fx_ - 62, fy_ - 62, fx_ + 62, fy_ + 62), -90, -90 + 360 * cl((lt - d1) / max(0.1, t_snap - d1)), fill=LEM, width=P(8))
            finger(d, fx_, fy_, 1.0, 1.0)
        elif lt < t_snap + 0.4:
            fx_, fy_ = pt(1, 0); finger(d, fx_ + 60 * eio((lt - t_snap) / 0.4), fy_ + 80 * eio((lt - t_snap) / 0.4), 0.2, 1 - cl((lt - t_snap) / 0.4))
        if 0 < lt - t_snap < 0.5: d.ellipse(box(cx - rx - 40 * ease((lt - t_snap) / 0.5), cy - ry - 40 * ease((lt - t_snap) / 0.5), cx + rx + 40 * ease((lt - t_snap) / 0.5), cy + ry + 40 * ease((lt - t_snap) / 0.5)), outline=A(LEM, 1 - (lt - t_snap) / 0.5), width=P(6))
    badge(d, 330, 600, "Pause = perfect shape", back((lt - t_snap - 0.25) / 0.3))
def reg_shape(T0, M, E, D):
    t_mk, d0, d1, t_snap = tm_shape(M, E, D); SFX.extend([(T0 + t_mk, "tap"), (T0 + d0, "scribble"), (T0 + t_snap, "pop"), (T0 + t_snap + 0.25, "ding")])

# 3: Full Page
def webpage(e, w, h, scale=1.0):
    """generic article page drawn into (0,0,w,h) px-space units of the helper functions."""
    e.rectangle(box(0, 0, w, h), fill=WHITE)
    rr(e, 0, 0, w, 150 * scale, 0, fill=(255, 208, 120)); circ(e, w * 0.78, 80 * scale, 44 * scale, fill=(255, 150, 90))
    y = 180 * scale
    for blk in range(int(h / (300 * scale)) + 1):
        rr(e, 30 * scale, y, w * 0.8, y + 30 * scale, 8, fill=INK); y += 56 * scale
        for j in range(4): rr(e, 30 * scale, y, w * (0.92 - 0.13 * ((j + blk) % 3)), y + 14 * scale, 6, fill=GREY); y += 34 * scale
        rr(e, 30 * scale, y, w - 30 * scale, y + 110 * scale, 14, fill=TILES[(blk + 1) % 6]); y += 140 * scale
def tm_full(M, E, D):
    t_shot = M[0] + (E[0] - M[0]) * 0.22; t_tap = M[0] + (E[0] - M[0]) * 0.86; return t_shot, t_tap
def demo_full(st, lt, M, E, D):
    t_shot, t_tap = tm_full(M, E, D); d = ImageDraw.Draw(st, "RGBA")
    ed = eio((lt - t_shot - 0.1) / 0.3); fp = eio((lt - t_tap - 0.1) / 0.5)
    if ed <= 0:                                                                            # Safari showing the page
        webpage(d, SW, SH); rr(d, 60, SH - 96, SW - 60, SH - 26, 35, fill=(236, 238, 244)); tx(d, SW / 2, SH - 61, "example.com", ui(32, 600), SUB, "mm")
        return
    d.rectangle(box(0, 0, SW, SH), fill=(30, 32, 44))
    ln(d, [(40, 36), (68, 64)], WHITE, 5); ln(d, [(68, 36), (40, 64)], WHITE, 5); rr(d, SW - 150, 22, SW - 30, 80, 29, fill=LEM); tx(d, SW - 90, 50, "Done", ui(32, 800), INK, "mm")
    # segmented control Screen | Full Page
    sx0, sx1, sy = 230, 650, 50; rr(d, sx0, sy - 34, sx1, sy + 34, 34, fill=(60, 62, 80))
    kx = mix(sx0 + 4, (sx0 + sx1) / 2, fp); rr(d, kx, sy - 30, kx + (sx1 - sx0) / 2 - 4, sy + 30, 30, fill=WHITE)
    tx(d, (sx0 * 3 + sx1) / 4, sy - 1, "Screen", ui(32, 700), lerp(INK, WHITE, fp), "mm"); tx(d, (sx0 + sx1 * 3) / 4, sy - 1, "Full Page", ui(32, 700), lerp(WHITE, INK, fp), "mm")
    g = 0.5 + 0.5 * math.sin(lt * 9)
    if lt < t_tap and lt > t_shot + 0.5: rr(d, (sx0 + sx1) / 2 - 2, sy - 40, sx1 + 6, sy + 40, 40, outline=A(PINK, 0.5 + 0.5 * g), width=6)
    # the capture: a screen-sized card that becomes a tall narrow strip
    cw = mix(380, 196, fp); ch = mix(560, 610, fp); cx = SW / 2 - 40 * fp; cy0 = 112
    pg = Image.new("RGB", (P(cw), P(ch)), WHITE); e = ImageDraw.Draw(pg)
    sc = cw / SW; ph = mix(SH, SH * 3.4, fp)
    full = Image.new("RGB", (P(SW * sc), P(ph * sc)), WHITE); webpage(ImageDraw.Draw(full), SW * sc, ph * sc, sc)
    pg.paste(full.resize((P(cw), max(1, int(full.size[1] * P(cw) / full.size[0])))) if fp < 1 else full.resize((P(cw), P(ch))), (0, 0))
    st.paste(pg, (P(cx - cw / 2), P(cy0))); d = ImageDraw.Draw(st, "RGBA")
    rr(d, cx - cw / 2 - 3, cy0 - 3, cx + cw / 2 + 3, cy0 + ch + 3, 6, outline=WHITE, width=3)
    if fp > 0.5:                                                                           # scroll strip on the right with a moving window
        a = (fp - 0.5) * 2; x = cx + cw / 2 + 70; rr(d, x, cy0, x + 84, cy0 + ch, 10, fill=A((60, 62, 80), a))
        wy = cy0 + (ch - 150) * (0.5 + 0.5 * math.sin((lt - t_tap) * 1.6 - 1.57)); rr(d, x - 6, wy, x + 90, wy + 150, 12, outline=A(LEM, a), width=6)
    if 0 < lt - t_shot < 0.3: d.rectangle(box(0, 0, SW, SH), fill=A(WHITE, 1 - (lt - t_shot) / 0.3))
    tp = ((sx0 + sx1 * 3) / 4, sy); glide(d, lt, t_tap - 0.7, t_tap, (tp[0] + 60, tp[1] + 300), tp); ripple(d, tp[0], tp[1], (lt - t_tap) / 0.45)
    badge(d, 300, 660, "Whole page, one capture", back((lt - t_tap - 0.7) / 0.3))
def reg_full(T0, M, E, D):
    t_shot, t_tap = tm_full(M, E, D); SFX.extend([(T0 + t_shot, "shutter"), (T0 + t_tap, "tap"), (T0 + t_tap + 0.12, "slide"), (T0 + t_tap + 0.7, "ding")])

# 2: Settings > General > Screen Capture > Full-Screen Previews off
def tm_prev(M, E, D):
    t_tap = M[1] + (E[1] - M[1]) * 0.36; t_shot = M[1] + (E[1] - M[1]) * 0.66; return t_tap, t_shot
def demo_prev(st, lt, M, E, D):
    t_tap, t_shot = tm_prev(M, E, D); d = base(st); navbar(d, "Screen Capture", "General")
    v = 1 - eio((lt - t_tap) / 0.22); hip = cl((lt - 0.4) / 0.3) * (1 - cl((lt - t_tap - 0.4) / 0.3)) * (0.7 + 0.3 * math.sin(lt * 8))
    pos = rows(d, 136, [("Full-Screen Previews", ""), ("Automatic Visual Look Up", ""), ("CarPlay Screenshots", "")], 100, "Full-Screen Previews", hip)
    for lab, val in (("Full-Screen Previews", v), ("Automatic Visual Look Up", 1.0), ("CarPlay Screenshots", 0.0)): toggle(d, SW - 150, pos[lab][1], val)
    tgx, tgy = SW - 104, pos["Full-Screen Previews"][1]
    glide(d, lt, t_tap - 0.8, t_tap, (tgx - 160, tgy + 320), (tgx, tgy)); ripple(d, tgx, tgy, (lt - t_tap) / 0.45)
    # two mini phones: before (giant preview) and after (small thumbnail)
    for k, (cx, lab) in enumerate(((250, "ON"), (630, "OFF"))):
        on = k == 1; act = cl((lt - t_tap) / 0.3) if on else 1 - cl((lt - t_tap) / 0.3) * 0.6
        x0, y0, w, h = cx - 92, 470, 184, 258
        rr(d, x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8, 30, fill=A(INK, 0.35 + 0.65 * act)); rr(d, x0, y0, x0 + w, y0 + h, 22, fill=lerp(PAPER, (170, 200, 255), act))
        if not on: mini_shot(d, x0 + 22, y0 + 26, w - 44, h - 70, 1, 0.5 + 0.5 * act)
        else:
            q = back((lt - t_shot) / 0.3) if lt > t_shot else 0
            for j in range(4): rr(d, x0 + 18, y0 + 30 + j * 34, x0 + w - 18 - 30 * (j % 2), y0 + 44 + j * 34, 6, fill=A(WHITE, 0.8))
            if q > 0: mini_shot(d, x0 + 12, y0 + h - 12 - 96 * min(q, 1.1), 62 * min(q, 1.1), 96 * min(q, 1.1), 3)
            if 0 < lt - t_shot < 0.25: rr(d, x0, y0, x0 + w, y0 + h, 22, fill=A(WHITE, 1 - (lt - t_shot) / 0.25))
        tx(d, cx, y0 - 34, lab, ui(30, 800), lerp(SUB, PINK if on else INK, act), "mm")
    tx(d, 440, 600, "›", ui(90, 700), A(PINK, cl((lt - t_tap) / 0.3)), "mm")
def reg_prev(T0, M, E, D):
    t_tap, t_shot = tm_prev(M, E, D); SFX.extend([(T0 + t_tap, "switch"), (T0 + t_shot, "shutter"), (T0 + t_shot + 0.3, "ding")])

# 1: Settings > Accessibility > Touch > Back Tap > Double Tap > Screenshot
def tm_back(M, E, D):
    t_dt = M[1] + (E[1] - M[1]) * 0.9; t_pick = M[2] + (E[2] - M[2]) * 0.3; t_view = M[2] + (E[2] - M[2]) * 0.5
    k1 = M[2] + (E[2] - M[2]) * 0.86; k2 = k1 + 0.24; return t_dt, t_pick, t_view, k1, k2
def demo_back(st, lt, M, E, D):
    t_dt, t_pick, t_view, k1, k2 = tm_back(M, E, D); d = base(st)
    pg = eio((lt - t_dt - 0.1) / 0.28); vw = eio((lt - t_view) / 0.3)
    if vw < 1:
        if pg < 1:
            navbar(d, "Back Tap", "Touch"); hip = cl((lt - 0.4) / 0.3) * (0.7 + 0.3 * math.sin(lt * 8))
            pos = rows(d, 150, [("Double Tap", "None"), ("Triple Tap", "None")], 104, "Double Tap", hip)
            p = (360, pos["Double Tap"][1]); glide(d, lt, t_dt - 0.8, t_dt, (p[0] + 200, p[1] + 300), p); ripple(d, p[0], p[1], (lt - t_dt) / 0.45)
        if pg > 0:
            g = Image.new("RGBA", st.size, (0, 0, 0, 0)); e = ImageDraw.Draw(g); e.rectangle(box(0, 0, SW, SH), fill=PAPER)
            navbar(e, "Double Tap", "Back Tap"); ck = cl((lt - t_pick) / 0.15)
            pos = rows(e, 136, [("None", ""), ("Camera", ""), ("Flashlight", ""), ("Mute", ""), ("Screenshot", ""), ("Shake", "")], 96, "Screenshot", ck)
            cyk = pos["None"][1] if ck < 0.5 else pos["Screenshot"][1]
            ln(e, [(SW - 100, cyk), (SW - 88, cyk + 12), (SW - 64, cyk - 14)], BLUE, 6)
            p = (330, pos["Screenshot"][1]); glide(e, lt, t_pick - 0.6, t_pick, (p[0] + 200, p[1] - 260), p, 0.3); ripple(e, p[0], p[1], (lt - t_pick) / 0.45)
            off = int(P(SW) * (1 - pg)); st.paste(g.convert("RGB"), (off, 0)); d = ImageDraw.Draw(st, "RGBA")
    if vw > 0:                                                                             # the back of a phone, tapped twice
        g = Image.new("RGBA", st.size, (0, 0, 0, 0)); e = ImageDraw.Draw(g); e.rectangle(box(0, 0, SW, SH), fill=(26, 24, 96))
        bump = sum(1 - cl(abs(lt - k - 0.05) / 0.1) for k in (k1, k2)); cx, cy = SW / 2, SH / 2 + 6 * bump
        x0, y0, x1, y1 = cx - 170, 60, cx + 170, 700
        rr(e, x0 - 8, y0 - 8 + 6 * bump, x1 + 8, y1 + 8 + 6 * bump, 60, fill=(12, 12, 40)); rr(e, x0, y0 + 6 * bump, x1, y1 + 6 * bump, 54, fill=(214, 220, 240))
        rr(e, x0 + 24, y0 + 28 + 6 * bump, x0 + 164, y0 + 168 + 6 * bump, 36, fill=(190, 198, 222))
        for (ox, oy) in ((62, 66), (126, 66), (62, 130)): circ(e, x0 + ox, y0 + oy + 6 * bump, 26, fill=(40, 44, 70)); circ(e, x0 + ox, y0 + oy + 6 * bump, 12, fill=(90, 110, 180))
        tp = (cx + 10, 430)
        for i, k in enumerate((k1, k2)):
            ripple(e, tp[0], tp[1], (lt - k) / 0.5, PINK)
            if lt >= k: tx(e, x1 + 90, 300 + i * 110, "TAP", hd(80), A(LEM, back((lt - k) / 0.2)), "mm")
        if k1 - 0.6 <= lt <= k2 + 0.5:
            a = cl((lt - (k1 - 0.6)) / 0.15) * (1 - cl((lt - k2 - 0.3) / 0.2)); pr = max(1 - cl(abs(lt - k - 0.05) / 0.1) for k in (k1, k2))
            u = eio((lt - (k1 - 0.6)) / 0.55); finger(e, mix(tp[0] + 150, tp[0], u), mix(tp[1] + 200, tp[1], u), pr, a)
        fl = lt - k2 - 0.12
        if 0 < fl < 0.35: e.rectangle(box(0, 0, SW, SH), fill=A(WHITE, 1 - fl / 0.35))
        badge(e, SW / 2 - 120, 100, "Screenshot taken", back((lt - k2 - 0.3) / 0.3)) if lt > k2 + 0.3 else None
        st.paste(Image.blend(st, g.convert("RGB"), vw), (0, 0))
def reg_back(T0, M, E, D):
    t_dt, t_pick, t_view, k1, k2 = tm_back(M, E, D)
    SFX.extend([(T0 + t_dt, "tap"), (T0 + t_dt + 0.1, "slide"), (T0 + t_pick, "tap"), (T0 + k1, "knock"), (T0 + k2, "knock"), (T0 + k2 + 0.12, "shutter"), (T0 + k2 + 0.35, "ding")])

DEMOS = dict(find=demo_find, shape=demo_shape, full=demo_full, prev=demo_prev, back=demo_back)
REGS = dict(find=reg_find, shape=reg_shape, full=reg_full, prev=reg_prev, back=reg_back)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.0, "shutter"))
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["ends"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.0, "shutter"))
for i in range(5): SFX.append((SEGS[-1]["t0"] + 0.75 + i * 0.1, "tick"))

def synth(kind):
    rng = np.random.default_rng({"tap": 1, "tick": 2, "pop": 3, "ding": 4, "slide": 5, "shutter": 6, "switch": 7, "knock": 8, "scribble": 9}[kind])
    if kind == "tap":
        n = int(0.06 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1100 * x) * np.exp(-x * 90) + rng.normal(0, 1, n) * np.exp(-x * 260) * 0.3) * 0.2
    if kind == "tick":
        n = int(0.04 * SR); x = np.arange(n) / SR; return (rng.normal(0, 1, n) * np.exp(-x * 300) * 0.4 + np.sin(2 * np.pi * 1700 * x) * np.exp(-x * 130)) * 0.10
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 380 + 520 * np.exp(-x * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.3
    if kind == "ding":
        n = int(0.6 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * 1046.5 * x) * np.exp(-x * 10); b = np.zeros(n); k = int(0.08 * SR)
        b[k:] = (np.sin(2 * np.pi * 1568 * x[:n - k]) + 0.4 * np.sin(2 * np.pi * 3136 * x[:n - k])) * np.exp(-x[:n - k] * 9); return (a + b) * 0.13
    if kind == "shutter":                                                                  # two short noise clicks
        n = int(0.16 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); nz = nz - np.convolve(nz, np.ones(6) / 6, mode="same")
        e = np.exp(-x * 120) + 0.8 * np.exp(-np.maximum(0, x - 0.07) * 110) * (x > 0.07); return nz * e * 0.26 + np.sin(2 * np.pi * 240 * x) * np.exp(-x * 60) * 0.12
    if kind == "switch":
        n = int(0.09 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 620 * x) * np.exp(-x * 70) + rng.normal(0, 1, n) * np.exp(-x * 320) * 0.5) * 0.24
    if kind == "knock":
        n = int(0.14 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(150 + 120 * np.exp(-x * 50)) / SR) * np.exp(-x * 34) + rng.normal(0, 1, n) * np.exp(-x * 400) * 0.25) * 0.42
    if kind == "scribble":
        n = int(0.9 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(8) / 8, mode="same") - np.convolve(nz, np.ones(60) / 60, mode="same")
        return nz * np.sin(np.pi * x / x[-1]) ** 0.6 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * x)) * 0.32
    n = int(0.26 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
    nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(26) / 26, mode="same") * e * 0.8
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 104 bpm, C major (C - Am - F - G), plucked saw-ish synth on a syncopated pattern, sub bass, kick, clap on 2 and 4
BPM = 104; beat = 60 / BPM; mus = np.zeros(N + 3 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.22 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-xk * 30)) / SR) * np.exp(-xk * 15)
xc = np.arange(int(0.12 * SR)) / SR; _n = np.random.default_rng(41).normal(0, 1, len(xc)); clap = (_n - np.convolve(_n, np.ones(10) / 10, mode="same")) * (np.exp(-xc * 60) + 0.6 * np.exp(-np.abs(xc - 0.012) * 300))
CH = [[261.63, 329.63, 392.0, 523.25], [220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 293.66, 392.0]]
BS = [65.41, 55.0, 43.65, 49.0]; PAT = [(0.0, 0), (0.75, 2), (1.5, 1), (2.0, 3), (2.75, 2), (3.5, 1)]
xa = np.arange(int(beat * 0.7 * SR)) / SR; xb = np.arange(int(beat * 1.6 * SR)) / SR
def pl(f):
    w = sum(np.sin(2 * np.pi * f * h * xa) / h for h in (1, 2, 3, 4))
    return w * np.minimum(1, xa * 500) * np.exp(-xa * 11)
for bar in range(int(TOT / (beat * 4)) + 1):
    t0 = bar * beat * 4; c = bar % 4
    for b in range(4):
        add(t0 + b * beat, kick * (0.5 if b % 2 == 0 else 0.22))
        if b % 2 == 1: add(t0 + b * beat, clap * 0.16)
    for (off, k) in PAT: add(t0 + off * beat, pl(CH[c][k] * 2) * 0.12)
    for off in (0.0, 2.5): add(t0 + off * beat, np.sin(2 * np.pi * BS[c] * 2 * xb) * np.exp(-xb * 3.2) * np.minimum(1, xb * 200) * 0.26)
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
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(COB, IND, (y / P(H)) ** 0.8))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(7):                                                                     # drifting crop frames
        w = 200 + (k % 3) * 110; h = w * (1.5 if k % 2 else 0.7); x = (k * 311 + 40 + 30 * math.sin(t * 0.3 + k)) % 1000; y = ((k * 397 + t * (14 + k * 4)) % 2200) - 200
        brackets(d, x, y, x + w, y + h, 44, A(WHITE if k % 3 else LEM, 0.13), 6)
    for k in range(3):                                                                     # dashed selection boxes
        x0 = 620 + 70 * math.sin(t * 0.22 + k * 2.1); y0 = 150 + k * 620 + 40 * math.cos(t * 0.27 + k); w, h = 300, 190; ph = (t * 40) % 44
        for i in range(-1, int(w / 44) + 1):
            xa_ = max(x0, x0 + i * 44 + ph); xb_ = min(x0 + w, x0 + i * 44 + ph + 24)
            if xb_ > xa_: ln(d, [(xa_, y0), (xb_, y0)], A(PINK, 0.22), 5); ln(d, [(xa_, y0 + h), (xb_, y0 + h)], A(PINK, 0.22), 5)
    im.alpha_composite(lay); return im

CAPX = 500
def captions(d, caps, lt, y=1424):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = hd(84); s = chunk.upper(); wv = tw(s, f)
            while wv > 790: f = hd(int(f.size / S) - 3); wv = tw(s, f)
            x0 = CAPX - wv / 2; sc = 0.94 + 0.06 * ease(p)
            rr(d, x0 - 38, y - 66 * sc, x0 + wv + 38, y + 66 * sc, 22, fill=IND, outline=WHITE, width=4)
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                cur = i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1); ww = tw(w, f)
                if cur: rr(d, x - 4, y + 40, x + ww + 4, y + 52, 6, fill=PINK)
                tx(d, x, y - 4, w, f, LEM if cur else WHITE, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt):
    s = "5 IPHONE SCREENSHOT TRICKS"; f = ui(36, 800); wv = tw(s, f)
    rr(d, 60, 80, 60 + wv + 52, 150, 16, fill=WHITE); tx(d, 86, 114, s, f, COB, "lm")
    for i in range(5):                                                                     # filmstrip of five thumbnails
        done = i < 5 - it["n"]; cur = i == 5 - it["n"]; x = 60 + i * 66; y = 180; v = 1.0 if done else (eio((lt - 0.2) / 0.25) if cur else 0.0)
        rr(d, x, y, x + 52, y + 68, 10, fill=lerp((60, 80, 200), LEM if cur else PINK, v)); tx(d, x + 26, y + 33, str(5 - i), ui(28, 800), lerp((170, 185, 255), INK if cur else WHITE, v), "mm")
    # number inside crop brackets, right side
    cx, cy = 820, 300; q = back(lt / 0.32) if lt < 0.32 else 1; hw = 108 + 60 * (1 - min(1, q));
    rr(d, cx - 96, cy - 116, cx + 96, cy + 116, 20, fill=A(PINK, min(1, q)))
    tx(d, cx, cy - 4, str(it["n"]), hd(190), A(WHITE, min(1, q)), "mm")
    brackets(d, cx - hw, cy - hw - 20, cx + hw, cy + hw + 20, 40, LEM, 9)
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(92)
        while tw(line, ft) > 620: ft = hd(int(ft.size / S) - 3)
        tx(d, 60 - (1 - q) * 70, 322 + i * 104, line, ft, A(WHITE if i == 0 else LEM, q), "lm")
    fs = 33
    def total(fs_): return sum(tw(c, ui(fs_, 700)) + 36 for c in it["path"]) + 30 * (len(it["path"]) - 1)
    while total(fs) > 884 and fs > 20: fs -= 1
    x = 60; y = 520; n = len(it["path"]); f = ui(fs, 700)
    for i, ch in enumerate(it["path"]):
        q = back((lt - 0.4 - i * 0.16) / 0.25)
        if q <= 0: continue
        wv = tw(ch, f) + 36; last = i == n - 1
        rr(d, x, y - 31 * min(1, q), x + wv, y + 31 * min(1, q), 12, fill=LEM if last else (255, 255, 255, 46), outline=None if last else WHITE, width=0 if last else 3)
        if q > 0.6: tx(d, x + 18, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 4
        if not last and q > 0.6: tx(d, x + 2, y - 3, "›", ui(40, 800), A(WHITE, 0.9), "lm"); x += 22

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(40), fill=255)
def stage_img(sg, lt):
    st = Image.new("RGB", (P(SW), P(SH)), PAPER); DEMOS[sg["it"]["kind"]](st, lt, sg["marks"], sg["ends"], sg["d"]); return st
def frame(t):
    si = next((i for i, s in enumerate(SEGS) if s["t0"] <= t < s["t0"] + s["d"]), len(SEGS) - 1)
    sg = SEGS[si]; lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        st = stage_img(sg, lt).convert("RGBA"); st.putalpha(RMASK)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 22, SX0 + SW - 4, SY0 + SH + 28), P(40), fill=(0, 0, 40, 190))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(16)))); L.alpha_composite(st, (P(SX0), P(SY0)))
        d = ImageDraw.Draw(L); rr(d, SX0 - 4, SY0 - 4, SX0 + SW + 4, SY0 + SH + 4, 44, outline=WHITE, width=5)
        if it["n"] != 5 and lt < 0.4:                                                      # camera flash + brackets snapping in
            g = lt / 0.4; rr(d, SX0, SY0, SX0 + SW, SY0 + SH, 40, fill=A(WHITE, (1 - g) ** 1.5))
            e = 60 * (1 - ease(g)); brackets(d, SX0 - 26 - e, SY0 - 26 - e, SX0 + SW + 26 + e, SY0 + SH + 26 + e, 70, A(LEM, 1 - g), 10)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1520, "Illustration, not a real screen", ui(25, 600), A(WHITE, 0.6), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 500, 300 + i * 160 + (1 - q) * 50, line, hd(150), A(LEM if i == 2 else WHITE, q), "mm")
        for i in range(5):                                                                 # five thumbnails flip on
            tk = 0.75 + i * 0.1; v = eio((lt - tk) / 0.2); x = 120 + i * 160; y = 760
            rr(d, x, y, x + 120, y + 150, 18, fill=lerp((60, 80, 200), PINK, v)); tx(d, x + 60, y + 72, str(5 - i), hd(84), lerp((170, 185, 255), WHITE, v), "mm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 500 - 330, 960, 500 + 330, 960 + 112 * min(1, q), 20, fill=WHITE)
            if q > 0.6: tx(d, 500, 1014, "COMMENT BELOW", hd(64), COB, "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:                                                                          # the link inside a crop selection
            y0 = 1150 + (1 - q) * 40
            rr(d, 70, y0, 930, y0 + 320, 18, fill=A(IND, q)); brackets(d, 56, y0 - 14, 944, y0 + 334, 56, A(LEM, q), 9)
            tx(d, 104, y0 + 72, "Full guide:", hd(64), A(LEM, q), "lm")
            u1, u2 = URL.split("/", 1); f = ui(60, 700)
            while max(tw(u1, f), tw("/" + u2, f)) > 790: f = ui(int(f.size / S) - 1, 700)
            tx(d, 104, y0 + 168, u1, f, A(WHITE, q), "lm"); tx(d, 104, y0 + 250, "/" + u2, f, A(WHITE, q), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "thumb":                                       # PIL fallback only; the real thumbnail is made in Canva
        frame(SEGS[4]["t0"] + SEGS[4]["d"] - 0.6).save(f"{O}/thumb_fallback.jpg", quality=92); sys.exit()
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
