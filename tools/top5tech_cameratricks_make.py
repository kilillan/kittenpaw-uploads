import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
# Top5tech: 5 iPhone camera tricks (gestures inside the Camera app, not Settings toggles).
# Look: "golden hour" - dusk violet to magenta to orange sky field, focus-box yellow accents, drifting viewfinder
# brackets, Roboto Black Italic headlines + Source Sans 3 UI. A drawn landscape viewfinder fills the stage and every
# trick is acted out on it (swipe, hold ring, focus box, exposure drag, record + lock). Number sits in a lens ring.
# Captions: white pill, the spoken word gets a yellow highlighter block. Cut: two shutter bars open over the stage.
# Music: 100 bpm marimba plucks + shaker, shutter clicks on the actions. Count-down #5 -> #1. Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_cameratricks"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
RBI = f"{GF}/roboto/Roboto-Italic[wdth,wght].ttf"; SS3 = f"{GF}/sourcesans3/SourceSans3[wght].ttf"
_fc = {}
def hd(sz, wg=900, wd=88):
    k = ("h", sz, wg, wd)
    if k not in _fc:
        f = ImageFont.truetype(RBI, int(sz * S)); f.set_variation_by_axes([wg, wd]); _fc[k] = f
    return _fc[k]
def ui(sz, wg=700):
    k = ("u", sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(SS3, int(sz * S)); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]
DUSK = (44, 18, 84); MAG = (196, 48, 110); ORG = (255, 138, 60); YEL = (255, 214, 10); WHITE = (255, 255, 255)
INK = (24, 12, 44); REC = (255, 59, 48); CYAN = (96, 222, 255); GREY = (150, 140, 170)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["CAMERA IN", "ONE SWIPE"], kind="lock", path=["Lock Screen", "Swipe left"],
      sents=[("Five iPhone camera tricks hiding in plain sight.", ["5 iPhone", "camera tricks", "hiding in", "plain sight."]),
             ("Five. Swipe left on the Lock Screen and the camera is open.", ["Five.", "Swipe left on", "the Lock Screen", "and the camera", "is open."])]),
 dict(n=4, title=["THE HIDDEN", "CONTROL TRAY"], kind="tray", path=["Camera", "Swipe up from the modes"],
      sents=[("Four. Swipe up from the camera modes.", ["Four.", "Swipe up from", "the camera modes."]),
             ("A tray slides out, with flash, exposure and a timer.", ["A tray slides out,", "with flash,", "exposure", "and a timer."])]),
 dict(n=3, title=["LOCK YOUR", "FOCUS"], kind="aelock", path=["Touch and hold the subject", "AE/AF Lock"],
      sents=[("Three. Touch and hold your subject until you see A E, A F Lock.", ["Three.", "Touch and hold", "your subject", "until you see", "AE/AF Lock."]),
             ("Now focus and brightness stay put, even when you move.", ["Now focus", "and brightness", "stay put,", "even when", "you move."])]),
 dict(n=2, title=["FIX A DARK", "PHOTO"], kind="expo", path=["Tap to focus", "Drag up or down beside the box"],
      sents=[("Two. Photo too dark?", ["Two.", "Photo too dark?"]),
             ("Tap to focus, then drag up, right beside the yellow box.", ["Tap to focus,", "then drag up,", "right beside", "the yellow box."])]),
 dict(n=1, title=["VIDEO WITHOUT", "SWITCHING"], kind="video", path=["Hold the Shutter", "Slide onto the lock"],
      sents=[("One, and it's my favorite.", ["One,", "my favorite."]),
             ("Don't switch to video. Just hold the shutter and it starts recording.", ["Don't switch", "to video.", "Just hold", "the shutter", "and it starts", "recording."]),
             ("Slide it onto the lock to keep filming, hands free.", ["Slide it", "onto the lock", "to keep filming,", "hands free."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-camera-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.17, lang="en-us"); return trim(a.astype(np.float32))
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
    a, caps, marks, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.2, 0.14, 0.7 if it["n"] > 1 else 1.0)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.2, 0.1, 2.7); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2), [(round(s["t0"], 2), [round(m, 2) for m in s["marks"]]) for s in SEGS])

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
def circ(d, x, y, r, fill=None, outline=None, width=0):
    if r <= 0: return
    d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=P(width) if width else 0)
def ln(d, pts, fill, width): d.line([(P(x), P(y)) for x, y in pts], fill=fill, width=P(width), joint="curve")

