import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 AirPods Pro 3 tips every new owner needs (iOS 27).
# Look: "night run" - graphite black field, electric lime + hot pink pulse, a heartbeat trace that travels across the
# back and slow sound rings (audio you wear while you train). Bitter slab headlines + Roboto UI.
# Layout: the number sits in a charging-case shaped tile at the top left whose lid light blinks, title to its right,
# menu path chips under it, a wide light screen card fills the middle. Every tip is acted out (the name is erased and
# retyped, a stem is pressed once then twice during a call and a tick moves to Press Once, a finger slides along a
# stem while the volume column follows, a walker leaves a pin behind and an alert drops, a workout starts and a heart
# beats while the BPM climbs). Captions: graphite pill with a lime edge, spoken word turns lime under a tiny meter.
# Cut: the new screen pops in from 85% with a lime pulse ring. Music: 112 bpm arpeggio in A minor, sub bass, soft clap.
# Count-down #5 -> #1, no intro (the hook is spoken over the first demo). Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_airpodspro3"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
BIT = f"{GF}/bitter/Bitter[wght].ttf"; ROB = f"{GF}/roboto/Roboto[wdth,wght].ttf"
_fc = {}
def _var(path, sz, wg):
    k = (path, sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(path, int(sz * S))
        try:
            vals = []
            for a in f.get_variation_axes():
                nm = str(a.get("name", b"")).lower()
                vals.append(wg if "weight" in nm or "wght" in nm else a.get("default", a["maximum"]))
            f.set_variation_by_axes(vals)
        except Exception: pass
        _fc[k] = f
    return _fc[k]
def bt(sz, wg=900): return _var(BIT, sz, wg)
def rb(sz, wg=600): return _var(ROB, sz, wg)
NIGHT = (14, 16, 20); COAL = (30, 34, 44); LIME = (198, 255, 64); PINK = (255, 62, 116); WHITE = (255, 255, 255)
INK = (16, 18, 24); SCR = (242, 244, 248); ROW = (255, 255, 255); SEP = (220, 224, 232); SUB = (122, 128, 142)
TXT = (20, 22, 30); GREEN = (52, 199, 89); GREY = (200, 204, 214); BLUE = (20, 110, 230); RED = (236, 66, 72)
BUD = (246, 247, 250); BUD2 = (214, 218, 228); MAP = (226, 236, 224); ROAD = (255, 255, 255)

URL = "kittenpawtutorials.com/en/airpods-pro-3-tips"
ITEMS = [
 dict(n=5, title=["GIVE THEM", "A NAME"], kind="rename", path=["Settings", "Your AirPods", "Tap the name"],
      sents=[("Five AirPods Pro 3 tips every new owner needs.", ["5 AirPods Pro 3", "tips every", "new owner needs."]),
             ("First, name them. Settings, your AirPods, tap the name.", ["First,", "name them.", "Settings,", "your AirPods,", "tap the name."])]),
 dict(n=4, title=["HANG UP", "FROM THE STEM"], kind="calls", path=["Settings", "Your AirPods", "End Call", "Press Once"],
      sents=[("Four. On a call, one press on the stem mutes you, two presses hang up.", ["Four.", "On a call,", "one press", "mutes you,", "two presses", "hang up."]),
             ("Prefer it flipped? Settings, your AirPods, End Call, Press Once.", ["Prefer it", "flipped?", "Settings,", "your AirPods,", "End Call,", "Press Once."])]),
 dict(n=3, title=["VOLUME ON", "THE STEM"], kind="swipe", path=["Settings", "Accessibility", "AirPods", "Volume Swipe"],
      sents=[("Three. Slide a finger up or down the stem and the volume follows.", ["Three.", "Slide a finger", "up or down", "the stem", "and the volume", "follows."]),
             ("Too touchy? Settings, Accessibility, AirPods, Volume Swipe, then pick a swipe length.", ["Too touchy?", "Settings,", "Accessibility,", "AirPods,", "Volume Swipe,", "pick a", "swipe length."])]),
 dict(n=2, title=["NEVER LEAVE", "THEM BEHIND"], kind="left", path=["Find My", "Devices", "Your AirPods", "Notify When Left Behind"],
      sents=[("Two. Your iPhone can warn you when you walk off without them.", ["Two.", "Your iPhone", "can warn you", "when you", "walk off", "without them."]),
             ("Find My, Devices, your AirPods, Notify When Left Behind.", ["Find My,", "Devices,", "your AirPods,", "Notify When", "Left Behind."])]),
 dict(n=1, title=["HEART RATE", "IN YOUR EARS"], kind="heart", path=["Fitness", "Workout", "Start a workout"],
      sents=[("And number one. They read your heart rate.", ["And number one.", "They read", "your heart rate."]),
             ("Open Fitness, start a workout, and your pulse shows up live. No watch required.", ["Open Fitness,", "start a workout,", "your pulse", "shows up live.", "No watch", "required."])]),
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
    a, _ = K.create(t, voice="af_heart", speed=1.27, lang="en-us"); return trim(a.astype(np.float32))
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
    a, caps, marks, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.2, 0.1, 0.55 if it["n"] > 1 else 0.9)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.15, 0.1, 2.7); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2))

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
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 46 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(10, 12, 16, int(70 * alpha)))
    circ(d, x, y, r, fill=PINK + (int(220 * alpha),), outline=WHITE + (int(255 * alpha),), width=6)
def ripple(d, x, y, p, col=LIME):
    if p <= 0 or p >= 1: return
    for k in (0, 0.28):
        q = p - k
        if 0 < q < 1: circ(d, x, y, 36 + 90 * ease(q), outline=col + (int(255 * (1 - q) ** 1.5),), width=7)
def toggle(d, x, y, on):
    wv, hv = 96, 56; col = lerp(GREY, GREEN, on)
    rr(d, x, y, x + wv, y + hv, hv / 2, fill=col); kx = x + 5 + (wv - hv) * eio(on)
    circ(d, kx + (hv - 10) / 2, y + hv / 2, (hv - 10) / 2, fill=WHITE)
