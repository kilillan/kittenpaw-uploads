import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone settings you should change (general Settings toggles, not privacy or battery).
# Look: "switched on" - emerald to deep green field (the colour of an ON toggle), lime accents, giant toggle outlines
# drifting behind, a slow gear in the corner. Montserrat Black headlines + Open Sans UI. The number rides on the knob
# of a big toggle that flips on for every item. A light settings-style list fills the stage and every change is acted
# out (pop-up appears, finger taps, toggle flips, checkmark moves, lock screen preview hides).
# Captions: dark pill, the spoken word turns lime. Cut: the new screen pushes in from the right like a settings page.
# Music: 108 bpm electric-piano chords, soft kick and rim click. Switch clicks on the actions. Count-down #5 -> #1.
# Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_settings"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
MON = f"{GF}/montserrat/Montserrat[wght].ttf"; OPS = f"{GF}/opensans/OpenSans[wdth,wght].ttf"
_fc = {}
def hd(sz, wg=900):
    k = ("h", sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(MON, int(sz * S)); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]
def ui(sz, wg=600, wd=100):
    k = ("u", sz, wg, wd)
    if k not in _fc:
        f = ImageFont.truetype(OPS, int(sz * S)); f.set_variation_by_axes([wg, wd]); _fc[k] = f
    return _fc[k]
EMER = (20, 164, 92); DEEP = (5, 62, 54); LIME = (212, 255, 84); WHITE = (255, 255, 255); INK = (6, 30, 26)
ON = (52, 199, 89); OFFG = (200, 200, 206); CORAL = (255, 104, 84); PAPER = (242, 242, 247); BLUE = (10, 122, 255)
TXT = (22, 24, 30); SUB = (128, 130, 140); SEP = (222, 222, 228)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["STOP RATING", "POP-UPS"], kind="ratings", path=["Settings", "Apps", "App Store", "In-App Ratings & Reviews"],
      sents=[("Five iPhone settings you should change today.", ["5 iPhone settings", "you should", "change today."]),
             ("Five. Sick of apps begging for a rating?", ["Five.", "Sick of apps", "begging for", "a rating?"]),
             ("Turn off In-App Ratings and Reviews.", ["Turn off", "In-App Ratings", "& Reviews."])]),
 dict(n=4, title=["NO MORE", "SHAKE TO UNDO"], kind="shake", path=["Settings", "Accessibility", "Touch", "Shake to Undo"],
      sents=[("Four. Ever get an Undo Typing pop-up out of nowhere?", ["Four.", "Ever get an", "Undo Typing", "pop-up out", "of nowhere?"]),
             ("Switch off Shake to Undo.", ["Switch off", "Shake to Undo."])]),
 dict(n=3, title=["REFRESH ON", "WI-FI ONLY"], kind="refresh", path=["Settings", "General", "Background App Refresh", "Wi-Fi"],
      sents=[("Three. Apps refresh in the background, even on mobile data.", ["Three.", "Apps refresh in", "the background,", "even on", "mobile data."]),
             ("Set Background App Refresh to Wi-Fi.", ["Set Background", "App Refresh", "to Wi-Fi."])]),
 dict(n=2, title=["HIDE TEXT", "PREVIEWS"], kind="previews", path=["Settings", "Notifications", "Show Previews", "When Unlocked"],
      sents=[("Two. Do message previews show on your Lock Screen?", ["Two.", "Do message", "previews show", "on your", "Lock Screen?"]),
             ("Set Show Previews to When Unlocked.", ["Set Show Previews", "to When", "Unlocked."])]),
 dict(n=1, title=["STOLEN DEVICE", "PROTECTION"], kind="stolen", path=["Settings", "Face ID & Passcode", "Stolen Device Protection"],
      sents=[("One, and it matters most.", ["One,", "and it", "matters most."]),
             ("Turn on Stolen Device Protection.", ["Turn on", "Stolen Device", "Protection."]),
             ("Away from home, a thief with your passcode still needs your face.", ["Away from home,", "a thief with", "your passcode", "still needs", "your face."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-settings-to-change"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.16, lang="en-us"); return trim(a.astype(np.float32))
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
for it in ITEMS:
    a, caps, marks, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.22, 0.16, 1.05 if it["n"] > 1 else 1.2)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.2, 0.1, 2.8); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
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

# ---------- stage: a settings-style list (local coords 0..SW, 0..SH) ----------
SX0, SY0, SW, SH = 60, 590, 880, 720
NAV = 104; RH = 100; PADX = 30
def toggle(d, x, y, v, w=98, h=58):
    """x = right edge, y = centre."""
    rr(d, x - w, y - h / 2, x, y + h / 2, h / 2, fill=lerp(OFFG, ON, v))
    kx = mix(x - w + h / 2, x - h / 2, eio(v)); circ(d, kx, y + 2, h / 2 - 5, fill=(0, 0, 0, 40)); circ(d, kx, y, h / 2 - 5, fill=WHITE)
def check(d, x, y, a, col=BLUE):
    if a <= 0.02: return
    q = back(a); ln(d, [(x - 16 * q, y), (x - 4 * q, y + 13 * q), (x + 18 * q, y - 14 * q)], A(col, a * 2), 7)
def screen(st, title, backlbl="Back"):
    d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=PAPER)
    tx(d, 26, NAV / 2 + 2, "‹", ui(64, 600), BLUE, "lm"); tx(d, 58, NAV / 2 + 4, backlbl, ui(34, 600), BLUE, "lm")
    f = ui(38, 800, 90)
    while tw(title, f) > SW - 420: f = ui(int(f.size / S) - 1, 800, 90)
    tx(d, SW / 2 + 40, NAV / 2 + 4, title, f, TXT, "mm")
    return d
def group(d, y0, rows, hi=None, hip=0.0):
    """rows: (label, kind, value). kind: toggle (value 0..1) | chev (value text) | check (value 0..1). Returns row centre ys."""
    n = len(rows); rr(d, PADX, y0, SW - PADX, y0 + RH * n, 26, fill=WHITE); ys = []
    for i, (lab, kind, val) in enumerate(rows):
        cy = y0 + RH * i + RH / 2; ys.append(cy)
        if hi == i and hip > 0.01:
            rr(d, PADX + 6, cy - RH / 2 + 6, SW - PADX - 6, cy + RH / 2 - 6, 20, fill=A((255, 236, 150), 0.75 * hip))
        if i < n - 1: d.line(box(PADX + 30, y0 + RH * (i + 1), SW - PADX, y0 + RH * (i + 1)), fill=SEP, width=P(2))
        f = ui(37, 700 if hi == i else 600, 92)
        tx(d, PADX + 30, cy, lab, f, TXT, "lm")
        if kind == "toggle": toggle(d, SW - PADX - 26, cy, val)
        elif kind == "chev":
            tx(d, SW - PADX - 28, cy - 2, "›", ui(52, 600), (190, 190, 198), "rm")
            if val: tx(d, SW - PADX - 64, cy, val, ui(34, 500, 92), SUB, "rm")
        elif kind == "check": check(d, SW - PADX - 56, cy, val)
    return ys
def caption_small(d, y, s):
    tx(d, PADX + 30, y, s, ui(27, 500, 92), SUB, "lm")
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 46 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(60 * alpha)))
    circ(d, x, y, r, fill=A((255, 255, 255), 0.55 * alpha), outline=A(CORAL, alpha), width=7)
