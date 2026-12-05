"""Night network-route theme (voice chat connection errors, e.g. Discord No Route / RTC Connecting).
Usage: discord_make.py <key> <EN|JA> [all|long|short]
Look: midnight violet with soft mint/coral glows, faint dot grid, slow push-in zoom, equalizer bars along the bottom.
Palette: violet night / mint / coral / amber / off-white. Fonts: Montserrat ExtraBold + DM Sans + Liberation Mono.
Layout: route diagram across the top (PC > firewall > router > VPN > voice server); the faulty link is red and dashed
until the fix ticks, then turns mint with packets flowing. Step number tile + title slide in from the left, menu path is
typed out in a console box (key item gets an amber highlight that zooms and pulses), error code lives in a
'voice status' pill bottom-left with a pulsing red dot, 'why' text fades in beside it.
Short: status pill on top, compact route strip, big step card with typed path, segmented progress bar."""
import sys, os, subprocess, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from discord_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/discord_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
_fc = {}
def _var(path, size, wght):
    k = (path, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        try: f.set_variation_by_axes([wght] if "Montserrat" in path else [14, wght])
        except Exception:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _fc[k] = f
    return _fc[k]
def disp(s): return _var(f"{GF}/montserrat/Montserrat[wght].ttf", s, 800)
def body(s): return _var(f"{GF}/dmsans/DMSans[opsz,wght].ttf", s, 600)
def mono(s): return ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", s)

NIGHT = (18, 14, 34); NIGHT2 = (32, 26, 58); INK = (12, 10, 24); WHITE = (240, 238, 250)
MINT = (72, 232, 164); CORAL = (255, 96, 102); AMBER = (255, 192, 72); LAV = (150, 140, 200); DIM = (110, 104, 150)
SR = 24000; FPS = 30

def ease(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)
def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 14 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)
def wrap(text, ff, size, maxw, lines=2):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while True:
        f = ff(size); out = [""]
        for w in text.split():
            tl = (out[-1] + " " + w).strip()
            if d.textlength(tl, font=f) <= maxw: out[-1] = tl
            else: out.append(w)
        if len(out) <= lines or size < 20: return f, out
        size -= 2

def check(d, cx, cy, sz, p, col, w=10):
    if p <= 0: return
    a = (cx - sz * 0.5, cy); b = (cx - sz * 0.12, cy + sz * 0.38); c = (cx + sz * 0.55, cy - sz * 0.45)
    p1 = min(1, p / 0.4)
    d.line([a, (a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)], fill=col, width=w)
    if p > 0.4:
        p2 = (p - 0.4) / 0.6; d.line([b, (b[0] + (c[0] - b[0]) * p2, b[1] + (c[1] - b[1]) * p2)], fill=col, width=w)

