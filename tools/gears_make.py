"""Ashfall theme (storm slate, embers, animated clock) error-fix video. Usage: gears_make.py <key> <EN|JA>
Renders every frame (motion: slow zoom, drifting embers, typed menu path, toggles, clock sync, check ticks)."""
import sys, os, json, subprocess, math, random
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gears_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/gears_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
def disp(s): return ImageFont.truetype(ANTON, s)
def mono(s): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
def body(s): return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s, index=0)
ASH = (18, 20, 25); STEEL = (112, 124, 138); EMBER = (255, 112, 38); CRIMSON = (214, 38, 48); BONE = (238, 230, 214); GREEN = (96, 220, 120)
SR = 24000; FPS = 30

def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 16 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)

# ---------- background ----------
def ashfall(W, H, seed=3):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        c = (int(46 - 30 * t), int(54 - 34 * t), int(68 - 40 * t))
        d.line([(0, y), (W, y)], fill=c)
    # storm cloud blobs
    cl = Image.new("L", (W, H), 0); cd = ImageDraw.Draw(cl)
    for _ in range(26):
        x, y, r = rnd.randint(0, W), rnd.randint(-H // 8, H // 2), rnd.randint(W // 14, W // 6)
        cd.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=rnd.randint(40, 90))
    cl = cl.filter(ImageFilter.GaussianBlur(W // 30))
    im = Image.composite(Image.new("RGB", (W, H), (84, 92, 108)), im, cl)
    # distant ember glow at the horizon
    gl = Image.new("L", (W, H), 0); ImageDraw.Draw(gl).ellipse((-W * 0.2, H * 0.78, W * 1.2, H * 1.5), fill=110)
    gl = gl.filter(ImageFilter.GaussianBlur(W // 18))
    im = Image.composite(Image.new("RGB", (W, H), (150, 54, 22)), im, gl)
    d = ImageDraw.Draw(im)
    # broken skyline silhouette
    x = 0
    while x < W:
        w = rnd.randint(W // 40, W // 14); h = rnd.randint(H // 14, H // 4)
        top = H - h; pts = [(x, H), (x, top + rnd.randint(0, 30))]
        for k in range(rnd.randint(2, 5)):
            pts.append((x + w * (k + 1) / 6 + rnd.randint(-8, 8), top + rnd.randint(-20, 50)))
        pts += [(x + w, top + rnd.randint(0, 40)), (x + w, H)]
        d.polygon(pts, fill=(14, 15, 19)); x += w - rnd.randint(0, 10)
    # concrete cracks
    for _ in range(9):
        x, y = rnd.randint(0, W), rnd.randint(0, H); pts = [(x, y)]
        for k in range(rnd.randint(5, 10)):
            x += rnd.randint(-60, 60); y += rnd.randint(10, 70); pts.append((x, y))
        d.line(pts, fill=(30, 33, 40), width=2)
    # fine grain
    a = np.array(im).astype(np.int16); n = np.random.default_rng(seed).integers(-6, 7, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))

class Embers:
    def __init__(s, W, H, n=70, seed=5):
        r = random.Random(seed); s.W, s.H = W, H
        s.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(18, 60), r.uniform(0, 6.28), r.uniform(1.5, 4.2), r.uniform(10, 40)) for _ in range(n)]
    def draw(s, d, t):
        for x0, y0, sp, ph, sz, sway in s.p:
            y = (y0 - sp * t) % (s.H + 40) - 20; x = x0 + sway * math.sin(t * 0.8 + ph)
            fl = 0.55 + 0.45 * math.sin(t * 5 + ph * 3)
            c = (255, int(90 + 80 * fl), int(30 * fl)); r = sz * (0.7 + 0.3 * fl)
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)

def zoomed(bg, W, H, f):
    """slow push-in: f in 0..1"""
    s = 1.0 + 0.05 * f; bw, bh = bg.size; s *= bw / W
    cw, ch = bw / s / 1.0, bh / s; cw = min(cw, bw - 0.5); ch = min(ch, bh - 0.5)
    x0 = max(0, min(bw - cw, (bw - cw) / 2 + 20 * math.sin(f * 3))); y0 = max(0, (bh - ch) / 2)
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def plate(size, r=18, fill=(26, 29, 36, 236), edge=STEEL):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=fill, outline=edge + (255,), width=3)
    for (x, y) in ((16, 16), (size[0] - 17, 16), (16, size[1] - 17), (size[0] - 17, size[1] - 17)):
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(70, 78, 90))
    # hazard stripe along the bottom edge
    for x in range(-size[1], size[0], 34):
        d.polygon([(x, size[1] - 10), (x + 17, size[1] - 10), (x + 27, size[1] - 3), (x + 10, size[1] - 3)], fill=EMBER + (200,))
    return im

