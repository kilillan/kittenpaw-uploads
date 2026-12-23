"""Stone wall and steam theme (Attack on Titan 3 on PC: game not launching, spinning wheel then closes). English.
Usage: stonewall_make.py [frames]
Look: a huge dark wall of fitted stone blocks at dusk, lit from below by a warm lantern glow, with pale steam plumes
rising slowly across it. Slate and iron greys, bone-white text, lantern amber for the thing to act on, rust red only for
the symptom, moss green only for 'done'. Bitter (slab serif, extra bold) for titles and numerals, Fira Sans for rows.
No logos, characters, emblems or game art.
Layout: LEFT a vertical RAIL of four stone blocks with the fix numerals: the current block is lit amber and slightly
larger, finished blocks get a drawn moss tick. TOP of the stage: an iron plate that keeps the symptom on screen for the
whole video, with a loading wheel that keeps spinning beside it. CENTRE: the fix title, then three BREADCRUMB lines that
are typed out letter by letter with a block cursor; the key line then ZOOMS a little and gets an amber bracket that
breathes. FOOT: the reason line rises in on a thin iron strip.
Motion: rising steam, flickering lantern glow, spinning wheel, typewriter, zoom on the key line, drawn ticks.
Music: slow minor pad (four chords) with a soft low drum at the start of each bar.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "aot3_not_launching_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
BIT = GF + "/bitter/Bitter[wght].ttf"; FIRA = GF + "/firasans/"
def slab(s): return font(BIT, s, 800)
def fb(s): return font(FIRA + "FiraSans-Bold.ttf", s)
def fm(s): return font(FIRA + "FiraSans-Medium.ttf", s)

DARK = (22, 25, 30); STONE = (58, 63, 72); BONE = (236, 230, 216); AMBER = (246, 176, 64); RUST = (206, 74, 52)
MOSS = (120, 180, 96); IRON = (40, 44, 52); DIM = (150, 154, 162)

SYM = "NOT LAUNCHING"; SYM2 = "spinning wheel or black screen, then it closes"
VOICE, SPEED = "af_heart", 1.09
STEPS = [
    dict(title="Let the first launch finish", key=1,
         rows=["First launch builds a large shader cache", "Black screen or wheel: wait 10 to 20 minutes", "Task Manager shows CPU in use = still working"],
         why="Why: the game is busy, not frozen, while that cache is built.",
         say="Attack on Titan 3 not launching on PC? Start by giving it time. The first launch builds a large shader cache, "
             "so a black screen or a spinning wheel can sit there for ten to twenty minutes. If Task Manager shows the game using the processor, leave it running."),
    dict(title="Update to Ver01.04.00, then verify", key=2,
         rows=["Steam \u203a Library \u203a right-click the game", "Properties \u203a Installed Files", "Verify integrity of game files"],
         why="Why: the December 22 Steam update lists improved stability.",
         say="Next, let Steam install version one point oh four, from December twenty second, which lists improved stability. "
             "Then right-click the game, open Properties, Installed Files, and pick Verify integrity of game files."),
    dict(title="One screen, no overlay", key=0,
         rows=["Windows + P \u203a PC screen only", "Properties \u203a General \u203a Steam Overlay off", "Close other overlays and monitoring tools"],
         why="Why: players report startup closes with a second monitor or overlays.",
         say="Still closing at startup? Players with a second monitor report exactly that. Press Windows plus P, choose PC screen only, "
             "and switch off the Steam Overlay under Properties, General."),
    dict(title="Check the listed minimum", key=2,
         rows=["Windows 11 64-bit, DirectX 12", "16 GB RAM, graphics card with 6 GB or more", "Installed on an SSD with 125 GB free"],
         why="Tip: black screen only in cutscenes? Install VP9 Video Extensions.",
         say="Last, compare your PC with the listed minimum: Windows eleven, DirectX twelve, sixteen gigabytes of memory, a six gigabyte graphics card, "
             "and an S S D. And if only the cutscenes stay black, install V P nine Video Extensions from the Microsoft Store."),
]
OUTRO = dict(say="Which fix worked for you? Comment below.")

W, H = 1920, 1080

def wall():
    rng = np.random.default_rng(5)
    im = Image.new("RGB", (W + 160, H + 120), DARK); d = ImageDraw.Draw(im)
    y = -20; row = 0
    while y < H + 120:
        h = int(rng.uniform(86, 128)); x = -int(rng.uniform(0, 200))
        while x < W + 160:
            w = int(rng.uniform(170, 330))
            v = rng.uniform(-9, 9); c = tuple(int(max(0, STONE[j] * 0.62 + v)) for j in range(3))
            d.rectangle((x + 3, y + 3, x + w - 3, y + h - 3), fill=c)
            d.line((x + 3, y + 4, x + w - 3, y + 4), fill=tuple(min(255, k + 16) for k in c), width=2)
            x += w
        y += h; row += 1
    arr = np.asarray(im).astype(np.float32)
    arr += rng.normal(0, 4, arr.shape[:2])[..., None]
    yy = np.linspace(0, 1, arr.shape[0])[:, None, None]
    glow = np.array((70, 38, 8), np.float32) * (yy ** 2.2)
    arr = arr * (0.55 + 0.5 * yy) + glow
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = wall()
_r = np.random.default_rng(9)
PLUMES = [(_r.uniform(350, W), _r.uniform(0, 1), _r.uniform(120, 260), _r.uniform(0.018, 0.04), _r.uniform(0, 6.28)) for _ in range(9)]

def backdrop(tg):
    f = min(1.0, tg / max(1.0, STATE.get("total", 55)))
    im = pan(BG, W, H, f, zoom=0.05, dx=0.5, dy=0.4)
    ov = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for x, ph, r, sp, wob in PLUMES:
        u = (ph + tg * sp) % 1.0
        y = H + 150 - u * (H + 450); xx = x + 70 * math.sin(u * 5 + wob)
        rr = r * (0.6 + 0.9 * u); a = int(34 * math.sin(u * math.pi))
        d.ellipse(((xx - rr) / 4, (y - rr * 1.2) / 4, (xx + rr) / 4, (y + rr * 1.2) / 4), fill=(225, 228, 236, a))
    ov = ov.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    im.paste(ov, (0, 0), ov)
    fl = 0.5 + 0.5 * math.sin(tg * 2.3) * math.sin(tg * 0.9)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rectangle((0, H - 90, W, H), fill=(246, 150, 40, int(16 + 10 * fl)))
    im.paste(g, (0, 0), g)
    return im

def rail(d, i, t, D, tg, final=False):
    for k in range(4):
        cur = k == i and not final
        done = k < i or final or (cur and t > D * 0.86)
        s = 196 if cur else 168
        cx, cy = 178, 208 + k * 216
        d.rectangle((cx - s / 2 + 6, cy - s / 2 + 8, cx + s / 2 + 6, cy + s / 2 + 8), fill=(10, 11, 14))
        d.rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), fill=AMBER if cur else STONE)
        d.rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy - s / 2 + 6), fill=(255, 214, 130) if cur else (84, 90, 100))
        d.text((cx, cy - 4), str(k + 1), font=slab(118 if cur else 92), fill=DARK if cur else (DIM if not done else (98, 104, 112)), anchor="mm")
        if done:
            p = 1.0 if (k < i or final) else (t - D * 0.86) / 0.4
            check(d, cx + 4, cy + 4, 92, p, MOSS, w=16)

def plate(d, tg, ok=False):
    x0, y0, x1, y1 = 330, 70, 1860, 214
    d.rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), fill=(8, 9, 12))
    d.rectangle((x0, y0, x1, y1), fill=IRON, outline=(86, 92, 104), width=4)
    for bx, by in ((x0 + 20, y0 + 20), (x1 - 20, y0 + 20), (x0 + 20, y1 - 20), (x1 - 20, y1 - 20)):
        d.ellipse((bx - 7, by - 7, bx + 7, by + 7), fill=(104, 110, 122))
    cx, cy = x0 + 104, (y0 + y1) / 2
    if ok:
        d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), outline=MOSS, width=9); check(d, cx, cy, 50, 1, MOSS, w=10)
    else:
        for k in range(10):
            a = tg * 5.0 + k * 0.628; al = (k + 1) / 10
            c = tuple(int(RUST[j] * al + IRON[j] * (1 - al)) for j in range(3))
            x, y = cx + 38 * math.cos(a), cy + 38 * math.sin(a)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c)
    d.text((x0 + 190, cy - 30), "ATTACK ON TITAN 3  \u00b7  PC (STEAM)", font=fb(34), fill=DIM, anchor="lm")
    if ok:
        d.text((x0 + 190, cy + 24), "LAUNCH CHECKLIST DONE", font=slab(60), fill=MOSS, anchor="lm")
    else:
        d.text((x0 + 190, cy + 24), SYM, font=slab(64), fill=RUST, anchor="lm")
        sx = x0 + 190 + tl(SYM, slab(64)) + 30
        d.text((sx, cy + 30), SYM2, font=fit(SYM2, fm, 38, x1 - 44 - sx), fill=BONE, anchor="lm")

def crumbs(im, s, t, tg, first):
    d = ImageDraw.Draw(im, "RGBA")
    t0 = -30 if first else 0.7
    cps = 34.0; acc = t0
    for k, r in enumerate(s["rows"]):
        key = k == s["key"]
        n = int(max(0, (t - acc) * cps)); dur = len(r) / cps
        shown = r[:n]
        y = 516 + k * 132
        if n > 0:
            zt = (t - acc - dur - 0.25) / 0.5 if not first else 1.0
            z = 1.0 + (0.14 * ease(zt) if key else 0)
            size = int(60 * z)
            f = fit(r, fb, size, 1430)
            col = AMBER if key and zt > 0 else BONE
            d.text((372, y), shown, font=f, fill=col, anchor="lm")
            if n < len(r):
                cx = 372 + tl(shown, f) + 6
                d.rectangle((cx, y - 30, cx + 22, y + 30), fill=AMBER)
            elif key and zt > 0:
                p = ease(zt); wv = tl(r, f); g = 6 + 5 * math.sin(tg * 3.4)
                xa, xb = 372 - 26 - g, 372 + wv + 26 + g
                ya, yb = y - 54 - g, y + 54 + g; L = 46 * p
                for (px, py, sx, sy) in ((xa, ya, 1, 1), (xb, ya, -1, 1), (xa, yb, 1, -1), (xb, yb, -1, -1)):
                    d.line((px, py, px + sx * L, py), fill=AMBER, width=7); d.line((px, py, px, py + sy * L), fill=AMBER, width=7)
            d.rectangle((346, y - 6, 356, y + 6), fill=AMBER if key else (110, 116, 126))
        acc += dur + 0.35
    return acc

def strip(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im, "RGBA")
    y = 968 + int(30 * (1 - p))
    d.rectangle((330, y - 40, 1860, y + 40), fill=IRON + (int(235 * p),))
    d.rectangle((330, y - 40, 342, y + 40), fill=AMBER + (int(255 * p),))
    d.text((372, y - 2), txt, font=fit(txt, fm, 40, 1450), fill=BONE + (int(255 * p),), anchor="lm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im)
    first = i == 0
    rail(d, i, t, D, tg); plate(d, tg)
    q = 1.0 if first else ease(t / 0.45)
    d.text((372, 300), f"FIX {i + 1} OF 4", font=fb(36), fill=AMBER, anchor="lm")
    f = fit(s["title"], slab, 88, 1460)
    col = tuple(int(BONE[j] * q) for j in range(3)) if q < 1 else BONE
    d.text((372 - int(40 * (1 - q)), 372), s["title"], font=f, fill=col, anchor="lm")
    end = crumbs(im, s, t, tg, first)
    strip(im, s["why"], t, max(1.2 if first else end + 0.9, D * 0.6))
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im)
    rail(d, 4, t, D, tg, final=True); plate(d, tg, ok=t > 0.6)
    d.text((372, 300), "TRY THEM IN THIS ORDER", font=fb(36), fill=AMBER, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.1 - k * 0.22) / 0.35)
        if p <= 0: continue
        y = 208 + k * 216 + 60
        if k == 0: y = 400
        else: y = 400 + k * 150
        c = tuple(int(BONE[j] * p) for j in range(3))
        d.text((372 + int(40 * (1 - p)), y), f"{k + 1}.  {s['title']}", font=fit(s["title"], slab, 64, 1300), fill=c, anchor="lm")
    return im

def bed_wall(tt):
    chords = ((110.0, 130.81, 164.81), (87.31, 130.81, 174.61), (130.81, 164.81, 196.0), (98.0, 146.83, 196.0))
    bar = 3.6; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    pad = np.zeros_like(tt)
    for j in range(3):
        f = np.array([c[j] for c in chords])[idx]
        pad += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.6) + 0.12 * np.sin(2 * np.pi * 3 * f * tt)) * 0.22
    swell = 0.55 + 0.45 * np.sin(np.pi * ph / bar) ** 2
    drum = np.sin(2 * np.pi * (46 + 50 * np.exp(-ph * 22)) * ph) * np.exp(-ph * 4.5)
    hi = np.sin(2 * np.pi * np.array((659.25, 698.46, 783.99, 587.33))[idx] * tt) * np.exp(-((tt % 1.8)) * 2.2) * 0.08
    return pad * swell + drum * 0.5 + hi

def thumb(path):
    STATE["total"] = 55
    im = backdrop(8.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rectangle((50, 44, 470, 112), fill=AMBER); d.text((260, 78), "ATTACK ON TITAN 3", font=fb(36), fill=DARK, anchor="mm")
    d.text((50, 240), "NOT", font=slab(170), fill=BONE, anchor="lm")
    d.text((50, 410), "LAUNCHING", font=slab(170), fill=RUST, anchor="lm")
    d.rectangle((50, 540, 560, 640), fill=IRON, outline=AMBER, width=5); d.text((305, 588), "4 FIXES  \u00b7  PC", font=slab(60), fill=AMBER, anchor="mm")
    im.save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 55
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 2.6, 13, 18.0)),
                       ("c", step_draw(2, STEPS[2], 9.5, 12, 38.0)), ("d", outro_draw(2.5, 4, 56.0))):
            im.save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_wall, -30)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