# ---------- stage (local coordinates 0..SW, 0..SH) ----------
SX0, SY0, SW, SH = 60, 590, 880, 710
BAR = 200                                    # camera bar height at the bottom of the viewfinder
def make_scene():
    w, h = SW + 200, SH; im = Image.new("RGB", (P(w), P(h))); d = ImageDraw.Draw(im)
    for y in range(P(h)):
        u = y / P(h); c = lerp((70, 120, 220), (255, 190, 150), u / 0.62) if u < 0.62 else (60, 110, 150)
        d.line([(0, y), (P(w), y)], fill=c)
    circ(d, 760, 230, 70, fill=(255, 238, 190)); circ(d, 760, 230, 52, fill=(255, 250, 225))
    for (cx, cy, r) in ((200, 150, 46), (255, 140, 60), (320, 156, 44), (560, 96, 34), (610, 90, 44), (665, 100, 32)):
        circ(d, cx, cy, r, fill=(255, 244, 240))
    d.polygon([(P(x), P(y)) for x, y in ((0, 440), (180, 300), (330, 380), (520, 250), (720, 370), (900, 290), (w, 400), (w, 440))], fill=(92, 78, 150))
    d.polygon([(P(x), P(y)) for x, y in ((0, 440), (140, 380), (400, 410), (640, 360), (880, 420), (w, 390), (w, 440))], fill=(58, 104, 110))
    d.rectangle(box(0, 440, w, h), fill=(70, 134, 170))
    for i in range(9):
        y = 470 + i * 26; d.line(box(120 + (i * 97) % 500, y, 300 + (i * 97) % 500, y), fill=(140, 190, 215), width=P(4))
    d.polygon([(P(x), P(y)) for x, y in ((0, h), (0, 520), (260, 470), (560, 540), (700, h))], fill=(44, 92, 70))
    d.rectangle(box(318, 300, 346, 500), fill=(84, 54, 44))                      # the subject: a tree
    for (cx, cy, r) in ((332, 250, 92), (270, 300, 62), (396, 304, 64), (332, 190, 60)):
        circ(d, cx, cy, r, fill=(36, 132, 86))
    for (cx, cy, r) in ((300, 230, 40), (360, 200, 30)): circ(d, cx, cy, r, fill=(60, 160, 104))
    return im
SCENE = make_scene()
TREE = (332, 250)                             # subject position in scene coords (pan 0 -> scene x offset 100)
def lock_wall():
    im = Image.new("RGB", (P(SW), P(SH))); d = ImageDraw.Draw(im)
    for y in range(P(SH)): d.line([(0, y), (P(SW), y)], fill=lerp((26, 30, 86), (130, 60, 150), y / P(SH)))
    for (cx, cy, r, a) in ((160, 560, 220, 40), (760, 120, 180, 30)):
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); circ(ImageDraw.Draw(o), cx, cy, r, fill=(255, 255, 255, a)); im.paste(o, (0, 0), o)
    return im
WALL = lock_wall()
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 48 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(70 * alpha)))
    circ(d, x, y, r, fill=WHITE + (int(150 * alpha),), outline=CYAN + (int(255 * alpha),), width=7)
def ripple(d, x, y, p, col=YEL):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 36 + 90 * ease(p), outline=col + (int(255 * (1 - p) ** 1.5),), width=7)
def focusbox(d, x, y, q, sz=150):
    if q <= 0: return
    s = sz * (1 + 0.6 * (1 - min(1, q))); a = int(255 * cl(q * 1.5))
    rr(d, x - s / 2, y - s / 2, x + s / 2, y + s / 2, 6, outline=YEL + (a,), width=5)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        ln(d, [(x + dx * s / 2, y + dy * s / 2), (x + dx * (s / 2 - 16), y + dy * (s / 2 - 16))], YEL + (a,), 5)
def sunicon(d, x, y, r=17, col=YEL):
    circ(d, x, y, r * 0.52, fill=col)
    for k in range(8):
        a = k * math.pi / 4; ln(d, [(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78), (x + math.cos(a) * r * 1.12, y + math.sin(a) * r * 1.12)], col, 4)
def icon(d, kind, x, y, col):
    if kind == "Flash": d.polygon([(P(x + a), P(y + b)) for a, b in ((4, -24), (-14, 4), (-2, 4), (-6, 24), (14, -6), (2, -6))], fill=col)
    elif kind == "Exposure":
        circ(d, x, y, 22, outline=col, width=5); ln(d, [(x - 12, y - 6), (x - 2, y - 6)], col, 4); ln(d, [(x - 7, y - 11), (x - 7, y - 1)], col, 4); ln(d, [(x + 2, y + 8), (x + 12, y + 8)], col, 4)
    elif kind == "Timer":
        circ(d, x, y + 2, 21, outline=col, width=5); ln(d, [(x, y + 2), (x + 9, y - 8)], col, 5); ln(d, [(x - 7, y - 26), (x + 7, y - 26)], col, 5)
    else: rr(d, x - 22, y - 16, x + 22, y + 16, 5, outline=col, width=5)