def check(d, cx, cy, sz, p, col=GREEN, w=10):
    """animated tick, p 0..1"""
    a = (cx - sz * 0.5, cy); b = (cx - sz * 0.12, cy + sz * 0.38); c = (cx + sz * 0.55, cy - sz * 0.45)
    if p <= 0: return
    p1 = min(1, p / 0.4)
    d.line([a, (a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)], fill=col, width=w)
    if p > 0.4:
        p2 = (p - 0.4) / 0.6
        d.line([b, (b[0] + (c[0] - b[0]) * p2, b[1] + (c[1] - b[1]) * p2)], fill=col, width=w)

def clock(d, cx, cy, r, t, mode, p_sync=1.0):
    """mode: 'wrong' (hands spin fast, red), 'sync' (normal)"""
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(22, 24, 30), outline=STEEL, width=6)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(32, 35, 43))
    for k in range(60):
        a = k / 60 * 2 * math.pi; L = 26 if k % 5 == 0 else 10
        d.line([(cx + (r - L) * math.sin(a), cy - (r - L) * math.cos(a)), (cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a))],
               fill=BONE if k % 5 == 0 else (90, 96, 110), width=6 if k % 5 == 0 else 2)
    if mode == "wrong":
        hm = 4.2 + t * 0.9; col = CRIMSON
    else:
        hm = 4.3 + t / 3600; col = EMBER
    ha = hm / 12 * 2 * math.pi; ma = (hm * 60 % 60) / 60 * 2 * math.pi; sa = (int(t) % 60) / 60 * 2 * math.pi
    d.line([(cx, cy), (cx + r * 0.5 * math.sin(ha), cy - r * 0.5 * math.cos(ha))], fill=BONE, width=14)
    d.line([(cx, cy), (cx + r * 0.78 * math.sin(ma), cy - r * 0.78 * math.cos(ma))], fill=BONE, width=9)
    d.line([(cx - r * 0.15 * math.sin(sa), cy + r * 0.15 * math.cos(sa)), (cx + r * 0.88 * math.sin(sa), cy - r * 0.88 * math.cos(sa))], fill=col, width=4)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=col)

def code_tag(im, x, y, t, scale=1.0, maxw=900):
    d = ImageDraw.Draw(im); f = fit(S["hook"]["code"], mono, int(40 * scale), maxw)
    lab = S["hook"]["tag"]; fl = mono(int(24 * scale))
    w = max(d.textlength(S["hook"]["code"], font=f), d.textlength(lab, font=fl)) + 90 * scale
    h = 120 * scale
    d.rectangle((x, y, x + w, y + h), fill=(8, 9, 12), outline=CRIMSON, width=3)
    d.rectangle((x, y, x + 12 * scale, y + h), fill=CRIMSON)
    d.text((x + 36 * scale, y + 30 * scale), lab, font=fl, fill=(200, 120, 110), anchor="lm")
    d.text((x + 36 * scale, y + 80 * scale), S["hook"]["code"], font=f, fill=BONE, anchor="lm")
    if int(t * 2) % 2 == 0:
        cxp = x + 36 * scale + d.textlength(S["hook"]["code"], font=f) + 8
        d.rectangle((cxp, y + 62 * scale, cxp + 18 * scale, y + 98 * scale), fill=EMBER)

# ---------- long-form ----------
W, H = 1920, 1080
BG = ashfall(int(W * 1.06), int(H * 1.06))
EM = Embers(W, H)
steps = S["steps"]; n = len(steps)