def ripple(d, x, y, p, col=CORAL):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 34 + 86 * ease(p), outline=A(col, (1 - p) ** 1.5), width=7)
def tapper(d, x, y, lt, t_tap):
    """finger glides in, presses at t_tap, leaves."""
    u = (lt - (t_tap - 0.42)) / 0.42
    if u < 0 or lt > t_tap + 0.5: return
    a = cl(u * 3) * (1 - cl((lt - t_tap - 0.25) / 0.25)); e = eio(u)
    finger(d, x + 90 * (1 - e), y + 120 * (1 - e), 1.0 if lt >= t_tap else 0.2, a); ripple(d, x, y, (lt - t_tap) / 0.5)
def badge(d, cx, cy, s, q, fill=INK, col=LIME, icon=None):
    if q <= 0: return
    f = ui(35, 800, 92); wv = tw(s, f) + 64 + (50 if icon else 0); h = 76 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 38, fill=fill)
    if q > 0.6:
        x = cx - wv / 2 + 32
        if icon == "ok": circ(d, x + 16, cy, 20, fill=col); check(d, x + 15, cy + 1, 1.0, fill if isinstance(fill, tuple) else INK); x += 50
        tx(d, x, cy - 1, s, f, col, "lm")
def dim(d, a):
    if a > 0.01: d.rectangle(box(0, 0, SW, SH), fill=(10, 20, 18, int(150 * a)))

SFX = []
def remain(M, D, tail): return D - tail - M[-1]