def heart(d, cx, cy, r, fill):
    circ(d, cx - r * 0.5, cy - r * 0.3, r * 0.56, fill=fill); circ(d, cx + r * 0.5, cy - r * 0.3, r * 0.56, fill=fill)
    d.polygon([(P(cx - r * 1.02), P(cy - r * 0.08)), (P(cx + r * 1.02), P(cy - r * 0.08)), (P(cx), P(cy + r * 1.05))], fill=fill)
def earbud(d, cx, cy, sc=1.0, glow=0.0, flip=1, pressed=0.0):
    """Generic in-ear bud: round body, soft tip, stem pointing down. (cx, cy) is the middle of the body."""
    bw = 92 * sc; sw = 44 * sc; sl = 250 * sc
    if glow > 0: circ(d, cx, cy, bw * (1.25 + 0.25 * glow), outline=PINK + (int(200 * glow),), width=8)
    rr(d, cx - sw / 2 + 5, cy + 6, cx + sw / 2 + 5, cy + sl + 6, sw / 2, fill=(170, 176, 190))
    rr(d, cx - sw / 2, cy, cx + sw / 2, cy + sl, sw / 2, fill=lerp(BUD, LIME, pressed * 0.55))
    rr(d, cx - sw / 2 + 9 * sc, cy + sl * 0.42, cx - sw / 2 + 15 * sc, cy + sl * 0.82, 3, fill=BUD2)
    circ(d, cx + 4, cy + 5, bw, fill=(170, 176, 190)); circ(d, cx, cy, bw, fill=BUD)
    d.ellipse(box(cx - flip * bw * 1.42 - bw * .42, cy - bw * .55, cx - flip * bw * 1.42 + bw * .62, cy + bw * .55), fill=(206, 210, 222))
    circ(d, cx - flip * bw * .2, cy - bw * .1, bw * .8, fill=BUD)
    rr(d, cx + flip * bw * .3, cy - bw * .5, cx + flip * bw * .62, cy - bw * .32, 6, fill=(40, 44, 54))
    return (cx, cy + sl * 0.62)                      # the spot on the stem that gets pressed

# ---------- stage ----------
SX0, SY0, SX1, SY1 = 60, 590, 950, 1330; CX = (SX0 + SX1) / 2
MASK = Image.new("L", (P(W), P(H)), 0); ImageDraw.Draw(MASK).rounded_rectangle(box(SX0, SY0, SX1, SY1), P(44), fill=255)
def nav(d, title, backl="Settings"):
    tx(d, SX0 + 40, SY0 + 62, "‹ " + backl, rb(34, 500), BLUE, "lm"); tx(d, CX, SY0 + 62, title, rb(38, 700), TXT, "mm")
def rows(d, y, items, hi=-1, pul=0.0, rh=112):
    """items: (label, value, kind) kind in chev/none/tick/toggle(value 0..1). Returns row centre ys."""
    rr(d, SX0 + 30, y, SX1 - 30, y + rh * len(items), 28, fill=ROW); ys = []
    for i, (lab, val, kind) in enumerate(items):
        yy = y + i * rh; ys.append(yy + rh / 2)
        if i == hi: rr(d, SX0 + 38, yy + 8, SX1 - 38, yy + rh - 8, 22, fill=lerp(ROW, LIME, 0.3 + 0.3 * pul))
        tx(d, SX0 + 70, yy + rh / 2, lab, rb(40, 600), TXT, "lm")
        if kind == "toggle": toggle(d, SX1 - 176, yy + rh / 2 - 28, val)
        elif kind == "tick":
            if val > 0.05:
                x = SX1 - 110; q = cl(val)
                d.line([(P(x - 20), P(yy + rh / 2)), (P(x - 6), P(yy + rh / 2 + 15 * q)), (P(x - 6 + 30 * q), P(yy + rh / 2 + 15 - 40 * q))], fill=BLUE, width=P(8), joint="curve")
        else:
            xr = SX1 - 70
            if kind == "chev": tx(d, xr, yy + rh / 2 - 3, "›", rb(48, 500), GREY, "rm"); xr -= 36
            if val: tx(d, xr, yy + rh / 2, val, rb(36, 500), SUB, "rm")
        if i < len(items) - 1: d.line(box(SX0 + 70, yy + rh, SX1 - 30, yy + rh), fill=SEP, width=P(3))
    return ys
def xfade(sl, draw_b, a):
    """Blend a second screen over the stage."""
    if a <= 0: return
    b = Image.new("RGB", sl.size, SCR); draw_b(ImageDraw.Draw(b, "RGBA"))
    bx = box(SX0, SY0, SX1, SY1)
    sl.paste(b.crop(bx) if a >= 1 else Image.blend(sl.crop(bx), b.crop(bx), a), bx[:2])

def T(kind, M, D):
    """Timings shared by the drawing code and the sound effects."""
    m1 = M[1]; sp = D - 0.55 - m1
    if kind == "rename": return dict(tap=0.75, er=1.0, ty=1.5, done=2.7, tap2=m1 + sp * 0.5, er2=m1 + sp * 0.5 + 0.2, ty2=m1 + sp * 0.5 + 0.65, done2=m1 + sp * 0.5 + 1.75)
    if kind == "calls":
        f = m1 - M[0]; return dict(p1=M[0] + f * 0.42, p2=M[0] + f * 0.76, p3=M[0] + f * 0.76 + 0.2, sw=m1 - 0.1, tap=m1 + sp * 0.78)
    if kind == "swipe":
        f = m1 - M[0]; return dict(up=M[0] + f * 0.22, dn=M[0] + f * 0.62, end=m1 - 0.1, sw=m1 + 0.05, tap=m1 + sp * 0.8)
    if kind == "left":
        f = m1 - M[0]; return dict(walk=M[0] + f * 0.15, alert=M[0] + f * 0.62, sw=m1 - 0.05, tap=m1 + sp * 0.68)
    f = m1 - M[0]; return dict(sw=m1 - 0.05, tap=m1 + sp * 0.3, run=m1 + sp * 0.3 + 0.15)

