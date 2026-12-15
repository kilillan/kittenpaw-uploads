import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 AirPods settings that make them sound better.
# Look: "hi-fi record sleeve" - warm cream paper field, vermilion + ink navy, slow drifting waveform lines and a row
# of equalizer bars that bounce on the beat. Fira Sans ExtraBold headlines + Inter UI. The number sits in a speaker
# cone whose rings pulse, progress is five rising EQ bars. A dark-mode settings card fills the stage and every
# setting is acted out (fit test plays and passes, Adaptive slider dragged, EQ preset picked, toggle + Customize
# Audio, face and ear scan). Captions: ink pill, spoken words turn white with a red bar under the current word.
# Cut: the new screen rises from below with a bounce and a red wave sweep. Music: 92 bpm electric piano, round bass,
# finger snaps. Count-down #5 -> #1, no intro (hook is spoken over the first demo). Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_airpodssound"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
FIRA = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-%s.ttf"; INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
_fc = {}
def fs(sz, wg="ExtraBold"):
    k = ("f", sz, wg)
    if k not in _fc: _fc[k] = ImageFont.truetype(FIRA % wg, int(sz * S))
    return _fc[k]
def it_(sz, wg="SemiBold"):
    k = ("i", sz, wg)
    if k not in _fc: _fc[k] = ImageFont.truetype(INTER % wg, int(sz * S))
    return _fc[k]
CREAM = (246, 238, 224); CREAM2 = (238, 226, 206); TAN = (222, 205, 178); INK = (22, 24, 42); RED = (232, 62, 44)
WHITE = (255, 255, 255); CARD = (24, 26, 40); ROW = (42, 45, 64); ROW2 = (58, 62, 86); GREY = (152, 157, 180)
GREEN = (62, 208, 132); SEP = (66, 70, 96); AMBER = (255, 190, 70)
URL = "kittenpawtutorials.com/en/airpods-sound-better-settings"

ITEMS = [
 dict(n=5, title=["EAR TIP", "FIT TEST"], kind="fit", path=["Settings", "Bluetooth", "Info button", "Ear Tip Fit Test"],
      sents=[("Five AirPods settings that make them sound better.", ["5 AirPods settings", "that make them", "sound better."]),
             ("Five. Run the Ear Tip Fit Test.", ["Five.", "Run the Ear Tip", "Fit Test."]),
             ("Settings, Bluetooth, the info button by your AirPods Pro. It checks each tip really seals.", ["Settings, Bluetooth,", "the info button", "by your AirPods Pro.", "It checks each tip", "really seals."])]),
 dict(n=4, title=["ADAPTIVE", "SLIDER"], kind="adaptive", path=["Settings", "Your AirPods", "Adaptive", "Slider"],
      sents=[("Four. Tune Adaptive Audio.", ["Four.", "Tune", "Adaptive Audio."]),
             ("In Settings, tap your AirPods, tap Adaptive, then drag the slider to let in less noise.", ["In Settings,", "tap your AirPods,", "tap Adaptive,", "drag the slider", "for less noise."])]),
 dict(n=3, title=["MUSIC EQ", "PRESETS"], kind="eq", path=["Settings", "Apps", "Music", "EQ"],
      sents=[("Three. Want more bass?", ["Three.", "Want more bass?"]),
             ("Settings, Apps, Music, then E Q, and pick Bass Booster.", ["Settings, Apps,", "Music, then EQ,", "pick Bass Booster."])]),
 dict(n=2, title=["HEADPHONE", "ACCOMMODATIONS"], kind="accom", path=["Settings", "Accessibility", "Audio & Visual", "Headphone Accommodations"],
      sents=[("Two. Headphone Accommodations.", ["Two.", "Headphone", "Accommodations."]),
             ("Settings, Accessibility, Audio and Visual. Switch it on, tap Customize Audio, and it tunes the sound to your hearing.", ["Settings,", "Accessibility,", "Audio & Visual.", "Switch it on,", "tap Customize Audio,", "and it tunes the sound", "to your hearing."])]),
 dict(n=1, title=["PERSONALIZED", "SPATIAL AUDIO"], kind="spatial", path=["Settings", "Your AirPods", "Audio & Routing", "Personalized Spatial Audio"],
      sents=[("One, the big one. Personalized Spatial Audio.", ["One,", "the big one.", "Personalized", "Spatial Audio."]),
             ("In Settings, tap your AirPods, then Audio and Routing. Your iPhone scans your face and ears to shape surround sound for you.", ["In Settings,", "tap your AirPods,", "then Audio & Routing.", "Your iPhone scans", "your face and ears", "to shape surround", "sound for you."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.25, lang="en-us"); return trim(a.astype(np.float32))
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
    a, caps, marks, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.16, 0.1, 0.5 if it["n"] > 1 else 0.85)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.2, 0.1, 2.6); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2), [round(s_["t0"], 2) for s_ in SEGS], [[round(m, 2) for m in s_["marks"]] for s_ in SEGS])