def camera(st, pan=0.0, bright=0.0, modes=1.0, shutter="photo", rec=0.0):
    """Paint the viewfinder on stage image st; returns a draw. pan in px, bright -1..1."""
    x = int(P(100 + pan)); sc = SCENE.crop((x, 0, x + P(SW), P(SH)))
    if abs(bright) > 0.01: sc = ImageEnhance.Brightness(sc).enhance(1 + bright)
    st.paste(sc, (0, 0)); d = ImageDraw.Draw(st, "RGBA")
    d.rectangle(box(0, SH - BAR, SW, SH), fill=(10, 8, 16, 205))
    for k in (1, 2):                                                           # rule-of-thirds hints, very faint
        d.line(box(SW * k / 3, 0, SW * k / 3, SH - BAR), fill=(255, 255, 255, 26), width=P(2))
    if modes > 0.02:
        a = int(255 * modes)
        for i, nm in enumerate(("VIDEO", "PHOTO", "PORTRAIT")):
            tx(d, SW / 2 + (i - 1) * 200, SH - BAR + 34, nm, ui(27, 700), (YEL if i == 1 else WHITE) + (a if i == 1 else int(a * .6),), "mm")
    cx, cy = SW / 2, SH - 82
    circ(d, cx, cy, 52, outline=WHITE, width=6)
    if shutter == "photo": circ(d, cx, cy, 41, fill=lerp(WHITE, REC, rec))
    else: rr(d, cx - 20, cy - 20, cx + 20, cy + 20, 8, fill=REC)
    rr(d, 54, SH - 118, 126, SH - 46, 12, fill=(120, 150, 190)); rr(d, 54, SH - 118, 126, SH - 46, 12, outline=WHITE, width=3)
    return d
def recpill(d, secs, a=1.0):
    if a <= 0.02: return
    s = f"00:00:{int(secs):02d}"; f = ui(34, 700); wv = tw(s, f) + 70
    rr(d, SW / 2 - wv / 2, 26, SW / 2 + wv / 2, 86, 30, fill=REC + (int(240 * a),))
    circ(d, SW / 2 - wv / 2 + 28, 56, 8, fill=WHITE + (int(255 * a * (0.4 + 0.6 * (int(secs * 2) % 2))),))
    tx(d, SW / 2 + 14, 55, s, f, WHITE + (int(255 * a),), "mm")

SFX = []
def demo_lock(st, lt, M, D):
    m1 = M[1]; t1 = 0.5; t2 = m1 + (D - 0.7 - m1) * 0.42; tb = m1 - 0.35
    s = eio((lt - t1) / 0.4) * (1 - eio((lt - tb) / 0.3)) + eio((lt - t2) / 0.4)
    cam = Image.new("RGB", st.size); camera(cam, pan=10 * math.sin(lt))
    lk = WALL.copy(); d = ImageDraw.Draw(lk, "RGBA")
    tx(d, SW / 2, 96, "Saturday, December 12", ui(34, 600), WHITE + (220,), "mm")
    tx(d, SW / 2, 230, "9:41", hd(190, 800, 100), WHITE, "mm")
    rr(d, 60, 400, SW - 60, 500, 28, fill=(255, 255, 255, 50)); circ(d, 116, 450, 26, fill=(255, 255, 255, 120))
    rr(d, 164, 428, 520, 444, 8, fill=(255, 255, 255, 150)); rr(d, 164, 458, 420, 472, 7, fill=(255, 255, 255, 90))
    circ(d, SW - 100, SH - 100, 46, fill=(255, 255, 255, 60)); rr(d, SW - 124, SH - 116, SW - 76, SH - 84, 8, outline=WHITE, width=4); circ(d, SW - 100, SH - 100, 9, outline=WHITE, width=4)
    circ(d, 100, SH - 100, 46, fill=(255, 255, 255, 60))
    off = int(P(SW * s)); st.paste(lk, (-off, 0)); st.paste(cam, (P(SW) - off, 0))
    d = ImageDraw.Draw(st, "RGBA")
    for ts in (t1, t2):
        u = (lt - (ts - 0.25)) / 0.6
        if -0.2 < u < 1.3:
            a = cl((u + 0.2) / 0.2) * (1 - cl((u - 1.0) / 0.25)); fx_ = mix(700, 200, eio(u)); fy_ = 480 + 20 * math.sin(u * 3)
            for k in range(1, 5): circ(d, fx_ + k * 34 * math.sin(math.pi * cl(u)), fy_, 40 - k * 6, fill=CYAN + (int(60 * a / k),))
            finger(d, fx_, fy_, 1.0, a)