NAMES = ["AirPods Pro", "Gym Buds", "Do Not Borrow"]
def demo_rename(sl, d, lt, M, D):
    e = T("rename", M, D)
    def name_at():
        for (tap, er, ty, dn, old, new) in ((e["tap2"], e["er2"], e["ty2"], e["done2"], NAMES[1], NAMES[2]), (e["tap"], e["er"], e["ty"], e["done"], NAMES[0], NAMES[1])):
            if lt >= tap:
                if lt < er: return old, True
                if lt < ty: return old[:int(len(old) * (1 - cl((lt - er) / (ty - er - 0.1))))], True
                if lt < dn: return new[:int(math.ceil(len(new) * cl((lt - ty) / (dn - ty - 0.15))))], True
                return new, False
        return NAMES[0], False
    nm, editing = name_at()
    nav(d, "Your AirPods")
    # hero: a pair of buds and the name under them
    by = SY0 + 150
    earbud(d, CX - 80, by, 0.52, flip=1); earbud(d, CX + 80, by, 0.52, flip=-1)
    for (dn_, k) in ((e["done"], 0), (e["done2"], 1)):
        ripple(d, CX, SY0 + 372, (lt - dn_) / 0.7)
    pop = 1 + 0.12 * max(math.sin(math.pi * cl((lt - e["done"]) / 0.35)), math.sin(math.pi * cl((lt - e["done2"]) / 0.35)))
    tx(d, CX, SY0 + 372, nm if nm else " ", bt(int(62 * pop), 800), TXT, "mm")
    ys = rows(d, SY0 + 440, [("Name", "" if editing else nm, "chev"), ("Controls & Gestures", "", "chev")], hi=0, pul=0.5 + 0.5 * math.sin(lt * 7))
    if editing:
        f = rb(40, 600); xr = SX1 - 80; wv = tw(nm, f)
        tx(d, xr, ys[0], nm, f, BLUE, "rm")
        if int(lt * 3) % 2 == 0: d.rectangle(box(xr + 4, ys[0] - 26, xr + 9, ys[0] + 26), fill=BLUE)
    tx(d, SX0 + 60, SY0 + 690, "The new name follows you to every device.", rb(30, 500), SUB, "lm")
    for tap in (e["tap"], e["tap2"]):
        a = cl((lt - tap + 0.35) / 0.2) * (1 - cl((lt - tap - 0.25) / 0.2)); q = eio((lt - tap + 0.35) / 0.35)
        finger(d, mix(SX1 - 120, SX1 - 250, q), mix(ys[0] + 150, ys[0] + 6, q), press=1.0 if lt > tap else 0.0, alpha=a)
        ripple(d, SX1 - 250, ys[0], (lt - tap) / 0.5)

def demo_calls(sl, d, lt, M, D):
    e = T("calls", M, D)
    muted = lt >= e["p1"]; ended = lt >= e["p3"]
    # call card on the left, a big stem on the right
    cx0, cx1 = SX0 + 40, SX0 + 520; cy0, cy1 = SY0 + 60, SY1 - 60
    col = lerp((28, 32, 42), RED, eio((lt - e["p3"]) / 0.3) * 0.85)
    rr(d, cx0, cy0, cx1, cy1, 40, fill=col); mx = (cx0 + cx1) / 2
    tx(d, mx, cy0 + 70, "Call ended" if ended else "On a call", rb(40, 700), WHITE, "mm")
    sec = 134 + int(min(lt, e["p3"])); tx(d, mx, cy0 + 130, f"{sec // 60:02d}:{sec % 60:02d}", rb(34, 500), (190, 196, 210), "mm")
    circ(d, mx, cy0 + 300, 104, fill=(58, 64, 80)); circ(d, mx, cy0 + 272, 36, fill=(150, 158, 178))
    d.pieslice(box(mx - 68, cy0 + 312, mx + 68, cy0 + 440), 180, 360, fill=(150, 158, 178))
    # mic badge
    by = cy1 - 110; bq = back((lt - e["p1"]) / 0.3) if muted else 0
    circ(d, mx, by, 58, fill=lerp((70, 76, 94), WHITE, cl(bq)))
    mc = lerp(WHITE, RED, cl(bq))
    rr(d, mx - 13, by - 32, mx + 13, by + 8, 13, fill=mc); d.arc(box(mx - 24, by - 16, mx + 24, by + 24), 0, 180, fill=mc, width=P(6))
    d.line(box(mx, by + 24, mx, by + 36), fill=mc, width=P(6))
    if muted: d.line([(P(mx - 34), P(by - 34)), (P(mx - 34 + 68 * cl(bq)), P(by - 34 + 68 * cl(bq)))], fill=RED, width=P(8))
    if muted and not ended: tx(d, mx, by - 88, "Muted", rb(34, 700), LIME, "mm")
    # stem
    bx = SX0 + 700; pr = max([cl(1 - abs(lt - p - 0.06) / 0.1) for p in (e["p1"], e["p2"], e["p3"])])
    px, py = earbud(d, bx, SY0 + 190, 1.25, flip=1, pressed=pr)
    for p in (e["p1"], e["p2"], e["p3"]): ripple(d, px, py, (lt - p) / 0.45)
    a = cl((lt - e["p1"] + 0.5) / 0.25); wob = 26 * (1 - pr)
    finger(d, px + 70 + wob, py + 6, press=pr, alpha=a)
    lab = "1 press" if e["p1"] <= lt < e["p2"] else ("2 presses" if lt >= e["p2"] else "")
    if lab: rr(d, bx - 110, SY1 - 130, bx + 110, SY1 - 60, 35, fill=INK); tx(d, bx, SY1 - 96, lab, rb(34, 700), LIME, "mm")
    def scr2(o):
        nav(o, "End Call", "Back")
        tk = eio((lt - e["tap"]) / 0.25)
        ys = rows(o, SY0 + 130, [("Press Once", tk, "tick"), ("Press Twice", 1 - tk, "tick")], hi=0, pul=0.5 + 0.5 * math.sin(lt * 7), rh=124)
        tx(o, SX0 + 60, SY0 + 430, "Mute & Unmute switches to the other press", rb(31, 500), SUB, "lm")
        tx(o, SX0 + 60, SY0 + 474, "by itself.", rb(31, 500), SUB, "lm")
        earbud(o, CX - 60, SY0 + 560, 0.42, flip=1); tx(o, CX + 10, SY0 + 610, "press = hang up", rb(38, 700), TXT, "lm")
        q = eio((lt - e["tap"] + 0.45) / 0.4); a2 = cl((lt - e["tap"] + 0.45) / 0.2)
        finger(o, mix(SX1 - 80, SX1 - 240, q), mix(ys[0] + 190, ys[0] + 8, q), press=1.0 if lt > e["tap"] else 0, alpha=a2)
        ripple(o, SX1 - 240, ys[0], (lt - e["tap"]) / 0.5)
    xfade(sl, scr2, eio((lt - e["sw"]) / 0.3))