BPM = 92; BEAT = 60 / BPM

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
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 46 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(70 * alpha)))
    circ(d, x, y, r, fill=AMBER + (int(225 * alpha),), outline=WHITE + (int(255 * alpha),), width=6)
def ripple(d, x, y, p, col=RED):
    if p <= 0 or p >= 1: return
    for k in (0, 0.3):
        q = p - k
        if 0 < q < 1: circ(d, x, y, 36 + 90 * ease(q), outline=col + (int(255 * (1 - q) ** 1.5),), width=7)
def tapfinger(d, x, y, lt, t_tap, come=0.45, x_from=None, y_from=None):
    """finger glides in, presses at t_tap, lifts"""
    x_from = x + 120 if x_from is None else x_from; y_from = y + 190 if y_from is None else y_from
    a = cl((lt - (t_tap - come)) / 0.15) * (1 - cl((lt - (t_tap + 0.22)) / 0.18)); q = eio((lt - (t_tap - come)) / (come - 0.05))
    finger(d, mix(x_from, x, q), mix(y_from, y, q), press=1.0 if t_tap <= lt < t_tap + 0.2 else 0.0, alpha=a)
    ripple(d, x, y, (lt - t_tap) / 0.55)
SFX = []

# ---------- stage (dark settings card) ----------
SX0, SY0, SX1, SY1 = 60, 664, 960, 1420
MASK = Image.new("L", (P(W), P(H)), 0); ImageDraw.Draw(MASK).rounded_rectangle(box(SX0, SY0, SX1, SY1), P(48), fill=255)
CX = (SX0 + SX1) / 2
def navbar(d, title, backlabel=None):
    tx(d, CX, SY0 + 62, title, it_(38, "Bold"), WHITE, "mm")
    tx(d, SX0 + 40, SY0 + 60, "‹", it_(58, "Medium"), RED, "lm")
    if backlabel: tx(d, SX0 + 72, SY0 + 63, backlabel, it_(30, "Medium"), RED, "lm")
def row(d, y, label, h=96, hl=0.0, value=None, chev=True, tog=None, check=0.0, first=False, last=False, sub=None):
    x0, x1 = SX0 + 34, SX1 - 34
    rr(d, x0, y, x1, y + h, 26 if (first or last) else 0, fill=ROW)
    if first and not last: d.rectangle(box(x0, y + h / 2, x1, y + h), fill=ROW)
    if last and not first: d.rectangle(box(x0, y, x1, y + h / 2), fill=ROW)
    if hl > 0: rr(d, x0 + 6, y + 6, x1 - 6, y + h - 6, 20, fill=lerp(ROW, RED, 0.55 * hl))
    tx(d, x0 + 34, y + h / 2 - (14 if sub else 0), label, it_(36, "SemiBold"), WHITE, "lm")
    if sub: tx(d, x0 + 34, y + h / 2 + 24, sub, it_(24, "Medium"), GREY, "lm")
    if not last: d.line(box(x0 + 34, y + h, x1, y + h), fill=SEP, width=P(2))
    xr = x1 - 30
    if tog is not None:
        wv, hv = 88, 52; col = lerp((92, 96, 120), GREEN, tog); tx0 = xr - wv; ty = y + h / 2 - hv / 2
        rr(d, tx0, ty, tx0 + wv, ty + hv, hv / 2, fill=col); kx = tx0 + 5 + (wv - hv) * eio(tog)
        circ(d, kx + (hv - 10) / 2, ty + hv / 2, (hv - 10) / 2, fill=WHITE); return
    if check > 0:
        c = RED + (int(255 * cl(check)),); cx, cy = xr - 26, y + h / 2
        d.line([(P(cx - 16), P(cy)), (P(cx - 4), P(cy + 13)), (P(cx + 18), P(cy - 14))], fill=c, width=P(7), joint="curve"); return
    if chev:
        tx(d, xr, y + h / 2 - 3, "›", it_(46, "Medium"), GREY, "rm"); xr -= 34
    if value: tx(d, xr, y + h / 2, value, it_(32, "Medium"), GREY, "rm")
def bud(d, cx, cy, sc=1.0, side=1, glow=0.0, col=WHITE):
    """generic earbud: round head + short stem"""
    if glow > 0: circ(d, cx, cy, 92 * sc, fill=GREEN + (int(60 * glow),))
    rr(d, cx - 17 * sc + side * 14 * sc, cy + 10 * sc, cx + 17 * sc + side * 14 * sc, cy + 150 * sc, 17 * sc, fill=col)
    circ(d, cx, cy, 58 * sc, fill=col); circ(d, cx - side * 20 * sc, cy - 2 * sc, 20 * sc, fill=(60, 64, 86))
