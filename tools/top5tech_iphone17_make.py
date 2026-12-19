import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone 17 tips and tricks to try first (iOS 27).
# Look: "fresh out of the box" - sage green melting into deep pine, champagne gold + warm cream accents, slow drifting
# phone outlines and lens rings behind (a new phone and its camera). Montserrat Black headlines + Open Sans UI.
# Layout: the number sits inside a camera-lens ring at the top left (the ring turns like a focus ring for every item),
# title to its right, menu path chips under it, a wide screen card fills the middle. Every trick is acted out (the
# Action button pulses on a phone edge then a settings carousel is swiped to Flashlight, a tick moves to Double Click,
# two light presses open a settings strip and a highlight slides along it, a controls panel opens and a second camera
# window pops in while recording, a toggle is switched on and the selfie frame turns wide as friends lean in).
# Captions: cream pill, the spoken word sits on a gold chip. Cut: the new screen opens like a camera iris.
# Music: 108 bpm marimba in G with a shaker. Count-down #5 -> #1, no intro (hook is spoken over the first demo).
# Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_iphone17"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
MON = f"{GF}/montserrat/Montserrat[wght].ttf"; OPS = f"{GF}/opensans/OpenSans[wdth,wght].ttf"
_fc = {}
def hd(sz, wg=900):
    k = ("h", int(sz), wg)
    if k not in _fc:
        f = ImageFont.truetype(MON, int(sz * S)); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]
def ui(sz, wg=600):
    k = ("u", int(sz), wg)
    if k not in _fc:
        f = ImageFont.truetype(OPS, int(sz * S)); f.set_variation_by_axes([wg, 100]); _fc[k] = f
    return _fc[k]
PINE = (14, 40, 34); SAGE = (104, 142, 116); MOSS = (40, 82, 66); GOLD = (255, 205, 96); CREAM = (248, 243, 230); WHITE = (255, 255, 255)
INK = (12, 30, 26); SCR = (243, 244, 240); ROW = (255, 255, 255); SEP = (216, 220, 214); SUB = (118, 130, 124); TXT = (20, 30, 28)
GREEN = (52, 199, 89); GREY = (200, 204, 200); BLUE = (20, 110, 220); RED = (236, 72, 72); DARK = (16, 18, 20)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["MAKE THE ACTION", "BUTTON YOURS"], kind="action", path=["Settings", "Action Button", "Swipe to pick"],
      sents=[("Five iPhone 17 tricks to try first.", ["5 iPhone 17", "tricks to", "try first."]),
             ("Five. See that small button above the volume keys?", ["Five.", "See that", "small button", "above the", "volume keys?"]),
             ("Settings, Action Button, then swipe until it's your flashlight.", ["Settings,", "Action Button,", "then swipe", "until it's", "your flashlight."])]),
 dict(n=4, title=["STOP POCKET", "CAMERA OPENS"], kind="dbl", path=["Settings", "Camera", "Camera Control", "Double Click"],
      sents=[("Four. Camera keeps opening in your pocket?", ["Four.", "Camera keeps", "opening in", "your pocket?"]),
             ("Settings, Camera, Camera Control, and choose Double Click.", ["Settings,", "Camera,", "Camera Control,", "and choose", "Double Click."])]),
 dict(n=3, title=["THE HIDDEN", "SETTINGS STRIP"], kind="strip", path=["Camera Control", "Light press twice", "Slide"],
      sents=[("Three. Press Camera Control lightly, twice.", ["Three.", "Press Camera", "Control lightly,", "twice."]),
             ("A strip of camera settings pops up, and you slide your finger to pick one.", ["A strip of", "camera settings", "pops up,", "and you slide", "your finger", "to pick one."])]),
 dict(n=2, title=["FILM BOTH", "SIDES AT ONCE"], kind="dual", path=["Camera", "Video", "Camera Controls button", "Dual Capture"],
      sents=[("Two. Film with the front and back cameras together.", ["Two.", "Film with", "the front", "and back", "cameras together."]),
             ("In Video, tap the Camera Controls button, then Dual Capture.", ["In Video,", "tap the Camera", "Controls button,", "then", "Dual Capture."])]),
 dict(n=1, title=["SELFIES THAT", "TURN WIDE"], kind="stage", path=["Camera", "Front camera", "Center Stage button", "Auto Rotate"],
      sents=[("One, and it's the best.", ["One,", "and it's", "the best."]),
             ("Flip to the selfie camera, tap the Center Stage button, and switch on Auto Rotate.", ["Flip to the", "selfie camera,", "tap the", "Center Stage", "button,", "and switch on", "Auto Rotate."]),
             ("Group selfies now turn wide while your phone stays upright.", ["Group selfies", "now turn wide", "while your", "phone stays", "upright."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-17-tips-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.22, lang="en-us"); return trim(a.astype(np.float32))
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
TAILS = {5: 1.0, 4: 1.0, 3: 0.9, 2: 1.3, 1: 0.9}
SEGS = []
for it in ITEMS:
    a, caps, marks, ends, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.24, 0.14, TAILS[it["n"]])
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
def check(d, x, y, col, s=1.0, w=6): ln(d, [(x - 16 * s, y), (x - 4 * s, y + 12 * s), (x + 18 * s, y - 14 * s)], col, w)
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 44 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(70 * alpha)))
    circ(d, x, y, r, fill=A(WHITE, 0.6 * alpha), outline=A(INK, alpha), width=7)
    circ(d, x, y, r - 9, outline=A(GOLD, alpha), width=5)
def ripple(d, x, y, p, col=GOLD):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 30 + 80 * ease(p), outline=A(col, (1 - p) ** 1.5), width=8)
def glide(d, lt, t0, t1, p0, p1, hold=0.4):
    """finger travels p0 -> p1 between t0 and t1, presses at t1, then fades."""
    if lt < t0 or lt > t1 + hold: return
    a = cl((lt - t0) / 0.15) * (1 - cl((lt - t1 - hold + 0.2) / 0.2)); u = eio((lt - t0) / max(0.05, t1 - t0))
    finger(d, mix(p0[0], p1[0], u), mix(p0[1], p1[1], u), 1.0 if t1 <= lt < t1 + 0.18 else 0.2, a)
    ripple(d, p1[0], p1[1], (lt - t1) / 0.5)
