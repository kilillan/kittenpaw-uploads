import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone Home Screen tricks. Look: deep teal field, mint numerals in a round badge, peach finger marker,
# Archivo Black headlines + Fira Sans UI. A wallpaper-style home screen mockup fills the stage and each trick is acted out
# (long press, menus, page circles, widget sizes, radio rows, tinted icons). Spoken-word captions, click/pop sfx, slow lo-fi loop.
B = "/home/claude/tts"; O = f"{B}/top5_homescreen"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
ARB = f"{GF}/archivoblack/ArchivoBlack-Regular.ttf"
FIR = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}
_fc = {}
def an(sz):
    k = ("a", sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(ARB, int(sz * S))
    return _fc[k]
def dm(sz, wg=700):
    k = ("d", sz, wg)
    if k not in _fc:
        w = min(FIR, key=lambda x: abs(x - wg)); _fc[k] = ImageFont.truetype(f"{GF}/firasans/FiraSans-{FIR[w]}.ttf", int(sz * S))
    return _fc[k]
TEAL = (8, 50, 62); TEAL2 = (3, 19, 30); MINT = (112, 238, 190); PEACH = (255, 150, 100); WHITE = (255, 255, 255)
INK = (8, 22, 30); PAPER = (238, 244, 246); GREY = (110, 126, 136); SEP = (214, 224, 228); GREEN = (48, 200, 110); RED = (236, 80, 80)
WP1 = (58, 84, 196); WP2 = (178, 96, 172)
ICOLS = [(255, 120, 96), (255, 190, 70), (96, 200, 150), (80, 170, 240), (170, 120, 240), (240, 110, 170), (70, 190, 200), (250, 150, 80),
         (120, 190, 90), (90, 120, 240), (240, 90, 110), (60, 180, 170), (230, 170, 60), (150, 110, 230), (80, 160, 230), (255, 130, 110)]

# ---------- script ----------
ITEMS = [
 dict(n=5, pos=0, title=["REMOVE,", "DON'T DELETE"], kind="remove", path=["Hold the app", "Remove App", "Remove from Home Screen"],
      sents=[("Five. Stop deleting apps you only want off your Home Screen.", ["Five.", "Stop deleting apps", "you only want off", "your Home Screen."]),
             ("Touch and hold the app, tap Remove App, then Remove from Home Screen. It stays in your App Library.", ["Hold the app,", "tap Remove App,", "then Remove from", "Home Screen.", "It stays in your", "App Library."])]),
 dict(n=4, pos=1, title=["HIDE WHOLE", "PAGES"], kind="pages", path=["Hold empty area", "Page dots", "Tap the circle", "Done"],
      sents=[("Four. Too many pages of apps?", ["Four.", "Too many pages", "of apps?"]),
             ("Hold an empty spot, tap the dots, then tap the circle under a page to hide it.", ["Hold an empty spot,", "tap the dots,", "tap the circle", "under a page", "to hide it."])]),
 dict(n=3, pos=2, title=["RESIZE A", "WIDGET"], kind="widget", path=["Hold the widget", "Choose a size"],
      sents=[("Three. Widgets come in more than one size.", ["Three.", "Widgets come in", "more than one size."]),
             ("Touch and hold a widget, choose a size, and it snaps to fit. Not every app offers every size.", ["Hold a widget,", "choose a size,", "and it snaps to fit.", "Not every app", "offers every size."])]),
 dict(n=2, pos=3, title=["NEW APPS", "STAY HIDDEN"], kind="newapps", path=["Settings", "Home Screen & App Library", "App Library Only"],
      sents=[("Two. Keep new downloads off your Home Screen.", ["Two.", "Keep new downloads", "off your Home Screen."]),
             ("Settings, Home Screen and App Library, then pick App Library Only.", ["Settings,", "Home Screen & App Library,", "pick App Library Only."])]),
 dict(n=1, pos=4, title=["PAINT EVERY", "ICON ONE COLOR"], kind="tinted", path=["Hold empty area", "Edit", "Customize", "Tinted"],
      sents=[("And number one. Paint every icon the same color.", ["Number one.", "Paint every icon", "the same color."]),
             ("Hold an empty spot, tap Edit, then Customize, and choose Tinted.", ["Hold an empty spot,", "tap Edit,", "then Customize,", "choose Tinted."])]),
]
HOOK = [("Five iPhone Home Screen tricks most people never use.", ["5 iPhone", "Home Screen tricks", "most people", "never use."])]
OUTRO = [("So, which one surprised you? Tell me in the comments.", ["Which one", "surprised you?", "Tell me in", "the comments."])]
URL = "kittenpawtutorials.com/en/iphone-home-screen-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="am_michael", speed=1.3, lang="en-us"); return trim(a.astype(np.float32))
def build(sents, lead, gap, tail):
    parts = [np.zeros(int(lead * SR), dtype=np.float32)]; caps = []; marks = []; t = lead
    for i, (tts, chunks) in enumerate(sents):
        a = say(tts); d = len(a) / SR; marks.append(t)
        wts = [len(c.replace(" ", "")) + 2.5 * sum(c.count(p) for p in ".,?") + 1 for c in chunks]; tot = sum(wts); c0 = t
        for c, w in zip(chunks, wts):
            c1 = c0 + d * w / tot; caps.append((c0, c1, c)); c0 = c1
        parts.append(a); t += d
        g = gap if i < len(sents) - 1 else tail
        parts.append(np.zeros(int(g * SR), dtype=np.float32)); t += g
    return np.concatenate(parts), caps, marks, t
SEGS = []
a, caps, marks, d = build(HOOK, 0.05, 0.1, 0.25); SEGS.append(dict(kind="hook", a=a, caps=caps, marks=marks, d=d))
for it in ITEMS:
    a, caps, marks, d = build(it["sents"], 0.2, 0.12, 0.45 if it["n"] > 1 else 0.8)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.2, 0.1, 2.4); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2))