def arcs(d, cx, cy, side, t, n=3, col=RED, a=1.0):
    for k in range(n):
        ph = (t * 1.3 + k / n) % 1; r = 80 + 120 * ph; al = int(255 * (1 - ph) * a)
        if al > 4: d.arc(box(cx - r, cy - r, cx + r, cy + r), (-40 if side > 0 else 140), (40 if side > 0 else 220), fill=col + (al,), width=P(8))

def demo_fit(d, lt, M, D):
    t_tap = 0.75; t_s2 = 1.0; t_play = M[1] + 0.35; t_res = M[2] + (D - 0.8 - M[2]) * 0.62
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD)
    if lt < t_s2 + 0.25:
        navbar(d, "AirPods Pro", "Bluetooth")
        names = [("Name", "AirPods Pro"), ("Noise Control", None), ("Press and Hold AirPods", None), ("Ear Tip Fit Test", None), ("Audio & Routing", None)]
        for i, (nm, v) in enumerate(names):
            y = SY0 + 130 + i * 100; pul = 0.5 + 0.5 * math.sin(lt * 9)
            row(d, y, nm, 100, hl=(0.55 + 0.45 * pul) if i == 3 else 0, value=v, first=i == 0, last=i == 4)
        tapfinger(d, SX1 - 300, SY0 + 130 + 3 * 100 + 52, lt, t_tap, come=0.5)
    p2 = eio((lt - t_s2) / 0.25)
    if p2 > 0:
        ov = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD); navbar(o, "Ear Tip Fit Test", None)
        res = eio((lt - t_res) / 0.3); playing = t_play < lt < t_res
        for sgn, lab in ((-1, "L"), (1, "R")):
            cx = CX + sgn * 200; cy = SY0 + 300 + (5 * math.sin(lt * 3 + sgn) if playing else 0)
            if playing: arcs(o, cx, cy, sgn, lt)
            bud(o, cx, cy, 1.0, side=-sgn, glow=res)
            tx(o, cx, SY0 + 500, lab, it_(34, "Bold"), GREY, "mm")
            if res > 0:
                q = back((lt - t_res - (0.12 if sgn > 0 else 0)) / 0.3)
                if q > 0: tx(o, cx, SY0 + 556, "Good Seal", it_(40, "Bold"), GREEN + (int(255 * cl(q)),), "mm")
        by = SY1 - 110; hot = 1 - cl((lt - t_play) / 0.4) if lt > t_play else 0.4 + 0.4 * math.sin(lt * 8)
        circ(o, CX, by, 58, fill=lerp(RED, (255, 140, 120), cl(hot) * 0.6))
        if playing: rr(o, CX - 20, by - 22, CX - 6, by + 22, 4, fill=WHITE); rr(o, CX + 6, by - 22, CX + 20, by + 22, 4, fill=WHITE)
        else: o.polygon([(P(CX - 15), P(by - 26)), (P(CX - 15), P(by + 26)), (P(CX + 28), P(by))], fill=WHITE)
        tx(o, CX, SY1 - 30, "AirPods Pro 3: called Acoustic Seal Test", it_(24, "Medium"), GREY, "mm")
        tapfinger(o, CX, by + 6, lt, t_play, come=0.4, x_from=CX + 200, y_from=by - 60)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * p2))); d._image.paste(ov, (0, 0), ov)
def fit_sfx(T0, M, D): return [(T0 + 0.75, "tap"), (T0 + M[1] + 0.35, "tap"), (T0 + M[1] + 0.5, "tone"), (T0 + M[2] + (D - 0.8 - M[2]) * 0.62, "ding")]