def badge(d, cx, cy, s, q):
    if q <= 0: return
    f = ui(36, 800); wv = tw(s, f) + 112; h = 84 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 42, fill=INK, outline=GOLD, width=5)
    if q > 0.6:
        x = cx - wv / 2 + 28; circ(d, x + 18, cy, 21, fill=GOLD); check(d, x + 17, cy, INK, 0.6)
        tx(d, x + 54, cy + 1, s, f, WHITE, "lm")
def toggle(d, x, y, v):
    rr(d, x, y - 27, x + 92, y + 27, 27, fill=lerp(GREY, GREEN, v)); circ(d, x + 27 + 38 * v, y, 23, fill=WHITE)

# ---------- stage: a wide screen card in the middle ----------
SX0, SY0, SW, SH = 70, 560, 890, 800
SFX = []
def navbar(d, title, backlabel=None):
    d.rectangle(box(0, 0, SW, 108), fill=SCR)
    tx(d, SW / 2, 58, title, ui(38, 800), TXT, "mm")
    if backlabel: ln(d, [(46, 41), (32, 56), (46, 71)], BLUE, 5); tx(d, 64, 59, backlabel, ui(32, 600), BLUE, "lm")
    d.line(box(0, 108, SW, 108), fill=SEP, width=P(2))
def _scene(kind):
    im = Image.new("RGB", (P(SW), P(SH))); d = ImageDraw.Draw(im, "RGBA"); hh = P(SH)
    a, b = [((120, 190, 235), (255, 214, 170)), ((250, 214, 180), (232, 150, 120))][kind]
    for y in range(hh): d.line([(0, y), (P(SW), y)], fill=lerp(a, b, y / hh))
    if kind == 0:
        circ(d, 640, 250, 70, fill=(255, 244, 200))
        d.polygon([(P(x), P(y)) for x, y in ((0, 560), (170, 380), (330, 520), (520, 330), (720, 520), (890, 420), (890, 800), (0, 800))], fill=(86, 140, 110))
        d.polygon([(P(x), P(y)) for x, y in ((0, 680), (240, 560), (460, 660), (660, 560), (890, 650), (890, 800), (0, 800))], fill=(46, 96, 76))
        for x, y, s in ((150, 610, 1.0), (760, 600, 1.2), (560, 640, 0.8)):      # little trees
            d.polygon([(P(x), P(y - 70 * s)), (P(x - 26 * s), P(y)), (P(x + 26 * s), P(y))], fill=(28, 70, 56))
    else:
        for i in range(6): d.line(box(0, 120 + i * 130, SW, 120 + i * 130), fill=(255, 255, 255, 26), width=P(3))
    return im
SCENE = [_scene(0), _scene(1)]
def person(d, cx, by, s, col, face=(255, 226, 200)):
    """generic head-and-shoulders figure standing on baseline by."""
    rr(d, cx - 95 * s, by - 150 * s, cx + 95 * s, by + 60 * s, 80 * s, fill=col)
    circ(d, cx, by - 215 * s, 68 * s, fill=face)
    d.arc(box(cx - 30 * s, by - 232 * s, cx + 30 * s, by - 186 * s), 20, 160, fill=(120, 70, 60), width=P(6 * s))
    circ(d, cx - 24 * s, by - 228 * s, 6 * s, fill=(60, 40, 40)); circ(d, cx + 24 * s, by - 228 * s, 6 * s, fill=(60, 40, 40))
def phone_edge(d, cx, cy, hl=None, p=0.0, flash=0.0):
    """front of a generic phone with side buttons; hl = 'action' or 'cc' pulses gold."""
    w, h = 330, 640; x0, y0 = cx - w / 2, cy - h / 2
    for nm, side, by0, by1 in (("action", -1, 110, 160), ("vol", -1, 200, 280), ("vol2", -1, 300, 380), ("power", 1, 190, 300), ("cc", 1, 420, 510)):
        bx = x0 - 12 if side < 0 else x0 + w - 4; on = hl == nm
        if on: rr(d, bx - 10 - 8 * p, y0 + by0 - 10 - 8 * p, bx + 26 + 8 * p, y0 + by1 + 10 + 8 * p, 16, fill=A(GOLD, 0.35 + 0.3 * p))
        rr(d, bx, y0 + by0, bx + 16, y0 + by1, 6, fill=GOLD if on else (70, 84, 78))
    rr(d, x0, y0, x0 + w, y0 + h, 58, fill=(34, 44, 40)); rr(d, x0 + 12, y0 + 12, x0 + w - 12, y0 + h - 12, 48, fill=lerp((22, 60, 50), (255, 244, 200), flash))
    rr(d, cx - 48, y0 + 30, cx + 48, y0 + 58, 14, fill=(10, 12, 12))
    return x0, y0, w, h
def icon(d, kind, cx, cy, col, s=1.0):
    if kind == "bell":
        d.pieslice(box(cx - 40 * s, cy - 46 * s, cx + 40 * s, cy + 34 * s), 180, 360, fill=col); d.rectangle(box(cx - 40 * s, cy - 8 * s, cx + 40 * s, cy + 22 * s), fill=col)
        rr(d, cx - 52 * s, cy + 18 * s, cx + 52 * s, cy + 34 * s, 8 * s, fill=col); circ(d, cx, cy + 46 * s, 10 * s, fill=col)
        ln(d, [(cx - 50 * s, cy - 54 * s), (cx + 50 * s, cy + 56 * s)], col, 9 * s)
    elif kind == "moon":
        circ(d, cx, cy, 50 * s, fill=col)
    elif kind == "camera":
        rr(d, cx - 56 * s, cy - 34 * s, cx + 56 * s, cy + 42 * s, 16 * s, fill=col); rr(d, cx - 24 * s, cy - 50 * s, cx + 24 * s, cy - 26 * s, 8 * s, fill=col)
    elif kind == "torch":
        d.polygon([(P(cx - 30 * s), P(cy - 56 * s)), (P(cx + 30 * s), P(cy - 56 * s)), (P(cx + 18 * s), P(cy - 18 * s)), (P(cx - 18 * s), P(cy - 18 * s))], fill=col)
        rr(d, cx - 18 * s, cy - 16 * s, cx + 18 * s, cy + 58 * s, 8 * s, fill=col)

