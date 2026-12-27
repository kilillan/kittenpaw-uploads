"""Sale-night receipt theme (Steam store error E502 L3 during the Winter Sale 2026: checkout and store pages fail). English.
Usage: receipt_make.py [frames]
Look: a shop counter on a sale night. Deep pine green with soft diagonal ribbon stripes and warm gold bokeh lights that
drift; a big red SALE TAG hangs from a string on the left and swings; on the right a cream till RECEIPT feeds out of a
dark printer slot. Cream paper, ink black, tag red ONLY for the error, highlighter yellow ONLY for the item to press,
gold for 'done'. Archivo Black for the code and titles, Anonymous Pro (typewriter mono) for every receipt line.
No logos, mascots, store art or UI screenshots.
Layout: LEFT the swinging tag with the exact code and message for the whole video; under it four round ticket stubs
that get punched gold as fixes finish. RIGHT the receipt: 'FIX n OF 4', the title, then the menu path as numbered
line items that PRINT one by one (left to right wipe); the key line then gets a highlighter SWIPE. The reason is
printed at the foot of the receipt. Each new fix feeds a fresh receipt out of the slot.
Motion: swinging tag, drifting bokeh, sliding stripes, paper feed, print wipes, highlighter swipe, punched stubs.
Music: a small music-box waltz in three: bell plucks over a soft pad with a light shaker on beats two and three.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "steam_e502_l3_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
AB = GF + "/archivoblack/ArchivoBlack-Regular.ttf"; AP = GF + "/anonymouspro/AnonymousPro-"
def ab(s): return font(AB, s)
def mo(s): return font(AP + "Bold.ttf", s)
def mr(s): return font(AP + "Regular.ttf", s)
PINE = (12, 52, 44); PINE2 = (6, 30, 28); CREAM = (250, 244, 226); INK = (26, 24, 22); RED = (214, 40, 46)
RED2 = (150, 20, 30); YEL = (255, 224, 70); GOLD = (255, 196, 64); DIM = (128, 120, 104); MINT = (150, 200, 180)
W, H = 1920, 1080
CODE = "E502 L3"
VOICE, SPEED = "af_heart", 1.13
STEPS = [
    dict(short="Browser", title="Buy in a browser instead", key=1,
         lines=["Leave the Steam client store", "store.steampowered.com", "Private / incognito window", "Or: Steam Mobile app on cellular"],
         note="WHY: the code means Steam's store servers are overloaded. A fresh browser session often gets through.",
         say="Steam error E five oh two, L three at checkout? That is Steam's servers under sale traffic, so skip the client. "
             "Open store dot steampowered dot com in a private browser window, or use the Steam mobile app, and buy there."),
    dict(short="Web data", title="Delete the client's web data", key=3,
         lines=["Steam (top left)", "Settings", "In Game", "Delete Web Browser Data"],
         note="WHY: the client keeps reloading a stale copy of the failed store page. This throws it out.",
         say="Prefer to stay in the client? Go to Steam, Settings, In Game, and press Delete next to Delete Web Browser Data. "
             "The client keeps a stale copy of the failed page, and this throws it out."),
    dict(short="Cache", title="Clear the Steam cache", key=3,
         lines=["Steam (top left)", "Settings", "Downloads", "Clear Cache", "Sign in again; VPN off"],
         note="Installed games stay. You only sign in again. A VPN or proxy can break store requests too.",
         say="Store page still blank? Open Steam, Settings, Downloads, and hit Clear Cache. "
             "You sign in again, and your installed games stay put. Switch off any VPN while you are there."),
    dict(short="History", title="Check before you pay twice", key=2,
         lines=["Your profile name (top right)", "Account details", "View purchase history", "Pending? Do not buy again", "Wait 15 min, check steamstat.us"],
         note="A payment can sit as Pending even when the error shows. Repeat clicks can stack card holds.",
         say="Before you press Purchase again, click your profile name, Account details, View purchase history. "
             "If the order says Pending, do not buy it twice. Give it fifteen minutes and look at steamstat dot U S."),
]
OUTRO = dict(say="The Winter Sale runs until January fourth, so there is time. Which fix got your order through?")

def base():
    yy = np.linspace(0, 1, H + 80)[:, None, None]; xx = np.linspace(0, 1, W + 120)[None, :, None]
    a = np.array(PINE, np.float32) * (1 - yy) + np.array(PINE2, np.float32) * yy
    a = a + 10 * (1 - np.abs(xx - 0.3) * 2).clip(0, 1) + np.zeros((H + 80, W + 120, 3), np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
BG = base()
def dot(r, col, a):
    im = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((r, r, r * 3, r * 3), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.35))
rng = np.random.RandomState(7)
BOK = [(dot(int(r), GOLD if k % 3 else (255, 240, 200), int(a)), x, y, sp, ph)
       for k, (r, a, x, y, sp, ph) in enumerate(zip(rng.randint(18, 60, 26), rng.randint(30, 80, 26), rng.randint(-60, W, 26),
                                                   rng.randint(-60, H, 26), rng.uniform(4, 16, 26), rng.uniform(0, 6.28, 26)))]

def backdrop(tg):
    f = min(1.0, tg / max(1.0, STATE.get("total", 60)))
    im = pan(BG, W, H, f, zoom=0.05, dx=0.3, dy=0.2).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sh = (tg * 22) % 240
    for k in range(-6, 12):
        x = k * 240 + sh
        d.polygon([(x, 0), (x + 90, 0), (x + 90 - 520, H), (x - 520, H)], fill=(255, 255, 255, 9))
    im.alpha_composite(ov)
    for b, x, y, sp, ph in BOK:
        px = int((x + tg * sp) % (W + 200)) - 100; py = int(y + 26 * math.sin(tg * 0.5 + ph))
        tw = 0.6 + 0.4 * math.sin(tg * 1.3 + ph)
        bb = b if tw > 0.75 else Image.eval(b, lambda v: v)  # same sprite; twinkle by skipping some frames softly
        if px < -b.size[0] or py < -b.size[1] or px >= W or py >= H: continue
        cx0, cy0 = max(0, -px), max(0, -py)
        im.alpha_composite(bb.crop((cx0, cy0, b.size[0], b.size[1])), (max(0, px), max(0, py)))
    return im

def tag(im, tg, solved=False):
    lay = Image.new("RGBA", (620, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(40, 150), (310, 24), (580, 150), (580, 720), (40, 720)]
    d.polygon([(x + 10, y + 14) for x, y in pts], fill=(0, 0, 0, 90))
    d.polygon(pts, fill=RED); d.line(pts + [pts[0]], fill=RED2, width=8, joint="curve")
    d.ellipse((284, 78, 336, 130), fill=PINE2, outline=CREAM, width=7)
    d.text((310, 205), "STEAM STORE ERROR", font=mo(40), fill=CREAM, anchor="mm")
    for x in range(70, 550, 26): d.line((x, 245, x + 14, 245), fill=CREAM, width=4)
    g = 0.5 + 0.5 * math.sin(tg * 3.0)
    d.text((310, 345), "E502", font=ab(168), fill=(255, 255, int(226 + 29 * g)), anchor="mm")
    d.text((310, 500), "L3", font=ab(168), fill=(255, 255, int(226 + 29 * g)), anchor="mm")
    for x in range(70, 550, 26): d.line((x, 596, x + 14, 596), fill=CREAM, width=4)
    d.text((310, 638), "Something went wrong", font=mo(38), fill=CREAM, anchor="mm")
    d.text((310, 684), "Winter Sale checkout", font=mr(32), fill=(255, 214, 206), anchor="mm")
    ang = 4.2 * math.sin(tg * 1.1) + 1.2 * math.sin(tg * 2.3)
    lay = lay.rotate(ang, resample=Image.BICUBIC, center=(310, 104))
    d2 = ImageDraw.Draw(im, "RGBA")
    d2.line((360, 0, 360, 150), fill=(240, 230, 200, 255), width=5)
    im.alpha_composite(lay, (50, 46))

def stubs(d, i, t, D, tg, final=False):
    for k in range(4):
        cx, cy, r = 128 + k * 152, 938, 56
        done = k < i or final; cur = k == i and not final
        if done:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD); check(d, cx, cy + 2, 54, 1.0, INK, w=11)
        else:
            g = 0.5 + 0.5 * math.sin(tg * 4) if cur else 0
            if cur: d.ellipse((cx - r - 8 - 6 * g, cy - r - 8 - 6 * g, cx + r + 8 + 6 * g, cy + r + 8 + 6 * g), outline=YEL + (int(120 + 100 * g),), width=5)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CREAM if cur else (30, 74, 64), outline=CREAM if cur else MINT, width=4)
            d.text((cx, cy - 2), str(k + 1), font=ab(58), fill=INK if cur else MINT, anchor="mm")
        d.text((cx, cy + 86), STEPS[k]["short"], font=mo(25), fill=GOLD if done else (CREAM if cur else MINT), anchor="mm")

RX, RY, RW, RH = 760, 64, 1090, 960
def wipe(lay, x, y, text, f, fill, p):
    if p <= 0: return 0
    w = int(tl(text, f)) + 4; h = f.size + 16
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(tmp).text((0, h // 2), text, font=f, fill=fill, anchor="lm")
    if p < 1: tmp = tmp.crop((0, 0, max(1, int(w * p)), h))
    lay.alpha_composite(tmp, (int(x), int(y - h // 2)))
    return w

def paper():
    lay = Image.new("RGBA", (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    zz = [(0, 0), (RW, 0), (RW, RH - 26)]
    n = 36; sw = RW / n
    for k in range(n, -1, -1): zz.append((k * sw, RH - 26 if k % 2 == 0 else RH))
    d.polygon(zz, fill=CREAM)
    for y in range(0, RH, 7): d.line((0, y, RW, y), fill=(238, 230, 208, 60), width=1)
    return lay
PAPER = paper()
def dash(d, y, col=DIM):
    for x in range(56, RW - 56, 24): d.line((x, y, x + 13, y), fill=col, width=4)

def receipt(im, i, s, t, D, tg, first):
    lay = PAPER.copy(); d = ImageDraw.Draw(lay, "RGBA")
    d.text((56, 70), f"FIX {i + 1} OF 4", font=mo(40), fill=DIM, anchor="lm")
    d.text((RW - 56, 70), "E502 L3", font=mo(40), fill=RED, anchor="rm")
    tp = 1.0 if first else ease((t - 0.45) / 0.4)
    ft = fit(s["title"], ab, 70, RW - 112)
    wipe(lay, 54, 158, s["title"], ft, INK + (255,), tp)
    dash(d, 226)
    n = len(s["lines"]); gap = min(1.35, (D * 0.6) / n); y0 = 300; rh = 98 if n <= 4 else 88
    for k, ln in enumerate(s["lines"]):
        st = -9 if first else 0.9 + k * gap
        p = min(1.0, max(0.0, (t - st) / 0.5)); y = y0 + k * rh
        if p <= 0: continue
        f = fit(ln, mo, 54, RW - 250)
        if k == s["key"]:
            hp = ease((t - (0.9 if first else st + 0.55)) / 0.5); g = 0.5 + 0.5 * math.sin(tg * 3.4)
            if hp > 0:
                wd = (tl(ln, f) + 44) * hp
                d.rounded_rectangle((150, y - 40, 150 + wd, y + 40), radius=10, fill=YEL + (int(215 + 40 * g),))
                d.polygon([(RW - 44, y), (RW - 84 + 8 * g, y - 24), (RW - 84 + 8 * g, y + 24)], fill=RED + (int(255 * hp),))
        d.text((56, y), f"{k + 1:02d}", font=mr(44), fill=DIM + (int(255 * min(1, p * 3)),), anchor="lm")
        wipe(lay, 172, y, ln, f, INK + (255,), p)
    ny = y0 + n * rh - 18
    ws = 1.2 if first else max(0.9 + n * gap + 0.5, D * 0.62)
    p = ease((t - ws) / 0.6)
    if p > 0:
        dash(d, ny, DIM + (int(255 * p),))
        fw, wl = wrap(s["note"], mr, 37, RW - 112, lines=3)
        for k, l in enumerate(wl):
            d.text((56, ny + 52 + k * 46), l, font=fw, fill=INK + (int(255 * p),), anchor="lm")
    off = 0 if first else int((1 - ease(t / 0.55)) * (RH + 10))
    off = min(off, RH - 40)
    if off: lay = lay.crop((0, off, RW, RH))
    sh = Image.new("RGBA", (RW + 40, lay.size[1] + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((20, 0, RW + 20, lay.size[1] - 10), fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (RX - 8, RY + 6))
    im.alpha_composite(lay, (RX, RY))
    d2 = ImageDraw.Draw(im, "RGBA")
    d2.rounded_rectangle((RX - 34, 30, RX + RW + 34, 84), radius=22, fill=(18, 20, 22), outline=(70, 76, 78), width=4)
    d2.rounded_rectangle((RX - 10, 62, RX + RW + 10, 72), radius=5, fill=(0, 0, 0))
    g = 0.5 + 0.5 * math.sin(tg * 5)
    d2.ellipse((RX + RW - 14, 44, RX + RW + 6, 64), fill=(60, int(200 + 55 * g), 120))

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); tag(im, tg); d = ImageDraw.Draw(im, "RGBA"); stubs(d, i, t, D, tg)
    receipt(im, i, s, t, D, tg, i == 0)
    return im.convert("RGB")

def outro_draw(t, D, tg):
    im = backdrop(tg); tag(im, tg); d = ImageDraw.Draw(im, "RGBA"); stubs(d, 4, t, D, tg, final=True)
    lay = PAPER.copy(); dd = ImageDraw.Draw(lay, "RGBA")
    dd.text((56, 70), "THANK YOU", font=mo(40), fill=DIM, anchor="lm"); dd.text((RW - 56, 70), "E502 L3", font=mo(40), fill=RED, anchor="rm")
    wipe(lay, 54, 190, "Which fix got", ab(92), INK + (255,), ease((t - 0.4) / 0.5))
    wipe(lay, 54, 300, "your order through?", ab(92), INK + (255,), ease((t - 0.8) / 0.5))
    dash(dd, 400)
    wipe(lay, 56, 480, "Comment the number below", mo(56), RED + (255,), ease((t - 1.3) / 0.5))
    wipe(lay, 56, 580, "1 Browser   2 Web data", mr(50), INK + (255,), ease((t - 1.7) / 0.5))
    wipe(lay, 56, 650, "3 Cache   4 History", mr(50), INK + (255,), ease((t - 1.9) / 0.5))
    dash(dd, 740)
    wipe(lay, 56, 810, "Winter Sale ends Jan 4, 10 a.m. Pacific", mo(42), DIM + (255,), ease((t - 2.3) / 0.5))
    off = int((1 - ease(t / 0.55)) * (RH + 10))
    off = min(off, RH - 40)
    if off: lay = lay.crop((0, off, RW, RH))
    im.alpha_composite(lay, (RX, RY))
    d.rounded_rectangle((RX - 34, 30, RX + RW + 34, 84), radius=22, fill=(18, 20, 22), outline=(70, 76, 78), width=4)
    return im.convert("RGB")

def bed_waltz(tt):
    st = 0.36; bar = st * 3
    mel = np.array((659.25, 783.99, 987.77, 880.0, 783.99, 659.25, 587.33, 739.99, 880.0, 783.99, 659.25, 493.88))
    idx = (tt // st).astype(int) % 12; on = tt % st; f = mel[idx]
    bell = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-on * 14)) * np.exp(-on * 6.5)
    ch = np.array(((164.81, 246.94, 329.63), (146.83, 220.0, 369.99), (130.81, 196.0, 329.63), (123.47, 185.0, 311.13)))
    ci = (tt // bar).astype(int) % 4; pad = np.zeros_like(tt)
    for j in range(3): pad += np.sin(2 * np.pi * ch[ci, j] * tt + j) * 0.2
    beat = (tt // st).astype(int) % 3
    nz = np.random.RandomState(3).uniform(-1, 1, len(tt)) * np.exp(-on * 38) * (beat > 0) * 0.16
    bass = np.sin(2 * np.pi * ch[ci, 0] / 2 * tt) * np.exp(-(tt % bar) * 2.2) * 0.5
    return bell * 0.4 + pad * 0.6 + nz + bass

def thumb(path):
    STATE["total"] = 60
    im = backdrop(9.0); tag(im, 0.4); im = im.resize((1280, 720)); d = ImageDraw.Draw(im, "RGBA")
    d.text((500, 190), "STEAM ERROR", font=ab(88), fill=CREAM, anchor="lm")
    d.text((500, 330), "E502 L3", font=ab(170), fill=YEL, anchor="lm")
    d.text((504, 480), "4 fixes for sale checkout", font=mo(50), fill=CREAM, anchor="lm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 3.2, 13, 19.0)),
                       ("c", step_draw(2, STEPS[2], 12.5, 14, 40.0)), ("d", step_draw(3, STEPS[3], 0.3, 15, 46.0)),
                       ("e", step_draw(3, STEPS[3], 14.0, 15, 58.0)), ("f", outro_draw(4.0, 6, 62.0))):
            im.save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.35, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "EN"), 0.3, 1.8)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_waltz, -29)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