def demo_adaptive(d, lt, M, D):
    act = M[1]; span = D - 0.8 - act; t_tap = act + span * 0.42; t_d0 = act + span * 0.62; t_d1 = act + span * 0.95
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD); navbar(d, "AirPods Pro", "Settings")
    tx(d, SX0 + 60, SY0 + 150, "LISTENING MODE", it_(26, "SemiBold"), GREY, "lm")
    x0, x1 = SX0 + 34, SX1 - 34; y = SY0 + 180; rr(d, x0, y, x1, y + 170, 28, fill=ROW)
    labs = ["Off", "Transparency", "Adaptive", "Noise\nCancellation"]; wseg = (x1 - x0 - 16) / 4
    sel = eio((lt - t_tap) / 0.2); pul = 0.5 + 0.5 * math.sin(lt * 8)
    for i, lb in enumerate(labs):
        sx = x0 + 8 + i * wseg; on = (1 - sel) if i == 3 else (sel if i == 2 else 0)
        if on > 0: rr(d, sx + 4, y + 10, sx + wseg - 4, y + 160, 22, fill=lerp(ROW, RED, on))
        elif i == 2 and lt < t_tap: rr(d, sx + 4, y + 10, sx + wseg - 4, y + 160, 22, outline=RED + (int(120 + 135 * pul),), width=4)
        cxx = sx + wseg / 2; circ(d, cxx, y + 58, 22, outline=WHITE, width=4)
        if i == 2:
            for k in (-1, 0, 1): rr(d, cxx - 3 + k * 10, y + 58 - (10 if k == 0 else 5), cxx + 3 + k * 10, y + 58 + (10 if k == 0 else 5), 2, fill=WHITE)
        lines = lb.split("\n")
        for j, ln in enumerate(lines): tx(d, cxx, y + (122 if len(lines) == 1 else 108 + j * 28), ln, it_(24, "SemiBold"), WHITE, "mm")
    # slider panel
    q = back((lt - t_tap - 0.1) / 0.3); sv = eio((lt - t_d0) / (t_d1 - t_d0))
    if q > 0:
        yy = y + 210; rr(d, x0, yy, x1, yy + 330 * min(1, q), 28, fill=ROW)
        if q > 0.7:
            tx(d, x0 + 34, yy + 50, "Customize Adaptive Audio", it_(34, "SemiBold"), WHITE, "lm")
            nb = 30; bw = (x1 - x0 - 68) / nb
            for k in range(nb):       # ambient noise bars shrink as the slider moves to Less Noise
                hgt = (18 + 62 * abs(math.sin(k * 1.7 + lt * 6)) * abs(math.sin(k * .37 + lt * 2.1))) * (1 - 0.78 * sv)
                rr(d, x0 + 34 + k * bw + 3, yy + 150 - hgt, x0 + 34 + (k + 1) * bw - 3, yy + 150, 4, fill=lerp(RED, GREEN, sv))
            ty = yy + 222; tx0, tx1 = x0 + 60, x1 - 60; kx = mix((tx0 + tx1) / 2, tx0 + 40, sv)
            rr(d, tx0, ty - 6, tx1, ty + 6, 6, fill=ROW2); rr(d, tx0, ty - 6, kx, ty + 6, 6, fill=WHITE)
            circ(d, kx, ty, 30, fill=WHITE)
            tx(d, tx0, ty + 66, "Less Noise", it_(28, "SemiBold"), lerp(GREY, GREEN, sv), "lm"); tx(d, tx1, ty + 66, "More Noise", it_(28, "SemiBold"), GREY, "rm")
            fa = cl((lt - (t_d0 - 0.3)) / 0.2); finger(d, kx + 6, ty + 16, press=1.0 if lt > t_d0 else 0.0, alpha=fa * 0.92)
    tapfinger(d, x0 + 8 + 2.5 * wseg, y + 100, lt, t_tap, come=0.5)
def adaptive_sfx(T0, M, D):
    act = M[1]; span = D - 0.8 - act; return [(T0 + act + span * 0.42, "tap"), (T0 + act + span * 0.42 + 0.12, "pop"), (T0 + act + span * 0.62, "slide"), (T0 + act + span * 0.95, "ding")]

EQ_FLAT = [0.5] * 10; EQ_BASS = [0.95, 0.9, 0.8, 0.66, 0.54, 0.5, 0.5, 0.5, 0.5, 0.5]
def demo_eq(d, lt, M, D):
    act = M[1]; span = D - 0.8 - act; t_tap = act + span * 0.72
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD); navbar(d, "EQ", "Music")
    sel = eio((lt - t_tap) / 0.3); x0, x1 = SX0 + 34, SX1 - 34; bw = (x1 - x0) / 10
    for k in range(10):
        v = mix(EQ_FLAT[k], EQ_BASS[k], back((lt - t_tap - k * 0.03) / 0.4) if lt > t_tap else 0); jit = 0.06 * math.sin(lt * 9 + k * 1.3)
        hgt = 140 * (v + jit)
        rr(d, x0 + k * bw + 12, SY0 + 262 - hgt, x0 + (k + 1) * bw - 12, SY0 + 262, 10, fill=lerp(GREY, RED, sel * (1 if k < 4 else 0.25)))
    names = ["Off", "Acoustic", "Bass Booster", "Classical", "Dance"]
    for i, nm in enumerate(names):
        y = SY0 + 290 + i * 90; pul = 0.5 + 0.5 * math.sin(lt * 8)
        row(d, y, nm, 90, hl=(0.3 + 0.3 * pul) * (1 - sel) + 0.75 * sel if i == 2 else 0, chev=False,
            check=(1 - sel) if i == 0 else (sel if i == 2 else 0), first=i == 0, last=i == 4)
    tapfinger(d, SX1 - 330, SY0 + 290 + 2 * 90 + 50, lt, t_tap, come=0.55)
def eq_sfx(T0, M, D):
    act = M[1]; span = D - 0.8 - act; return [(T0 + act + span * 0.72, "tap"), (T0 + act + span * 0.72 + 0.05, "bass")]