SFX = []

# ---------- helpers ----------
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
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
def circ(d, x, y, r, fill=None, outline=None, width=0): d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=P(width) if width else 0)
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 50 - 9 * press
    circ(d, x, y + 6, r + 4, fill=(3, 19, 30, int(70 * alpha)))
    circ(d, x, y, r, fill=PEACH + (int(220 * alpha),), outline=WHITE + (int(255 * alpha),), width=6)
def ripple(d, x, y, p, col=MINT):
    if p <= 0 or p >= 1: return
    for k in (0, 0.28):
        q = p - k
        if 0 < q < 1: circ(d, x, y, 40 + 95 * ease(q), outline=col + (int(255 * (1 - q) ** 1.5),), width=7)

# ---------- stage ----------
SX0, SY0, SX1, SY1 = 60, 600, 960, 1380
MASK = Image.new("L", (P(W), P(H)), 0); ImageDraw.Draw(MASK).rounded_rectangle(box(SX0, SY0, SX1, SY1), P(54), fill=255)
ISZ = 128; GX0 = SX0 + 82; GSTEP_X = 224 - 0; GY0 = SY0 + 64; GSTEP_Y = 168
def cellpos(r, c): return (GX0 + c * (ISZ + 62), GY0 + r * GSTEP_Y)
def wallpaper(d):
    for i in range(0, SY1 - SY0, 6):
        q = i / (SY1 - SY0); d.rectangle(box(SX0, SY0 + i, SX1, SY0 + i + 6), fill=lerp(WP1, WP2, q))
def glyph(d, cx, cy, k, col, sz=44):
    m = k % 4
    if m == 0: circ(d, cx, cy, sz * .55, fill=col)
    elif m == 1: rr(d, cx - sz * .5, cy - sz * .5, cx + sz * .5, cy + sz * .5, 10, fill=col)
    elif m == 2: d.polygon([(P(cx), P(cy - sz * .6)), (P(cx + sz * .6), P(cy + sz * .45)), (P(cx - sz * .6), P(cy + sz * .45))], fill=col)
    else:
        for j in range(3): rr(d, cx - sz * .55, cy - sz * .5 + j * sz * .42, cx + sz * .55, cy - sz * .5 + j * sz * .42 + sz * .22, 5, fill=col)
def icon(d, x, y, k, tint=0.0, tcol=MINT, scale=1.0, alpha=255, dy=0):
    c = ICOLS[k % len(ICOLS)]; s = ISZ * scale; cx, cy = x + ISZ / 2, y + ISZ / 2 + dy
    base = lerp(c, (24, 42, 50), tint); g = lerp(WHITE, tcol, tint)
    rr(d, cx - s / 2, cy - s / 2 + 5, cx + s / 2, cy + s / 2 + 5, 30 * scale, fill=(20, 20, 60, int(alpha * .35)))
    rr(d, cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2, 30 * scale, fill=base + (alpha,))
    glyph(d, cx, cy, k, g + (alpha,), 46 * scale)
def grid(d, skip=(), tint=0.0, tcol=MINT, scales=None, jig=0.0, t=0.0, rows=4, hide_rows_from=99, alpha=255):
    scales = scales or {}
    for r in range(rows):
        if r >= hide_rows_from: break
        for c in range(4):
            k = r * 4 + c
            if k in skip: continue
            x, y = cellpos(r, c); dy = jig * 3 * math.sin(t * 14 + k)
            icon(d, x, y, k, tint, tcol, scales.get(k, 1.0), alpha, dy)
def dots(d, active, n=3, y=None, col=WHITE):
    y = y or SY1 - 34; x0 = (SX0 + SX1) / 2 - (n - 1) * 20
    for i in range(n): circ(d, x0 + i * 40, y, 8 if i == active else 6, fill=col + (255 if i == active else 120,))
def menu(d, x, y, rows, p, sel=-1, w=420):
    if p <= 0: return
    h = len(rows) * 84; q = min(1.0, p)
    rr(d, x, y, x + w, y + h * q, 30, fill=(24, 30, 40, int(238 * q)))
    if p > 0.6:
        for i, (nm, col) in enumerate(rows):
            if i == sel: rr(d, x + 8, y + i * 84 + 6, x + w - 8, y + i * 84 + 78, 24, fill=MINT + (70,))
            tx(d, x + 34, y + i * 84 + 42, nm, dm(36, 600), col, "lm")
            if i < len(rows) - 1: d.line(box(x + 20, y + (i + 1) * 84, x + w - 20, y + (i + 1) * 84), fill=(255, 255, 255, 40), width=P(2))
def toggle_pill(d, cx, y, s, p, col=INK, fill=WHITE):
    f = dm(34, 700); wv = tw(s, f) + 56
    rr(d, cx - wv / 2, y - 34 * p, cx + wv / 2, y + 34 * p, 34, fill=fill + (int(255 * p),))
    if p > .6: tx(d, cx, y - 1, s, f, col, "mm")