def demo_swipe(sl, d, lt, M, D):
    e = T("swipe", M, D)
    u = eio((lt - e["up"]) / (e["dn"] - e["up"] - 0.15)); v = eio((lt - e["dn"]) / (e["end"] - e["dn"] - 0.1))
    lvl = 0.3 + 0.55 * u - 0.5 * v
    bx = SX0 + 300; px, py = earbud(d, bx, SY0 + 170, 1.5, flip=1, pressed=0.5 if e["up"] < lt < e["end"] else 0)
    top, bot = SY0 + 250, SY0 + 520; fy = mix(bot, top, u) if lt < e["dn"] else mix(top, bot, v)
    a = cl((lt - e["up"] + 0.35) / 0.2)
    for k in range(1, 5):
        dy = k * 20 * (1 if lt < e["dn"] else -1) * (math.sin(math.pi * (u if lt < e["dn"] else v)))
        circ(d, bx + 56, fy + dy, 36 - k * 5, fill=PINK + (int(50 * a / k),))
    finger(d, bx + 56, fy, press=1.0, alpha=a)
    ax, ay = bx - 150, (top + bot) / 2; sg_ = -1 if lt < e["dn"] else 1
    d.polygon([(P(ax - 34), P(ay - sg_ * 26)), (P(ax + 34), P(ay - sg_ * 26)), (P(ax), P(ay + sg_ * 34))], fill=lerp(SCR, SUB, a))
    # volume column
    vx0, vx1, vy0, vy1 = SX1 - 290, SX1 - 150, SY0 + 90, SY1 - 150
    rr(d, vx0, vy0, vx1, vy1, 50, fill=(214, 218, 228))
    hh = (vy1 - vy0) * cl(lvl); d.rounded_rectangle(box(vx0, vy1 - hh, vx1, vy1), P(50), fill=INK)
    for i in range(3):
        if lvl > 0.2 + i * 0.25: d.arc(box((vx0 + vx1) / 2 - 16 - i * 14, vy1 - 88 - i * 14, (vx0 + vx1) / 2 + 16 + i * 14, vy1 - 24 + i * 14), 225, 315, fill=LIME, width=P(7))
    tx(d, (vx0 + vx1) / 2, vy1 + 56, f"{int(lvl * 100)}%", bt(52, 800), TXT, "mm")
    def scr2(o):
        nav(o, "AirPods", "Accessibility")
        rows(o, SY0 + 130, [("Volume Swipe", 1.0, "toggle")], rh=124)
        tx(o, SX0 + 60, SY0 + 320, "SWIPE LENGTH", rb(28, 700), SUB, "lm")
        sel = eio((lt - e["tap"]) / 0.3); y0 = SY0 + 360
        rr(o, SX0 + 30, y0, SX1 - 30, y0 + 250, 28, fill=ROW)
        for i, ln in enumerate((70, 130, 200)):
            cx = SX0 + 170 + i * 270; on = (1 - sel) if i == 0 else (sel if i == 1 else 0)
            rr(o, cx - 110, y0 + 24, cx + 110, y0 + 226, 24, fill=lerp(ROW, LIME, 0.75 * on), outline=lerp(SEP, INK, on), width=4)
            rr(o, cx - 12, y0 + 125 - ln / 2, cx + 12, y0 + 125 + ln / 2, 12, fill=INK)
            o.polygon([(P(cx - 24), P(y0 + 125 - ln / 2 + 6)), (P(cx + 24), P(y0 + 125 - ln / 2 + 6)), (P(cx), P(y0 + 125 - ln / 2 - 26))], fill=INK)
        cx = SX0 + 170 + 270; q = eio((lt - e["tap"] + 0.5) / 0.4)
        finger(o, mix(cx + 200, cx + 40, q), mix(y0 + 420, y0 + 170, q), press=1.0 if lt > e["tap"] else 0, alpha=cl((lt - e["tap"] + 0.5) / 0.2))
        ripple(o, cx, y0 + 125, (lt - e["tap"]) / 0.5)
    xfade(sl, scr2, eio((lt - e["sw"]) / 0.3))

