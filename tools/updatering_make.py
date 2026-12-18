"""Stuck update ring theme (Windows 11: December 2026 update KB5135566 fails with 0x800f081f at 99%). English.
Usage: updatering_make.py
Look: LIGHT mode, like a calm settings page: pale sky-blue to periwinkle wash with slow flowing translucent ribbons,
white rounded panels with soft shadows, deep navy text, one amber accent, green only for 'done', red only for the error.
Inter Display Black for numerals and titles, Inter for rows, Anonymous Pro for the error code. No logos.
Layout: LEFT a big circular progress ring frozen at 99% (the arc keeps trying, shakes and falls back); the error code
plate sits under it and stays on screen all video; four stepper dots under the plate. RIGHT: a small 'Fix n of 4' tab
and the title, then SETTINGS ROWS that slide in from the right one by one like a settings list (icon chip, label,
chevron). The key row carries a blue button that pulses and gets a CLICK RIPPLE and a pointer that glides onto it.
The 'why' line fades up in an info strip at the foot. Outro: the ring completes to 100% and turns green.
Motion: flowing ribbons, ring retry + shake, sliding rows, gliding pointer, click ripple, stepper fill.
Music: soft electric-piano major seventh chords with a light high pluck, slow and calm.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win11_kb5135566_0x800f081f_EN"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
IN = "/usr/share/fonts/opentype/inter/"
def blk(s): return font(IN + "InterDisplay-Black.otf", s)
def xb(s): return font(IN + "InterDisplay-ExtraBold.otf", s)
def sb(s): return font(IN + "Inter-SemiBold.otf", s)
def rg(s): return font(IN + "Inter-Medium.otf", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

W, H = 1920, 1080
NAVY = (18, 32, 74); INK = (52, 66, 104); BLUE = (0, 103, 214); AMBER = (240, 150, 20); GREEN = (22, 160, 96)
RED = (212, 48, 56); WHITE = (255, 255, 255); MUTE = (120, 134, 168); LINE = (214, 224, 242)
ERR = "0x800f081f"
VOICE, SPEED = "af_heart", 1.18
STEPS = [
    dict(title="Let Windows repair itself", rows=[("Plug in and stay online", None), ("Settings  ›  Windows Update", None), ("Check for updates", "Retry")], key=2,
         why="Microsoft: affected PCs now start an automatic repair through Windows Update.",
         say="Error zero X, eight zero zero, F, zero eight one, F, with the December update failing at ninety nine percent? Fix one. Plug in, stay online, then open Settings, Windows Update, and check for updates. Microsoft says affected PCs now start an automatic repair there."),
    dict(title="Run the manual repair", rows=[("Settings  ›  System  ›  Recovery", None), ("Fix problems using Windows Update", "Reinstall now"), ("Confirm with OK", None)], key=1,
         why="It reinstalls your current Windows and keeps apps, files and settings.",
         say="Still failing? Fix two is Microsoft's manual repair. Go to Settings, System, Recovery. Under Fix problems using Windows Update, choose Reinstall now, then OK. It reinstalls Windows, but keeps your apps, files and settings."),
    dict(title="No \"Reinstall now\" button?", rows=[("Open Settings  ›  Windows Update", None), ("Under the failed update", "Reinstall now"), ("Work or school PC: ask IT", None)], key=1,
         why="Managed PCs hide this option, and very old builds need newer updates first.",
         say="Fix three, if Reinstall now is missing. Look on the Windows Update page, under the failed update, for the same link. Work and school PCs hide it, so ask your I T admin."),
    dict(title="Restart, then update again", rows=[("Restart when the repair is done", None), ("Settings  ›  Windows Update", None), ("KB5135566 installs normally", "Check for updates")], key=2,
         why="The repair replaces the damaged parts the December update was tripping on.",
         say="Last step. When the repair finishes, restart, and check for updates one more time. The December update, K B five one three five five six six, should now install normally."),
]
OUTRO = "Full steps are on the blog, linked in the description. Which fix worked for you? Comment below."

rng = np.random.default_rng(1219)
def _wash():
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    a = np.zeros((H, W, 3))
    c0 = np.array((232, 242, 255)); c1 = np.array((206, 216, 250)); c2 = np.array((238, 232, 255))
    f = np.clip(yy * 0.7 + xx * 0.3, 0, 1)
    for i in range(3): a[:, :, i] = c0[i] + (c1[i] - c0[i]) * f + (c2[i] - c1[i]) * np.clip(xx - 0.55, 0, 1) * 0.9
    a += rng.normal(0, 1.0, (H, W, 3))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
WASH = _wash()
def ribbons(tg):
    lay = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = np.arange(0, W // 2 + 12, 12)
    for k, (col, base, amp, sp, th) in enumerate((((120, 170, 255, 70), 330, 60, 0.35, 70), ((150, 140, 255, 55), 400, 80, 0.25, 90), ((90, 200, 255, 50), 250, 50, 0.45, 50))):
        y = base + amp * np.sin(xs / 150 + tg * sp + k * 2) + amp * 0.4 * np.sin(xs / 61 - tg * sp * 1.6 + k)
        d.polygon(list(zip(xs.tolist(), y.tolist())) + list(zip(xs[::-1].tolist(), (y[::-1] + th + 20 * np.sin(xs[::-1] / 200 + tg * 0.3)).tolist())), fill=col)
    return lay.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)

def panel(im, box, r=36, fill=WHITE, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (x1 - x0 + 120, y1 - y0 + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((60, 70, x1 - x0 + 60, y1 - y0 + 70), r, fill=(40, 60, 130, 60))
        sh = sh.filter(ImageFilter.GaussianBlur(26)); im.paste(sh, (x0 - 60, y0 - 60), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, r, fill=fill)
_PANELS = {}
def base(tg):
    im = WASH.copy(); rb = ribbons(tg); im.paste(rb, (0, 0), rb)
    return im

RCX, RCY, RR = 380, 400, 210
def ring(im, d, t, tg, done):
    panel(im, (90, 110, 670, 990)); d = ImageDraw.Draw(im)
    d.text((RCX, 170), "Windows Update", font=sb(34), fill=MUTE, anchor="mm")
    cyc = (tg % 3.2) / 3.2
    if done >= 1:
        pct = 100; col = GREEN; jx = 0
    else:
        if done > 0: pct = 99 + done; jx = 0
        elif cyc < 0.62: pct = 90 + 9 * ease(cyc / 0.62); jx = 0
        elif cyc < 0.8: pct = 99; jx = int(7 * math.sin(tg * 60) * (1 - (cyc - 0.62) / 0.18))
        else: pct = 99 - 9 * ease((cyc - 0.8) / 0.2); jx = 0
        col = RED if (0.62 <= cyc < 0.8 and done == 0) else BLUE
    cx = RCX + jx
    d.ellipse((cx - RR, RCY - RR, cx + RR, RCY + RR), outline=LINE, width=30)
    d.arc((cx - RR, RCY - RR, cx + RR, RCY + RR), -90, -90 + 360 * pct / 100, fill=col, width=30)
    a = math.radians(-90 + 360 * pct / 100)
    if pct < 100: d.ellipse((cx + RR * math.cos(a) - 15 - 0, RCY + RR * math.sin(a) - 15, cx + RR * math.cos(a) + 15, RCY + RR * math.sin(a) + 15), fill=col)
    d.text((cx, RCY - 14), f"{int(pct)}%", font=blk(120), fill=GREEN if done >= 1 else NAVY, anchor="mm")
    d.text((cx, RCY + 76), "Installed" if done >= 1 else ("Install error" if col == RED else "Installing"), font=sb(34), fill=col if col != BLUE else MUTE, anchor="mm")
    # error plate (always on screen)
    ok = done >= 1
    d.rounded_rectangle((130, 680, 630, 850), 26, fill=(232, 248, 240) if ok else (255, 236, 236), outline=GREEN if ok else RED, width=4)
    bl = 0.5 + 0.5 * math.sin(tg * 5)
    if ok: check(d, 180, 730, 26, 1, GREEN, 7)
    else: d.ellipse((166, 716, 194, 744), fill=tuple(int(255 - (255 - RED[i]) * (0.45 + 0.55 * bl)) for i in range(3)))
    d.text((212, 730), "Fixed" if ok else "Install error  ·  KB5135566", font=sb(30), fill=GREEN if ok else RED, anchor="lm")
    d.text((380, 798), ERR, font=mono(74), fill=GREEN if ok else NAVY, anchor="mm")

def stepper(d, idx, p, done_all=False):
    for k in range(4):
        x = 200 + k * 120; y = 925
        if k < 3: d.line([(x + 30, y), (x + 90, y)], fill=GREEN if (k < idx or done_all) else LINE, width=6)
        dn = k < idx or done_all; cur = k == idx and not done_all
        d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=GREEN if dn else (BLUE if cur else WHITE), outline=GREEN if dn else (BLUE if cur else LINE), width=4)
        if dn: check(d, x, y, 20, 1, WHITE, 6)
        else: d.text((x, y - 1), str(k + 1), font=xb(30), fill=WHITE if cur else MUTE, anchor="mm")

PX0, PX1 = 730, 1830
def pointer(d, x, y, col=NAVY):
    pts = [(0, 0), (0, 58), (15, 45), (26, 70), (38, 64), (27, 40), (46, 40)]
    d.polygon([(x + a, y + b) for a, b in pts], fill=WHITE, outline=col); d.line([(x + a, y + b) for a, b in pts] + [(x, y)], fill=col, width=4)

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = base(tg); d = ImageDraw.Draw(im)
        ring(im, d, t, tg, 0); d = ImageDraw.Draw(im); stepper(d, i, t / dur)
        # header
        hy = 0 if i == 0 else int((1 - ease(t / 0.4)) * -40)
        d.rounded_rectangle((PX0, 120 + hy, PX0 + 230, 180 + hy), 30, fill=AMBER)
        d.text((PX0 + 115, 150 + hy), f"FIX {i + 1} OF 4", font=xb(30), fill=WHITE, anchor="mm")
        d.text((PX0, 250 + hy), s["title"], font=fit(s["title"], blk, 92, PX1 - PX0), fill=NAVY, anchor="lm")
        n = len(s["rows"]); span = max(2.4, dur - 3.2)
        for j, (label, btn) in enumerate(s["rows"]):
            t0 = (0.45 if i else 0.0) + j * span / n * 0.8
            p = ease((t - t0) / 0.5) if (i or j) else 1.0
            if p <= 0: continue
            y0 = 340 + j * 172; off = int((1 - p) * 420)
            key = j == s["key"]
            panel(im, (PX0 + off, y0, PX1 + off, y0 + 146), 28, WHITE); d = ImageDraw.Draw(im)
            if key: d.rounded_rectangle((PX0 + off, y0, PX1 + off, y0 + 146), 28, outline=BLUE, width=5)
            d.rounded_rectangle((PX0 + 30 + off, y0 + 33, PX0 + 110 + off, y0 + 113), 20, fill=(228, 238, 255) if not key else BLUE)
            d.text((PX0 + 70 + off, y0 + 71), str(j + 1), font=xb(44), fill=BLUE if not key else WHITE, anchor="mm")
            bw = 0
            if btn:
                bf = sb(38); bw = int(tl(btn, bf)) + 70
                bx1 = PX1 - 30 + off; bx0 = bx1 - bw
                pu = 0.5 + 0.5 * math.sin(tg * 4.5)
                tc = t - (t0 + 1.5)                          # click moment
                g = int(5 * pu) if p >= 1 else 0
                d.rounded_rectangle((bx0 - g, y0 + 36 - g, bx1 + g, y0 + 110 + g), 18, fill=BLUE if tc < 0 or tc > 0.18 else (0, 70, 160))
                d.text(((bx0 + bx1) // 2, y0 + 72), btn, font=bf, fill=WHITE, anchor="mm")
                if 0 < tc < 0.8:
                    rr = 30 + 150 * ease(tc / 0.8); al = int(150 * (1 - tc / 0.8))
                    rip = Image.new("RGBA", (int(rr * 2 + 12), int(rr * 2 + 12)), (0, 0, 0, 0))
                    ImageDraw.Draw(rip).ellipse((4, 4, rr * 2 + 4, rr * 2 + 4), outline=BLUE + (al,), width=7)
                    im.paste(rip, (int((bx0 + bx1) // 2 - rr - 6), int(y0 + 72 - rr - 6)), rip); d = ImageDraw.Draw(im)
                pp = ease((t - (t0 + 0.6)) / 0.8)
                if pp > 0 and p >= 1:
                    tx, ty = (bx0 + bx1) // 2 + 10, y0 + 78
                    pointer(d, int(tx + (1 - pp) * 240), int(ty + (1 - pp) * 200))
            d.text((PX0 + 140 + off, y0 + 71), label, font=fit(label, xb if key else sb, 48 if key else 44, PX1 - PX0 - 190 - bw - (30 if btn else 60)), fill=NAVY if key else INK, anchor="lm")
            if not btn: d.text((PX1 - 50 + off, y0 + 68), "›", font=sb(54), fill=MUTE, anchor="mm")
        pw = ease((t - ((0.45 if i else 0.0) + span * 0.92)) / 0.6)
        if pw > 0:
            yo = int((1 - pw) * 30)
            d.rounded_rectangle((PX0, 880 + yo, PX1, 990 + yo), 26, fill=(226, 238, 255))
            d.ellipse((PX0 + 28, 913 + yo, PX0 + 72, 957 + yo), fill=BLUE); d.text((PX0 + 50, 934 + yo), "i", font=blk(32), fill=WHITE, anchor="mm")
            fw, wl = wrap(s["why"], sb, 36, PX1 - PX0 - 130, lines=2)
            for j, ln in enumerate(wl): d.text((PX0 + 96, 935 + yo + (j - (len(wl) - 1) / 2) * 44), ln, font=fw, fill=NAVY, anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im = base(tg); d = ImageDraw.Draw(im)
    ring(im, d, t, tg, min(1.0, t / 0.9)); d = ImageDraw.Draw(im); stepper(d, 4, 1, True)
    d.rounded_rectangle((PX0, 120, PX0 + 180, 180), 30, fill=GREEN); d.text((PX0 + 90, 150), "RECAP", font=xb(30), fill=WHITE, anchor="mm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = 215 + k * 128; off = int((1 - p) * 300)
        panel(im, (PX0 + off, y, PX1 + off, y + 108), 24, WHITE, shadow=False); d = ImageDraw.Draw(im)
        d.ellipse((PX0 + 26 + off, y + 22, PX0 + 90 + off, y + 86), fill=GREEN); check(d, PX0 + 58 + off, y + 54, 24, ease((t - 0.5 - k * 0.3) / 0.4), WHITE, 7)
        d.text((PX0 + 120 + off, y + 54), s["title"].replace('"', ""), font=fit(s["title"], xb, 50, PX1 - PX0 - 170), fill=NAVY, anchor="lm")
    p = ease((t - 1.7) / 0.6)
    if p > 0:
        yo = int((1 - p) * 30)
        d.rounded_rectangle((PX0, 760 + yo, PX1, 990 + yo), 30, fill=NAVY)
        d.text((PX0 + 50, 835 + yo), "Which fix worked for you?", font=blk(66), fill=WHITE, anchor="lm")
        d.text((PX0 + 50, 925 + yo), "Comment below  ·  full guide linked in the description", font=sb(36), fill=(180, 200, 255), anchor="lm")
    return im

def bed_ep(tt):
    chords = ((174.61, 220.0, 261.63, 329.63), (146.83, 220.0, 261.63, 349.23), (196.0, 246.94, 293.66, 392.0), (130.81, 196.0, 246.94, 329.63))  # Fmaj7 Dm7 G C maj7
    bar = 3.6; idx = (tt // bar).astype(int) % 4; ph = tt % bar; out = np.zeros_like(tt)
    for j in range(4):
        f = np.array([c[j] for c in chords])[idx]
        out += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-ph * 2)) * np.minimum(1, ph / 0.03) * np.exp(-ph * 0.7) * 0.22
    st = 0.45; on = tt % st; k = (tt // st).astype(int)
    pat = np.array((2, 3, 1, 3, 2, 0, 3, 1))[k % 8]
    fp = np.array([[c[j] for j in range(4)] for c in chords])[idx, pat] * 2
    pl = np.sin(2 * np.pi * fp * tt) * np.exp(-on * 9) * 0.3 * ((k % 2) == 0)
    return out + pl

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "EN"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "EN"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_ep, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