# 5: In-App Ratings & Reviews
def demo_ratings(st, lt, M, D):
    m2 = M[2]; t_pop = 0.3; t_gone = m2 - 0.1; t_tap = m2 + remain(M, D, 1.05) * 0.62; v = 1 - cl((lt - t_tap) / 0.22)
    d = screen(st, "App Store", "Apps")
    caption_small(d, NAV + 30, "AUTOMATIC DOWNLOADS")
    group(d, NAV + 56, [("App Downloads", "toggle", 0.0), ("App Updates", "toggle", 1.0)])
    ys = group(d, NAV + 56 + RH * 2 + 44, [("In-App Purchases", "toggle", 1.0), ("In-App Ratings & Reviews", "toggle", v)], hi=1, hip=cl((lt - t_gone) / 0.3))
    if lt < t_tap + 0.25: caption_small(d, ys[1] + RH / 2 + 34, "Let apps ask for your feedback.")
    pa = back((lt - t_pop) / 0.3) * (1 - eio((lt - t_gone) / 0.25)) if lt > t_pop else 0
    if pa > 0.01:
        dim(d, min(1, pa)); cx, cy = SW / 2, 330; w2, h2 = 300 * min(pa, 1.04), 210 * min(pa, 1.04)
        rr(d, cx - w2, cy - h2, cx + w2, cy + h2, 40, fill=(250, 250, 252))
        if pa > 0.7:
            tx(d, cx, cy - 138, "Enjoying this app?", ui(42, 800, 92), TXT, "mm")
            tx(d, cx, cy - 86, "Tap a star to rate it.", ui(30, 500, 92), SUB, "mm")
            for i in range(5):
                on = (lt - t_pop - 0.5 - i * 0.16) > 0 and (lt - t_pop) % 2.4 > 0.5 + i * 0.16
                sx = cx - 200 + i * 100; pts = []
                for k in range(10):
                    r_ = 34 if k % 2 == 0 else 15; a_ = -math.pi / 2 + k * math.pi / 5; pts.append((P(sx + r_ * math.cos(a_)), P(cy - 6 + r_ * math.sin(a_))))
                d.polygon(pts, fill=(255, 190, 40) if on else None, outline=(255, 170, 20)); d.line(pts + [pts[0]], fill=(255, 170, 20), width=P(4))
            d.line(box(cx - w2, cy + 84, cx + w2, cy + 84), fill=SEP, width=P(2)); tx(d, cx, cy + 146, "Not Now", ui(38, 600, 92), BLUE, "mm")
    tapper(d, SW - PADX - 76, ys[1], lt, t_tap)
    badge(d, SW / 2, SH - 62, "No more rating pop-ups", back((lt - t_tap - 0.3) / 0.3), icon="ok")
def reg_ratings(T0, M, D):
    t_tap = M[2] + remain(M, D, 1.05) * 0.62; SFX.extend([(T0 + 0.3, "pop"), (T0 + M[2] - 0.1, "slide"), (T0 + t_tap, "click"), (T0 + t_tap + 0.3, "ding")])

# 4: Shake to Undo
def demo_shake(st, lt, M, D):
    m1 = M[1]; t_sh = 0.5; t_pop = 1.0; t_gone = m1 - 0.05; t_tap = m1 + remain(M, D, 1.05) * 0.7; v = 1 - cl((lt - t_tap) / 0.22)
    d = screen(st, "Touch", "Accessibility")
    group(d, NAV + 26, [("AssistiveTouch", "chev", "Off"), ("Tap to Wake", "toggle", 1.0)])
    ys = group(d, NAV + 26 + RH * 2 + 40, [("Shake to Undo", "toggle", v), ("Vibration", "toggle", 1.0)], hi=0, hip=cl((lt - t_gone) / 0.3))
    pa = back((lt - t_pop) / 0.28) * (1 - eio((lt - t_gone) / 0.25)) if lt > t_pop else 0
    if pa > 0.01:
        dim(d, min(1, pa)); cx, cy = SW / 2, 330; w2, h2 = 290 * min(pa, 1.04), 150 * min(pa, 1.04)
        rr(d, cx - w2, cy - h2, cx + w2, cy + h2, 40, fill=(250, 250, 252))
        if pa > 0.7:
            tx(d, cx, cy - 62, "Undo Typing", ui(46, 800, 92), TXT, "mm")
            d.line(box(cx - w2, cy + 24, cx + w2, cy + 24), fill=SEP, width=P(2)); d.line(box(cx, cy + 24, cx, cy + h2), fill=SEP, width=P(2))
            tx(d, cx - w2 / 2, cy + 86, "Cancel", ui(38, 600, 92), BLUE, "mm"); tx(d, cx + w2 / 2, cy + 86, "Undo", ui(38, 800, 92), BLUE, "mm")
    tapper(d, SW - PADX - 76, ys[0], lt, t_tap)
    badge(d, SW / 2, SH - 86, "Shaking does nothing now", back((lt - t_tap - 0.3) / 0.3), icon="ok")
