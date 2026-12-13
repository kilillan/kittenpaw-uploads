import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone tricks hiding in the Calculator app.
# Look: "pocket calculator" - charcoal black field, operator-key orange accents, faint math symbols drifting behind,
# Bitter slab headlines + Roboto UI with thin display digits. The number sits on a big round orange key that gets
# pressed for every item, progress is a row of five small keys. A dark calculator (display + pill keys) fills the
# stage and every trick is keyed in live (digits typed, Delete key, hold to copy, percent, Change Mode menu, a note
# that solves itself). Captions: white pill, the spoken word sits on an orange block. Cut: the new screen zooms up
# out of the display. Music: 96 bpm square-wave arpeggio in A minor with a soft kick. Key beeps on every press.
# Count-down #5 -> #1. Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_calculator"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
BIT = f"{GF}/bitter/Bitter[wght].ttf"; ROB = f"{GF}/roboto/Roboto[wdth,wght].ttf"
_fc = {}
def _var(path, sz, wg, wd=100):
    f = ImageFont.truetype(path, int(sz * S)); vals = []
    for a in f.get_variation_axes():
        nm = str(a.get("name", b"")).lower()
        v = wg if ("weight" in nm or "wght" in nm) else wd
        vals.append(min(max(v, a["minimum"]), a["maximum"]))
    f.set_variation_by_axes(vals); return f
def hd(sz, wg=900):
    k = ("h", sz, wg)
    if k not in _fc: _fc[k] = _var(BIT, sz, wg)
    return _fc[k]
def ui(sz, wg=600, wd=100):
    k = ("u", sz, wg, wd)
    if k not in _fc: _fc[k] = _var(ROB, sz, wg, wd)
    return _fc[k]
