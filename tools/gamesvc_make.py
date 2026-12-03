"""Control-room / service-console theme for Gaming Services runtime errors (xgameruntime.dll etc).
Usage: gamesvc_make.py <key> <EN|JA> [all|long|short]
Look: warm charcoal, hex mesh, slowly turning gear outlines, emerald + amber accents, Anton + DM Sans + DejaVu Mono.
Layout: amber step banner on top, mock settings/terminal window with typewriter breadcrumb, cursor that travels to the
key button (zoom + pulse ring + tick), checklist column on the right, error code pinned in a bottom bar.
Short: error code card on top, sweeping progress ring with the step number, checklist filling below."""
import sys, os, subprocess, math, random
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gamesvc_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/gamesvc_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
_fc = {}
def disp(s): return ImageFont.truetype(f"{GF}/anton/Anton-Regular.ttf", s)
def sans(s, w="Bold"):
    k = (s, w)
    if k not in _fc:
        f = ImageFont.truetype(f"{GF}/dmsans/DMSans[opsz,wght].ttf", s)
        try: f.set_variation_by_name(w)
        except Exception: pass
        _fc[k] = f
    return _fc[k]
def semi(s): return sans(s, "Medium")
def mono(s): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
CH = (20, 21, 24); CH2 = (30, 32, 36); HEX = (40, 43, 48); EM = (46, 222, 146); AMB = (255, 178, 56)
RED = (255, 76, 76); OFF = (238, 236, 228); MUTE = (140, 144, 150); WIN = (34, 36, 41); WIN2 = (46, 49, 55)
SR = 24000; FPS = 30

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

def gear(d, cx, cy, r, teeth, ang, col, w=4):
    pts = []
    for k in range(teeth * 2):
        a0 = ang + k * math.pi / teeth
        rr = r if k % 2 == 0 else r * 0.82
        for da in (-0.32, 0.32):
            a = a0 + da * math.pi / teeth
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, outline=col, width=w)
    d.ellipse((cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), outline=col, width=w)