def shake_dx(lt, M):
    if 0.5 < lt < M[1] - 0.1:
        e = cl((lt - 0.5) / 0.15) * (1 - cl((lt - 1.25) / 0.5)); return 30 * e * math.sin((lt - 0.5) * 42)
    return 0
def reg_shake(T0, M, D):
    t_tap = M[1] + remain(M, D, 1.05) * 0.7; SFX.extend([(T0 + 0.5, "rattle"), (T0 + 1.0, "pop"), (T0 + M[1] - 0.05, "slide"), (T0 + t_tap, "click"), (T0 + t_tap + 0.3, "ding")])

# 3: Background App Refresh -> Wi-Fi
def demo_refresh(st, lt, M, D):
    m1 = M[1]; t_tap = m1 + remain(M, D, 1.05) * 0.68; g = cl((lt - t_tap) / 0.2)
    d = screen(st, "Background App Refresh", "Back")
    ys = group(d, NAV + 26, [("Off", "check", 0.0), ("Wi-Fi", "check", g), ("Wi-Fi & Cellular Data", "check", 1 - g)], hi=1, hip=cl((lt - m1) / 0.3))
    y0 = ys[2] + RH / 2 + 44; rr(d, PADX, y0, SW - PADX, y0 + 240, 26, fill=WHITE)             # mobile data meter (illustration)
    tx(d, PADX + 30, y0 + 50, "Mobile data used in the background", ui(31, 700, 92), TXT, "lm")
    tl = min(lt, t_tap); fill = 0.12 + 0.62 * cl(tl / max(0.1, t_tap)); bx0, bx1 = PADX + 30, SW - PADX - 30
    rr(d, bx0, y0 + 96, bx1, y0 + 136, 20, fill=(232, 232, 238)); rr(d, bx0, y0 + 96, bx0 + (bx1 - bx0) * fill, y0 + 136, 20, fill=lerp(CORAL, ON, g))
    for k in range(4):                                                                     # app dots that keep pinging
        cx = bx0 + 46 + k * 96; pul = (lt * 1.6 + k * 0.27) % 1.0
        rr(d, cx - 30, y0 + 160, cx + 30, y0 + 220, 16, fill=[(90, 150, 255), (255, 160, 70), (170, 110, 240), (80, 200, 170)][k])
        if g < 0.5: circ(d, cx + 26, y0 + 164, 8 + 12 * pul, outline=A(CORAL, 1 - pul), width=4)
    s_ = "Paused until Wi-Fi" if g > 0.5 else "Still refreshing..."
    tx(d, SW - PADX - 30, y0 + 190, s_, ui(31, 700, 92), ON if g > 0.5 else CORAL, "rm")
    tapper(d, SW - PADX - 190, ys[1], lt, t_tap)
def reg_refresh(T0, M, D):
    t_tap = M[1] + remain(M, D, 1.05) * 0.68; SFX.extend([(T0 + 0.7, "tick"), (T0 + 1.3, "tick"), (T0 + 1.9, "tick"), (T0 + t_tap, "click"), (T0 + t_tap + 0.3, "ding")])

# 2: Show Previews -> When Unlocked
def demo_previews(st, lt, M, D):
    m1 = M[1]; t_tap = m1 + remain(M, D, 1.05) * 0.7; g = cl((lt - t_tap) / 0.2)
    d = screen(st, "Show Previews", "Notifications")
    y0 = NAV + 20; rr(d, PADX, y0, SW - PADX, y0 + 250, 30, fill=(28, 34, 58))                 # mini lock screen
    tx(d, SW / 2, y0 + 34, "LOCK SCREEN", ui(24, 800, 92), (160, 170, 210), "mm")
    q = back((lt - 0.35) / 0.3) if lt > 0.35 else 0
    if q > 0:
        ny = y0 + 64 + (1 - min(1, q)) * 30; rr(d, PADX + 26, ny, SW - PADX - 26, ny + 160, 28, fill=A((245, 246, 252), min(1, q)))
        rr(d, PADX + 50, ny + 40, PADX + 130, ny + 120, 20, fill=ON); rr(d, PADX + 68, ny + 60, PADX + 112, ny + 92, 14, fill=WHITE)
        d.polygon([(P(PADX + 76), P(ny + 88)), (P(PADX + 74), P(ny + 104)), (P(PADX + 92), P(ny + 90))], fill=WHITE)
        if g < 0.5:
            a = 1 - g * 2; tx(d, PADX + 156, ny + 54, "Mom", ui(36, 800, 92), A(TXT, a), "lm"); tx(d, PADX + 156, ny + 106, "The door code is 4821", ui(35, 500, 92), A(TXT, a), "lm")
            pul = 0.5 + 0.5 * math.sin(lt * 7); rr(d, PADX + 148, ny + 80, PADX + 148 + tw("The door code is 4821", ui(35, 500, 92)) + 16, ny + 132, 10, outline=A(CORAL, 0.5 + 0.5 * pul), width=4)
        else:
            a = g * 2 - 1; tx(d, PADX + 156, ny + 54, "Messages", ui(36, 800, 92), A(TXT, a), "lm"); tx(d, PADX + 156, ny + 106, "Notification", ui(35, 500, 92), A(SUB, a), "lm")
    ys = group(d, y0 + 250 + 30, [("Always", "check", 1 - g), ("When Unlocked", "check", g), ("Never", "check", 0.0)], hi=1, hip=cl((lt - m1) / 0.3))
    tapper(d, SW - PADX - 200, ys[1], lt, t_tap)
    badge(d, SW / 2, SH - 2, "", 0)