def demo_left(sl, d, lt, M, D):
    e = T("left", M, D)
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=MAP)
    for (x0, y0, x1, y1) in ((SX0, SY0 + 250, SX1, SY0 + 250), (SX0 + 300, SY0, SX0 + 300, SY1), (SX0, SY0 + 560, SX1, SY0 + 470), (SX0 + 640, SY0 + 250, SX0 + 700, SY1)):
        d.line(box(x0, y0, x1, y1), fill=ROAD, width=P(46))
    for (x0, y0, x1, y1) in ((SX0 + 30, SY0 + 30, SX0 + 250, SY0 + 200), (SX0 + 350, SY0 + 300, SX0 + 600, SY0 + 440), (SX0 + 740, SY0 + 300, SX1 - 30, SY0 + 430), (SX0 + 30, SY0 + 610, SX0 + 250, SY1 - 30)):
        rr(d, x0, y0, x1, y1, 18, fill=(208, 222, 206))
    # the buds stay at the cafe
    px, py = SX0 + 300, SY0 + 250
    circ(d, px, py - 76, 60, fill=INK); d.polygon([(P(px - 34), P(py - 34)), (P(px + 34), P(py - 34)), (P(px), P(py + 4))], fill=INK)
    earbud(d, px, py - 96, 0.2, flip=1)
    w_ = eio((lt - e["walk"]) / max(0.6, e["sw"] - e["walk"]))
    ux, uy = mix(px + 30, SX1 - 120, w_), mix(py, py, w_)
    d.line(box(px + 30, py, ux, uy), fill=BLUE + (120,), width=P(8))
    circ(d, ux, uy, 34 + 6 * math.sin(lt * 6), fill=BLUE + (70,)); circ(d, ux, uy, 22, fill=BLUE, outline=WHITE, width=5)
    al = back((lt - e["alert"]) / 0.35)
    if al > 0:
        y = SY0 + 400 + (1 - min(1, al)) * 60
        rr(d, SX0 + 60, y, SX1 - 60, y + 190, 36, fill=INK + (int(245 * cl(al)),))
        circ(d, SX0 + 140, y + 95, 44, fill=LIME); tx(d, SX0 + 140, y + 93, "!", bt(60, 900), INK, "mm")
        tx(d, SX0 + 210, y + 62, "Gym Buds left behind", rb(42, 700), WHITE, "lm")
        tx(d, SX0 + 210, y + 122, "Last seen near the cafe", rb(34, 500), (190, 196, 210), "lm")
        ripple(d, ux, uy, (lt - e["alert"]) / 0.6, PINK)
    def scr2(o):
        nav(o, "Gym Buds", "Devices")
        on = eio((lt - e["tap"]) / 0.3)
        ys = rows(o, SY0 + 130, [("Play Sound", "", "chev"), ("Find", "", "chev")], rh=124)
        y0 = SY0 + 430; rr(o, SX0 + 30, y0, SX1 - 30, y0 + 124, 28, fill=ROW)
        tx(o, SX0 + 70, y0 + 62, "Notify When Left Behind", rb(40, 600), TXT, "lm"); toggle(o, SX1 - 176, y0 + 34, on)
        tx(o, SX0 + 60, y0 + 172, "Needs Find My Network turned on first.", rb(31, 500), SUB, "lm")
        q = eio((lt - e["tap"] + 0.5) / 0.4)
        finger(o, mix(SX1 - 60, SX1 - 128, q), mix(y0 + 300, y0 + 66, q), press=1.0 if lt > e["tap"] else 0, alpha=cl((lt - e["tap"] + 0.5) / 0.2))
        ripple(o, SX1 - 128, y0 + 62, (lt - e["tap"]) / 0.5, GREEN)
    xfade(sl, scr2, eio((lt - e["sw"]) / 0.3))

def ecg(d, x0, x1, y, amp, ph, col, width=7, n=90):
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; u = ((i / n) * 3 + ph) % 1.0
        v = 0
        if 0.40 < u < 0.46: v = -0.25 * math.sin((u - 0.40) / 0.06 * math.pi)
        elif 0.46 <= u < 0.50: v = (u - 0.46) / 0.04
        elif 0.50 <= u < 0.56: v = 1 - (u - 0.50) / 0.06 * 1.45
        elif 0.56 <= u < 0.60: v = -0.45 + (u - 0.56) / 0.04 * 0.45
        elif 0.70 < u < 0.82: v = 0.2 * math.sin((u - 0.70) / 0.12 * math.pi)
        pts.append((P(x), P(y - v * amp)))
    d.line(pts, fill=col, width=P(width), joint="curve")