def reg_lock(T0, M, D):
    m1 = M[1]; SFX.extend([(T0 + 0.5, "slide"), (T0 + 0.85, "shutter"), (T0 + m1 + (D - 0.7 - m1) * 0.42, "slide"), (T0 + m1 + (D - 0.7 - m1) * 0.42 + 0.38, "shutter")])

def demo_tray(st, lt, M, D):
    m1 = M[1]; t_sw = 0.75; span = D - 0.7 - m1; t_tap = m1 + span * 0.78
    up = back((lt - t_sw - 0.12) / 0.4) if lt > t_sw + 0.12 else 0
    d = camera(st, pan=14 * math.sin(lt * 0.8), modes=1 - cl(up * 1.5))
    names = ["Flash", "Exposure", "Timer", "Aspect"]; ty = SH - BAR - 150 * min(up, 1.06) + 150
    if up > 0.02:
        y0 = SH - BAR - 190 * up
        rr(d, 24, y0, SW - 24, SH - BAR + 60, 40, fill=(18, 14, 30, 235))
        hi = -1
        if lt > m1:
            u = (lt - m1) / max(0.1, span)
            hi = 0 if 0.30 < u < 0.48 else 1 if 0.48 <= u < 0.66 else 2 if u >= 0.66 else -1
        for i, nm in enumerate(names):
            cx = 24 + (SW - 48) * (i + 0.5) / 4; cy = y0 + 76; on = i == hi
            circ(d, cx, cy, 48 + (5 if on else 0), fill=YEL if on else (255, 255, 255, 40))
            icon(d, nm, cx, cy, INK if on else WHITE)
            tx(d, cx, cy + 82, nm, ui(29, 700), YEL if on else WHITE + (210,), "mm")
        q = back((lt - t_tap - 0.1) / 0.3)
        if q > 0:
            cx = 24 + (SW - 48) * 2.5 / 4; wv = 330
            rr(d, cx - wv / 2, y0 - 26 - 84 * min(1, q), cx + wv / 2, y0 - 26, 42, fill=WHITE)
            if q > 0.6:
                for i, s_ in enumerate(("3s", "5s", "10s")):
                    xx = cx - 108 + i * 108
                    if i == 1: rr(d, xx - 46, y0 - 100, xx + 46, y0 - 36, 32, fill=YEL)
                    tx(d, xx, y0 - 69, s_, ui(36, 800), INK, "mm")
    u = (lt - (t_sw - 0.2)) / 0.6                                              # swipe-up finger
    if -0.2 < u < 1.3:
        a = cl((u + 0.2) / 0.2) * (1 - cl((u - 1.0) / 0.25)); fy_ = mix(SH - BAR + 34, SH - BAR - 230, eio(u))
        for k in range(1, 5): circ(d, SW / 2, fy_ + k * 30 * math.sin(math.pi * cl(u)), 40 - k * 6, fill=CYAN + (int(60 * a / k),))
        finger(d, SW / 2, fy_, 1.0, a)
    u = (lt - (t_tap - 0.3)) / 0.3                                             # tap on Timer
    if 0 < u < 2.2:
        a = cl(u) * (1 - cl((u - 1.5) / 0.5)); cx = 24 + (SW - 48) * 2.5 / 4
        finger(d, cx + 30 * (1 - eio(u)), SH - BAR - 114 + 60 * (1 - eio(u)), 1.0 if u > 1 else 0.3, a)
        ripple(d, cx, SH - BAR - 114, (lt - t_tap) / 0.5)
def reg_tray(T0, M, D):
    m1 = M[1]; span = D - 0.7 - m1
    SFX.extend([(T0 + 0.75, "slide"), (T0 + 1.0, "pop"), (T0 + m1 + span * 0.30, "tick"), (T0 + m1 + span * 0.48, "tick"), (T0 + m1 + span * 0.66, "tick"), (T0 + m1 + span * 0.78, "pop")])

