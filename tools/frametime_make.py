"""Frame-time monitor theme (Path of Exile 2 on PC: lag, stuttering and FPS drops in 1.0). English.
Usage: frametime_make.py [frames|voice]
Look: a performance overlay at night. Near-black slate with a faint teal measurement grid, and a live FRAME TIME graph
that scrolls across the lower third for the whole video. The graph starts full of tall red spikes and gets calmer each
time a fix is finished, ending as a flat green line. Anton for headlines and numerals, Anonymous Pro for the typed menu
paths, Fira Sans for the reason line. Amber ONLY for the thing to click, red ONLY for the symptom and spikes, green for
smooth / done. No logos, characters or game art.
Layout: TOP LEFT a plate that keeps the symptom ("LAG / STUTTER") on screen with a blinking record dot. TOP RIGHT the
fix counter. Under it a full-width fix title that wipes in from the left. CENTRE: the menu path, typed out row by row
with a block cursor; the key row then gets an amber box that breathes. Under the rows the reason line fades up.
BOTTOM: the frame-time graph with a millisecond readout and four markers that get ticked.
Motion: scrolling graph, drifting grid, typewriter rows, breathing key box, title wipe, drawn ticks, blinking dot.
Music: slow D minor pulse: soft square-ish arpeggio over a low pad, no drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "poe2_lag_fix_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)
def fb(s): return font(GF + "/firasans/FiraSans-Bold.ttf", s)
def fm(s): return font(GF + "/firasans/FiraSans-Medium.ttf", s)

W, H = 1920, 1080
BG0 = (9, 13, 17); BG1 = (16, 24, 30); GRID = (60, 130, 140); TEXT = (232, 242, 240); DIM = (120, 150, 152)
AMBER = (255, 178, 36); RED = (255, 84, 72); GREEN = (72, 232, 150); INK = (8, 12, 14)
VOICE, SPEED = "af_heart", 1.2

STEPS = [
    dict(short="Renderer", title="SWITCH THE RENDERER", key=2,
         rows=["Options", "Graphics", "Renderer:  DirectX 12  <->  Vulkan", "Restart the game"],
         why="One of the two almost always runs smoother on your graphics card.",
         say="Path of Exile 2 lagging or stuttering on PC? Switch the renderer first. Open Options, Graphics, Renderer, and change "
             "DirectX 12 to Vulkan, or the other way around if you already use Vulkan. Then restart the game. "
             "One of the two almost always runs smoother on your graphics card."),
    dict(short="Shader cache", title="CLEAR THE SHADER CACHE", key=2,
         rows=["Close the game", "Win + R   %appdata%\\Path of Exile 2", "Delete folders starting with  ShaderCache", "Launch and play a few minutes"],
         why="The game rebuilds the cache, so the first minutes are rough, then it settles.",
         say="Second, clear the shader cache. Close the game, press Windows and R, and type percent app data percent, backslash, Path of Exile 2. "
             "Delete every folder whose name starts with Shader Cache. The game rebuilds them, so expect a few rough minutes before the hitching settles."),
    dict(short="Fast GPU", title="FORCE THE FAST GRAPHICS CARD", key=3,
         rows=["Settings > System > Display", "Graphics", "Add desktop app: the Path of Exile 2 .exe", "Options > High performance"],
         why="Laptops often run the game on the weak built-in chip without this.",
         say="Third, make Windows use your fast graphics card. Open Settings, System, Display, Graphics, add the Path of Exile 2 app, "
             "then Options, High performance. Laptops often use the weak built-in chip without this."),
    dict(short="Overlays off", title="SHUT DOWN OVERLAYS", key=2,
         rows=["Quit MSI Afterburner and RivaTuner", "Steam: right-click the game > Properties", "General: Steam Overlay  OFF", "Restart the game"],
         why="Monitoring tools hook into every frame and add spikes of their own.",
         say="Last, shut down overlays. Quit MSI Afterburner and RivaTuner. In Steam, right-click the game, choose Properties, "
             "and turn off the Steam Overlay. Monitoring tools hook into every frame, and that adds spikes of their own."),
]
OUTRO = "After a hotfix, fully restart the client so the patch applies. Which fix smoothed it out for you? Tell me in the comments."
SEV = [1.0, 0.68, 0.42, 0.22, 0.03]

def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

rng = np.random.default_rng(1231)
def _base():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    q = np.clip(((x - 0.3) ** 2 + (y - 0.35) ** 2) * 1.5, 0, 1)[..., None]
    arr = np.array(BG1, float) + (np.array(BG0, float) - np.array(BG1, float)) * q + rng.normal(0, 1.2, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()
NOISE = rng.normal(0, 1, 4096); SPK = rng.random(4096)

def backdrop(tg):
    im = BASE.copy(); d = ImageDraw.Draw(im, "RGBA")
    ox = (-tg * 14) % 80
    for k in range(-1, W // 80 + 2):
        x = k * 80 + ox; d.line((x, 0, x, H), fill=GRID + (22,), width=1)
    for k in range(H // 80 + 1):
        d.line((0, k * 80 + 20, W, k * 80 + 20), fill=GRID + (22,), width=1)
    return im, d

# ---------- persistent symptom plate + counter ----------
def plate(d, tg, idx, final=False):
    d.rectangle((60, 44, 900, 150), fill=INK + (220,), outline=RED + (255,), width=3)
    on = (tg % 1.0) < 0.6
    d.ellipse((88, 80, 122, 114), fill=RED + (255 if on else 70,))
    d.text((146, 97), "LAG / STUTTER", font=an(70), fill=RED, anchor="lm")
    d.text((560, 80), "PATH OF EXILE 2", font=mono(30), fill=TEXT, anchor="lm")
    d.text((560, 118), "PC  -  version 1.0", font=mono(28), fill=DIM, anchor="lm")
    if final:
        d.text((W - 60, 97), "4 FIXES DONE", font=an(72), fill=GREEN, anchor="rm")
    else:
        d.text((W - 60, 97), f"FIX {idx + 1}", font=an(92), fill=AMBER, anchor="rm")
        d.text((W - 60 - tl(f"FIX {idx + 1}", an(92)) - 24, 110), "of 4", font=mono(34), fill=DIM, anchor="rm")
        d.text((W - 60 - tl(f"FIX {idx + 1}", an(92)) - 24, 72), "now", font=mono(34), fill=DIM, anchor="rm")

# ---------- frame-time graph (bottom) ----------
GX0, GX1, GY0, GY1 = 60, 1860, 800, 1010
def graph(d, tg, sev):
    d.rectangle((GX0, GY0 - 44, GX1, GY1 + 10), fill=INK + (170,), outline=GRID + (150,), width=2)
    for j in range(1, 4):
        y = GY1 - j * (GY1 - GY0) / 4; d.line((GX0, y, GX1, y), fill=GRID + (50,), width=1)
    base_y = GY1 - 34; pts = []; step = 6; scroll = tg * 240
    hot = 0
    for x in range(GX0 + 8, GX1 - 8, step):
        s = int((x + scroll) // step)
        v = 6 + 3 * NOISE[s % 4096] * (0.4 + sev)
        if SPK[(s * 7) % 4096] < 0.045 + 0.10 * sev:
            v += (60 + 100 * SPK[(s * 13) % 4096]) * sev
        v = max(2, min(GY1 - GY0 - 30, v)); pts.append((x, base_y - v, v))
        if x > GX1 - 60: hot = max(hot, v)
    for a, b in zip(pts[:-1], pts[1:]):
        hv = max(a[2], b[2]); col = RED if hv > 46 else (AMBER if hv > 24 else GREEN)
        d.line((a[0], a[1], b[0], b[1]), fill=col + (255,), width=4)
    d.text((GX0 + 18, GY0 - 22), "FRAME TIME", font=mono(28), fill=DIM, anchor="lm")
    ms = 8.3 + hot * 0.9
    col = RED if hot > 46 else (AMBER if hot > 24 else GREEN)
    d.text((GX1 - 18, GY0 - 22), f"{ms:5.1f} ms", font=mono(30), fill=col, anchor="rm")
    lab = "SPIKES" if sev > 0.5 else ("UNEVEN" if sev > 0.15 else "SMOOTH")
    d.text((GX1 - 200, GY0 - 22), lab, font=mono(28), fill=(RED if sev > 0.5 else AMBER if sev > 0.15 else GREEN), anchor="rm")

def markers(d, idx, t, final=False):
    n = 4; x0 = 340; w = (1420 - x0) / n
    for k, s in enumerate(STEPS):
        xa = x0 + k * w; done = k < idx or final; cur = k == idx and not final
        col = GREEN if done else (AMBER if cur else DIM)
        d.text((xa, GY0 - 22), f"{k + 1} {s['short']}", font=mono(26), fill=col, anchor="lm")
        if done:
            pd = ease(t / 0.6) if (k == idx - 1 or (final and k == 3)) else 1.0
            check(d, xa - 22, GY0 - 22, 20, pd, GREEN, 4)

# ---------- step ----------
RX = 150; ROW_Y = 400; RH = 78
def step_drawer(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg)
        end = ease((t - D * 0.86) / (D * 0.12))
        sev = SEV[i] + (SEV[i + 1] - SEV[i]) * end
        plate(d, tg, i); graph(d, tg, sev); markers(d, i, t)
        # title wipe
        p = 1.0 if first else ease(t / 0.45)
        f = fit(s["title"], an, 120, 1500); tw = tl(s["title"], f)
        d.rectangle((60, 196, 60 + 14, 196 + 130), fill=AMBER + (255,))
        tim = Image.new("RGBA", (int(tw) + 20, 150), (0, 0, 0, 0)); ImageDraw.Draw(tim).text((0, 75), s["title"], font=f, fill=TEXT, anchor="lm")
        cw = int((tw + 20) * p)
        if cw > 0: im.paste(tim.crop((0, 0, cw, 150)), (100, 186), tim.crop((0, 0, cw, 150)))
        # typed rows
        span0 = 0.0 if first else 0.5; span1 = D * 0.62
        for k, c in enumerate(s["rows"]):
            tk = span0 + (span1 - span0) * k / n
            if t < tk and not (first and k == 0): continue
            y = ROW_Y + k * RH; key = k == s["key"]
            fz = fit(c, mono, 54, 1560)
            nch = len(c) if (first and k == 0) else int(min(len(c), (t - tk) * 38))
            shown = c[:nch]; typed = nch >= len(c)
            d.text((RX - 60, y), f"{k + 1}", font=an(46), fill=(AMBER if key else DIM), anchor="lm")
            if key and typed:
                g = 0.5 + 0.5 * math.sin(tg * 4.2); q = ease((t - tk - len(c) / 38) / 0.35)
                x1 = RX - 16 + (tl(c, fz) + 32) * q
                d.rectangle((RX - 16, y - 34, x1, y + 34), fill=AMBER + (int(40 + 30 * g),), outline=AMBER + (int(150 + 105 * g),), width=4)
            d.text((RX, y), shown, font=fz, fill=(AMBER if key else TEXT), anchor="lm")
            if not typed and (tg * 6) % 2 < 1.4:
                cx = RX + tl(shown, fz) + 6; d.rectangle((cx, y - 26, cx + 22, y + 26), fill=TEXT + (255,))
        # why
        q = ease((t - D * 0.66) / 0.5)
        if q > 0:
            y = 704
            d.rectangle((RX - 60, y - 30, RX + 70, y + 30), fill=GREEN + (int(255 * q),))
            d.text((RX + 5, y - 1), "WHY", font=an(40), fill=INK + (int(255 * q),), anchor="mm")
            d.text((RX + 100 + int(20 * (1 - q)), y), s["why"], font=fit(s["why"], fm, 42, 1560), fill=TEXT + (int(255 * q),), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); plate(d, tg, 4, True); graph(d, tg, SEV[4] + 0.19 * (1 - ease(t / 1.2))); markers(d, 4, t, True)
    d.text((W / 2, 300), "WHICH FIX SMOOTHED IT OUT?", font=fit("WHICH FIX SMOOTHED IT OUT?", an, 130, 1700), fill=TEXT, anchor="mm")
    hot = int(t / 0.7) % 4
    for k, s in enumerate(STEPS):
        q = back(min(1, max(0, (t - 0.2 - k * 0.14) / 0.4)))
        if q <= 0: continue
        cx = 300 + k * 440; cy = 520 + int(50 * (1 - q)); on = k == hot
        d.rectangle((cx - 190, cy - 90, cx + 190, cy + 90), fill=INK + (220,), outline=(AMBER if on else GRID) + (255,), width=6 if on else 3)
        d.text((cx - 150, cy), str(k + 1), font=an(110), fill=AMBER if on else DIM, anchor="lm")
        d.text((cx - 70, cy), s["short"], font=fit(s["short"], fb, 40, 240), fill=TEXT, anchor="lm")
    d.text((W / 2, 690), "After a hotfix: fully restart the client so the patch applies", font=fm(40), fill=DIM, anchor="mm")
    return im

def bed_pulse(tt):
    roots = np.array((146.83, 116.54, 130.81, 110.0))      # D, Bb, C, A
    thirds = np.array((174.61, 146.83, 164.81, 138.59)); fifths = np.array((220.0, 174.61, 196.0, 164.81))
    bar = 3.6; idx = (tt // bar).astype(int) % 4; st = 0.3; k = (tt // st).astype(int) % 6; on = tt % st
    pat = np.stack([roots * 2, fifths * 2, thirds * 4, fifths * 2, roots * 4, thirds * 2])[k, idx]
    ar = (np.sin(2 * np.pi * pat * tt) + 0.33 * np.sin(2 * np.pi * pat * 3 * tt)) * np.exp(-on * 9) * np.minimum(1, on / 0.006)
    pad = np.sin(2 * np.pi * roots[idx] * tt) * 0.5 + np.sin(2 * np.pi * fifths[idx] * 1.002 * tt) * 0.4
    sub = np.sin(2 * np.pi * roots[idx] / 2 * tt) * (0.5 + 0.5 * np.sin(np.pi * (tt % bar) / bar))
    return ar * 0.5 + pad * 0.25 + sub * 0.4

def thumb(path):
    im, d = backdrop(2.0); graph(d, 3.0, 1.0)
    d.text((80, 300), "LAG & STUTTER", font=an(260), fill=RED, anchor="lm")
    d.text((80, 580), "4 FIXES", font=an(220), fill=TEXT, anchor="lm")
    d.rectangle((80, 60, 700, 150), fill=AMBER); d.text((390, 104), "PATH OF EXILE 2  PC", font=an(60), fill=INK, anchor="mm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 15), ("a2", step_drawer(0), 5.0, 15), ("b", step_drawer(0), 14.0, 15), ("c", step_drawer(1), 12.0, 15),
                              ("d", step_drawer(2), 11.0, 13), ("e", step_drawer(3), 11.0, 13), ("f", outro, 3.0, 8)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.2, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_pulse, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