def demo_accom(d, lt, M, D):
    act = M[1]; span = D - 0.8 - act; t_on = act + span * 0.38; t_cu = act + span * 0.58; t_use = act + span * 0.86
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD); navbar(d, "Headphone Accommodations", None)
    on = eio((lt - t_on) / 0.25); y = SY0 + 130; pul = 0.5 + 0.5 * math.sin(lt * 8)
    row(d, y, "Headphone Accommodations", 104, tog=on, first=True, last=True, hl=(0.35 + 0.3 * pul) * (1 - on))
    cu = eio((lt - t_cu) / 0.25)
    if on > 0.05:
        a = int(255 * on); y2 = y + 134
        rr(d, SX0 + 34, y2, SX1 - 34, y2 + 100, 26, fill=lerp(ROW, RED, 0.25 + 0.5 * (pul * (1 - cu)) + 0.2 * cu))
        tx(d, CX, y2 + 50, "Customize Audio", it_(38, "Bold"), WHITE + (a,), "mm")
        # waveform: thin and uneven before, full after
        wy = y2 + 250; x0, x1 = SX0 + 70, SX1 - 70; n = 46; use = eio((lt - t_use) / 0.35)
        rr(d, SX0 + 34, y2 + 130, SX1 - 34, y2 + 370, 26, fill=ROW)
        for k in range(n):
            xx = x0 + (x1 - x0) * k / (n - 1); base = abs(math.sin(k * 0.45 + lt * 5)) * (0.35 + 0.65 * abs(math.sin(k * 0.13 + 1)))
            thin = base * (0.25 + 0.5 * (k / n)); full = 0.35 + 0.65 * base; v = mix(thin, full, cu * (0.5 + 0.5 * use))
            rr(d, xx - 5, wy - 90 * v, xx + 5, wy + 90 * v, 5, fill=lerp(GREY, GREEN, use) + (a,))
        if cu > 0:
            q = back((lt - t_use) / 0.3)
            if q > 0:
                rr(d, CX - 250, y2 + 400, CX + 250, y2 + 400 + 84 * min(1, q), 42, fill=GREEN)
                if q > 0.6: tx(d, CX, y2 + 442, "Use Custom Settings", it_(32, "Bold"), CARD, "mm")
        tapfinger(d, CX + 120, y2 + 58, lt, t_cu, come=0.4, x_from=SX1 - 120, y_from=y + 60)
    tapfinger(d, SX1 - 108, y + 58, lt, t_on, come=0.5)
def accom_sfx(T0, M, D):
    act = M[1]; span = D - 0.8 - act; return [(T0 + act + span * 0.38, "switch"), (T0 + act + span * 0.58, "tap"), (T0 + act + span * 0.86, "ding")]

def demo_spatial(d, lt, M, D):
    act = M[1]; span = D - 1.0 - act; t_tap = act + span * 0.18; t_s2 = t_tap + 0.25
    steps = [("Front view", act + span * 0.52), ("Right ear", act + span * 0.66), ("Left ear", act + span * 0.80)]; t_orb = act + span * 0.84
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD)
    if lt < t_s2 + 0.25:
        navbar(d, "Audio & Routing", "AirPods Pro"); pul = 0.5 + 0.5 * math.sin(lt * 8)
        for i, nm in enumerate(["Personalized Volume", "Conversation Awareness", "Personalized Spatial Audio", "Spatialize Stereo"]):
            row(d, SY0 + 130 + i * 104, nm, 104, hl=(0.5 + 0.4 * pul) if i == 2 else 0, tog=(1.0 if i == 0 else 0.0) if i in (0, 1) else None, first=i == 0, last=i == 3)
        tapfinger(d, SX1 - 300, SY0 + 130 + 2 * 104 + 56, lt, t_tap, come=0.5)
    p2 = eio((lt - t_s2) / 0.25)
    if p2 > 0:
        ov = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(SX0, SY0, SX1, SY1), fill=CARD); navbar(o, "Personalize Spatial Audio", None)
        hx, hy = SX0 + 280, SY0 + 400; done = sum(1 for _, ts in steps if lt >= ts)
        turn = (-1 if done == 1 else (1 if done == 2 else 0)) * eio((lt - steps[min(done, 2) - 1][1]) / 0.3) if 0 < done < 3 else 0
        circ(o, hx, hy, 176, outline=lerp(GREY, GREEN, done / 3), width=6)                # capture ring
        o.arc(box(hx - 176, hy - 176, hx + 176, hy + 176), -90, -90 + 120 * done + (120 * cl((lt - t_s2) / max(0.2, steps[0][1] - t_s2)) if done == 0 else 0), fill=GREEN, width=P(12))
        circ(o, hx + turn * 26, hy - 6, 104, fill=(206, 210, 226)); rr(o, hx - 60 + turn * 26, hy + 84, hx + 60 + turn * 26, hy + 150, 30, fill=(206, 210, 226))
        for sgn in (-1, 1):
            ex = hx + turn * 26 + sgn * (104 + 4) * (1 - 0.5 * (turn * sgn > 0)); ear_on = (sgn > 0 and done >= 2) or (sgn < 0 and done >= 3)
            rr(o, ex - 15, hy - 34, ex + 15, hy + 26, 15, fill=GREEN if ear_on else (170, 175, 196))
        if lt < t_orb:
            sy = hy - 150 + 300 * (0.5 + 0.5 * math.sin(lt * 4.5)); o.line(box(hx - 150, sy, hx + 150, sy), fill=RED + (220,), width=P(6))
        else:
            for k in range(6):
                ang = lt * 2.2 + k * math.pi / 3; ox, oy = hx + 228 * math.cos(ang), hy + 70 * math.sin(ang); zz = 0.6 + 0.4 * math.sin(ang)
                circ(o, ox, oy, 12 + 9 * zz, fill=lerp(RED, AMBER, zz) + (int(140 + 115 * zz),))
        for i, (nm, ts) in enumerate(steps):
            yy = SY0 + 270 + i * 112; q = back((lt - ts) / 0.3); x = SX0 + 540
            circ(o, x, yy, 30, fill=GREEN if q > 0 else None, outline=None if q > 0 else GREY, width=4)
            if q > 0.3: o.line([(P(x - 14), P(yy)), (P(x - 4), P(yy + 11)), (P(x + 15), P(yy - 12))], fill=CARD, width=P(7), joint="curve")
            tx(o, x + 54, yy, nm, it_(38, "SemiBold"), WHITE if q > 0 else GREY, "lm")
        tx(o, CX, SY1 - 44, "Needs an iPhone with a TrueDepth camera", it_(26, "Medium"), GREY, "mm")
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * p2))); d._image.paste(ov, (0, 0), ov)
def spatial_sfx(T0, M, D):
    act = M[1]; span = D - 1.0 - act
    return [(T0 + act + span * 0.18, "tap"), (T0 + act + span * 0.52, "pop"), (T0 + act + span * 0.66, "pop"), (T0 + act + span * 0.80, "pop"), (T0 + act + span * 0.84, "ding")]