def demo_action(L, d, lt, M, E, D):
    # hook + first line: the Action button pulses on the phone's edge. Then the settings carousel is swiped to Flashlight.
    t_set = M[2] - 0.15; q = eio((lt - t_set) / 0.35)
    d.rectangle(box(0, 0, SW, SH), fill=lerp((226, 234, 226), SCR, q))
    span = E[2] - M[2]; sw = [M[2] + span * 0.30, M[2] + span * 0.50, M[2] + span * 0.70]; t_done = E[2] + 0.1
    if q < 1:
        p = 0.5 + 0.5 * math.sin(lt * 7); fl = 0.0
        x0, y0, w, h = phone_edge(d, SW / 2 + 150 - 500 * q, SH / 2 + 10, "action", p)
        tx(d, x0 + w / 2, y0 + 190, "9:41", hd(86, 700), A(CREAM, 0.9), "mm"); tx(d, x0 + w / 2, y0 + 112, "Saturday, December 19", ui(22, 700), A(CREAM, 0.7), "mm")
        # callout
        ax = x0 - 12; ay = y0 + 135; c = back((lt - 0.25) / 0.35)
        if c > 0 and q < 0.5:
            ln(d, [(ax - 14, ay), (ax - 70 * min(1, c), ay)], INK, 6)
            f = ui(34, 800); s = "Action button"; wv = tw(s, f) + 44
            rr(d, ax - 78 - wv * min(1, c), ay - 38, ax - 74, ay + 38, 20, fill=INK)
            if c > 0.7: tx(d, ax - 78 - wv + 22, ay, s, f, GOLD, "lm")
        for k in range(2): ripple(d, x0 - 4, y0 + 135, ((lt - 0.5 - k * 1.4) / 0.7))
    if q > 0:
        ov = Image.new("RGBA", L.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(0, 0, SW, SH), fill=SCR); navbar(o, "Action Button", "Settings")
        names = [("Silent Mode", "bell"), ("Focus", "moon"), ("Camera", "camera"), ("Flashlight", "torch")]
        pos = sum(eio((lt - s_) / 0.32) for s_ in sw)
        for i, (nm, ic) in enumerate(names):
            off = (i - pos) * 520; cx = SW / 2 + off
            if abs(off) > 700: continue
            near = 1 - cl(abs(off) / 520); r = 150 + 30 * near
            circ(o, cx, 360, r, fill=lerp((226, 230, 224), INK, near))
            if ic == "moon":
                circ(o, cx, 360, 62, fill=lerp(SUB, GOLD, near)); circ(o, cx + 30, 338, 52, fill=lerp((226, 230, 224), INK, near))
            else: icon(o, ic, cx, 360, lerp(SUB, GOLD, near), 1.15)
            if near > 0.35: tx(o, cx, 600, nm, ui(50, 800), A(TXT, near), "mm")
        cur = int(round(pos))
        for i in range(4): circ(o, SW / 2 - 54 + i * 36, 676, 9, fill=INK if i == cur else GREY)
        for s_ in sw:      # swipe finger right -> left
            u = (lt - (s_ - 0.12)) / 0.42
            if 0 < u < 1: finger(o, mix(SW - 190, 210, eio(u)), 470, 0.8, math.sin(u * math.pi) ** 0.5)
        badge(o, SW / 2, 748, "Action button: Flashlight", back((lt - t_done) / 0.3))
        if lt > t_done:
            g = cl((lt - t_done) / 0.2) * (0.6 + 0.4 * math.sin((lt - t_done) * 6))
            for k in range(8):
                a0 = k * math.pi / 4 + lt * 0.6
                ln(o, [(SW / 2 + 205 * math.cos(a0), 360 + 205 * math.sin(a0)), (SW / 2 + (235 + 26 * g) * math.cos(a0), 360 + (235 + 26 * g) * math.sin(a0))], A(GOLD, g), 9)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * q))); L.paste(ov, (0, 0), ov)
    for s_ in sw: SFX.append((s_, "slide"))
    SFX.extend([(0.5, "click"), (1.9, "click"), (t_done, "ding")])

