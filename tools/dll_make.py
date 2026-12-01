"""Blueprint / missing-piece theme for Windows DLL & runtime errors. Usage: dll_make.py <key> <EN|JA>
Motion: diagonal grid pan, drifting file icons, shaking error dialog, DLL tiles sliding into empty slots,
chips that rise and fade in, zoom + glow on the key menu item, repair arcs, verify progress bar."""
import sys, os, json, subprocess, math, random
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from dll_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/dll_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
GF = "/usr/share/fonts/truetype/google-fonts"
def head(s): return ImageFont.truetype(f"{GF}/Poppins-Bold.ttf", s)
def body(s): return ImageFont.truetype(f"{GF}/ofl/firasans/FiraSans-SemiBold.ttf", s)
def mono(s): return ImageFont.truetype(f"{GF}/ofl/anonymouspro/AnonymousPro-Bold.ttf", s)
def heavy(s): return ImageFont.truetype(f"{GF}/ofl/archivoblack/ArchivoBlack-Regular.ttf", s)
INK = (16, 18, 52); GRID = (44, 52, 112); GRID2 = (70, 82, 160); LIME = (198, 255, 74); RED = (255, 84, 108)
PAPER = (236, 240, 255); MUTE = (150, 160, 210); CYAN = (90, 220, 255)
SR = 24000; FPS = 30

def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 14 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)

def wrap(text, ff, size, maxw, lines=2):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while True:
        f = ff(size); words = text.split(); out = [""]
        for w in words:
            tryl = (out[-1] + " " + w).strip()
            if d.textlength(tryl, font=f) <= maxw: out[-1] = tryl
            else: out.append(w)
        if len(out) <= lines or size < 20: return f, out
        size -= 2

# ---------- background ----------
def blueprint(W, H, seed=4):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(22 - 8 * t), int(26 - 10 * t), int(70 - 22 * t)))
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=(30, 36, 84) if x % 200 else GRID, width=1 if x % 200 else 2)
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=(30, 36, 84) if y % 200 else GRID, width=1 if y % 200 else 2)
    # circuit traces
    for _ in range(18):
        x, y = rnd.randrange(0, W, 40), rnd.randrange(0, H, 40); pts = [(x, y)]
        for k in range(rnd.randint(3, 6)):
            if rnd.random() < 0.5: x += rnd.choice((-1, 1)) * rnd.randint(2, 7) * 40
            else: y += rnd.choice((-1, 1)) * rnd.randint(2, 5) * 40
            pts.append((x, y))
        d.line(pts, fill=GRID2, width=3)
        for p in (pts[0], pts[-1]): d.ellipse((p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7), outline=GRID2, width=3)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((W * 0.45, -H * 0.3, W * 1.3, H * 0.7), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(W // 12))
    im = Image.composite(Image.new("RGB", (W, H), (60, 40, 140)), im, glow)
    a = np.array(im).astype(np.int16); n = np.random.default_rng(seed).integers(-4, 5, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))

def panned(bg, W, H, f):
    bw, bh = bg.size; x0 = (bw - W) * f; y0 = (bh - H) * (1 - f)
    return bg.crop((int(x0), int(y0), int(x0) + W, int(y0) + H))

class Files:
    def __init__(s, W, H, n=16, seed=6):
        r = random.Random(seed); s.W, s.H = W, H
        s.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(10, 26), r.uniform(0, 6.28), r.uniform(34, 64)) for _ in range(n)]
    def draw(s, d, t):
        for x0, y0, sp, ph, sz in s.p:
            y = (y0 - sp * t) % (s.H + 120) - 60; x = x0 + 14 * math.sin(t * 0.5 + ph)
            w, h = sz * 0.78, sz; c = (40, 48, 110)
            d.polygon([(x, y), (x + w - 14, y), (x + w, y + 14), (x + w, y + h), (x, y + h)], outline=c, fill=(28, 33, 82))
            d.line([(x + w - 14, y), (x + w - 14, y + 14), (x + w, y + 14)], fill=c, width=2)
            d.text((x + w / 2, y + h * 0.62), "dll", font=mono(int(sz * 0.3)), fill=c, anchor="mm")