def demo_heart(sl, d, lt, M, D):
    e = T("heart", M, D)
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=(18, 20, 26))
    beat = max(0, math.sin(lt * 2 * math.pi * 1.9)) ** 6
    px, py = earbud(d, SX0 + 250, SY0 + 220, 1.3, flip=1, glow=beat)
    heart(d, SX0 + 620, SY0 + 300, 120 * (1 + 0.12 * beat), PINK)
    tx(d, SX0 + 620, SY0 + 510, "AirPods Pro 3 only", rb(36, 700), LIME, "mm")
    ecg(d, SX0 + 40, SX1 - 40, SY1 - 110, 70, lt * 0.9, LIME)
    def scr2(o):
        o.rectangle(box(SX0, SY0, SX1, SY1), fill=(18, 20, 26))
        run = cl((lt - e["run"]) / 0.3)
        tx(o, SX0 + 50, SY0 + 62, "Workout", bt(48, 800), WHITE, "lm")
        if run <= 0:
            rr(o, SX0 + 40, SY0 + 130, SX1 - 40, SY0 + 400, 36, fill=(40, 44, 56))
            tx(o, SX0 + 90, SY0 + 220, "Outdoor Run", rb(52, 700), WHITE, "lm"); tx(o, SX0 + 90, SY0 + 290, "Open goal", rb(36, 500), (170, 176, 190), "lm")
            circ(o, SX1 - 150, SY0 + 265, 70, fill=LIME)
            o.polygon([(P(SX1 - 172), P(SY0 + 228)), (P(SX1 - 172), P(SY0 + 302)), (P(SX1 - 112), P(SY0 + 265))], fill=INK)
            rr(o, SX0 + 40, SY0 + 430, SX1 - 40, SY0 + 700, 36, fill=(32, 36, 46))
            tx(o, SX0 + 90, SY0 + 520, "Indoor Cycle", rb(52, 700), (150, 156, 172), "lm"); circ(o, SX1 - 150, SY0 + 565, 70, fill=(60, 66, 80))
            q = eio((lt - e["tap"] + 0.5) / 0.4)
            finger(o, mix(SX1 - 60, SX1 - 150, q), mix(SY0 + 520, SY0 + 272, q), press=1.0 if lt > e["tap"] else 0, alpha=cl((lt - e["tap"] + 0.5) / 0.2))
            ripple(o, SX1 - 150, SY0 + 265, (lt - e["tap"]) / 0.4)
        else:
            rt = lt - e["run"]; bpm = int(92 + 54 * ease(rt / 2.6) + 2 * math.sin(lt * 3))
            b2 = max(0, math.sin(rt * 2 * math.pi * (1.6 + 0.8 * ease(rt / 2.6)))) ** 6
            tx(o, SX0 + 50, SY0 + 150, "Outdoor Run", rb(40, 600), LIME, "lm")
            tx(o, SX0 + 50, SY0 + 250, f"00:{int(rt):02d}.{int(rt * 100) % 100:02d}", bt(92, 800), WHITE, "lm")
            heart(o, SX0 + 110, SY0 + 430, 54 * (1 + 0.2 * b2), PINK)
            tx(o, SX0 + 200, SY0 + 430, str(bpm), bt(150, 900), WHITE, "lm")
            tx(o, SX0 + 200 + tw(str(bpm), bt(150, 900)) + 20, SY0 + 462, "BPM", rb(44, 700), PINK, "lm")
            earbud(o, SX1 - 130, SY0 + 150, 0.4, flip=1, glow=b2)
            ecg(o, SX0 + 40, SX1 - 40, SY1 - 110, 80, rt * 1.3, PINK)
            ripple(o, SX0 + 110, SY0 + 430, rt / 0.6, PINK)
    xfade(sl, scr2, eio((lt - e["sw"]) / 0.3))

DEMOS = dict(rename=demo_rename, calls=demo_calls, swipe=demo_swipe, left=demo_left, heart=demo_heart)

# ---------- sound ----------
SFX = []
for sg in SEGS:
    if sg["kind"] != "item": SFX.append((sg["t0"] + 0.02, "whoosh")); continue
    k = sg["it"]["kind"]; T0 = sg["t0"]; e = T(k, sg["marks"], sg["d"])
    if sg["it"]["n"] != 5: SFX.append((T0 + 0.02, "whoosh"))
    if k == "rename":
        for a_, b_, c_ in ((e["tap"], e["ty"], e["done"]), (e["tap2"], e["ty2"], e["done2"])):
            SFX.append((T0 + a_, "pop"))
            for i in range(8): SFX.append((T0 + b_ + i * (c_ - b_ - 0.15) / 8, "key"))
            SFX.append((T0 + c_, "ding"))
    if k == "calls": SFX += [(T0 + e["p1"], "thock"), (T0 + e["p2"], "thock"), (T0 + e["p3"], "thock"), (T0 + e["p3"] + 0.12, "down"), (T0 + e["sw"], "slide"), (T0 + e["tap"], "pop")]
    if k == "swipe": SFX += [(T0 + e["up"], "rise"), (T0 + e["dn"], "fall"), (T0 + e["sw"], "slide"), (T0 + e["tap"], "pop")]
    if k == "left": SFX += [(T0 + e["alert"], "ding"), (T0 + e["alert"] + 0.16, "ding"), (T0 + e["sw"], "slide"), (T0 + e["tap"], "pop")]
    if k == "heart":
        SFX += [(T0 + e["sw"], "slide"), (T0 + e["tap"], "pop")]
        tb = T0 + e["run"]
        while tb < T0 + sg["d"] - 0.3: SFX += [(tb, "lub"), (tb + 0.14, "dub")]; tb += 0.5
def synth(kind):
    rng = np.random.default_rng(sum(map(ord, kind)))
    if kind in ("key", "thock"):
        n = int(0.07 * SR); x = np.arange(n) / SR
        return (rng.normal(0, 1, n) * np.exp(-x * 190) * 0.5 + np.sin(2 * np.pi * (180 if kind == "thock" else 300) * x) * np.exp(-x * 60) * (1.0 if kind == "thock" else 0.45)) * 0.30
    if kind in ("lub", "dub"):
        n = int(0.12 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * (62 if kind == "lub" else 80) * x) * np.exp(-x * 34) * (0.5 if kind == "lub" else 0.36)
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 560 + 520 * np.exp(-x * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.5 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1174.7 * x) + 0.5 * np.sin(2 * np.pi * 1760 * x)) * np.exp(-x * 9) * 0.15
    if kind in ("rise", "fall", "down"):
        n = int((0.3 if kind == "down" else 0.55) * SR); x = np.arange(n) / SR; u = x / x[-1]
        f = 330 + 440 * u if kind == "rise" else (770 - 440 * u if kind == "fall" else 520 - 300 * u)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.2 * 0.16
    n = int((0.3 if kind == "slide" else 0.36) * SR); x = np.arange(n) / SR; en = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.6
    nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(30) / 30, mode="same")
    return nz * en * 1.0
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
BPM = 112; beat = 60 / BPM; mus = np.zeros(N + SR)
def add(buf, tm, a):
    i0 = int(tm * SR)
    if i0 < N: buf[i0:i0 + len(a)] += a[:max(0, len(buf) - i0)]