def demo_dbl(L, d, lt, M, E, D):
    t_set = M[1] - 0.15; q = eio((lt - t_set) / 0.35); span = E[1] - M[1]; t_tap = M[1] + span * 0.78
    d.rectangle(box(0, 0, SW, SH), fill=(226, 234, 226))
    if q < 1:
        # a phone in a pocket: the Camera Control gets bumped and the camera pops open
        bump = [0.75, 1.55]
        p = max(cl(1 - abs(lt - b_) / 0.25) for b_ in bump)
        wob = 10 * math.sin(lt * 9) * p
        x0, y0, w, h = phone_edge(d, SW / 2 + wob - 80, SH / 2 + 10, "cc", p, flash=0.0)
        opened = cl((lt - bump[0]) / 0.15)
        if opened > 0:
            rr(d, x0 + 12, y0 + 12, x0 + w - 12, y0 + h - 12, 48, fill=(8, 10, 10)); circ(d, x0 + w / 2, y0 + h - 90, 34, outline=WHITE, width=6)
            circ(d, x0 + w / 2, y0 + h - 90, 24, fill=WHITE)
        for b_ in bump: ripple(d, x0 + w + 6, y0 + 465, (lt - b_) / 0.6, RED)
        c = back((lt - bump[0] - 0.1) / 0.3)
        if c > 0:
            f = ui(36, 800); s = "Oops, camera's open"; wv = tw(s, f) + 48
            rr(d, x0 + w + 40, y0 + 250 - 40 * min(1, c), x0 + w + 40 + wv, y0 + 250 + 40 * min(1, c), 22, fill=RED)
            if c > 0.7: tx(d, x0 + w + 64, y0 + 250, s, f, WHITE, "lm")
    if q > 0:
        ov = Image.new("RGBA", L.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(0, 0, SW, SH), fill=SCR); navbar(o, "Camera Control", "Camera")
        sel = eio((lt - t_tap) / 0.2); y0 = 180; h = 120
        rr(o, 28, y0, SW - 28, y0 + h * 2, 28, fill=ROW)
        for i, nm in enumerate(("Single Click", "Double Click")):
            cy = y0 + h * i + h / 2
            if i == 1:
                pu = 0.5 + 0.5 * math.sin(lt * 7)
                rr(o, 36, cy - h / 2 + 6, SW - 36, cy + h / 2 - 6, 22, fill=A(GOLD, (0.25 + 0.2 * pu) * (1 - sel) + 0.3 * sel), outline=A(GOLD, 0.9), width=4)
                o.line(box(60, cy - h / 2, SW - 28, cy - h / 2), fill=SEP, width=P(2))
            tx(o, 64, cy, nm, ui(46, 700), TXT, "lm")
            a_ = (1 - sel) if i == 0 else sel
            if a_ > 0.02: check(o, SW - 100, cy, A(BLUE, a_), 1.1, 7)
        tx(o, 56, y0 + h * 2 + 50, "How many clicks open the Camera app.", ui(30, 600), SUB, "lm")
        # two taps on a small Camera Control drawing once chosen
        glide(o, lt, t_tap - 0.6, t_tap, (SW - 150, 620), (SW / 2 + 60, y0 + h * 1.5))
        badge(o, SW / 2, 600, "Opens on two clicks only", back((lt - t_tap - 0.35) / 0.3))
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * q))); L.paste(ov, (0, 0), ov)
    SFX.extend([(0.75, "shutter"), (1.55, "click"), (t_tap, "pop"), (t_tap + 0.35, "ding")])

def viewfinder(L, d, zoom=1.0, kind=0):
    sc = SCENE[kind]
    if zoom > 1.001:
        w, h = sc.size; cw, ch = int(w / zoom), int(h / zoom); x = (w - cw) // 2; y = int((h - ch) * 0.45)
        sc = sc.crop((x, y, x + cw, y + ch)).resize((w, h), Image.BILINEAR)
    L.paste(sc, (0, 0))
def cc_button(d, p=0.0):
    """Camera Control drawn as a capsule on the right edge of the screen card."""
    rr(d, SW - 26, 300, SW + 20, 520, 14, fill=(30, 36, 34)); rr(d, SW - 18, 312 + 4 * p, SW + 20, 508 - 4 * p, 10, fill=lerp((84, 96, 90), GOLD, p))

def demo_strip(L, d, lt, M, E, D):
    p1, p2 = M[0] + (E[0] - M[0]) * 0.55, M[0] + (E[0] - M[0]) * 0.85; t_open = p2 + 0.12
    span = E[1] - M[1]; t_sl = M[1] + span * 0.45; t_end = E[1] + 0.2
    op = back((lt - t_open) / 0.3); u = eio((lt - t_sl) / max(0.3, t_end - t_sl))
    viewfinder(L, d, 1.0 + 0.55 * eio((lt - (t_sl + (t_end - t_sl) * 0.75)) / 0.4))
    press = max(cl(1 - abs(lt - p1) / 0.14), cl(1 - abs(lt - p2) / 0.14))
    # grid corners so it reads as a camera
    for (x, y, sx, sy) in ((40, 40, 1, 1), (SW - 70, 40, -1, 1), (40, SH - 40, 1, -1), (SW - 70, SH - 40, -1, -1)):
        ln(d, [(x, y + 50 * sy), (x, y), (x + 50 * sx, y)], A(WHITE, 0.8), 6)
    cc_button(d, press)
    for pt in (p1, p2):
        ripple(d, SW - 20, 410, (lt - pt) / 0.5)
        a_ = cl((lt - pt + 0.2) / 0.12) * (1 - cl((lt - pt - 0.12) / 0.15)); finger(d, SW - 34, 410, 0.4, a_ * 0.95)
    if lt < t_open + 0.2:
        c = back((lt - M[0] - 0.2) / 0.3) * (1 - cl((lt - t_open) / 0.2))
        if c > 0.05:
            f = ui(34, 800); s = "Light press ×2"; wv = tw(s, f) + 44
            rr(d, SW - 60 - wv, 232 - 36 * min(1, c), SW - 60, 232 + 36 * min(1, c), 20, fill=INK)
            if c > 0.7: tx(d, SW - 60 - wv + 22, 232, s, f, GOLD, "lm")
    if op > 0:
        x1 = SW - 50; x0 = x1 - 128 * min(1, op); y0, y1 = 170, 650
        rr(d, x0, y0, x1, y1, 40, fill=(12, 14, 14, 225))
        n = 5; hi = mix(0, 3, u)
        if op > 0.7:
            cyh = y0 + 56 + hi * 92; rr(d, x0 + 12, cyh - 42, x1 - 12, cyh + 42, 30, fill=GOLD)
            for i in range(n):
                cy = y0 + 56 + i * 92; cx = (x0 + x1) / 2; col = INK if abs(i - hi) < 0.5 else WHITE
                if i == 0:      # sun
                    circ(d, cx, cy, 14, fill=col)
                    for k in range(8): ln(d, [(cx + 21 * math.cos(k * math.pi / 4), cy + 21 * math.sin(k * math.pi / 4)), (cx + 29 * math.cos(k * math.pi / 4), cy + 29 * math.sin(k * math.pi / 4))], col, 5)
                elif i == 1: tx(d, cx, cy, "f", hd(46, 700), col, "mm")
                elif i == 2: circ(d, cx, cy, 24, outline=col, width=5); circ(d, cx, cy, 9, fill=col)
                elif i == 3: circ(d, cx - 5, cy - 5, 18, outline=col, width=6); ln(d, [(cx + 9, cy + 9), (cx + 25, cy + 25)], col, 7)
                else:
                    for k in range(3): rr(d, cx - 24 + k * 9, cy - 22 + k * 9, cx + 8 + k * 9, cy + 6 + k * 9, 6, outline=col, width=5)
        # finger slides on the Camera Control
        if lt > t_sl - 0.3:
            a_ = cl((lt - t_sl + 0.3) / 0.15) * (1 - cl((lt - t_end - 0.1) / 0.2)); finger(d, SW - 34, mix(330, 490, u), 0.5, a_ * 0.95)
    z = back((lt - (t_sl + (t_end - t_sl) * 0.8)) / 0.3)
    if z > 0:
        rr(d, 60, SH - 150, 60 + 200 * min(1, z), SH - 60, 30, fill=GOLD)
        if z > 0.7: tx(d, 160, SH - 105, "2x zoom", ui(38, 800), INK, "mm")
    SFX.extend([(p1, "click"), (p2, "click"), (t_open, "pop"), (t_sl, "slide"), (t_sl + (t_end - t_sl) * 0.8, "ding")])