def reg_previews(T0, M, D):
    t_tap = M[1] + remain(M, D, 1.05) * 0.7; SFX.extend([(T0 + 0.35, "ding2"), (T0 + t_tap, "click"), (T0 + t_tap + 0.25, "slide")])

# 1: Stolen Device Protection
def shield(d, cx, cy, s, fill, mark):
    pts = [(0, -1), (0.82, -0.68), (0.82, 0.1), (0.5, 0.66), (0, 1), (-0.5, 0.66), (-0.82, 0.1), (-0.82, -0.68)]
    d.polygon([(P(cx + x * s), P(cy + y * s)) for x, y in pts], fill=fill); check(d, cx, cy + 2, 1.0, mark)
def demo_stolen(st, lt, M, D):
    m1, m2 = M[1], M[2]; t_tap = m1 + (m2 - m1) * 0.6; v = cl((lt - t_tap) / 0.22); t_face = m2 + (D - 1.2 - m2) * 0.25
    d = screen(st, "Stolen Device Protection", "Back")
    ys = group(d, NAV + 26, [("Stolen Device Protection", "toggle", v)], hi=0, hip=cl((lt - 0.3) / 0.3) * (1 - cl((lt - m2) / 0.4)))
    q = ease((lt - t_tap - 0.2) / 0.35)
    if q > 0:
        yy = ys[0] + RH / 2 + 34 + (1 - q) * 30; im_a = q
        tx(d, PADX + 30, yy + 16, "REQUIRE SECURITY DELAY", ui(27, 600, 92), A(SUB, im_a), "lm")
        rr(d, PADX, yy + 44, SW - PADX, yy + 44 + RH * 2, 26, fill=A(WHITE, im_a))
        d.line(box(PADX + 30, yy + 44 + RH, SW - PADX, yy + 44 + RH), fill=SEP, width=P(2))
        tx(d, PADX + 30, yy + 44 + RH / 2, "Away from Familiar Locations", ui(37, 600, 92), A(TXT, im_a), "lm"); check(d, SW - PADX - 56, yy + 44 + RH / 2, im_a)
        tx(d, PADX + 30, yy + 44 + RH * 1.5, "Always", ui(37, 600, 92), A(TXT, im_a), "lm")
    tapper(d, SW - PADX - 76, ys[0], lt, t_tap)
    q = back((lt - t_face) / 0.35) if lt > t_face else 0
    if q > 0:                                                                              # "still needs your face" card
        y0 = SH - 196; h = 176 * min(1, q); rr(d, PADX, y0, SW - PADX, y0 + h, 30, fill=INK)
        if q > 0.7:
            cx, cy = PADX + 116, y0 + 88; sc = (lt - t_face) % 1.6 / 1.6
            for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                ln(d, [(cx + sx * 62, cy + sy * 30), (cx + sx * 62, cy + sy * 62), (cx + sx * 30, cy + sy * 62)], LIME, 7)
            circ(d, cx - 22, cy - 16, 7, fill=LIME); circ(d, cx + 22, cy - 16, 7, fill=LIME); ln(d, [(cx, cy - 12), (cx, cy + 10), (cx - 8, cy + 10)], LIME, 6)
            d.arc(box(cx - 28, cy + 2, cx + 28, cy + 40), 20, 160, fill=LIME, width=P(6))
            ln(d, [(cx - 70, cy - 62 + 124 * sc), (cx + 70, cy - 62 + 124 * sc)], A(WHITE, 0.7), 4)
            tx(d, PADX + 220, y0 + 58, "Face ID required", ui(44, 800, 92), LIME, "lm")
            tx(d, PADX + 220, y0 + 120, "No passcode fallback", ui(37, 600, 92), WHITE, "lm")