def night(W, H, seed=3, blobs=((0.82, 0.18, MINT), (0.12, 0.85, CORAL), (0.55, 0.55, (120, 90, 255)))):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    base = np.array(NIGHT2, np.float32) * (1 - r[..., None] * 0.9) + np.array(INK, np.float32) * (r[..., None] * 0.9)
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    for bx, by, col in blobs:
        rr = int(min(W, H) * 0.35)
        gd.ellipse((W * bx - rr, H * by - rr, W * bx + rr, H * by + rr), fill=tuple(int(c * 0.22) for c in col))
    glow = glow.filter(ImageFilter.GaussianBlur(min(W, H) // 7))
    arr = np.array(im).astype(np.int16) + np.array(glow).astype(np.int16)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for y in range(20, H, 44):
        for x in range(20 + (y // 44 % 2) * 22, W, 44):
            d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=(52, 46, 86))
    rng = np.random.default_rng(seed); arr = np.array(im).astype(np.int16)
    arr += rng.integers(-2, 3, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def push(bg, W, H, f):
    # slow push-in zoom, very slight drift
    z = 1.0 + 0.06 * f; bw, bh = bg.size
    cw, ch = int(bw / z), int(bh / z); x0 = int((bw - cw) * (0.5 + 0.1 * math.sin(f * 3))); y0 = (bh - ch) // 2
    return bg.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)

def eq(im, t, W, H, n=64, hmax=44, col=(90, 70, 170)):
    d = ImageDraw.Draw(im); bw = W / n
    for k in range(n):
        h = hmax * (0.25 + 0.75 * abs(math.sin(t * (2.1 + (k % 7) * 0.37) + k * 0.9)) * (0.5 + 0.5 * math.sin(k * 0.21 + t)))
        d.rectangle((k * bw + 3, H - h, (k + 1) * bw - 3, H), fill=col)

# ---------- icons (generic primitives) ----------
def icon(d, kind, cx, cy, s, col):
    w = max(3, int(s * 0.06))
    if kind == 0:  # monitor
        d.rounded_rectangle((cx - s * .42, cy - s * .32, cx + s * .42, cy + s * .2), int(s * .05), outline=col, width=w)
        d.line([(cx, cy + s * .2), (cx, cy + s * .34)], fill=col, width=w); d.line([(cx - s * .2, cy + s * .36), (cx + s * .2, cy + s * .36)], fill=col, width=w)
    elif kind == 1:  # brick wall
        for r in range(3):
            y0 = cy - s * .3 + r * s * .2
            off = 0 if r % 2 == 0 else s * .14
            for c in range(3):
                x0 = cx - s * .42 + off + c * s * .28
                if x0 + s * .26 > cx + s * .44: continue
                d.rectangle((x0, y0, x0 + s * .24, y0 + s * .16), outline=col, width=max(2, w - 1))
    elif kind == 2:  # router
        d.rounded_rectangle((cx - s * .4, cy, cx + s * .4, cy + s * .24), int(s * .05), outline=col, width=w)
        for x in (-.25, .25):
            d.line([(cx + s * x, cy), (cx + s * x * 1.3, cy - s * .34)], fill=col, width=w)
        for k in range(3): d.ellipse((cx - s * .26 + k * s * .14 - 4, cy + s * .12 - 4, cx - s * .26 + k * s * .14 + 4, cy + s * .12 + 4), fill=col)
    elif kind == 3:  # padlock
        d.arc((cx - s * .2, cy - s * .38, cx + s * .2, cy + s * .02), 180, 360, fill=col, width=w)
        d.line([(cx - s * .2, cy - s * .18), (cx - s * .2, cy - s * .02)], fill=col, width=w)
        d.line([(cx + s * .2, cy - s * .18), (cx + s * .2, cy - s * .02)], fill=col, width=w)
        d.rounded_rectangle((cx - s * .32, cy - s * .04, cx + s * .32, cy + s * .34), int(s * .06), outline=col, width=w)
        d.ellipse((cx - 6, cy + s * .1 - 6, cx + 6, cy + s * .1 + 6), fill=col)
    else:  # server rack + waves
        for r in range(3):
            y0 = cy - s * .34 + r * s * .22
            d.rounded_rectangle((cx - s * .34, y0, cx + s * .34, y0 + s * .18), int(s * .04), outline=col, width=w)
            d.ellipse((cx + s * .2 - 5, y0 + s * .09 - 5, cx + s * .2 + 5, y0 + s * .09 + 5), fill=col)

def route(im, x0, x1, y, ns, cur_focus, cur_link, fixed_links, broken_p, t, label_size=26, show_labels=True):
    """broken_p: 0 = link still broken, 1 = repaired."""
    d = ImageDraw.Draw(im)
    N = len(S["nodes"]); xs = [x0 + (x1 - x0) * k / (N - 1) for k in range(N)]
    for k in range(N - 1):
        a = xs[k] + ns * .55; b = xs[k + 1] - ns * .55
        good = k in fixed_links or (k == cur_link and broken_p >= 1)
        if k == cur_link and broken_p < 1:
            # dashed red with X, morphing to mint
            col = CORAL if broken_p <= 0 else tuple(int(CORAL[j] + (MINT[j] - CORAL[j]) * broken_p) for j in range(3))
            seg = 22
            xx = a
            while xx < b:
                d.line([(xx, y), (min(b, xx + seg * (0.5 + 0.5 * broken_p) + seg * .5 * broken_p), y)], fill=col, width=8); xx += seg * 2 - seg * broken_p
            if broken_p < 0.5:
                mx = (a + b) / 2; r = 22; pulse = 1 + 0.15 * math.sin(t * 8)
                d.ellipse((mx - r * pulse, y - r * pulse, mx + r * pulse, y + r * pulse), fill=INK, outline=CORAL, width=4)
                d.line([(mx - 9, y - 9), (mx + 9, y + 9)], fill=CORAL, width=5); d.line([(mx - 9, y + 9), (mx + 9, y - 9)], fill=CORAL, width=5)
        else:
            col = MINT if good else (70, 62, 110)
            d.line([(a, y), (b, y)], fill=col, width=8)
            if good:
                for q in range(3):
                    px = a + ((t * 0.7 + q / 3) % 1) * (b - a)
                    d.ellipse((px - 7, y - 7, px + 7, y + 7), fill=WHITE)
    for k in range(N):
        cx = xs[k]; foc = k in cur_focus
        if foc:
            pr = ns * (0.62 + 0.08 * math.sin(t * 5))
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse((cx - pr * 1.2, y - pr * 1.2, cx + pr * 1.2, y + pr * 1.2), fill=AMBER + (90,))
            g = g.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(g) if im.mode == "RGBA" else im.paste(g, (0, 0), g)
            d = ImageDraw.Draw(im)
        if k == N - 1:  # voice waves from server
            for q in range(3):
                ph = (t * 0.5 + q / 3) % 1; rr = ns * (0.55 + ph * 0.6)
                c = tuple(int(v * (1 - ph) + NIGHT[j] * ph) for j, v in enumerate(LAV))
                d.arc((cx - rr, y - rr, cx + rr, y + rr), -50, 50, fill=c, width=4)
        d.rounded_rectangle((cx - ns / 2, y - ns / 2, cx + ns / 2, y + ns / 2), int(ns * .22), fill=NIGHT2 if not foc else (60, 46, 30),
                            outline=AMBER if foc else (90, 80, 140), width=5 if foc else 3)
        icon(d, k, cx, y, ns * .8, AMBER if foc else LAV)
        if show_labels:
            d.text((cx, y + ns / 2 + 30), S["nodes"][k], font=body(label_size), fill=WHITE if foc else DIM, anchor="mm")

def status(im, x, y, w, h, t, ok_p=0.0):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(14, 10, 26, 240), outline=CORAL + (255,), width=4)
    pulse = 0.5 + 0.5 * math.sin(t * 5); r = h * 0.16
    cx = h * 0.42; cy = h / 2
    ld.ellipse((cx - r * 1.9, cy - r * 1.9, cx + r * 1.9, cy + r * 1.9), fill=CORAL + (int(70 * pulse),))
    ld.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CORAL + (255,))
    ld.text((h * 0.8, h * 0.30), S["ui"]["status"], font=body(int(h * 0.20)), fill=LAV + (255,), anchor="lm")
    ld.text((h * 0.8, h * 0.66), S["hook"]["code"], font=fit(S["hook"]["code"], mono, int(h * 0.30), w - h * 0.8 - 30), fill=WHITE + (255,), anchor="lm")
    im.paste(lay, (int(x), int(y)), lay)

def typed_path(im, box, rows, keyrc, t, t0, cps=34, fsize=44, first=False, ok_label=True):
    """typewriter menu path; returns time when typing finishes."""
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), 22, fill=(10, 8, 20, 225), outline=(80, 70, 130, 255), width=3)
    for k, c in enumerate((CORAL, AMBER, MINT)): ld.ellipse((26 + k * 30, 22, 44 + k * 30, 40), fill=c + (255,))
    im.paste(lay, (x0, y0), lay); d = ImageDraw.Draw(im)
    sep = "  ›  "; lines = [sep.join(r) for r in rows]
    maxw = x1 - x0 - 120
    fz = fsize
    while fz > 22 and max(d.textlength("> " + l, font=mono(fz)) for l in lines) > maxw: fz -= 2
    f = mono(fz)
    total = sum(len(l) for l in lines); shown = total if first and False else int((t - t0) * cps)
    t_done = t0 + total / cps
    yy = y0 + 70 + fz // 2; acc = 0
    kr, kc = keyrc
    for r, l in enumerate(lines):
        n = max(0, min(len(l), shown - acc)); acc += len(l)
        xs = x0 + 50
        d.text((xs, yy), ">", font=f, fill=MINT, anchor="lm"); xs += d.textlength("> ", font=f)
        if r == kr and t >= t_done:
            pre = sep.join(rows[r][:kc]) + (sep if kc > 0 else ""); kx = xs + d.textlength(pre, font=f)
            kw = d.textlength(rows[r][kc], font=f); q = ease((t - t_done) / 0.35)
            z = 1 + 0.08 * q + 0.02 * math.sin(t * 7) * q; pad = 14 * z
            cx = kx + kw / 2
            d.rounded_rectangle((cx - kw * z / 2 - pad, yy - fz * .75 * z, cx + kw * z / 2 + pad, yy + fz * .75 * z), 12, fill=AMBER)
        part = l[:n]
        # draw char runs with key coloured
        d.text((xs, yy), part, font=f, fill=WHITE, anchor="lm")
        if r == kr and t >= t_done:
            d.text((kx, yy), rows[r][kc], font=f, fill=INK, anchor="lm")
            q = ease((t - t_done - 0.2) / 0.4)
            if q > 0:
                bx = cx + kw * z / 2 + pad + 40
                d.ellipse((bx - 26, yy - 26, bx + 26, yy + 26), fill=MINT); check(d, bx, yy, 28, q, INK, 6)
        if n < len(l) and n > 0 and int(t * 3) % 2 == 0:
            cxp = xs + d.textlength(part, font=f); d.rectangle((cxp + 4, yy - fz * .5, cxp + 4 + fz * .5, yy + fz * .5), fill=MINT)
        yy += int(fz * 1.9)
    return t_done

