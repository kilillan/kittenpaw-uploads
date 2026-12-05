"""Bright 'Wi-Fi signal' theme for console network errors (e.g. PS5 NW-102261-2 'cannot connect to the server').
Usage: psnet_make.py <key> <EN|JA> [all|long|short]
Look: LIGHT theme (paper white / soft sky blue) with big pulsing Wi-Fi arcs, faint diagonal hatching, slow pan.
Palette: paper / navy / signal blue / amber / red / green. Fonts: Noto Sans CJK Black + Bold.
Layout: split screen. Left = 'symptom' column with a mock error dialog (warning triangle, message, code) and a
'why it works' card that fades in. Right = step header that slides in from the right, menu-path breadcrumb chips that
pop in one at a time with a zoom (key chip turns blue, pulses, gets a tick), optional note pill, and a checklist row
along the bottom that fills in step by step.
Short: dialog card on top, step card, vertical chip stack, checklist dots."""
import sys, os, subprocess, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from psnet_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/psnet_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
_fc = {}
def _f(name, s):
    k = (name, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{name}.ttc", s, index=0)
    return _fc[k]
def blk(s): return _f("Black", s)
def bold(s): return _f("Bold", s)
def med(s): return _f("Medium", s)

PAPER = (242, 245, 250); PAPER2 = (222, 230, 244); NAVY = (20, 32, 62); BLUE = (36, 104, 236); SKY = (150, 186, 250)
AMBER = (250, 168, 36); RED = (226, 66, 70); GREEN = (34, 172, 106); GREY = (118, 128, 150); WHITE = (255, 255, 255)
SR = 24000; FPS = 30
JA = lang == "JA"

def ease(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)
def back(p):
    p = max(0, min(1, p)); c = 1.7; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 14 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)
def wrap(text, ff, size, maxw, lines=2):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while True:
        f = ff(size); out = [""]
        toks = list(text) if (" " not in text.strip()) else text.split(" ")
        joiner = "" if " " not in text.strip() else " "
        for w in toks:
            tl = (out[-1] + joiner + w) if out[-1] else w
            if d.textlength(tl, font=f) <= maxw: out[-1] = tl
            else:
                if w in "、。）」" and out[-1]: out[-1] += w; continue
                out.append(w)
        if len(out) <= lines or size < 20: return f, out
        size -= 2

def check(d, cx, cy, sz, p, col, w=10):
    if p <= 0: return
    a = (cx - sz * 0.5, cy); b = (cx - sz * 0.12, cy + sz * 0.38); c = (cx + sz * 0.55, cy - sz * 0.45)
    p1 = min(1, p / 0.4)
    d.line([a, (a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)], fill=col, width=w)
    if p > 0.4:
        p2 = (p - 0.4) / 0.6; d.line([b, (b[0] + (c[0] - b[0]) * p2, b[1] + (c[1] - b[1]) * p2)], fill=col, width=w)

def paper(W, H, seed=2):
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(PAPER, np.float32) * (1 - t) + np.array(PAPER2, np.float32) * t
    a = np.repeat(a, W, axis=1)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in range(-H, W, 46): d.line([(x, H), (x + H, 0)], fill=(232, 237, 246), width=2)
    rng = np.random.default_rng(seed); arr = np.array(im).astype(np.int16)
    arr += rng.integers(-2, 3, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def pan(bg, W, H, f):
    bw, bh = bg.size; x0 = int((bw - W) * f); return bg.crop((x0, 0, x0 + W, H))

def arcs(im, cx, cy, r, t, col=SKY, n=4, broken=True):
    d = ImageDraw.Draw(im)
    for k in range(n):
        rr = r * (k + 1) / n; ph = 0.5 + 0.5 * math.sin(t * 2.2 - k * 0.9)
        c = tuple(int(col[j] * (0.55 + 0.45 * ph) + PAPER[j] * (0.45 - 0.45 * ph)) for j in range(3))
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 225, 315, fill=c, width=max(8, int(r * 0.07)))
    d.ellipse((cx - r * 0.07, cy - r * 0.07, cx + r * 0.07, cy + r * 0.07), fill=col)