def banner_layer(i, s):
    lay = plate((1700, 170)); d = ImageDraw.Draw(lay)
    d.text((40, 85), S["fixword"].format(i + 1), font=disp(96), fill=EMBER, anchor="lm")
    x = 40 + d.textlength(S["fixword"].format(i + 1), font=disp(96)) + 40
    d.line([(x - 20, 30), (x - 20, 140)], fill=STEEL, width=3)
    d.text((x + 10, 85), s["title"], font=fit(s["title"], disp, 92, 1660 - x - 200), fill=BONE, anchor="lm")
    for k in range(n):
        px = 1700 - 50 - (n - k) * 46
        d.rectangle((px, 70, px + 34, 100), fill=EMBER if k == i else (60, 66, 78) if k > i else (150, 90, 60))
    return lay

def step_draw(i, s, t, D, banner):
    f = (seg_start[i] + t) / total_dur
    im = zoomed(BG, W, H, f); d = ImageDraw.Draw(im); EM.draw(d, seg_start[i] + t)
    # banner slides in from the left (not on fix 1: it is there from frame 0)
    off = 0 if i == 0 else int(-1800 * max(0, 1 - t / 0.35) ** 2)
    im.paste(banner, (110 + off, 60), banner)
    d = ImageDraw.Draw(im)
    # menu path staircase, typed
    path = s["path"]; keyi = s["key"]
    t0 = s.get("path_start", 0.3); span = max(1.2, min(D * 0.45, s.get("path_span", 4.0)))
    each = span / len(path)
    for k, item in enumerate(path):
        tk = t - (t0 + k * each)
        if tk < 0: break
        y = 330 + k * 92; x = 130 + k * 60
        chars = min(len(item), int(tk / 0.035) + 1); txt = item[:chars]
        fnt = fit(item, body, 44, 900)
        tw = d.textlength(item, font=fnt)
        if k == keyi:
            pulse = 0.5 + 0.5 * math.sin(t * 5)
            z = 1 + 0.06 * min(1, tk / 0.3)
            pad = 18 * z
            d.rounded_rectangle((x + 40 - pad, y - 36 * z, x + 40 + tw + pad, y + 36 * z), 12, fill=(70, 30, 14), outline=(255, int(112 + 80 * pulse), 38), width=5)
            fnt = fit(item, body, int(44 * z), 900)
        d.text((x, y), "›" if k else "■", font=body(40), fill=EMBER if k else STEEL, anchor="lm")
        d.text((x + 40, y), txt, font=fnt, fill=BONE if k != keyi else (255, 230, 200), anchor="lm")
    # toggles
    for j, tg in enumerate(s.get("toggles", [])):
        ts = t0 + span + 0.3 + j * 0.5
        if t < ts - 0.2: break
        y = 330 + len(path) * 92 + 20 + j * 78; x = 250
        p = max(0, min(1, (t - ts) / 0.3))
        d.rounded_rectangle((x, y - 24, x + 92, y + 24), 24, fill=tuple(int(60 + (c - 60) * p) for c in GREEN) if p > 0 else (60, 66, 78))
        kx = x + 24 + 44 * p; d.ellipse((kx - 18, y - 18, kx + 18, y + 18), fill=BONE)
        d.text((x + 120, y), tg, font=body(36), fill=BONE, anchor="lm")
    # clock
    cx, cy, r = 1560, 520, 200
    sync_t = s.get("sync_at")
    if sync_t is not None:
        st = D * sync_t
        mode = "wrong" if t < st else "sync"
        clock(d, cx, cy, r, t, mode)
        if t < st:
            if int(t * 3) % 2 == 0: d.text((cx, cy + r + 70), S["out_sync"], font=disp(54), fill=CRIMSON, anchor="mm")
        else:
            p = min(1, (t - st) / 0.45)
            d.text((cx, cy + r + 70), S["in_sync"], font=disp(54), fill=GREEN, anchor="mm")
            ring = int(30 * (1 - p)); d.ellipse((cx - r - 14 - ring, cy - r - 14 - ring, cx + r + 14 + ring, cy + r + 14 + ring), outline=GREEN, width=6)
            check(d, cx + r * 0.75, cy - r * 0.75, 110, p, w=16)
    else:
        clock(d, cx, cy, r, t, "sync")
        d.text((cx, cy + r + 70), S["in_sync"], font=disp(54), fill=GREEN, anchor="mm")
        check(d, cx + r * 0.75, cy - r * 0.75, 110, 1, w=16)
    # code tag + why caption
    code_tag(im, 110, 850, seg_start[i] + t)
    d = ImageDraw.Draw(im)
    why = s["why"]; wa = min(1, max(0, (t - D * 0.35) / 0.4))
    if wa > 0:
        wf = fit(why, body, 36, 1700 - 110)
        lay = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((0, 45), S["whyword"] + "  ", font=disp(40), fill=EMBER + (int(255 * wa),), anchor="lm")
        ox = ld.textlength(S["whyword"] + "  ", font=disp(40))
        ld.text((ox, 45), why, font=fit(why, body, 36, 1680 - ox), fill=BONE + (int(255 * wa),), anchor="lm")
        im.paste(lay, (110 + int(30 * (1 - wa)), 985), lay)
    return im

