import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone alarm tricks hiding in the Clock app (iOS 27).
# Look: "sunrise bedside" - night indigo at the top melting through plum into a coral sunrise, a slow sun rising at
# the bottom, twinkling stars and a huge faint clock-tick ring turning behind. Amber + cream accents. Poppins Bold
# headlines + Poppins UI. Layout is flipped from the last videos: the dark Clock-style screen sits at the TOP, and the
# number lives in a twin-bell alarm clock under it (the bells jiggle, an amber ring fills as the tip plays), title to
# its right, menu path chips below that. Every trick is acted out (sound list tapped and the music bars fall flat, a
# song picked, wake time rolled forward for one morning, snooze minutes chosen, a toggle flipped and a brand new
# volume slider dragged up while a bell grows). Captions: no pill, cream outlined words, the spoken word pops amber.
# Cut: a clock-hand wipe sweeps the new screen in. Music: 88 bpm music box in D with a tick-tock woodblock.
# Count-down #5 -> #1, no intro (hook is spoken over the first demo). Voice af_heart.
B = "/home/claude/tts"; O = f"{B}/top5_alarm"; os.makedirs(O, exist_ok=True); os.chdir(O)
W, H, FPS, SR = 1080, 1920, 30, 24000
S = 1.5
GFD = "/usr/share/fonts/truetype/google-fonts"
_fc = {}
def hd(sz):
    k = ("h", sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{GFD}/Poppins-Bold.ttf", int(sz * S))
    return _fc[k]
def ui(sz, wg=500):
    nm = "Bold" if wg >= 700 else ("Medium" if wg >= 500 else "Regular"); k = ("u", sz, nm)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{GFD}/Poppins-{nm}.ttf", int(sz * S))
    return _fc[k]
NIGHT = (20, 16, 60); PLUM = (96, 40, 104); CORAL = (255, 124, 86); AMBER = (255, 184, 44); CREAM = (255, 244, 222)
INK = (22, 14, 46); WHITE = (255, 255, 255)
SCR = (12, 12, 18); ROW = (34, 34, 44); SEP = (62, 62, 76); SUB = (150, 150, 168); GREEN = (52, 199, 89); GREY = (84, 84, 98)

# ---------- script ----------
ITEMS = [
 dict(n=5, title=["MUSIC THAT", "STOPS ITSELF"], kind="stop", path=["Clock", "Timers", "When Timer Ends", "Stop Playing"],
      sents=[("Five iPhone alarm tricks hiding in your Clock app.", ["5 iPhone", "alarm tricks", "hiding in", "your Clock app."]),
             ("Five. Fall asleep to music? In Timers, tap When Timer Ends, then Stop Playing.", ["Five.", "Fall asleep", "to music?", "In Timers,", "tap When", "Timer Ends,", "then", "Stop Playing."])]),
 dict(n=4, title=["WAKE UP", "TO A SONG"], kind="song", path=["Clock", "Alarms", "Your alarm", "Sound"],
      sents=[("Four. Tired of that same ringtone?", ["Four.", "Tired of that", "same ringtone?"]),
             ("Tap your alarm, tap Sound, and choose a song instead.", ["Tap your alarm,", "tap Sound,", "and choose", "a song instead."])]),
 dict(n=3, title=["SLEEP IN", "JUST ONCE"], kind="next", path=["Clock", "Alarms", "Change", "Change Next Alarm Only"],
      sents=[("Three. Sleeping in tomorrow?", ["Three.", "Sleeping in", "tomorrow?"]),
             ("In Alarms, tap Change beside your wake up alarm.", ["In Alarms,", "tap Change", "beside your", "wake up alarm."]),
             ("Set the time, tap Done, then Change Next Alarm Only.", ["Set the time,", "tap Done,", "then Change", "Next Alarm Only."])]),
 dict(n=2, title=["PICK YOUR", "SNOOZE TIME"], kind="snooze", path=["Clock", "Alarms", "Your alarm", "Snooze Duration"],
      sents=[("Two. Nine minute snooze too long?", ["Two.", "Nine minute", "snooze", "too long?"]),
             ("Tap your alarm, then Snooze Duration, and pick your own.", ["Tap your alarm,", "then Snooze", "Duration,", "and pick", "your own."])]),
 dict(n=1, title=["ALARM GETS ITS", "OWN VOLUME"], kind="volume", path=["Settings", "Sounds & Haptics", "Alarms and Timers", "Match Ringtone Volume"],
      sents=[("One, and it's brand new in iOS twenty-seven.", ["One,", "and it's", "brand new", "in iOS 27."]),
             ("Settings, Sounds and Haptics. Under Alarms and Timers, turn off Match Ringtone Volume.", ["Settings,", "Sounds &", "Haptics.", "Under Alarms", "and Timers,", "turn off", "Match Ringtone", "Volume."]),
             ("Now drag the new slider. Quiet ringtone, loud alarm.", ["Now drag", "the new slider.", "Quiet ringtone,", "loud alarm."])]),
]
OUTRO = [("Which one did you not know? Comment below.", ["Which one did", "you not know?", "Comment below."])]
URL = "kittenpawtutorials.com/en/iphone-alarm-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def say(t):
    a, _ = K.create(t, voice="af_heart", speed=1.2, lang="en-us"); return trim(a.astype(np.float32))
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
TAILS = {5: 1.8, 4: 1.1, 3: 1.0, 2: 1.0, 1: 0.9}
SEGS = []
for it in ITEMS:
    a, caps, marks, ends, d = build(it["sents"], 0.06 if it["n"] == 5 else 0.24, 0.17, TAILS[it["n"]])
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
    circ(d, x, y + 6, r + 4, fill=(0, 0, 0, int(90 * alpha)))
    circ(d, x, y, r, fill=A(CREAM, 0.5 * alpha), outline=A(AMBER, alpha), width=7)
def ripple(d, x, y, p, col=AMBER):
    if p <= 0 or p >= 1: return
    circ(d, x, y, 34 + 80 * ease(p), outline=A(col, (1 - p) ** 1.5), width=7)
def glide(d, lt, t0, t1, p0, p1, hold=0.45):
    if lt < t0 or lt > t1 + hold: return
    a = cl((lt - t0) / 0.15) * (1 - cl((lt - t1 - hold + 0.2) / 0.2)); u = eio((lt - t0) / max(0.05, t1 - t0))
    finger(d, mix(p0[0], p1[0], u), mix(p0[1], p1[1], u), 1.0 if t1 <= lt < t1 + 0.18 else 0.2, a)
def badge(d, cx, cy, s, q):
    if q <= 0: return
    f = ui(34, 700); wv = tw(s, f) + 112; h = 80 * min(1, q)
    rr(d, cx - wv / 2, cy - h / 2, cx + wv / 2, cy + h / 2, 40, fill=AMBER)
    if q > 0.6:
        x = cx - wv / 2 + 28; circ(d, x + 18, cy, 21, fill=INK); check(d, x + 17, cy, AMBER, 0.6)
        tx(d, x + 54, cy + 1, s, f, INK, "lm")
def toggle(d, x, y, v):
    rr(d, x, y - 27, x + 92, y + 27, 27, fill=lerp(GREY, GREEN, v)); circ(d, x + 27 + 38 * v, y, 23, fill=WHITE)
def bell(d, cx, cy, s, col, swing=0.0):
    """simple bell: dome + flared rim + clapper, tilted by swing (px)."""
    o = swing
    d.pieslice(box(cx - 40 * s + o, cy - 56 * s, cx + 40 * s + o, cy + 30 * s), 180, 360, fill=col)
    d.polygon([(P(cx - 40 * s + o), P(cy - 14 * s)), (P(cx + 40 * s + o), P(cy - 14 * s)), (P(cx + 58 * s + o * 1.6), P(cy + 34 * s)), (P(cx - 58 * s + o * 1.6), P(cy + 34 * s))], fill=col)
    rr(d, cx - 62 * s + o * 1.6, cy + 30 * s, cx + 62 * s + o * 1.6, cy + 44 * s, 7 * s, fill=col)
    circ(d, cx + o * 2.4, cy + 54 * s, 11 * s, fill=col); circ(d, cx + o * 0.6, cy - 60 * s, 8 * s, fill=col)
def navbar(d, title, backlabel=None, right=None):
    d.rectangle(box(0, 0, SW, 104), fill=SCR)
    tx(d, SW / 2, 56, title, ui(38, 700), WHITE, "mm")
    if backlabel: ln(d, [(48, 39), (34, 54), (48, 69)], AMBER, 5); tx(d, 70, 57, backlabel, ui(32, 500), AMBER, "lm")
    if right: tx(d, SW - 36, 57, right, ui(34, 700), AMBER, "rm")
    d.line(box(0, 104, SW, 104), fill=SEP, width=P(2))
def backchev(d):
    ln(d, [(48, 39), (34, 54), (48, 69)], AMBER, 5)
def rows(d, y0, items, h=92, hi=None, hip=0.0):
    """dark grouped list. items: [(label, right_text)] -> returns row centres."""
    rr(d, 28, y0, SW - 28, y0 + h * len(items), 26, fill=ROW); pos = {}
    for i, (lab, right) in enumerate(items):
        cy = y0 + h * i + h / 2; pos[lab] = (SW / 2, cy)
        if hi == lab and hip > 0.01: rr(d, 34, cy - h / 2 + 5, SW - 34, cy + h / 2 - 5, 20, fill=A(AMBER, 0.34 * hip), outline=A(AMBER, hip), width=4)
        if i: d.line(box(64, cy - h / 2, SW - 28, cy - h / 2), fill=SEP, width=P(2))
        tx(d, 64, cy + 1, lab, ui(36, 700 if hi == lab else 500), WHITE, "lm")
        if right and right.endswith(">"):
            chev(d, SW - 76, cy, 12, SUB, 5)
            if right[:-1]: tx(d, SW - 98, cy + 1, right[:-1], ui(32, 500), SUB, "rm")
        elif right: tx(d, SW - 60, cy + 1, right, ui(32, 500), SUB, "rm")
    return pos
def sect(d, y, s): tx(d, 60, y, s, ui(26, 700), SUB, "lm")

# ---------- stage (local coords 0..SW, 0..SH), at the TOP of the frame ----------
SX0, SY0, SW, SH = 60, 150, 880, 750
SFX = []
def base(st, col=SCR):
    d = ImageDraw.Draw(st, "RGBA"); d.rectangle(box(0, 0, SW, SH), fill=col); return d
def page(st, pg, draw):
    """slide a second page in from the right by pg (0..1); draw(e) paints it."""
    g = Image.new("RGB", st.size, SCR); e = ImageDraw.Draw(g, "RGBA"); draw(e)
    st.paste(g, (int(P(SW) * (1 - pg)), 0)); return ImageDraw.Draw(st, "RGBA")
def pulse(lt, t_on, t_off): return cl((lt - t_on) / 0.3) * (1 - cl((lt - t_off) / 0.3)) * (0.7 + 0.3 * math.sin(lt * 8))

# 5: Clock > Timers > When Timer Ends > Stop Playing
def tm_stop(M, E, D):
    return 1.5, M[1] + (E[1] - M[1]) * 0.86       # first tap lands during the hook so the demo moves inside 2 s
def demo_stop(st, lt, M, E, D):
    t_tap, t_pick = tm_stop(M, E, D); d = base(st); op = eio((lt - t_tap - 0.15) / 0.3)
    if op < 1:
        navbar(d, "Timers")
        for i, (v, u) in enumerate((("0", "hr"), ("30", "min"), ("00", "sec"))):
            x = 150 + i * 250; b = 4 * math.sin(lt * 3 + i)
            tx(d, x, 222 + b, v, hd(96), WHITE, "mm"); tx(d, x + 84, 240 + b, u, ui(30, 500), SUB, "lm")
        pos = rows(d, 340, [("Label", "Sleep>"), ("When Timer Ends", "Chimes>")], 96, "When Timer Ends", pulse(lt, 0.3, 99))
        circ(d, 170, 640, 76, fill=(50, 50, 62)); tx(d, 170, 642, "Cancel", ui(30, 500), SUB, "mm")
        circ(d, SW - 170, 640, 76, fill=(26, 74, 40)); tx(d, SW - 170, 642, "Start", ui(32, 700), GREEN, "mm")
        px, py = 330, pos["When Timer Ends"][1]
        glide(d, lt, 0.5, t_tap, (px + 260, py + 250), (px, py)); ripple(d, px, py, (lt - t_tap) / 0.45)
    if op > 0:
        ck = cl((lt - t_pick) / 0.12); names = ["Chimes", "Ripples", "Bells", "Harp", "Pulse"]
        def draw(e):
            navbar(e, "When Timer Ends", "Timers", "Set"); backchev(e)
            pos = rows(e, 126, [(n, "") for n in names], 88)
            p2 = rows(e, 126 + 88 * 5 + 34, [("Stop Playing", "")], 96, "Stop Playing", max(ck, pulse(lt, t_tap + 0.6, 99) * 0.8))
            cy = pos["Chimes"][1] if ck < 0.5 else p2["Stop Playing"][1]; check(e, SW - 86, cy, AMBER)
            p = (330, p2["Stop Playing"][1]); glide(e, lt, t_pick - 0.7, t_pick, (p[0] + 220, p[1] - 280), p, 0.3); ripple(e, p[0], p[1], (lt - t_pick) / 0.45)
            q = back((lt - t_pick - 0.35) / 0.3)
            if q > 0:                                                                      # now-playing card whose bars fall flat
                y0 = 150; rr(e, 110, y0, SW - 110, y0 + 250 * min(1, q), 30, fill=(48, 40, 78), outline=AMBER, width=4)
                if q > 0.7:
                    fall = 1 - eio((lt - t_pick - 1.0) / 0.9)
                    rr(e, 150, y0 + 40, 250, y0 + 140, 18, fill=CORAL); circ(e, 186, y0 + 108, 15, fill=INK); ln(e, [(198, y0 + 108), (198, y0 + 62), (226, y0 + 56)], INK, 6)
                    for i in range(12):
                        hh = 8 + 74 * fall * abs(math.sin(lt * (5 + i % 4) + i * 1.3)); x = 290 + i * 36
                        rr(e, x, y0 + 96 - hh / 2, x + 20, y0 + 96 + hh / 2, 8, fill=lerp(GREY, AMBER, fall))
                    tx(e, 150, y0 + 196, "Playing" if fall > 0.05 else "Stopped. Good night.", ui(32, 700), CREAM if fall > 0.05 else AMBER, "lm")
        d = page(st, op, draw)
def reg_stop(T0, M, E, D):
    t_tap, t_pick = tm_stop(M, E, D); SFX.extend([(T0 + t_tap, "tap"), (T0 + t_tap + 0.15, "slide"), (T0 + t_pick, "tap"), (T0 + t_pick + 0.35, "pop"), (T0 + t_pick + 1.9, "ding")])

# shared alarm edit screen
def edit_screen(d, lt, hi, hip, sound="Chimes", dur="9 min"):
    navbar(d, "Edit Alarm", None, "Save"); tx(d, 36, 57, "Cancel", ui(32, 500), AMBER, "lm")
    tx(d, SW / 2 - 40, 202, "7:00", hd(108), WHITE, "mm"); tx(d, SW / 2 + 130, 222, "AM", ui(40, 500), SUB, "lm")
    pos = rows(d, 300, [("Repeat", "Weekdays>"), ("Label", "Alarm>"), ("Sound", sound + ">"), ("Snooze", ""), ("Snooze Duration", dur + ">")], 86, hi, hip)
    toggle(d, SW - 150, pos["Snooze"][1], 1.0); return pos

# 4: Clock > Alarms > your alarm > Sound > a song
def tm_song(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.44, M[1] + (E[1] - M[1]) * 0.9
def demo_song(st, lt, M, E, D):
    t_tap, t_pick = tm_song(M, E, D); d = base(st); op = eio((lt - t_tap - 0.12) / 0.3); ck = cl((lt - t_pick) / 0.12)
    if op < 1:
        pos = edit_screen(d, lt, "Sound", pulse(lt, 0.4, 99)); p = (330, pos["Sound"][1])
        glide(d, lt, t_tap - 0.8, t_tap, (p[0] + 240, p[1] + 220), p); ripple(d, p[0], p[1], (lt - t_tap) / 0.45)
    if op > 0:
        def draw(e):
            navbar(e, "Sound", "Back"); backchev(e); sect(e, 142, "SONGS")
            p1 = rows(e, 168, [("Morning Song", ""), ("Sunrise Drive", "")], 96, "Morning Song", max(ck, pulse(lt, t_tap + 0.5, 99) * 0.7))
            for k, lab in enumerate(("Morning Song", "Sunrise Drive")):                    # little cover tiles
                cy = p1[lab][1]; rr(e, SW - 190, cy - 32, SW - 126, cy + 32, 12, fill=(CORAL, (120, 150, 255))[k]); circ(e, SW - 164, cy + 12, 9, fill=INK); ln(e, [(SW - 156, cy + 12), (SW - 156, cy - 16), (SW - 140, cy - 20)], INK, 5)
            sect(e, 412, "RINGTONES"); p2 = rows(e, 438, [("Chimes", ""), ("Ripples", "")], 88)
            cy = p2["Chimes"][1] if ck < 0.5 else p1["Morning Song"][1]; check(e, SW - 80, cy, AMBER)
            p = (300, p1["Morning Song"][1]); glide(e, lt, t_pick - 0.7, t_pick, (p[0] + 200, p[1] + 300), p, 0.3); ripple(e, p[0], p[1], (lt - t_pick) / 0.45)
            for i in range(6):                                                             # notes float up after the pick
                u = (lt - t_pick - 0.1 - i * 0.16) / 1.5
                if 0 < u < 1:
                    x = 470 + i * 62 + 22 * math.sin(u * 6 + i); y = 600 - 420 * u; a = (1 - u) ** 0.8
                    circ(e, x, y, 15, fill=A(AMBER, a)); ln(e, [(x + 12, y), (x + 12, y - 46), (x + 36, y - 52)], A(AMBER, a), 6)
            badge(e, SW / 2, 684, "Your song wakes you", back((lt - t_pick - 0.5) / 0.3))
        d = page(st, op, draw)
def reg_song(T0, M, E, D):
    t_tap, t_pick = tm_song(M, E, D); SFX.extend([(T0 + t_tap, "tap"), (T0 + t_tap + 0.12, "slide"), (T0 + t_pick, "tap"), (T0 + t_pick + 0.15, "chime"), (T0 + t_pick + 0.5, "ding")])

# 3: Clock > Alarms > Change > (set time) Done > Change Next Alarm Only
def tm_next(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.42, M[2] + (E[2] - M[2]) * 0.06, M[2] + (E[2] - M[2]) * 0.46, M[2] + (E[2] - M[2]) * 0.94
def demo_next(st, lt, M, E, D):
    t_chg, t_roll, t_sheet, t_only = tm_next(M, E, D); d = base(st); navbar(d, "Alarms", None, "+"); tx(d, 36, 57, "Edit", ui(32, 500), AMBER, "lm")
    editing = cl((lt - t_chg) / 0.2) * (1 - cl((lt - t_only - 0.1) / 0.25)); roll = eio((lt - t_roll) / 0.8); done = cl((lt - t_only - 0.1) / 0.25)
    sect(d, 146, "SLEEP  |  WAKE UP")
    rr(d, 28, 172, SW - 28, 342, 26, fill=lerp(ROW, (58, 46, 26), editing), outline=A(AMBER, editing), width=5)
    crop = Image.new("RGBA", (P(380), P(120)), (0, 0, 0, 0)); c = ImageDraw.Draw(crop)   # time rolls 6:30 -> 8:00
    c.text((0, P(60 - 130 * roll)), "6:30", font=hd(94), fill=WHITE, anchor="lm"); c.text((0, P(190 - 130 * roll)), "8:00", font=hd(94), fill=AMBER, anchor="lm")
    st.paste(crop, (P(62), P(190)), crop); d = ImageDraw.Draw(st, "RGBA")
    tx(d, 322, 268, "AM", ui(34, 500), SUB, "lm")
    tx(d, 64, 318, "Tomorrow only" if done > 0.5 else "Tomorrow morning", ui(26, 700 if done > 0.5 else 500), AMBER if done > 0.5 else SUB, "lm")
    bx0, bx1, by = SW - 250, SW - 60, 258; g = pulse(lt, 0.4, t_chg + 0.1)
    rr(d, bx0, by - 36, bx1, by + 36, 36, fill=A(AMBER, 0.25 + 0.5 * g), outline=AMBER, width=4); tx(d, (bx0 + bx1) / 2, by + 1, "CHANGE", ui(30, 700), AMBER, "mm")
    sect(d, 394, "OTHER")
    pos = rows(d, 420, [("7:00 AM", ""), ("9:15 AM", "")], 100)
    for lab, s2, v in (("7:00 AM", "Weekdays", 1.0), ("9:15 AM", "Weekends", 0.0)):
        tx(d, 250, pos[lab][1] + 2, s2, ui(28, 500), SUB, "lm"); toggle(d, SW - 150, pos[lab][1], v)
    p = ((bx0 + bx1) / 2, by); glide(d, lt, t_chg - 0.8, t_chg, (p[0] - 120, p[1] + 330), p, 0.3); ripple(d, p[0], p[1], (lt - t_chg) / 0.45)
    if t_roll - 0.1 < lt < t_sheet:                                                        # finger drags the time upward
        u = eio((lt - t_roll) / 0.8); finger(d, 420, 300 - 90 * u, 1.0, cl((lt - t_roll + 0.1) / 0.1) * (1 - cl((lt - t_roll - 0.8) / 0.15)))
    sh = eio((lt - t_sheet) / 0.28) * (1 - eio((lt - t_only - 0.15) / 0.25))
    if sh > 0:
        d.rectangle(box(0, 0, SW, SH), fill=(0, 0, 0, int(120 * sh))); y0 = SH - 330 * sh
        rr(d, 20, y0, SW - 20, y0 + 380, 34, fill=(44, 44, 56))
        g2 = 0.5 + 0.5 * math.sin(lt * 9)
        rr(d, 56, y0 + 40, SW - 56, y0 + 150, 26, fill=AMBER, outline=A(WHITE, 0.4 + 0.6 * g2), width=5); tx(d, SW / 2, y0 + 96, "Change Next Alarm Only", ui(38, 700), INK, "mm")
        rr(d, 56, y0 + 176, SW - 56, y0 + 276, 26, fill=(66, 66, 80)); tx(d, SW / 2, y0 + 227, "Cancel", ui(36, 500), WHITE, "mm")
        p = (SW / 2 + 60, y0 + 96); glide(d, lt, t_only - 0.7, t_only, (p[0] + 160, p[1] - 280), p, 0.25); ripple(d, p[0], p[1], (lt - t_only) / 0.45)
    badge(d, SW / 2, 676, "Only tomorrow changes", back((lt - t_only - 0.4) / 0.3))
def reg_next(T0, M, E, D):
    t_chg, t_roll, t_sheet, t_only = tm_next(M, E, D)
    SFX.extend([(T0 + t_chg, "tap")] + [(T0 + t_roll + i * 0.13, "tick") for i in range(6)] + [(T0 + t_sheet, "slide"), (T0 + t_only, "tap"), (T0 + t_only + 0.4, "ding")])

# 2: Clock > Alarms > your alarm > Snooze Duration
def tm_snooze(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.56, M[1] + (E[1] - M[1]) * 0.93
def demo_snooze(st, lt, M, E, D):
    t_tap, t_pick = tm_snooze(M, E, D); d = base(st); op = eio((lt - t_tap - 0.12) / 0.3); ck = cl((lt - t_pick) / 0.12)
    if op < 1:
        pos = edit_screen(d, lt, "Snooze Duration", pulse(lt, 0.4, 99)); p = (360, pos["Snooze Duration"][1])
        glide(d, lt, t_tap - 0.8, t_tap, (p[0] + 240, p[1] - 300), p); ripple(d, p[0], p[1], (lt - t_tap) / 0.45)
    if op > 0:
        opts = ["3 minutes", "5 minutes", "7 minutes", "9 minutes", "12 minutes", "15 minutes"]
        def draw(e):
            navbar(e, "Snooze Duration", "Back"); backchev(e)
            pos = rows(e, 126, [(o, "") for o in opts], 84, "5 minutes", max(ck, pulse(lt, t_tap + 0.5, 99) * 0.7))
            cy = pos["9 minutes"][1] if ck < 0.5 else pos["5 minutes"][1]; check(e, SW - 86, cy, AMBER)
            p = (330, pos["5 minutes"][1]); glide(e, lt, t_pick - 0.6, t_pick, (p[0] + 220, p[1] + 300), p, 0.3); ripple(e, p[0], p[1], (lt - t_pick) / 0.45)
            q = back((lt - t_pick - 0.3) / 0.3)
            if q > 0:                                                                      # snooze button counting its new time
                y0 = 646; rr(e, 150, y0 - 2, SW - 150, y0 + 92 * min(1, q), 46, fill=CORAL)
                if q > 0.6:
                    zz = (lt * 1.5) % 1
                    tx(e, SW / 2 - 20, y0 + 46, "Snooze: 5 minutes", ui(38, 700), INK, "mm")
                    tx(e, SW - 210 + 14 * zz, y0 + 40 - 18 * zz, "z", hd(30 + 14 * zz), A(INK, 1 - zz), "mm")
        d = page(st, op, draw)
def reg_snooze(T0, M, E, D):
    t_tap, t_pick = tm_snooze(M, E, D); SFX.extend([(T0 + t_tap, "tap"), (T0 + t_tap + 0.12, "slide"), (T0 + t_pick, "tap"), (T0 + t_pick + 0.3, "pop"), (T0 + t_pick + 0.6, "ding")])

# 1: Settings > Sounds & Haptics > Alarms and Timers > Match Ringtone Volume off > slider (iOS 27)
def tm_volume(M, E, D):
    return M[1] + (E[1] - M[1]) * 0.9, M[2] + 0.2, M[2] + (E[2] - M[2]) * 0.5
def slider(d, x0, x1, y, v, col):
    rr(d, x0, y - 6, x1, y + 6, 6, fill=GREY); rr(d, x0, y - 6, mix(x0, x1, v), y + 6, 6, fill=col); circ(d, mix(x0, x1, v), y, 24, fill=WHITE)
def demo_volume(st, lt, M, E, D):
    t_tog, d0, d1 = tm_volume(M, E, D); d = base(st); navbar(d, "Sounds & Haptics", "Settings"); backchev(d)
    v = 1 - eio((lt - t_tog) / 0.22); op = eio((lt - t_tog - 0.12) / 0.3); vol = mix(0.24, 0.93, eio((lt - d0) / (d1 - d0)))
    sect(d, 142, "RINGTONE AND ALERTS"); rr(d, 28, 166, SW - 28, 258, 26, fill=ROW); slider(d, 100, SW - 100, 212, 0.24, WHITE)
    sect(d, 306, "ALARMS AND TIMERS"); hh = 96 + 96 * op
    rr(d, 28, 330, SW - 28, 330 + hh, 26, fill=ROW)
    hip = pulse(lt, 0.4, t_tog + 0.3)
    if hip > 0.01: rr(d, 34, 335, SW - 34, 421, 20, fill=A(AMBER, 0.34 * hip), outline=A(AMBER, hip), width=4)
    tx(d, 64, 379, "Match Ringtone Volume", ui(36, 700), WHITE, "lm"); toggle(d, SW - 150, 378, v)
    if op > 0.5:
        d.line(box(64, 426, SW - 28, 426), fill=SEP, width=P(2)); slider(d, 100, SW - 100, 474, vol, AMBER)
        if lt < d0: rr(d, 40, 432, SW - 40, 518, 20, outline=A(AMBER, 0.5 + 0.5 * math.sin(lt * 9)), width=4)
    tg = (SW - 104, 378); glide(d, lt, t_tog - 0.8, t_tog, (tg[0] - 180, tg[1] + 300), tg, 0.25); ripple(d, tg[0], tg[1], (lt - t_tog) / 0.45)
    if d0 - 0.4 < lt < d1 + 0.4:
        a = cl((lt - d0 + 0.4) / 0.15) * (1 - cl((lt - d1 - 0.2) / 0.2)); finger(d, mix(100, SW - 100, vol), 474, 1.0 if lt >= d0 else 0.2, a)
    # two bells: small quiet ringtone, alarm bell that grows with the slider
    y = 606; tx(d, 190, 706, "Ringtone", ui(26, 500), SUB, "mm"); bell(d, 190, y, 0.62, (150, 150, 168))
    s2 = 0.62 + 0.42 * (vol - 0.24) / 0.69 * op; loud = cl((vol - 0.5) / 0.4) * op; sw = 9 * loud * math.sin(lt * 26)
    bx = 470; bell(d, bx, y - 6, s2, AMBER, sw)
    for k in range(3):
        a = loud * (0.4 + 0.6 * abs(math.sin(lt * 7 + k)));
        if a > 0.02:
            r = 86 + k * 26; d.arc(box(bx - r, y - r, bx + r, y + r), -40, 20, fill=A(AMBER, a), width=P(7)); d.arc(box(bx - r, y - r, bx + r, y + r), 160, 220, fill=A(AMBER, a), width=P(7))
    tx(d, bx, 706, "Alarm", ui(26, 700), lerp(SUB, AMBER, op), "mm")
    q = back((lt - d1 - 0.2) / 0.3)
    if q > 0:
        f = ui(30, 700); rr(d, 610, y - 38 * min(1, q) - 10, 852, y + 38 * min(1, q) - 10, 22, fill=AMBER)
        if q > 0.6: tx(d, 731, y - 9, "Its own level", f, INK, "mm")
def reg_volume(T0, M, E, D):
    t_tog, d0, d1 = tm_volume(M, E, D); SFX.extend([(T0 + t_tog, "switch"), (T0 + t_tog + 0.15, "pop")] + [(T0 + d0 + i * (d1 - d0) / 5, "tick") for i in range(6)] + [(T0 + d1 + 0.1, "bell")])

DEMOS = dict(stop=demo_stop, song=demo_song, next=demo_next, snooze=demo_snooze, volume=demo_volume)
REGS = dict(stop=reg_stop, song=reg_song, next=reg_next, snooze=reg_snooze, volume=reg_volume)
for sg in SEGS:
    if sg["kind"] == "item":
        if sg["it"]["n"] != 5: SFX.append((sg["t0"] + 0.0, "whoosh")); SFX.append((sg["t0"] + 0.3, "tick"))
        REGS[sg["it"]["kind"]](sg["t0"], sg["marks"], sg["ends"], sg["d"])
SFX.append((SEGS[-1]["t0"] + 0.0, "whoosh"))
for i in range(5): SFX.append((SEGS[-1]["t0"] + 0.75 + i * 0.1, "tick"))

def synth(kind):
    rng = np.random.default_rng({"tap": 1, "tick": 2, "pop": 3, "ding": 4, "slide": 5, "switch": 7, "bell": 8, "chime": 9, "whoosh": 10}[kind])
    if kind == "tap":
        n = int(0.06 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 980 * x) * np.exp(-x * 90) + rng.normal(0, 1, n) * np.exp(-x * 260) * 0.3) * 0.2
    if kind == "tick":                                                                     # woody clock tick
        n = int(0.05 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 2100 * x) * np.exp(-x * 160) + rng.normal(0, 1, n) * np.exp(-x * 500) * 0.3) * 0.12
    if kind == "pop":
        n = int(0.16 * SR); x = np.arange(n) / SR; f = 340 + 520 * np.exp(-x * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.3
    if kind == "ding":
        n = int(0.7 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1174.7 * x) + 0.5 * np.sin(2 * np.pi * 2349.3 * x) + 0.25 * np.sin(2 * np.pi * 3520 * x)) * np.exp(-x * 8) * 0.11
    if kind == "switch":
        n = int(0.09 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 620 * x) * np.exp(-x * 70) + rng.normal(0, 1, n) * np.exp(-x * 320) * 0.5) * 0.24
    if kind == "bell":                                                                     # twin-bell alarm rattle
        n = int(0.9 * SR); x = np.arange(n) / SR; trem = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * x))
        return (np.sin(2 * np.pi * 1760 * x) + 0.6 * np.sin(2 * np.pi * 2637 * x) + 0.3 * np.sin(2 * np.pi * 4186 * x)) * trem * np.minimum(1, x * 80) * np.exp(-x * 2.6) * 0.09
    if kind == "chime":
        n = int(0.8 * SR); out = np.zeros(n)
        for i, f in enumerate((587.3, 740.0, 880.0)):
            k = int(i * 0.1 * SR); x = np.arange(n - k) / SR; out[k:] += np.sin(2 * np.pi * f * x) * np.exp(-x * 7) * 0.1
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
# music: 88 bpm, D major (D - Bm - G - A). Music-box arpeggio in eighths, warm sine pad, tick-tock woodblock, soft kick.
BPM = 88; beat = 60 / BPM; mus = np.zeros(N + 4 * SR)
def add(tm, a):
    i0 = int(tm * SR)
    if i0 < N: mus[i0:i0 + len(a)] += a