def reg_stolen(T0, M, D):
    m1, m2 = M[1], M[2]; t_tap = m1 + (m2 - m1) * 0.6; SFX.extend([(T0 + t_tap, "click"), (T0 + t_tap + 0.25, "slide"), (T0 + m2 + (D - 1.2 - m2) * 0.25, "lock")])

DEMOS = dict(ratings=demo_ratings, shake=demo_shake, refresh=demo_refresh, previews=demo_previews, stolen=demo_stolen)
REGS = dict(ratings=reg_ratings, shake=reg_shake, refresh=reg_refresh, previews=reg_previews, stolen=reg_stolen)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.0, "slide"))
        SFX.append((sg["t0"] + (1.12 if sg["it"]["n"] == 5 else 0.14), "click"))            # the number toggle flips on
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.0, "slide"))
for i in range(5): SFX.append((SEGS[-1]["t0"] + 0.75 + i * 0.09, "tick"))

def synth(kind):
    rng = np.random.default_rng({"tick": 1, "pop": 2, "ding": 3, "slide": 4, "click": 5, "lock": 6, "rattle": 7, "ding2": 8}[kind])
    if kind == "tick":
        n = int(0.05 * SR); x = np.arange(n) / SR; return (rng.normal(0, 1, n) * np.exp(-x * 260) * 0.4 + np.sin(2 * np.pi * 1200 * x) * np.exp(-x * 110)) * 0.16
    if kind == "click":                                                                    # a soft mechanical switch: two taps
        n = int(0.12 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); nz = nz - np.convolve(nz, np.ones(6) / 6, mode="same")
        e = np.exp(-x * 220) + 0.7 * np.exp(-np.maximum(0, x - 0.045) * 200) * (x > 0.045)
        return (nz * 0.5 + np.sin(2 * np.pi * 320 * x) * 0.6) * e * 0.42
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 380 + 420 * np.exp(-x * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.6 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1046.5 * x) + 0.5 * np.sin(2 * np.pi * 1568 * x)) * np.exp(-x * 8) * 0.15
    if kind == "ding2":
        n = int(0.5 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * 880 * x) * np.exp(-x * 14); b = np.zeros(n); k = int(0.11 * SR); b[k:] = np.sin(2 * np.pi * 1318.5 * x[:n - k]) * np.exp(-x[:n - k] * 12); return (a + b) * 0.17
    if kind == "lock":
        n = int(0.24 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * 1174.7 * x) * np.exp(-x * 28); b = np.zeros(n); k = int(0.08 * SR); b[k:] = np.sin(2 * np.pi * 1568 * x[:n - k]) * np.exp(-x[:n - k] * 24); return (a + b) * 0.2
    if kind == "rattle":
        n = int(0.7 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(10) / 10, mode="same")
        return nz * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * x)) ** 4 * np.sin(np.pi * x / x[-1]) * 1.1
    n = int(0.28 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2      # slide
    nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(30) / 30, mode="same") * e * 0.8
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 108 bpm, F major, electric-piano chord stabs (off-beat), round bass, soft kick, rim click on 2 and 4
BPM = 108; beat = 60 / BPM; mus = np.zeros(N + 3 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.22 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-xk * 30)) / SR) * np.exp(-xk * 15)
xr = np.arange(int(0.05 * SR)) / SR; rim = (np.sin(2 * np.pi * 1700 * xr) + 0.6 * np.sin(2 * np.pi * 2450 * xr)) * np.exp(-xr * 130)
xh = np.arange(int(0.03 * SR)) / SR; hat = np.random.default_rng(21).normal(0, 1, len(xh)) * np.exp(-xh * 160); hat = hat - np.convolve(hat, np.ones(4) / 4, mode="same")
CH = [[174.61, 220.0, 261.63, 329.63], [146.83, 174.61, 220.0, 261.63], [116.54, 174.61, 233.08, 293.66], [130.81, 164.81, 196.0, 233.08]]
BS = [87.31, 73.42, 58.27, 65.41]
xe = np.arange(int(beat * 1.4 * SR)) / SR; xb = np.arange(int(beat * 1.6 * SR)) / SR
def ep(f): return (np.sin(2 * np.pi * f * xe + 1.4 * np.exp(-xe * 9) * np.sin(2 * np.pi * f * 2 * xe)) * (1 + 0.12 * np.sin(2 * np.pi * 5 * xe))) * np.exp(-xe * 4.2) * np.minimum(1, xe * 300)
EP = [sum(ep(f * 2) for f in ch) / 4 for ch in CH]
for i in range(int(TOT / beat) + 1):
    tm = i * beat; bar = (i // 4) % 4; b = i % 4
    if b in (0, 2): add(tm, kick * (0.5 if b == 0 else 0.34))
    if b in (1, 3): add(tm, rim * 0.10)
    add(tm + beat / 2, hat * 0.10)
    if b == 0: add(tm, EP[bar] * 0.34)
    if b == 1: add(tm + beat / 2, EP[bar] * 0.24)
    if b == 3: add(tm, EP[bar] * 0.20)
    if b in (0, 2): add(tm + (beat / 2 if b == 2 else 0), np.sin(2 * np.pi * BS[bar] * xb) * np.exp(-xb * 3.4) * np.minimum(1, xb * 200) * 0.26)
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max(); mpart = mus * env * duck * 0.66; fpart = fx * 0.30
mx = np.tanh((vn + mpart + fpart) * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
sp = vabs > 0.02
def db(x): return round(20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2))))), 1)
print("voice dB", db(vn[sp]), "music under voice dB", db(mpart[sp]), "mix rms dB", db(mx), "peak", round(float(np.abs(mx).max()), 2))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H))); _bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(EMER, DEEP, (y / P(H)) ** 0.85))
BG = BG.convert("RGBA")
def gear(d, cx, cy, r, rot, col, wdt):
    n = 10; pts = []
    for k in range(n * 4):
        a = rot + k * math.pi * 2 / (n * 4); rr_ = r if (k % 4) in (0, 1) else r * 0.8
        pts.append((cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)))
    ln(d, pts + [pts[0]], col, wdt); circ(d, cx, cy, r * 0.42, outline=col, width=wdt)
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (bx, by, w_, h_) in enumerate(((700, 250, 420, 220), (40, 1560, 520, 270), (640, 1300, 300, 160))):
        x = bx + 40 * math.sin(t * 0.3 + k * 2); y = by + 26 * math.cos(t * 0.26 + k)
        rr(d, x, y, x + w_, y + h_, h_ / 2, outline=(255, 255, 255, 26), width=6)
        v = 0.5 + 0.5 * math.sin(t * 0.7 + k * 1.9); kx = mix(x + h_ / 2, x + w_ - h_ / 2, eio(v)); circ(d, kx, y + h_ / 2, h_ / 2 - 22, fill=(255, 255, 255, 20))
    gear(d, 960, 1760, 250, t * 0.16, (255, 255, 255, 30), 6); gear(d, 80, 60, 150, -t * 0.22, (255, 255, 255, 22), 5)
    im.alpha_composite(lay); return im