COAL = (24, 24, 28); COAL2 = (10, 10, 13); ORG = (255, 149, 0); WHITE = (255, 255, 255); INK = (14, 14, 18)
KDK = (56, 56, 62); KLT = (170, 170, 176); CORAL = (255, 92, 74); SUB = (150, 150, 160); PANEL = (0, 0, 0)
MENU = (44, 44, 50); SEP = (74, 74, 82); GREEN = (64, 210, 120)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["DELETE", "ONE DIGIT"], kind="delete", path=["Calculator", "Delete key"],
      sents=[("Five iPhone tricks hiding in your Calculator.", ["5 iPhone tricks", "hiding in your", "Calculator."]),
             ("Five. One digit too many? Don't start over.", ["Five.", "One digit", "too many?", "Don't start over."]),
             ("Tap the Delete key.", ["Tap the", "Delete key."])]),
 dict(n=4, title=["COPY THE", "ANSWER"], kind="copy", path=["Calculator", "Hold the result", "Copy"],
      sents=[("Four. Need that answer somewhere else?", ["Four.", "Need that answer", "somewhere else?"]),
             ("Touch and hold the result, then tap Copy.", ["Touch and hold", "the result,", "then tap Copy."])]),
 dict(n=3, title=["ADD A TIP", "WITH %"], kind="percent", path=["Calculator", "100 + 15 %", "="],
      sents=[("Three. Adding a tip? Type one hundred, plus, fifteen percent.", ["Three.", "Adding a tip?", "Type 100,", "plus,", "15 percent."]),
             ("It works out the extra for you.", ["It works out", "the extra", "for you."])]),
 dict(n=2, title=["CONVERT", "ANYTHING"], kind="convert", path=["Calculator", "Change Mode", "Convert"],
      sents=[("Two. Tap the Change Mode button, then Convert.", ["Two.", "Tap the", "Change Mode", "button,", "then Convert."]),
             ("Miles to kilometers, pounds to kilos, as you type.", ["Miles to", "kilometers,", "pounds to kilos,", "as you type."])]),
 dict(n=1, title=["MATH NOTES", "SOLVES IT"], kind="notes", path=["Calculator", "Change Mode", "Math Notes"],
      sents=[("One, and it's the smartest.", ["One,", "and it's", "the smartest."]),
             ("Change Mode, then Math Notes.", ["Change Mode,", "then", "Math Notes."]),
             ("Type a sum with an equals sign, and the answer writes itself.", ["Type a sum", "with an", "equals sign,", "and the answer", "writes itself."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-calculator-tricks"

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
TAILS = {5: 1.0, 4: 1.1, 3: 1.3, 2: 1.0, 1: 1.5}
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

# ---------- stage: a generic calculator (local coords 0..SW, 0..SH) ----------
SX0, SY0, SW, SH = 60, 590, 880, 750
DISP = 190; KW, KH, KPX, KPY, KX0, KY0 = 196, 96, 212, 110, 24, 200
ROWS = [["del", "AC", "%", "÷"], ["7", "8", "9", "×"], ["4", "5", "6", "−"], ["1", "2", "3", "+"], ["mode", "0", ".", "="]]
KPOS = {}
for r, row in enumerate(ROWS):
    for c, k in enumerate(row): KPOS[k] = (KX0 + c * KPX + KW / 2, KY0 + r * KPY + KH / 2)
def keycol(k):
    if k in "÷×−+=": return ORG, WHITE
    if k in ("del", "AC", "%"): return KLT, INK
    return KDK, WHITE
def draw_key(d, k, press=0.0, glow=0.0):
    cx, cy = KPOS[k]; bg, fg = keycol(k); bg = lerp(bg, WHITE, 0.55 * press); sc = 1 - 0.06 * press
    w2, h2 = KW / 2 * sc, KH / 2 * sc
    if glow > 0.01: rr(d, cx - w2 - 9, cy - h2 - 9, cx + w2 + 9, cy + h2 + 9, KH, outline=A(CORAL, glow), width=7)
    rr(d, cx - w2, cy - h2, cx + w2, cy + h2, KH / 2, fill=bg)
    if k == "del":                                                                         # delete glyph: arrow box with x
        ln(d, [(cx - 34, cy), (cx - 12, cy - 22), (cx + 32, cy - 22), (cx + 32, cy + 22), (cx - 12, cy + 22), (cx - 34, cy)], fg, 5)
        ln(d, [(cx - 2, cy - 10), (cx + 18, cy + 10)], fg, 5); ln(d, [(cx + 18, cy - 10), (cx - 2, cy + 10)], fg, 5)
    elif k == "mode":                                                                      # change mode glyph: small calculator
        rr(d, cx - 20, cy - 28, cx + 20, cy + 28, 8, outline=fg, width=4); rr(d, cx - 12, cy - 20, cx + 12, cy - 8, 3, fill=fg)
        for i in range(2):
            for j in range(2): circ(d, cx - 8 + i * 16, cy + 4 + j * 14, 4, fill=fg)
    else: tx(d, cx, cy - 2, k, ui(50 if len(k) == 1 else 40, 500), fg, "mm")
def fmt_fit(d, s, x, y, size, col, wg=300, maxw=SW - 80):
    f = ui(size, wg)
    while tw(s, f) > maxw and size > 40: size -= 4; f = ui(size, wg)
    tx(d, x, y, s, f, col, "rm"); return tw(s, f)
def calc(st, main, small="", press=None, glow=None, maincol=WHITE):
    d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=PANEL)
    if small: tx(d, SW - 40, 46, small, ui(40, 400), SUB, "rm")
    fmt_fit(d, main, SW - 40, 124, 112, maincol)
    for k in KPOS: draw_key(d, k, (press or {}).get(k, 0.0), (glow or {}).get(k, 0.0))
    return d
def finger(d, x, y, press=1.0, alpha=1.0):
    if alpha <= 0.02: return
    r = 44 - 8 * press
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(90 * alpha)))
    circ(d, x, y, r, fill=A((255, 255, 255), 0.5 * alpha), outline=A(CORAL, alpha), width=7)
def ripple(d, x, y, p, col=CORAL):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 34 + 80 * ease(p), outline=A(col, (1 - p) ** 1.5), width=7)
def run(events, lt, start=""):
    """events [(time, key, main_after)]. Returns main text, press dict, finger position/press/alpha."""
    main = start; press = {}
    for (tm, k, m) in events:
        if lt >= tm:
            main = m; u = (lt - tm) / 0.2
            if u < 1: press[k] = 1 - u
    return main, press
def typer(d, events, lt):
    """one finger marker that hops between the keys of the events."""
    if not events: return
    t0 = events[0][0]; t1 = events[-1][0]
    if lt < t0 - 0.4 or lt > t1 + 0.5: return
    a = cl((lt - (t0 - 0.4)) / 0.15) * (1 - cl((lt - t1 - 0.25) / 0.25))
    prev = None; px, py = KPOS[events[0][1]]; px += 80; py += 110; pt = t0 - 0.4
    for (tm, k, m) in events:
        kx, ky = KPOS[k]
        if lt <= tm:
            u = eio((lt - pt) / max(0.01, tm - pt)); finger(d, mix(px, kx, u), mix(py, ky, u), 0.2, a); return
        px, py, pt = kx, ky, tm; prev = (tm, kx, ky)
    finger(d, px, py, 1.0 if lt - pt < 0.15 else 0.2, a)
def taps(d, events, lt):
    for (tm, k, m) in events: ripple(d, KPOS[k][0], KPOS[k][1], (lt - tm) / 0.45)