def demo_dual(L, d, lt, M, E, D):
    span = E[1] - M[1]; t_a = M[1] + span * 0.50; t_b = M[1] + span * 0.92; t_in = t_b + 0.25
    viewfinder(L, d, 1.0)
    d.rectangle(box(0, SH - 120, SW, SH), fill=(8, 10, 10, 200))
    for i, (nm, x) in enumerate((("PHOTO", SW / 2 - 170), ("VIDEO", SW / 2), ("CINEMATIC", SW / 2 + 215))):
        if i == 1: rr(d, x - 82, SH - 92, x + 82, SH - 28, 32, fill=GOLD)
        tx(d, x, SH - 60, nm, ui(30, 800), INK if i == 1 else A(WHITE, 0.75), "mm")
    # the Camera Controls button, top right (kept left of the Shorts buttons)
    bx, by = SW - 150, 86; pa = cl(1 - abs(lt - t_a) / 0.2)
    circ(d, bx, by, 48 + 6 * pa, fill=lerp((12, 14, 14), GOLD, pa * 0.9), outline=A(GOLD, 0.5 + 0.5 * math.sin(lt * 7)) if lt < t_a else None, width=5)
    for i in range(3):
        for j in range(2): circ(d, bx - 18 + i * 18, by - 9 + j * 18, 6, fill=WHITE)
    glide(d, lt, max(M[1], t_a - 0.7), t_a, (SW / 2, 420), (bx, by + 6), hold=0.3)
    pn = eio((lt - t_a - 0.05) / 0.3) * (1 - eio((lt - t_b - 0.25) / 0.3))
    if pn > 0:
        y0 = SH - 120 - 300 * pn
        rr(d, 30, y0, SW - 30, y0 + 290, 40, fill=(14, 16, 16, 240))
        sel = eio((lt - t_b) / 0.15); tiles = ("Flash", "Exposure", "Dual Capture")
        for i, nm in enumerate(tiles):
            x = 70 + i * 255; last = i == 2
            rr(d, x, y0 + 40, x + 235, y0 + 250, 30, fill=lerp((44, 50, 48), GOLD, sel) if last else (44, 50, 48), outline=A(GOLD, 0.9) if last else None, width=5)
            col = lerp(WHITE, INK, sel) if last else A(WHITE, 0.8); cx = x + 117; cy = y0 + 118
            if i == 0: d.polygon([(P(cx + 8), P(cy - 44)), (P(cx - 24), P(cy + 6)), (P(cx - 2), P(cy + 6)), (P(cx - 10), P(cy + 44)), (P(cx + 24), P(cy - 8)), (P(cx + 2), P(cy - 8))], fill=col)
            elif i == 1: circ(d, cx, cy, 34, outline=col, width=6); ln(d, [(cx - 16, cy), (cx + 16, cy)], col, 6); ln(d, [(cx, cy - 16), (cx, cy + 16)], col, 6)
            else: rr(d, cx - 48, cy - 36, cx + 48, cy + 36, 12, outline=col, width=6); rr(d, cx - 40, cy - 28, cx - 6, cy + 2, 6, fill=col)
            tx(d, cx, y0 + 208, nm, ui(28, 800), col, "mm")
        glide(d, lt, t_a + 0.45, t_b, (bx, by + 60), (70 + 2 * 255 + 117, y0 + 150), hold=0.25)
    q = back((lt - t_in) / 0.35)
    if q > 0:
        w, h = 270 * min(1.08, q), 350 * min(1.08, q); x0, y0 = 40, 40
        rr(d, x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6, 34, fill=WHITE)
        rr(d, x0, y0, x0 + w, y0 + h, 28, fill=(244, 190, 150))
        if q > 0.8: person(d, x0 + w / 2, y0 + h - 30 + 4 * math.sin(lt * 3), 0.8, (60, 110, 92))
        tx(d, x0 + 14, y0 + h + 34, "Front camera", ui(26, 800), WHITE, "lm")
        if int(lt * 2) % 2 == 0: circ(d, SW / 2 - 70, 62, 12, fill=RED)
        rr(d, SW / 2 - 46, 34, SW / 2 + 96, 90, 20, fill=(12, 14, 14, 210)); tx(d, SW / 2 + 25, 62, "00:0%d" % min(9, int((lt - t_in) * 2) + 1), ui(32, 800), WHITE, "mm")
    SFX.extend([(t_a, "click"), (t_a + 0.08, "slide"), (t_b, "pop"), (t_in, "ding")])

