"""Retro sci-fi field terminal theme (ARC Raiders style extraction shooter errors).
Usage: arc_make.py <key> <EN|JA> [all|long|short]
Look: dusk sky gradient (navy to burnt orange), striped retro sun, layered hill silhouettes, drifting dust, scanlines,
cream / orange / teal / mustard palette, Archivo Black + Fira Sans + Anonymous Pro.
Layout: step rail on the left, big step title top, error code as a tilted stamp top-right, menu path as chips that
slide in one by one (key chip zooms, pulses and gets a tick), folder path in a mono pill, 'why it works' ticker at bottom.
Short: code tag on top, big step dial, chip path card, three-dot progress at the bottom."""
import sys, os, subprocess, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from arc_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/arc_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
def disp(s): return ImageFont.truetype(f"{GF}/archivoblack/ArchivoBlack-Regular.ttf", s)
_ff = {}
def body(s, bold=True):
    k = (s, bold)
    if k not in _ff:
        import glob
        fs = sorted(glob.glob(f"{GF}/firasans/FiraSans-*.ttf"))
        pick = [f for f in fs if ("SemiBold.ttf" if bold else "Medium.ttf") in f] or [f for f in fs if "Bold" in f] or fs
        _ff[k] = ImageFont.truetype(pick[0], s)
    return _ff[k]
def mono(s):
    import glob
    fs = sorted(glob.glob(f"{GF}/anonymouspro/*Bold*.ttf")) or sorted(glob.glob(f"{GF}/anonymouspro/*.ttf"))
    return ImageFont.truetype(fs[0], s)
NAVY = (16, 22, 36); NAVY2 = (26, 34, 52); CREAM = (246, 236, 214); ORG = (240, 116, 44); TEAL = (40, 176, 168)
MUST = (246, 196, 64); DIM = (150, 150, 160); RED = (226, 70, 56)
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

def dusk(W, H, sunx=0.72, suny=0.50, seed=5):
    a = np.zeros((H, W, 3), np.float32)
    top = np.array([14, 20, 40], np.float32); mid = np.array([92, 48, 72], np.float32); low = np.array([236, 120, 52], np.float32)
    t = np.linspace(0, 1, H)[:, None]
    col = np.where(t < 0.55, top + (mid - top) * (t / 0.55), mid + (low - mid) * ((t - 0.55) / 0.45))
    a[:] = col[:, None, :] if col.ndim == 2 else col
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # striped retro sun
    r = int(H * 0.26); cx, cy = int(W * sunx), int(H * suny)
    sun = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sun); sd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    for k in range(7):
        yy = cy + int(r * 0.15) + k * int(r * 0.13); sd.rectangle((0, yy, W, yy + 4 + k * 3), fill=0)
    sunc = Image.new("RGB", (W, H), (250, 170, 70))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(r // 2))
    im = Image.composite(Image.new("RGB", (W, H), (255, 150, 80)), im, glow)
    im = Image.composite(sunc, im, sun); d = ImageDraw.Draw(im)
    # hills
    rng = np.random.default_rng(seed)
    for layer, (base, colr) in enumerate(((0.70, (70, 40, 66)), (0.80, (42, 28, 50)), (0.90, (22, 18, 34)))):
        pts = [(0, H)]; ph = rng.uniform(0, 6)
        for x in range(0, W + 40, 40):
            y = H * base + math.sin(x / W * 6 + ph) * H * 0.03 + math.sin(x / W * 17 + ph * 2) * H * 0.012
            pts.append((x, y))
        pts.append((W, H)); d.polygon(pts, fill=colr)
    # antenna towers on far ridge (generic)
    for x in (int(W * 0.18), int(W * 0.46)):
        y0 = int(H * 0.69); d.line([(x, y0), (x, y0 - 90)], fill=(60, 36, 58), width=5)
        d.line([(x - 22, y0 - 60), (x + 22, y0 - 60)], fill=(60, 36, 58), width=4)
    arr = np.array(im).astype(np.int16)
    arr[::4] = (arr[::4] * 0.9).astype(np.int16)  # scanlines
    arr += rng.integers(-3, 4, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

DUST = np.random.default_rng(9).random((60, 4))
def dust(im, t, W, H):
    d = ImageDraw.Draw(im)
    for x0, y0, sp, sz in DUST:
        x = (x0 * W + t * (20 + sp * 40)) % W; y = (y0 * H + math.sin(t * 0.6 + x0 * 10) * 12) % H
        s = 1.5 + sz * 2.5; c = int(170 + sz * 70)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(c, c - 20, c - 50))

def pan(bg, W, H, f):
    bw, bh = bg.size; x0 = int((bw - W) * f); y0 = (bh - H) // 2
    return bg.crop((x0, y0, x0 + W, y0 + H))

def panel(im, box, alpha=205, r=26, outline=None):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=NAVY + (alpha,), outline=outline, width=3 if outline else 0)
    im.paste(lay, (x0, y0), lay)

