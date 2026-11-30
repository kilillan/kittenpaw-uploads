"""GTA6 patch-update video, daytime 'patch notes checklist' theme: long-form, Short, thumbnail.
Usage: gta_patch_make.py <key> <JA|EN>   (spec in gta_patch_specs.py)"""
import sys, os, json, subprocess, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gta_patch_specs import SPECS
key, lang = sys.argv[1], sys.argv[2]
S = SPECS[key][lang]
B = "/home/claude/tts"; O = f"{B}/gtapatch_{key}_{lang}"; T = f"{O}/tmp"; os.makedirs(T, exist_ok=True)
FD = "/usr/share/fonts/opentype/noto/"
def black(s): return ImageFont.truetype(FD + "NotoSansCJK-Black.ttc", s, index=0)
def bold(s): return ImageFont.truetype(FD + "NotoSansCJK-Bold.ttc", s, index=0)
def med(s): return ImageFont.truetype(FD + "NotoSansCJK-Medium.ttc", s, index=0)
NAVY = (14, 38, 64); CORAL = (255, 92, 80); TEAL = (0, 168, 176); SAND = (255, 226, 170); WHITE = (255, 255, 255)
GREEN = (36, 190, 110); GREY = (178, 190, 200); YEL = (255, 214, 64)
SR = 24000

def fit(text, ff, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 18 and d.textlength(text, font=ff(size)) > maxw: size -= 2
    return ff(size)

# ---------- background: Leonida daytime beach ----------
def frond_palm(d, x, y, h, flip=1, col=(18, 84, 82)):
    pts = [(x + flip * 60 * math.sin(i / 20 * 1.3) * (i / 20), y - h * i / 20) for i in range(21)]
    for i in range(20): d.line([pts[i], pts[i + 1]], fill=(70, 60, 50), width=int(20 - 10 * i / 20))
    tx, ty = pts[-1]
    for ang in (-170, -140, -115, -85, -55, -25, 5, 190):
        a = math.radians(ang); L = h * 0.4; p = [(tx, ty)]
        for k in range(1, 13):
            s = k / 12; p.append((tx + math.cos(a) * L * s, ty + math.sin(a) * L * s * 0.55 + s * s * L * 0.5))
        for k in range(12): d.line([p[k], p[k + 1]], fill=col, width=max(4, int(22 * (1 - k / 12))))

def beach(W, H, horizon, sand_y, palms=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    a, b = (120, 210, 240), (255, 222, 190)
    for y in range(horizon):
        t = (y / horizon) ** 1.6; d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    for y in range(horizon, sand_y):
        t = (y - horizon) / max(1, sand_y - horizon); d.line([(0, y), (W, y)], fill=(int(20 + 30 * t), int(150 + 40 * t), int(180 + 20 * t)))
    rng = np.random.default_rng(7)
    for _ in range(140):
        y = int(rng.uniform(horizon + 4, sand_y - 4)); x = int(rng.uniform(0, W)); L = int(rng.uniform(12, 60))
        d.line([(x, y), (x + L, y)], fill=(210, 245, 250), width=2)
    pts = [(0, sand_y)] + [(x, sand_y + 18 * math.sin(x / 140)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)]
    d.polygon(pts, fill=SAND)
    d.line([(x, sand_y + 18 * math.sin(x / 140)) for x in range(0, W + 40, 40)], fill=WHITE, width=6)
    # soft sun + clouds
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((W * 0.78, horizon * 0.15, W * 0.78 + horizon * 0.35, horizon * 0.5), fill=255)
    im = Image.composite(Image.new("RGB", (W, H), (255, 248, 220)), im, glow.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    for cx, cy, s in ((W * 0.2, horizon * 0.25, 1.0), (W * 0.55, horizon * 0.15, 0.7), (W * 0.4, horizon * 0.45, 0.5)):
        for dx, dy, r in ((0, 0, 60), (70, -20, 75), (150, 0, 55), (80, 20, 60)):
            d.ellipse((cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s), fill=(255, 255, 255))
    if palms:
        frond_palm(d, int(W * 0.975), H + 20, int(H * 0.62), -1)
    return im

def shadow_box(im, box, r=28, fill=WHITE, off=10, alpha=90):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((box[0] + off, box[1] + off, box[2] + off, box[3] + off), r, fill=(10, 30, 50, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, r, fill=fill)

def outlined(im, xy, text, font, fill, stroke=NAVY, sw=8, anchor="ls"):
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)

def tick(d, x, y, s, col=GREEN):
    d.ellipse((x - s, y - s, x + s, y + s), fill=col)
    d.line([(x - s * 0.5, y), (x - s * 0.1, y + s * 0.42), (x + s * 0.55, y - s * 0.45)], fill=WHITE, width=max(4, int(s * 0.28)), joint="curve")

def tape(im, xy, segs, size=42, angle=-2):
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1))); f = black(size)
    w = int(sum(d0.textlength(s, font=f) for s in segs)) + 70; h = size + 46
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.polygon([(0, 6), (w - 6, 0), (w, h - 6), (6, h)], fill=YEL + (255,))
    x = 35
    for i, s in enumerate(segs):
        td.text((x, h / 2), s, font=f, fill=NAVY if i % 2 == 0 else CORAL, anchor="lm"); x += d0.textlength(s, font=f)
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(t, xy, t)