# ---------- long-form ----------
W, H = 1920, 1080
BG = night(W, H)
steps = S["steps"]; n = len(steps)

def header(im, i, title, t, first, label=None):
    p = 1 if first else ease(t / 0.45)
    d = ImageDraw.Draw(im); ox = int(-260 * (1 - p))
    d.rounded_rectangle((90 + ox, 400, 250 + ox, 540), 28, fill=MINT)
    d.text((170 + ox, 432), label or S["ui"]["fix"], font=body(26), fill=INK, anchor="mm")
    d.text((170 + ox, 486), f"{i + 1:02d}", font=disp(70), fill=INK, anchor="mm")
    f, ll = wrap(title, disp, 62, 1500, 1)
    d.text((290 + ox + 3, 470 + 3), ll[0], font=f, fill=INK, anchor="lm"); d.text((290 + ox, 470), ll[0], font=f, fill=WHITE, anchor="lm")
    d.text((W - 90, 60), S["app"], font=body(30), fill=LAV, anchor="rm")

def why(im, txt, label, t, start, box=(820, 905, 1830, 1025)):
    pa = ease((t - start) / 0.5)
    if pa <= 0: return
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), 20, fill=(28, 22, 50, int(230 * pa)))
    ld.rectangle((0, 18, 8, y1 - y0 - 18), fill=MINT + (int(255 * pa),))
    ld.text((32, 28), label, font=body(24), fill=MINT + (int(255 * pa),), anchor="lm")
    f, ll = wrap(txt, body, 32, x1 - x0 - 70, 2)
    yy = 66 if len(ll) > 1 else 74
    for l in ll: ld.text((32, yy), l, font=f, fill=WHITE + (int(255 * pa),), anchor="lm"); yy += 38
    im.paste(lay, (x0, y0), lay)