xk = np.arange(int(0.25 * SR)) / SR; kick = np.sin(2 * np.pi * np.cumsum(44 + 60 * np.exp(-xk * 28)) / SR) * np.exp(-xk * 13)
xw = np.arange(int(0.06 * SR)) / SR
def wood(f): return np.sin(2 * np.pi * f * xw) * np.exp(-xw * 90)
CH = [[293.66, 369.99, 440.0, 587.33], [246.94, 293.66, 369.99, 493.88], [196.0, 246.94, 293.66, 392.0], [220.0, 277.18, 329.63, 440.0]]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
xa = np.arange(int(beat * 1.4 * SR)) / SR; xp = np.arange(int(beat * 4 * SR)) / SR
def mbox(f): return (np.sin(2 * np.pi * f * xa) + 0.35 * np.sin(2 * np.pi * f * 3.01 * xa) * np.exp(-xa * 14) + 0.2 * np.sin(2 * np.pi * f * 2 * xa)) * np.minimum(1, xa * 600) * np.exp(-xa * 5.5)
for bar in range(int(TOT / (beat * 4)) + 1):
    t0 = bar * beat * 4; c = bar % 4
    for b in range(4):
        if b % 2 == 0: add(t0 + b * beat, kick * 0.42)
        add(t0 + b * beat, wood(1400 if b % 2 == 0 else 1050) * 0.10)
    for i, k in enumerate(ARP): add(t0 + i * beat / 2, mbox(CH[c][k] * 2) * (0.105 if i % 2 == 0 else 0.075))
    pad = sum(np.sin(2 * np.pi * f * xp) for f in CH[c][:3]) * np.sin(np.pi * xp / xp[-1]) ** 0.6; add(t0, pad * 0.035)
    add(t0, np.sin(2 * np.pi * CH[c][0] / 2 * xp) * np.exp(-xp * 1.6) * np.minimum(1, xp * 100) * 0.16)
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
    u = y / P(H); _bd.line([(0, y), (P(W), y)], fill=lerp(NIGHT, PLUM, u / 0.6) if u < 0.6 else lerp(PLUM, CORAL, ((u - 0.6) / 0.4) ** 1.2))