xk = np.arange(int(0.2 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(46 + 80 * np.exp(-xk * 36)) / SR) * np.exp(-xk * 16)
xc = np.arange(int(0.09 * SR)) / SR; clap = np.random.default_rng(5).normal(0, 1, len(xc)) * np.exp(-xc * 60); clap = clap - np.convolve(clap, np.ones(8) / 8, mode="same")
ROOTS = [55.0, 43.65, 65.41, 49.0]; CH = [[220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23], [196.0, 261.63, 329.63, 392.0], [196.0, 246.94, 293.66, 392.0]]
xb = np.arange(int(beat * 1.9 * SR)) / SR; xp = np.arange(int(0.22 * SR)) / SR
for i in range(int(TOT / beat) + 1):
    tm = i * beat; bar = (i // 4) % 4
    if i % 2 == 0: add(mus, tm, kick * 0.5)
    else: add(mus, tm, clap * 0.10)
    if i % 2 == 0:
        f0 = ROOTS[bar]; add(mus, tm, (np.sin(2 * np.pi * f0 * xb) + 0.4 * np.sin(2 * np.pi * f0 * 2 * xb)) * np.minimum(1, xb / 0.02) * np.exp(-xb * 2.2) * 0.30)
    for j in range(2):
        fp = CH[bar][(i * 2 + j) % 4] * (2 if (i * 2 + j) % 8 == 7 else 1)
        tri = np.sin(2 * np.pi * fp * xp) + 0.2 * np.sin(2 * np.pi * fp * 2 * xp) + 0.1 * np.sin(2 * np.pi * fp * 3 * xp)
        add(mus, tm + j * beat / 2, tri * np.exp(-xp * 18) * (0.085 if j == 0 else 0.06))
mus = mus[:N]
env = np.maximum(0, np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)))
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.5 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max()
MUSG = 0.34
mx = vn * 1.0 + mus * env * duck * MUSG + fx * 0.30
mx = np.tanh(mx * 2.2); mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
def _db(x): return round(20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2))))), 1)
print("rms dB  voice", _db(np.tanh(vn[np.abs(vn) > 0.02] * 2.2)), " music", _db(np.tanh(mus * env * duck * MUSG * 2.2)), " mix", _db(mx), " peak", round(float(np.abs(mx).max()), 2))

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)), NIGHT); _bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(COAL, NIGHT, (y / P(H)) ** 0.8))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(4):
        ph = (t * 0.09 + k / 4) % 1; circ(d, 900 + 30 * math.sin(t * .3), 1500, 200 + 1300 * ph, outline=LIME + (int(34 * (1 - ph)),), width=5)
    ecg(d, -40, W + 40, 1640, 110, t * 0.35, PINK + (70,), width=6, n=120)
    ecg(d, -40, W + 40, 520, 60, -t * 0.22 + 0.4, WHITE + (22,), width=4, n=120)
    im.alpha_composite(lay); return im

def captions(d, caps, lt, y=1436):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = bt(74, 800); s = chunk; wv = tw(s, f)
            while wv > 800: f = bt(int(f.size / S) - 4, 800); wv = tw(s, f)
            x0 = (W - 130 - wv) / 2 + 30; x0 = max(60, min(x0, 950 - wv - 34)); yy = y + (1 - ease(p)) * 18
            rr(d, x0 - 34, yy - 62, x0 + wv + 34, yy + 62, 30, fill=INK + (240,), outline=LIME + (255,), width=4)
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0); cur = min(n - 1, int(prog * n))
            for i, w in enumerate(words):
                col = LIME if i == cur else (WHITE if i < cur else (150, 156, 170))
                tx(d, x, yy - 2, w, f, col, "lm")
                if i == cur:
                    ww = tw(w, f)
                    for b in range(3):
                        hb = 8 + 12 * abs(math.sin(lt * 14 + b * 1.3)); rr(d, x + ww / 2 - 16 + b * 12, yy - 76 - hb, x + ww / 2 - 9 + b * 12, yy - 76, 3, fill=PINK)
                x += tw(w + " ", f)
            return

def header(d, it, lt, first):
    tx(d, 60, 112, "5 AIRPODS PRO 3 TIPS", rb(32, 800), WHITE + (215,), "lm")
    for i in range(5):               # progress: five little stems
        x = 640 + i * 60; on = (5 - i) >= it["n"]; cur = (5 - i) == it["n"]
        rr(d, x, 92, x + 22, 132 + (8 * math.sin(lt * 6) if cur else 0), 11, fill=LIME if on else WHITE + (60,))
    q0 = 1.0 if first else back(lt / 0.32)
    # number inside a charging-case tile
    rr(d, 60, 190 + (1 - min(1, q0)) * 40, 250, 420 + (1 - min(1, q0)) * 40, 56, fill=BUD)
    d.line(box(60, 262, 250, 262), fill=BUD2, width=P(4))
    circ(d, 155, 236, 9, fill=lerp(BUD2, GREEN, 0.5 + 0.5 * math.sin(lt * 5)))
    tx(d, 155, 344, str(it["n"]), bt(150, 900), INK, "mm")
    for i, line in enumerate(it["title"]):
        q = 1.0 if first else ease((lt - 0.06 - i * 0.08) / 0.3); ft = bt(84, 900)
        while tw(line, ft) > 950 - 285: ft = bt(int(ft.size / S) - 3, 900)
        tx(d, 285 + (1 - q) * 70, 256 + i * 100, line, ft, (LIME if i == 1 else WHITE) + (int(255 * q),), "lm")
    fs = 30; padc = 36; f = rb(fs, 700); x = 60; y = 478; n = len(it["path"])
    for i, ch in enumerate(it["path"]):
        q = 1.0 if first and i < 2 else back((lt - 0.4 - i * 0.14) / 0.25)
        wv = tw(ch, f) + padc
        if x + wv > 950: x = 60; y += 64
        if q > 0:
            last = i == n - 1
            rr(d, x, y - 27 * min(1, q), x + wv, y + 27 * min(1, q), 27, fill=LIME if last else WHITE + (40,))
            if q > 0.6: tx(d, x + padc / 2, y - 1, ch, f, INK if last else WHITE, "lm")
            if not last and q > 0.6: tx(d, x + wv + 8, y - 3, "›", rb(36, 800), WHITE + (170,), "lm")
        x += wv + 34

