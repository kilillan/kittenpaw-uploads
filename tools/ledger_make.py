"""Campaign ledger theme (Mount & Blade II: Bannerlord crash on launch after patch 1.5.8 / War Sails 1.3.8). English.
Usage: ledger_make.py [frames|voice]
Look: a quartermaster's ledger for a medieval campaign. Warm parchment with fibres, stains and a dark vignette that pans
slowly, iron-gall ink, a crimson ribbon and gold leaf rules. Cardo Bold for headings, Crimson Text for the lines.
Crimson ONLY for the crash line, gold leaf ONLY for the thing to click, forest green wax ONLY for done.
No logos, heraldry from the game, characters or game art: only paper, ink, ribbon and wax drawn by code.
Layout: CHECKLIST THAT FILLS IN. LEFT a tall "Order of march" column lists the four fixes; each gets a green wax seal
stamped on it when done and the current one sits on a gold leaf bar. RIGHT the open page: a roman numeral, the title,
then the steps written out line by line as if by a quill, with a gold underline drawn under the key words.
TOP RIGHT a crimson ribbon keeps the crash and both version numbers on screen. BOTTOM RIGHT a margin note with the reason.
Motion: slow parchment pan, drifting dust motes, ink lines written letter by letter, underline stroke drawn, wax seals
stamped with a bounce, ribbon tail swaying.
Music: a small frame drum and a low drone in D with a simple wooden flute line in D dorian.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "bannerlord_crash_on_launch_158_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def cb(s): return font(GF + "/cardo/Cardo-Bold.ttf", s)
def ci(s): return font(GF + "/cardo/Cardo-Italic.ttf", s)
def tb(s): return font(GF + "/crimsontext/CrimsonText-Bold.ttf", s)
def ts(s): return font(GF + "/crimsontext/CrimsonText-SemiBold.ttf", s)
def ti(s): return font(GF + "/crimsontext/CrimsonText-Italic.ttf", s)

W, H = 1920, 1080
INK = (44, 30, 20); FADE = (120, 96, 70); CRIM = (150, 24, 30); GOLD = (196, 146, 30); GOLD2 = (238, 206, 120); WAX = (38, 104, 62); PAPER = (236, 219, 184)
VOICE, SPEED = "af_heart", 1.22
ROMAN = ["I", "II", "III", "IV"]

STEPS = [
    dict(short="Let both updates finish", title="Wait for both updates", key=2,
         rows=["Do not press Play yet", "Steam › Downloads", "Bannerlord 1.5.8 and War Sails 1.3.8 both finished", "Restart Steam if one looks stuck"],
         why="The base game and the expansion must be on matching versions before the game starts.",
         say="Bannerlord crashing on launch after patch one point five point eight? Don't press Play yet. "
             "Open the Downloads page in Steam and let both the base game and War Sails finish updating. "
             "TaleWorlds warned that starting while only one of them is updated will crash the game."),
    dict(short="Verify game files", title="Verify the game files", key=3,
         rows=["Steam Library › right-click Bannerlord", "Properties", "Installed Files", "Verify integrity of game files"],
         why="Steam re-downloads anything the update left missing or half written.",
         say="Second, verify the files. In your Steam library, right-click Bannerlord, choose Properties, then Installed Files, "
             "and click Verify integrity of game files. Steam replaces anything the update left half written."),
    dict(short="Launch without mods", title="Start without mods", key=1,
         rows=["Open the Bannerlord launcher", "Untick every third-party module", "Play", "Update Harmony and other frameworks first"],
         why="Mods built for the old version break on a new patch. 1.5.8 should name the module that crashed.",
         say="Third, mods. In the launcher, untick every third-party module and start the game clean. "
             "Mods built for the old version break on a new patch, so update your frameworks first, then switch mods back on a few at a time."),
    dict(short="Console: Check for Update", title="On console, force the update", key=1,
         rows=["PlayStation: highlight the game › Options", "Check for Update", "Xbox: My games & apps › Manage › Updates", "Do the same for War Sails"],
         why="The console patch can take a few hours to appear, so wait rather than reinstall.",
         say="On console, force the update instead. On PlayStation, highlight the game, press Options, and pick Check for Update. "
             "On Xbox, open My games and apps, Manage, Updates. The patch can take a few hours to show up there."),
]
OUTRO = "Still crashing on PC? Rename the Configs folder in Documents to reset your settings. Which fix worked for you? Comment below."

rng = np.random.default_rng(158)
BW, BH = 2100, 1180
def _paper():
    arr = np.zeros((BH, BW, 3)) + np.array(PAPER, float)
    low = Image.fromarray((rng.random((30, 52)) * 255).astype("uint8")).resize((BW, BH), Image.BICUBIC)
    arr += (np.asarray(low, float)[:, :, None] - 128) * 0.16
    arr += rng.normal(0, 3.0, (BH, BW, 1))
    im = Image.fromarray(arr.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(900):
        x, y = rng.integers(0, BW), rng.integers(0, BH); a = rng.uniform(0, 3.14); l = rng.uniform(10, 50)
        d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=(150, 120, 80, 26), width=1)
    st = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for _ in range(9):
        x, y, r = rng.integers(0, BW), rng.integers(0, BH), rng.integers(60, 200)
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(140, 96, 50, 26))
    im.paste(st.filter(ImageFilter.GaussianBlur(30)), (0, 0), st.filter(ImageFilter.GaussianBlur(30)))
    yy, xx = np.mgrid[0:BH, 0:BW]; v = ((xx / BW - 0.5) ** 2 + (yy / BH - 0.5) ** 2) * 1.9
    a = np.asarray(im, float) * (1 - np.clip(v - 0.18, 0, 1)[:, :, None] * 0.62)
    return Image.fromarray(a.clip(0, 255).astype("uint8"))
PAPERIM = _paper()
MOTES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 22), rng.uniform(0, 6.28), rng.uniform(1.5, 4)) for _ in range(40)]

def backdrop(tg):
    f = 0.5 + 0.5 * math.sin(tg * 0.045)
    im = pan(PAPERIM, W, H, f, zoom=0.05, dx=0.9, dy=0.6).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, sp, ph, r in MOTES:
        xx = (x + tg * sp) % W; yy = (y + 18 * math.sin(tg * 0.4 + ph)) % H
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 244, 214, int(26 + 20 * math.sin(tg + ph))))
    return im, d

# ---------- persistent crimson ribbon ----------
def ribbon(d, tg):
    x0, x1, y0, y1 = 640, W - 60, 50, 170
    sw = 8 * math.sin(tg * 1.3)
    d.polygon([(x1 - 6, y0 + 16), (x1 + 44, y0 + 16 + sw), (x1 + 18, (y0 + y1) / 2 + 8), (x1 + 44, y1 + 16 + sw), (x1 - 6, y1 + 16)], fill=(100, 14, 20, 255))
    d.rectangle((x0, y0, x1, y1), fill=CRIM + (255,))
    d.line((x0 + 10, y0 + 9, x1 - 10, y0 + 9), fill=GOLD2 + (255,), width=3); d.line((x0 + 10, y1 - 9, x1 - 10, y1 - 9), fill=GOLD2 + (255,), width=3)
    d.text((x0 + 34, y0 + 60), "CRASH ON LAUNCH", font=cb(64), fill=(255, 244, 226), anchor="lm")
    d.text((x1 - 30, y0 + 44), "Bannerlord patch 1.5.8", font=tb(40), fill=GOLD2, anchor="rm")
    d.text((x1 - 30, y0 + 88), "War Sails 1.3.8  ·  30 Dec 2026", font=ts(34), fill=(255, 232, 214), anchor="rm")

def seal(d, cx, cy, r, p):
    if p <= 0: return
    s = back(p); rr = r * (1.6 - 0.6 * s) if p < 1 else r
    pts = [(cx + rr * (1 + 0.07 * math.sin(k * 2.3)) * math.cos(k * math.pi / 9), cy + rr * (1 + 0.07 * math.sin(k * 2.3)) * math.sin(k * math.pi / 9)) for k in range(18)]
    d.polygon(pts, fill=WAX + (int(255 * min(1, p * 2)),))
    d.ellipse((cx - rr * 0.7, cy - rr * 0.7, cx + rr * 0.7, cy + rr * 0.7), outline=(90, 160, 112, 255), width=3)
    check(d, cx, cy, rr * 0.8, min(1, p * 1.4), (236, 250, 236, 255), 6)

# ---------- left checklist ----------
LX0, LX1 = 60, 590
def checklist(d, idx, t, D, tg, final=False):
    d.text((LX0 + 6, 96), "Order of march", font=cb(54), fill=INK, anchor="lm")
    d.line((LX0, 138, LX1, 138), fill=INK + (255,), width=4); d.line((LX0, 148, LX1, 148), fill=INK + (255,), width=1)
    for k, s in enumerate(STEPS):
        y = 250 + k * 190; cur = k == idx and not final; done = final or k < idx
        if cur:
            g = 0.5 + 0.5 * math.sin(tg * 3.2)
            d.rounded_rectangle((LX0 - 8, y - 70, LX1, y + 70), 10, fill=GOLD2 + (int(150 + 60 * g),), outline=GOLD + (255,), width=4)
        d.text((LX0 + 50, y - 4), ROMAN[k], font=cb(56), fill=(CRIM if cur else INK), anchor="mm")
        f, lines = wrap(s["short"], tb, 40, LX1 - LX0 - 200, 2)
        for j, ln in enumerate(lines):
            d.text((LX0 + 104, y - (22 if len(lines) > 1 else 0) + j * 44 - 2), ln, font=f, fill=INK if (cur or done) else FADE, anchor="lm")
        if done:
            seal(d, LX1 - 52, y, 40, 1.0 if (final or k < idx - 1) else min(1, t / 0.5))
        elif not cur:
            d.ellipse((LX1 - 84, y - 32, LX1 - 20, y + 32), outline=FADE + (255,), width=3)
        if k < 3: d.line((LX0 + 20, y + 95, LX1 - 20, y + 95), fill=(150, 120, 84, 160), width=2)
    d.text((LX0 + 6, 1010), "PC (Steam, Epic, GOG)  ·  PlayStation  ·  Xbox", font=ti(30), fill=FADE, anchor="lm")

# ---------- right page ----------
RX0, RX1 = 680, W - 70
def step_drawer(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg); ribbon(d, tg); checklist(d, i, t, D, tg)
        d.line((630, 40, 630, H - 40), fill=(120, 92, 60, 150), width=3)
        q = 1.0 if first else ease(t / 0.5)
        d.text((RX0, 296), ROMAN[i] + ".", font=cb(120), fill=CRIM + (int(255 * q),), anchor="lm")
        nx = RX0 + tl(ROMAN[i] + ".", cb(120)) + 34
        d.text((nx + int(40 * (1 - q)), 300), s["title"], font=fit(s["title"], cb, 88, RX1 - nx), fill=INK + (int(255 * q),), anchor="lm")
        d.line((RX0, 372, RX0 + (RX1 - RX0) * q, 372), fill=GOLD + (255,), width=5)
        span0 = 0.0 if first else 0.5; span1 = D * 0.62; rh = 100; y0 = 452
        for k, c in enumerate(s["rows"]):
            tk = span0 + (span1 - span0) * k / n
            if t < tk and not (first and k == 0): continue
            y = y0 + k * rh; key = k == s["key"]
            nchar = len(c) if (first and k == 0) else int((t - tk) * 42)
            f = fit(c, tb if key else ts, 58 if key else 54, RX1 - RX0 - 90)
            d.text((RX0 + 8, y), f"{k + 1}.", font=cb(44), fill=FADE, anchor="lm")
            d.text((RX0 + 78, y - 2), c[:nchar], font=f, fill=INK, anchor="lm")
            if key:
                uq = ease((t - tk - len(c) / 42 - 0.1) / 0.5)
                if uq > 0:
                    wd = tl(c, f); g = 0.5 + 0.5 * math.sin(tg * 3.6)
                    d.rounded_rectangle((RX0 + 66, y - 40, RX0 + 90 + wd * uq, y + 40), 8, fill=GOLD2 + (int((70 + 50 * g) * uq),))
                    d.line((RX0 + 78, y + 36, RX0 + 78 + wd * uq, y + 36 + 3 * math.sin(uq * 6)), fill=GOLD + (255,), width=7)
        q = ease((t - D * 0.68) / 0.6)
        if q > 0:
            a = int(255 * q); y = 884
            d.line((RX0, y - 34, RX0, y + 112), fill=CRIM + (a,), width=6)
            d.text((RX0 + 26, y - 8), "Why it works", font=cb(38), fill=CRIM + (a,), anchor="lm")
            f, lines = wrap(s["why"], ti, 42, RX1 - RX0 - 40, 2)
            for j, ln in enumerate(lines):
                d.text((RX0 + 26 + int(20 * (1 - q)), y + 44 + j * 46), ln, font=f, fill=INK + (a,), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); ribbon(d, tg); checklist(d, 4, t, D, tg, True)
    d.line((630, 40, 630, H - 40), fill=(120, 92, 60, 150), width=3)
    d.text((RX0, 300), "Which fix worked for you?", font=fit("Which fix worked for you?", cb, 96, RX1 - RX0), fill=INK, anchor="lm")
    d.line((RX0, 372, RX1, 372), fill=GOLD + (255,), width=5)
    q = ease((t - 0.3) / 0.6); a = int(255 * q)
    d.text((RX0, 470), "Still crashing on PC?", font=cb(56), fill=CRIM + (a,), anchor="lm")
    lines = ["Documents › Mount and Blade II Bannerlord", "Rename the Configs folder to Configs.old", "The game builds fresh settings on the next start"]
    for k, ln in enumerate(lines):
        n = int(max(0, t - 0.6 - k * 1.1) * 42)
        d.text((RX0 + 8, 570 + k * 90), ln[:n], font=fit(ln, tb if k == 1 else ts, 54, RX1 - RX0 - 20), fill=INK, anchor="lm")
    d.text((RX0, 880), "A community step from the Steam forums, not from TaleWorlds.", font=ti(36), fill=FADE + (a,), anchor="lm")
    g = 0.5 + 0.5 * math.sin(tg * 3)
    d.text((RX0, 970), "Tell us the number in the comments", font=cb(50), fill=tuple(int(WAX[j] + 20 * g) for j in range(3)), anchor="lm")
    return im

def bed_camp(tt):
    beat = 0.62; ph = tt % beat; bar = (tt // beat).astype(int) % 4
    amp = np.where(bar == 0, 1.0, np.where(bar == 2, 0.7, 0.35))
    drum = np.sin(2 * np.pi * (70 + 50 * np.exp(-ph * 26)) * ph) * np.exp(-ph * 8) * amp
    drone = (np.sin(2 * np.pi * 73.42 * tt) + 0.5 * np.sin(2 * np.pi * 110.0 * tt) + 0.25 * np.sin(2 * np.pi * 146.83 * tt)) * (0.8 + 0.2 * np.sin(2 * np.pi * tt / 4.96))
    mel = np.array((293.66, 349.23, 392.0, 440.0, 392.0, 349.23, 329.63, 293.66, 261.63, 293.66, 349.23, 440.0, 493.88, 440.0, 392.0, 349.23))
    st = beat * 2; k = (tt // st).astype(int) % 16; on = tt % st
    f = mel[k] * (1 + 0.004 * np.sin(2 * np.pi * 5 * tt))
    flute = (np.sin(2 * np.pi * f * tt) + 0.18 * np.sin(2 * np.pi * 2 * f * tt)) * np.minimum(1, on / 0.08) * np.exp(-on * 1.1)
    return drum * 0.5 + drone * 0.24 + flute * 0.36

def thumb(path):
    im, d = backdrop(2.0)
    d.rectangle((0, 90, W, 420), fill=CRIM + (255,))
    d.text((90, 250), "CRASH ON LAUNCH", font=cb(190), fill=(255, 244, 226), anchor="lm")
    d.text((90, 590), "Patch 1.5.8", font=cb(200), fill=INK, anchor="lm")
    d.text((90, 860), "4 fixes  ·  Bannerlord", font=tb(130), fill=CRIM, anchor="lm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 16), ("a2", step_drawer(0), 8.0, 16), ("b", step_drawer(1), 13.0, 14), ("c", step_drawer(2), 12.0, 14),
                              ("d", step_drawer(3), 0.3, 14), ("e", step_drawer(3), 13.0, 14), ("f", outro, 5.0, 9)):
            fn(t, D, t + 11).convert("RGB").save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.2, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_camp, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