BG = BG.convert("RGBA")
_rs = np.random.default_rng(7); STARS = [(float(_rs.uniform(20, 1060)), float(_rs.uniform(20, 1050)), float(_rs.uniform(2, 5)), float(_rs.uniform(0, 6))) for _ in range(46)]
def background(t):
    im = BG.copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sy = 2060 - 150 * eio(t / max(1, TOT))                                                 # the sun slowly comes up
    for k, a in ((560, 0.10), (480, 0.16), (400, 0.9)): circ(d, 540, sy, k, fill=A((255, 214, 130), a))
    for (x, y, r, ph) in STARS: circ(d, x, y, r, fill=A(CREAM, (0.25 + 0.5 * abs(math.sin(t * 1.3 + ph))) * (1 - y / 1300)))
    cx, cy, R = 900, 1120, 620; rot = t * 0.05                                             # giant faint clock ring
    for i in range(60):
        a = rot + i * math.pi / 30; r0 = R - (46 if i % 5 == 0 else 22)
        ln(d, [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + R * math.cos(a), cy + R * math.sin(a))], A(CREAM, 0.16 if i % 5 == 0 else 0.08), 7 if i % 5 == 0 else 4)
    im.alpha_composite(lay); return im

CAPX = 500
def captions(d, caps, lt, y=1400):
    for (c0, c1, chunk) in caps:
        if c0 <= lt < c1 + 0.04:
            s = chunk.upper(); fs = 92; f = hd(fs)
            while tw(s, f) > 820: fs -= 3; f = hd(fs)
            wv = tw(s, f); p = ease((lt - c0) / 0.12); x = CAPX - wv / 2; yy = y + 14 * (1 - p)
            words = s.split(" "); n = len(words); prog = (lt - c0) / max(0.01, c1 - c0)
            for i, w in enumerate(words):
                cur = i / n <= prog < (i + 1) / n or (i == n - 1 and prog >= 1)
                tx(d, x, yy - (8 if cur else 0), w, f, AMBER if cur else CREAM, "lm", stroke_width=P(9), stroke_fill=INK); x += tw(w + " ", f)
            return

