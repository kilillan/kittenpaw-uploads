import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech remake: 5 iPhone keyboard tricks. Poster look: electric blue field, butter yellow numerals, Anton headlines,
# DM Sans UI. The keyboard fills the frame as a close-up "stage" so each trick is acted out large, with spoken-word
# captions, a finger marker, key clicks and a light drum loop. Layout keeps clear of the Shorts overlays.
B = "/home/claude/tts"; O = f"{B}/top5_keyboard_v2"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5                                   # supersample, frames are drawn at 1.5x and scaled down
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
ANT = f"{GF}/anton/Anton-Regular.ttf"; DMS = f"{GF}/dmsans/DMSans[opsz,wght].ttf"
_fc = {}
def an(sz):
    k = ("a", sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(ANT, int(sz * S))
    return _fc[k]
def dm(sz, wg=700):
    k = ("d", sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(DMS, int(sz * S))
        try:
            ax = f.get_variation_axes(); vals = []
            for a in ax:
                nm = str(a.get("name", b"")).lower()
                vals.append(wg if "weight" in nm or "wght" in nm else min(max(14, a["minimum"]), a["maximum"]))
            f.set_variation_by_axes(vals)
        except Exception: pass
        _fc[k] = f
    return _fc[k]
BLUE = (27, 53, 245); BLUE2 = (18, 36, 190); YEL = (255, 226, 74); WHITE = (255, 255, 255); INK = (11, 16, 48)
CORAL = (255, 98, 88); PAPER = (244, 246, 251); KBD = (206, 211, 224); KEYD = (170, 177, 196); GREEN = (48, 200, 110)
GREY = (120, 128, 150); SEP = (224, 228, 238)

# ---------- script ----------
# each item: sentences = [(tts text, [caption chunks])], demo kind, path chips
ITEMS = [
 dict(n=1, title=["KEYS THAT", "TAP BACK"], kind="haptic", path=["Settings", "Sounds & Haptics", "Keyboard Feedback", "Haptic"],
      sents=[("One. Make every key tap back.", ["One.", "Make every key", "tap back."]),
             ("Settings, Sounds and Haptics, Keyboard Feedback, then switch on Haptic.", ["Settings,", "Sounds & Haptics,", "Keyboard Feedback,", "switch on Haptic."])]),
 dict(n=2, title=["ONE-HANDED", "KEYBOARD"], kind="onehand", path=["Hold the emoji key", "Pick a side"],
      sents=[("Two. Typing with one hand?", ["Two.", "Typing with", "one hand?"]),
             ("Hold the emoji key, pick a side, and the keys slide over to your thumb.", ["Hold the emoji key,", "pick a side,", "and the keys slide", "to your thumb."])]),
 dict(n=3, title=["THREE-FINGER", "UNDO"], kind="undo", path=["Swipe left with 3 fingers"],
      sents=[("Three. Typed something you regret?", ["Three.", "Typed something", "you regret?"]),
             ("Swipe left with three fingers and it's gone. Swipe right brings it back.", ["Swipe left with", "three fingers", "and it's gone.", "Swipe right", "brings it back."])]),
 dict(n=4, title=["TYPE 3 LETTERS,", "GET A SENTENCE"], kind="textrep", path=["Settings", "General", "Keyboard", "Text Replacement"],
      sents=[("Four. Settings, General, Keyboard, Text Replacement.", ["Four.", "Settings, General,", "Keyboard,", "Text Replacement."]),
             ("Add a shortcut, and three letters type the whole phrase.", ["Add a shortcut,", "and three letters", "type the whole phrase."])]),
 dict(n=5, title=["SPACE BAR", "TRACKPAD"], kind="trackpad", path=["Hold the space bar", "Slide"],
      sents=[("Five, and it's the best one.", ["Five,", "the best one."]),
             ("Hold the space bar until the keys go blank, then slide. The cursor follows your finger.", ["Hold the space bar", "until the keys", "go blank,", "then slide.", "The cursor follows", "your finger."])]),
]
HOOK = [("Five iPhone keyboard tricks you're probably not using.", ["5 iPhone", "keyboard tricks", "you're probably", "not using."])]
OUTRO = [("Which one did you not know? Tell me in the comments.", ["Which one did", "you not know?", "Tell me in", "the comments."])]
URL = "kittenpawtutorials.com/en/iphone-keyboard-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="am_michael", speed=1.24, lang="en-us"); return trim(a.astype(np.float32))
def build(sents, lead, gap, tail):
    """Return audio and caption timings [(start, end, chunk, [word spans])] relative to segment start."""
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
    a, caps, marks, d = build(it["sents"], 0.2, 0.12, 0.75 if it["n"] < 5 else 1.0)
    SEGS.append(dict(kind="item", it=it, a=a, caps=caps, marks=marks, d=d))
a, caps, marks, d = build(OUTRO, 0.2, 0.1, 2.3); SEGS.append(dict(kind="outro", a=a, caps=caps, marks=marks, d=d))
t = 0
for sg in SEGS: sg["t0"] = t; t += sg["d"]
TOT = t; voice = np.concatenate([sg["a"] for sg in SEGS]); N = len(voice); tt = np.arange(N) / SR
print("duration", round(TOT, 2))

# sound effects are scheduled by the demos through this list: (time, kind)
SFX = []
def clickat(tm, kind="key"): SFX.append((tm, kind))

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

# ---------- keyboard ----------
ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
def keymap(x0, y0, w, h, shift=0.0):
    """Key rectangles for a keyboard panel. shift 0..1 squeezes the keys to the right (one-handed layout)."""
    pad = 12; gap = 9; kx0 = x0 + pad + shift * 150; kw_all = x0 + w - pad - kx0
    rh = (h - pad * 2 - gap * 3) / 4; kw = (kw_all - gap * 9) / 10; km = {}
    for r, row in enumerate(ROWS):
        ind = (10 - len(row)) * (kw + gap) / 2
        for c, ch in enumerate(row):
            x = kx0 + ind + c * (kw + gap); y = y0 + pad + r * (rh + gap); km[ch] = (x, y, x + kw, y + rh)
    y = y0 + pad + 3 * (rh + gap); bw = kw_all - gap * 3
    xs = [kx0, kx0 + bw * .14 + gap, kx0 + bw * .28 + gap * 2, kx0 + bw * .78 + gap * 3]; ws = [bw * .14, bw * .14, bw * .50, bw * .22]
    for nm, x, ww in zip(["123", "emoji", "space", "return"], xs, ws): km[nm] = (x, y, x + ww, y + rh)
    km["_shift"] = (kx0, y0 + pad + 2 * (rh + gap), kx0 + kw * 1.3, y0 + pad + 3 * rh + 2 * gap)
    km["_del"] = (x0 + w - pad - kw * 1.3, y0 + pad + 2 * (rh + gap), x0 + w - pad, y0 + pad + 3 * rh + 2 * gap)
    return km
def keyboard(d, x0, y0, w, h, shift=0.0, blank=0.0, press=None, hold=None):
    press = press or {}; km = keymap(x0, y0, w, h, shift)
    d.rectangle(box(x0, y0, x0 + w, y0 + h), fill=lerp(KBD, (190, 196, 212), blank))
    for nm, (a, b, c, e) in km.items():
        if nm.startswith("_"): continue
        special = nm in ("123", "emoji", "return")
        base = KEYD if special else WHITE
        base = lerp(base, (214, 219, 232) if not special else (178, 185, 204), blank)
        pr = press.get(nm, 0.0); fill = lerp(base, YEL, pr); dy = 5 * pr
        if hold and hold[0] == nm: fill = lerp(fill, CORAL, hold[1])
        rr(d, a, b + 4, c, e + 4, 12, fill=(150, 157, 178))          # key shadow
        rr(d, a, b + dy, c, e + dy, 12, fill=fill)
        if blank < 0.97:
            col = lerp(INK, base, blank)
            if nm == "emoji":
                cx, cy = (a + c) / 2, (b + e) / 2 + dy; r = (e - b) * .22
                circ(d, cx, cy, r, outline=col, width=4); circ(d, cx - r * .4, cy - r * .25, 3.2, fill=col); circ(d, cx + r * .4, cy - r * .25, 3.2, fill=col)
                d.arc(box(cx - r * .55, cy - r * .5, cx + r * .55, cy + r * .6), 25, 155, fill=col, width=P(4))
            else:
                f = dm(40, 500) if len(nm) == 1 else dm(27, 600)
                tx(d, (a + c) / 2, (b + e) / 2 + dy - 1, nm, f, col, "mm")
    return km
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 50 - 9 * press
    circ(d, x, y + 6, r + 4, fill=(11, 16, 48, int(60 * alpha)))
    circ(d, x, y, r, fill=CORAL + (int(215 * alpha),), outline=WHITE + (int(255 * alpha),), width=6)
def ripple(d, x, y, p, col=YEL):
    if p <= 0 or p >= 1: return
    for k in (0, 0.28):
        q = p - k
        if 0 < q < 1: circ(d, x, y, 40 + 95 * ease(q), outline=col + (int(255 * (1 - q) ** 1.5),), width=7)

# ---------- stage ----------
SX0, SY0, SX1, SY1 = 70, 620, 1010, 1420        # the close-up "screen" card
KH = 460                                          # keyboard height inside the stage
KY = SY1 - KH
def stage_layer():
    return Image.new("RGBA", (P(W), P(H)), (0, 0, 0, 0))
MASK = Image.new("L", (P(W), P(H)), 0); ImageDraw.Draw(MASK).rounded_rectangle(box(SX0, SY0, SX1, SY1), P(46), fill=255)
def field(d, y0, y1):
    rr(d, SX0 + 26, y0, SX1 - 26, y1, 26, fill=WHITE)
def text_with_cursor(d, x, y, s, f, t, show=True, col=INK):
    tx(d, x, y, s, f, col, "lm")
    if show and int(t * 2.2) % 2 == 0:
        cx = x + tw(s, f) + 4; d.rectangle(box(cx, y - 30, cx + 5, y + 30), fill=BLUE)
def toggle(d, x, y, on):
    wv, hv = 92, 54; col = lerp((205, 209, 222), GREEN, on)
    rr(d, x, y, x + wv, y + hv, hv / 2, fill=col); kx = x + 5 + (wv - hv) * eio(on)
    circ(d, kx + (hv - 10) / 2, y + hv / 2, (hv - 10) / 2, fill=WHITE)

def demo_haptic(L, d, lt, M, D, T0):
    # first sentence: keys bounce with ripples; second: the settings path, toggle switches on; tail: ripples again
    m1 = M[1]; cut = eio((lt - (m1 - 0.25)) / 0.35); back_ = eio((lt - (D - 1.05)) / 0.3); show_set = cut * (1 - back_)
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER)
    if show_set < 1:
        field(d, SY0 + 40, KY - 34)
        word = "Feel that?"; taps = [0.25, 0.42, 0.59, 0.76, 0.95, 1.12, 1.3, 1.5, 1.7]; keys = list("FEELTHAT?")
        base = 0 if lt < m1 else D - 1.0
        typed = ""; press = {}; rip = []
        for i, (tp, ch) in enumerate(zip(taps, keys)):
            tm = base + tp * (0.9 if lt < m1 else 0.5)
            if lt >= tm: typed = word[:len(typed) + (2 if i == 3 else 1)] if len(typed) < len(word) else typed
            dt = lt - tm
            if 0 <= dt < 0.5 and ch != "?":
                press[ch] = max(press.get(ch, 0), 1 - dt / 0.22 if dt < 0.22 else 0); rip.append((ch, dt / 0.5))
        text_with_cursor(d, SX0 + 60, (SY0 + 40 + KY - 34) / 2, typed if lt < m1 else word, dm(60, 600), lt)
        sh = 0
        km = keyboard(d, SX0, KY, SX1 - SX0, KH, press=press)
        for ch, p in rip:
            a, b, c, e = km[ch]; ripple(d, (a + c) / 2, (b + e) / 2, p)
    if show_set > 0:
        ov = Image.new("RGBA", L.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        o.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER)
        tx(o, (SX0 + SX1) / 2, SY0 + 78, "Keyboard Feedback", dm(46, 700), INK, "mm")
        tx(o, SX0 + 48, SY0 + 78, "‹", dm(64, 500), BLUE, "lm")
        rows = [("Sound", 0.0), ("Haptic", None)]; y = SY0 + 160
        ton = eio((lt - (M[1] + (D - 1.05 - M[1]) * 0.72)) / 0.3)
        rr(o, SX0 + 36, y, SX1 - 36, y + 280, 30, fill=WHITE)
        for i, (nm, val) in enumerate(rows):
            yy = y + i * 140
            if i == 1:
                pul = 0.5 + 0.5 * math.sin(lt * 7)
                rr(o, SX0 + 44, yy + 8, SX1 - 44, yy + 132, 24, fill=lerp(WHITE, YEL, 0.35 + 0.3 * pul * (1 - ton)))
            tx(o, SX0 + 84, yy + 70, nm, dm(50, 600), INK, "lm")
            toggle(o, SX1 - 190, yy + 43, ton if i == 1 else 0.0)
            if i == 0: o.line(box(SX0 + 84, yy + 140, SX1 - 36, yy + 140), fill=SEP, width=P(3))
        tx(o, SX0 + 60, y + 330, "Your iPhone taps lightly under every key.", dm(34, 500), GREY, "lm")
        if ton > 0.05:
            ripple(o, SX1 - 144, y + 140 + 70, cl((lt - (M[1] + (D - 1.05 - M[1]) * 0.72)) / 0.7), GREEN)
        fy = y + 140 + 70; fa = cl((lt - M[1] - 0.5) / 0.3) * (1 - back_)
        fx_ = mix(SX1 - 60, SX1 - 144, eio((lt - M[1] - 0.6) / 0.8)); fy_ = mix(fy + 190, fy + 10, eio((lt - M[1] - 0.6) / 0.8))
        finger(o, fx_, fy_, press=ton, alpha=fa * 0.95)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * show_set)))
        L.paste(ov, (0, 0), ov)