# ---------- demos ----------
def demo_remove(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.45 - m1
    t_hold = m1 + 0.1; t_menu = m1 + span * 0.24; t_tap1 = m1 + span * 0.42; t_sheet = t_tap1 + 0.18; t_tap2 = m1 + span * 0.66; t_gone = t_tap2 + 0.05
    wallpaper(d); tgt = (1, 2); k = tgt[0] * 4 + tgt[1]; ix, iy = cellpos(*tgt); cx, cy = ix + ISZ / 2, iy + ISZ / 2
    gone = eio((lt - t_gone) / 0.35)
    # a quiet loop before the action: icon bobs lightly
    grid(d, skip=(k,), rows=4)
    if gone < 1:
        sc = (1 + 0.12 * eio((lt - t_hold) / 0.3)) * (1 - gone) if lt < t_tap2 + 0.3 else (1 - gone)
        icon(d, ix, iy, k, 0, MINT, max(0.01, sc), int(255 * (1 - gone)))
    # menu
    mp = back((lt - t_menu) / 0.3) if lt < t_tap1 + 0.25 else 0
    if mp > 0: menu(d, ix - 130, iy + ISZ + 30, [("Share App", WHITE), ("Remove App", PEACH)], mp, sel=1 if lt > t_tap1 else -1, w=400)
    # confirm sheet
    sp = back((lt - t_sheet) / 0.32) if lt < t_tap2 + 0.3 else 0
    if sp > 0:
        rr(d, SX0, SY0, SX1, SY1, 54, fill=(4, 10, 20, int(150 * min(1, sp))))
        y0 = SY0 + 250; q = min(1.0, sp)
        rr(d, SX0 + 70, y0, SX1 - 70, y0 + 330 * q, 36, fill=(246, 249, 250, 255))
        if sp > 0.6:
            tx(d, (SX0 + SX1) / 2, y0 + 60, "Delete App", dm(40, 600), RED, "mm"); d.line(box(SX0 + 90, y0 + 112, SX1 - 90, y0 + 112), fill=SEP + (255,), width=P(3))
            if lt > t_tap2 - 0.35: rr(d, SX0 + 84, y0 + 124, SX1 - 84, y0 + 220, 26, fill=lerp(WHITE, MINT, 0.9 if lt > t_tap2 else 0.35))
            tx(d, (SX0 + SX1) / 2, y0 + 172, "Remove from Home Screen", dm(40, 700), INK, "mm"); d.line(box(SX0 + 90, y0 + 232, SX1 - 90, y0 + 232), fill=SEP + (255,), width=P(3))
            tx(d, (SX0 + SX1) / 2, y0 + 282, "Cancel", dm(40, 500), GREY, "mm")
    if lt > t_gone + 0.25:
        p = back((lt - t_gone - 0.25) / 0.3)
        toggle_pill(d, (SX0 + SX1) / 2, SY1 - 70, "Still in App Library", p, INK, MINT)
    # hold ring
    if t_hold < lt < t_menu + 0.1:
        hp = cl((lt - t_hold) / (t_menu - t_hold)); d.arc(box(cx - 82, cy - 82, cx + 82, cy + 82), -90, -90 + 360 * hp, fill=MINT + (255,), width=P(8))
    # finger
    if lt < t_tap1 + 0.3 or lt < t_tap2 + 0.3:
        if lt < t_tap1 + 0.3:
            fa = cl((lt - (t_hold - 0.25)) / 0.2) * (1 - cl((lt - t_menu - 0.05) / 0.2) if lt < t_tap1 - 0.3 else 1)
            if lt < t_menu + 0.1: fx_, fy_ = cx, cy
            else: fx_, fy_ = mix(cx, ix - 130 + 200, eio((lt - t_menu - 0.1) / 0.35)), mix(cy, iy + ISZ + 30 + 126, eio((lt - t_menu - 0.1) / 0.35))
            finger(d, fx_, fy_, press=1.0 if lt > t_hold else 0, alpha=fa if lt < t_menu + 0.1 else 1 * (1 - cl((lt - t_tap1 - 0.12) / 0.15)))
        else:
            fa = cl((lt - (t_sheet + 0.1)) / 0.2) * (1 - cl((lt - t_tap2 - 0.15) / 0.15))
            fy_ = mix(SY0 + 440, SY0 + 422, eio((lt - t_sheet - 0.1) / 0.5)); finger(d, (SX0 + SX1) / 2 + 100, fy_, 1.0 if lt > t_tap2 - 0.1 else 0.2, fa)
    if t_gone - 0.0 < lt < t_gone + 0.7: ripple(d, cx, cy, (lt - t_gone) / 0.7)

def thumb(d, x, y, w, h, hl, k0, dim=0.0, alpha=255):
    rr(d, x, y, x + w, y + h, 26, fill=lerp(WP1, WP2, hl) + (alpha,))
    for r in range(3):
        for c in range(3):
            ix = x + 24 + c * (w - 48) / 3; iy = y + 28 + r * (h - 60) / 3; sz = (w - 48) / 3 - 14
            rr(d, ix, iy, ix + sz, iy + sz, 10, fill=lerp(ICOLS[(k0 + r * 3 + c) % 16], (20, 30, 50), dim) + (alpha,))
def demo_pages(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.45 - m1
    t_hold = m1 + 0.05; t_view = m1 + span * 0.34; t_tap = m1 + span * 0.66; t_done = m1 + span * 0.88
    view = eio((lt - t_view) / 0.35)
    wallpaper(d)
    # normal home screen -> jiggle after hold
    jig = 1.0 if lt > t_hold + 0.4 else 0.0
    if view < 1:
        grid(d, jig=jig, t=lt, rows=4, alpha=int(255 * (1 - view)))
        dots(d, 0 if lt < t_view else 0)
    if t_hold < lt < t_view + 0.1 and lt < t_view:
        ex, ey = (SX0 + SX1) / 2, SY1 - 120
        hp = cl((lt - t_hold) / 0.5); d.arc(box(ex - 70, ey - 70, ex + 70, ey + 70), -90, -90 + 360 * hp, fill=MINT + (255,), width=P(8))
        finger(d, ex, ey, 1.0, cl((lt - t_hold + 0.25) / 0.2) * (1 - cl((lt - t_view + 0.25) / 0.2)))
    if view > 0:
        ov = Image.new("RGBA", L.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(SX0, SY0, SX1, SY1), fill=(6, 14, 34, int(205 * view)))
        pw, ph_ = 210, 420; gap = 58; x0 = (SX0 + SX1) / 2 - (3 * pw + 2 * gap) / 2; y0 = SY0 + 150
        hidep = eio((lt - t_tap) / 0.3)
        for i in range(3):
            x = x0 + i * (pw + gap); dim = hidep if i == 1 else 0.0
            sc = 0.9 + 0.1 * back((lt - t_view - i * 0.06) / 0.3)
            thumb(o, x, y0 + (1 - sc) * 120, pw * 1, ph_ * sc, i / 2, i * 3, dim, int(255 * view * (1 - 0.55 * dim)))
            cy_ = y0 + ph_ + 70; on = 1.0 - dim if i == 1 else 1.0
            circ(o, x + pw / 2, cy_, 30, fill=lerp((255, 255, 255), MINT, on) + (int(255 * view),) if on > .5 else (255, 255, 255, 40), outline=WHITE + (int(255 * view),), width=4)
            if on > 0.5: d_ = 12; o.line([(P(x + pw / 2 - d_), P(cy_)), (P(x + pw / 2 - 3), P(cy_ + 10)), (P(x + pw / 2 + d_), P(cy_ - 11))], fill=INK + (int(255 * view),), width=P(6), joint="curve")
        tx(o, (SX0 + SX1) / 2, SY0 + 76, "Edit Pages", dm(44, 700), WHITE + (int(255 * view),), "mm")
        dn = lt > t_done
        toggle_pill(o, SX1 - 120, SY0 + 76, "Done", view, INK, lerp(WHITE, MINT, 1.0 if dn else 0.0))
        c2x, c2y = x0 + 1 * (pw + gap) + pw / 2, y0 + ph_ + 70
        fa = cl((lt - t_view - 0.4) / 0.25) * (1 - cl((lt - t_done - 0.2) / 0.2))
        tgx = mix(c2x + 120, c2x, eio((lt - t_view - 0.4) / 0.6)); tgy = mix(c2y + 140, c2y, eio((lt - t_view - 0.4) / 0.6))
        if lt > t_tap + 0.4: tgx, tgy = mix(c2x, SX1 - 120, eio((lt - t_tap - 0.4) / 0.35)), mix(c2y, SY0 + 76, eio((lt - t_tap - 0.4) / 0.35))
        finger(o, tgx, tgy, 1.0 if abs(lt - t_tap) < 0.2 or abs(lt - t_done) < 0.2 else 0.3, fa)
        if 0 < lt - t_tap < 0.7: ripple(o, c2x, c2y, (lt - t_tap) / 0.7)
        if lt > t_tap + 0.3:
            pp = back((lt - t_tap - 0.3) / 0.3); toggle_pill(o, (SX0 + SX1) / 2, SY1 - 42, "Apps stay in App Library", pp * view, INK, MINT)
        PAGE_OV.append(ov)

def demo_widget(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.45 - m1
    t_hold = m1 + 0.1; t_menu = m1 + span * 0.30; t_tap = m1 + span * 0.60;
    wallpaper(d)
    k_ = eio((lt - t_tap) / 0.5)
    wx, wy = GX0, GY0
    ww = mix(318, 698, k_); wh = mix(318, 464, k_)
    for r in range(4):
        for c in range(4):
            x, y = cellpos(r, c)
            if x < wx + ww + 14 and y < wy + wh + 14 and x + ISZ > wx and y + ISZ > wy: continue
            icon(d, x, y, r * 4 + c)
    # widget card
    rr(d, wx + 6, wy + 14, wx + ww + 6, wy + wh + 14, 44, fill=(10, 14, 50, 100))
    rr(d, wx, wy, wx + ww, wy + wh, 44, fill=(250, 252, 253, 255))
    cx_, cy_ = wx + 90, wy + 100
    circ(d, cx_, cy_, 38, fill=(255, 196, 70)); [d.line([(P(cx_ + 52 * math.cos(a)), P(cy_ + 52 * math.sin(a))), (P(cx_ + 64 * math.cos(a)), P(cy_ + 64 * math.sin(a)))], fill=(255, 196, 70), width=P(6)) for a in [i * math.pi / 4 for i in range(8)]]
    tx(d, wx + 40, wy + 200, "72°", an(int(mix(96, 120, k_))), INK, "lm"); tx(d, wx + 40, wy + 262, "Sunny today", dm(30, 600), GREY, "lm")
    if k_ > 0.3:
        for i in range(5):
            bh = [60, 100, 80, 130, 90][i] * k_ * (wh / 560)
            rr(d, wx + 360 + i * 64, wy + 230 - bh, wx + 360 + i * 64 + 40, wy + 230, 12, fill=lerp((200, 224, 238), MINT, i / 4))
    if k_ > 0.6 and wh > 400:
        for i in range(3): rr(d, wx + 40, wy + 330 + i * 40, wx + ww - 40 - i * 120, wy + 330 + i * 40 + 22, 11, fill=(224, 234, 240))
    # hold ring, menu of sizes
    hx, hy = wx + 150, wy + 130
    if t_hold < lt < t_menu + 0.1:
        hp = cl((lt - t_hold) / (t_menu - t_hold)); d.arc(box(hx - 100, hy - 100, hx + 100, hy + 100), -90, -90 + 360 * hp, fill=MINT + (255,), width=P(8))
    mp = back((lt - t_menu) / 0.3) if lt < t_tap + 0.5 else 0
    if mp > 0 and (lt < t_tap + 0.3):
        mp2 = mp * (1 - cl((lt - t_tap - 0.1) / 0.2))
        if mp2 > 0:
            my = wy + 318 + 30
            rr(d, wx, my, wx + 600, my + 100 * min(1, mp2), 34, fill=(24, 30, 40, int(240 * min(1, mp2))))
            if mp2 > .6:
                for i, nm in enumerate(["Small", "Medium", "Large"]):
                    sel = i == 2 and lt > t_tap - 0.2; bx = wx + 20 + i * 192
                    if sel: rr(d, bx, my + 12, bx + 176, my + 88, 26, fill=MINT)
                    tx(d, bx + 88, my + 50, nm, dm(34, 700), INK if sel else WHITE, "mm")
    # finger
    tgt = (wx + 20 + 2 * 192 + 88, wy + 318 + 30 + 50)
    fa = cl((lt - (t_hold - 0.25)) / 0.2) * (1 - cl((lt - t_tap - 0.25) / 0.2))
    if lt < t_menu + 0.1: fx_, fy_ = hx, hy
    else: m = eio((lt - t_menu - 0.1) / 0.45); fx_, fy_ = mix(hx, tgt[0], m), mix(hy, tgt[1], m)
    finger(d, fx_, fy_, 1.0 if lt > t_hold else 0.0, fa)
    if 0 < lt - t_tap < 0.7: ripple(d, tgt[0], tgt[1], (lt - t_tap) / 0.7)

def demo_newapps(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.45 - m1
    t_in = m1 + 0.2; t_tap = m1 + span * 0.55; t_fly = t_tap + 0.25
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER)
    tx(d, (SX0 + SX1) / 2, SY0 + 70, "Home Screen & App Library", dm(40, 700), INK, "mm"); tx(d, SX0 + 50, SY0 + 70, "‹", dm(64, 500), (40, 110, 240), "lm")
    tx(d, SX0 + 56, SY0 + 160, "NEW APPS GO TO", dm(26, 700), GREY, "lm")
    sel = eio((lt - t_tap) / 0.25)
    rr(d, SX0 + 36, SY0 + 190, SX1 - 36, SY0 + 190 + 280, 30, fill=WHITE)
    for i, nm in enumerate(["Add to Home Screen", "App Library Only"]):
        yy = SY0 + 190 + i * 140
        if i == 1: rr(d, SX0 + 44, yy + 8, SX1 - 44, yy + 132, 24, fill=lerp(WHITE, MINT, 0.18 + 0.2 * (0.5 + 0.5 * math.sin(lt * 7)) * (1 - sel) + 0.2 * sel))
        tx(d, SX0 + 84, yy + 70, nm, dm(42, 600), INK, "lm")
        on = (1 - sel) if i == 0 else sel
        if on > .02:
            d.line([(P(SX1 - 120), P(yy + 72)), (P(SX1 - 102), P(yy + 90)), (P(SX1 - 70), P(yy + 50))], fill=(40, 110, 240, int(255 * on)), width=P(9), joint="curve")
        if i == 0: d.line(box(SX0 + 84, yy + 140, SX1 - 36, yy + 140), fill=SEP, width=P(3))
    # diagram: new app flies to the App Library tile
    ty = SY0 + 520
    ha = ease((lt - t_in) / 0.4)
    for j, (nm, x) in enumerate([("Home Screen", SX0 + 150), ("App Library", SX1 - 330)]):
        act = (1 - sel) if j == 0 else sel
        rr(d, x, ty, x + 180, ty + 190, 32, fill=lerp((206, 216, 222), WP1 if j == 0 else (40, 160, 130), act) if True else (0, 0, 0))
        for r in range(2):
            for c in range(2): rr(d, x + 26 + c * 68, ty + 26 + r * 68, x + 26 + c * 68 + 56, ty + 26 + r * 68 + 56, 14, fill=lerp((236, 242, 244), ICOLS[(j * 4 + r * 2 + c) % 16], 0.8 if act > .3 else 0.25))
        tx(d, x + 90, ty + 226, nm, dm(30, 700), INK, "mm")
    fl = eio((lt - t_fly) / 0.7)
    ax0, ay0 = (SX0 + SX1) / 2, ty + 60; ax1, ay1 = SX1 - 330 + 90 - 34, ty + 100
    if lt > t_in:
        px_ = mix(ax0, ax1 if sel > 0.5 else SX0 + 150 + 90, fl) ; py_ = mix(ay0, ay1, fl) - 120 * math.sin(math.pi * fl)
        s_ = 1 - 0.45 * fl
        icon(d, px_ - ISZ / 2, py_ - ISZ / 2, 1, 0, MINT, 0.62 * s_ * ha, int(255 * ha))
        if fl < 0.05: tx(d, (SX0 + SX1) / 2, ay0 - 100, "new download", dm(28, 700), GREY, "mm")
    fa = cl((lt - (t_in + 0.1)) / 0.2) * (1 - cl((lt - t_tap - 0.35) / 0.25))
    ry = SY0 + 190 + 140 + 70; m = eio((lt - t_in - 0.2) / 0.7)
    finger(d, mix(SX1 - 70, SX1 - 190, m), mix(ry + 220, ry, m), 1.0 if lt > t_tap - 0.1 else 0.2, fa)
    if 0 < lt - t_tap < 0.7: ripple(d, SX1 - 190, ry, (lt - t_tap) / 0.7)

def demo_tinted(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.45 - m1
    t_hold = m1 + 0.05; t_edit = m1 + span * 0.22; t_cust = m1 + span * 0.40; t_tap = m1 + span * 0.64; t_slide = m1 + span * 0.78
    wallpaper(d)
    tint = eio((lt - t_tap - 0.1) / 0.8)
    hue = eio((lt - t_slide) / 0.9)
    tcol = lerp(lerp(MINT, (255, 214, 120), min(1, hue * 2)), (230, 150, 255), max(0, hue * 2 - 1))
    jig = 1.0 if lt > t_hold + 0.4 else 0.0
    grid(d, tint=tint, tcol=tcol, jig=jig, t=lt, rows=4)
    # Edit pill appears at top left; menu "Customize"
    ep = back((lt - t_edit) / 0.25) if lt > t_edit - 0.3 else 0
    if ep > 0:
        a = 1 - cl((lt - t_cust - 0.25) / 0.2)
        toggle_pill(d, SX0 + 120, SY0 + 38, "Edit", ep * a, INK, WHITE)
        mp = back((lt - t_edit - 0.35) / 0.28) * a
        if mp > 0: menu(d, SX0 + 40, SY0 + 90, [("Add Widget", WHITE), ("Customize", PEACH)], mp, sel=1 if lt > t_cust else -1, w=360)
    # bottom sheet with style chips
    sp = ease((lt - t_cust - 0.25) / 0.35)
    if sp > 0:
        sh = 250; y0 = SY1 - sh * sp
        rr(d, SX0 + 20, y0, SX1 - 20, SY1 + 40, 40, fill=(250, 252, 253, 252))
        for i, nm in enumerate(["Default", "Dark", "Clear", "Tinted"]):
            bx = SX0 + 46 + i * 205; selc = i == 3 and lt > t_tap - 0.1
            rr(d, bx, y0 + 36, bx + 190, y0 + 122, 32, fill=MINT if selc else (226, 234, 238))
            tx(d, bx + 95, y0 + 80, nm, dm(32, 700), INK, "mm")
        # hue slider
        sx0, sx1 = SX0 + 70, SX1 - 70; sy = y0 + 188
        for i in range(0, int(sx1 - sx0), 6):
            q = i / (sx1 - sx0); c = lerp(lerp(MINT, (255, 214, 120), min(1, q * 2)), (230, 150, 255), max(0, q * 2 - 1)); rr(d, sx0 + i, sy - 12, sx0 + i + 7, sy + 12, 3, fill=c)
        kx = sx0 + (sx1 - sx0) * hue; circ(d, kx, sy, 24, fill=WHITE, outline=INK, width=4)
    # finger
    fa = cl((lt - t_hold + 0.25) / 0.2) * (1 - cl((lt - t_slide - 1.0) / 0.25))
    if lt < t_edit: pos = ((SX0 + SX1) / 2, SY1 - 150)
    elif lt < t_cust: m = eio((lt - t_edit) / 0.3); pos = (mix((SX0 + SX1) / 2, SX0 + 120, m), mix(SY1 - 150, SY0 + 38, m))
    elif lt < t_tap: m = eio((lt - t_cust - 0.1) / 0.35); pos = (mix(SX0 + 120, SX0 + 46 + 3 * 205 + 95, m) if lt > t_cust + 0.25 else mix(SX0 + 120, SX0 + 220, eio((lt - t_edit - 0.35) / 0.3)), mix(SY0 + 38 if lt < t_cust + 0.25 else SY0 + 90 + 126, SY1 - 250 + 80, m) if lt > t_cust + 0.25 else mix(SY0 + 38, SY0 + 90 + 126, eio((lt - t_edit - 0.35) / 0.3)))
    elif lt < t_slide: pos = (SX0 + 46 + 3 * 205 + 95, SY1 - 250 + 80)
    else:
        sx0, sx1 = SX0 + 70, SX1 - 70; pos = (sx0 + (sx1 - sx0) * hue, SY1 - 250 + 188)
    finger(d, pos[0], pos[1], 1.0 if (lt > t_hold) else 0.0, fa)
    if t_hold < lt < t_edit - 0.05:
        hp = cl((lt - t_hold) / 0.45); ex, ey = (SX0 + SX1) / 2, SY1 - 150; d.arc(box(ex - 70, ey - 70, ex + 70, ey + 70), -90, -90 + 360 * hp, fill=MINT + (255,), width=P(8))
    if 0 < lt - t_tap < 0.7: ripple(d, SX0 + 46 + 3 * 205 + 95, SY1 - 170, (lt - t_tap) / 0.7)

PAGE_OV = []
DEMOS = dict(remove=demo_remove, pages=demo_pages, widget=demo_widget, newapps=demo_newapps, tinted=demo_tinted)

for sg in SEGS:
    if sg["kind"] != "item": continue
    it = sg["it"]; M = sg["marks"]; D = sg["d"]; T0 = sg["t0"]; k = it["kind"]; m1 = M[1]; span = D - 0.45 - m1
    SFX.append((T0 + 0.02, "whoosh"))
    if k == "remove": SFX += [(T0 + m1 + 0.1, "key"), (T0 + m1 + span * 0.24, "pop"), (T0 + m1 + span * 0.42, "key"), (T0 + m1 + span * 0.42 + 0.18, "pop"), (T0 + m1 + span * 0.66, "key"), (T0 + m1 + span * 0.66 + 0.1, "slide"), (T0 + m1 + span * 0.66 + 0.45, "ding")]
    if k == "pages": SFX += [(T0 + m1 + 0.05, "key"), (T0 + m1 + span * 0.34, "pop"), (T0 + m1 + span * 0.66, "key"), (T0 + m1 + span * 0.66 + 0.05, "pop"), (T0 + m1 + span * 0.88, "key"), (T0 + m1 + span * 0.88 + 0.1, "ding")]
    if k == "widget": SFX += [(T0 + m1 + 0.1, "key"), (T0 + m1 + span * 0.30, "pop"), (T0 + m1 + span * 0.60, "key"), (T0 + m1 + span * 0.60 + 0.08, "slide")]
    if k == "newapps": SFX += [(T0 + m1 + span * 0.55, "key"), (T0 + m1 + span * 0.55 + 0.25, "slide"), (T0 + m1 + span * 0.55 + 0.9, "ding")]
    if k == "tinted": SFX += [(T0 + m1 + 0.05, "key"), (T0 + m1 + span * 0.22, "pop"), (T0 + m1 + span * 0.40, "key"), (T0 + m1 + span * 0.64, "key"), (T0 + m1 + span * 0.64 + 0.1, "slide"), (T0 + m1 + span * 0.78, "pop")]
SFX.append((SEGS[-1]["t0"] + 0.02, "whoosh"))

def synth(kind):
    rng = np.random.default_rng(abs(hash(kind)) % 9999)
    if kind in ("key", "thock"):
        n = int(0.07 * SR); x = np.arange(n) / SR
        return (rng.normal(0, 1, n) * np.exp(-x * 190) * 0.5 + np.sin(2 * np.pi * 210 * x) * np.exp(-x * 60) * 0.8) * 0.30
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 460 + 520 * np.exp(-x * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 24) * 0.30
    if kind == "ding":
        n = int(0.5 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1174 * x) + 0.5 * np.sin(2 * np.pi * 1760 * x)) * np.exp(-x * 9) * 0.16
    if kind == "slide":
        n = int(0.32 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
        nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(24) / 24, mode="same"); return nz * e * 0.9
    n = int(0.36 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.5
    nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(40) / 40, mode="same"); return nz * e * 1.2
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: slow lo-fi loop, 88 bpm, soft kick, shaker, warm sine pad chords, sparse bell
BPM = 88; beat = 60 / BPM; mus = np.zeros(N + SR)
def add(buf, tm, a):
    i0 = int(tm * SR)
    if i0 < N: buf[i0:i0 + len(a)] += a[:max(0, len(buf) - i0)]
xk = np.arange(int(0.25 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(52 + 80 * np.exp(-xk * 30)) / SR) * np.exp(-xk * 13)
xh = np.arange(int(0.06 * SR)) / SR; hat = np.random.default_rng(3).normal(0, 1, len(xh)) * np.exp(-xh * 90); hat = hat - np.convolve(hat, np.ones(6) / 6, mode="same")
CH = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
xc = np.arange(int(beat * 4 * SR)) / SR; xb = np.arange(int(0.5 * SR)) / SR
nb = int(TOT / beat) + 1
for i in range(nb):
    tm = i * beat; bar = (i // 4) % 4
    if i % 4 in (0, 2): add(mus, tm, kick * 0.5)
    add(mus, tm + beat / 2, hat * 0.09)
    if i % 4 == 0:
        for f0 in CH[bar]: add(mus, tm, (np.sin(2 * np.pi * f0 * xc) * np.minimum(1, xc * 6) * np.exp(-xc * 0.5)) * 0.05)
        add(mus, tm, np.sin(2 * np.pi * CH[bar][0] / 2 * xc) * np.exp(-xc * 1.6) * 0.22)
    if i % 2 == 1: fp = CH[bar][(i // 2) % 3] * 2; add(mus, tm + 0.1 * beat, np.sin(2 * np.pi * fp * xb) * np.exp(-xb * 7) * 0.07)
mus = mus[:N]
env = np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)); env = np.maximum(env, 0)
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.55 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max()
mx = vn * 1.0 + mus * env * duck * 0.28 + fx * 0.30
mx = np.tanh(mx * 2.0); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
if len(sys.argv) > 1 and sys.argv[1] == "audio":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
    sys.exit()

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)), TEAL); _bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(TEAL, TEAL2, (y / P(H)) ** 1.2))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # drifting rounded app-tile ghosts
    for k in range(7):
        x = (150 + k * 170 + 40 * math.sin(t * .35 + k)) % (W + 200) - 100; y = (260 + (k * 331) % 1500 + 26 * t * (1 if k % 2 else -1)) % 1900
        rr(d, x, y, x + 110, y + 110, 28, fill=MINT + (14,))
    im.alpha_composite(lay); return im
def captions(d, caps, lt, y=1448):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = an(78); s = chunk.upper(); wv = tw(s, f)
            while wv > 780: f = an(int(f.size / S) - 4); wv = tw(s, f)
            x0 = 70 + (880 - wv) / 2 - 0; yy = y + (1 - ease(p)) * 16
            rr(d, x0 - 28, yy - 58, x0 + wv + 28, yy + 58, 26, fill=(3, 19, 30, 238))
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                tx(d, x, yy - 2, w, f, MINT if prog >= i / n else WHITE, "lm"); x += tw(w + " ", f)
            return
def header(d, it, lt, D):
    tx(d, 70, 112, "5 IPHONE HOME SCREEN TRICKS", dm(28, 800), WHITE + (190,), "lm")
    for i in range(5):
        x = 70 + i * 40; circ(d, x + 10, 152, 9 if i == it["pos"] else 6, fill=MINT if i <= it["pos"] else WHITE + (70,))
    ny = 320 + (1 - ease(lt / 0.3)) * 50; q = back(lt / 0.34)
    circ(d, 170, ny, 100 * min(1.1, max(0.01, q)), fill=MINT)
    tx(d, 170, ny + 6, str(it["n"]), an(150), INK, "mm")
    nx = 300
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.08 - i * 0.08) / 0.3); ft = an(66)
        while tw(line, ft) > 950 - nx: ft = an(int(ft.size / S) - 2)
        tx(d, nx + (1 - q) * 80, 288 + i * 84, line, ft, WHITE + (int(255 * q),), "lm")
    f = dm(30, 700); padc = 38; gapc = 36; items = it["path"]; widths = [tw(c, f) + padc for c in items]
    rows = [[]]; cur = 0
    for i, w_ in enumerate(widths):
        need = w_ + (gapc if rows[-1] else 0)
        if cur + need > 870 and rows[-1]: rows.append([]); cur = 0; need = w_
        rows[-1].append(i); cur += need
    y0 = 500 if len(rows) > 1 else 528
    for ri, row in enumerate(rows):
        x = 70; y = y0 + ri * 62
        for i in row:
            q = back((lt - 0.45 - i * 0.16) / 0.25)
            if q <= 0: x += widths[i] + gapc; continue
            last = i == len(items) - 1
            rr(d, x, y - 27 * min(1, q), x + widths[i], y + 27 * min(1, q), 27, fill=MINT if last else WHITE + (44,))
            if q > 0.6: tx(d, x + padc / 2, y - 1, items[i], f, INK if last else WHITE, "lm")
            if not last and q > 0.6 and i != row[-1]: tx(d, x + widths[i] + 6, y - 2, "›", dm(34, 800), WHITE + (170,), "lm")
            x += widths[i] + gapc
