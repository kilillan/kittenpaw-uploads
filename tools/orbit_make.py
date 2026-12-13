"""Deep-space orbit theme (Warframe: Tau launcher 'Update failed!'). English.
Usage: orbit_make.py
Look: near-black space blue, three parallax star layers drifting, thin tilted orbit rings that rotate slowly around a
gold planet limb in the bottom-right corner; pale gold + ice cyan accents, signal red only for the error. Montserrat
(variable) for titles, Anton numerals, Anonymous Pro for file names and the error text.
Layout: error text TOP-CENTRE in a capsule with a blinking red dot; under it a full-width launcher-style download bar
that stalls red, then fills gold one quarter per fix; the step is a FULL-WIDTH banner that slides in from the right,
its menu path built from chips that pop in one after another (last chip pulses); a 'why' line fades in later.
Bottom: four nav dots that get ticked. Outro: recap list with ticks drawn in sequence.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "warframe_update_failed_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
MON = GF + "/montserrat/Montserrat[wght].ttf"
def mx(s): return font(MON, s, 800)
def mb(s): return font(MON, s, 600)
def mr(s): return font(MON, s, 500)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

W, H = 1920, 1080
VOID = (6, 8, 18); DEEP = (16, 22, 48); GOLD = (232, 196, 110); ICE = (140, 214, 236); RED = (238, 78, 78)
WHITE = (240, 244, 250); DIM = (120, 132, 160); PANEL = (14, 20, 40)

ERR = "Update failed!"
VOICE, SPEED = "af_heart", 1.12
STEPS = [
    dict(title="Wait 2 minutes, then retry", chips=["Launcher", "Update failed!", "wait a couple of minutes", "try again"],
         why="Why: the download servers are overloaded since the Tau launch (Digital Extremes)",
         say="Warframe says Update failed when you download Tau? Fix one: wait. Digital Extremes says its servers are working overtime since launch, so give it a couple of minutes, then try the download again."),
    dict(title="Verify, then Optimize", chips=["Launcher", "gear icon (top right)", "Verify", "Optimize"],
         why="Why: Verify re-checks the files already on your drive, so a bad one stops blocking the update",
         say="Fix two: click the little gear in the top right of the launcher, click Verify, and wait until it finishes. Then click Optimize. That re-checks the files already on your drive, so a damaged one stops blocking the update."),
    dict(title="Allow Warframe in your antivirus", chips=["Antivirus / firewall", "Exceptions", "Launcher.exe", "Warframe.x64.exe"],
         why="Why: security software that blocks these two files makes every download attempt fail",
         say="Fix three: open your antivirus or firewall and add exceptions for two files: Launcher dot E X E, and Warframe dot X sixty four dot E X E. If they are blocked, every download fails."),
    dict(title="VPN and proxy off, restart the router", chips=["Internet Options", "Connections", "LAN settings", "untick both boxes"],
         why="Why: a proxy or a stale router session can break the content download",
         say="Fix four: turn off any VPN. Then open Internet Options, Connections, LAN settings, and untick both the automatic configuration script and the proxy server boxes. Last, unplug your modem and router for thirty seconds."),
]
OUTRO = "Still stuck? Send a ticket to Warframe support. Which fix got Tau downloading for you? Tell me in the comments."

# ---------- background ----------
rng = np.random.default_rng(45)
BASE = Image.new("RGB", (W, H)); _bd = ImageDraw.Draw(BASE)
for y in range(H):
    t = y / H; _bd.line([(0, y), (W, y)], fill=tuple(int(VOID[i] + (DEEP[i] - VOID[i]) * t ** 1.5) for i in range(3)))
STARS = [(rng.uniform(0, W, n), rng.uniform(0, H, n), sp, sz, br) for n, sp, sz, br in ((220, 4, 1, 120), (90, 10, 2, 180), (28, 22, 3, 240))]
PCX, PCY, PR = 1980, 1250, 520

def background(tg):
    im = BASE.copy(); d = ImageDraw.Draw(im)
    for xs, ys, sp, sz, br in STARS:
        x = (xs - tg * sp) % W
        for k in range(len(x)):
            tw = 0.75 + 0.25 * math.sin(tg * 1.7 + k)
            c = int(br * tw); d.rectangle((x[k], ys[k], x[k] + sz, ys[k] + sz), fill=(c, c, min(255, c + 15)))
    # orbit rings (rotating tilted ellipses)
    for j, (a, b, sp, col) in enumerate(((900, 300, 0.05, (60, 84, 120)), (1180, 420, -0.035, (48, 64, 100)), (1460, 560, 0.022, (40, 52, 84)))):
        rot = -0.42 + 0.05 * math.sin(tg * 0.12 + j)
        pts = []
        for k in range(121):
            th = 2 * math.pi * k / 120; ex, ey = a * math.cos(th), b * math.sin(th)
            pts.append((PCX + ex * math.cos(rot) - ey * math.sin(rot), PCY + ex * math.sin(rot) + ey * math.cos(rot)))
        d.line(pts, fill=col, width=2)
        th = tg * sp * 2 * math.pi + j * 2.1; ex, ey = a * math.cos(th), b * math.sin(th)
        mxp, myp = PCX + ex * math.cos(rot) - ey * math.sin(rot), PCY + ex * math.sin(rot) + ey * math.cos(rot)
        d.ellipse((mxp - 7, myp - 7, mxp + 7, myp + 7), fill=ICE if j != 1 else GOLD)
    # planet limb
    for k, c in enumerate(((60, 48, 30), (96, 78, 44), (150, 122, 66))):
        r = PR - k * 14; d.ellipse((PCX - r, PCY - r, PCX + r, PCY + r), outline=c, width=5)
    d.ellipse((PCX - PR + 40, PCY - PR + 40, PCX + PR - 40, PCY + PR - 40), fill=(20, 22, 36))
    return im, d

def header(im, d, tg, prog, stalled):
    # game label + error capsule (top centre)
    lab = "WARFRAME  ·  TAU UPDATE  ·  PC LAUNCHER"
    d.text((W / 2, 62), lab, font=mb(26), fill=DIM, anchor="mm")
    f = mono(66); tw = tl(ERR, f); x0 = W / 2 - tw / 2 - 80; x1 = W / 2 + tw / 2 + 46
    d.rounded_rectangle((x0, 96, x1, 196), 50, fill=(30, 12, 18), outline=RED, width=4)
    blink = 0.5 + 0.5 * math.sin(tg * 5)
    d.ellipse((x0 + 30, 132, x0 + 58, 160), fill=(int(120 + 118 * blink), 50, 50))
    d.text((x0 + 80, 146), ERR, font=f, fill=WHITE, anchor="lm")
    # launcher bar
    bx0, bx1, by = 200, 1720, 236
    d.rounded_rectangle((bx0, by, bx1, by + 26), 13, fill=(24, 30, 54), outline=(52, 64, 100), width=2)
    wfill = (bx1 - bx0 - 8) * prog
    if wfill > 14:
        col = RED if stalled else GOLD
        d.rounded_rectangle((bx0 + 4, by + 4, bx0 + 4 + wfill, by + 22), 9, fill=col)
        if not stalled:
            sx = bx0 + 4 + (tg * 260) % max(30, wfill)
            d.rectangle((sx, by + 6, min(sx + 22, bx0 + 4 + wfill), by + 20), fill=(255, 236, 180))
    for q in (0.25, 0.5, 0.75):
        xq = bx0 + (bx1 - bx0) * q; d.line([(xq, by - 6), (xq, by + 32)], fill=(70, 84, 124), width=2)
    d.text((bx1 + 22, by + 13), f"{int(prog * 100):02d}%", font=mono(34), fill=RED if stalled else GOLD, anchor="lm")

def nav(d, cur, done_p):
    y = 986; xs = [330 + k * 420 for k in range(4)]
    d.line([(xs[0], y), (xs[-1], y)], fill=(52, 64, 100), width=3)
    for k, x in enumerate(xs):
        done = k < cur or (k == cur and done_p > 0)
        if k == cur and not done:
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=VOID, outline=GOLD, width=5)
        elif done:
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=GOLD)
            check(d, x, y, 20, 1.0 if k < cur else done_p, VOID, 5)
        else:
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(52, 64, 100))
        d.text((x, y + 46), f"FIX {k + 1}", font=mb(24), fill=GOLD if k == cur else DIM, anchor="mm")

def chips_row(d, chips, t, x0, y, maxw):
    size = 44
    while True:
        f = mb(size); fm = mono(size)
        ws = [tl(c, fm if ".exe" in c else f) + 56 for c in chips]
        if sum(ws) + 54 * (len(chips) - 1) <= maxw or size <= 26: break
        size -= 2
    x = x0
    for k, c in enumerate(chips):
        p = back((t - 0.55 - k * 0.55) / 0.35)
        if t < 0.55 + k * 0.55: break
        last = k == len(chips) - 1
        h2 = int((size + 40) / 2 * p)
        if last:
            pu = 0.5 + 0.5 * math.sin(t * 4.2)
            d.rounded_rectangle((x - 5 * pu, y - h2 - 5 * pu, x + ws[k] + 5 * pu, y + h2 + 5 * pu), 22, outline=(232, 196, 110), width=3)
            d.rounded_rectangle((x, y - h2, x + ws[k], y + h2), 18, fill=GOLD)
            col = VOID
        else:
            d.rounded_rectangle((x, y - h2, x + ws[k], y + h2), 18, fill=(28, 38, 70), outline=(70, 96, 140), width=2)
            col = WHITE
        if p > 0.6: d.text((x + 28, y), c, font=fm if ".exe" in c else f, fill=col, anchor="lm")
        x += ws[k]
        if not last:
            if t > 0.55 + (k + 1) * 0.55 - 0.15: d.text((x + 27, y - 2), "›", font=mx(size + 10), fill=ICE, anchor="mm")
            x += 54

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im, d = background(tg)
        prev = i / 4; p_fill = ease((t - dur * 0.55) / (dur * 0.35))
        stalled = (i == 0 and t < dur * 0.55)
        prog = 0.13 if stalled else prev + (0.25) * p_fill if i > 0 else 0.13 + 0.12 * p_fill
        header(im, d, tg, prog, stalled)
        # banner slides in from the right
        sl = 1 - ease(t / 0.5) if i > 0 else 0.0
        ox = int(sl * 1500)
        d.rounded_rectangle((110 + ox, 330, 1810 + ox, 880), 34, fill=PANEL, outline=(46, 60, 100), width=3)
        d.rectangle((110 + ox, 372, 122 + ox, 838), fill=GOLD)
        d.text((190 + ox, 474), f"0{i + 1}", font=an(210), fill=GOLD, anchor="lm")
        d.text((196 + ox, 596), "FIX", font=mb(30), fill=ICE, anchor="lm")
        ft = fit(s["title"], mx, 84, 1260); d.text((470 + ox, 452), s["title"], font=ft, fill=WHITE, anchor="lm")
        d.line([(470 + ox, 520), (470 + ox + 1260 * ease(t / 1.2), 520)], fill=(46, 60, 100), width=3)
        if ox < 40:
            chips_row(d, s["chips"], t, 190, 690, 1560)
            a = ease((t - dur * 0.45) / 0.6)
            if a > 0:
                fw = fit(s["why"], mr, 34, 1560); c = tuple(int(PANEL[k] + (ICE[k] - PANEL[k]) * a) for k in range(3))
                d.text((190, 812 + (1 - a) * 14), s["why"], font=fw, fill=c, anchor="lm")
        nav(d, i, ease((t - dur * 0.82) / 0.4))
        return im
    return draw

def outro(t, dur, tg):
    im, d = background(tg); header(im, d, tg, 1.0, False)
    d.rounded_rectangle((110, 330, 1810, 930), 34, fill=PANEL, outline=(46, 60, 100), width=3)
    d.text((190, 400), "ALL FOUR FIXES", font=mx(54), fill=GOLD, anchor="lm")
    for k, s in enumerate(STEPS):
        y = 500 + k * 96; p = ease((t - 0.3 - k * 0.45) / 0.4)
        if p <= 0: continue
        d.ellipse((190, y - 30, 250, y + 30), outline=GOLD, width=4); check(d, 220, y, 26, p, GOLD, 6)
        d.text((290 + (1 - p) * 40, y), s["title"], font=fit(s["title"], mb, 50, 900), fill=WHITE, anchor="lm")
    a = ease((t - 2.4) / 0.5)
    if a > 0:
        d.rounded_rectangle((1250, 470, 1750, 800), 26, fill=(28, 38, 70), outline=ICE, width=3)
        d.text((1500, 540), "Still failing?", font=mx(46), fill=WHITE, anchor="mm")
        d.text((1500, 620), "Send a ticket to", font=mr(34), fill=DIM, anchor="mm")
        d.text((1500, 676), "Warframe Support", font=mx(40), fill=ICE, anchor="mm")
        d.text((1500, 752), "Which fix worked?", font=mb(32), fill=GOLD, anchor="mm")
    return im

def bed_space(tt):
    # slow wide pad (minor 9th drift) with a soft high shimmer and a distant sub pulse
    chords = ((110.0, 164.81, 196.0, 246.94), (98.0, 146.83, 196.0, 220.0), (87.31, 130.81, 174.61, 220.0), (98.0, 146.83, 174.61, 246.94))
    bar = 4.8; idx = (tt // bar).astype(int) % 4; ph = (tt % bar) / bar
    sw = np.sin(np.pi * ph) ** 0.6
    pad = np.zeros_like(tt)
    for j in range(4):
        f = np.array([c[j] for c in chords])[idx]
        pad += np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.2 * tt + j)) * 0.22
    shim = np.sin(2 * np.pi * 1318.5 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * tt)) * 0.03
    on = tt % 2.4; sub = np.sin(2 * np.pi * 55 * tt) * np.exp(-on * 2.2) * 0.35
    return pad * (0.55 + 0.45 * sw) + shim + sub

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS):
        segs.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.35))
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    drawers = [step_drawer(i) for i in range(len(STEPS))] + [outro]
    out, tot, marks = render(O, NAME, W, H, segs, drawers, bed_space, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