def demo_onehand(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.75 - m1
    t_hold = m1 + 0.1; t_pop = m1 + span * 0.30; t_pick = m1 + span * 0.52; t_slide = m1 + span * 0.62
    sh = back((lt - t_slide) / 0.55) if lt > t_slide else 0
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER); field(d, SY0 + 40, KY - 34)
    text_with_cursor(d, SX0 + 60, (SY0 + 40 + KY - 34) / 2, "Holding a coffee", dm(60, 600), lt)
    holdp = cl((lt - t_hold) / (t_pop - t_hold)) if lt < t_pick else 0
    km = keyboard(d, SX0, KY, SX1 - SX0, KH, shift=max(0, sh), hold=("emoji", holdp) if holdp > 0 else None)
    if sh > 0.05:      # arrow in the freed space on the left
        ax = SX0 + 12 + 75 * min(1, sh); ay = KY + KH / 2
        d.line([(P(ax + 18), P(ay - 34)), (P(ax - 16), P(ay)), (P(ax + 18), P(ay + 34))], fill=GREY, width=P(9), joint="curve")
    ea, eb, ec, ee = keymap(SX0, KY, SX1 - SX0, KH)["emoji"]; ex, ey = (ea + ec) / 2, (eb + ee) / 2
    pop = back((lt - t_pop) / 0.3) if t_pop < lt < t_slide + 0.1 else 0
    pop *= 1 - cl((lt - t_slide) / 0.12)
    px0, px1, py1 = SX0 + 40, SX0 + 560, eb - 22; py0 = py1 - 150
    icons = []
    if pop > 0.02:
        ph = 150 * pop
        rr(d, px0, py1 - ph, px1, py1, 30, fill=INK)
        d.polygon([(P(ex - 24), P(py1 - 2)), (P(ex + 24), P(py1 - 2)), (P(ex), P(py1 + 22))], fill=INK)
        for i in range(3):
            cx = px0 + 90 + i * 170; cy = py1 - ph / 2; icons.append((cx, cy))
            sel = i == 2 and lt > t_pick
            if sel: rr(d, cx - 72, cy - 56 * pop, cx + 72, cy + 56 * pop, 22, fill=YEL)
            col = INK if sel else WHITE
            rr(d, cx - 46, cy - 30 * pop, cx + 46, cy + 30 * pop, 9, outline=col, width=5)
            bx0 = cx - 38 if i < 2 else cx - 14; bx1 = cx + 38 if i > 0 else cx + 14
            if i == 1: bx0, bx1 = cx - 38, cx + 38
            for r_ in range(3):
                yy = cy + (-16 + r_ * 14) * pop
                d.line(box(bx0, yy, bx1, yy), fill=col, width=P(6))
    # finger: lands on emoji, holds, slides up to the right-hand icon, lifts
    fa = cl((lt - (t_hold - 0.25)) / 0.2) * (1 - cl((lt - (t_slide + 0.05)) / 0.2))
    tgt = (px0 + 90 + 2 * 170, py1 - 75)
    mv = eio((lt - (t_pop + 0.12)) / (t_pick - t_pop - 0.12))
    finger(d, mix(ex, tgt[0], mv), mix(ey, tgt[1], mv), press=1.0 if lt > t_hold else 0.0, alpha=fa)

