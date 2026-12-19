"""Cockpit HUD theme (ACE COMBAT 8: WINGS OF THEVE, PC: error code ST-3100001 in ACE COMBAT ONLINE). English.
Usage: hud_make.py
Look: above the clouds at high altitude: deep cobalt sky falling to a pale horizon band, two cloud decks that drift at
different speeds, a faint pitch ladder that rolls a few degrees. HUD mint green for instrument lines, amber for the
active target, white type, red only for the error box. Anton for banner titles, DejaVu Sans Mono for instrument text
and the error code, Fira Sans for the typed lines. No logos, aircraft art or characters.
Layout: TOP a full-width step banner (FIX n/4 block + title). LEFT-CENTRE a console where each line is TYPED out
character by character; the key line gets TARGET-LOCK brackets that close in on it and pulse. RIGHT a round radar scope
with a rotating sweep; four blips stand for the four fixes (done = green with a tick, current = amber lock ring).
BOTTOM-LEFT a red caution box holds the exact error code for the whole video; BOTTOM-RIGHT the 'why' strip.
Motion: drifting cloud decks, rolling pitch ladder, typewriter text with caret, closing lock brackets, radar sweep.
Music: slow open-fifth pad with a soft sonar ping.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ace_combat_8_st3100001_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def mono(s): return font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
def fs(s): return font(GF + "/firasans/FiraSans-SemiBold.ttf", s)
def fb(s): return font(GF + "/firasans/FiraSans-ExtraBold.ttf", s)
def fm(s): return font(GF + "/firasans/FiraSans-Medium.ttf", s)

W, H = 1920, 1080
MINT = (120, 255, 190); AMBER = (255, 184, 40); WHITE = (246, 250, 255); RED = (255, 72, 72); GREEN = (70, 230, 130)
PANEL = (6, 18, 40); DIM = (150, 176, 206)
ERR = "ST-3100001"
VOICE, SPEED = "af_heart", 1.16
STEPS = [
    dict(title="SYNC THE WINDOWS CLOCK", lines=["Settings  ›  Time & language", "Date & time  ›  Additional settings", "Press  Sync now"], key=2,
         why="Official fix: a clock that is off breaks the link to the game server.",
         say="Ace Combat 8 error S T, three one, zero zero, zero zero one? Fix one. Open Windows Settings, Time and language, Date and time, and press Sync now. That is the official fix, because a clock that is off breaks your link to the game server."),
    dict(title="KEEP THE TIME AUTOMATIC", lines=["Same page: Date & time", "Set time automatically  ›  On", "Restart Steam, then the game"], key=1,
         why="Automatic time stops the clock drifting out of step again.",
         say="Fix two. On that same page, switch on Set time automatically, so the clock cannot drift again. Then close Steam completely and start the game fresh."),
    dict(title="FORCE A RESYNC", lines=["Right-click Start  ›  Terminal (Admin)", "w32tm /resync /force", "Clock still wrong? Set it by hand"], key=1,
         why="Players fixed this code when their clock was only two minutes behind.",
         say="Still seeing it? Fix three. Right click Start, open Terminal as admin, and run W thirty two T M, slash resync, slash force. Players have fixed this code when the clock was only two minutes out."),
    dict(title="CHECK THE SUPPORTED SETUP", lines=["Windows 11 is the only supported OS", "Windows 10 and SteamOS can disconnect", "Install the game on an SSD"], key=0,
         why="From the official guide: other systems may cause matchmaking errors.",
         say="Fix four. The official guide says Windows eleven is the only supported system. Windows ten and Steam O S can cause matchmaking errors and disconnects, and the game should sit on an S S D."),
]
OUTRO = "Every step is written out on the blog, linked below. Which fix got you back online? Tell me in the comments."

rng = np.random.default_rng(1220)
def _sky():
    yy = np.linspace(0, 1, H)[:, None]
    stops = [(0.0, (6, 22, 66)), (0.35, (16, 62, 136)), (0.62, (70, 138, 204)), (0.74, (176, 214, 240)), (0.80, (226, 240, 250)), (0.9, (120, 160, 204)), (1.0, (60, 96, 150))]
    a = np.zeros((H, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (yy >= p0) & (yy <= p1); f = np.clip((yy - p0) / (p1 - p0), 0, 1)
        for i in range(3): a[:, :, i] = np.where(m, c0[i] + (c1[i] - c0[i]) * f, a[:, :, i])
    a = np.repeat(a, W, axis=1) + rng.normal(0, 1.2, (H, W, 3))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
SKY = _sky()
def _deck(seed, n, y0, y1, rmin, rmax, alpha):
    r = np.random.default_rng(seed); im = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x = r.uniform(0, W); y = r.uniform(y0, y1); rx = r.uniform(rmin, rmax); ry = rx * r.uniform(0.16, 0.3)
        for dx in (0, W):
            d.ellipse((x + dx - rx, y - ry, x + dx + rx, y + ry), fill=(255, 255, 255, alpha))
            if x - rx < 0: d.ellipse((x + dx + W - rx, y - ry, x + dx + W + rx, y + ry), fill=(255, 255, 255, alpha))
    return im.filter(ImageFilter.GaussianBlur(22))
DECK_FAR = _deck(3, 60, 800, 900, 120, 300, 120)
DECK_NEAR = _deck(4, 46, 930, 1100, 200, 460, 190)

def backdrop(tg):
    im = SKY.copy()
    for deck, sp in ((DECK_FAR, 26), (DECK_NEAR, 70)):
        x = int(tg * sp) % W
        c = deck.crop((x, 0, x + W, H)); im.paste(c, (0, 0), c)
    # rolling pitch ladder (faint)
    ov = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(-3, 4):
        y = 450 + k * 110 + int(14 * math.sin(tg * 0.5))
        wd = 300 if k == 0 else 170
        d.line([(450 - wd, y), (450 - 60, y)], fill=MINT + (70,), width=3); d.line([(450 + 60, y), (450 + wd, y)], fill=MINT + (70,), width=3)
        if k: d.text((450 + wd + 14, y), f"{-k * 5:+d}", font=mono(22), fill=MINT + (80,), anchor="lm")
    ov = ov.rotate(4 * math.sin(tg * 0.33), resample=Image.BILINEAR)
    im.paste(ov, (W // 2 - 450 - 320, H // 2 - 450 + 20), ov)
    return im

def panel(im, box, alpha=170, outline=None, rad=18):
    x0, y0, x1, y1 = box; ov = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), rad, fill=PANEL + (alpha,), outline=outline, width=4)
    im.paste(ov, (x0, y0), ov)

def banner(im, i, title, p=1.0):
    panel(im, (70, 50, W - 70, 210), 200, MINT + (150,))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 70, 390, 190), 12, fill=AMBER)
    d.text((240, 128), f"FIX {i + 1}/4" if i < 4 else "RECAP", font=an(84), fill=PANEL, anchor="mm")
    f = fit(title, an, 96, W - 70 - 440 - 50)
    d.text((430 + int((1 - p) * 60), 130), title, font=f, fill=tuple(int(PANEL[k] + (WHITE[k] - PANEL[k]) * p) for k in range(3)), anchor="lm")

def errbox(im, tg, fixed=False):
    col = GREEN if fixed else RED
    panel(im, (70, 880, 1130, 1040), 215, col + (255,))
    d = ImageDraw.Draw(im)
    bl = 1.0 if fixed else (0.55 + 0.45 * (math.sin(tg * 5) > 0))
    tri = [(130, 1000), (176, 918), (222, 1000)]
    c = tuple(int(v * bl) for v in col)
    if fixed: check(d, 176, 962, 60, 1, GREEN, 12)
    else:
        d.polygon(tri, outline=c); d.line(tri + [tri[0]], fill=c, width=8); d.text((176, 972), "!", font=fb(54), fill=c, anchor="mm")
    d.text((262, 916), "BACK ONLINE" if fixed else "ERROR CODE  ·  ACE COMBAT 8  ·  PC", font=mono(28), fill=col, anchor="lm")
    d.text((258, 984), ERR, font=mono(96), fill=WHITE, anchor="lm")

RCX, RCY, RR = 1560, 560, 250
BLIPS = [(-58, 0.62), (28, 0.78), (118, 0.5), (205, 0.74)]
def radar(im, tg, idx, all_done=False):
    S = RR * 2 + 60; ov = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); c = S // 2
    d.ellipse((c - RR - 14, c - RR - 14, c + RR + 14, c + RR + 14), fill=PANEL + (190,), outline=MINT + (220,), width=5)
    for q in (0.33, 0.66, 1.0): d.ellipse((c - RR * q, c - RR * q, c + RR * q, c + RR * q), outline=MINT + (90,), width=2)
    d.line([(c - RR, c), (c + RR, c)], fill=MINT + (70,), width=2); d.line([(c, c - RR), (c, c + RR)], fill=MINT + (70,), width=2)
    ang = (tg * 80) % 360
    for k in range(30):
        a0 = ang - k * 2.4
        d.pieslice((c - RR, c - RR, c + RR, c + RR), a0 - 2.4, a0, fill=MINT + (int(120 * (1 - k / 30) ** 1.5),))
    for k, (ba, br) in enumerate(BLIPS):
        x = c + RR * br * math.cos(math.radians(ba)); y = c + RR * br * math.sin(math.radians(ba))
        done = k < idx or all_done
        if done:
            d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=GREEN + (255,)); check(d, x, y + 2, 26, 1, PANEL, 6)
        elif k == idx:
            pu = 0.5 + 0.5 * math.sin(tg * 6); r = 34 + 8 * pu
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=AMBER + (255,))
            d.rectangle((x - r, y - r, x + r, y + r), outline=AMBER + (255,), width=5)
        else:
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=DIM + (200,))
        d.text((x + 58, y - 44), str(k + 1), font=mono(34), fill=(GREEN if done else AMBER if k == idx else DIM) + (255,), anchor="mm")
    im.paste(ov, (RCX - c, RCY - c), ov)
    d2 = ImageDraw.Draw(im)
    n = 4 if all_done else idx
    d2.rounded_rectangle((RCX - 210, RCY + RR + 28, RCX + 210, RCY + RR + 84), 14, fill=PANEL)
    d2.text((RCX, RCY + RR + 56), f"FIXES TRIED  {n}/4", font=mono(34), fill=WHITE, anchor="mm")

CX0, CY0, CX1, CY1 = 70, 250, 1210, 850
def lock(d, box, p, tg):
    x0, y0, x1, y1 = box; g = (1 - ease(p)) * 90; pu = 4 * math.sin(tg * 6) if p >= 1 else 0
    x0 -= g + pu; y0 -= g + pu; x1 += g + pu; y1 += g + pu; L = 44
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=AMBER, width=7); d.line([(x, y), (x, y + sy * L)], fill=AMBER, width=7)

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg)
        banner(im, i, s["title"], 1.0 if i == 0 else ease(t / 0.5))
        panel(im, (CX0, CY0, CX1, CY1), 150, MINT + (110,))
        d = ImageDraw.Draw(im)
        d.text((CX0 + 40, CY0 + 44), "PROCEDURE", font=mono(30), fill=MINT, anchor="lm")
        d.line([(CX0 + 40, CY0 + 76), (CX1 - 40, CY0 + 76)], fill=MINT, width=2)
        n = len(s["lines"]); span = max(2.4, dur - 3.2); cps = 34
        t0s = [(0.35 if i else 0.0) + j * span / n * 0.8 for j in range(n)]
        for j, ln in enumerate(s["lines"]):
            el = t - t0s[j]
            if i == 0 and j == 0: el = 99
            if el <= 0: continue
            shown = ln[:max(1, int(el * cps))]; typing = len(shown) < len(ln)
            y = CY0 + 160 + j * 120; key = j == s["key"]
            ismono = ln.startswith("w32tm")
            f = fit(ln, mono if ismono else (fb if key else fs), 58 if key else 54, CX1 - CX0 - 190)
            d.text((CX0 + 50, y), f"{j + 1}", font=mono(40), fill=AMBER if key else MINT, anchor="lm")
            d.text((CX0 + 110, y - 2), shown, font=f, fill=AMBER if key else WHITE, anchor="lm")
            if typing and int(tg * 6) % 2 == 0:
                cx = CX0 + 110 + tl(shown, f) + 6; d.rectangle((cx, y - 28, cx + 16, y + 26), fill=MINT)
            if key and not typing:
                pl = (el - len(ln) / cps) / 0.45
                if pl > 0: lock(d, (CX0 + 90, y - 46, CX0 + 130 + tl(ln, f), y + 44), min(1, pl), tg)
        pw = ease((t - ((0.35 if i else 0.0) + span * 0.9)) / 0.6)
        if pw > 0:
            fw, wl = wrap("WHY  " + s["why"], fm, 38, CX1 - CX0 - 90, lines=2)
            for q, l in enumerate(wl):
                d.text((CX0 + 44, CY1 - 86 + q * 48 + (24 if len(wl) == 1 else 0)), l, font=fw, fill=tuple(int(40 + (MINT[k] - 40) * pw) for k in range(3)), anchor="lm")
        radar(im, tg, i); errbox(im, tg)
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); banner(im, 4, "WHICH FIX GOT YOU BACK ONLINE?", ease(t / 0.5))
    panel(im, (CX0, CY0, CX1, CY1), 150, MINT + (110,)); d = ImageDraw.Draw(im)
    d.text((CX0 + 40, CY0 + 44), "CHECKLIST", font=mono(30), fill=MINT, anchor="lm"); d.line([(CX0 + 40, CY0 + 76), (CX1 - 40, CY0 + 76)], fill=MINT, width=2)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = CY0 + 150 + k * 100
        check(d, CX0 + 80, y, 30, ease((t - 0.45 - k * 0.3) / 0.35), GREEN, 8)
        d.text((CX0 + 140, y - 2), f"{k + 1}  " + s["title"].title().replace("Ssd", "SSD"), font=fs(54), fill=tuple(int(30 + (WHITE[q] - 30) * p) for q in range(3)), anchor="lm")
    p = ease((t - 1.6) / 0.6)
    if p > 0:
        d.text((CX0 + 44, CY1 - 56), "Comment the number that worked  ·  full guide on the blog", font=fm(38), fill=tuple(int(40 + (AMBER[k] - 40) * p) for k in range(3)), anchor="lm")
    radar(im, tg, 4, True); errbox(im, tg, t > 0.7)
    return im

def bed_sky(tt):
    roots = (146.83, 130.81, 110.0, 123.47); bar = 4.8; idx = (tt // bar).astype(int) % 4
    f = np.array(roots)[idx]; trem = 0.7 + 0.3 * np.sin(2 * np.pi * tt / 2.4)
    pad = (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * tt) + 0.2 * np.sin(2 * np.pi * f * 3.01 * tt)) * trem
    on = tt % 2.4; ping = np.sin(2 * np.pi * 1174.66 * tt) * np.exp(-on * 5) * 0.5 + np.sin(2 * np.pi * 1174.66 * tt) * np.exp(-((on - 0.3) % 2.4) * 7) * 0.15
    return pad * 0.4 + ping * 0.35

def thumb(path):
    im = backdrop(3.0).resize((1280, 720)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, 1280, 720), fill=(4, 12, 40, 90))
    S = 420; ov = Image.new("RGBA", (S, S), (0, 0, 0, 0)); o = ImageDraw.Draw(ov); c = S // 2; R = 190
    o.ellipse((c - R, c - R, c + R, c + R), fill=PANEL + (200,), outline=MINT + (255,), width=6)
    for q in (0.4, 0.72): o.ellipse((c - R * q, c - R * q, c + R * q, c + R * q), outline=MINT + (110,), width=3)
    for k in range(30): o.pieslice((c - R, c - R, c + R, c + R), -70 - k * 2.4, -67.6 - k * 2.4, fill=MINT + (int(150 * (1 - k / 30)),))
    o.ellipse((c + 50, c - 100, c + 86, c - 64), fill=AMBER); o.rectangle((c + 34, c - 116, c + 102, c - 48), outline=AMBER, width=6)
    im.paste(ov, (840, 300), ov); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 36, 470, 110), 12, fill=PANEL, outline=MINT, width=4); d.text((255, 72), "ACE COMBAT 8 · PC", font=mono(34), fill=WHITE, anchor="mm")
    d.rounded_rectangle((60, 170, 400, 250), 10, fill=RED); d.text((230, 209), "ERROR CODE", font=an(54), fill=WHITE, anchor="mm")
    f = fit(ERR, an, 300, 1180)
    d.text((60, 400), ERR, font=f, fill=WHITE, anchor="lm", stroke_width=12, stroke_fill=(4, 14, 44))
    d.rounded_rectangle((60, 540, 470, 680), 16, fill=AMBER); d.text((265, 608), "4 FIXES", font=an(110), fill=PANEL, anchor="mm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_thumb.jpg")
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_sky, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