def badge(d, cx, cy, s, q, icon=True):
    if q <= 0: return
    f = ui(36, 800); wv = tw(s, f) + 64 + (50 if icon else 0); h = 78 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 39, fill=ORG)
    if q > 0.6:
        x = cx - wv / 2 + 32
        if icon:
            circ(d, x + 16, cy, 20, fill=INK); ln(d, [(x + 6, cy), (x + 14, cy + 9), (x + 28, cy - 9)], ORG, 6); x += 50
        tx(d, x, cy - 1, s, f, INK, "lm")
def menu(d, q, hi=None, hip=0.0):
    """Change Mode menu rising from the bottom-left key. Returns item centres."""
    names = ["Basic", "Scientific", "Math Notes", "Convert"]; x0, w_, ih = 24, 470, 88
    yb = KPOS["mode"][1] - KH / 2 - 14; h = ih * 4 * min(1, q); y0 = yb - h; pos = {}
    for i, nm in enumerate(names): pos[nm] = (x0 + w_ / 2, yb - ih * 4 + ih * i + ih / 2)
    if q <= 0.02: return pos
    rr(d, x0 - 3, y0 - 3, x0 + w_ + 3, yb + 3, 34, fill=(0, 0, 0, 160)); rr(d, x0, y0, x0 + w_, yb, 32, fill=MENU)
    if q > 0.75:
        for i, nm in enumerate(names):
            cy = pos[nm][1]
            if hi == nm and hip > 0.01: rr(d, x0 + 8, cy - ih / 2 + 6, x0 + w_ - 8, cy + ih / 2 - 6, 22, fill=A(ORG, 0.9 * hip))
            if i: d.line(box(x0 + 28, cy - ih / 2, x0 + w_, cy - ih / 2), fill=SEP, width=P(2))
            tx(d, x0 + 86, cy - 1, nm, ui(40, 700 if hi == nm else 500), INK if (hi == nm and hip > 0.5) else WHITE, "lm")
            if nm == "Basic": ln(d, [(x0 + 34, cy), (x0 + 46, cy + 12), (x0 + 66, cy - 12)], WHITE, 5)
    return pos

SFX = []
# 5: Delete key
def ev_delete(M, E, D):
    ev = [(0.22 + i * 0.24, k, m) for i, (k, m) in enumerate(zip("12599", ["1", "12", "125", "1,259", "12,599"]))]
    t_tap = M[2] + (E[2] - M[2]) * 0.55; return ev, t_tap
def demo_delete(st, lt, M, E, D):
    ev, t_tap = ev_delete(M, E, D); ev2 = [(t_tap, "del", "1,259")]
    main, press = run(ev + ev2, lt); g = cl((lt - M[1]) / 0.3) * (1 - cl((lt - t_tap) / 0.2)) * (0.6 + 0.4 * math.sin(lt * 9))
    extra = lt >= ev[-1][0] and lt < t_tap
    d = calc(st, main, "", press, {"del": g})
    if extra:                                                                              # underline the stray last digit
        f = ui(112, 300); x1 = SW - 40; wv = tw("9", f); pul = 0.5 + 0.5 * math.sin(lt * 8)
        rr(d, x1 - wv - 4, 178, x1 + 4, 186, 4, fill=A(CORAL, 0.5 + 0.5 * pul))
    typer(d, ev, lt); typer(d, ev2, lt); taps(d, ev + ev2, lt)
    badge(d, 330, 124, "Only the last digit goes", back((lt - t_tap - 0.3) / 0.3))
def reg_delete(T0, M, E, D):
    ev, t_tap = ev_delete(M, E, D); SFX.extend([(T0 + e[0], "k%d" % (i % 4)) for i, e in enumerate(ev)] + [(T0 + t_tap, "kdel"), (T0 + t_tap + 0.3, "ding")])
# 4: hold the result, Copy
def tm_copy(M, E, D):
    t_hold = M[1] + 0.25; t_bub = t_hold + 0.75; t_tap = max(t_bub + 0.75, M[1] + (E[1] - M[1]) * 0.78); return t_hold, t_bub, t_tap