def card(im, box, r=28, fill=WHITE, outline=None, shadow=True, w=3):
    x0, y0, x1, y1 = [int(v) for v in box]
    if shadow:
        sh = Image.new("RGBA", (x1 - x0 + 60, y1 - y0 + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 38, x1 - x0 + 30, y1 - y0 + 38), r, fill=(40, 60, 110, 50))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh, (x0 - 30, y0 - 30), sh)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), r, fill=fill, outline=outline, width=w)

def warn(d, cx, cy, s, col=AMBER):
    d.polygon([(cx, cy - s * .5), (cx + s * .56, cy + s * .45), (cx - s * .56, cy + s * .45)], fill=col)
    d.rounded_rectangle((cx - s * .05, cy - s * .18, cx + s * .05, cy + s * .18), 4, fill=WHITE)
    d.ellipse((cx - s * .06, cy + s * .25, cx + s * .06, cy + s * .37), fill=WHITE)

def dialog(im, x, y, w, t, scale=1.0):
    h = int(430 * scale); dg = S["dialog"]
    card(im, (x, y, x + w, y + h), int(26 * scale))
    d = ImageDraw.Draw(im)
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    warn(d, x + w / 2, y + 95 * scale, 110 * scale * (1 + 0.05 * pulse))
    f = fit(dg["msg"], bold, int(44 * scale), w - 60 * scale)
    d.text((x + w / 2, y + 215 * scale), dg["msg"], font=f, fill=NAVY, anchor="mm")
    cf = fit(dg["code"], blk, int(66 * scale), w - 60 * scale)
    d.rounded_rectangle((x + 30 * scale, y + 290 * scale, x + w - 30 * scale, y + 370 * scale), int(16 * scale), fill=(255, 236, 236), outline=RED, width=3)
    d.text((x + w / 2, y + 330 * scale), dg["code"], font=cf, fill=RED, anchor="mm")
    d.text((x + w / 2, y + h - 30 * scale), "OK", font=bold(int(30 * scale)), fill=GREY, anchor="mm")
    return h

