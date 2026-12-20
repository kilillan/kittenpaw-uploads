"""Maintenance blueprint theme (ACE COMBAT 8: WINGS OF THEVE, PC: "Error 01" crash). English.
Usage: blueprint_make.py
Look: LIGHT, like a ground-crew maintenance sheet on drafting paper: cool off-white with a pale blue grid that drifts,
faint compass arcs, navy ink for type, orange highlighter for the item to change, a red rubber stamp for the error and
green only for 'done'. Archivo Black for headings, Anonymous Pro (typewriter mono) for the work-order rows, DM Sans
for notes. (Deliberately the opposite of the dark night-runway look of the Japanese video made in the same run, and
of the cockpit HUD look used for the earlier Ace Combat 8 video.)
Layout: a WORK ORDER. TOP-LEFT the red stamp with the exact error text for the whole video. TOP-RIGHT four index tabs
(current tab raised). CENTRE a full-width sheet: 'FIX n' and title, then three rows with tick boxes; each row WIPES in
left to right and its box gets a tick; the row to change gets an orange HIGHLIGHTER stroke drawn across it. RIGHT a
vertical memory gauge (RAM + virtual memory blocks) that fills one block per step. FOOT: the reason note.
Motion: drifting grid, wipe-in rows, highlighter stroke, ticks drawing, gauge blocks filling, stamp wobble on entry.
Music: soft electric-piano chords with a light shaker.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ace_combat_8_error_01_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ab(s): return font(GF + "/archivoblack/ArchivoBlack-Regular.ttf", s)
def ty(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)
def dm(s): return font(GF + "/dmsans/DMSans[opsz,wght].ttf", s, 600)

W, H = 1920, 1080
PAPER = (236, 241, 248); GRID = (168, 196, 232); INK = (18, 38, 88); ORANGE = (255, 158, 36); RED = (208, 36, 44)
GREEN = (22, 150, 92); SHEET = (252, 253, 255); MUTE = (104, 122, 160)
ERR = "ERROR 01"
VOICE, SPEED = "af_heart", 1.22
STEPS = [
    dict(tab="ASYNC", title="TURN OFF ASYNC COMPUTE", lines=["In game: open the SYSTEM menu", "Async Compute  ->  OFF", "Greyed out = your GPU does not use it"], key=1,
         why="Official notice: setting it to OFF may improve crashes (added in Ver. 1.01.002).",
         say="Ace Combat 8 crashing with error zero one on P C? Fix one. Open the System menu in the game and switch Async Compute to off. Bandai Namco added that switch in an update, and says turning it off may stop the crashes."),
    dict(tab="MEMORY", title="RAISE VIRTUAL MEMORY", lines=["Advanced system settings > Performance", "Virtual memory > Change > Custom size", "16 GB RAM: 32 GB+   32 GB RAM: 16 GB+"], key=2,
         why="Official numbers. More total memory means fewer memory crashes. A temporary workaround.",
         say="Fix two. Give Windows more virtual memory. The official numbers: with sixteen gigabytes of RAM, set thirty two or more. With thirty two gigabytes of RAM, set sixteen or more. More total memory means fewer memory crashes."),
    dict(tab="UPDATE", title="UPDATE GAME AND WINDOWS", lines=["Steam: game on Ver. 1.02.000 or newer", "Settings > Windows Update", "On 23H2 or older? Install the latest"], key=2,
         why="1.02.000 cut memory use. The December notice says older Windows may crash more.",
         say="Fix three. Update both sides. Let Steam bring the game to version one point oh two, which lowered its memory use. Then run Windows Update: the December notice says players on twenty three H two or older may see fewer crashes."),
    dict(tab="DRIVER", title="DRIVER AND FREE SPACE", lines=["Install the driver the game recommends", "RAM + free SSD space = 48 GB or more", "Game installed on an SSD"], key=1,
         why="From the official troubleshooting guide. Follow the driver warning shown at launch.",
         say="Fix four. If a driver warning appears at launch, install the version it recommends. Then check your space: your RAM plus the free space on the game's S S D should add up to at least forty eight gigabytes."),
]
OUTRO = "No single switch is confirmed to end error zero one, so work down the list. Every step is on the blog below. Which one helped? Comment the number."

rng = np.random.default_rng(101)
def _paper():
    a = np.zeros((H + 120, W + 120, 3), "float32") + np.array(PAPER, "float32")
    a += rng.normal(0, 1.4, a.shape)
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for x in range(0, W + 120, 30): d.line([(x, 0), (x, H + 120)], fill=GRID if x % 120 == 0 else (212, 226, 244), width=2 if x % 120 == 0 else 1)
    for y in range(0, H + 120, 30): d.line([(0, y), (W + 120, y)], fill=GRID if y % 120 == 0 else (212, 226, 244), width=2 if y % 120 == 0 else 1)
    return im
PAPER_IM = _paper()

def backdrop(tg):
    ox = int(tg * 9) % 120; oy = int(tg * 5) % 120
    im = PAPER_IM.crop((ox, oy, ox + W, oy + H)).copy(); d = ImageDraw.Draw(im)
    a = tg * 6
    for r, c in ((520, (190, 208, 236)), (700, (204, 218, 240))):
        d.arc((1500 - r, 980 - r, 1500 + r, 980 + r), 180 + a % 40, 290 + a % 40, fill=c, width=3)
    for k in range(12):
        an_ = math.radians(180 + k * 10 + (a % 10)); r0, r1 = 700, 724
        d.line([(1500 + r0 * math.cos(an_), 980 + r0 * math.sin(an_)), (1500 + r1 * math.cos(an_), 980 + r1 * math.sin(an_))], fill=(190, 208, 236), width=3)
    return im

def stamp(im, t_in, fixed=False):
    col = GREEN if fixed else RED
    S = Image.new("RGBA", (620, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle((6, 6, 613, 243), 18, outline=col + (255,), width=9)
    d.rounded_rectangle((24, 24, 595, 225), 10, outline=col + (255,), width=3)
    d.text((310, 62), "CHECKLIST DONE" if fixed else "ACE COMBAT 8  ·  PC CRASH", font=ty(32), fill=col + (255,), anchor="mm")
    d.text((310, 148), ERR, font=fit(ERR, ab, 112, 540), fill=col + (255,), anchor="mm")
    p = back(min(1, t_in / 0.35)) if t_in < 0.35 else 1.0
    ang = -5 + (1 - p) * 10
    S = S.rotate(ang, resample=Image.BICUBIC, expand=True)
    im.paste(S, (50, 26), S)

TX0 = 760
def tabs(im, idx, all_done=False):
    d = ImageDraw.Draw(im); wd = 262; gap = 12
    for k in range(4):
        x0 = TX0 + k * (wd + gap); cur = k == idx and not all_done; done = k < idx or all_done
        y0 = 150 if cur else 176
        d.rounded_rectangle((x0, y0, x0 + wd, 300), 16, fill=INK if cur else SHEET, outline=INK, width=4)
        tc = SHEET if cur else (GREEN if done else MUTE)
        d.text((x0 + 22, y0 + 44), str(k + 1), font=ab(46), fill=ORANGE if cur else tc, anchor="lm")
        d.text((x0 + 66, y0 + 46), STEPS[k]["tab"], font=ty(36), fill=tc, anchor="lm")
        if done: check(d, x0 + wd - 34, y0 + 46, 22, 1, GREEN, 6)

SX0, SY0, SX1, SY1 = 60, 262, 1560, 1030
def sheet(im):
    sh = Image.new("RGBA", (SX1 - SX0 + 40, SY1 - SY0 + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 26, SX1 - SX0 + 14, SY1 - SY0 + 26), 18, fill=(20, 40, 90, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); im.paste(sh, (SX0 - 14, SY0 - 10), sh)
    d = ImageDraw.Draw(im); d.rounded_rectangle((SX0, SY0, SX1, SY1), 18, fill=SHEET, outline=INK, width=5)

GX0, GX1 = 1620, 1860
def gauge(im, idx, t, all_done=False):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((GX0, 340, GX1, 1030), 18, fill=SHEET, outline=INK, width=5)
    d.text(((GX0 + GX1) // 2, 380), "FIXES", font=ab(40), fill=INK, anchor="mm")
    d.text(((GX0 + GX1) // 2, 422), "APPLIED", font=ty(30), fill=MUTE, anchor="mm")
    for k in range(4):
        y1 = 990 - k * 132; y0 = y1 - 116
        done = k < idx or all_done; cur = k == idx and not all_done
        d.rounded_rectangle((GX0 + 30, y0, GX1 - 30, y1), 12, outline=INK, width=4, fill=GREEN if done else SHEET)
        if cur:
            p = min(1.0, max(0.0, t / 6.0)); fh = int((y1 - y0 - 8) * p)
            if fh > 4: d.rounded_rectangle((GX0 + 34, y1 - 4 - fh, GX1 - 34, y1 - 4), 8, fill=ORANGE)
        d.text(((GX0 + GX1) // 2, (y0 + y1) // 2), str(k + 1), font=ab(60), fill=SHEET if done else INK, anchor="mm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); tabs(im, i); sheet(im); gauge(im, i, t)
        d = ImageDraw.Draw(im)
        p = 1.0 if i == 0 else ease(t / 0.45)
        d.rounded_rectangle((SX0 + 40, SY0 + 70, SX0 + 250, SY0 + 150), 10, fill=INK)
        d.text((SX0 + 145, SY0 + 108), f"FIX {i + 1}/4", font=ab(46), fill=SHEET, anchor="mm")
        f = fit(s["title"], ab, 78, SX1 - SX0 - 330)
        d.text((SX0 + 280, SY0 + 110), s["title"], font=f, fill=tuple(int(SHEET[k] + (INK[k] - SHEET[k]) * p) for k in range(3)), anchor="lm")
        d.line([(SX0 + 40, SY0 + 186), (SX1 - 40, SY0 + 186)], fill=INK, width=4)
        n = len(s["lines"]); span = max(2.4, dur - 3.4)
        for j, ln in enumerate(s["lines"]):
            t0 = (0.3 if i else 0.0) + j * span / n * 0.78
            el = t - t0
            if i == 0 and j == 0: el = 9
            if el <= 0: continue
            q = ease(el / 0.55); key = j == s["key"]
            y = SY0 + 280 + j * 128; x = SX0 + 150
            f = fit(ln, ty, 56, SX1 - SX0 - 230); wtxt = tl(ln, f)
            d.rounded_rectangle((SX0 + 50, y - 34, SX0 + 118, y + 34), 8, outline=INK, width=5, fill=SHEET)
            check(d, SX0 + 86, y, 40, ease((el - 0.5) / 0.35), GREEN, 9)
            if key:
                hp = ease((el - 0.6) / 0.6)
                if hp > 0: d.rounded_rectangle((x - 14, y - 40, x - 14 + (wtxt + 28) * hp, y + 40), 12, fill=ORANGE)
            row = Image.new("RGBA", (int(wtxt) + 20, 90), (0, 0, 0, 0)); ImageDraw.Draw(row).text((0, 45), ln, font=f, fill=INK + (255,), anchor="lm")
            cw = max(1, int((wtxt + 20) * q)); rc = row.crop((0, 0, cw, 90)); im.paste(rc, (x, y - 47), rc)
            d = ImageDraw.Draw(im)
        pw = ease((t - ((0.3 if i else 0.0) + span * 0.86)) / 0.6)
        if pw > 0:
            fw, wl = wrap(s["why"], dm, 38, SX1 - SX0 - 250, lines=2)
            d.text((SX0 + 50, SY1 - 84), "WHY", font=ab(40), fill=tuple(int(SHEET[k] + (RED[k] - SHEET[k]) * pw) for k in range(3)), anchor="lm")
            for qn, l in enumerate(wl):
                d.text((SX0 + 190, SY1 - 84 + qn * 46 - (23 if len(wl) > 1 else 0)), l, font=fw, fill=tuple(int(SHEET[k] + (INK[k] - SHEET[k]) * pw) for k in range(3)), anchor="lm")
        stamp(im, 9 if i else 9)
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); tabs(im, 4, True); sheet(im); gauge(im, 4, t, True); d = ImageDraw.Draw(im)
    d.rounded_rectangle((SX0 + 40, SY0 + 70, SX0 + 250, SY0 + 150), 10, fill=INK); d.text((SX0 + 145, SY0 + 108), "RECAP", font=ab(46), fill=SHEET, anchor="mm")
    d.text((SX0 + 280, SY0 + 110), "WHICH FIX HELPED?", font=ab(78), fill=INK, anchor="lm")
    d.line([(SX0 + 40, SY0 + 186), (SX1 - 40, SY0 + 186)], fill=INK, width=4)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = SY0 + 262 + k * 104
        d.rounded_rectangle((SX0 + 50, y - 32, SX0 + 114, y + 32), 8, outline=INK, width=5)
        check(d, SX0 + 84, y, 38, ease((t - 0.45 - k * 0.3) / 0.35), GREEN, 9)
        d.text((SX0 + 150, y), f"{k + 1}  {s['title'].title()}", font=ty(56), fill=tuple(int(SHEET[q] + (INK[q] - SHEET[q]) * p) for q in range(3)), anchor="lm")
    p = ease((t - 1.6) / 0.6)
    if p > 0: d.text((SX0 + 50, SY1 - 70), "Comment the number  ·  full guide on the blog", font=dm(40), fill=tuple(int(SHEET[k] + (RED[k] - SHEET[k]) * p) for k in range(3)), anchor="lm")
    stamp(im, t - 0.8 if t > 0.8 else 9, t > 0.8)
    return im

def bed_epiano(tt):
    chords = ((174.61, 220.0, 261.63, 329.63), (146.83, 174.61, 220.0, 293.66), (196.0, 246.94, 293.66, 349.23), (130.81, 164.81, 196.0, 246.94))
    bar = 3.6; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    out = np.zeros_like(tt)
    for j in range(4):
        f = np.array([c[j] for c in chords])[idx]
        hit = (ph - j * 0.09) % bar
        out += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-hit * 4)) * np.exp(-hit * 0.9) * 0.3
    sh = tt % 0.45; r = np.random.default_rng(7).normal(0, 1, len(tt))
    shaker = r * np.exp(-sh * 40) * 0.12
    return out + shaker

def thumb(path):
    im = backdrop(2.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 150, 1220, 470), 24, outline=RED, width=14)
    d.text((640, 310), ERR, font=fit(ERR, ab, 240, 1100), fill=RED, anchor="mm")
    d.rounded_rectangle((60, 40, 520, 116), 10, fill=INK); d.text((290, 78), "ACE COMBAT 8 · PC", font=ty(40), fill=SHEET, anchor="mm")
    d.rounded_rectangle((60, 520, 620, 680), 16, fill=ORANGE); d.text((340, 600), "4 FIXES", font=ab(110), fill=INK, anchor="mm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_epiano, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