def frame(t):
    sg = next(s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"] + 1e-6) if t < TOT else SEGS[-1]
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "hook":
        f5 = an(560); tx(d, W / 2 - 40, 430 + (1 - ease(lt / 0.25)) * 80, "5", f5, MINT, "mm")
        for i, (line, sz) in enumerate((("IPHONE", 170), ("HOME SCREEN", 108), ("TRICKS", 170))):
            q = ease((lt - 0.18 - i * 0.12) / 0.3)
            tx(d, W / 2 + (1 - q) * (-120 if i % 2 == 0 else 120) - 20, 800 + i * 150 + (0 if i < 2 else 20), line, an(sz), WHITE + (int(255 * q),), "mm")
        q = back((lt - 0.55) / 0.3)
        if q > 0:
            s = "MOST PEOPLE NEVER USE"; f = an(54); wv = tw(s, f)
            rr(d, W / 2 - 20 - wv / 2 - 30, 1290 - 52 * min(q, 1), W / 2 - 20 + wv / 2 + 30, 1290 + 52 * min(q, 1), 20, fill=PEACH)
            if q > 0.6: tx(d, W / 2 - 20, 1289, s, f, INK, "mm")
        for i in range(16):      # icon tiles drop in
            r, c = divmod(i, 4); q = back((lt - 0.35 - i * 0.04) / 0.3)
            if q <= 0: continue
            x = 130 + c * 180; y = 1050 + r * 0 - 0
            if r >= 1: continue
            icon(d, x + 15, 1400 + (1 - min(q, 1)) * -300, c, 0, MINT, min(1, q), 255)
    elif sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt, D)
        sl = Image.new("RGB", im.size, PAPER); sd = ImageDraw.Draw(sl, "RGBA")
        PAGE_OV.clear()
        DEMOS[it["kind"]](sl, sd, lt, sg["marks"], D, sg["t0"])
        sl = sl.convert("RGBA")
        for ov in PAGE_OV: sl.alpha_composite(ov)
        sl.putalpha(MASK); mk = sl
        enter = ease(lt / 0.34); off = int(P((1 - enter) * 420))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 6, SY0 + 22, SX1 - 6, SY1 + 26), P(54), fill=(0, 6, 16, 160))
        sh = sh.filter(ImageFilter.GaussianBlur(P(16)))
        L.alpha_composite(sh, (off, 0)); L.alpha_composite(mk, (off, 0))
        d = ImageDraw.Draw(L)
        captions(d, sg["caps"], lt)
        tx(d, 70, 1530, "Illustration, not a real screen", dm(22, 500), WHITE + (110,), "lm")
    else:
        for i, (line, sz) in enumerate((("WHICH ONE", 170), ("SURPRISED", 170), ("YOU?", 230))):
            q = ease((lt - i * 0.1) / 0.3); fo = an(sz)
            while tw(line, fo) > 840: fo = an(int(fo.size / S) - 4)
            tx(d, 70 + (1 - q) * -100, 330 + i * 190, line, fo, (MINT if i == 2 else WHITE) + (int(255 * q),), "lm")
        q = back((lt - 0.55) / 0.3)
        if q > 0:
            rr(d, 70, 900, 70 + 720, 900 + 110 * min(1, q), 28, fill=PEACH)
            if q > 0.6: tx(d, 70 + 34, 955, "COMMENT BELOW", an(52), INK, "lm")
        for i in range(5):
            q = back((lt - 0.8 - i * 0.07) / 0.3)
            if q > 0: circ(d, 120 + i * 120, 1120, 46 * min(1, q), fill=WHITE + (36,)); tx(d, 120 + i * 120, 1124, str(5 - i), an(54), MINT + (int(255 * cl(q)),), "mm")
        q = ease((lt - 0.9) / 0.35)
        if q > 0:
            rr(d, 50, 1230, 950, 1450, 34, fill=WHITE + (int(255 * q),))
            tx(d, 90, 1290, "Full guide:", dm(40, 800), GREY + (int(255 * q),), "lm")
            f = dm(40, 800)
            while tw(URL, f) > 830: f = dm(int(f.size / S) - 1, 800)
            tx(d, 90, 1372, URL, f, (12, 120, 100) + (int(255 * q),), "lm")
    im.alpha_composite(L)
    if sg["kind"] != "hook" and lt < 0.12:
        im.alpha_composite(Image.new("RGBA", im.size, MINT + (int(100 * (1 - lt / 0.12)),)))
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    nf = int(TOT * FPS)
    part = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "part" else None
    if part is None:
        procs = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "part", str(k)]) for k in range(2)]
        for p in procs: p.wait()
        open("list.txt", "w").write("file 'p0.mp4'\nfile 'p1.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
        print("done", O + "/out.mp4")
    else:
        half = nf // 2; rng_ = range(0, half) if part == 0 else range(half, nf)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