def header(d, it, lt):
    s = "5 IPHONE ALARM TRICKS"; f = ui(34, 700); wv = tw(s, f)
    rr(d, 60, 58, 60 + wv + 48, 124, 33, fill=AMBER); tx(d, 84, 92, s, f, INK, "lm")
    for i in range(5):                                                                     # five little clock dots
        done = i < 5 - it["n"]; cur = i == 5 - it["n"]; x = 640 + i * 62; y = 91; v = 1.0 if done else (eio((lt - 0.2) / 0.25) if cur else 0.0)
        circ(d, x, y, 24, fill=lerp((70, 52, 110), CREAM if cur else AMBER, v)); tx(d, x, y + 1, str(5 - i), ui(26, 700), lerp((150, 130, 190), INK, v), "mm")
    # twin-bell alarm clock holding the number, under the stage on the left
    cx, cy, R = 170, 1058, 104; q = back(lt / 0.32) if lt < 0.32 else 1; jig = 10 * math.sin(lt * 40) * (1 - cl(lt / 0.6)); r = R * min(1.08, q)
    for sx in (-1, 1):
        bx_, by_ = cx + sx * 74 + jig, cy - 92; circ(d, bx_, by_, 34, fill=AMBER); circ(d, bx_ + sx * 12, by_ - 30, 9, fill=AMBER)
        ln(d, [(cx + sx * 60, cy + 84), (cx + sx * 84, cy + 116)], AMBER, 12)
    circ(d, cx + jig * 0.4, cy, r + 14, fill=INK); circ(d, cx + jig * 0.4, cy, r, fill=CREAM)
    for i in range(12):
        a = i * math.pi / 6; ln(d, [(cx + (r - 14) * math.cos(a), cy + (r - 14) * math.sin(a)), (cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a))], (150, 130, 150), 4)
    D = it["_d"]; d.arc(box(cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), -90, -90 + 360 * cl(lt / D), fill=AMBER, width=P(10))
    tx(d, cx + jig * 0.4, cy + 4, str(it["n"]), hd(132), INK, "mm")
    for i, line in enumerate(it["title"]):
        q = ease((lt - 0.06 - i * 0.08) / 0.3); ft = hd(78)
        while tw(line, ft) > 640: ft = hd(int(ft.size / S) - 3)
        tx(d, 306 + (1 - q) * 70, 1012 + i * 92, line, ft, A(CREAM if i == 0 else AMBER, q), "lm", stroke_width=P(5), stroke_fill=A(INK, q))
    # menu path chips, wrap to a second row when needed
    f = ui(29, 700); x = 60; y = 1212; n = len(it["path"])
    for i, ch in enumerate(it["path"]):
        wv = tw(ch, f) + 36; last = i == n - 1
        if x + wv > 944: x = 60; y += 72
        q = back((lt - 0.4 - i * 0.16) / 0.25)
        if q > 0:
            rr(d, x, y - 30 * min(1, q), x + wv, y + 30 * min(1, q), 30, fill=AMBER if last else A(INK, 0.72), outline=None if last else CREAM, width=0 if last else 3)
            if q > 0.6: tx(d, x + 18, y + 1, ch, f, INK if last else CREAM, "lm")
        x += wv + 8
        if not last:
            if q > 0.6 and x + 24 + tw(it["path"][i + 1], f) + 36 <= 944: chev(d, x + 2, y, 11, CREAM, 5)
            x += 24