CAPX = 500
def captions(d, caps, lt, y=1412):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = hd(72, 900); s = chunk.upper(); wv = tw(s, f)
            while wv > 790: f = hd(int(f.size / S) - 3, 900); wv = tw(s, f)
            x0 = CAPX - wv / 2; sc = 0.94 + 0.06 * ease(p)
            rr(d, x0 - 36, y - 62 * sc, x0 + wv + 36, y + 62 * sc, 30, fill=INK, outline=A(LIME, 0.9), width=4)
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                cur = i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1)
                tx(d, x, y - 2, w, f, LIME if cur else WHITE, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt):
    s = "5 IPHONE SETTINGS TO CHANGE"; f = hd(40, 900); wv = tw(s, f)
    rr(d, 60, 76, 60 + wv + 52, 150, 37, fill=LIME); tx(d, 86, 113, s, f, INK, "lm")
    for i in range(5):                                                                     # progress: five mini toggles
        on = i < 6 - it["n"]; x = 60 + i * 96; y = 196; v = 1.0 if (on and i < 5 - it["n"]) else (eio((lt - 0.25) / 0.25) if on else 0.0)
        rr(d, x, y - 20, x + 78, y + 20, 20, fill=lerp((4, 70, 52), LIME, v)); circ(d, mix(x + 20, x + 58, v), y, 15, fill=WHITE)
    # the number rides on the knob of a big toggle
    x0, y0, w_, h_ = 60, 250, 300, 172; v = eio((lt - 0.08) / 0.3)
    rr(d, x0, y0, x0 + w_, y0 + h_, h_ / 2, fill=lerp((4, 60, 46), INK, v), outline=A(WHITE, 0.9), width=5)
    kx = mix(x0 + h_ / 2, x0 + w_ - h_ / 2, v); circ(d, kx, y0 + h_ / 2, h_ / 2 - 14, fill=lerp(WHITE, LIME, v))
    tx(d, kx - 1, y0 + h_ / 2 - 2, str(it["n"]), hd(118, 900), INK, "mm")
    nx = 392
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(72)
        while tw(line, ft) > 950 - nx: ft = hd(int(ft.size / S) - 3)
        tx(d, nx + (1 - q) * 70, 296 + i * 84, line, ft, A(WHITE if i == 0 else LIME, q), "lm")
    fs = 31
    def total(fs_): return sum(tw(c, ui(fs_, 700, 88)) + 36 for c in it["path"]) + 34 * (len(it["path"]) - 1)
    while total(fs) > 884 and fs > 22: fs -= 1
    x = 60; y = 506; n = len(it["path"]); f = ui(fs, 700, 88)
    for i, ch in enumerate(it["path"]):
        q = back((lt - 0.4 - i * 0.16) / 0.25)
        if q <= 0: continue
        wv = tw(ch, f) + 36; last = i == n - 1
        rr(d, x, y - 30 * min(1, q), x + wv, y + 30 * min(1, q), 30, fill=LIME if last else A(INK, 0.72))
        if q > 0.6: tx(d, x + 18, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 4
        if not last and q > 0.6: tx(d, x + 3, y - 3, "›", ui(38, 800), A(WHITE, 0.9), "lm"); x += 26

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(40), fill=255)
def stage_img(sg, lt):
    st = Image.new("RGB", (P(SW), P(SH)), PAPER); DEMOS[sg["it"]["kind"]](st, lt, sg["marks"], sg["d"]); return st