def demo_undo(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.75 - m1
    t_sw = m1 + span * 0.10; t_gone = m1 + span * 0.36; t_sw2 = m1 + span * 0.66; t_backk = m1 + span * 0.86
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER); field(d, SY0 + 40, KY - 34)
    full = "I quit, effective now"; n = len(full)
    typed = full[:int(cl(lt / (m1 - 0.2)) * n)] if lt < m1 else full
    gone = eio((lt - t_gone) / 0.22) * (1 - eio((lt - t_backk) / 0.22))
    ymid = SY0 + 40 + 86
    if gone < 1:
        col = lerp(INK, WHITE, gone)
        text_with_cursor(d, SX0 + 60, ymid, typed, dm(60, 600), lt, show=gone < 0.1, col=col)
    else:
        text_with_cursor(d, SX0 + 60, ymid, "", dm(60, 600), lt)
    press = {}
    if lt < m1 and typed:
        ch = typed[-1].upper()
        if ch in "QWERTYUIOPASDFGHJKLZXCVBNM": press[ch] = 0.9
    keyboard(d, SX0, KY, SX1 - SX0, KH, press=press)
    for (ts, dirn, label) in ((t_sw, -1, "Undo Typing"), (t_sw2, 1, "Redo Typing")):
        p = (lt - ts) / 0.55
        if -0.35 < p < 1.5:
            a = cl((p + 0.35) / 0.25) * (1 - cl((p - 1.1) / 0.3)); q = eio(p)
            cx = (SX0 + SX1) / 2 - dirn * 190 + dirn * 380 * q; cy = KY + 150
            for k, (ox, oy) in enumerate(((-110, 26), (0, -18), (110, 26))):
                for trl in range(1, 5):          # motion trail
                    circ(d, cx + ox - dirn * trl * 26 * math.sin(math.pi * cl(p)), cy + oy, 40 - trl * 5, fill=CORAL + (int(50 * a / trl),))
                finger(d, cx + ox, cy + oy, press=1.0, alpha=a)
        pl = (lt - (ts + 0.42))
        if 0 < pl < 1.2:
            a = back(pl / 0.25) * (1 - cl((pl - 0.95) / 0.25)); wv = 330
            py = KY - 34 - 62
            rr(d, (SX0 + SX1) / 2 - wv / 2, py - 37 * min(1, a), (SX0 + SX1) / 2 + wv / 2, py + 37 * min(1, a), 37, fill=INK)
            if a > 0.6: tx(d, (SX0 + SX1) / 2, py - 1, label, dm(36, 700), YEL, "mm")