def outro_draw(t, D):
    f = (seg_start[n] + t) / total_dur
    im = zoomed(BG, W, H, f); d = ImageDraw.Draw(im); EM.draw(d, seg_start[n] + t)
    pl = plate((1300, 640)); im.paste(pl, (310, 170), pl); d = ImageDraw.Draw(im)
    d.text((960, 260), S["outro"]["title"], font=fit(S["outro"]["title"], disp, 90, 1200), fill=EMBER, anchor="mm")
    for k, s in enumerate(steps):
        y = 420 + k * 120; p = max(0, min(1, (t - 0.3 - k * 0.45) / 0.35))
        d.rounded_rectangle((400, y - 40, 480, y + 40), 10, outline=STEEL, width=4)
        check(d, 440, y, 60, p, w=10)
        d.text((520, y), s["title"], font=fit(s["title"], disp, 64, 1000), fill=BONE, anchor="lm")
    code_tag(im, 110, 850, seg_start[n] + t)
    return im

# ---------- TTS ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
G = None
if lang == "JA":
    from misaki import ja; G = ja.JAG2P()
def say(t):
    if G:
        r = G(t); ph = r[0] if isinstance(r, tuple) else r
        a, _ = K.create(ph, voice=S["voice"], speed=S["speed"], is_phonemes=True)
    else:
        a, _ = K.create(t, voice=S["voice"], speed=S["speed"], lang="en-us")
    return a
def seg(a, lead, tail): return np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(tail * SR))])

def music(tt, db):
    chord = (110, 130.81, 164.81, 82.41)
    pad = sum(np.sin(2 * np.pi * f * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * (0.07 + 0.02 * j) * tt)) for j, f in enumerate(chord)) / 4
    pulse = np.sin(2 * np.pi * 55 * tt) * np.exp(-((tt % 2.0) * 3)) * 0.6
    return (pad + pulse) * 10 ** (db / 20)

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
    nf = int(math.ceil(total_dur * FPS)); k = 0; snaps = {}
    for fi in range(nf):
        tg = fi / FPS
        while k < len(durs) - 1 and tg >= seg_start[k + 1]: k += 1
        tl = tg - seg_start[k]
        im = drawers[k](tl, durs[k]).convert("RGB")
        if fi % (FPS * 3) == 0 or abs(tl - durs[k] * 0.85) < 0.5 / FPS: im.save(f"{T}/{name}_f{fi:05d}.jpg", quality=80)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.replace(out + ".part.mp4", out)
    return out, total_dur, seg_start

parts, drawers = [], []
for i, s in enumerate(steps):
    txt = (S["hook"]["say"] + " " + s["say"]) if i == 0 else s["say"]
    parts.append(seg(say(txt), 0.05 if i == 0 else 0.3, 0.4))
    bl = banner_layer(i, s)
    drawers.append(lambda t, D, i=i, s=s, bl=bl: step_draw(i, s, t, D, bl))
parts.append(seg(say(S["outro"]["say"]), 0.25, 0.8)); drawers.append(outro_draw)
lo, ltot, lmarks = render(f"{key}_{lang}", W, H, parts, drawers, -31)