def frame(t):
    sg = next(s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"] + 1e-6) if t < TOT else SEGS[-1]
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; first = it["n"] == 5; header(d, it, lt, first)
        sl = Image.new("RGB", im.size, SCR); sd = ImageDraw.Draw(sl, "RGBA")
        DEMOS[it["kind"]](sl, sd, lt, sg["marks"], D)
        sl = sl.convert("RGBA"); sl.putalpha(MASK)
        sc = 1.0 if first else 0.85 + 0.15 * back(lt / 0.34)
        if sc != 1.0:
            bx = box(SX0, SY0, SX1, SY1); cr = sl.crop(bx); nw, nh = int(cr.width * sc), int(cr.height * sc)
            cr = cr.resize((nw, nh), Image.BILINEAR); cr.putalpha(cr.getchannel("A").point(lambda v: int(v * cl(lt / 0.15))))
            L.alpha_composite(cr, (bx[0] + (bx[2] - bx[0] - nw) // 2, bx[1] + (bx[3] - bx[1] - nh) // 2))
        else:
            rr(d, SX0 - 4, SY0 - 4, SX1 + 4, SY1 + 4, 48, outline=LIME + (150,), width=4)
            L.alpha_composite(sl)
        d = ImageDraw.Draw(L)
        if not first and lt < 0.5:
            q = lt / 0.5; rr(d, SX0 - 40 * q, SY0 - 40 * q, SX1 + 40 * q, SY1 + 40 * q, 48 + 30 * q, outline=LIME + (int(255 * (1 - q)),), width=8)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1528, "Illustration, not a real screen", rb(24, 500), WHITE + (120,), "lm")
    else:
        tx(d, 60, 112, "5 AIRPODS PRO 3 TIPS", rb(32, 800), WHITE + (215,), "lm")
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 60 + (1 - q) * -90, 300 + i * 150, line, bt(138, 900), (LIME if i == 2 else WHITE) + (int(255 * q),), "lm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 60, 720, 60 + 600, 720 + 112 * min(1, q), 56, fill=PINK)
            if q > 0.6: tx(d, 60 + 44, 774, "COMMENT BELOW", bt(60, 900), WHITE, "lm")
        for i in range(5):
            q = back((lt - 0.7 - i * 0.07) / 0.3)
            if q > 0:
                x = 60 + i * 150; rr(d, x, 900, x + 128, 900 + 150 * min(1, q), 40, fill=BUD)
                if q > 0.6: tx(d, x + 64, 986, str(5 - i), bt(84, 900), INK, "mm"); circ(d, x + 64, 924, 6, fill=GREEN)
        q = ease((lt - 0.35) / 0.3)
        if q > 0:
            rr(d, 60, 1130, 950, 1360, 40, fill=WHITE + (int(255 * q),), outline=LIME + (int(255 * q),), width=6)
            tx(d, 100, 1196, "Full guide:", rb(46, 800), SUB + (int(255 * q),), "lm")
            f = rb(44, 800)
            while tw(URL, f) > 800: f = rb(int(f.size / S) - 1, 800)
            tx(d, 100, 1284, URL, f, INK + (int(255 * q),), "lm")
        captions(d, sg["caps"], lt, 1460)
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    if arg == "thumb":                 # PIL fallback thumbnail, 1280x720 (only used when Canva is not available)
        S_ = 1; im = Image.new("RGB", (1280, 720), NIGHT); d = ImageDraw.Draw(im, "RGBA")
        f = lambda sz, wg=900: _var(BIT, sz / S, wg)
        for y in range(720): d.line([(0, y), (1280, y)], fill=lerp(COAL, NIGHT, y / 720))
        pts = []
        for i in range(201):
            u = (i / 200 * 2.4 + 0.1) % 1.0; v = 0
            if 0.46 <= u < 0.50: v = (u - 0.46) / 0.04
            elif 0.50 <= u < 0.56: v = 1 - (u - 0.50) / 0.06 * 1.45
            elif 0.56 <= u < 0.60: v = -0.45 + (u - 0.56) / 0.04 * 0.45
            pts.append((i * 6.4, 560 - v * 120))
        d.line(pts, fill=PINK, width=9, joint="curve")
        d.text((60, 190), "5", font=f(380), fill=LIME, anchor="lm")
        d.text((300, 120), "AIRPODS", font=f(112), fill=WHITE, anchor="lm"); d.text((300, 240), "PRO 3 TIPS", font=f(96), fill=WHITE, anchor="lm")
        d.rounded_rectangle((60, 380, 760, 470), 45, fill=LIME); d.text((96, 424), "No. 1 reads your heart rate", font=_var(ROB, 46 / S, 800), fill=INK, anchor="lm")
        cx, cy = 1120, 210
        d.rounded_rectangle((cx - 34, cy, cx + 34, cy + 330), 34, fill=BUD); d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=BUD)
        d.ellipse((cx - 170, cy - 60, cx - 70, cy + 60), fill=(206, 210, 222)); d.ellipse((cx - 110, cy - 100, cx + 90, cy + 90), fill=BUD)
        im.save("thumb_pil.jpg", quality=92); print("thumb", O + "/thumb_pil.jpg"); sys.exit()
    nf = int(TOT * FPS)
    if arg == "part":
        part = int(sys.argv[2]); half = nf // 2; rng_ = range(0, half) if part == 0 else range(half, nf)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait(); sys.exit()
    procs = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "part", str(k)]) for k in range(2)]
    for p in procs: p.wait()
    open("list.txt", "w").write("file 'p0.mp4'\nfile 'p1.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
    print("done", O + "/out.mp4")