def demo_stage(L, d, lt, M, E, D):
    span = E[1] - M[1]; t_flip = M[1] + span * 0.12; t_btn = M[1] + span * 0.52; t_tog = M[1] + span * 0.93
    t_wide = M[2] + (E[2] - M[2]) * 0.30
    fl = eio((lt - t_flip) / 0.4)
    if fl < 0.5: viewfinder(L, d, 1.0, 0)
    else: viewfinder(L, d, 1.0, 1)
    wide = eio((lt - t_wide) / 0.6)
    if fl >= 0.5:
        by = SH - 60
        fr = eio((lt - t_wide + 0.5) / 0.6)
        person(d, SW / 2, by, 1.1 - 0.12 * wide, (60, 110, 92))
        person(d, SW / 2 - 560 + 320 * fr, by + 10, 0.95, (200, 110, 80), (240, 200, 170))
        person(d, SW / 2 + 560 - 320 * fr, by + 10, 0.92, (84, 96, 150), (250, 214, 190))
        # the photo frame: upright crop that turns wide
        fw = mix(400, 800, wide); fh = mix(640, 500, wide); cx, cy = SW / 2, SH / 2 + 30
        dim = Image.new("RGBA", L.size, (0, 0, 0, 110)); ImageDraw.Draw(dim).rounded_rectangle(box(cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2), P(26), fill=(0, 0, 0, 0))
        L.paste(dim, (0, 0), dim)
        rr(d, cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2, 26, outline=lerp(WHITE, GOLD, wide), width=7)
        lab = back((lt - t_wide - 0.5) / 0.3)
        if lab > 0:
            f = ui(34, 800); s = "Landscape, phone upright"; wv = tw(s, f) + 48
            rr(d, cx - wv / 2, cy + fh / 2 - 86 * min(1, lab), cx + wv / 2, cy + fh / 2 - 14, 22, fill=GOLD)
            if lab > 0.7: tx(d, cx, cy + fh / 2 - 50, s, f, INK, "mm")
    # flip flash
    fa = 1 - abs(fl - 0.5) * 2
    if 0 < fl < 1: d.rectangle(box(0, 0, SW, SH), fill=(10, 12, 12, int(255 * fa)))
    # camera chooser (bottom right) and Center Stage button (top right, left of the Shorts buttons)
    cxb, cyb = SW - 170, SH - 90
    if lt < t_wide:
        circ(d, cxb, cyb, 46, fill=(12, 14, 14, 220)); d.arc(box(cxb - 24, cyb - 24, cxb + 24, cyb + 24), 30, 300, fill=WHITE, width=P(6))
        d.polygon([(P(cxb + 12), P(cyb - 30)), (P(cxb + 32), P(cyb - 14)), (P(cxb + 8), P(cyb - 8))], fill=WHITE)
        glide(d, lt, max(M[1] - 0.1, t_flip - 0.6), t_flip, (SW / 2, 500), (cxb, cyb + 4), hold=0.25)
    bx, by2 = SW - 160, 86
    if fl >= 0.5:
        pa = cl(1 - abs(lt - t_btn) / 0.2); on = eio((lt - t_tog) / 0.2)
        circ(d, bx, by2, 48 + 6 * pa, fill=lerp((12, 14, 14), GOLD, max(pa * 0.9, on)), outline=A(GOLD, 0.5 + 0.5 * math.sin(lt * 7)) if lt < t_btn else None, width=5)
        col = lerp(WHITE, INK, on)
        circ(d, bx, by2 - 8, 10, fill=col); rr(d, bx - 16, by2 + 4, bx + 16, by2 + 24, 9, fill=col)
        for sx in (-1, 1): ln(d, [(bx + sx * 22, by2 - 24), (bx + sx * 32, by2 - 24), (bx + sx * 32, by2 + 24), (bx + sx * 22, by2 + 24)], col, 5)
        if lt < t_btn + 0.3: glide(d, lt, t_btn - 0.6, t_btn, (cxb, cyb - 80), (bx, by2 + 6), hold=0.25)
        pn = back((lt - t_btn - 0.05) / 0.3) * (1 - eio((lt - t_wide + 0.25) / 0.3))
        if pn > 0.02:
            x1 = SW - 60; x0 = x1 - 500; y0 = 160; h = 230 * min(1, pn)
            rr(d, x0, y0, x1, y0 + h, 34, fill=(250, 250, 248, 245))
            if pn > 0.8:
                for i, nm in enumerate(("Auto Zoom", "Auto Rotate")):
                    cy = y0 + 60 + i * 110
                    if i == 1: rr(d, x0 + 10, cy - 48, x1 - 10, cy + 48, 24, fill=A(GOLD, 0.35), outline=A(GOLD, 0.9), width=4); d.line(box(x0 + 30, cy - 55, x1 - 10, cy - 55), fill=SEP, width=P(2))
                    tx(d, x0 + 36, cy, nm, ui(40, 700), TXT, "lm"); toggle(d, x1 - 130, cy, 1.0 if i == 0 else on)
                glide(d, lt, t_btn + 0.5, t_tog, (bx, by2 + 40), (x1 - 84, y0 + 170 + 6), hold=0.3)
    SFX.extend([(t_flip, "click"), (t_flip + 0.15, "slide"), (t_btn, "click"), (t_btn + 0.08, "pop"), (t_tog, "pop"), (t_wide, "slide"), (t_wide + 0.55, "ding")])

DEMOS = dict(action=demo_action, dbl=demo_dbl, strip=demo_strip, dual=demo_dual, stage=demo_stage)

# collect sound effect times once (the demos append to SFX when drawn): dry-run each demo at t=0
_tmpL = Image.new("RGB", (P(SW), P(SH))); _tmpd = ImageDraw.Draw(_tmpL, "RGBA"); SFXG = []
for sg in SEGS:
    if sg["kind"] == "item":
        SFX.clear(); DEMOS[sg["it"]["kind"]](_tmpL, _tmpd, 0.0, sg["marks"], sg["ends"], sg["d"])
        SFXG += [(sg["t0"] + tm, k) for tm, k in SFX]
        if sg["it"]["n"] != 5: SFXG.append((sg["t0"] + 0.02, "iris"))
SFXG.append((SEGS[-1]["t0"] + 0.02, "iris"))