# ---------- thumbnail ----------
def thumb():
    TW, TH = 1280, 720
    im = ashfall(TW, TH, seed=11); d = ImageDraw.Draw(im); Embers(TW, TH, 50, 9).draw(d, 2.0)
    d.text((60, 70), S["thumb"]["game"], font=disp(58), fill=BONE, anchor="lm")
    y = 190
    for line in S["thumb"]["codes"]:
        f = fit(line, disp, 128, 820)
        d.text((64, y + 6), line, font=f, fill=(0, 0, 0), anchor="lm"); d.text((58, y), line, font=f, fill=CRIMSON, anchor="lm"); y += 140
    clock(d, 1040, 300, 165, 7.0, "sync"); check(d, 1160, 170, 90, 1, w=14)
    st = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle((6, 6, 554, 144), fill=EMBER, outline=(20, 20, 20), width=6)
    sd.text((280, 76), S["thumb"]["stamp"], font=fit(S["thumb"]["stamp"], disp, 96, 520), fill=(15, 15, 18), anchor="mm")
    st = st.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(st, (60, 500), st)
    d.text((1040, 540), S["thumb"]["sub"], font=fit(S["thumb"]["sub"], disp, 52, 400), fill=BONE, anchor="mm")
    im.save(f"{O}/{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = ashfall(int(SW * 1.06), int(SH * 1.06), seed=21); SEM = Embers(SW, SH, 60, 8)
sh = S["short"]; items = sh["items"]

def short_draw(k, t, D, cta=False, first=False):
    si = k - 1 if not cta else len(items)
    f = (seg_start[si] + t) / total_dur
    im = zoomed(SBG, SW, SH, f); d = ImageDraw.Draw(im); SEM.draw(d, seg_start[si] + t)
    d.text((SW // 2, 150), S["short"]["head"], font=fit(S["short"]["head"], disp, 96, 960), fill=BONE, anchor="mm")
    code_tag(im, 70, 230, seg_start[si] + t, scale=1.25, maxw=840)
    d = ImageDraw.Draw(im)
    syncp = 1 if k >= 2 else 0
    synced = k >= len(items) and (cta or t > 0.6)
    clock(d, SW // 2, 680, 210, seg_start[si] + t, "sync" if synced else "wrong")
    if not synced:
        if int(t * 3) % 2 == 0: d.text((SW // 2, 960), S["out_sync"], font=disp(64), fill=CRIMSON, anchor="mm")
    else:
        d.text((SW // 2, 960), S["in_sync"], font=disp(64), fill=GREEN, anchor="mm")
    y = 1110
    for i in range(min(k, len(items))):
        cur = (i == k - 1) and not cta
        p = (1 if first else min(1, t / 0.3)) if cur else 1
        oy = int(80 * (1 - p))
        pl = plate((940, 130), edge=EMBER if cur else STEEL); im.paste(pl, (70, y - 65 + oy), pl); d = ImageDraw.Draw(im)
        d.rounded_rectangle((100, y - 38 + oy, 176, y + 38 + oy), 10, outline=STEEL, width=4)
        check(d, 138, y + oy, 56, min(1, max(0, (t - 0.25) / 0.35)) if cur else 1, w=9)
        lab = items[i][0]; d.text((210, y + oy), lab, font=fit(lab, disp, 64, 770), fill=BONE, anchor="lm")
        y += 155
    if cta:
        p = min(1, t / 0.3)
        st = Image.new("RGBA", (940, 230), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rectangle((4, 4, 936, 226), fill=EMBER, outline=(15, 15, 18), width=6)
        sd.text((470, 70), sh["cta"][0], font=fit(sh["cta"][0], disp, 60, 880), fill=(15, 15, 18), anchor="mm")
        sd.text((470, 160), sh["cta"][1], font=fit(sh["cta"][1], body, 44, 880), fill=(15, 15, 18), anchor="mm")
        st = st.rotate(-2 * p, expand=True, resample=Image.BICUBIC); im.paste(st, (60, 1110 + len(items) * 155 + 10 + int(60 * (1 - p))), st)
    return im

sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(1, t, D, first=True)]
for i, it in enumerate(items):
    if i == 0: continue
    sp.append(seg(say(it[1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i + 1, t, D))
sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -29)
json.dump({"long": lo, "long_dur": round(ltot, 1), "marks": [round(x, 1) for x in lmarks], "short": so, "short_dur": round(stot, 1)}, open(f"{O}/info.json", "w"))
print(key, lang, round(ltot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in lmarks], "short", round(stot, 1))