RMASK = Image.new("L", (P(SW), P(SH)), 0); ImageDraw.Draw(RMASK).rounded_rectangle((0, 0, P(SW) - 1, P(SH) - 1), P(40), fill=255)
def stage_img(sg, lt):
    st = Image.new("RGB", (P(SW), P(SH)), SCR); DEMOS[sg["it"]["kind"]](st, lt, sg["marks"], sg["ends"], sg["d"]); return st
def frame(t):
    si = next((i for i, s in enumerate(SEGS) if s["t0"] <= t < s["t0"] + s["d"]), len(SEGS) - 1)
    sg = SEGS[si]; lt = t - sg["t0"]; D = sg["d"]; im = background(t)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if sg["kind"] == "item":
        it = sg["it"]; it["_d"] = D
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box(SX0 + 4, SY0 + 22, SX0 + SW - 4, SY0 + SH + 28), P(40), fill=(10, 0, 30, 200))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(16))))
        d = ImageDraw.Draw(L); rr(d, SX0, SY0, SX0 + SW, SY0 + SH, 40, fill=SCR)
        st = stage_img(sg, lt).convert("RGBA"); msk = RMASK
        wipe = it["n"] != 5 and lt < 0.45
        if wipe:                                                                           # clock-hand wipe
            ang = -90 + 360 * eio(lt / 0.45); pm = Image.new("L", RMASK.size, 0)
            ImageDraw.Draw(pm).pieslice((-P(SW), -P(SH), P(SW) * 2, P(SH) * 2), -90, ang, fill=255)
            from PIL import ImageChops
            msk = ImageChops.multiply(RMASK, pm)
        st.putalpha(msk); L.alpha_composite(st, (P(SX0), P(SY0))); d = ImageDraw.Draw(L)
        if wipe:
            a = math.radians(-90 + 360 * eio(lt / 0.45)); cx, cy = SX0 + SW / 2, SY0 + SH / 2
            ln(d, [(cx, cy), (cx + 420 * math.cos(a), cy + 420 * math.sin(a))], AMBER, 10); circ(d, cx, cy, 16, fill=AMBER)
        rr(d, SX0 - 4, SY0 - 4, SX0 + SW + 4, SY0 + SH + 4, 44, outline=CREAM, width=5)
        header(d, it, lt + (1.0 if it["n"] == 5 else 0))
        captions(d, sg["caps"], lt)
        tx(d, 60, 1506, "Illustration, not a real screen", ui(24, 500), A(CREAM, 0.75), "lm")
    else:
        for i, line in enumerate(("WHICH ONE", "DID YOU", "NOT KNOW?")):
            q = ease((lt - i * 0.1) / 0.3)
            tx(d, 500, 250 + i * 150 + (1 - q) * 50, line, hd(128), A(AMBER if i == 2 else CREAM, q), "mm", stroke_width=P(6), stroke_fill=A(INK, q))
        for i in range(5):                                                                 # five small clocks tick on
            tk = 0.75 + i * 0.1; v = eio((lt - tk) / 0.2); x = 180 + i * 160; y = 760
            circ(d, x, y, 62, fill=INK); circ(d, x, y, 54, fill=lerp((70, 52, 110), CREAM, v)); tx(d, x, y + 2, str(5 - i), hd(62), lerp((150, 130, 190), INK, v), "mm")
        q = back((lt - 0.5) / 0.3)
        if q > 0:
            rr(d, 500 - 320, 880, 500 + 320, 880 + 110 * min(1, q), 55, fill=AMBER)
            if q > 0.6: tx(d, 500, 936, "COMMENT BELOW", hd(54), INK, "mm")
        q = ease((lt - 0.35) / 0.35)
        if q > 0:                                                                          # the link on a cream bedside card
            y0 = 1080 + (1 - q) * 40
            rr(d, 62, y0, 938, y0 + 330, 36, fill=A(INK, 0.92 * q), outline=A(AMBER, q), width=6)
            bell(d, 846, y0 + 74, 0.6, A(AMBER, q), 6 * math.sin(lt * 9))
            tx(d, 104, y0 + 78, "Full guide:", hd(60), A(AMBER, q), "lm")
            u1, u2 = URL.split("/", 1); f = ui(54, 700)
            while max(tw(u1, f), tw("/" + u2, f)) > 780: f = ui(int(f.size / S) - 1, 700)
            tx(d, 104, y0 + 176, u1, f, A(CREAM, q), "lm"); tx(d, 104, y0 + 256, "/" + u2, f, A(CREAM, q), "lm")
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