DEMOS = dict(fit=demo_fit, adaptive=demo_adaptive, eq=demo_eq, accom=demo_accom, spatial=demo_spatial)
SFXF = dict(fit=fit_sfx, adaptive=adaptive_sfx, eq=eq_sfx, accom=accom_sfx, spatial=spatial_sfx)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.02, "whoosh"))
        SFX += SFXF[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.02, "whoosh"))

def synth(kind):
    rng = np.random.default_rng(sum(map(ord, kind)))
    if kind == "tap":
        n = int(0.06 * SR); x = np.arange(n) / SR
        return (rng.normal(0, 1, n) * np.exp(-x * 220) * 0.4 + np.sin(2 * np.pi * 320 * x) * np.exp(-x * 70) * 0.8) * 0.32
    if kind == "switch":
        n = int(0.09 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 900 * x) * np.exp(-x * 90) + 0.6 * np.roll(np.sin(2 * np.pi * 1350 * x) * np.exp(-x * 90), int(0.03 * SR))) * 0.24
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 480 + 520 * np.exp(-x * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.6 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1174.7 * x) + 0.5 * np.sin(2 * np.pi * 1760 * x) + 0.3 * np.sin(2 * np.pi * 2349 * x)) * np.exp(-x * 8) * 0.15
    if kind == "tone":      # short test chime for the fit test
        n = int(0.9 * SR); x = np.arange(n) / SR; e = np.minimum(1, x / 0.05) * np.exp(-x * 3.2)
        return (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 554.4 * x) + np.sin(2 * np.pi * 659.3 * x)) * e * 0.07
    if kind == "bass":
        n = int(0.5 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(55 + 40 * np.exp(-x * 14)) / SR) * np.exp(-x * 7) * 0.5
    if kind == "slide":
        n = int(0.5 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
        nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(30) / 30, mode="same"); return nz * e * 0.8
    n = int(0.34 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.5
    nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(36) / 36, mode="same"); return nz * e * 1.1
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 92 bpm, electric piano chords (Dm9, Bbmaj7, Fmaj7, C6), round bass, kick on 1 and 3, finger snap on 2 and 4
mus = np.zeros(N + 2 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if 0 <= i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.24 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(46 + 80 * np.exp(-xk * 30)) / SR) * np.exp(-xk * 13)
xs = np.arange(int(0.07 * SR)) / SR; snap = np.random.default_rng(3).normal(0, 1, len(xs)); snap = (snap - np.convolve(snap, np.ones(8) / 8, mode="same")) * np.exp(-xs * 75)
CH = [[146.83, 220.0, 261.63, 329.63], [116.54, 174.61, 220.0, 293.66], [174.61, 220.0, 261.63, 329.63], [130.81, 196.0, 220.0, 329.63]]
RT = [73.42, 58.27, 87.31, 65.41]
xc = np.arange(int(BEAT * 1.9 * SR)) / SR; xb = np.arange(int(BEAT * 0.95 * SR)) / SR
for i in range(int(TOT / BEAT) + 1):
    tm = i * BEAT; bar = (i // 4) % 4; b = i % 4
    if b in (0, 2): add(tm, kick * 0.5)
    if b in (1, 3): add(tm, snap * 0.16)
    if b in (0, 2) or (b == 3 and bar % 2 == 1):
        f0 = RT[bar]; add(tm, (np.sin(2 * np.pi * f0 * xb) + 0.35 * np.sin(2 * np.pi * 2 * f0 * xb)) * np.exp(-xb * 4) * 0.30)
    if b == 0 or (b == 2 and bar % 2 == 0):
        ch = sum((np.sin(2 * np.pi * f * xc) + 0.3 * np.sin(2 * np.pi * 2 * f * xc) * np.exp(-xc * 6)) for f in CH[bar])
        add(tm + (0 if b == 0 else BEAT / 2), ch * np.exp(-xc * 2.6) * (1 + 0.25 * np.sin(2 * np.pi * 5 * xc)) * 0.042)
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max()
mx = vn * 1.0 + mus * env * duck * 0.72 + fx * 0.30
mx = np.tanh(mx * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
def rms(a): return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(a ** 2)))))
print("rms voice %.1f dB, music(ducked) %.1f dB, mix %.1f dB, peak %.2f" % (rms(vn[np.abs(vn) > 0.02]), rms((mus * env * duck * 0.72)[np.abs(vn) > 0.02]), rms(mx), np.abs(mx).max()))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)), CREAM); _bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(CREAM, CREAM2, (y / P(H)) ** 1.6))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for k, (yy, amp, sp, col) in enumerate(((250, 46, 0.7, TAN), (430, 30, -0.5, TAN), (600, 22, 0.9, (232, 214, 190)))):
        pts = [(P(x), P(yy + amp * math.sin(x * 0.011 + t * sp + k) * math.sin(x * 0.0037 - t * sp * 0.6 + k * 2))) for x in range(-20, W + 40, 20)]
        d.line(pts, fill=col + (150,), width=P(5), joint="curve")
    bt = (t / BEAT) % 1; pulse = math.exp(-bt * 4)         # decorative EQ bars along the bottom, behind the app overlays
    for k in range(18):
        hgt = 60 + 170 * abs(math.sin(k * 0.9 + t * 1.7)) * (0.55 + 0.45 * pulse) + 40 * abs(math.sin(k * 2.3 + t * 3))
        rr(d, 40 + k * 56, 1900 - hgt, 40 + k * 56 + 38, 1900, 10, fill=(RED if k % 6 == 2 else TAN) + (120,))
    return im