def demo_aelock(st, lt, M, D):
    m1 = M[1]; t_h = 0.8; t_l = 1.9
    pan = 0.0
    if lt > m1 + 0.3: pan = 70 * math.sin((lt - m1 - 0.3) * 2.4) * cl((lt - m1 - 0.3) / 0.4)
    d = camera(st, pan=pan)
    fx_, fy_ = TREE[0] - 100, TREE[1] + 10
    q = back((lt - t_l) / 0.3) if lt > t_l else 0
    focusbox(d, fx_, fy_, q, 190)
    if q > 0.2:
        pul = 0.5 + 0.5 * math.sin((lt - t_l) * 6); s_ = "AE/AF LOCK"; f = ui(36, 800); wv = tw(s_, f) + 56
        rr(d, SW / 2 - wv / 2, 30, SW / 2 + wv / 2, 96, 12, fill=lerp(YEL, (255, 236, 130), pul)); tx(d, SW / 2, 62, s_, f, INK, "mm")
    if t_h - 0.3 < lt < t_l + 0.35:
        a = cl((lt - t_h + 0.3) / 0.2) * (1 - cl((lt - t_l - 0.1) / 0.25)); finger(d, fx_ + 40, fy_ + 50, 1.0 if lt > t_h else 0.2, a)
        hp = cl((lt - t_h) / (t_l - t_h))
        if hp > 0: d.arc(box(fx_ + 40 - 72, fy_ + 50 - 72, fx_ + 40 + 72, fy_ + 50 + 72), -90, -90 + 360 * hp, fill=YEL + (255,), width=P(10))
    ripple(d, fx_, fy_, (lt - t_l) / 0.6)
    if lt > m1 + 0.3:                                                          # "you move" arrows
        a = int(200 * cl((lt - m1 - 0.3) / 0.3)); dr = 1 if math.cos((lt - m1 - 0.3) * 2.4) > 0 else -1
        x = SW / 2 + 250; y = SH - BAR - 60
        ln(d, [(x - 40 * dr, y), (x + 40 * dr, y)], WHITE + (a,), 8); ln(d, [(x + 18 * dr, y - 20), (x + 40 * dr, y), (x + 18 * dr, y + 20)], WHITE + (a,), 8)
def reg_aelock(T0, M, D): SFX.extend([(T0 + 0.8, "tick"), (T0 + 1.9, "lock")])

def demo_expo(st, lt, M, D):
    m1 = M[1]; span = D - 0.7 - m1; t_tap = m1 + 0.25; t_d0 = m1 + span * 0.42; t_d1 = m1 + span * 0.85
    g = eio((lt - t_d0) / (t_d1 - t_d0)); br = mix(-0.58, 0.12, g)
    d = camera(st, pan=8 * math.sin(lt), bright=br)
    fx_, fy_ = TREE[0] - 100, TREE[1] + 10; q = back((lt - t_tap) / 0.3) if lt > t_tap else 0
    focusbox(d, fx_, fy_, q, 170)
    if q > 0.3:
        sx = fx_ + 130; ln(d, [(sx, fy_ - 120), (sx, fy_ + 120)], YEL + (150,), 4)
        sy = mix(fy_ + 50, fy_ - 80, g); circ(d, sx, sy, 26, fill=(10, 8, 16, 200)); sunicon(d, sx, sy)
    a = cl((lt - t_tap + 0.25) / 0.2) * (1 - cl((lt - t_tap - 0.2) / 0.2)); finger(d, fx_ + 20, fy_ + 30, 1.0 if lt > t_tap else 0.2, a)
    a = cl((lt - t_d0 + 0.3) / 0.2) * (1 - cl((lt - t_d1 - 0.15) / 0.25))
    if a > 0:
        fy2 = mix(fy_ + 110, fy_ - 20, g)
        for k in range(1, 4): circ(d, fx_ + 250, fy2 + k * 26 * math.sin(math.pi * g), 38 - k * 7, fill=CYAN + (int(60 * a / k),))
        finger(d, fx_ + 250, fy2, 1.0, a)
    if lt < m1 + 0.1 or g < 0.15:
        aa = int(230 * (1 - cl(g / 0.15))); s_ = "Too dark"; f = ui(34, 700); wv = tw(s_, f) + 50
        rr(d, SW - wv - 40, 30, SW - 40, 92, 31, fill=(10, 8, 16, aa)); tx(d, SW - 40 - wv / 2, 60, s_, f, WHITE + (aa,), "mm")
    if g > 0.9:
        aa = int(255 * cl((g - 0.9) / 0.1)); s_ = "Brighter"; f = ui(34, 800); wv = tw(s_, f) + 50
        rr(d, SW - wv - 40, 30, SW - 40, 92, 31, fill=YEL + (aa,)); tx(d, SW - 40 - wv / 2, 60, s_, f, INK + (aa,), "mm")
def reg_expo(T0, M, D):
    m1 = M[1]; span = D - 0.7 - m1; SFX.extend([(T0 + m1 + 0.25, "pop"), (T0 + m1 + span * 0.42, "slide"), (T0 + m1 + span * 0.85, "ding")])