def step_draw(i, s, t, D):
    tg = seg_start[i] + t
    im = push(BG, W, H, tg / total_dur); eq(im, tg, W, H)
    t0 = -len("  ›  ".join(s["rows"][0])) / 34 if i == 0 else 0.6
    t_done_est = t0 + sum(len("  ›  ".join(r)) for r in s["rows"]) / 34
    fix_p = ease((t - t_done_est - 0.3) / 0.6)
    route(im, 230, 1690, 200, 130, s["focus"], s["link"], set(steps[k]["link"] for k in range(i)), fix_p, tg)
    header(im, i, s["title"], t, i == 0)
    typed_path(im, (90, 580, 1830, 860), s["rows"], s["key"], t, t0)
    status(im, 90, 905, 700, 120, tg)
    why(im, s["why"], S["ui"]["why"], t, max(1.0, min(D * 0.5, t_done_est + 0.4)))
    return im

def outro_draw(t, D):
    tg = seg_start[n] + t
    im = push(BG, W, H, tg / total_dur); eq(im, tg, W, H, col=(40, 120, 100))
    route(im, 230, 1690, 200, 130, [], -1, set(range(4)), 1, tg)
    d = ImageDraw.Draw(im)
    tf = fit(S["outro"]["title"], disp, 60, 1700)
    d.text((W // 2, 450), S["outro"]["title"], font=tf, fill=WHITE, anchor="mm")
    for k, s in enumerate(steps):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        cx = 300 + k * 440; cy = 620
        z = 0.7 + 0.3 * p
        d.rounded_rectangle((cx - 190 * z, cy - 90 * z, cx + 190 * z, cy + 90 * z), 26, fill=NIGHT2, outline=MINT, width=4)
        d.ellipse((cx - 34, cy - 70, cx + 34, cy - 2), fill=MINT); check(d, cx, cy - 36, 36, min(1, p * 1.3), INK, 7)
        d.text((cx, cy + 42), s["short"], font=fit(s["short"], disp, 40, 330), fill=WHITE, anchor="mm")
    status(im, 90, 905, 700, 120, tg)
    pg = ease((t - 1.4) / 0.4)
    if pg > 0:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((90, 790, 520, 860), 35, fill=MINT)
        d.text((305, 825), S["ui"]["ok"], font=body(30), fill=INK, anchor="mm")
    why(im, S["outro"]["tip"], S["ui"]["tip"], t, 1.0)
    return im

# ---------- TTS ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
G = None
if lang == "JA":
    from misaki import ja; G = ja.JAG2P()
def say(txt):
    if G:
        r = G(txt); ph = r[0] if isinstance(r, tuple) else r
        a, _ = K.create(ph, voice=S["voice"], speed=S["speed"], is_phonemes=True)
    else:
        a, _ = K.create(txt, voice=S["voice"], speed=S["speed"], lang="en-us")
    return a
def seg(a, lead, tail): return np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(tail * SR))])