def hexbg(W, H, seed=3):
    im = Image.new("RGB", (W, H), CH); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(24 - 8 * t), int(25 - 8 * t), int(29 - 9 * t)))
    s = 46; hh = s * math.sqrt(3)
    for row in range(int(H / hh) + 2):
        for col in range(int(W / (s * 1.5)) + 2):
            cx = col * s * 1.5; cy = row * hh + (hh / 2 if col % 2 else 0)
            pts = [(cx + s * 0.92 * math.cos(math.pi / 3 * k), cy + s * 0.92 * math.sin(math.pi / 3 * k)) for k in range(6)]
            d.polygon(pts, outline=HEX)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((-W * 0.2, H * 0.35, W * 0.6, H * 1.4), fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(W // 10))
    im = Image.composite(Image.new("RGB", (W, H), (18, 60, 44)), im, glow)
    glow2 = Image.new("L", (W, H), 0); ImageDraw.Draw(glow2).ellipse((W * 0.6, -H * 0.4, W * 1.3, H * 0.5), fill=45)
    glow2 = glow2.filter(ImageFilter.GaussianBlur(W // 10))
    im = Image.composite(Image.new("RGB", (W, H), (80, 56, 20)), im, glow2)
    a = np.array(im).astype(np.int16); n = np.random.default_rng(seed).integers(-3, 4, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))

def zoomed(bg, W, H, f):
    """slow push-in from 1.0 to ~1.06 of the oversized background"""
    bw, bh = bg.size; z = 1 - 0.06 * f
    cw, chh = int(bw * z), int(bh * z)
    cw = max(cw, W); chh = max(chh, H)
    x0 = (bw - cw) // 2; y0 = (bh - chh) // 2
    return bg.crop((x0, y0, x0 + cw, y0 + chh)).resize((W, H), Image.BILINEAR)

GEARS_L = [(1500, 300, 150, 12, 0.10), (1690, 470, 90, 9, -0.17), (240, 980, 120, 10, 0.08)]
def gears(d, t, spec, col=(48, 52, 58)):
    for cx, cy, r, n, sp in spec: gear(d, cx, cy, r, n, t * sp, col, 4)

def check(d, cx, cy, sz, p, col=EM, w=10):
    if p <= 0: return
    a = (cx - sz * 0.5, cy); b = (cx - sz * 0.12, cy + sz * 0.38); c = (cx + sz * 0.55, cy - sz * 0.45)
    p1 = min(1, p / 0.4)
    d.line([a, (a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)], fill=col, width=w)
    if p > 0.4:
        p2 = (p - 0.4) / 0.6; d.line([b, (b[0] + (c[0] - b[0]) * p2, b[1] + (c[1] - b[1]) * p2)], fill=col, width=w)

def cursor(im, x, y, sc=1.0, click=0.0):
    c = Image.new("RGBA", (int(60 * sc), int(80 * sc)), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    pts = [(4, 4), (4, 62), (18, 48), (30, 74), (40, 69), (28, 44), (48, 44)]
    pts = [(px * sc, py * sc) for px, py in pts]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=max(2, int(3 * sc)))
    if click > 0:
        r = int(36 * sc * click); a = int(255 * (1 - click))
        ring = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((4, 4, 2 * r + 4, 2 * r + 4), outline=AMB + (a,), width=5)
        im.paste(ring, (int(x - r - 4), int(y - r - 4)), ring)
    im.paste(c, (int(x - 4 * sc), int(y - 4 * sc)), c)

def ease(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def codebar(im, x, y, w, h, t, big=False):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 4, fill=(44, 16, 18, 240), outline=RED + (255,), width=3)
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    r = h * 0.16; cx = h * 0.45; cy = h / 2
    d.ellipse((cx - r * (1 + 0.25 * pulse), cy - r * (1 + 0.25 * pulse), cx + r * (1 + 0.25 * pulse), cy + r * (1 + 0.25 * pulse)), fill=RED + (int(90 + 120 * pulse),))
    d.ellipse((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), fill=RED + (255,))
    tx = int(h * 0.85)
    if big:
        d.text((tx, h * 0.33), S["hook"]["line"], font=fit(S["hook"]["line"], mono, int(h * 0.22), w - tx - 20), fill=OFF + (255,), anchor="lm")
        d.text((tx, h * 0.70), S["hook"]["code"], font=fit(S["hook"]["code"], disp, int(h * 0.38), w - tx - 20), fill=RED + (255,), anchor="lm")
    else:
        line = S["hook"]["line"]; code = S["hook"]["code"]
        f1 = mono(int(h * 0.36)); f2 = disp(int(h * 0.56))
        d.text((tx, h / 2), line, font=f1, fill=OFF + (255,), anchor="lm")
        lw = d.textlength(line, font=f1)
        d.text((tx + lw + 30, h / 2), code, font=f2, fill=RED + (255,), anchor="lm")
    im.paste(lay, (x, y), lay)

# ---------- long-form ----------
W, H = 1920, 1080
BG = hexbg(int(W * 1.06), int(H * 1.06))
steps = S["steps"]; n = len(steps)
_cache = {}

def banner(im, i, s, t):
    p = 1 if i == 0 else ease(t / 0.45)
    oy = int(-200 * (1 - p))
    lay = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(0, 0), (W, 0), (W, 130), (0, 150)], fill=AMB + (255,))
    d.text((70, 72), S["ui"]["fix"].format(i + 1), font=disp(92), fill=CH + (255,), anchor="lm")
    tf = fit(s["title"], sans, 66, W - 520)
    d.text((420, 72), s["title"], font=tf, fill=CH + (255,), anchor="lm")
    im.paste(lay, (0, oy), lay)

def window(im, x, y, w, h, s, t, D, i):
    d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, w + 30, h + 40), 22, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh, (x - 30, y - 30), sh)
    d = ImageDraw.Draw(im)
    term = s.get("kind") == "term"
    d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(14, 16, 18) if term else WIN, outline=(70, 74, 82), width=2)
    d.rounded_rectangle((x, y, x + w, y + 64), 22, fill=WIN2); d.rectangle((x, y + 40, x + w, y + 64), fill=WIN2)
    for k, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x + 26 + k * 34, y + 22, x + 46 + k * 34, y + 42), fill=c)
    d.text((x + 150, y + 32), s["wtitle"], font=semi(28), fill=MUTE, anchor="lm")
    # typewriter breadcrumb / command lines
    full = s["path"]; tdur = min(D * 0.45, 0.06 * sum(len(p) for p in full) + 0.6)
    pre = len(full[0]) if i == 0 else 0  # fix 1: first line already on screen at frame 0
    tot = sum(len(p) for p in full)
    chars = pre + int((tot - pre) * min(1, t / tdur))
    yy = y + 110
    for li, line in enumerate(full):
        show = line[:max(0, chars)]; chars -= len(line)
        f = fit(line, mono, 40 if not term else 34, w - 90)
        if term:
            pr = ">> " if line.startswith("  ") else "PS> "
            d.text((x + 40, yy), pr, font=f, fill=EM, anchor="lm")
            d.text((x + 40 + d.textlength("PS> ", font=f), yy), show.strip(), font=f, fill=OFF, anchor="lm")
            endx = x + 40 + d.textlength("PS> " + show.strip(), font=f)
        else:
            d.text((x + 40, yy), show, font=f, fill=OFF if li == len(full) - 1 else MUTE, anchor="lm")
            endx = x + 40 + d.textlength(show, font=f)
        if 0 < len(show) < len(line) or (li == len(full) - 1 and len(show) == len(line) and int(t * 2.5) % 2 == 0):
            d.rectangle((endx + 4, yy - 22, endx + 22, yy + 22), fill=AMB)
        yy += 68 if not term else 74
        if len(show) < len(line): break
    # buttons
    btns = s["buttons"]; kk = s["key"]
    by = y + h - 150; bw = (w - 80 - 30 * (len(btns) - 1)) // len(btns)
    bstart = tdur + 0.2
    target = None
    for k, b in enumerate(btns):
        bx = x + 40 + k * (bw + 30)
        a = ease((t - bstart - k * 0.15) / 0.3)
        if a <= 0: continue
        z = 1.0
        if k == kk:
            hit = t - (bstart + 1.2)
            z = 1 + (0.05 * ease(hit / 0.3) if hit > 0 else 0) + 0.012 * math.sin(t * 6)
        cw, chh = int(bw * z), int(96 * z)
        cx0 = bx + bw // 2 - cw // 2; cy0 = by + 48 - chh // 2 + int(20 * (1 - a))
        if k == kk:
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            g = Image.new("RGBA", (cw + 80, chh + 80), (0, 0, 0, 0))
            ImageDraw.Draw(g).rounded_rectangle((40, 40, cw + 40, chh + 40), 20, fill=EM + (int(120 * pulse * a),))
            g = g.filter(ImageFilter.GaussianBlur(16)); im.paste(g, (cx0 - 40, cy0 - 40), g); d = ImageDraw.Draw(im)
            d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + chh), 18, fill=EM, outline=OFF, width=3)
            d.text((cx0 + cw // 2, cy0 + chh // 2), b, font=fit(b, sans, int(40 * z), cw - 30), fill=CH, anchor="mm")
            target = (cx0 + cw * 0.62, cy0 + chh * 0.62)
        else:
            d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + chh), 18, fill=WIN2, outline=(80, 84, 92), width=2)
            d.text((cx0 + cw // 2, cy0 + chh // 2), b, font=fit(b, semi, 36, cw - 30), fill=OFF, anchor="mm")
    # cursor travels to key button and clicks
    if target:
        mv = ease((t - bstart - 0.3) / 0.9)
        sx, sy = x + w * 0.55, y + 150
        cx = sx + (target[0] - sx) * mv; cy = sy + (target[1] - sy) * mv
        hit = t - (bstart + 1.2)
        cursor(im, cx, cy, 1.2, click=(hit / 0.5) if 0 < hit < 0.5 else 0)
        if hit > 0.5:
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((x + w - 200, y + 12, x + w - 20, y + 52), 20, fill=EM)
            check(d, x + w - 170, y + 32, 26, min(1, (hit - 0.5) / 0.4), col=CH, w=5)
            d.text((x + w - 145, y + 32), "DONE", font=sans(24), fill=CH, anchor="lm")
    # why line
    wa = ease((t - D * 0.5) / 0.4)
    if wa > 0:
        d = ImageDraw.Draw(im)
        wy = y + h + 26
        lay = Image.new("RGBA", (w, 80), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, w - 1, 79), 16, fill=(16, 40, 30, int(230 * wa)), outline=EM + (int(255 * wa),), width=2)
        ld.text((26, 40), S["ui"]["why"], font=sans(28), fill=EM + (int(255 * wa),), anchor="lm")
        wx = 26 + ld.textlength(S["ui"]["why"], font=sans(28)) + 24
        ld.text((wx, 40), s["why"], font=fit(s["why"], semi, 34, w - wx - 20), fill=OFF + (int(255 * wa),), anchor="lm")
        im.paste(lay, (x, wy + int(14 * (1 - wa))), lay)

def checklist(im, x, y, cur, t, done_extra=0.0):
    d = ImageDraw.Draw(im)
    d.text((x, y), S["ui"]["list"], font=sans(30), fill=MUTE, anchor="lm")
    for k, s in enumerate(steps):
        yy = y + 70 + k * 120
        active = k == cur
        fill = (40, 44, 34) if active else CH2
        d.rounded_rectangle((x, yy - 48, x + 420, yy + 48), 18, fill=fill, outline=AMB if active else (60, 64, 70), width=3 if active else 2)
        d.ellipse((x + 22, yy - 26, x + 74, yy + 26), outline=EM if k < cur else (AMB if active else MUTE), width=4)
        if k < cur: check(d, x + 48, yy, 34, 1, w=6)
        elif k == cur and done_extra > 0: check(d, x + 48, yy, 34, done_extra, w=6)
        else: d.text((x + 48, yy), str(k + 1), font=sans(28), fill=AMB if active else MUTE, anchor="mm")
        d.text((x + 96, yy), s["short"], font=fit(s["short"], sans, 34, 300), fill=OFF if active or k < cur else MUTE, anchor="lm")
    if active_ptr := (0 <= cur < n):
        yy = y + 70 + cur * 120; off = 8 * math.sin(t * 4)
        d.polygon([(x - 30 + off, yy - 16), (x - 8 + off, yy), (x - 30 + off, yy + 16)], fill=AMB)

def step_draw(i, s, t, D):
    tg = seg_start[i] + t
    im = zoomed(BG, W, H, tg / total_dur); d = ImageDraw.Draw(im); gears(d, tg, GEARS_L)
    banner(im, i, s, t)
    window(im, 80, 215, 1230, 600, s, t, D, i)
    checklist(im, 1420, 270, i, tg)
    codebar(im, 0, H - 110, W, 110, tg)
    return im

def outro_draw(t, D):
    tg = seg_start[n] + t
    im = zoomed(BG, W, H, tg / total_dur); d = ImageDraw.Draw(im); gears(d, tg, GEARS_L)
    lay = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(0, 0), (W, 0), (W, 130), (0, 150)], fill=EM + (255,))
    ld.text((70, 72), S["outro"]["title"], font=fit(S["outro"]["title"], disp, 92, W - 140), fill=CH + (255,), anchor="lm")
    im.paste(lay, (0, 0), lay); d = ImageDraw.Draw(im)
    for k, s in enumerate(steps):
        yy = 300 + k * 140; p = ease((t - 0.2 - k * 0.35) / 0.35)
        if p <= 0: continue
        ox = int(-300 * (1 - p))
        d.rounded_rectangle((90 + ox, yy - 56, 1300 + ox, yy + 56), 22, fill=CH2, outline=EM, width=3)
        d.ellipse((120 + ox, yy - 34, 188 + ox, yy + 34), fill=EM)
        check(d, 154 + ox, yy, 44, min(1, p * 1.4), col=CH, w=8)
        d.text((220 + ox, yy), s["title"], font=fit(s["title"], sans, 48, 1040), fill=OFF, anchor="lm")
    wa = ease((t - 1.2) / 0.4)
    if wa > 0:
        lay = Image.new("RGBA", (1210, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, 1209, 149), 22, fill=(60, 20, 20, int(235 * wa)), outline=RED + (int(255 * wa),), width=3)
        ld.text((30, 40), S["ui"]["warn"], font=sans(32), fill=RED + (int(255 * wa),), anchor="lm")
        f, ll = wrap(S["outro"]["warn"], semi, 34, 1150, 2)
        for j, l in enumerate(ll): ld.text((30, 85 + j * 40), l, font=f, fill=OFF + (int(255 * wa),), anchor="lm")
        im.paste(lay, (90, 735), lay)
    # big turning gear with tick on the right
    d = ImageDraw.Draw(im)
    gear(d, 1640, 520, 200, 14, tg * 0.25, EM, 10)
    d.ellipse((1560, 440, 1720, 600), fill=EM)
    check(d, 1640, 520, 90, ease((t - 0.6) / 0.5), col=CH, w=14)
    codebar(im, 0, H - 110, W, 110, tg)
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
    # low minor pulse + soft bell every two beats (different bed from the blueprint/arpeggio videos)
    base = (110.0, 130.81, 164.81)
    pad = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.07 * tt)) for f in base) / 3
    beat = 0.75; ph = tt % beat
    pulse = np.sin(2 * np.pi * 55 * tt) * np.exp(-ph * 9) * 0.6
    bells = (659.25, 587.33, 523.25, 493.88); idx = (tt // (beat * 2)).astype(int) % 4; ph2 = tt % (beat * 2)
    bell = np.sin(2 * np.pi * np.take(bells, idx) * tt) * np.exp(-ph2 * 3.5) * 0.22
    return (pad * 0.7 + pulse + bell) * 10 ** (db / 20)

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
    im = hexbg(TW, TH, seed=11); d = ImageDraw.Draw(im)
    gear(d, 1010, 330, 230, 14, 0.2, EM, 12)
    d.ellipse((900, 220, 1120, 440), fill=EM); check(d, 1010, 330, 120, 1, col=CH, w=18)
    d.polygon([(0, 0), (TW, 0), (TW, 100), (0, 120)], fill=AMB)
    d.text((50, 56), S["thumb"]["top"], font=fit(S["thumb"]["top"], disp, 78, TW - 100), fill=CH, anchor="lm")
    y = 250
    for line, ff, sz, col in ((S["thumb"]["codes"][0], mono, 64, OFF), (S["thumb"]["codes"][1], disp, 170, RED)):
        f = fit(line, ff, sz, 760)
        d.text((56, y + 5), line, font=f, fill=(0, 0, 0), anchor="lm"); d.text((50, y), line, font=f, fill=col, anchor="lm")
        y += 170
    st = Image.new("RGBA", (640, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 636, 116), 20, fill=EM, outline=CH, width=6)
    sd.text((320, 62), S["thumb"]["stamp"], font=fit(S["thumb"]["stamp"], disp, 78, 590), fill=CH, anchor="mm")
    st = st.rotate(-3, expand=True, resample=Image.BICUBIC); im.paste(st, (40, 560), st)
    d.text((1010, 620), S["thumb"]["sub"], font=fit(S["thumb"]["sub"], sans, 46, 460), fill=OFF, anchor="mm")
    im.save(f"{O}/{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = hexbg(int(SW * 1.06), int(SH * 1.06), seed=21)
sh = S["short"]; items = sh["items"]
GEARS_S = [(900, 820, 170, 12, 0.12), (150, 1180, 110, 9, -0.2)]

def short_draw(k, t, D, cta=False, first=False):
    si = k - 1 if not cta else len(items)
    tg = seg_start[si] + t
    im = zoomed(SBG, SW, SH, tg / total_dur); d = ImageDraw.Draw(im); gears(d, tg, GEARS_S)
    codebar(im, 50, 110, 980, 230, tg, big=True)
    d = ImageDraw.Draw(im)
    cur = k - 1 if not cta else len(items)
    # progress ring with step number
    cx, cy, r = SW // 2, 640, 210
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(60, 64, 70), width=26)
    if not cta:
        frac = (cur + min(1, t / max(0.1, D))) / len(items)
        p = 1 if first else ease(t / 0.35)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=AMB, width=26)
        f = disp(int(250 * (0.7 + 0.3 * p)))
        d.text((cx, cy - 10), str(cur + 1), font=f, fill=OFF, anchor="mm")
        d.text((cx, cy + 130), S["ui"]["of"].format(len(items)), font=sans(40), fill=MUTE, anchor="mm")
    else:
        d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=EM, width=26)
        check(d, cx, cy, 200, ease(t / 0.5), w=26)
    # current step card
    if not cta:
        p = 1 if first else ease(t / 0.35); ox = int(-900 * (1 - p))
        lay = Image.new("RGBA", (980, 250), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, 979, 249), 30, fill=AMB + (255,))
        lf, ll = wrap(items[cur][0], sans, 74, 900)
        yy = 125 - (len(ll) - 1) * 42
        for line in ll: ld.text((490, yy), line, font=lf, fill=CH + (255,), anchor="mm"); yy += 84
        im.paste(lay, (50 + ox, 920), lay); d = ImageDraw.Draw(im)
        sub = items[cur][2]
        sf_, sl = wrap(sub, semi, 46, 960, 2)
        yy = 1220
        for line in sl: d.text((SW // 2, yy), line, font=sf_, fill=OFF, anchor="mm"); yy += 58
    # checklist
    y0 = 1400
    for j, it in enumerate(items):
        yy = y0 + j * 120
        done = j < cur
        d.rounded_rectangle((60, yy, 1020, yy + 100), 50, fill=(28, 46, 36) if done else CH2, outline=EM if done else (64, 68, 74), width=3)
        d.ellipse((90, yy + 22, 146, yy + 78), outline=EM if done else MUTE, width=4)
        if done: check(d, 118, yy + 50, 36, 1, w=6)
        d.text((176, yy + 50), it[0], font=fit(it[0], sans, 44, 800), fill=OFF if done or j == cur else MUTE, anchor="lm")
    if cta:
        p = ease(t / 0.35)
        st = Image.new("RGBA", (980, 230), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 976, 226), 30, fill=EM, outline=CH, width=6)
        sd.text((490, 76), sh["cta"][0], font=fit(sh["cta"][0], disp, 76, 900), fill=CH, anchor="mm")
        sd.text((490, 164), sh["cta"][1], font=fit(sh["cta"][1], sans, 48, 900), fill=CH, anchor="mm")
        z = 0.85 + 0.15 * p; st = st.resize((int(980 * z), int(230 * z)))
        im.paste(st, (SW // 2 - st.width // 2, 1020 - st.height // 2), st)
    return im

if ONLY in ("all", "short"):
    sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(1, t, D, first=True)]
    for i, it in enumerate(items):
        if i == 0: continue
        sp.append(seg(say(it[1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i + 1, t, D))
    sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
    so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -29)
    print("short", round(stot, 1))