def demo_video(st, lt, M, D):
    m1, m2 = M[1], M[2]; t_h = m1 + (m2 - m1) * 0.42; t_s = m2 + 0.15; t_k = m2 + (D - 1.0 - m2) * 0.45
    rec = cl((lt - t_h) / 0.15); locked = lt > t_k
    d = camera(st, pan=(30 * (lt - t_h) if lt > t_h else 0) % 60 if False else 18 * math.sin(lt * 0.9), shutter="stop" if locked else "photo", rec=rec, modes=1 - rec)
    if lt > t_h:                                                               # something moves, so it reads as video
        for k in range(3):
            bx = (120 + k * 150 + (lt - t_h) * 120) % (SW + 100) - 50; by = 150 + k * 34 + 10 * math.sin(lt * 5 + k)
            wg = 12 * math.sin(lt * 11 + k); ln(d, [(bx - 20, by - wg), (bx, by), (bx + 20, by - wg)], INK + (220,), 5)
        recpill(d, 1 + (lt - t_h), rec)
    cx, cy = SW / 2, SH - 82; lx = cx + 190
    if rec > 0 and not locked:
        circ(d, lx, cy, 36, fill=(255, 255, 255, 50)); rr(d, lx - 13, cy - 4, lx + 13, cy + 18, 5, fill=WHITE); d.arc(box(lx - 10, cy - 20, lx + 10, cy + 4), 180, 360, fill=WHITE, width=P(5))
    if locked:
        q = back((lt - t_k) / 0.3); circ(d, lx, cy, 34 * min(q, 1.1), fill=WHITE)
        s_ = "Recording, hands free"; f = ui(32, 700); wv = tw(s_, f) + 50; a = int(255 * cl((lt - t_k - 0.2) / 0.3))
        rr(d, SW / 2 - wv / 2, SH - BAR - 80, SW / 2 + wv / 2, SH - BAR - 22, 29, fill=(10, 8, 16, int(a * .85))); tx(d, SW / 2, SH - BAR - 52, s_, f, WHITE + (a,), "mm")
    mv = eio((lt - t_s) / (t_k - t_s - 0.05)); a = cl((lt - t_h + 0.35) / 0.2) * (1 - cl((lt - t_k - 0.1) / 0.3))
    if a > 0:
        fx_ = mix(cx, lx, mv); finger(d, fx_ + 12, cy + 14, 1.0 if lt > t_h else 0.2, a)
        if t_h < lt < t_s: d.arc(box(cx - 70, cy - 70, cx + 70, cy + 70), -90, -90 + 360 * cl((lt - t_h) / 0.7), fill=YEL + (255,), width=P(9))
    ripple(d, lx, cy, (lt - t_k) / 0.5, WHITE)
def reg_video(T0, M, D):
    m1, m2 = M[1], M[2]; SFX.extend([(T0 + m1 + (m2 - m1) * 0.42, "beep"), (T0 + m2 + 0.15, "slide"), (T0 + m2 + (D - 1.0 - m2) * 0.45, "lock")])

DEMOS = dict(lock=demo_lock, tray=demo_tray, aelock=demo_aelock, expo=demo_expo, video=demo_video)
REGS = dict(lock=reg_lock, tray=reg_tray, aelock=reg_aelock, expo=reg_expo, video=reg_video)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.02, "shutter"))
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.02, "shutter"))