def demo_textrep(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 0.75 - m1
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER)
    # rule card
    ca = back(cl((lt - 0.5) / 0.35)); y0 = SY0 + 30
    rr(d, SX0 + 26, y0, SX1 - 26, y0 + 124, 26, fill=WHITE)
    if ca > 0.3:
        tx(d, SX0 + 60, y0 + 36, "Shortcut", dm(28, 500), GREY, "lm"); tx(d, SX0 + 60, y0 + 84, "omw", dm(46, 700), BLUE, "lm")
        tx(d, SX0 + 330, y0 + 36, "Phrase", dm(28, 500), GREY, "lm"); tx(d, SX0 + 330, y0 + 84, "On my way!", dm(46, 700), INK, "lm")
        d.line(box(SX0 + 300, y0 + 20, SX0 + 300, y0 + 104), fill=SEP, width=P(3))
    field(d, y0 + 142, KY - 26); ymid = (y0 + 142 + KY - 26) / 2
    taps = [m1 + span * 0.08, m1 + span * 0.24, m1 + span * 0.40]; t_sp = m1 + span * 0.60
    typed = "".join(c for c, tp in zip("omw", taps) if lt >= tp); press = {}
    for c, tp in zip("OMW", taps):
        dt = lt - tp
        if 0 <= dt < 0.25: press[c] = 1 - dt / 0.25
    dt = lt - t_sp
    if 0 <= dt < 0.25: press["space"] = 1 - dt / 0.25
    if lt < t_sp:
        text_with_cursor(d, SX0 + 60, ymid, typed, dm(64, 600), lt, col=BLUE)
    else:
        p = back(cl(dt / 0.3)); f = dm(64, 700); s = "On my way! "
        wv = tw(s, f)
        rr(d, SX0 + 46, ymid - 50, SX0 + 60 + wv + 6, ymid + 50, 18, fill=lerp(WHITE, YEL, 1 - cl((dt - 0.5) / 0.8)))
        text_with_cursor(d, SX0 + 60, ymid, s[:max(1, int(len(s) * cl(dt / 0.18)))], f, lt)
        ripple(d, SX0 + 60 + wv / 2, ymid, cl(dt / 0.7))
    km = keyboard(d, SX0, KY, SX1 - SX0, KH, press=press)
    for c, tp in list(zip("OMW", taps)) + [("space", t_sp)]:
        a, b, c2, e = km[c]; dt = lt - tp
        fa = cl((dt + 0.16) / 0.1) * (1 - cl((dt - 0.14) / 0.12))
        finger(d, (a + c2) / 2, (b + e) / 2 + 8, press=1.0 if dt > 0 else 0.3, alpha=fa)