def demo_copy(st, lt, M, E, D):
    t_hold, t_bub, t_tap = tm_copy(M, E, D)
    d = calc(st, "1,259", "1,049 + 210")
    f = ui(112, 300); wv = tw("1,259", f); x1 = SW - 40; nx = x1 - wv / 2; ny = 124
    sel = cl((lt - t_hold - 0.35) / 0.3)
    if sel > 0: rr(d, x1 - wv - 16, ny - 62, x1 + 16, ny + 62, 22, outline=A(ORG, sel), width=5)
    q = back((lt - t_bub) / 0.28) * (1 - cl((lt - t_tap - 0.3) / 0.2)) if lt > t_bub else 0
    bx, by = 300, 124
    if q > 0.02:
        w2, h2 = 120 * min(q, 1.05), 44 * min(q, 1.05); pr = cl(1 - (lt - t_tap) / 0.2) if lt >= t_tap else 0
        rr(d, bx - w2, by - h2, bx + w2, by + h2, 26, fill=lerp(MENU, ORG, pr), outline=A(WHITE, 0.35), width=3)
        if q > 0.7: tx(d, bx, by - 2, "Copy", ui(44, 700), WHITE, "mm")
    # finger: glides in, holds on the number, slides to the bubble, taps
    if t_hold - 0.4 <= lt <= t_tap + 0.5:
        a = cl((lt - (t_hold - 0.4)) / 0.15) * (1 - cl((lt - t_tap - 0.25) / 0.25))
        if lt < t_hold: u = eio((lt - (t_hold - 0.4)) / 0.4); fx_, fy_, pr = nx + 90 * (1 - u), ny + 130 * (1 - u), 0.2
        elif lt < t_bub + 0.15: fx_, fy_, pr = nx, ny, 1.0
        else: u = eio((lt - t_bub - 0.15) / max(0.1, t_tap - t_bub - 0.15)); fx_, fy_, pr = mix(nx, bx, u), mix(ny, by, u), (1.0 if lt >= t_tap else 0.2)
        if t_hold <= lt < t_bub: d.arc(box(nx - 66, ny - 66, nx + 66, ny + 66), -90, -90 + 360 * cl((lt - t_hold) / (t_bub - t_hold)), fill=ORG, width=P(8))
        finger(d, fx_, fy_, pr, a)
    ripple(d, bx, by, (lt - t_tap) / 0.45)
    badge(d, 290, 124, "Copied. Paste anywhere", back((lt - t_tap - 0.5) / 0.3))
def reg_copy(T0, M, E, D):
    t_hold, t_bub, t_tap = tm_copy(M, E, D); SFX.extend([(T0 + t_hold, "k1"), (T0 + t_bub, "pop"), (T0 + t_tap, "k3"), (T0 + t_tap + 0.3, "ding")])
# 3: 100 + 15 % =
def ev_percent(M, E, D):
    t0 = M[0] + (E[0] - M[0]) * 0.42; keys = ["1", "0", "0", "+", "1", "5", "%"]; mains = ["1", "10", "100", "100+", "100+1", "100+15", "100+15%"]
    step = min(0.27, (E[0] - t0 + 0.1) / 7); ev = [(t0 + i * step, k, m) for i, (k, m) in enumerate(zip(keys, mains))]
    t_eq = M[1] + (E[1] - M[1]) * 0.35; return ev, t_eq
def demo_percent(st, lt, M, E, D):
    ev, t_eq = ev_percent(M, E, D); ev2 = [(t_eq, "=", "115")]
    main, press = run(ev + ev2, lt, "0"); done = lt >= t_eq
    d = calc(st, main, "100+15%" if done else "", press, {"=": cl((lt - E[0]) / 0.3) * (1 - cl((lt - t_eq) / 0.2)) * (0.6 + 0.4 * math.sin(lt * 9))}, ORG if done and lt - t_eq < 0.5 else WHITE)
    typer(d, ev, lt); typer(d, ev2, lt); taps(d, ev + ev2, lt)
    badge(d, 330, 124, "100 plus a 15% tip", back((lt - t_eq - 0.35) / 0.3))
def reg_percent(T0, M, E, D):
    ev, t_eq = ev_percent(M, E, D); SFX.extend([(T0 + e[0], "k%d" % (i % 4)) for i, e in enumerate(ev)] + [(T0 + t_eq, "keq"), (T0 + t_eq + 0.3, "ding")])
# 2: Change Mode -> Convert
def tm_convert(M, E, D):
    t1 = M[0] + (E[0] - M[0]) * 0.36; t2 = M[0] + (E[0] - M[0]) * 0.86; t3 = M[1] + (E[1] - M[1]) * 0.5; return t1, t2, t3
def conv_rows(d, top, bot, a, slide=0.0):
    for i, ((val, unit), yy, big) in enumerate(((top, 50, False), (bot, 132, True))):
        f = ui(84 if big else 60, 300); fu = ui(40, 600); x1 = SW - 40 + slide
        tx(d, x1, yy, unit, fu, A(ORG, a), "rm"); tx(d, x1 - tw(unit, fu) - 18, yy, val, f, A(WHITE if big else SUB, a), "rm")
    ln(d, [(SW - 300, 91), (SW - 40, 91)], A(SEP, a), 2)