def synth(kind):
    rng = np.random.default_rng({"click": 1, "pop": 2, "ding": 3, "slide": 4, "iris": 5, "shutter": 6}[kind])
    if kind == "click":
        n = int(0.06 * SR); x = np.arange(n) / SR
        return (rng.normal(0, 1, n) * np.exp(-x * 220) * 0.5 + np.sin(2 * np.pi * 210 * x) * np.exp(-x * 70)) * 0.34
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 480 + 520 * np.exp(-x * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.6 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1568 * x) + 0.5 * np.sin(2 * np.pi * 2349 * x)) * np.exp(-x * 8) * 0.15
    if kind == "shutter":
        n = int(0.12 * SR); x = np.arange(n) / SR
        a = rng.normal(0, 1, n) * (np.exp(-x * 90) + 0.8 * np.exp(-np.abs(x - 0.07) * 160)); return a * 0.22
    if kind == "slide":
        n = int(0.3 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
        return np.convolve(rng.normal(0, 1, n), np.ones(24) / 24, mode="same") * e * 0.9
    n = int(0.4 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.5      # iris: rising whoosh
    nz = np.convolve(rng.normal(0, 1, n), np.ones(36) / 36, mode="same")
    return nz * e * 1.1 + np.sin(2 * np.pi * np.cumsum(300 + 900 * x / x[-1]) / SR) * e * 0.05
fx = np.zeros(N + SR)
for tm, kind in SFXG:
    a_ = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a_)] += a_
fx = fx[:N]
# music: 108 bpm marimba in G major, shaker on the off-beats, soft kick on 1 and 3
BPM = 108; beat = 60 / BPM; mus = np.zeros(N + 2 * SR)
def add(buf, tm, a_):
    i0 = int(tm * SR)
    if i0 < len(buf): a_ = a_[:len(buf) - i0]; buf[i0:i0 + len(a_)] += a_
xk = np.arange(int(0.2 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(50 + 80 * np.exp(-xk * 34)) / SR) * np.exp(-xk * 16)
xh = np.arange(int(0.07 * SR)) / SR; shk = np.random.default_rng(11).normal(0, 1, len(xh)) * np.sin(np.pi * xh / xh[-1]) ** 2
shk = shk - np.convolve(shk, np.ones(5) / 5, mode="same")
xm = np.arange(int(0.45 * SR)) / SR
def mar(f): return (np.sin(2 * np.pi * f * xm) + 0.35 * np.sin(2 * np.pi * f * 4 * xm) * np.exp(-xm * 30)) * np.exp(-xm * 11)
G = [196.0, 246.94, 293.66, 329.63, 392.0, 493.88, 587.33]
PAT = [[0, 2, 4, 2, 5, 4, 2, 4], [0, 3, 4, 3, 6, 4, 3, 4], [1, 2, 5, 2, 4, 5, 2, 1], [0, 2, 4, 5, 6, 5, 4, 2]]
BASS = [98.0, 110.0, 123.47, 98.0]; xb = np.arange(int(beat * 1.8 * SR)) / SR
for i in range(int(TOT / (beat / 2)) + 1):
    tm = i * beat / 2; bar = (i // 8) % 4; st = i % 8
    add(mus, tm, mar(G[PAT[bar][st]]) * (0.16 if st % 2 == 0 else 0.10))
    if st % 2 == 1: add(mus, tm, shk * 0.06)
    if st in (0, 4): add(mus, tm, kick * 0.42); add(mus, tm, np.sin(2 * np.pi * BASS[bar] * xb) * np.exp(-xb * 3.5) * 0.20)
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max()
mx = vn * 1.0 + mus * env * duck * 0.30 + fx * 0.30
mx = np.tanh(mx * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
def rms(a_): return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(a_ ** 2)))))
print("rms mix %.1f dB, voice %.1f dB, music+fx %.1f dB, peak %.2f" % (rms(mx), rms(vn), rms(mus * env * duck * 0.30 + fx * 0.30), float(np.abs(mx).max())))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)), PINE); _bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(SAGE, PINE, (y / P(H)) ** 0.8))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(5):      # drifting phone outlines
        ph = (t * 0.03 + k / 5) % 1; x = 80 + k * 230 + 30 * math.sin(t * 0.3 + k); y = 2100 - 2500 * ph; w = 170 + 30 * (k % 3)
        rr(d, x, y, x + w, y + w * 2.05, 34, outline=A(CREAM, 0.10), width=5)
        circ(d, x + 44, y + 44, 20, outline=A(CREAM, 0.10), width=4)
    for k in range(3):      # lens rings
        circ(d, 900, 1750, 200 + k * 110 + 14 * math.sin(t * 0.8 + k), outline=A(GOLD, 0.10 - k * 0.02), width=6)
    im.alpha_composite(lay); return im

def captions(d, caps, lt, y=1452):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = hd(74, 800); wv = tw(chunk, f)
            while wv > 820: f = hd(int(f.size / S) - 4, 800); wv = tw(chunk, f)
            cx = 515; x0 = cx - wv / 2; yy = y + (1 - ease(p)) * 14
            rr(d, x0 - 34, yy - 62, x0 + wv + 34, yy + 62, 30, fill=A(CREAM, 0.97))
            words = chunk.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0); sp = tw(" ", f)
            for i, w_ in enumerate(words):
                ww = tw(w_, f); cur = i == min(n - 1, int(prog * n))
                if cur: rr(d, x - 12, yy - 48, x + ww + 12, yy + 48, 18, fill=GOLD)
                tx(d, x, yy - 2, w_, f, INK, "lm"); x += ww + sp
            return

def lens(d, cx, cy, num, lt):
    rot = lt * 0.9; q = back(lt / 0.35)
    circ(d, cx, cy, 124 * min(1.05, q), fill=INK); circ(d, cx, cy, 112, outline=GOLD, width=8)
    for k in range(24):      # focus ring ticks turn
        a0 = rot + k * math.pi / 12; r0, r1 = 92, 104 if k % 2 else 100
        ln(d, [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0))], A(CREAM, 0.55), 4)
    circ(d, cx, cy, 82, fill=(24, 58, 48)); circ(d, cx - 30, cy - 34, 16, fill=A(WHITE, 0.16))
    tx(d, cx, cy + 2, str(num), hd(118 * min(1, 0.6 + 0.4 * q)), GOLD, "mm")