def music(tt, db):
    # lo-fi night bed: soft electric-piano style plucks over a warm sine bass, light hi-hat ticks
    prog = ((130.81, 164.81, 196.0, 246.94), (110.0, 130.81, 164.81, 196.0), (87.31, 110.0, 130.81, 164.81), (98.0, 123.47, 146.83, 174.61))
    bar = 2.8; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    out = np.zeros_like(tt)
    for j in range(4):
        f = np.array([p[j] for p in prog])[idx]
        on = (ph - j * 0.18).clip(0)
        out += np.sin(2 * np.pi * f * tt) * np.exp(-on * 1.6) * (ph >= j * 0.18)
    bass = np.sin(2 * np.pi * np.array([p[0] for p in prog])[idx] / 2 * tt) * 0.5
    hp = tt % 0.35; hat = np.random.default_rng(1).standard_normal(len(tt)) * np.exp(-hp * 60) * 0.08
    return (out / 4 * 0.9 + bass * 0.6 + hat) * 10 ** (db / 20)

def render(name, Wd, Hd, segs, drawers, music_db):
    global seg_start, total_dur
    durs = [len(a) / SR for a in segs]
    seg_start = [sum(durs[:k]) for k in range(len(durs))]; total_dur = sum(durs)
    v = np.concatenate(segs); tt = np.arange(len(v)) / SR
    env = np.minimum(1, np.minimum(tt / 1.0, (tt[-1] - tt) / 1.2))
    m = v * 0.95 + music(tt, music_db) * env; m = m / np.abs(m).max() * 0.89
    sf.write(f"{T}/{name}.wav", m, SR)
    out = f"{O}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Hd}", "-r", str(FPS), "-i", "-",
                          "-i", f"{T}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out + ".part.mp4"],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    nf = int(math.ceil(total_dur * FPS)); k = 0
    for fi in range(nf):
        tg = fi / FPS
        while k < len(durs) - 1 and tg >= seg_start[k + 1]: k += 1
        tl = tg - seg_start[k]
        im = drawers[k](tl, durs[k]).convert("RGB")
        if fi == 0 or fi % (FPS * 4) == 0 or abs(tl - durs[k] * 0.85) < 0.5 / FPS: im.save(f"{T}/{name}_f{fi:05d}.jpg", quality=80)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.replace(out + ".part.mp4", out)
    return out, total_dur, seg_start