def check(d, cx, cy, sz, p, col=LIME, w=10):
    a = (cx - sz * 0.5, cy); b = (cx - sz * 0.12, cy + sz * 0.38); c = (cx + sz * 0.55, cy - sz * 0.45)
    if p <= 0: return
    p1 = min(1, p / 0.4)
    d.line([a, (a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)], fill=col, width=w)
    if p > 0.4:
        p2 = (p - 0.4) / 0.6; d.line([b, (b[0] + (c[0] - b[0]) * p2, b[1] + (c[1] - b[1]) * p2)], fill=col, width=w)

def dialog(im, x, y, w, t, scale=1.0, fixed=0.0):
    """generic error window; the codes always visible. fixed 0..1 adds a green stamp."""
    shake = 0 if fixed else int(5 * math.sin(t * 40) * max(0, 1 - (t % 3.0) / 0.25))
    x += shake; s = scale; h = int(330 * s)
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((24, 28, w + 24, h + 28), int(18 * s), fill=(0, 0, 0, 110))
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    edge = RED if not fixed else LIME
    d.rounded_rectangle((10, 10, w + 10, h + 10), int(18 * s), fill=(244, 245, 252, 255), outline=tuple(int(c * (0.7 + 0.3 * pulse)) for c in edge) + (255,), width=int(5 * s))
    d.rounded_rectangle((10, 10, w + 10, int(10 + 62 * s)), int(18 * s), fill=(214, 218, 236, 255))
    d.rectangle((10, int(40 * s), w + 10, int(10 + 62 * s)), fill=(214, 218, 236, 255))
    d.text((int(34 * s), int(41 * s)), S["hook"]["tag"], font=body(int(24 * s)), fill=(70, 76, 110), anchor="lm")
    d.text((w - int(14 * s), int(41 * s)), "✕", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(26 * s)), fill=(70, 76, 110), anchor="mm")
    cx, cy, r = int(70 * s), int(150 * s), int(34 * s)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED)
    d.line([(cx - r * 0.4, cy - r * 0.4), (cx + r * 0.4, cy + r * 0.4)], fill="white", width=int(7 * s))
    d.line([(cx - r * 0.4, cy + r * 0.4), (cx + r * 0.4, cy - r * 0.4)], fill="white", width=int(7 * s))
    tx = int(130 * s); mw = w - tx - int(10 * s)
    d.text((tx, int(112 * s)), S["hook"]["line"], font=fit(S["hook"]["line"], body, int(26 * s), mw), fill=(60, 64, 90), anchor="lm")
    d.text((tx, int(170 * s)), S["hook"]["code"], font=fit(S["hook"]["code"], mono, int(64 * s), mw), fill=(210, 30, 60), anchor="lm")
    d.text((tx, int(228 * s)), "was not found.", font=body(int(28 * s)), fill=(60, 64, 90), anchor="lm")
    also = "also seen as:  " + S["hook"]["code2"]
    d.text((tx, int(286 * s)), also, font=fit(also, mono, int(34 * s), mw), fill=(150, 40, 70), anchor="lm")
    if fixed:
        st = Image.new("RGBA", (int(360 * s), int(110 * s)), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, st.width - 4, st.height - 4), 14, fill=LIME + (235,), outline=INK + (255,), width=5)
        sd.text((st.width // 2, st.height // 2), "FIXED", font=heavy(int(62 * s)), fill=INK, anchor="mm")
        z = 1.6 - 0.6 * min(1, fixed)
        st = st.resize((int(st.width * z), int(st.height * z))).rotate(-8, expand=True, resample=Image.BICUBIC)
        lay.alpha_composite(st, (int(w * 0.55 - st.width / 2), int(h * 0.62 - st.height / 2)))
    im.paste(lay, (x - 10, y - 10), lay)
    return h

TILES = ["msvcp140", "vcruntime140", "vcruntime140_1", "concrt140"]
MISSING = (0, 1)
def tiles(d, x, y, tw, th, gap, t, fill_p, mode=None, prog=0.0):
    """fill_p 0..1: missing tiles drop into place. mode 'repair' spins arcs, 'verify' draws a bar."""
    for k, name in enumerate(TILES):
        tx = x + k * (tw + gap)
        miss = k in MISSING
        if miss and fill_p < 1:
            pulse = 0.5 + 0.5 * math.sin(t * 6 + k)
            col = tuple(int(c * (0.55 + 0.45 * pulse)) for c in RED)
            for j in range(0, 2 * (tw + th), 22):  # dashed outline
                pts = []
                for q in (j, j + 12):
                    if q < tw: pts.append((tx + q, y))
                    elif q < tw + th: pts.append((tx + tw, y + q - tw))
                    elif q < 2 * tw + th: pts.append((tx + tw - (q - tw - th), y + th))
                    else: pts.append((tx, y + th - (q - 2 * tw - th)))
                d.line(pts, fill=col, width=4)
            d.text((tx + tw / 2, y + th / 2), "?", font=heavy(int(th * 0.42)), fill=col, anchor="mm")
        if not miss or fill_p > 0:
            oy = 0 if not miss else -int(220 * (1 - fill_p) ** 2)
            if miss and fill_p <= 0: continue
            fresh = miss and fill_p > 0
            d.rounded_rectangle((tx, y + oy, tx + tw, y + th + oy), 14, fill=(34, 42, 104) if not fresh else (52, 70, 40), outline=LIME if fresh else GRID2, width=4)
            d.text((tx + tw / 2, y + th * 0.40 + oy), name, font=fit(name, mono, int(th * 0.22), tw - 16), fill=PAPER, anchor="mm")
            d.text((tx + tw / 2, y + th * 0.70 + oy), ".dll", font=mono(int(th * 0.2)), fill=LIME if fresh else MUTE, anchor="mm")
            if mode == "repair":
                a0 = (t * 260 + k * 70) % 360
                d.arc((tx + tw - 34, y + 6, tx + tw - 10, y + 30), a0, a0 + 250, fill=CYAN, width=5)
    if mode == "verify":
        bw = 4 * tw + 3 * gap; by = y + th + 26
        d.rounded_rectangle((x, by, x + bw, by + 26), 13, fill=(30, 34, 80), outline=GRID2, width=2)
        if prog > 0: d.rounded_rectangle((x, by, x + max(26, bw * prog), by + 26), 13, fill=LIME)

# ---------- long-form ----------
W, H = 1920, 1080
BG = blueprint(int(W * 1.08), int(H * 1.08)); FL = Files(W, H)
steps = S["steps"]; n = len(steps)

def chip(text, w, keyc):
    f = fit(text, body, 40, w - 70)
    im = Image.new("RGBA", (w, 76), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 75), 38, fill=(18, 22, 62, 225) if not keyc else LIME + (255,), outline=(PAPER if not keyc else INK) + (255,), width=3)
    d.text((34, 38), text, font=f, fill=PAPER if not keyc else INK, anchor="lm")
    return im

CHIPS = {}
def step_draw(i, s, t, D):
    f = (seg_start[i] + t) / total_dur
    im = panned(BG, W, H, f); d = ImageDraw.Draw(im); FL.draw(d, seg_start[i] + t)
    # progress pills
    for k in range(n):
        px = 90 + k * 76
        d.rounded_rectangle((px, 70, px + 60, 86), 8, fill=LIME if k == i else (90, 110, 60) if k < i else GRID2)
    d.text((90 + n * 76 + 10, 78), f"FIX {i + 1} OF {n}", font=head(26), fill=MUTE, anchor="lm")
    # badge + title (fix 1 is already there at frame 0; others slide in from the right)
    p = 1 if i == 0 else min(1, t / 0.4); ox = int(500 * (1 - p) ** 2)
    lay = Image.new("RGBA", (1100, 220), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse((10, 30, 150, 170), outline=LIME + (255,), width=8)
    ld.text((80, 102), str(i + 1), font=heavy(84), fill=LIME + (255,), anchor="mm")
    tf, tl = wrap(s["title"], head, 60, 880)
    yy = 100 - (len(tl) - 1) * 38
    for line in tl: ld.text((190, yy), line, font=tf, fill=PAPER + (255,), anchor="lm"); yy += 76
    if p < 1: lay.putalpha(lay.getchannel("A").point(lambda a: int(a * p)))
    im.paste(lay, (70 + ox, 120), lay)
    # chips rise one by one; key chip zooms and glows
    path = s["path"]; kk = s["key"]; t0 = 0.5; each = min(1.1, D * 0.5 / len(path))
    y0 = 380; stepy = min(96, 460 // len(path))
    for k, item in enumerate(path):
        tk = t - (t0 + k * each)
        if tk < 0: break
        a = min(1, tk / 0.3); oy = int(30 * (1 - a))
        ck = (i, k)
        if ck not in CHIPS: CHIPS[ck] = chip(item, 900, k == kk)
        c = CHIPS[ck]
        x = 110 + k * 22; y = y0 + k * stepy
        if k > 0: d.line([(x + 10, y - stepy + 76), (x + 10, y)], fill=GRID2, width=4)
        if k == kk:
            z = 1 + 0.07 * min(1, tk / 0.35) + 0.015 * math.sin(t * 5)
            cz = c.resize((int(c.width * z), int(c.height * z)), Image.BICUBIC)
            glow = Image.new("RGBA", (cz.width + 60, cz.height + 60), (0, 0, 0, 0))
            ImageDraw.Draw(glow).rounded_rectangle((30, 30, cz.width + 30, cz.height + 30), 40, fill=LIME + (int(110 * (0.6 + 0.4 * math.sin(t * 5)) * a),))
            glow = glow.filter(ImageFilter.GaussianBlur(14)); im.paste(glow, (x - 30 - (cz.width - c.width) // 2, y + oy - 30 - (cz.height - c.height) // 2), glow)
            cc = cz; px = x - (cz.width - c.width) // 2; py = y + oy - (cz.height - c.height) // 2
        else:
            cc = c; px, py = x, y + oy
        if a < 1: cc = cc.copy(); cc.putalpha(cc.getchannel("A").point(lambda v: int(v * a)))
        im.paste(cc, (px, py), cc)
    d = ImageDraw.Draw(im)
    # right column: error dialog + DLL tiles
    dialog(im, 1150, 130, 700, seg_start[i] + t, scale=1.0)
    d = ImageDraw.Draw(im)
    if i == 0:
        st = D * s.get("slot_at", 0.7); fp = max(0, min(1, (t - st) / 0.45)); mode = None
    else:
        fp = 1; mode = "repair" if i == 1 else "verify"
    tiles(d, 1150, 560, 160, 120, 20, seg_start[i] + t, fp, mode, prog=min(1, t / (D * 0.9)))
    if i == 0 and fp >= 1: check(d, 1830, 540, 70, min(1, (t - st - 0.45) / 0.4), w=12)
    lab = {0: "MISSING FILES", 1: "REPAIRING RUNTIME", 2: "VERIFYING GAME FILES"}[i] if i < 3 else ""
    if i == 0 and fp >= 1: lab = "FILES RESTORED"
    d.text((1150, 525), lab, font=head(28), fill=(LIME if (i or fp >= 1) else RED), anchor="lm")
    # why it works
    wa = min(1, max(0, (t - D * 0.4) / 0.4))
    if wa > 0:
        lay = Image.new("RGBA", (1760, 92), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, 1759, 91), 20, fill=(10, 12, 36, int(210 * wa)), outline=CYAN + (int(255 * wa),), width=3)
        ld.text((30, 46), "WHY IT WORKS", font=head(30), fill=CYAN + (int(255 * wa),), anchor="lm")
        ld.text((300, 46), s["why"], font=fit(s["why"], body, 38, 1420), fill=PAPER + (int(255 * wa),), anchor="lm")
        im.paste(lay, (80, 950 + int(20 * (1 - wa))), lay)
    return im

def outro_draw(t, D):
    f = (seg_start[n] + t) / total_dur
    im = panned(BG, W, H, f); d = ImageDraw.Draw(im); FL.draw(d, seg_start[n] + t)
    dialog(im, 1150, 130, 700, seg_start[n] + t)
    d = ImageDraw.Draw(im)
    tiles(d, 1150, 560, 160, 120, 20, seg_start[n] + t, 1)
    p = min(1, t / 0.4)
    st = Image.new("RGBA", (420, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 416, 126), 18, fill=LIME + (245,), outline=INK + (255,), width=6)
    sd.text((210, 66), "FIXED", font=heavy(76), fill=INK, anchor="mm")
    z = 1.6 - 0.6 * p
    st = st.resize((int(420 * z), int(130 * z))).rotate(-6, expand=True, resample=Image.BICUBIC)
    im.paste(st, (1500 - st.width // 2, 815 - st.height // 2), st)
    d.text((110, 170), S["outro"]["title"], font=fit(S["outro"]["title"], head, 72, 960), fill=LIME, anchor="lm")
    for k, s in enumerate(steps):
        y = 320 + k * 130; p = max(0, min(1, (t - 0.3 - k * 0.4) / 0.35))
        d.rounded_rectangle((110, y - 44, 198, y + 44), 16, outline=PAPER, width=4)
        check(d, 154, y, 62, p, w=10)
        d.text((230, y), s["title"], font=fit(s["title"], head, 46, 860), fill=PAPER, anchor="lm")
    wa = min(1, max(0, (t - 0.8) / 0.4))
    lay = Image.new("RGBA", (1760, 92), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, 1759, 91), 20, fill=(60, 14, 30, int(220 * wa)), outline=RED + (int(255 * wa),), width=3)
    ld.text((30, 46), "WARNING", font=head(30), fill=RED + (int(255 * wa),), anchor="lm")
    ld.text((230, 46), S["outro"]["warn"], font=fit(S["outro"]["warn"], body, 38, 1480), fill=PAPER + (int(255 * wa),), anchor="lm")
    im.paste(lay, (80, 950), lay)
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
    # soft major-seventh pad with a slow plucked arpeggio
    chord = (130.81, 164.81, 196.0, 246.94)
    pad = sum(np.sin(2 * np.pi * f * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.05 + 0.015 * j) * tt)) for j, f in enumerate(chord)) / 4
    notes = (523.25, 659.25, 783.99, 987.77); step = 0.5
    idx = (tt // step).astype(int) % 4; ph = tt % step
    arp = np.sin(2 * np.pi * np.take(notes, idx) * tt) * np.exp(-ph * 7) * 0.35
    return (pad * 0.8 + arp) * 10 ** (db / 20)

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
        if fi % (FPS * 3) == 0 or abs(tl - durs[k] * 0.85) < 0.5 / FPS: im.save(f"{T}/{name}_f{fi:05d}.jpg", quality=80)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.replace(out + ".part.mp4", out)
    return out, total_dur, seg_start

ONLY = sys.argv[3] if len(sys.argv) > 3 else "all"
if ONLY in ("all", "long"):
    parts, drawers = [], []
    for i, s in enumerate(steps):
        txt = (S["hook"]["say"] + " " + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt), 0.05 if i == 0 else 0.3, 0.4))
        drawers.append(lambda t, D, i=i, s=s: step_draw(i, s, t, D))
    parts.append(seg(say(S["outro"]["say"]), 0.25, 0.8)); drawers.append(outro_draw)
    lo, ltot, lmarks = render(f"{key}_{lang}", W, H, parts, drawers, -31)
    print("long", round(ltot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in lmarks])

# ---------- thumbnail ----------
def thumb():
    TW, TH = 1280, 720
    im = blueprint(TW, TH, seed=12); d = ImageDraw.Draw(im)
    d.text((60, 70), S["thumb"]["top"], font=head(46), fill=CYAN, anchor="lm")
    y = 185
    for line in S["thumb"]["codes"]:
        f = fit(line, mono, 118, 760)
        d.text((66, y + 6), line, font=f, fill=(0, 0, 0), anchor="lm"); d.text((60, y), line, font=f, fill=RED, anchor="lm"); y += 130
    # two DLL tiles, one sliding in
    for k, (nm, fresh) in enumerate((("vcruntime140", True), ("msvcp140", True))):
        tx, ty = 890, 150 + k * 175
        d.rounded_rectangle((tx, ty, tx + 330, ty + 150), 18, fill=(52, 70, 40), outline=LIME, width=6)
        d.text((tx + 165, ty + 60), nm, font=fit(nm, mono, 44, 300), fill=PAPER, anchor="mm")
        d.text((tx + 165, ty + 112), ".dll", font=mono(40), fill=LIME, anchor="mm")
        d.ellipse((tx + 300, ty - 30, tx + 360, ty + 30), fill=LIME, outline=INK, width=4)
        check(d, tx + 330, ty, 34, 1, col=INK, w=7)
    st = Image.new("RGBA", (700, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((6, 6, 694, 134), 20, fill=LIME, outline=INK, width=6)
    sd.text((350, 72), S["thumb"]["stamp"], font=fit(S["thumb"]["stamp"], heavy, 74, 640), fill=INK, anchor="mm")
    st = st.rotate(3, expand=True, resample=Image.BICUBIC); im.paste(st, (50, 500), st)
    d.text((1065, 560), S["thumb"]["sub"], font=fit(S["thumb"]["sub"], head, 48, 400), fill=PAPER, anchor="mm")
    im.save(f"{O}/{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = blueprint(int(SW * 1.1), int(SH * 1.08), seed=22); SFL = Files(SW, SH, 12, 9)
sh = S["short"]; items = sh["items"]

def short_draw(k, t, D, cta=False, first=False):
    si = k - 1 if not cta else len(items)
    tg = seg_start[si] + t; f = tg / total_dur
    im = panned(SBG, SW, SH, f); d = ImageDraw.Draw(im); SFL.draw(d, tg)
    d.text((SW // 2, 140), sh["head"], font=fit(sh["head"], heavy, 92, 980), fill=LIME, anchor="mm")
    dialog(im, 60, 230, 960, tg, scale=1.25)
    d = ImageDraw.Draw(im)
    fp = 1 if (k >= 2 or cta) else 0
    if k == 1 and not cta: fp = max(0, min(1, (t - D * 0.55) / 0.4))
    tiles(d, 75, 730, 210, 130, 20, tg, fp)
    # current step: big card sliding in from the right
    y = 980
    if not cta:
        cur = k - 1; p = 1 if first else min(1, t / 0.35); ox = int(900 * (1 - p) ** 2)
        lay = Image.new("RGBA", (960, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, 959, 299), 34, fill=(12, 14, 40, 235), outline=LIME + (255,), width=6)
        ld.ellipse((40, 90, 160, 210), outline=LIME + (255,), width=7)
        ld.text((100, 150), str(cur + 1), font=heavy(70), fill=LIME + (255,), anchor="mm")
        lf, ll = wrap(items[cur][0], head, 66, 740)
        yy = 150 - (len(ll) - 1) * 40
        for line in ll: ld.text((200, yy), line, font=lf, fill=PAPER + (255,), anchor="lm"); yy += 80
        im.paste(lay, (60 + ox, y), lay); d = ImageDraw.Draw(im)
    # finished steps as small ticked chips
    done = (k - 1) if not cta else len(items)
    yy = 1330 if not cta else 1000
    for j in range(done):
        d.rounded_rectangle((60, yy, 1020, yy + 100), 50, fill=(30, 40, 30), outline=(120, 170, 60), width=3)
        check(d, 120, yy + 50, 50, 1, w=8)
        d.text((170, yy + 50), items[j][0], font=fit(items[j][0], head, 46, 820), fill=PAPER, anchor="lm"); yy += 120
    if cta:
        p = min(1, t / 0.35)
        st = Image.new("RGBA", (960, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 956, 246), 30, fill=CYAN, outline=INK, width=6)
        sd.text((480, 80), sh["cta"][0], font=fit(sh["cta"][0], heavy, 62, 880), fill=INK, anchor="mm")
        sd.text((480, 170), sh["cta"][1], font=fit(sh["cta"][1], head, 50, 880), fill=INK, anchor="mm")
        z = 0.85 + 0.15 * p; st = st.resize((int(960 * z), int(250 * z)))
        im.paste(st, (SW // 2 - st.width // 2, 1420 + 125 - st.height // 2), st)
    return im

if ONLY in ("all", "short"):
    sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(1, t, D, first=True)]
    for i, it in enumerate(items):
        if i == 0: continue
        sp.append(seg(say(it[1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i + 1, t, D))
    sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
    so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -29)
    print("short", round(stot, 1))