def header(d, it, lt):
    tx(d, 60, 96, "5 iPHONE 17 TRICKS", hd(44), CREAM, "lm")
    for i in range(5):
        on = (5 - i) >= it["n"]; x = 624 + i * 46
        circ(d, x, 96, 15, fill=GOLD if on else None, outline=A(CREAM, 0.6), width=4)
    lens(d, 180, 290, it["n"], lt)
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); f = hd(70)
        while tw(line, f) > 950 - 336: f = hd(int(f.size / S) - 3)
        tx(d, 336 + (1 - q) * 70, 244 + i * 92, line, f, A(WHITE if i == 0 else GOLD, q), "lm")
    # menu path chips (wrap to a second row when needed)
    f = ui(30, 800); pad = 38; x = 60; y = 438; n = len(it["path"])
    for i, ch in enumerate(it["path"]):
        wv = tw(ch, f) + pad; last = i == n - 1
        if x + wv > 950: x = 60; y += 64
        q = back((lt - 0.4 - i * 0.15) / 0.25)
        if q > 0:
            rr(d, x, y - 28 * min(1, q), x + wv, y + 28 * min(1, q), 28, fill=GOLD if last else A(CREAM, 0.18), outline=None if last else A(CREAM, 0.5), width=3)
            if q > 0.6: tx(d, x + pad / 2, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 8
        if not last:
            if q > 0.6: tx(d, x + 2, y - 2, "›", ui(38, 800), A(CREAM, 0.8), "lm")
            x += 28

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(44), fill=255)
def frame(t):
    sg = next((s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"]), SEGS[-1])
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        sl = Image.new("RGB", (P(SW), P(SH)), SCR); sd = ImageDraw.Draw(sl, "RGBA")
        DEMOS[it["kind"]](sl, sd, lt, sg["marks"], sg["ends"], D)
        m = RMASK
        if it["n"] != 5 and lt < 0.45:      # iris opening
            m = Image.new("L", RMASK.size, 0); r = ease(lt / 0.45) * 700
            ImageDraw.Draw(m).ellipse(box(SW / 2 - r, SH / 2 - r, SW / 2 + r, SH / 2 + r), fill=255)
            from PIL import ImageChops
            m = ImageChops.multiply(m, RMASK)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 6, SY0 + 20, SX0 + SW - 6, SY0 + SH + 24), P(44), fill=(4, 16, 12, 150))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(14))))
        rr(d, SX0 - 8, SY0 - 8, SX0 + SW + 8, SY0 + SH + 8, 50, fill=INK)
        L.paste(sl, (P(SX0), P(SY0)), m); d = ImageDraw.Draw(L)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1532, "Illustration, not a real screen", ui(24, 600), A(CREAM, 0.5), "lm")
    else:
        for i, (line, col) in enumerate((("WHICH ONE", WHITE), ("DID YOU", WHITE), ("NOT KNOW?", GOLD))):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 60 + (1 - q) * -100, 300 + i * 150, line, hd(128), A(col, q), "lm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 60, 770, 60 + 700, 770 + 116 * min(1, q), 30, fill=CREAM)
            if q > 0.6: tx(d, 96, 828, "COMMENT BELOW", hd(58), INK, "lm")
        for i in range(5):
            q = back((lt - 0.7 - i * 0.07) / 0.3)
            if q > 0: circ(d, 120 + i * 130, 1010, 54 * min(1, q), fill=INK, outline=GOLD, width=6); tx(d, 120 + i * 130, 1012, str(5 - i), hd(52), A(GOLD, q), "mm")
        q = ease((lt - 0.9) / 0.35)
        if q > 0:
            rr(d, 50, 1130, 950, 1470, 36, fill=A(INK, q), outline=A(GOLD, q), width=5)
            tx(d, 92, 1196, "Full guide:", ui(44, 800), A(CREAM, q), "lm")
            u1, u2 = URL.split("/", 1); f = ui(58, 800)
            tx(d, 92, 1290, u1, f, A(GOLD, q), "lm"); tx(d, 92, 1380, "/" + u2, f, A(GOLD, q), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

def thumb():
    # PIL fallback thumbnail, 1280x720 (used only when Canva cannot generate one)
    global S
    S = 1.0; _fc.clear(); im = Image.new("RGB", (1280, 720), PINE); d = ImageDraw.Draw(im, "RGBA")
    for y in range(720): d.line([(0, y), (1280, y)], fill=lerp(SAGE, PINE, (y / 720) ** 0.7))
    for k in range(4): circ(d, 1070, 380, 150 + k * 90, outline=A(GOLD, 0.16 - k * 0.03), width=6)
    tx(d, 60, 250, "5", hd(420), GOLD, "lm")
    for s_, y_, c_, m_ in (("iPHONE 17", 175, CREAM, 118), ("TRICKS", 300, WHITE, 150)):
        f = hd(m_)
        while tw(s_, f) > 540: f = hd(f.size - 4)
        tx(d, 330, y_, s_, f, c_, "lm")
    rr(d, 330, 400, 330 + tw("TRY THESE FIRST", hd(50)) + 60, 490, 26, fill=GOLD); tx(d, 360, 446, "TRY THESE FIRST", hd(50), INK, "lm")
    x0, y0, w, h = phone_edge(d, 1070, 370, "action", 1.0)
    tx(d, x0 + w / 2, y0 + 190, "9:41", hd(86, 700), CREAM, "mm")
    circ(d, x0 + w / 2, y0 + 420, 110, fill=INK, outline=GOLD, width=8); icon(d, "torch", x0 + w / 2, y0 + 420, GOLD, 1.1)
    im.save(f"{O}/thumb.jpg", quality=92)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "thumb": thumb(); sys.exit()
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
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