def synth(kind):
    rng = np.random.default_rng(abs(hash(kind)) % 9999 if False else {"tick": 1, "pop": 2, "ding": 3, "slide": 4, "shutter": 5, "lock": 6, "beep": 7}[kind])
    if kind == "tick":
        n = int(0.05 * SR); x = np.arange(n) / SR; return (rng.normal(0, 1, n) * np.exp(-x * 240) * 0.5 + np.sin(2 * np.pi * 900 * x) * np.exp(-x * 90)) * 0.22
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 480 + 520 * np.exp(-x * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.6 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1174.7 * x) + 0.5 * np.sin(2 * np.pi * 1760 * x)) * np.exp(-x * 8) * 0.15
    if kind == "beep":
        n = int(0.14 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * 1046.5 * x) * np.minimum(1, x * 200) * np.exp(-x * 12) * 0.22
    if kind == "lock":
        n = int(0.2 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * 1318.5 * x) * np.exp(-x * 30); b = np.zeros(n); k = int(0.07 * SR); b[k:] = np.sin(2 * np.pi * 1760 * x[:n - k]) * np.exp(-x[:n - k] * 30); return (a + b) * 0.2
    if kind == "shutter":
        n = int(0.16 * SR); x = np.arange(n) / SR; nz = rng.normal(0, 1, n); e = np.exp(-x * 160) + 0.8 * np.exp(-np.maximum(0, x - 0.07) * 150) * (x > 0.07)
        return (nz - np.convolve(nz, np.ones(5) / 5, mode="same")) * e * 0.5
    n = int(0.3 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2      # slide
    nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(26) / 26, mode="same") * e * 0.9
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 100 bpm, D major, marimba-like plucks over a soft kick, shaker and a warm bass
BPM = 100; beat = 60 / BPM; mus = np.zeros(N + 2 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.2 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(52 + 80 * np.exp(-xk * 36)) / SR) * np.exp(-xk * 17)
xs = np.arange(int(0.06 * SR)) / SR; shk = np.random.default_rng(11).normal(0, 1, len(xs)) * np.minimum(1, xs * 120) * np.exp(-xs * 70)
shk = shk - np.convolve(shk, np.ones(8) / 8, mode="same")
ROOTS = [146.83, 123.47, 98.0, 110.0]
MEL = [[587.33, 739.99, 880.0, 739.99], [493.88, 587.33, 739.99, 587.33], [392.0, 587.33, 783.99, 587.33], [440.0, 659.25, 880.0, 554.37]]
xb = np.arange(int(beat * 1.8 * SR)) / SR; xp = np.arange(int(0.38 * SR)) / SR
def pluck(f): return (np.sin(2 * np.pi * f * xp) + 0.35 * np.sin(2 * np.pi * f * 4 * xp) * np.exp(-xp * 40)) * np.exp(-xp * 13)
for i in range(int(TOT / beat) + 1):
    tm = i * beat; bar = (i // 4) % 4; b = i % 4
    if b in (0, 2): add(tm, kick * (0.5 if b == 0 else 0.3))
    add(tm + beat / 2, shk * 0.16); add(tm, shk * 0.07)
    if b in (0, 2): add(tm, (np.sin(2 * np.pi * ROOTS[bar] * xb) + 0.25 * np.sin(2 * np.pi * ROOTS[bar] * 2 * xb)) * np.exp(-xb * 3.2) * 0.2)
    add(tm, pluck(MEL[bar][b]) * 0.13); add(tm + beat * 0.5, pluck(MEL[bar][(b + 2) % 4] / 2) * 0.07)
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max(); mpart = mus * env * duck * 0.85; fpart = fx * 0.30
mx = np.tanh((vn + mpart + fpart) * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
sp = vabs > 0.02
def db(x): return round(20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2))))), 1)
print("voice dB", db(vn[sp]), "music under voice dB", db(mpart[sp]), "mix rms dB", db(mx), "peak", round(float(np.abs(mx).max()), 2))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)))
_bd = ImageDraw.Draw(BG)
for y in range(P(H)):
    u = y / P(H); _bd.line([(0, y), (P(W), y)], fill=lerp(DUSK, MAG, u / 0.55) if u < 0.55 else lerp(MAG, ORG, (u - 0.55) / 0.45))
BG = BG.convert("RGBA")
def bracket(d, x, y, s, a):
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ln(d, [(x + sx * s, y + sy * (s - 44)), (x + sx * s, y + sy * s), (x + sx * (s - 44), y + sy * s)], WHITE + (a,), 6)
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (bx, by, s) in enumerate(((820, 260, 150), (160, 1520, 110), (900, 1420, 80))):
        bracket(d, bx + 30 * math.sin(t * 0.35 + k * 2), by + 24 * math.cos(t * 0.3 + k), s + 10 * math.sin(t * 0.8 + k), 34)
    cx, cy, r = 930, 1700, 330; a0 = t * 0.12                                   # slow aperture blades
    pts = [(cx + r * math.cos(a0 + k * math.pi / 3), cy + r * math.sin(a0 + k * math.pi / 3)) for k in range(6)]
    for k in range(6):
        p, q = pts[k], pts[(k + 2) % 6]; ln(d, [p, q], WHITE + (22,), 5)
    im.alpha_composite(lay); return im