def demo_trackpad(L, d, lt, M, D, T0):
    m1 = M[1]; span = D - 1.0 - m1
    t_hold = m1 + 0.05; t_blank = m1 + span * 0.26; t_slide = m1 + span * 0.5
    d.rectangle(box(SX0, SY0, SX1, SY1), fill=PAPER); field(d, SY0 + 40, KY - 34)
    s = "Meet at the cafe at 8"; f = dm(60, 600); ymid = (SY0 + 40 + KY - 34) / 2
    tx(d, SX0 + 60, ymid, s, f, INK, "lm")
    blank = eio((lt - t_blank) / 0.35)
    km = keyboard(d, SX0, KY, SX1 - SX0, KH, blank=blank, hold=("space", cl((lt - t_hold) / (t_blank - t_hold)) * (1 - blank)) if lt > t_hold else None)
    a, b, c, e = km["space"]; sx, sy = (a + c) / 2, (b + e) / 2
    # finger path: hold on space, then sweep left, right, settle
    u = (lt - t_slide) / max(0.6, (D - 0.35 - t_slide))
    if u <= 0: fx_, fy_ = sx, sy
    else:
        uu = cl(u); path = math.sin(uu * math.pi * 1.5)          # -> left, then right
        fx_ = sx - 300 * path * (1 if uu < 0.67 else 1) ; fy_ = sy - 70 * math.sin(uu * math.pi) - 60 * uu
    full = tw(s, f); pos = full
    if u > 0:
        uu = cl(u); pos = full * (0.5 - 0.42 * math.sin(uu * math.pi * 1.5)) if uu > 0 else full
    cx = SX0 + 60 + pos; grow = 1 + 0.9 * blank
    d.rectangle(box(cx - 3 * grow, ymid - 34 * grow, cx + 3 * grow, ymid + 34 * grow), fill=BLUE)
    if blank > 0.5: circ(d, cx, ymid - 34 * grow - 12, 13, fill=BLUE)
    fa = cl((lt - (t_hold - 0.25)) / 0.2)
    if u > 0:
        for trl in range(1, 6):
            uu2 = cl(u - trl * 0.012); p2 = math.sin(uu2 * math.pi * 1.5)
            circ(d, sx - 300 * p2, sy - 70 * math.sin(uu2 * math.pi) - 60 * uu2, 42 - trl * 5, fill=CORAL + (int(46 / trl),))
    finger(d, fx_, fy_, press=1.0 if lt > t_hold else 0.0, alpha=fa)
    if t_hold < lt < t_blank + 0.1:      # hold ring fills while pressing
        hp = cl((lt - t_hold) / (t_blank - t_hold))
        d.arc(box(sx - 74, sy - 74, sx + 74, sy + 74), -90, -90 + 360 * hp, fill=YEL + (255,), width=P(9))

