"""White console / calm update-day theme (PS5 system software 26.08-14.42.00 will not install). English.
Usage: whiteline_make.py [frames]
Look: LIGHT and quiet, like a white console on a desk in daylight: off-white to pale blue wash, thin cobalt curves that
flow slowly across the frame, two soft blue light blobs that drift. Navy ink, cobalt for structure and the item to
press, warm coral ONLY for the problem tag and the warning, green only for 'done'. Montserrat ExtraBold for the
version, titles and numerals, DM Sans for menu names. No logos, button glyphs, console art or UI screenshots.
Layout: TOP LEFT the version string with a coral 'WON'T INSTALL' tag for the whole video. LEFT a big progress RING
with the fix number inside; it sweeps round as the fix is explained. RIGHT of it the title and the menu path as a
row of rounded crumbs that FADE in left to right; the key crumb then ZOOMS up in cobalt with a soft halo.
BOTTOM a single download-style track in four parts that fills as the video goes; finished parts get a tick.
Motion: flowing curves, drifting blobs, sweeping ring, crumb fades, zooming key crumb, filling track, slow push-in.
Music: calm pulses: soft sine plucks on a pentatonic figure over a warm pad. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ps5_update_260814_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
MO = GF + "/montserrat/Montserrat[wght].ttf"; DM = GF + "/dmsans/DMSans[opsz,wght].ttf"
def mx(s): return font(MO, s, 800)
def mb(s): return font(MO, s, 700)
def dm(s): return font(DM, s, 500)
def db(s): return font(DM, s, 700)
INK = (18, 28, 64); COB = (0, 86, 224); COB2 = (86, 150, 255); CORAL = (240, 84, 62); GREEN = (22, 160, 98)
SOFT = (104, 118, 150); CARD = (255, 255, 255); LINE = (206, 216, 236)
W, H = 1920, 1080
VER = "26.08-14.42.00"
VOICE, SPEED = "af_heart", 1.15
STEPS = [
    dict(short="Restart + Settings", title="Restart, then update from Settings", key=5,
         crumbs=["Settings", "System", "System Software", "System Software Update and Settings", "Update System Software", "Update Using Internet"],
         note="Restart the PS5 and your router first. A stalled download often clears after a restart.", warn=False,
         say="PS5 update twenty-six point oh eight won't install? Restart the console and your router. "
             "Then open Settings, System, System Software, System Software Update and Settings, "
             "and choose Update System Software, Update Using Internet."),
    dict(short="LAN cable", title="Switch to a LAN cable", key=0,
         crumbs=["LAN cable: PS5 to router", "Settings", "Network", "Connection Status", "Test Internet Connection", "Run the update again"],
         note="Why: a large system file over weak Wi-Fi is the usual reason the download stops partway.", warn=False,
         say="Still failing? Plug in a LAN cable. Weak Wi-Fi is the usual reason a large system file stops partway. "
             "Test the connection under Network, then run the update again."),
    dict(short="Safe Mode", title="Update from Safe Mode", key=4,
         crumbs=["Power off", "Hold power: release on the 2nd beep", "Controller by USB cable", "PS button", "Update System Software", "Update Using Internet"],
         note="Safe Mode installs the update without loading the home screen. Your games and saves stay.", warn=False,
         say="Next, Safe Mode. Turn the PS5 off, hold the power button, and let go after the second beep. "
             "Connect the controller by USB, press the PS button, then pick Update System Software."),
    dict(short="USB drive", title="Update from a USB drive", key=6,
         crumbs=["PC: download the update file", "USB drive: FAT32 or exFAT", "Folder PS5 \u203a UPDATE", "PS5UPDATE.PUP", "Safe Mode", "Update System Software", "Update from USB Drive"],
         note="Never choose Reset PS5 or Reset PS5 (Reinstall System Software). Both erase the console.", warn=True,
         say="Last option: a USB drive. On a computer, download the update file, not the reinstall file. "
             "Put it in a folder named PS5, then UPDATE. In Safe Mode, choose Update from USB Drive. "
             "Never pick Reset PS5. That erases everything."),
]
OUTRO = dict(say="Which step worked? Tell me in the comments.")

def wash():
    yy = np.linspace(0, 1, H + 80)[:, None, None]; xx = np.linspace(0, 1, W + 120)[None, :, None]
    a = np.array((250, 251, 253), np.float32) * (1 - yy * 0.9) + np.array((222, 233, 252), np.float32) * (yy * 0.9)
    a = a - 6 * (xx - 0.5) ** 2 + np.zeros((H + 80, W + 120, 3), np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
BG = wash()
def blob(r, col):
    im = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((r * 0.25, r * 0.25, r * 1.75, r * 1.75), fill=col)
    return im.filter(ImageFilter.GaussianBlur(r * 0.22))
BL1 = blob(420, (120, 170, 255, 110)); BL2 = blob(320, (150, 215, 255, 120))
XS = np.arange(0, W + 24, 24)

def backdrop(tg):
    f = min(1.0, tg / max(1.0, STATE.get("total", 60)))
    im = pan(BG, W, H, f, zoom=0.05, dx=0.3, dy=-0.3).convert("RGBA")
    im.alpha_composite(BL1, (int(1150 + 160 * math.sin(tg * 0.11)), int(-180 + 90 * math.cos(tg * 0.09))))
    im.alpha_composite(BL2, (int(-200 + 120 * math.cos(tg * 0.08)), int(520 + 80 * math.sin(tg * 0.12))))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(7):
        base = 300 + k * 92; amp = 54 + 12 * k; sp = 0.22 + 0.03 * k
        ys = base + amp * np.sin(XS / (330 + 26 * k) + tg * sp + k * 0.9) + 26 * np.sin(XS / 121.0 - tg * 0.3 + k)
        d.line(list(zip(XS.tolist(), ys.tolist())), fill=(0, 86, 224, 26 + 7 * (k % 3)), width=3)
    im.alpha_composite(ov)
    return im

def rr(d, box, r, **kw): d.rounded_rectangle(box, radius=r, **kw)

def header(d, tg, ok=False):
    rr(d, (70, 52, 392, 104), 26, fill=INK); d.text((231, 78), "PS5 SYSTEM UPDATE", font=mb(26), fill=(255, 255, 255), anchor="mm")
    d.text((66, 172), VER, font=mx(104), fill=INK, anchor="lm")
    x = 70 + tl(VER, mx(104)) + 34
    g = 0.5 + 0.5 * math.sin(tg * 3.0)
    if ok:
        rr(d, (x, 132, x + 330, 212), 40, fill=GREEN); d.text((x + 165, 172), "INSTALLED?", font=mb(40), fill=(255, 255, 255), anchor="mm")
    else:
        rr(d, (x - 4 * g, 132 - 4 * g, x + 416 + 4 * g, 212 + 4 * g), 44, fill=CORAL + (int(60 * g),))
        rr(d, (x, 132, x + 412, 212), 40, fill=CORAL); d.text((x + 206, 172), "WON'T INSTALL", font=mb(40), fill=(255, 255, 255), anchor="mm")

def ring(d, i, t, D, tg, done=False):
    cx, cy, r = 250, 540, 168
    d.ellipse((cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26), fill=(255, 255, 255, 235))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LINE, width=26)
    fr = 1.0 if done else min(1.0, t / D)
    col = GREEN if done else COB
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * fr, fill=col, width=26)
    a = math.radians(-90 + 360 * fr)
    d.ellipse((cx + r * math.cos(a) - 21 - 13, cy + r * math.sin(a) - 21, cx + r * math.cos(a) + 21 - 13, cy + r * math.sin(a) + 21), fill=col) if False else None
    ex, ey = cx + (r - 13) * math.cos(a), cy + (r - 13) * math.sin(a)
    d.ellipse((ex - 20, ey - 20, ex + 20, ey + 20), fill=col, outline=(255, 255, 255), width=5)
    if done:
        check(d, cx, cy + 6, 150, 1.0, GREEN, w=26)
    else:
        d.text((cx, cy - 16), str(i + 1), font=mx(190), fill=INK, anchor="mm")
        d.text((cx, cy + 104), "OF 4", font=mb(30), fill=SOFT, anchor="mm")

CX0, CX1 = 500, 1850
def layout(crumbs, size=42):
    f = db(size); rows = [[]]; x = CX0
    for k, c in enumerate(crumbs):
        w = tl(c, f) + 56
        if x + w > CX1 and rows[-1]: rows.append([]); x = CX0
        rows[-1].append((k, c, x, w)); x += w + 46
    return f, rows

def body(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im, "RGBA")
    q = 1.0 if first else ease(t / 0.45); a = int(255 * q)
    d.text((CX0, 300 + int(18 * (1 - q))), f"FIX {i + 1}", font=mb(34), fill=COB + (a,), anchor="lm")
    d.text((CX0 - 4, 374 + int(18 * (1 - q))), s["title"], font=fit(s["title"], mx, 74, CX1 - CX0), fill=INK + (a,), anchor="lm")
    f, rows = layout(s["crumbs"])
    n = len(s["crumbs"]); gap = min(1.25, (D * 0.62) / n)
    y0 = 486; rh = 96
    keyinfo = None
    for ri, row in enumerate(rows):
        y = y0 + ri * rh
        for k, c, x, w in row:
            st = -9 if first else 0.6 + k * gap
            p = ease((t - st) / 0.45)
            if p <= 0: continue
            al = int(255 * p)
            if k > 0:
                ax = x - 31
                d.line((ax - 8, y - 11, ax + 4, y, ax - 8, y + 11), fill=SOFT + (al,), width=5, joint="curve")
            if k == s["key"]:
                keyinfo = (c, x, w, y, st); continue
            rr(d, (x, y - 37, x + w, y + 37), 37, fill=CARD + (int(240 * p),), outline=LINE + (al,), width=3)
            d.text((x + w / 2, y - 1), c, font=f, fill=INK + (al,), anchor="mm")
    if keyinfo:
        c, x, w, y, st = keyinfo
        kt = (0.9 if first else st + 0.45)
        z = ease((t - kt) / 0.5)
        p = 1.0 if first else ease((t - st) / 0.45)
        sc = 1.0 + 0.09 * z + 0.012 * z * math.sin(tg * 3.2)
        pw, ph = int((w + 40) * 1.3), int(74 * 1.3) + 60
        lay = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        g = 0.5 + 0.5 * math.sin(tg * 3.2)
        bw, bh = w * sc, 74 * sc
        bx0, by0 = pw / 2 - bw / 2, ph / 2 - bh / 2
        if z > 0:
            hh = 10 + 8 * g
            ld.rounded_rectangle((bx0 - hh, by0 - hh, bx0 + bw + hh, by0 + bh + hh), radius=bh / 2 + hh, fill=COB2 + (int(90 * z * (0.6 + 0.4 * g)),))
        col = tuple(int(CARD[j] + (COB[j] - CARD[j]) * z) for j in range(3))
        ld.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=bh / 2, fill=col + (int(255 * p),), outline=(COB if z > 0 else LINE) + (int(255 * p),), width=3)
        tc = tuple(int(INK[j] + (255 - INK[j]) * z) for j in range(3))
        ld.text((pw / 2, ph / 2 - 1), c, font=db(int(42 * sc)), fill=tc + (int(255 * p),), anchor="mm")
        cxk = min(max(x + w / 2, CX0 + bw / 2 - 6), CX1 - bw / 2 + 10)
        im.alpha_composite(lay, (int(cxk - pw / 2), int(y - ph / 2)))
    d = ImageDraw.Draw(im, "RGBA")
    ny = y0 + len(rows) * rh - 8
    ws = 1.1 if first else max(0.6 + n * gap + 0.6, D * 0.6)
    p = ease((t - ws) / 0.6)
    if p > 0:
        col = CORAL if s["warn"] else INK
        fw, wl = wrap(s["note"], dm, 40, CX1 - CX0 - 60, lines=2)
        hh = 34 + 54 * len(wl)
        rr(d, (CX0, ny, CX1, ny + hh), 24, fill=(255, 255, 255, int(215 * p)), outline=col + (int((255 if s["warn"] else 60) * p),), width=4 if s["warn"] else 2)
        d.rectangle((CX0 + 22, ny + 22, CX0 + 30, ny + hh - 22), fill=(CORAL if s["warn"] else COB) + (int(255 * p),))
        for k, ln in enumerate(wl):
            d.text((CX0 + 54, ny + 17 + 27 + k * 54), ln, font=fw, fill=col + (int(255 * p),), anchor="lm")

def track(d, i, t, D, final=False):
    x0, x1, y0, y1 = 70, 1850, 1006, 1036
    rr(d, (x0, y0, x1, y1), 16, fill=(255, 255, 255, 235), outline=LINE, width=2)
    sw = (x1 - x0) / 4
    prog = 4.0 if final else i + min(1.0, t / D)
    if prog > 0:
        rr(d, (x0, y0, x0 + max(32, sw * prog), y1), 16, fill=COB if not final else GREEN)
    for k in range(4):
        sx = x0 + k * sw
        if k: d.line((sx, y0 - 6, sx, y1 + 6), fill=(255, 255, 255), width=6)
        done = k < i or final; cur = k == i and not final
        lab = f"{k + 1}  {STEPS[k]['short']}"
        d.text((sx + 8, y0 - 40), lab, font=db(32), fill=(GREEN if done else (INK if cur else SOFT)), anchor="lm")
        if done: check(d, sx + 26 + tl(lab, db(32)) + 22, y0 - 40, 30, 1.0, GREEN, w=6)

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
    header(d, tg); ring(d, i, t, D, tg); track(d, i, t, D)
    body(im, i, s, t, D, tg, i == 0)
    return im.convert("RGB")

def outro_draw(t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
    header(d, tg, ok=t > 0.5); ring(d, 3, t, D, tg, done=True); track(d, 4, t, D, final=True)
    q = ease(t / 0.5); a = int(255 * q)
    d.text((CX0 - 4, 440), "Which step got", font=mx(104), fill=INK + (a,), anchor="lm")
    d.text((CX0 - 4, 560), "your update through?", font=mx(104), fill=INK + (a,), anchor="lm")
    p = ease((t - 0.6) / 0.5)
    d.text((CX0, 690 + int(20 * (1 - p))), "Comment the number below", font=mb(52), fill=COB + (int(255 * p),), anchor="lm")
    return im.convert("RGB")

def bed_calm(tt):
    notes = np.array((392.0, 523.25, 587.33, 783.99, 659.25, 587.33, 523.25, 440.0))
    st = 0.52; idx = (tt // st).astype(int) % 8; on = tt % st
    f = notes[idx]
    pl = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-on * 5.5)
    ch = np.array(((130.81, 196.0, 261.63), (110.0, 164.81, 261.63), (87.31, 174.61, 261.63), (98.0, 196.0, 293.66)))
    ci = (tt // (st * 8)).astype(int) % 4; pad = np.zeros_like(tt)
    for j in range(3): pad += np.sin(2 * np.pi * ch[ci, j] * tt + j) * 0.22
    pad *= 0.75 + 0.25 * np.sin(2 * np.pi * tt / (st * 8)) ** 2
    return pl * 0.42 + pad * 0.7

def thumb(path):
    STATE["total"] = 60
    im = backdrop(9.0).resize((1280, 720)); d = ImageDraw.Draw(im, "RGBA")
    rr(d, (50, 44, 360, 100), 28, fill=INK); d.text((205, 72), "PS5 UPDATE", font=mb(32), fill=(255, 255, 255), anchor="mm")
    d.text((46, 250), "26.08-14.42.00", font=mx(134), fill=INK, anchor="lm")
    rr(d, (50, 360, 790, 500), 70, fill=CORAL); d.text((420, 430), "WON'T INSTALL", font=mx(80), fill=(255, 255, 255), anchor="mm")
    d.text((54, 600), "4 fixes  \u00b7  Safe Mode + USB", font=mb(60), fill=COB, anchor="lm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 3.0, 13, 19.0)),
                       ("c", step_draw(2, STEPS[2], 12.5, 14, 40.0)), ("d", step_draw(3, STEPS[3], 16.5, 18, 46.0)), ("e", outro_draw(2.5, 4, 60.0))):
            im.convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_calm, -29)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