def captions(d, caps, lt, y=1482):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = fs(72); s = chunk; wv = tw(s, f)
            while wv > 800: f = fs(int(f.size / S) - 4); wv = tw(s, f)
            x0 = 60 + (890 - wv) / 2; yy = y + (1 - ease(p)) * 14
            rr(d, x0 - 34, yy - 56, x0 + wv + 34, yy + 56, 56, fill=INK + (245,))
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                on = prog >= i / n; cur = i / n <= prog < (i + 1) / n
                tx(d, x, yy - 3, w, f, WHITE if on else (120, 124, 150), "lm")
                if cur: rr(d, x, yy + 34, x + tw(w, f), yy + 42, 4, fill=RED)
                x += tw(w + " ", f)
            return

def speaker(d, cx, cy, n, lt, t):
    bt = (t / BEAT) % 1; pulse = math.exp(-bt * 5)
    q = back(lt / 0.35)
    circ(d, cx, cy, 138 * q, fill=INK); circ(d, cx, cy, (118 + 6 * pulse) * q, outline=(70, 74, 100), width=5)
    circ(d, cx, cy, (92 + 10 * pulse) * q, fill=RED)
    for k in range(2):
        ph = (t / BEAT / 2 + k / 2) % 1; circ(d, cx, cy, 140 + 60 * ph, outline=RED + (int(120 * (1 - ph)),), width=5)
    if q > 0.5: tx(d, cx, cy - 6, str(n), fs(150, "Black"), WHITE, "mm")

def chips(d, path, lt, t_in, y0):
    x = 60; y = y0; f = it_(32, "SemiBold"); n = len(path); padc = 36
    for i, ch in enumerate(path):
        wv = tw(ch, f) + padc; last = i == n - 1
        if x + wv > 950: x = 60; y += 68
        q = back((lt - t_in - i * 0.14) / 0.25)
        if q > 0:
            rr(d, x, y - 27 * min(1, q), x + wv, y + 27 * min(1, q), 27, fill=RED if last else None, outline=None if last else INK, width=0 if last else 3)
            if q > 0.6: tx(d, x + padc / 2, y - 1, ch, f, WHITE if last else INK, "lm")
        x += wv + 8
        if not last:
            if q > 0.6: tx(d, x + 2, y - 3, "›", it_(34, "Bold"), INK + (170,), "lm")
            x += 26