def stamp(im, cx, cy, w, h, t, rot=-6):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=CREAM + (255,), outline=RED + (255,), width=6)
    d.rounded_rectangle((12, 12, w - 13, h - 13), 12, outline=RED + (int(120 + 135 * pulse),), width=3)
    d.text((w // 2, int(h * 0.30)), S["hook"]["line"], font=fit(S["hook"]["line"], body, int(h * 0.20), w - 60), fill=NAVY + (255,), anchor="mm")
    d.text((w // 2, int(h * 0.66)), S["hook"]["code"], font=fit(S["hook"]["code"], disp, int(h * 0.30), w - 50), fill=RED + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

# ---------- long-form ----------
W, H = 1920, 1080
BG = dusk(int(W * 1.10), H)
steps = S["steps"]; n = len(steps)

def rail(im, cur, t):
    d = ImageDraw.Draw(im)
    for k, s in enumerate(steps):
        y0 = 300 + k * 200; act = k == cur; done = k < cur
        fill = ORG if act else (TEAL if done else NAVY2)
        grow = int(14 * math.sin(t * 3) ** 2) if act else 0
        d.rounded_rectangle((50, y0, 230 + grow, y0 + 170), 24, fill=fill, outline=CREAM if act else (70, 80, 100), width=3)
        if done: check(d, 140, y0 + 70, 60, 1, NAVY, 11)
        else: d.text((140, y0 + 72), str(k + 1), font=disp(80), fill=NAVY if act else DIM, anchor="mm")
        d.text((140, y0 + 140), s["short"], font=fit(s["short"], body, 26, 160), fill=NAVY if (act or done) else DIM, anchor="mm")

def chips(im, s, t, D, first):
    d = ImageDraw.Draw(im)
    rows = s["rows"]; kr, kc = s["key"]
    flat = [(r, c) for r in range(len(rows)) for c in range(len(rows[r]))]
    pre = len(rows[0]) if first else 0
    gap = 0.33; t0 = 0.15
    tick_at = t0 + (len(flat) - pre) * gap + 0.5
    y = 400
    for r, row in enumerate(rows):
        fz = 40; d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        widths = [d0.textlength(c, font=body(fz)) + 64 for c in row]
        total = sum(widths) + 70 * (len(row) - 1)
        while total > 1480 and fz > 24:
            fz -= 2; widths = [d0.textlength(c, font=body(fz)) + 64 for c in row]; total = sum(widths) + 70 * (len(row) - 1)
        x = 330
        for c, txt in enumerate(row):
            idx = flat.index((r, c))
            p = 1.0 if idx < pre else ease((t - t0 - (idx - pre) * gap) / 0.35)
            w = widths[c]
            if p > 0:
                ox = int(120 * (1 - p)); a = int(255 * p)
                is_key = (r, c) == (kr, kc)
                z = 1.0
                if is_key and t > tick_at - 0.5:
                    z = 1 + 0.10 * ease((t - tick_at + 0.5) / 0.4) + 0.015 * math.sin(t * 7)
                cw, ch = int(w * z), int(96 * z)
                lay = Image.new("RGBA", (cw + 60, ch + 60), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                if is_key and z > 1.01:
                    g = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                    ImageDraw.Draw(g).rounded_rectangle((20, 20, cw + 40, ch + 40), 30, fill=MUST + (int(150 * (0.6 + 0.4 * math.sin(t * 6))),))
                    lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(14))); ld = ImageDraw.Draw(lay)
                fill = MUST if is_key else CREAM
                ld.rounded_rectangle((30, 30, 30 + cw, 30 + ch), 26, fill=fill + (a,), outline=NAVY + (a,), width=3)
                ld.text((30 + cw // 2, 30 + ch // 2), txt, font=body(int(fz * z)), fill=NAVY + (a,), anchor="mm")
                im.paste(lay, (int(x + w / 2 - cw / 2 - 30 + ox), int(y + 48 - ch / 2 - 30)), lay)
                d = ImageDraw.Draw(im)
                if is_key and t > tick_at:
                    q = ease((t - tick_at) / 0.4); bx = x + w / 2 + cw / 2 + ox - 10; by = y - 2
                    d.ellipse((bx - 30, by - 30, bx + 30, by + 30), fill=TEAL, outline=CREAM, width=3)
                    check(d, bx, by, 32, q, CREAM, 6)
            if c < len(row) - 1:
                nidx = flat.index((r, c + 1))
                pa = 1.0 if nidx < pre else ease((t - t0 - (nidx - pre) * gap) / 0.35)
                if pa > 0:
                    ax = x + w + 35
                    d.text((ax, y + 48), "›", font=disp(64), fill=MUST, anchor="mm")
            x += w + 70
        y += 170
    if s.get("note"):
        pa = ease((t - tick_at + 0.2) / 0.4)
        if pa > 0:
            f = fit(s["note"], mono, 40, 1300)
            lay = Image.new("RGBA", (1460, 84), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((0, 0, 1459, 83), 42, fill=(8, 12, 22, int(240 * pa)), outline=TEAL + (int(255 * pa),), width=3)
            ld.text((40, 42), "FOLDER", font=body(26), fill=TEAL + (int(255 * pa),), anchor="lm")
            ld.text((180, 42), s["note"], font=f, fill=CREAM + (int(255 * pa),), anchor="lm")
            im.paste(lay, (330, 760), lay)

def ticker(im, txt, label, t, D, start):
    pa = ease((t - start) / 0.4)
    if pa <= 0: return
    y0 = 905
    lay = Image.new("RGBA", (1560, 110), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, 1559, 109), 20, fill=(10, 14, 26, int(235 * pa)))
    ld.rounded_rectangle((0, 0, 300, 109), 20, fill=TEAL + (int(255 * pa),))
    ld.text((150, 55), label, font=fit(label, disp, 30, 270), fill=NAVY + (int(255 * pa),), anchor="mm")
    f, ll = wrap(txt, body, 38, 1200, 2)
    n_ = max(1, len(txt)); shown = int(n_ * min(1, (t - start) / 1.2))
    acc = 0; yy = 55 - (len(ll) - 1) * 22
    for l in ll:
        part = l[:max(0, shown - acc)]; acc += len(l) + 1
        ld.text((330, yy), part, font=f, fill=CREAM + (int(255 * pa),), anchor="lm"); yy += 44
    im.paste(lay, (320, y0), lay)

def header(im, i, s, t, first):
    p = 1 if first else ease(t / 0.4)
    d = ImageDraw.Draw(im)
    oy = int(-60 * (1 - p))
    d.rounded_rectangle((320, 80 + oy, 520, 140 + oy), 30, fill=ORG)
    d.text((420, 111 + oy), S["ui"]["fix"].format(i + 1), font=disp(36), fill=NAVY, anchor="mm")
    d.text((545, 111 + oy), S["game"], font=body(34), fill=CREAM, anchor="lm")
    f, ll = wrap(s["title"], disp, 66, 1040, 2)
    yy = 210 + oy
    for l in ll:
        d.text((324, yy + 4), l, font=f, fill=(0, 0, 0), anchor="lm"); d.text((320, yy), l, font=f, fill=CREAM, anchor="lm"); yy += 78

def step_draw(i, s, t, D):
    tg = seg_start[i] + t
    im = pan(BG, W, H, tg / total_dur); dust(im, tg, W, H)
    panel(im, (300, 340, 1880, 880), 190)
    rail(im, i, tg)
    header(im, i, s, t, i == 0)
    chips(im, s, t, D, i == 0)
    ticker(im, s["why"], S["ui"]["why"], t, D, D * 0.45)
    stamp(im, 1640, 150, 460, 190, tg)
    return im

def outro_draw(t, D):
    tg = seg_start[n] + t
    im = pan(BG, W, H, tg / total_dur); dust(im, tg, W, H)
    rail(im, n, tg)
    d = ImageDraw.Draw(im)
    tf = fit(S["outro"]["title"], disp, 70, 1020)
    d.text((324, 154), S["outro"]["title"], font=tf, fill=(0, 0, 0), anchor="lm"); d.text((320, 150), S["outro"]["title"], font=tf, fill=CREAM, anchor="lm")
    panel(im, (300, 300, 1880, 860), 190)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(steps):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        yy = 390 + k * 150; ox = int(80 * (1 - p))
        d.ellipse((360 + ox, yy - 44, 448 + ox, yy + 44), fill=TEAL)
        check(d, 404 + ox, yy, 52, min(1, p * 1.3), NAVY, 9)
        d.text((490 + ox, yy), s["title"], font=fit(s["title"], body, 54, 1300), fill=CREAM, anchor="lm")
    ticker(im, S["outro"]["tip"], S["ui"]["tip"], t, D, 1.1)
    stamp(im, 1640, 150, 460, 190, tg)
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
    # slow synthwave bed: detuned saw-ish pad on a minor progression + soft kick, different from earlier beds
    prog = ((98.0, 116.54, 146.83), (87.31, 110.0, 130.81), (73.42, 110.0, 146.83), (82.41, 98.0, 123.47))
    bar = 2.4; idx = (tt // bar).astype(int) % 4
    pad = np.zeros_like(tt)
    for j in range(3):
        f = np.array([p[j] for p in prog])[idx]
        pad += np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.003 * tt) + 0.2 * np.sin(2 * np.pi * f * 3.01 * tt)
    pad /= 5
    ph = tt % 0.6; kick = np.sin(2 * np.pi * (45 + 60 * np.exp(-ph * 30)) * ph) * np.exp(-ph * 10) * 0.5
    return (pad * 0.8 + kick) * 10 ** (db / 20)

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
    im = dusk(TW, TH, sunx=0.78, suny=0.48, seed=12); d = ImageDraw.Draw(im)
    th = S["thumb"]
    d.text((60, 90), th["top"], font=fit(th["top"], disp, 92, 760), fill=CREAM, anchor="lm")
    d.rounded_rectangle((60, 160, 60 + 470, 230), 35, fill=TEAL)
    d.text((295, 196), th["chip"], font=fit(th["chip"], disp, 40, 430), fill=NAVY, anchor="mm")
    d.text((64, 300), th["label"], font=disp(56), fill=MUST, anchor="lm")
    f = fit(th["code"], disp, 260, 820)
    d.text((70, 470), th["code"], font=f, fill=(0, 0, 0), anchor="lm"); d.text((58, 460), th["code"], font=f, fill=CREAM, anchor="lm")
    st = Image.new("RGBA", (420, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 416, 136), 24, fill=ORG, outline=CREAM, width=6)
    sd.text((210, 72), th["stamp"], font=fit(th["stamp"], disp, 84, 380), fill=NAVY, anchor="mm")
    st = st.rotate(6, expand=True, resample=Image.BICUBIC); im.paste(st, (820, 520), st)
    d.text((64, 650), th["sub"], font=body(44), fill=CREAM, anchor="lm")
    im.save(f"{O}/{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = dusk(int(SW * 1.12), SH, sunx=0.5, suny=0.42, seed=22)
sh = S["short"]; items = sh["items"]

def short_draw(k, t, D, cta=False, first=False):
    si = len(items) if cta else k
    tg = seg_start[si] + t
    im = pan(SBG, SW, SH, tg / total_dur); dust(im, tg, SW, SH)
    stamp(im, SW // 2, 220, 860, 260, tg, rot=-3)
    d = ImageDraw.Draw(im)
    d.text((SW // 2 + 4, 434), S["game"], font=disp(64), fill=NAVY, anchor="mm")
    d.text((SW // 2, 430), S["game"], font=disp(64), fill=CREAM, anchor="mm")
    if not cta:
        p = 1 if first else ease(t / 0.35)
        # dial
        cx, cy, r = SW // 2, 720, 190
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=NAVY, outline=(70, 80, 100), width=22)
        frac = (k + min(1, t / max(0.1, D))) / len(items)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=ORG, width=22)
        d.text((cx, cy - 20), str(k + 1), font=disp(int(200 * (0.75 + 0.25 * p))), fill=CREAM, anchor="mm")
        d.text((cx, cy + 110), S["ui"]["of"].format(k + 1, len(items)), font=body(36), fill=DIM, anchor="mm")
        # card
        oy = int(200 * (1 - p))
        panel(im, (50, 990 + oy, 1030, 1420 + oy), int(225 * p), 34, outline=MUST + (int(255 * p),))
        d = ImageDraw.Draw(im)
        f, ll = wrap(items[k][0], disp, 76, 900, 2)
        yy = 1110 + oy - (len(ll) - 1) * 44
        for l in ll: d.text((SW // 2, yy), l, font=f, fill=MUST, anchor="mm"); yy += 92
        pf = fit(items[k][2], body, 44, 900)
        d.text((SW // 2, 1330 + oy), items[k][2], font=pf, fill=CREAM, anchor="mm")
    else:
        p = ease(t / 0.4)
        cx, cy, r = SW // 2, 760, 200
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TEAL)
        check(d, cx, cy, 200, p, NAVY, 26)
        st = Image.new("RGBA", (980, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 976, 246), 34, fill=ORG, outline=CREAM, width=6)
        sd.text((490, 90), sh["cta"][0], font=fit(sh["cta"][0], disp, 64, 900), fill=NAVY, anchor="mm")
        sd.text((490, 175), sh["cta"][1], font=fit(sh["cta"][1], body, 46, 900), fill=NAVY, anchor="mm")
        z = 0.85 + 0.15 * p; st = st.resize((int(980 * z), int(250 * z)))
        im.paste(st, (SW // 2 - st.width // 2, 1200 - st.height // 2), st)
    # progress list
    d = ImageDraw.Draw(im)
    cur = len(items) if cta else k
    for j, it in enumerate(items):
        yy = 1500 + j * 110; done = j < cur; act = j == cur
        d.rounded_rectangle((90, yy, 990, yy + 90), 45, fill=(24, 60, 64) if done else NAVY2, outline=ORG if act else (TEAL if done else (70, 80, 100)), width=4 if act else 3)
        d.ellipse((115, yy + 17, 171, yy + 73), fill=TEAL if done else NAVY, outline=CREAM if act else DIM, width=3)
        if done: check(d, 143, yy + 45, 30, 1, NAVY, 6)
        else: d.text((143, yy + 45), str(j + 1), font=body(30), fill=CREAM, anchor="mm")
        d.text((200, yy + 45), it[0], font=fit(it[0], body, 42, 760), fill=CREAM if (done or act) else DIM, anchor="lm")
    return im

if ONLY in ("all", "short"):
    sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(0, t, D, first=True)]
    for i in range(1, len(items)):
        sp.append(seg(say(items[i][1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i, t, D))
    sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
    so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -28)
    print("short", round(stot, 1))