CAPX = 505                                    # caption centre, keeps clear of the right-hand buttons
def captions(d, caps, lt, y=1412):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = hd(78, 900, 92); s = chunk.upper(); wv = tw(s, f)
            while wv > 780: f = hd(int(f.size / S) - 4, 900, 92); wv = tw(s, f)
            x0 = CAPX - wv / 2; yy = y + (1 - ease(p)) * 18
            rr(d, x0 - 34, yy - 60, x0 + wv + 34, yy + 60, 60, fill=WHITE)
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                ww = tw(w, f)
                if i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1): rr(d, x - 8, yy - 44, x + ww + 12, yy + 44, 12, fill=YEL)
                tx(d, x, yy - 2, w, f, INK, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt):
    hook = it["n"] == 5
    s = "5 IPHONE CAMERA TRICKS"; f = ui(46 if hook else 31, 900); wv = tw(s, f)
    if hook: rr(d, 60, 78, 60 + wv + 56, 158, 16, fill=YEL); tx(d, 88, 117, s, f, INK, "lm")
    else:
        tx(d, 60, 118, s, f, WHITE + (215,), "lm")
        for i in range(5):
            on = i < 6 - it["n"]; x = 60 + wv + 30 + i * 44
            rr(d, x, 104, x + 34, 132, 6, fill=YEL if on else None, outline=None if on else WHITE + (150,), width=0 if on else 3)
    cx, cy = 170, 320; q = back(lt / 0.32)
    circ(d, cx, cy, 112 * min(q, 1.05), fill=INK + (235,)); circ(d, cx, cy, 112 * min(q, 1.05), outline=WHITE, width=6)
    circ(d, cx, cy, 90, outline=YEL + (200,), width=4)
    for k in range(24):
        a = k * math.pi / 12 + lt * 0.5; ln(d, [(cx + 97 * math.cos(a), cy + 97 * math.sin(a)), (cx + 106 * math.cos(a), cy + 106 * math.sin(a))], WHITE + (150,), 3)
    circ(d, cx - 44, cy - 50, 12, fill=WHITE + (70,))
    tx(d, cx - 4, cy - 2, str(it["n"]), hd(150, 900, 100), YEL + (int(255 * cl(lt / 0.12)),), "mm")
    nx = 312
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(96)
        while tw(line, ft) > 940 - nx: ft = hd(int(ft.size / S) - 4)
        tx(d, nx + (1 - q) * 70, 268 + i * 104, line, ft, WHITE + (int(255 * q),), "lm")
    fs = 33
    while sum(tw(c, ui(fs, 700)) + 44 for c in it["path"]) + 40 * (len(it["path"]) - 1) > 880: fs -= 1
    x = 60; y = 506; n = len(it["path"]); f = ui(fs, 700)
    for i, ch in enumerate(it["path"]):
        q = back((lt - 0.4 - i * 0.18) / 0.25)
        if q <= 0: continue
        wv = tw(ch, f) + 44; last = i == n - 1
        rr(d, x, y - 30 * min(1, q), x + wv, y + 30 * min(1, q), 14, fill=YEL if last else INK + (170,))
        if q > 0.6: tx(d, x + 22, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 8
        if not last and q > 0.6: tx(d, x + 3, y - 3, "›", ui(40, 800), WHITE + (220,), "lm"); x += 32

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(44), fill=255)
def frame(t):
    sg = next((s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"]), SEGS[-1])
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        st = Image.new("RGB", (P(SW), P(SH)), INK); DEMOS[it["kind"]](st, lt, sg["marks"], D)
        if it["n"] != 5 and lt < 0.3:                                           # shutter bars open
            g = 1 - ease(lt / 0.3); sd = ImageDraw.Draw(st); hh = P(SH) // 2
            sd.rectangle((0, 0, P(SW), int(hh * g)), fill=(8, 6, 14)); sd.rectangle((0, P(SH) - int(hh * g), P(SW), P(SH)), fill=(8, 6, 14))
        st = st.convert("RGBA"); st.putalpha(RMASK)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 20, SX0 + SW - 4, SY0 + SH + 26), P(44), fill=(20, 4, 40, 150))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(14)))); L.alpha_composite(st, (P(SX0), P(SY0)))
        d = ImageDraw.Draw(L); rr(d, SX0 - 3, SY0 - 3, SX0 + SW + 3, SY0 + SH + 3, 46, outline=WHITE + (235,), width=5)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1510, "Illustration, not a real screen", ui(25, 600), WHITE + (150,), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 60 + (1 - q) * -100, 330 + i * 176, line, hd(168), (YEL if i == 2 else WHITE) + (int(255 * q),), "lm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 60, 850, 60 + 600, 850 + 116 * min(1, q), 58, fill=INK)
            if q > 0.6: tx(d, 104, 906, "COMMENT BELOW", hd(70), YEL, "lm")
        for i in range(5):
            q = back((lt - 0.75 - i * 0.07) / 0.3)
            if q > 0:
                cx = 116 + i * 132; circ(d, cx, 1080, 54 * min(q, 1.08), fill=INK + (200,), outline=WHITE, width=4); tx(d, cx - 2, 1078, str(5 - i), hd(60, 900, 100), YEL + (int(255 * cl(q)),), "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:
            y0 = 1200 + (1 - q) * 40; a = int(255 * q)
            rr(d, 60, y0, 950, y0 + 250, 36, fill=WHITE + (a,));
            tx(d, 104, y0 + 76, "Full guide:", hd(64), MAG + (a,), "lm")
            f = ui(48, 800)
            while tw(URL, f) > 800: f = ui(int(f.size / S) - 1, 800)
            tx(d, 104, y0 + 172, URL, f, INK + (a,), "lm")
    im.alpha_composite(L)
    if (sg["kind"] == "outro" or sg["it"]["n"] != 5) and lt < 0.14:
        im.alpha_composite(Image.new("RGBA", im.size, WHITE + (int(170 * (1 - lt / 0.14)),)))
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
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