DEMOS = dict(haptic=demo_haptic, onehand=demo_onehand, undo=demo_undo, textrep=demo_textrep, trackpad=demo_trackpad)

# register key clicks and whooshes for the sound mix (times mirror the demo timings above)
for sg in SEGS:
    if sg["kind"] != "item": continue
    it = sg["it"]; M = sg["marks"]; D = sg["d"]; T0 = sg["t0"]; k = it["kind"]; m1 = M[1]
    SFX.append((T0 + 0.02, "whoosh"))
    if k == "haptic":
        for tp in [0.25, 0.42, 0.59, 0.76, 0.95, 1.12, 1.3, 1.5, 1.7]: SFX.append((T0 + tp * 0.9, "thock"))
        SFX.append((T0 + M[1] + (D - 1.05 - M[1]) * 0.72, "pop"))
        for tp in [0.25, 0.42, 0.59, 0.76]: SFX.append((T0 + D - 1.0 + tp * 0.5, "thock"))
    if k == "onehand":
        span = D - 0.75 - m1; SFX += [(T0 + m1 + 0.1, "key"), (T0 + m1 + span * 0.30, "pop"), (T0 + m1 + span * 0.62, "slide")]
    if k == "undo":
        span = D - 0.75 - m1
        for i in range(10): SFX.append((T0 + 0.1 + i * (m1 - 0.3) / 10, "key"))
        SFX += [(T0 + m1 + span * 0.10, "slide"), (T0 + m1 + span * 0.36, "pop"), (T0 + m1 + span * 0.66, "slide"), (T0 + m1 + span * 0.86, "pop")]
    if k == "textrep":
        span = D - 0.75 - m1
        for fr in (0.08, 0.24, 0.40): SFX.append((T0 + m1 + span * fr, "key"))
        SFX += [(T0 + m1 + span * 0.60, "key"), (T0 + m1 + span * 0.60 + 0.08, "ding")]
    if k == "trackpad":
        span = D - 1.0 - m1; SFX += [(T0 + m1 + 0.05, "key"), (T0 + m1 + span * 0.26, "pop"), (T0 + m1 + span * 0.5, "slide")]
SFX.append((SEGS[-1]["t0"] + 0.02, "whoosh"))

def synth(kind):
    rng = np.random.default_rng(abs(hash(kind)) % 9999)
    if kind in ("key", "thock"):
        n = int(0.07 * SR); x = np.arange(n) / SR
        a = rng.normal(0, 1, n) * np.exp(-x * 190) * 0.5 + np.sin(2 * np.pi * (170 if kind == "thock" else 240) * x) * np.exp(-x * 60) * (1.0 if kind == "thock" else 0.5)
        return a * 0.30
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 520 + 500 * np.exp(-x * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "ding":
        n = int(0.5 * SR); x = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 9) * 0.16
    if kind == "slide":
        n = int(0.32 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
        nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(24) / 24, mode="same")
        return nz * e * 0.9
    n = int(0.36 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.5      # whoosh
    nz = rng.normal(0, 1, n); nz = np.convolve(nz, np.ones(40) / 40, mode="same")
    return nz * e * 1.2
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 104 bpm, soft kick, off-beat hat, round bass and a two-note pluck that changes each bar
BPM = 104; beat = 60 / BPM; mus = np.zeros(N + SR)
def add(buf, tm, a):
    i0 = int(tm * SR)
    if i0 < N: buf[i0:i0 + len(a)] += a[:max(0, len(buf) - i0)]
xk = np.arange(int(0.22 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-xk * 34)) / SR) * np.exp(-xk * 15)
xh = np.arange(int(0.05 * SR)) / SR; hat = np.random.default_rng(7).normal(0, 1, len(xh)) * np.exp(-xh * 120)
hat = hat - np.convolve(hat, np.ones(6) / 6, mode="same")
ROOTS = [98.0, 98.0, 130.81, 116.54]; PL = [[392.0, 466.16], [392.0, 587.33], [523.25, 392.0], [466.16, 349.23]]
xb = np.arange(int(beat * 0.9 * SR)) / SR; xp = np.arange(int(0.3 * SR)) / SR
nb = int(TOT / beat) + 1
for i in range(nb):
    tm = i * beat; bar = (i // 4) % 4
    add(mus, tm, kick * (0.55 if i % 2 == 0 else 0.34))
    add(mus, tm + beat / 2, hat * 0.10)
    f0 = ROOTS[bar]; add(mus, tm, (np.sin(2 * np.pi * f0 * xb) + 0.3 * np.sin(2 * np.pi * f0 * 2 * xb)) * np.exp(-xb * 5) * 0.26)
    for j, off in enumerate((0.0, 0.75)):
        fp = PL[bar][j]; add(mus, tm + off * beat, (np.sin(2 * np.pi * fp * xp) + 0.25 * np.sin(2 * np.pi * fp * 3 * xp)) * np.exp(-xp * 16) * (0.10 if i % 2 == j else 0.06))
mus = mus[:N]
env = np.minimum(1, np.minimum(tt / 0.3, (tt[-1] - tt) / 1.5)); env = np.maximum(env, 0)
# duck music a little under the voice
vabs = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same"); duck = 1 - 0.45 * np.clip(vabs / 0.05, 0, 1)
vn = voice / np.abs(voice).max()
mx = vn * 1.0 + mus * env * duck * 0.30 + fx * 0.32
mx = np.tanh(mx * 2.2)                      # gentle limiter so the voice sits loud and even
mx = mx / np.abs(mx).max() * 0.95
sf.write(f"{O}/mix.wav", mx, SR)
if len(sys.argv) > 1 and sys.argv[1] == "audio":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
    sys.exit()

# ---------- frame ----------
BG = Image.new("RGB", (P(W), P(H)), BLUE)
_bd = ImageDraw.Draw(BG)
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp(BLUE, BLUE2, (y / P(H)) ** 1.4))
BG = BG.convert("RGBA")
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # large slow rings, like a key being pressed again and again
    for k in range(4):
        ph = (t * 0.10 + k / 4) % 1; r = 250 + 1250 * ph
        circ(d, 860 + 40 * math.sin(t * .3), 300, r, outline=WHITE + (int(26 * (1 - ph)),), width=5)
    im.alpha_composite(lay); return im