def demo_convert(st, lt, M, E, D):
    t1, t2, t3 = tm_convert(M, E, D); on = cl((lt - t2 - 0.2) / 0.25)
    press = {}
    if 0 <= lt - t1 < 0.2: press["mode"] = 1 - (lt - t1) / 0.2
    g = cl(lt / 0.3) * (1 - cl((lt - t1) / 0.2)) * (0.6 + 0.4 * math.sin(lt * 9))
    d = calc(st, "10" if on < 0.5 else "", "", press, {"mode": g}, A(WHITE, 1 - on * 2))
    if on > 0:
        sw = eio((lt - t3) / 0.35)
        if sw < 0.5: conv_rows(d, ("10", "mi"), ("16.09", "km"), on * (1 - sw * 2), -60 * sw)
        else: conv_rows(d, ("22", "lb"), ("9.98", "kg"), sw * 2 - 1, 60 * (1 - sw))
        rr(d, 40, 34, 300, 100, 33, fill=A(MENU, on)); ln(d, [(72, 58), (92, 58)], A(ORG, on), 5); ln(d, [(84, 50), (92, 58), (84, 66)], A(ORG, on), 5)
        ln(d, [(92, 78), (72, 78)], A(ORG, on), 5); ln(d, [(80, 70), (72, 78), (80, 86)], A(ORG, on), 5)
        tx(d, 112, 66, "Length" if sw < 0.5 else "Weight", ui(36, 600), A(WHITE, on), "lm")
    q = back((lt - t1 - 0.05) / 0.28) * (1 - cl((lt - t2 - 0.18) / 0.2)) if lt > t1 else 0
    pos = menu(d, q, "Convert", cl((lt - t1 - 0.45) / 0.25))
    ev = [(t1, "mode", "")]; typer(d, ev, lt) if lt < t1 + 0.3 else None; ripple(d, KPOS["mode"][0], KPOS["mode"][1], (lt - t1) / 0.45)
    cx, cy = pos["Convert"]; cx += 110
    if t1 + 0.3 <= lt <= t2 + 0.5:
        a = 1 - cl((lt - t2 - 0.25) / 0.25); u = eio((lt - t1 - 0.3) / max(0.1, t2 - t1 - 0.3))
        finger(d, mix(KPOS["mode"][0], cx, u), mix(KPOS["mode"][1], cy, u), 1.0 if lt >= t2 else 0.2, a)
    ripple(d, cx, cy, (lt - t2) / 0.45)
def reg_convert(T0, M, E, D):
    t1, t2, t3 = tm_convert(M, E, D); SFX.extend([(T0 + t1, "k1"), (T0 + t1 + 0.08, "pop"), (T0 + t2, "k3"), (T0 + t2 + 0.3, "ding"), (T0 + t3, "slide")])
# 1: Change Mode -> Math Notes
NOTE = "(84 + 12) / 4 ="
def tm_notes(M, E, D):
    t1 = M[1] + 0.1; t2 = M[1] + (E[1] - M[1]) * 0.8; ty0 = M[2] + 0.15; ty1 = M[2] + (E[2] - M[2]) * 0.55; t_ans = M[2] + (E[2] - M[2]) * 0.72; return t1, t2, ty0, ty1, t_ans
def demo_notes(st, lt, M, E, D):
    t1, t2, ty0, ty1, t_ans = tm_notes(M, E, D); nv = eio((lt - t2 - 0.2) / 0.3)
    press = {}
    if 0 <= lt - t1 < 0.2: press["mode"] = 1 - (lt - t1) / 0.2
    g = cl(lt / 0.3) * (1 - cl((lt - t1) / 0.2)) * (0.6 + 0.4 * math.sin(lt * 9))
    d = calc(st, "0", "", press, {"mode": g})
    q = back((lt - t1 - 0.05) / 0.28) * (1 - cl((lt - t2 - 0.18) / 0.2)) if lt > t1 else 0
    pos = menu(d, q, "Math Notes", cl((lt - t1 - 0.4) / 0.25))
    if lt < t1 + 0.3: typer(d, [(t1, "mode", "")], lt)
    ripple(d, KPOS["mode"][0], KPOS["mode"][1], (lt - t1) / 0.45)
    cx, cy = pos["Math Notes"]; cx += 120
    if t1 + 0.3 <= lt <= t2 + 0.5 and nv < 0.5:
        a = 1 - cl((lt - t2 - 0.2) / 0.2); u = eio((lt - t1 - 0.3) / max(0.1, t2 - t1 - 0.3))
        finger(d, mix(KPOS["mode"][0], cx, u), mix(KPOS["mode"][1], cy, u), 1.0 if lt >= t2 else 0.2, a)
    ripple(d, cx, cy, (lt - t2) / 0.45)
    if nv > 0:                                                                             # the note view slides up over the keys
        nt = Image.new("RGBA", st.size, (0, 0, 0, 0)); e = ImageDraw.Draw(nt)
        e.rectangle(box(0, 0, SW, SH), fill=(28, 28, 32))
        for k in range(1, 9): e.line(box(0, 130 + k * 76, SW, 130 + k * 76), fill=(44, 44, 50), width=P(2))
        tx(e, 26, 58, "‹", ui(64, 500), ORG, "lm"); tx(e, 62, 60, "Math Notes", ui(36, 600), ORG, "lm"); tx(e, SW - 40, 60, "Done", ui(36, 700), ORG, "rm")
        tx(e, 48, 168, "Dinner split", ui(54, 800), WHITE, "lm")
        nch = int(len(NOTE) * cl((lt - ty0) / max(0.1, ty1 - ty0))); s_ = NOTE[:nch]; f = ui(84, 400)
        tx(e, 48, 320, s_, f, WHITE, "lm"); xw = 48 + tw(s_, f)
        qa = back((lt - t_ans) / 0.3) if lt > t_ans else 0
        if qa > 0:
            fa = ui(int(84 * min(qa, 1.12)), 800); tx(e, xw + 26, 320, "24", fa, ORG, "lm")
            rr(e, 48, 420, 48 + 470 * min(1, qa), 494, 37, fill=(74, 46, 8));
            if qa > 0.6: tx(e, 76, 456, "Solved as you type", ui(36, 700), ORG, "lm")
        elif lt > ty0 and int(lt * 2.5) % 2 == 0: rr(e, xw + 6, 276, xw + 12, 364, 3, fill=ORG)
        off = int(P(SH) * (1 - nv)); st.paste(nt.convert("RGB"), (0, off))