W, H = 1920, 1080
BG = beach(W, H, 520, 860)
n = len(S["steps"])

def header(im):
    d = ImageDraw.Draw(im); h = S["hook"]
    shadow_box(im, (60, 40, 60 + 36 + d.textlength(h["chip"], font=bold(38)) + 36, 112), 36, NAVY, 6, 60)
    d.text((96, 76), h["chip"], font=bold(38), fill=WHITE, anchor="lm")

def checklist(im, box, cur, ticked, items, title, fs=40, rowmax=96):
    x0, y0, x1, y1 = box; shadow_box(im, box, 30)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y0 + 96), 30, fill=TEAL); d.rectangle((x0, y0 + 60, x1, y0 + 96), fill=TEAL)
    d.text((x0 + 40, y0 + 50), title, font=fit(title, black, 42, x1 - x0 - 80), fill=WHITE, anchor="lm")
    rowh = min(rowmax, (y1 - y0 - 140) // max(1, len(items)))
    for i, it in enumerate(items):
        y = y0 + 130 + i * rowh + rowh // 2
        if i == cur: d.rounded_rectangle((x0 + 22, y - rowh // 2 + 6, x1 - 22, y + rowh // 2 - 6), 18, fill=(255, 236, 232))
        r = int(fs * 0.65)
        if i < cur or (i == cur and ticked): tick(d, x0 + 44 + r, y, r)
        else: d.rounded_rectangle((x0 + 44, y - r, x0 + 44 + 2 * r, y + r), 10, outline=CORAL if i == cur else GREY, width=5)
        col = NAVY if i <= cur else GREY
        d.text((x0 + 80 + 2 * r, y), it, font=fit(it, bold if i != cur else black, fs, x1 - x0 - 130 - 2 * r), fill=col, anchor="lm")

def path_bar(im, box, a, b):
    x0, y0, x1, y1 = box; shadow_box(im, box, 24, NAVY, 8, 70); d = ImageDraw.Draw(im)
    fa = fit(a, med, 34, (x1 - x0) * 0.55); d.text((x0 + 34, (y0 + y1) / 2), a + "  ›", font=fa, fill=(200, 225, 240), anchor="lm")
    xa = x0 + 34 + d.textlength(a + "  ›", font=fa) + 22
    fb = fit(b, black, 38, x1 - xa - 50); wb = d.textlength(b, font=fb)
    d.rounded_rectangle((xa, y0 + 18, xa + wb + 44, y1 - 18), 22, fill=CORAL)
    d.text((xa + 22, (y0 + y1) / 2), b, font=fb, fill=WHITE, anchor="lm")

def step_frames(i, s):
    out = []
    for tk in (False, True):
        im = BG.copy(); header(im)
        outlined(im, (90, 330), S.get("num", "FIX {n}" if lang == "EN" else "その{n}").format(n=i + 1), black(150), WHITE, NAVY, 10)
        outlined(im, (96, 450), s["title"], fit(s["title"], black, 74, 780), CORAL, WHITE, 8)
        dd = ImageDraw.Draw(im); wsub = dd.textlength(s["sub"], font=bold(36))
        shadow_box(im, (92, 500, 92 + wsub + 48, 560), 30, WHITE, 5, 50); dd.text((116, 530), s["sub"], font=bold(36), fill=NAVY, anchor="lm")
        checklist(im, (960, 150, 1840, 640), i, tk, [x["title"] for x in S["steps"]], S["list_title"])
        path_bar(im, (960, 680, 1840, 790), s["card"][1], s["card"][2])
        lab = s["card"][0]; d = ImageDraw.Draw(im)
        tape(im, (80, 610), list(s["cap"]))
        shadow_box(im, (96, 760, 96 + 40 + d.textlength(lab, font=bold(32)) + 40, 820), 30, TEAL, 5, 60)
        d.text((136, 790), lab, font=bold(32), fill=WHITE, anchor="lm")
        out.append(im)
    return out

def hook_frame():
    im = beach(W, H, 520, 860); h = S["hook"]
    outlined(im, (100, 230), "GTA6" if lang == "JA" else "GTA 6", black(130), WHITE, NAVY, 10)
    outlined(im, (100, 420), h["ver"], black(170), CORAL, WHITE, 10)
    outlined(im, (104, 560), h["sub"], fit(h["sub"], black, 78, 1300), NAVY, WHITE, 8)
    tape(im, (100, 640), [h["stamp"]], 70, -4)
    return im

def outro_frame():
    im = BG.copy(); header(im)
    outlined(im, (90, 260), S["outro"]["title"], fit(S["outro"]["title"], black, 96, 820), CORAL, WHITE, 8)
    for i, s in enumerate(S["steps"]):
        y = 360 + i * 110
        outlined(im, (100, y), f"{i+1}", black(64), WHITE, NAVY, 6, anchor="lm")
        outlined(im, (170, y), s["title"], fit(s["title"], black, 52, 700), NAVY, WHITE, 5, anchor="lm")
    x0, y0, x1, y1 = 960, 150, 1840, 820; shadow_box(im, (x0, y0, x1, y1), 30); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y0 + 96), 30, fill=CORAL); d.rectangle((x0, y0 + 60, x1, y0 + 96), fill=CORAL)
    d.text((x0 + 40, y0 + 50), S["fixed_title"], font=black(42), fill=WHITE, anchor="lm")
    for k, f in enumerate(S["fixed"]):
        y = y0 + 150 + k * 92; tick(d, x0 + 66, y, 24)
        d.text((x0 + 116, y), f, font=fit(f, bold, 38, x1 - x0 - 160), fill=NAVY, anchor="lm")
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

def run(c): subprocess.run(c, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def clip(pngs, dur, out, size, tick_at=0.8):
    """Slow push-in zoom; optional second image (ticked) fades in over the first."""
    w, h = size; frames = max(2, int(round(dur * 30)))
    if len(pngs) == 2:
        cmd = ["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", pngs[0], "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", pngs[1],
               "-filter_complex", f"[1]format=rgba,fade=t=in:st={tick_at}:d=0.3:alpha=1[b];[0][b]overlay=shortest=1,format=yuv420p,scale={w}:{h},zoompan=z='min(1.035,1+0.035*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps=30"]
    else:
        cmd = ["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", pngs[0],
               "-filter_complex", f"format=yuv420p,scale={w}:{h},zoompan=z='min(1.035,1+0.035*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps=30"]
    cmd += ["-frames:v", str(frames), "-r", "30", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".part.mp4"]
    run(cmd); os.replace(out + ".part.mp4", out)

def assemble(parts, name, size, music_db=-32):
    lst = open(f"{T}/{name}.txt", "w"); aud = []; t = 0; marks = []
    for j, (imgs, a, lead, tail) in enumerate(parts):
        seg = np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(tail * SR))]); dur = len(seg) / SR
        frames = int(round(dur * 30)); seg = np.concatenate([seg, np.zeros(max(0, int(frames / 30 * SR) - len(seg)))])[: int(frames / 30 * SR)]
        aud.append(seg); ps = []
        for k, img in enumerate(imgs): p = f"{T}/{name}_{j}_{k}.png"; img.save(p); ps.append(p)
        clip(ps, frames / 30, f"{T}/{name}_{j}.mp4", size)
        lst.write(f"file '{T}/{name}_{j}.mp4'\n"); marks.append(t); t += frames / 30
    lst.close()
    v = np.concatenate(aud); tt = np.arange(len(v)) / SR
    beat = (np.sin(2 * np.pi * 2.0 * tt) > 0.92).astype(float) * np.sin(2 * np.pi * 60 * tt) * 0.25
    pad = (sum(np.sin(2 * np.pi * f * tt) for f in (130.81, 164.81, 196.0, 261.63)) / 4 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * tt)) + beat) * 10 ** (music_db / 20)
    env = np.minimum(1, np.minimum(tt / 1.0, (tt[-1] - tt) / 1.2)); m = v * 0.95 + pad * env; m = m / np.abs(m).max() * 0.89
    sf.write(f"{T}/{name}.wav", m, SR)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/{name}.txt", "-c", "copy", f"{T}/{name}_v.mp4"])
    out = f"{O}/{name}.mp4"
    run(["ffmpeg", "-y", "-i", f"{T}/{name}_v.mp4", "-i", f"{T}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out); return out, t, marks

# long-form
parts = []
for i, s in enumerate(S["steps"]):
    txt = (S["hook"]["say"] + " " + s["say"]) if i == 0 else s["say"]
    parts.append((step_frames(i, s), say(txt), 0.05 if i == 0 else 0.25, 0.35))
parts.append(([outro_frame()], say(S["outro"]["say"]), 0.2, 0.8))
lo, ltot, lmarks = assemble(parts, f"gta6_{key}_{lang}", (W, H))
hook_frame().resize((1280, 720), Image.LANCZOS).save(f"{O}/gta6_{key}_{lang}_thumb.jpg", quality=92)

# Short (vertical)
SW, SH = 1080, 1920
SBG = beach(SW, SH, 760, 1560, palms=False)
sh = S["short"]
def short_frames(k, cta=False):
    out = []
    for tk in ((False, True) if k > 0 and not cta else (True,)):
        im = SBG.copy(); h = S["hook"]
        outlined(im, (SW // 2, 190), "GTA6" if lang == "JA" else "GTA 6", black(110), WHITE, NAVY, 9, anchor="mm")
        outlined(im, (SW // 2, 340), h["ver"], fit(h["ver"], black, 130, 980), CORAL, WHITE, 9, anchor="mm")
        outlined(im, (SW // 2, 470), h["sub"], fit(h["sub"], black, 64, 980), NAVY, WHITE, 7, anchor="mm")
        items = [x[0] for x in sh["items"]]
        cur = k - 1 if not cta else len(items)
        checklist(im, (60, 600, SW - 60, 600 + 150 + 150 * len(items)), cur, tk, items, S["list_title"], fs=58, rowmax=150)
        if cta:
            c = sh["cta"]; y = 600 + 150 + 150 * len(items) + 70
            shadow_box(im, (90, y, SW - 90, y + 300), 34, YEL, 10, 80); d = ImageDraw.Draw(im)
            d.text((SW // 2, y + 66), c[0], font=bold(46), fill=NAVY, anchor="mm")
            d.text((SW // 2, y + 160), c[1], font=fit(c[1], black, 100, 860), fill=CORAL, anchor="mm")
            d.text((SW // 2, y + 250), c[2], font=bold(40), fill=NAVY, anchor="mm")
        out.append(im)
    return out
sp = [(short_frames(0), say(sh["intro"]), 0.05, 0.2)]
for i, it in enumerate(sh["items"]): sp.append((short_frames(i + 1), say(it[1]), 0.05, 0.2))
sp.append((short_frames(len(sh["items"]), True), say(sh["end"]), 0.05, 0.9))
so, stot, _ = assemble(sp, f"short_gta6_{key}_{lang}", (SW, SH), music_db=-30)
json.dump({"long": lo, "long_dur": round(ltot, 1), "marks": [round(x, 1) for x in lmarks], "short": so, "short_dur": round(stot, 1)}, open(f"{O}/info.json", "w"))
print(key, lang, round(ltot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in lmarks], "short", round(stot, 1))
