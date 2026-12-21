"""Torch-lit stone tablet theme (Conan Exiles Enhanced, PC: crash on load / black screen after the BattlEye prompt). English.
Usage: tablet_make.py
Look: DARK, a basalt block wall lit from the lower left by an unseen torch that flickers; ember sparks drift up.
A warm sandstone tablet carries the fix, bronze for metal parts, turquoise inlay for the item to act on, green is not
used at all (done = polished bronze). Cardo Bold for carved titles and numerals, Bitter for the rows, Crimson Text for
the reason line. No logos, characters, weapons or copyrighted art.
Layout: LEFT a column of four round stone seals with Roman numerals joined by a chain (current seal has a pulsing
turquoise ring, finished seals turn bronze with a tick). CENTRE-RIGHT the sandstone tablet: 'FIX n / 4' plate and the
carved title, then three row slots that are CHISELLED OPEN from their centre line (the slot grows, dust falls, the
text fades up); the key row gets a turquoise inlay frame that pulses and the row swells slightly. BOTTOM-LEFT a
riveted bronze plaque holds the exact problem text for the whole video; BOTTOM-RIGHT the 'why' line fades in.
Motion: torch flicker, slow wall drift, rising sparks, slots opening with dust, pulsing inlay, pulsing seal ring.
Music: low drone with a slow frame drum and a sparse Phrygian pluck.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "conan_exiles_crash_on_load_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def cb(s): return font(GF + "/cardo/Cardo-Bold.ttf", s)
def bt(s): return font(GF + "/bitter/Bitter[wght].ttf", s, 700)
def cr(s): return font(GF + "/crimsontext/CrimsonText-SemiBold.ttf", s)

W, H = 1920, 1080
INKD = (54, 38, 24); HI = (236, 216, 178); ROW = (176, 150, 110); ROWO = (116, 92, 60)
BRONZE = (170, 112, 46); BRONZE_HI = (236, 184, 100); TURQ = (56, 214, 196); PARCH = (238, 224, 198)
SEAL = (64, 60, 70); SEAL_O = (22, 20, 26)
ERR = "CRASH ON LOAD"
ERR_SUB = "Conan Exiles Enhanced  ·  PC  ·  black screen after BattlEye"
VOICE, SPEED = "af_heart", 1.27
ROMAN = ["I", "II", "III", "IV"]
STEPS = [
    dict(title="UPDATE TO THE NEWEST BUILD", lines=["Steam: let the update finish", "Main menu: Revision 2202513 or newer", "No download showing? Restart Steam"], key=1,
         why="Funcom followed the December 10 update with another patch a day later, so an older build can still crash.",
         say="Conan Exiles Enhanced going black and dropping to the desktop after the Battle Eye prompt? Fix one. Let Steam finish updating, then check the revision on the main menu. It should read two two oh two five one three or newer. Funcom patched the December tenth update a day later."),
    dict(title="RENAME MODLIST.TXT", lines=["Steam: Manage > Browse local files", "Open ConanSandbox > Mods", "Rename modlist.txt to modlist.old"], key=2,
         why="The game loads every mod in that list at startup. Renaming keeps the list so you can put it back.",
         say="Fix two, the one modded players report most. In Steam, right click the game, pick Manage, then Browse local files. Open Conan Sandbox, then Mods, and rename mod list dot T X T to mod list dot old. The game then starts without the mod that breaks it."),
    dict(title="VERIFY THE GAME FILES", lines=["Steam: right-click Conan Exiles", "Properties > Installed Files", "Verify integrity of game files"], key=2,
         why="Steam re-downloads only the files that are missing or damaged. Try it before any reinstall.",
         say="Fix three. Still crashing without mods? Open the game's Properties in Steam, then Installed Files, and press Verify integrity of game files. Steam replaces only what is damaged."),
    dict(title="DRIVER AND BLACK SCREEN", lines=["Update your graphics driver", "Black screen? Ctrl + Shift + Esc", "End the Conan Exiles task, relaunch"], key=1,
         why="A screen that stays black is a stuck launch, not a dead game. Ending the task clears it.",
         say="Fix four. Update your graphics driver. And if the screen simply stays black, press Control, Shift, Escape, end the Conan Exiles task, and start the game again."),
]
RECAP = ["Update to the newest build", "Rename modlist.txt", "Verify the game files", "Driver and black screen"]
OUTRO = "Once you are in, add your mods back a few at a time. Every step is on the blog below. Which fix got you in? Comment the number."

rng = np.random.default_rng(440900)
WW, WH = W + 80, H + 40
def _blot(w, h, cell, amp):
    small = rng.normal(0, 1, (h // cell + 2, w // cell + 2))
    im = Image.fromarray((small * 40 + 128).clip(0, 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    return (np.asarray(im).astype("float32") - 128) / 40 * amp

def _wall():
    g = 38 + _blot(WW, WH, 14, 9) + rng.normal(0, 4, (WH, WW)).astype("float32")
    a = np.stack([g, g * 0.95, g * 1.08], -1)
    im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    y = 0; row = 0
    while y < WH:
        h = [170, 200, 150, 190, 160, 210][row % 6]
        d.line([(0, y), (WW, y)], fill=(12, 11, 14), width=6); d.line([(0, y + 5), (WW, y + 5)], fill=(60, 56, 64), width=2)
        x = -[0, 140, 60, 200, 100, 30][row % 6]; n = 0
        while x < WW:
            x += [420, 360, 500, 390, 460][(row * 3 + n) % 5]; n += 1
            d.line([(x, y), (x, y + h)], fill=(12, 11, 14), width=6); d.line([(x + 5, y), (x + 5, y + h)], fill=(60, 56, 64), width=2)
        y += h; row += 1
    base = np.asarray(im).astype("float32")
    yy, xx = np.mgrid[0:WH, 0:WW].astype("float32")
    glow = np.exp(-(((xx - 120) / 950) ** 2 + ((yy - (WH - 30)) / 720) ** 2))[..., None]
    dark = base * (0.78 + glow * np.array([0.9, 0.42, 0.14]))
    lit = base * (0.9 + glow * np.array([3.3, 1.75, 0.6]))
    return Image.fromarray(dark.clip(0, 255).astype("uint8")), Image.fromarray(lit.clip(0, 255).astype("uint8"))
DARK, LIT = _wall()

SPARKS = [(rng.uniform(0, 760), rng.uniform(60, 170), rng.uniform(0, 2000), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(30)]
def backdrop(tg):
    a = 0.5 + 0.3 * math.sin(tg * 6.1) * math.sin(tg * 1.7) + 0.12 * math.sin(tg * 14.3)
    im = Image.blend(DARK, LIT, max(0.1, min(0.95, a)))
    ox = 40 + int(38 * math.sin(tg * 0.21)); oy = 20 + int(18 * math.sin(tg * 0.17))
    im = im.crop((ox, oy, ox + W, oy + H)); d = ImageDraw.Draw(im)
    for x0, sp, ph, sz, wob in SPARKS:
        trav = (tg * sp + ph) % (H + 200)
        y = H + 40 - trav; x = x0 + 34 * math.sin(tg * 1.3 + wob) + trav * 0.12
        life = 1 - trav / (H + 200)
        r = sz * (0.4 + 0.6 * life)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(int(255 * (0.45 + 0.55 * life)), int(170 * life + 40), int(50 * life + 10)))
    return im

TX0, TY0, TW, TH = 380, 46, 1480, 750
def _tablet():
    bl = _blot(TW, TH, 18, 10) + rng.normal(0, 3, (TH, TW)).astype("float32")
    a = np.stack([200 + bl, 174 + bl * 0.95, 132 + bl * 0.85], -1)
    im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle((22, 22, TW - 22, TH - 22), outline=(122, 98, 64, 255), width=5)
    d.rectangle((28, 28, TW - 16, TH - 16), outline=(228, 206, 166, 255), width=2)
    for (x, y, dx, dy) in ((TW - 190, 22, 60, 70), (60, TH - 120, 50, 98), (TW - 320, TH - 22, 40, -60)):
        d.line([(x, y), (x + dx * 0.4, y + dy * 0.5), (x + dx, y + dy)], fill=(138, 112, 76, 255), width=3)
    mask = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(mask).polygon([(26, 0), (TW - 44, 0), (TW, 36), (TW, TH - 24), (TW - 32, TH), (46, TH), (0, TH - 40), (0, 30)], fill=255)
    im.putalpha(mask)
    sh = Image.new("RGBA", (TW + 80, TH + 80), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (40, 40), mask); sh = sh.filter(ImageFilter.GaussianBlur(16))
    return im, sh
TABLET, TSHADOW = _tablet()

def _ring(col, blur, alpha):
    S = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(S).ellipse((48, 48, 252, 252), outline=col + (alpha,), width=16)
    return S.filter(ImageFilter.GaussianBlur(blur))
RING_A, RING_B = _ring(TURQ, 12, 110), _ring(TURQ, 9, 255)

def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))
def carve(d, x, y, text, f, anchor="lm", col=INKD, hi=HI):
    d.text((x + 2, y + 2), text, font=f, fill=hi, anchor=anchor); d.text((x, y), text, font=f, fill=col, anchor=anchor)

SX = 196
def seal_y(k): return 150 + k * 190
def seals(im, idx, tg, all_done=False):
    d = ImageDraw.Draw(im)
    for k in range(3):
        for q in range(5):
            y = seal_y(k) + 84 + q * 5 + 2
            d.ellipse((SX - 7, y + q * 0 - 0, SX + 7, y + 4), fill=(96, 70, 36)) if q % 2 == 0 else d.line([(SX, y - 2), (SX, y + 6)], fill=(150, 108, 52), width=4)
    for k in range(4):
        cy = seal_y(k); cur = k == idx and not all_done; done = k < idx or all_done; r = 78
        if cur:
            g = Image.blend(RING_A, RING_B, 0.5 + 0.5 * math.sin(tg * 4.2)); im.paste(g, (SX - 150, cy - 150), g); d = ImageDraw.Draw(im)
        d.ellipse((SX - r, cy - r, SX + r, cy + r), fill=BRONZE if done else SEAL, outline=BRONZE_HI if done else (TURQ if cur else SEAL_O), width=6)
        d.ellipse((SX - r + 14, cy - r + 14, SX + r - 14, cy + r - 14), outline=(122, 78, 28) if done else (40, 37, 46), width=3)
        if done:
            check(d, SX, cy + 4, 62, 1, (40, 24, 8), 12)
        else:
            d.text((SX, cy + 2), ROMAN[k], font=cb(72), fill=TURQ if cur else (132, 126, 140), anchor="mm")

PX0, PY0, PX1, PY1 = 380, 836, 1050, 1034
def plaque(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PX0 + 8, PY0 + 10, PX1 + 8, PY1 + 10), 16, fill=(8, 7, 9))
    d.rounded_rectangle((PX0, PY0, PX1, PY1), 16, fill=BRONZE, outline=BRONZE_HI, width=6)
    d.rounded_rectangle((PX0 + 16, PY0 + 16, PX1 - 16, PY1 - 16), 8, outline=(112, 70, 24), width=3)
    for x in (PX0 + 34, PX1 - 34):
        for y in (PY0 + 34, PY1 - 34): d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=BRONZE_HI, outline=(96, 60, 20), width=2)
    cx = (PX0 + PX1) // 2
    f = fit(ERR, cb, 92, PX1 - PX0 - 110)
    d.text((cx + 3, PY0 + 82 + 3), ERR, font=f, fill=(96, 58, 18), anchor="mm"); d.text((cx, PY0 + 82), ERR, font=f, fill=(255, 240, 208), anchor="mm")
    d.text((cx, PY0 + 152), ERR_SUB, font=fit(ERR_SUB, bt, 30, PX1 - PX0 - 110), fill=(52, 30, 8), anchor="mm")

WX0, WX1 = 1090, 1860
def why(im, text, p, label="WHY"):
    if p <= 0: return
    d = ImageDraw.Draw(im)
    fw, wl = wrap(text, cr, 40, WX1 - WX0 - 20, lines=3)
    base = (40, 30, 24)
    d.text((WX0, PY0 + 22), label, font=cb(40), fill=mix(base, TURQ, p), anchor="lm")
    d.line([(WX0 + 110, PY0 + 24), (WX0 + 110 + (WX1 - WX0 - 110) * p, PY0 + 24)], fill=mix(base, (120, 100, 70), p), width=3)
    for qn, l in enumerate(wl):
        d.text((WX0, PY0 + 78 + qn * 48), l, font=fw, fill=mix(base, PARCH, p), anchor="lm")

def tablet(im):
    im.paste(TSHADOW, (TX0 - 26, TY0 - 18), TSHADOW); im.paste(TABLET, (TX0, TY0), TABLET)

def header(im, tag, title, p=1.0):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((TX0 + 60, TY0 + 58, TX0 + 330, TY0 + 142), 10, fill=INKD)
    d.text((TX0 + 195, TY0 + 98), tag, font=cb(52), fill=HI, anchor="mm")
    f = fit(title, cb, 80, TW - 430)
    carve(d, TX0 + 362, TY0 + 100, title, f, col=mix((200, 174, 132), INKD, p), hi=mix((200, 174, 132), HI, p))
    d.line([(TX0 + 60, TY0 + 178), (TX0 + TW - 60, TY0 + 178)], fill=(122, 98, 64), width=5)
    d.line([(TX0 + 60, TY0 + 184), (TX0 + TW - 60, TY0 + 184)], fill=(228, 206, 166), width=2)

def row(im, j, text, el, key, tg):
    q = ease(el / 0.35)
    if q <= 0.03: return
    d = ImageDraw.Draw(im)
    cy = TY0 + 296 + j * 150; x0 = TX0 + 70; x1 = TX0 + TW - 70
    zp = ease((el - 0.75) / 0.4) if key else 0.0
    hh = 56 * q + 7 * zp; x0 -= 12 * zp; x1 += 12 * zp
    fill = mix(ROW, (178, 216, 200), zp * 0.9)
    d.rounded_rectangle((x0 + 5, cy - hh + 7, x1 + 5, cy + hh + 7), 12, fill=(150, 126, 90))
    d.rounded_rectangle((x0, cy - hh, x1, cy + hh), 12, fill=fill, outline=ROWO, width=4)
    if zp > 0:
        wdt = int(5 + 4 * (0.5 + 0.5 * math.sin(tg * 5.2)))
        d.rounded_rectangle((x0 - 4, cy - hh - 4, x1 + 4, cy + hh + 4), 14, outline=mix(ROWO, TURQ, zp), width=wdt)
        d.rounded_rectangle((x0 - 4 - wdt, cy - hh - 4 - wdt, x1 + 4 + wdt, cy + hh + 4 + wdt), 18, outline=(20, 92, 86), width=2)
    pt = ease((el - 0.2) / 0.35)
    if pt > 0 and hh > 30:
        bx = x0 + 56; bc = mix(fill, (14, 110, 100) if key else BRONZE, pt); s = 17
        d.polygon([(bx, cy - s), (bx + s, cy), (bx, cy + s), (bx - s, cy)], fill=bc)
        f = fit(text, bt, 56 if key else 50, x1 - x0 - 150)
        d.text((x0 + 104, cy - 2), text, font=f, fill=mix(fill, INKD, pt), anchor="lm")
    if 0 < el < 0.9:
        for k in range(10):
            fx = x0 + ((k * 0.137 + j * 0.31) % 1.0) * (x1 - x0); t0 = (k % 4) * 0.06; e2 = el - t0
            if e2 <= 0: continue
            y = cy + hh + 6 + 150 * e2 * e2 + 20 * e2; r = 4.5 * max(0, 1 - e2 / 0.8)
            if r > 0.6 and y < TY0 + TH - 30: d.ellipse((fx - r, y - r, fx + r, y + r), fill=(140, 116, 82))

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); seals(im, i, tg); tablet(im)
        header(im, f"FIX {i + 1} / 4", s["title"], 1.0 if i == 0 else ease(t / 0.45))
        n = len(s["lines"]); span = max(2.4, dur - 3.6)
        for j, ln in enumerate(s["lines"]):
            t0 = (0.35 if i else 0.0) + j * span / n * 0.8
            el = t - t0
            if i == 0 and j == 0: el = max(el, 0.7)
            if el > 0: row(im, j, ln, el, j == s["key"], tg)
        plaque(im)
        why(im, s["why"], ease((t - ((0.35 if i else 0.0) + span * 0.84)) / 0.6))
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); seals(im, 4, tg, True); tablet(im)
    header(im, "RECAP", "WHICH FIX GOT YOU IN?")
    d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = TY0 + 262 + k * 118
        d.ellipse((TX0 + 80, y - 38, TX0 + 156, y + 38), fill=mix((200, 174, 132), BRONZE, p), outline=mix((200, 174, 132), (112, 70, 24), p), width=4)
        d.text((TX0 + 118, y + 1), str(k + 1), font=cb(50), fill=mix((200, 174, 132), (255, 240, 208), p), anchor="mm")
        carve(d, TX0 + 190, y, RECAP[k], fit(RECAP[k], bt, 58, TW - 300), col=mix((200, 174, 132), INKD, p), hi=mix((200, 174, 132), HI, p))
    plaque(im)
    why(im, "Comment the number that worked. The full guide with every path is on the blog.", ease((t - 1.5) / 0.6), "NEXT")
    return im

def bed_drum(tt):
    drone = (np.sin(2 * np.pi * 73.42 * tt) + 0.5 * np.sin(2 * np.pi * 110.0 * tt) + 0.2 * np.sin(2 * np.pi * 147.3 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 5.0))
    drum = np.zeros_like(tt)
    for h, amp, f0 in ((0.0, 1.0, 58), (0.9, 0.55, 64), (1.5, 0.8, 58), (2.1, 0.35, 120)):
        ph = (tt - h) % 2.4
        drum += np.sin(2 * np.pi * (f0 + 50 * np.exp(-ph * 25)) * ph) * np.exp(-ph * 7) * amp
    notes = np.array((293.66, 311.13, 392.0, 440.0, 466.16, 440.0, 392.0, 293.66, 311.13, 293.66, 220.0, 293.66))
    st = 0.6; f = notes[(tt // st).astype(int) % len(notes)]; on = tt % st
    gate = ((tt // st).astype(int) % 4 != 3).astype("float64")
    pl = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt) + 0.15 * np.sin(2 * np.pi * 3 * f * tt)) * np.exp(-on * 6) * gate
    return drone * 0.3 + drum * 0.55 + pl * 0.33

def thumb(path):
    im = Image.blend(DARK, LIT, 0.8).crop((40, 20, 40 + W, 20 + H)).resize((1280, 720)); d = ImageDraw.Draw(im)
    for k, word in enumerate(("CRASH", "ON LOAD")):
        f = fit(word, cb, 250, 1180); y = 250 + k * 230
        for dx, dy in ((6, 6), (-3, 0), (3, 0), (0, -3)): d.text((640 + dx, y + dy), word, font=f, fill=(20, 10, 4), anchor="mm")
        d.text((640, y), word, font=f, fill=(255, 240, 208) if k == 0 else (255, 176, 70), anchor="mm")
    d.rounded_rectangle((40, 30, 640, 110), 12, fill=BRONZE, outline=BRONZE_HI, width=5)
    d.text((340, 70), "CONAN EXILES ENHANCED · PC", font=fit("CONAN EXILES ENHANCED · PC", bt, 38, 560), fill=(40, 22, 6), anchor="mm")
    d.rounded_rectangle((900, 590, 1240, 700), 16, fill=(16, 60, 58), outline=TURQ, width=6)
    d.text((1070, 645), "4 FIXES", font=cb(78), fill=TURQ, anchor="mm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 50
        for nm, fn, t in (("a", step_drawer(0), 0.0), ("b", step_drawer(1), 6.0), ("c", step_drawer(2), 9.5), ("d", step_drawer(3), 3.0), ("e", outro, 4.0)):
            fn(t, 11.0, t + 3).convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_drum, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