def captions(d, caps, lt, y=1500):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = an(84); s = chunk.upper(); wv = tw(s, f)
            while wv > 880: f = an(int(f.size / S) - 4); wv = tw(s, f)
            sc = 0.9 + 0.1 * back(p); x0 = (W - wv) / 2; yy = y + (1 - ease(p)) * 16
            rr(d, x0 - 30, yy - 62, x0 + wv + 30, yy + 62, 24, fill=INK + (235,))
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                on = prog >= i / n
                tx(d, x, yy - 2, w, f, YEL if on else WHITE, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt, D):
    # running label, big numeral, two-line title, path chips
    tx(d, 70, 118, "5 IPHONE KEYBOARD TRICKS", dm(30, 800), WHITE + (190,), "lm")
    for i in range(5):
        x = 70 + i * 62; on = i < it["n"]; cur = i == it["n"] - 1
        rr(d, x, 148, x + 50, 160, 6, fill=YEL if on else WHITE + (60,))
    p = back(lt / 0.32); ny = 326 + (1 - ease(lt / 0.3)) * 60
    f = an(280); tx(d, 70, ny, str(it["n"]), f, YEL + (int(255 * cl(lt / 0.12)),), "lm")
    nx = 70 + tw(str(it["n"]), f) + 38
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.08 - i * 0.08) / 0.3); ft = an(100)
        while tw(line, ft) > W - nx - 60: ft = an(int(ft.size / S) - 4)
        tx(d, nx + (1 - q) * 80, 268 + i * 114, line, ft, WHITE + (int(255 * q),), "lm")
    x = 70; n = len(it["path"]); fs = 31; padc = 40
    two = sum(tw(c, dm(fs, 700)) + padc + 36 for c in it["path"]) - 36 > W - 140; y = 500 if two else 530
    for i, ch in enumerate(it["path"]):
        q = back((lt - 0.45 - i * 0.16) / 0.25)
        if q <= 0: continue
        f = dm(fs, 700); wv = tw(ch, f) + padc
        if two and i == 2: x = 70; y = 566
        if two and i > 2: x = 70 + sum(tw(c, f) + padc + 36 for c in it["path"][2:i])
        last = i == n - 1
        rr(d, x, y - 28 * min(1, q), x + wv, y + 28 * min(1, q), 28, fill=YEL if last else WHITE + (46,))
        if q > 0.6: tx(d, x + padc / 2, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 10
        if not last and q > 0.6:
            tx(d, x + 2, y - 2, "›", dm(36, 800), WHITE + (170,), "lm"); x += 26

def frame(t):
    sg = next(s for s in SEGS if s["t0"] <= t < s["t0"] + s["d"] + 1e-6) if t < TOT else SEGS[-1]
    lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "hook":
        p = lt / D
        f5 = an(620); sc = back(lt / 0.3)
        tx(d, W / 2, 470 + (1 - ease(lt / 0.25)) * 80, "5", f5, YEL, "mm")
        for i, (line, sz, col) in enumerate((("IPHONE KEYBOARD", 132, WHITE), ("TRICKS", 190, WHITE))):
            q = ease((lt - 0.18 - i * 0.12) / 0.3)
            tx(d, W / 2 + (1 - q) * (-120 if i == 0 else 120), 850 + i * 170, line, an(sz), col + (int(255 * q),), "mm")
        q = back((lt - 0.55) / 0.3)
        if q > 0:
            s = "YOU'RE PROBABLY NOT USING"; f = an(64); wv = tw(s, f)
            rr(d, W / 2 - wv / 2 - 34, 1170 - 58 * min(q, 1), W / 2 + wv / 2 + 34, 1170 + 58 * min(q, 1), 20, fill=YEL)
            if q > 0.6: tx(d, W / 2, 1168, s, f, INK, "mm")
        # a row of keys drops in and gets tapped
        km = keymap(60, 1300, W - 120, 420)
        for i, ch in enumerate("QWERTYUIOP"):
            a, b, c, e = km[ch]; q = back((lt - 0.35 - i * 0.05) / 0.3)
            if q <= 0: continue
            dy = (1 - min(q, 1.0)) * -260 + (q - 1) * 30 if q > 1 else (1 - q) * -260
            hit = cl(1 - abs(lt - (1.1 + i * 0.11)) / 0.12)
            rr(d, a, b + dy + 6, c, e + dy + 6, 14, fill=(10, 22, 130)); rr(d, a, b + dy + 5 * hit, c, e + dy + 5 * hit, 14, fill=lerp(WHITE, YEL, hit))
            tx(d, (a + c) / 2, (b + e) / 2 + dy + 5 * hit, ch, dm(42, 600), INK, "mm")
    elif sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt, D)
        # stage: slides in from the right at the start of each trick
        sl = Image.new("RGB", im.size, PAPER); sd = ImageDraw.Draw(sl, "RGBA")
        DEMOS[it["kind"]](sl, sd, lt, sg["marks"], D, sg["t0"])
        sl = sl.convert("RGBA"); sl.putalpha(MASK)
        enter = ease(lt / 0.34); off = int(P((1 - enter) * 420))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 6, SY0 + 22, SX1 - 6, SY1 + 26), P(46), fill=(6, 12, 90, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(P(16)))
        L.alpha_composite(sh, (off, 0)); L.alpha_composite(sl, (off, 0))
        d = ImageDraw.Draw(L)
        captions(d, sg["caps"], lt)
        tx(d, 70, 1620, "Illustration, not a real screen", dm(24, 500), WHITE + (110,), "lm")
    else:
        q = back(lt / 0.35)
        for i, (line, sz) in enumerate((("WHICH ONE", 190), ("DID YOU", 190), ("NOT KNOW?", 190))):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 70 + (1 - q) * -100, 420 + i * 200, line, an(sz), (YEL if i == 2 else WHITE) + (int(255 * q),), "lm")
        q = back((lt - 0.55) / 0.3)
        if q > 0:
            rr(d, 70, 1010, 70 + 640, 1010 + 120 * min(1, q), 28, fill=CORAL)
            if q > 0.6: tx(d, 70 + 36, 1068, "COMMENT BELOW", an(74), WHITE, "lm")
        for i in range(5):       # the five numerals bounce in
            q = back((lt - 0.8 - i * 0.07) / 0.3)
            if q > 0: rr(d, 70 + i * 122, 1180, 70 + i * 122 + 104, 1180 + 104 * min(1, q), 22, fill=WHITE + (40,)); tx(d, 70 + i * 122 + 52, 1230, str(i + 1), an(64), YEL + (int(255 * cl(q)),), "mm")
        q = ease((lt - 1.0) / 0.35)
        if q > 0:
            rr(d, 50, 1310, W - 50, 1510, 34, fill=WHITE + (int(255 * q),))
            tx(d, 90, 1366, "Full guide with every step", dm(36, 700), GREY + (int(255 * q),), "lm")
            f = dm(42, 800)
            while tw(URL, f) > W - 180: f = dm(int(f.size / S) - 1, 800)
            tx(d, 90, 1444, URL, f, BLUE + (int(255 * q),), "lm")
    im.alpha_composite(L)
    # quick flash at each cut
    if sg["kind"] != "hook" and lt < 0.12:
        fl = Image.new("RGBA", im.size, YEL + (int(110 * (1 - lt / 0.12)),)); im.alpha_composite(fl)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]:
            frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    nf = int(TOT * FPS)
    part = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "part" else None
    if part is None:
        procs = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "part", str(k)]) for k in range(2)]
        for p in procs: p.wait()
        open("list.txt", "w").write("file 'p0.mp4'\nfile 'p1.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
        frame(2.0).save("thumb_src.png"); print("done", O + "/out.mp4")
    else:
        half = nf // 2; rng_ = range(0, half) if part == 0 else range(half, nf)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f"p{part}.mp4"], stdin=subprocess.PIPE)
        for i in rng_: ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