def chips(im, rows, keyrc, t, t0, x0, y0, maxw, first=False, gap=0.32, vertical=False, fz0=40):
    d = ImageDraw.Draw(im)
    flat = [(r, c) for r in range(len(rows)) for c in range(len(rows[r]))]
    pre = len(rows[0]) if first else 0
    tick_at = t0 + (len(flat) - pre) * gap + 0.4
    kr, kc = keyrc; y = y0
    for r, row in enumerate(rows):
        fz = fz0; d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        def widths(fz): return [d0.textlength(c, font=bold(fz)) + 56 for c in row]
        ws = widths(fz); arrow = 56
        while not vertical and sum(ws) + arrow * (len(row) - 1) > maxw and fz > 22: fz -= 2; ws = widths(fz)
        x = x0
        for c, txt in enumerate(row):
            idx = flat.index((r, c))
            p = 1.0 if idx < pre else (t - t0 - (idx - pre) * gap) / 0.35
            wv = ws[c]
            if vertical: x = x0 + (maxw - wv) / 2
            if p > 0:
                z = back(p) if p < 1 else 1.0
                is_key = (r, c) == (kr, kc)
                if is_key and t > tick_at: z *= 1 + 0.07 * ease((t - tick_at) / 0.3) + 0.02 * math.sin(t * 7)
                cw, ch = wv * z, 84 * z; cx, cy = x + wv / 2, y + 42
                fill = BLUE if (is_key and t > tick_at) else WHITE
                if is_key and t > tick_at:
                    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
                    ImageDraw.Draw(g).rounded_rectangle((cx - cw / 2 - 10, cy - ch / 2 - 10, cx + cw / 2 + 10, cy + ch / 2 + 10), 30, fill=SKY + (int(120 + 80 * math.sin(t * 6)),))
                    g = g.filter(ImageFilter.GaussianBlur(10)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
                d.rounded_rectangle((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), int(22 * z), fill=fill, outline=BLUE if is_key else (196, 206, 226), width=3)
                d.text((cx, cy), txt, font=bold(max(14, int(fz * z))), fill=WHITE if fill == BLUE else NAVY, anchor="mm")
                if is_key and t > tick_at + 0.15:
                    q = ease((t - tick_at - 0.15) / 0.35); bx, by = cx + cw / 2 - 6, cy - ch / 2 + 4
                    d.ellipse((bx - 24, by - 24, bx + 24, by + 24), fill=GREEN, outline=WHITE, width=3); check(d, bx, by, 26, q, WHITE, 5)
            if vertical:
                y += 112
                if c < len(row) - 1 and p > 0.5: d.text((x0 + maxw / 2, y - 14), "▼", font=bold(26), fill=SKY, anchor="mm")
            else:
                if c < len(row) - 1 and p > 0.6: d.text((x + wv + arrow / 2, y + 42), "›", font=blk(54), fill=SKY, anchor="mm")
                x += wv + arrow
        if not vertical: y += 120
    return tick_at, y

def checklist(im, cur, t, x0, y0, x1, labels, h=74, done_all=False):
    d = ImageDraw.Draw(im); n = len(labels); gap = 18; w = (x1 - x0 - gap * (n - 1)) / n
    for k, lab in enumerate(labels):
        x = x0 + k * (w + gap); done = done_all or k < cur; act = (k == cur) and not done_all
        fill = (226, 246, 236) if done else (WHITE if act else (232, 237, 246))
        oc = GREEN if done else (BLUE if act else (200, 208, 226))
        grow = 4 * math.sin(t * 4) if act else 0
        d.rounded_rectangle((x, y0 - grow, x + w, y0 + h + grow), h // 2, fill=fill, outline=oc, width=4 if act else 3)
        cx = x + 44; cy = y0 + h / 2
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=GREEN if done else (BLUE if act else (200, 208, 226)))
        if done: check(d, cx, cy, 24, 1, WHITE, 5)
        else: d.text((cx, cy), str(k + 1), font=bold(26), fill=WHITE, anchor="mm")
        d.text((x + 80, cy), lab, font=fit(lab, bold, 30, w - 100), fill=NAVY if (done or act) else GREY, anchor="lm")

# ---------- long-form ----------
W, H = 1920, 1080
BG = paper(int(W * 1.08), H)
steps = S["steps"]; n = len(steps); LABELS = [s["short"] for s in steps]

def left(im, t, tg, why_txt=None, why_lab=None, why_start=99, ok=False):
    d = ImageDraw.Draw(im)
    d.text((70, 70), S["ui"]["sym"], font=bold(30), fill=GREY, anchor="lm")
    d.rounded_rectangle((70 + d.textlength(S["ui"]["sym"], font=bold(30)) + 16, 58, 70 + d.textlength(S["ui"]["sym"], font=bold(30)) + 110, 84), 13, fill=NAVY)
    d.text((70 + d.textlength(S["ui"]["sym"], font=bold(30)) + 63, 71), S["dev"], font=bold(20), fill=WHITE, anchor="mm")
    dialog(im, 60, 110, 580, tg)
    if ok:
        pa = ease(t / 0.5); d = ImageDraw.Draw(im)
        if pa > 0:
            st = Image.new("RGBA", (360, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((4, 4, 356, 116), 26, fill=GREEN + (255,), outline=WHITE + (255,), width=6)
            sd.text((180, 62), S["ui"]["ok"], font=fit(S["ui"]["ok"], blk, 54, 320), fill=WHITE + (255,), anchor="mm")
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC); z = 0.6 + 0.4 * back(pa)
            st = st.resize((int(st.width * z), int(st.height * z))); im.paste(st, (int(350 - st.width / 2), int(215 - st.height / 2)), st)
    if why_txt:
        pa = ease((t - why_start) / 0.5)
        if pa > 0:
            oy = int(40 * (1 - pa))
            card(im, (60, 600 + oy, 640, 900 + oy), 24, fill=(232, 240, 255), shadow=False)
            d = ImageDraw.Draw(im)
            d.text((96, 646 + oy), why_lab, font=bold(30), fill=BLUE, anchor="lm")
            f, ll = wrap(why_txt, bold, 34, 500, 4)
            yy = 706 + oy
            for l in ll: d.text((96, yy), l, font=f, fill=NAVY, anchor="lm"); yy += f.size + 14

def step_draw(i, s, t, D):
    tg = seg_start[i] + t
    im = pan(BG, W, H, tg / total_dur); arcs(im, 1700, 330, 300, tg)
    p = 1 if i == 0 else ease(t / 0.45); ox = int(300 * (1 - p))
    d = ImageDraw.Draw(im)
    d.ellipse((720 + ox, 80, 880 + ox, 240), fill=BLUE)
    lab = S["ui"]["fix"].format(i + 1)
    d.text((800 + ox, 160), lab, font=fit(lab, blk, 50 if JA else 40, 140), fill=WHITE, anchor="mm")
    f, ll = wrap(s["title"], blk, 72, 960, 2)
    yy = 160 - (len(ll) - 1) * 44
    for l in ll: d.text((920 + ox, yy), l, font=f, fill=NAVY, anchor="lm"); yy += 88
    tick_at, yend = chips(im, s["rows"], s["key"], t, 0.5 if i else 0.0, 720, 330, 1140, first=(i == 0))
    if s.get("note"):
        pa = ease((t - tick_at) / 0.4)
        if pa > 0:
            d = ImageDraw.Draw(im); nf = fit(s["note"], bold, 36, 1060)
            d.rounded_rectangle((720, yend + 10, 1860, yend + 90), 40, fill=(255, 244, 222), outline=AMBER, width=3)
            d.text((1290, yend + 50), s["note"], font=nf, fill=NAVY, anchor="mm")
    left(im, t, tg, s["why"], S["ui"]["why"], max(1.0, min(D * 0.45, tick_at + 0.3)))
    checklist(im, i, tg, 720, 930, 1860, LABELS)
    return im

def outro_draw(t, D):
    tg = seg_start[n] + t
    im = pan(BG, W, H, tg / total_dur); arcs(im, 1700, 330, 300, tg, col=(120, 210, 170))
    d = ImageDraw.Draw(im)
    f, ll = wrap(S["outro"]["title"], blk, 68, 1120, 2)
    yy = 160
    for l in ll: d.text((720, yy), l, font=f, fill=NAVY, anchor="lm"); yy += 84
    for k, s in enumerate(steps):
        p = ease((t - 0.2 - k * 0.25) / 0.35)
        if p <= 0: continue
        y = 340 + k * 120; ox = int(120 * (1 - p))
        card(im, (720 + ox, y, 1500 + ox, y + 96), 48, shadow=False, outline=(200, 230, 214))
        d = ImageDraw.Draw(im)
        d.ellipse((740 + ox, y + 14, 808 + ox, y + 82), fill=GREEN); check(d, 774 + ox, y + 48, 32, min(1, p * 1.4), WHITE, 6)
        d.text((830 + ox, y + 48), s["title"], font=fit(s["title"], bold, 40, 650), fill=NAVY, anchor="lm")
    left(im, t, tg, S["outro"]["tip"], S["ui"]["tip"], 1.2, ok=True)
    checklist(im, n, tg, 720, 930, 1860, LABELS, done_all=True)
    return im

# ---------- TTS ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
G = None
if JA:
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
    # bright marimba-like arpeggio over soft major pads, gentle shaker
    prog = ((261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 349.23), (196.0, 246.94, 293.66, 392.0))
    bar = 2.0; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    note = ((ph // 0.25).astype(int)) % 4; on = ph % 0.25
    f = np.array(prog)[idx, note]
    mar = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 4 * tt)) * np.exp(-on * 14)
    pad = sum(np.sin(2 * np.pi * np.array([p[j] for p in prog])[idx] / 2 * tt) for j in range(3)) / 3
    sh = np.random.default_rng(3).standard_normal(len(tt)) * np.exp(-(tt % 0.5) * 40) * 0.05
    return (mar * 0.5 + pad * 0.35 + sh) * 10 ** (db / 20)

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
    im = paper(TW, TH, seed=9); arcs(im, 1110, 185, 150, 1.0, col=SKY)
    d = ImageDraw.Draw(im); th = S["thumb"]
    d.line([(1035, 40), (1185, 170)], fill=RED, width=16); d.line([(1185, 40), (1035, 170)], fill=RED, width=16)
    d.rounded_rectangle((50, 40, 50 + d.textlength(th["top"], font=blk(64)) + 60, 140), 30, fill=NAVY)
    d.text((80, 90), th["top"], font=blk(64), fill=WHITE, anchor="lm")
    f = fit(th["code"], blk, 170, 1160)
    d.text((56, 285), th["code"], font=f, fill=WHITE, anchor="lm", stroke_width=10, stroke_fill=NAVY)
    d.text((56, 285), th["code"], font=f, fill=RED, anchor="lm")
    mf = fit(th["msg"], blk, 70, 800)
    card(im, (50, 400, 165 + d.textlength(th["msg"], font=mf) + 40, 520), 26)
    d = ImageDraw.Draw(im); warn(d, 110, 460, 70)
    d.text((165, 460), th["msg"], font=mf, fill=NAVY, anchor="lm")
    st = Image.new("RGBA", (500, 160), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 496, 156), 34, fill=BLUE, outline=WHITE, width=8)
    sd.text((250, 82), th["stamp"], font=fit(th["stamp"], blk, 92, 440), fill=WHITE, anchor="mm")
    st = st.rotate(-5, expand=True, resample=Image.BICUBIC); im.paste(st, (700, 540), st)
    im.save(f"{O}/psnet_{key}_{lang}_thumb.jpg", quality=92)
thumb()

# ---------- Short ----------
SW, SH = 1080, 1920
SBG = paper(int(SW * 1.1), SH, seed=5)
sh = S["short"]; items = sh["items"]

def short_draw(k, t, D, cta=False, first=False):
    si = len(items) if cta else k
    tg = seg_start[si] + t
    im = pan(SBG, SW, SH, tg / total_dur); arcs(im, 880, 240, 200, tg)
    dialog(im, 90, 90, 640, tg, scale=0.95)
    d = ImageDraw.Draw(im)
    if not cta:
        p = 1 if first else ease(t / 0.35); ox = int(400 * (1 - p))
        card(im, (60 + ox, 590, 1020 + ox, 820), 36, outline=BLUE, w=5)
        d = ImageDraw.Draw(im)
        d.ellipse((90 + ox, 625, 250 + ox, 785), fill=BLUE)
        d.text((170 + ox, 705), str(k + 1), font=blk(96), fill=WHITE, anchor="mm")
        f, ll = wrap(items[k][0], blk, 66, 720, 2)
        yy = 705 - (len(ll) - 1) * 40
        for l in ll: d.text((280 + ox, yy), l, font=f, fill=NAVY, anchor="lm"); yy += 80
        parts = [x.strip() for x in items[k][2].split("›")]
        chips(im, [parts], (0, len(parts) - 1), t, 0.0 if first else 0.3, 90, 880, 900, first=first, vertical=True, fz0=46)
    else:
        p = ease(t / 0.4)
        cx, cy, r = SW // 2, 840, 180
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN); check(d, cx, cy, 180, p, WHITE, 24)
        st = Image.new("RGBA", (980, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 976, 246), 40, fill=BLUE, outline=WHITE, width=6)
        sd.text((490, 92), sh["cta"][0], font=fit(sh["cta"][0], blk, 64, 900), fill=WHITE, anchor="mm")
        sd.text((490, 178), sh["cta"][1], font=fit(sh["cta"][1], bold, 44, 900), fill=WHITE, anchor="mm")
        z = 0.85 + 0.15 * back(p); st = st.resize((int(980 * z), int(250 * z)))
        im.paste(st, (SW // 2 - st.width // 2, 1220 - st.height // 2), st)
    d = ImageDraw.Draw(im); cur = len(items) if cta else k
    for j in range(len(items)):
        cx = SW // 2 + (j - (len(items) - 1) / 2) * 140; cy = 1530
        done = j < cur; act = j == cur
        r = 40 + (5 * math.sin(tg * 5) if act else 0)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN if done else (BLUE if act else (210, 216, 232)))
        if done: check(d, cx, cy, 40, 1, WHITE, 7)
        else: d.text((cx, cy), str(j + 1), font=blk(40), fill=WHITE, anchor="mm")
    return im

if ONLY in ("all", "short"):
    sp = [seg(say(sh["intro"] + " " + items[0][1]), 0.05, 0.2)]; sd_ = [lambda t, D: short_draw(0, t, D, first=True)]
    for i in range(1, len(items)):
        sp.append(seg(say(items[i][1]), 0.05, 0.2)); sd_.append(lambda t, D, i=i: short_draw(i, t, D))
    sp.append(seg(say(sh["end"]), 0.05, 0.9)); sd_.append(lambda t, D: short_draw(len(items), t, D, cta=True))
    so, stot, _ = render(f"short_{key}_{lang}", SW, SH, sp, sd_, -28)
    print("short", round(stot, 1))