ONLY = sys.argv[3] if len(sys.argv) > 3 else "all"
if ONLY in ("all", "long"):
    parts, drawers = [], []
    for i, s in enumerate(steps):
        txt = (S["hook"]["say"] + " " + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, i=i, s=s: step_draw(i, s, t, D))
    parts.append(seg(say(S["outro"]["say"]), 0.25, 0.8)); drawers.append(outro_draw)
    lo, ltot, lmarks = render(f"{key}_{lang}", W, H, parts, drawers, -30)
    print("long", round(ltot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in lmarks])

# ---------- thumbnail ----------
def thumb():
    TW, TH = 1280, 720
    im = night(TW, TH, seed=11, blobs=((0.85, 0.3, CORAL), (0.1, 0.9, MINT), (0.5, 0.5, (120, 90, 255)))); d = ImageDraw.Draw(im)
    th = S["thumb"]
    d.rounded_rectangle((60, 50, 560, 120), 35, fill=MINT)
    d.text((310, 86), th["chip"], font=fit(th["chip"], disp, 38, 460), fill=INK, anchor="mm")
    f = fit(th["big"], disp, 190, 1150)
    d.text((66, 262), th["big"], font=f, fill=INK, anchor="lm"); d.text((58, 254), th["big"], font=f, fill=CORAL, anchor="lm")
    f2 = fit(th["second"], disp, 96, 820)
    d.text((62, 405), th["second"], font=f2, fill=AMBER, anchor="lm")
    # broken route icon
    y = 560; a, b = 160, 640
    for cx, kind in ((a, 0), (b, 4)):
        d.rounded_rectangle((cx - 75, y - 75, cx + 75, y + 75), 32, fill=NIGHT2, outline=LAV, width=5); icon(d, kind, cx, y, 120, LAV)
    xx = a + 95
    while xx < b - 95: d.line([(xx, y), (min(b - 95, xx + 24), y)], fill=CORAL, width=10); xx += 44
    mx = (a + b) / 2; d.ellipse((mx - 34, y - 34, mx + 34, y + 34), fill=INK, outline=CORAL, width=5)
    d.line([(mx - 14, y - 14), (mx + 14, y + 14)], fill=CORAL, width=7); d.line([(mx - 14, y + 14), (mx + 14, y - 14)], fill=CORAL, width=7)
    st = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 416, 146), 30, fill=MINT, outline=WHITE, width=6)
    sd.text((210, 76), th["stamp"], font=fit(th["stamp"], disp, 86, 380), fill=INK, anchor="mm")
    st = st.rotate(-5, expand=True, resample=Image.BICUBIC); im.paste(st, (790, 470), st)
    d.text((1220, 680), th["sub"], font=body(36), fill=LAV, anchor="rm")
    im.save(f"{O}/discord_{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = night(SW, SH, seed=21, blobs=((0.8, 0.12, MINT), (0.15, 0.7, CORAL), (0.5, 0.45, (120, 90, 255))))
sh = S["short"]; items = sh["items"]
LINKS = [1, 2, 0]; FOCUS = [[2, 0], [3], [1]]

def short_draw(k, t, D, cta=False, first=False):
    si = len(items) if cta else k
    tg = seg_start[si] + t
    im = push(SBG, SW, SH, tg / total_dur); eq(im, tg, SW, SH, n=32, hmax=70)
    status(im, 50, 110, 980, 170, tg)
    d = ImageDraw.Draw(im)
    if not cta:
        p = 1 if first else ease(t / 0.35)
        fixed = set(LINKS[:k])
        route(im, 130, 950, 470, 120, FOCUS[k], LINKS[k], fixed, ease((t - D * 0.55) / 0.5), tg, show_labels=False)
        d = ImageDraw.Draw(im)
        oy = int(220 * (1 - p))
        d.rounded_rectangle((50, 680 + oy, 1030, 1080 + oy), 40, fill=NIGHT2, outline=AMBER, width=5)
        d.rounded_rectangle((90, 720 + oy, 250, 880 + oy), 30, fill=MINT)
        d.text((170, 800 + oy), f"{k + 1:02d}", font=disp(84), fill=INK, anchor="mm")
        f, ll = wrap(items[k][0], disp, 70, 720, 2)
        yy = 800 + oy - (len(ll) - 1) * 40
        for l in ll: d.text((290, yy), l, font=f, fill=WHITE, anchor="lm"); yy += 82
        d.text((SW // 2, 1000 + oy), S["app"], font=body(36), fill=LAV, anchor="mm")
        parts = [x.strip() for x in items[k][2].split("›")]
        typed_path(im, (50, 1140, 1030, 1420), [parts], (0, len(parts) - 1), t, -len("  ›  ".join(parts)) / 40 + 0.4 if first else 0.4, cps=40, fsize=46)
    else:
        p = ease(t / 0.4)
        route(im, 130, 950, 470, 120, [], -1, set(range(4)), 1, tg, show_labels=False)
        d = ImageDraw.Draw(im)
        cx, cy, r = SW // 2, 860, 190
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MINT); check(d, cx, cy, 190, p, INK, 26)
        st = Image.new("RGBA", (980, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 976, 246), 40, fill=AMBER, outline=WHITE, width=6)
        sd.text((490, 92), sh["cta"][0], font=fit(sh["cta"][0], disp, 64, 900), fill=INK, anchor="mm")
        sd.text((490, 176), sh["cta"][1], font=fit(sh["cta"][1], body, 46, 900), fill=INK, anchor="mm")
        z = 0.85 + 0.15 * p; st = st.resize((int(980 * z), int(250 * z)))
        im.paste(st, (SW // 2 - st.width // 2, 1280 - st.height // 2), st)
    # segmented progress
    d = ImageDraw.Draw(im)
    cur = len(items) if cta else k
    segw = (980 - 30 * (len(items) - 1)) / len(items)
    for j, it in enumerate(items):
        x0 = 50 + j * (segw + 30); y0 = 1530
        d.rounded_rectangle((x0, y0, x0 + segw, y0 + 26), 13, fill=(50, 44, 84))
        fr = 1 if j < cur else (min(1, t / max(0.1, D)) if j == cur else 0)
        if fr > 0: d.rounded_rectangle((x0, y0, x0 + max(26, segw * fr), y0 + 26), 13, fill=MINT if j < cur else AMBER)
        d.text((x0 + segw / 2, y0 + 70), it[0].split()[0] if False else ["Restart", "VPN", "Firewall"][j] if len(items) == 3 else str(j + 1),
               font=body(36), fill=WHITE if j <= cur else DIM, anchor="mm")
    return im

if ONLY in ("all", "short"):
    sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(0, t, D, first=True)]
    for i in range(1, len(items)):
        sp.append(seg(say(items[i][1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i, t, D))
    sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
    so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -28)
    print("short", round(stot, 1))