def reg_notes(T0, M, E, D):
    t1, t2, ty0, ty1, t_ans = tm_notes(M, E, D); SFX.extend([(T0 + t1, "k1"), (T0 + t1 + 0.08, "pop"), (T0 + t2, "k3"), (T0 + t2 + 0.2, "slide")])
    n = len(NOTE.replace(" ", "")); SFX.extend([(T0 + ty0 + (ty1 - ty0) * i / n, "tick") for i in range(n)]); SFX.append((T0 + t_ans, "ding"))

DEMOS = dict(delete=demo_delete, copy=demo_copy, percent=demo_percent, convert=demo_convert, notes=demo_notes)
REGS = dict(delete=reg_delete, copy=reg_copy, percent=reg_percent, convert=reg_convert, notes=reg_notes)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.0, "slide"))
        SFX.append((sg["t0"] + (0.0 if sg["it"]["n"] == 5 else 0.14), "keq"))               # the number key is pressed
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["ends"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.0, "slide"))
for i in range(5): SFX.append((SEGS[-1]["t0"] + 0.75 + i * 0.1, "k%d" % (i % 4)))

def synth(kind):
    if kind[0] == "k":                                                                     # calculator key beep: short soft square blip
        f = {"k0": 880.0, "k1": 987.8, "k2": 1108.7, "k3": 1318.5, "kdel": 659.3, "keq": 1760.0}[kind]
        n = int(0.075 * SR); x = np.arange(n) / SR; sq = np.sign(np.sin(2 * np.pi * f * x)) * 0.5 + np.sin(2 * np.pi * f * x) * 0.5
        return sq * np.minimum(1, x * 900) * np.exp(-x * 34) * 0.16
    rng = np.random.default_rng({"tick": 1, "pop": 2, "ding": 3, "slide": 4}[kind])
    if kind == "tick":
        n = int(0.04 * SR); x = np.arange(n) / SR; return (rng.normal(0, 1, n) * np.exp(-x * 300) * 0.4 + np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 130)) * 0.11
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 360 + 460 * np.exp(-x * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.28
    if kind == "ding":
        n = int(0.55 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * 1318.5 * x) * np.exp(-x * 11); b = np.zeros(n); k = int(0.09 * SR)
        b[k:] = (np.sin(2 * np.pi * 1760 * x[:n - k]) + 0.4 * np.sin(2 * np.pi * 2637 * x[:n - k])) * np.exp(-x[:n - k] * 9); return (a + b) * 0.13
    n = int(0.26 * SR); x = np.arange(n) / SR; e = np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 2
    nz = rng.normal(0, 1, n); return np.convolve(nz, np.ones(26) / 26, mode="same") * e * 0.8
fx = np.zeros(N + SR)
for tm, kind in SFX:
    a = synth(kind); i0 = int(tm * SR)
    if 0 <= i0 < N: fx[i0:i0 + len(a)] += a
fx = fx[:N]
# music: 96 bpm, A minor, soft square arpeggio in eighths, sine bass, kick on 1 and 3, closed hat off-beats
BPM = 96; beat = 60 / BPM; mus = np.zeros(N + 3 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.24 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(46 + 64 * np.exp(-xk * 28)) / SR) * np.exp(-xk * 14)
xh = np.arange(int(0.03 * SR)) / SR; hat = np.random.default_rng(33).normal(0, 1, len(xh)) * np.exp(-xh * 170); hat = hat - np.convolve(hat, np.ones(4) / 4, mode="same")
ARP = [[220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23], [130.81, 196.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
BS = [55.0, 43.65, 65.41, 49.0]; PAT = [0, 2, 1, 3, 2, 1, 3, 2]
xa = np.arange(int(beat * 0.5 * SR)) / SR; xb = np.arange(int(beat * 1.8 * SR)) / SR
def pl(f):
    w = np.sin(2 * np.pi * f * xa) + 0.33 * np.sin(2 * np.pi * 3 * f * xa) + 0.2 * np.sin(2 * np.pi * 5 * f * xa)
    return w * np.minimum(1, xa * 400) * np.exp(-xa * 9)
for i in range(int(TOT / beat) + 1):
    tm = i * beat; bar = (i // 4) % 4; b = i % 4
    if b in (0, 2): add(tm, kick * (0.5 if b == 0 else 0.32))
    add(tm + beat / 2, hat * 0.09)
    for h in range(2):
        nt = ARP[bar][PAT[(b * 2 + h) % 8]]; add(tm + h * beat / 2, pl(nt * 2) * (0.20 if h == 0 else 0.15))
    if b in (0, 2): add(tm, np.sin(2 * np.pi * BS[bar] * 2 * xb) * np.exp(-xb * 3.0) * np.minimum(1, xb * 200) * 0.26)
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
for y in range(P(H)): _bd.line([(0, y), (P(W), y)], fill=lerp((40, 34, 30), COAL2, (y / P(H)) ** 0.7))
BG = BG.convert("RGBA")
SYM = "+−×÷=%"
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(9):
        bx = (k * 263 + 90) % 1000; sp_ = 18 + (k % 4) * 9; by = ((k * 431 - t * sp_) % 2100) - 100
        sz = 150 + (k % 3) * 70; tx(d, bx + 26 * math.sin(t * 0.4 + k), by, SYM[k % 6], ui(sz, 300), A(ORG if k % 3 == 0 else WHITE, 0.10 if k % 3 == 0 else 0.055), "mm")
    for k in range(3):                                                                     # big ghost keys
        x = 760 + 60 * math.sin(t * 0.25 + k * 2); y = 190 + k * 640 + 30 * math.cos(t * 0.3 + k)
        circ(d, x, y, 150, outline=(255, 255, 255, 16), width=5)
    im.alpha_composite(lay); return im

CAPX = 500
def captions(d, caps, lt, y=1420):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            p = (lt - c0) / 0.12; f = hd(70, 900); s = chunk.upper(); wv = tw(s, f)
            while wv > 780: f = hd(int(f.size / S) - 3, 900); wv = tw(s, f)
            x0 = CAPX - wv / 2; sc = 0.94 + 0.06 * ease(p)
            rr(d, x0 - 36, y - 62 * sc, x0 + wv + 36, y + 62 * sc, 26, fill=WHITE)
            words = s.split(" "); x = x0; n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                cur = i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1); ww = tw(w, f)
                if cur: rr(d, x - 10, y - 46, x + ww + 10, y + 46, 14, fill=ORG)
                tx(d, x, y - 2, w, f, INK, "lm"); x += tw(w + " ", f)
            return

def header(d, it, lt):
    s = "5 IPHONE CALCULATOR TRICKS"; f = ui(38, 800, 90); wv = tw(s, f)
    rr(d, 60, 78, 60 + wv + 52, 150, 36, outline=ORG, width=4); tx(d, 86, 114, s, f, ORG, "lm")
    for i in range(5):                                                                     # progress: five small keys
        done = i < 5 - it["n"]; cur = i == 5 - it["n"]; x = 84 + i * 76; y = 200; v = 1.0 if done else (eio((lt - 0.2) / 0.25) if cur else 0.0)
        circ(d, x, y, 26, fill=lerp(KDK, ORG, v)); tx(d, x, y - 1, str(5 - i), ui(28, 800), lerp(SUB, INK, v), "mm")
    cx, cy = 156, 346; pr = 1 - cl(abs(lt - 0.22) / 0.16) if lt < 0.4 else 0; r = 100 * (back(lt / 0.3) if lt < 0.3 else 1) * (1 - 0.08 * pr)
    circ(d, cx, cy + 8, r, fill=(0, 0, 0, 90)); circ(d, cx, cy, r, fill=lerp(ORG, (255, 205, 130), pr))
    tx(d, cx, cy - 6, str(it["n"]), hd(130, 900), INK, "mm")
    nx = 290
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(76)
        while tw(line, ft) > 950 - nx: ft = hd(int(ft.size / S) - 3)
        tx(d, nx + (1 - q) * 70, 304 + i * 88, line, ft, A(WHITE if i == 0 else ORG, q), "lm")
    fs = 33
    def total(fs_): return sum(tw(c, ui(fs_, 700, 92)) + 40 for c in it["path"]) + 34 * (len(it["path"]) - 1)
    while total(fs) > 884 and fs > 22: fs -= 1
    x = 60; y = 512; n = len(it["path"]); f = ui(fs, 700, 92)
    for i, ch in enumerate(it["path"]):
        q = back((lt - 0.4 - i * 0.16) / 0.25)
        if q <= 0: continue
        wv = tw(ch, f) + 40; last = i == n - 1
        rr(d, x, y - 31 * min(1, q), x + wv, y + 31 * min(1, q), 16, fill=ORG if last else KDK)
        if q > 0.6: tx(d, x + 20, y - 1, ch, f, INK if last else WHITE, "lm")
        x += wv + 4
        if not last and q > 0.6: tx(d, x + 3, y - 3, "›", ui(40, 800), A(WHITE, 0.9), "lm"); x += 26

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(46), fill=255)
def stage_img(sg, lt):
    st = Image.new("RGB", (P(SW), P(SH)), PANEL); DEMOS[sg["it"]["kind"]](st, lt, sg["marks"], sg["ends"], sg["d"]); return st
def frame(t):
    si = next((i for i, s in enumerate(SEGS) if s["t0"] <= t < s["t0"] + s["d"]), len(SEGS) - 1)
    sg = SEGS[si]; lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        st = stage_img(sg, lt).convert("RGBA"); st.putalpha(RMASK); ox = oy = 0
        if it["n"] != 5 and lt < 0.3:                                                      # zoom up out of the display with a fade
            g = eio(lt / 0.3); sc = 0.86 + 0.14 * g; w2, h2 = int(P(SW) * sc), int(P(SH) * sc)
            st = st.resize((w2, h2), Image.BILINEAR); al = st.getchannel("A").point(lambda v: int(v * g)); st.putalpha(al)
            ox = (P(SW) - w2) // 2; oy = int((P(SH) - h2) * 0.2)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 22, SX0 + SW - 4, SY0 + SH + 28), P(46), fill=(0, 0, 0, 200))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(16)))); L.alpha_composite(st, (P(SX0) + ox, P(SY0) + oy))
        d = ImageDraw.Draw(L); rr(d, SX0 - 4, SY0 - 4, SX0 + SW + 4, SY0 + SH + 4, 50, outline=A((92, 92, 100), 1), width=5)
        captions(d, sg["caps"], lt)
        tx(d, 60, 1516, "Illustration, not a real screen", ui(25, 600), A(WHITE, 0.6), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 500, 290 + i * 142 + (1 - q) * 50, line, hd(118), A(ORG if i == 2 else WHITE, q), "mm")
        for i in range(5):                                                                 # five keys light up
            tk = 0.75 + i * 0.1; v = eio((lt - tk) / 0.2); pr = 1 - cl(abs(lt - tk - 0.06) / 0.12); x = 148 + i * 176; y = 790
            circ(d, x, y, 74 * (1 - 0.08 * pr), fill=lerp(KDK, ORG, v)); tx(d, x, y - 3, str(5 - i), hd(70), lerp(SUB, INK, v), "mm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 500 - 330, 930, 500 + 330, 930 + 116 * min(1, q), 58, fill=WHITE)
            if q > 0.6: tx(d, 500, 986, "COMMENT BELOW", hd(56), INK, "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:                                                                          # a calculator display that shows the link
            y0 = 1140 + (1 - q) * 40
            rr(d, 60, y0, 940, y0 + 330, 40, fill=A(PANEL, q)); rr(d, 60, y0, 940, y0 + 330, 40, outline=A(ORG, q), width=6)
            tx(d, 92, y0 + 76, "Full guide:", hd(60), A(ORG, q), "lm")
            u1, u2 = URL.split("/", 1); f = ui(62, 700, 88)
            while max(tw(u1, f), tw("/" + u2, f)) > 816: f = ui(int(f.size / S) - 1, 700, 88)
            tx(d, 92, y0 + 172, u1, f, A(WHITE, q), "lm"); tx(d, 92, y0 + 256, "/" + u2, f, A(WHITE, q), "lm")
    im.alpha_composite(L)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for tm in [float(x) for x in sys.argv[2:]]: frame(tm).save(f"{O}/f_{tm:06.2f}.png")
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "thumb":                                       # PIL fallback only; the real thumbnail is made in Canva
        frame(SEGS[2]["t0"] + SEGS[2]["d"] - 0.5).save(f"{O}/thumb_fallback.jpg", quality=92); sys.exit()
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