def frame(t):
    si = next((i for i, s in enumerate(SEGS) if s["t0"] <= t < s["t0"] + s["d"]), len(SEGS) - 1)
    sg = SEGS[si]; lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        st = stage_img(sg, lt)
        if it["n"] != 5 and lt < 0.34:                                                     # settings-style push from the right
            g = eio(lt / 0.34); prev = SEGS[si - 1]; old = stage_img(prev, prev["d"] - 0.01); cmb = Image.new("RGB", st.size, PAPER)
            cmb.paste(old, (-int(P(SW) * g * 0.35), 0)); cmb.paste(Image.new("RGB", st.size, (0, 0, 0)), (0, 0), Image.new("L", st.size, int(70 * g)))
            cmb.paste(st, (int(P(SW) * (1 - g)), 0)); st = cmb
        st = st.convert("RGBA"); st.putalpha(RMASK)
        dx = shake_dx(lt, sg["marks"]) if it["kind"] == "shake" else 0
        if dx: st = st.rotate(dx * 0.05, resample=Image.BICUBIC)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 22, SX0 + SW - 4, SY0 + SH + 28), P(40), fill=(0, 30, 22, 170))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(16)))); L.alpha_composite(st, (P(SX0 + dx), P(SY0)))
        d = ImageDraw.Draw(L); rr(d, SX0 - 4 + dx, SY0 - 4, SX0 + SW + 4 + dx, SY0 + SH + 4, 44, outline=A(INK, 1), width=6)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1512, "Illustration, not a real screen", ui(25, 600), A(WHITE, 0.62), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 500, 300 + i * 150 + (1 - q) * 50, line, hd(128), A(LIME if i == 2 else WHITE, q), "mm")
        for i in range(5):                                                                 # five toggles flip on
            v = eio((lt - 0.75 - i * 0.09) / 0.25); x = 86 + i * 170; y = 800
            rr(d, x, y - 44, x + 150, y + 44, 44, fill=lerp((4, 60, 46), INK, v), outline=A(WHITE, 0.9), width=4)
            kx = mix(x + 44, x + 106, v); circ(d, kx, y, 33, fill=lerp(WHITE, LIME, v)); tx(d, kx, y - 1, str(5 - i), hd(40), INK, "mm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 500 - 330, 940, 500 + 330, 940 + 116 * min(1, q), 58, fill=LIME)
            if q > 0.6: tx(d, 500, 996, "COMMENT BELOW", hd(60), INK, "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:
            y0 = 1150 + (1 - q) * 40
            rr(d, 60, y0, 940, y0 + 250, 40, fill=A(WHITE, q)); rr(d, 60, y0, 940, y0 + 250, 40, outline=A(INK, q), width=6)
            tx(d, 88, y0 + 78, "Full guide:", hd(60), A(EMER, q), "lm")
            f = ui(44, 800, 88)
            while tw(URL, f) > 824: f = ui(int(f.size / S) - 1, 800, 88)
            tx(d, 88, y0 + 172, URL, f, A(INK, q), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "thumb":                                       # PIL fallback only; the real thumbnail is made in Canva
        frame(SEGS[4]["t0"] + SEGS[4]["marks"][2] + 0.2).save(f"{O}/thumb_fallback.jpg", quality=92); sys.exit()
    nf = int(TOT * FPS); NP = 2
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