def header(d, it, lt, D, M, t):
    hook = it["n"] == 5 and lt < M[1] - 0.1      # first seconds: the promise sits where the item title will be
    tx(d, 60, 96, "5 AIRPODS SETTINGS FOR BETTER SOUND", it_(27, "Bold"), INK + (200,), "lm")
    for i in range(5):       # progress: rising EQ bars, filled as the countdown advances
        on = i <= 5 - it["n"]; hgt = 22 + i * 9
        rr(d, 760 + i * 38, 112 - hgt, 760 + i * 38 + 26, 112, 6, fill=RED if on else TAN)
    if hook:
        q = ease(lt / 0.25); a = int(255 * q)
        tx(d, 60, 250, "5 AIRPODS", fs(142, "Black"), INK + (a,), "lm"); tx(d, 60, 392, "SETTINGS", fs(142, "Black"), RED + (a,), "lm")
        q2 = back((lt - 0.3) / 0.3)
        if q2 > 0:
            f = fs(52); s = "THAT MAKE THEM SOUND BETTER"; wv = tw(s, f)
            rr(d, 60, 520 - 46 * min(1, q2), 60 + wv + 56, 520 + 46 * min(1, q2), 18, fill=INK)
            if q2 > 0.6: tx(d, 88, 518, s, f, CREAM, "lm")
        return
    l0 = lt - (M[1] - 0.1 if it["n"] == 5 else 0)
    speaker(d, 196, 316, it["n"], l0, t)
    for i, line in enumerate(it["title"]):
        q = ease((l0 - 0.08 - i * 0.08) / 0.3); ft = fs(92)
        while tw(line, ft) > 950 - 372: ft = fs(int(ft.size / S) - 4)
        tx(d, 372 + (1 - q) * 70, 268 + i * 100, line, ft, (INK if i == 0 else RED) + (int(255 * q),), "lm")
    chips(d, it["path"], l0, 0.4, 520)

def frame(t):
    sg = next((s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"]), SEGS[-1])
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt, D, sg["marks"], t)
        sl = Image.new("RGB", im.size, CARD); sd = ImageDraw.Draw(sl, "RGBA")
        DEMOS[it["kind"]](sd, lt, sg["marks"], D)
        sl = sl.convert("RGBA"); sl.putalpha(MASK)
        enter = back(lt / 0.42) if it["n"] != 5 else 1.0; off = int(P((1 - enter) * 900))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 8, SY0 + 24, SX1 - 8, SY1 + 28), P(48), fill=(70, 40, 20, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(P(18)))
        tmp = Image.new("RGBA", im.size, (0, 0, 0, 0)); tmp.alpha_composite(sh); tmp.alpha_composite(sl)
        if off: tmp = tmp.transform(tmp.size, Image.AFFINE, (1, 0, 0, 0, 1, -off))
        L.alpha_composite(tmp); d = ImageDraw.Draw(L)
        if it["n"] != 5 and lt < 0.4:          # red wave sweep on the cut
            px = -200 + (W + 400) * ease(lt / 0.4)
            pts = [(P(px + 60 * math.sin(yy * 0.02 + lt * 30)), P(yy)) for yy in range(640, 1460, 20)]
            d.line(pts, fill=RED + (int(230 * (1 - lt / 0.4)),), width=P(14), joint="curve")
        captions(d, sg["caps"], lt)
    else:
        for i, (line, col) in enumerate((("WHICH ONE", INK), ("DID YOU", INK), ("NOT KNOW?", RED))):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 60 + (1 - q) * -90, 330 + i * 168, line, fs(156, "Black"), col + (int(255 * q),), "lm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 60, 830, 60 + 610, 830 + 116 * min(1, q), 58, fill=INK)
            if q > 0.6: tx(d, 60 + 50, 886, "COMMENT BELOW", fs(64), CREAM, "lm")
        for i in range(5):
            q = back((lt - 0.75 - i * 0.07) / 0.3)
            if q > 0:
                circ(d, 118 + i * 132, 1070, 56 * min(1, q), fill=RED if i == 4 else INK); tx(d, 118 + i * 132, 1066, str(5 - i), fs(60, "Black"), WHITE + (int(255 * cl(q)),), "mm")
        q = ease((lt - 0.7) / 0.35)
        if q > 0:
            a = int(255 * q); rr(d, 60, 1180, 950, 1480, 40, fill=CARD + (a,))
            tx(d, 104, 1244, "Full guide:", it_(44, "Bold"), AMBER + (a,), "lm")
            u1, u2 = URL.split("/en/"); u1 += "/en/"; f = it_(50, "Bold")
            while max(tw(u1, f), tw(u2, f)) > 950 - 60 - 88: f = it_(int(f.size / S) - 1, "Bold")
            tx(d, 104, 1334, u1, f, WHITE + (a,), "lm"); tx(d, 104, 1408, u2, f, WHITE + (a,), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio": sys.exit()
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
        rng_ = range(part * nf // NP, (part + 1) * nf // NP)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
