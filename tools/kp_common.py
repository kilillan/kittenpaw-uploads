"""Shared helpers for Kitten Paw makers (TTS, render, easing, text fitting). Looks live in each maker."""
import os, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

SR = 24000; FPS = 30
B = "/home/claude/tts"
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
CJK = "/usr/share/fonts/opentype/noto/"
_fc = {}

def font(path, size, wght=None, index=0):
    k = (path, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(path, size, index=index)
        if wght is not None:
            try:
                axes = f.get_variation_axes()
                vals = [wght if a.get("name", b"") in (b"Weight", "Weight") or a.get("tag", "") == "wght" else a["default"] for a in axes]
                try: f.set_variation_by_axes(vals)
                except Exception: f.set_variation_by_axes([wght])
            except Exception:
                pass
        _fc[k] = f
    return _fc[k]

def ease(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def back(p):
    p = max(0.0, min(1.0, p)); c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

_d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
def tl(text, f): return _d.textlength(text, font=f)
def fit(text, ff, size, maxw):
    while size > 14 and tl(text, ff(size)) > maxw: size -= 2
    return ff(size)
def wrap(text, ff, size, maxw, lines=2, cjk=False):
    while True:
        f = ff(size); out = [""]
        units = list(text) if cjk else text.split()
        for w in units:
            t = (out[-1] + ("" if cjk else " ") + w).strip() if not cjk else out[-1] + w
            if tl(t, f) <= maxw: out[-1] = t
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

def pan(bg, W, H, f, zoom=0.07, dx=0.12, dy=0.0):
    z = 1.0 + zoom * f; bw, bh = bg.size
    cw, ch = int(bw / z), int(bh / z)
    x0 = int((bw - cw) * (0.5 + dx * (f - 0.5))); y0 = int((bh - ch) * (0.5 + dy * (f - 0.5)))
    x0 = max(0, min(bw - cw, x0)); y0 = max(0, min(bh - ch, y0))
    return bg.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)

# ---------- TTS ----------
_K = None; _G = None
def say(txt, voice, speed, lang):
    global _K, _G
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(f"{B}/kokoro-v1.0.fp16.onnx", f"{B}/voices-v1.0.bin")
    if lang == "JA":
        if _G is None:
            from misaki import ja; _G = ja.JAG2P()
        r = _G(txt); ph = r[0] if isinstance(r, tuple) else r
        a, _ = _K.create(ph, voice=voice, speed=speed, is_phonemes=True)
    else:
        a, _ = _K.create(txt, voice=voice, speed=speed, lang="en-us")
    return a
def seg(a, lead, tail): return np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(tail * SR))])

STATE = {}
def render(out_dir, name, Wd, Hd, segs, drawers, bed, music_db=-30):
    T = f"{out_dir}/tmp"; os.makedirs(T, exist_ok=True)
    durs = [len(a) / SR for a in segs]
    starts = [sum(durs[:k]) for k in range(len(durs))]; total = sum(durs)
    STATE["starts"] = starts; STATE["total"] = total
    v = np.concatenate(segs); tt = np.arange(len(v)) / SR
    env = np.minimum(1, np.minimum(tt / 1.0, (tt[-1] - tt) / 1.2))
    m = v * 0.95 + bed(tt) * 10 ** (music_db / 20) * env; m = m / np.abs(m).max() * 0.89
    sf.write(f"{T}/{name}.wav", m, SR)
    out = f"{out_dir}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Hd}", "-r", str(FPS), "-i", "-",
                          "-i", f"{T}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out + ".part.mp4"],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    nf = int(math.ceil(total * FPS)); k = 0
    for fi in range(nf):
        tg = fi / FPS
        while k < len(durs) - 1 and tg >= starts[k + 1]: k += 1
        t = tg - starts[k]
        im = drawers[k](t, durs[k], tg).convert("RGB")
        if fi == 0 or abs(t - 0.4) < 0.5 / FPS or abs(t - durs[k] * 0.85) < 0.5 / FPS:
            im.save(f"{T}/{name}_f{fi:05d}.jpg", quality=80)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.replace(out + ".part.mp4", out)
    return out, total, starts

# ---------- music beds (each maker picks one) ----------
def bed_drone(tt):
    # low tension drone with slow pulse (military / tactical)
    f0 = 55.0
    pulse = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 2.4) ** 2
    s = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * tt) + 0.25 * np.sin(2 * np.pi * f0 * 2.01 * tt)) * pulse
    kick_ph = tt % 0.8; kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-kick_ph * 30)) * kick_ph) * np.exp(-kick_ph * 9)
    return s * 0.35 + kick * 0.5

def bed_airy(tt):
    # soft major pad with gentle bell arpeggio
    chords = ((261.63, 329.63, 392.0), (220.0, 277.18, 329.63), (246.94, 311.13, 369.99), (196.0, 246.94, 293.66))
    bar = 3.2; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    pad = np.zeros_like(tt)
    for j in range(3):
        f = np.array([c[j] for c in chords])[idx]
        pad += np.sin(2 * np.pi * f * tt) * 0.25
    step = (ph // 0.4).astype(int) % 3
    fb = np.array([[c[j] for j in range(3)] for c in chords])[idx, step] * 2
    on = ph % 0.4
    bell = np.sin(2 * np.pi * fb * tt) * np.exp(-on * 7)
    return pad * 0.6 + bell * 0.5

def bed_marimba(tt):
    # warm wooden pluck groove (light, friendly)
    notes = (392.0, 440.0, 523.25, 587.33, 523.25, 440.0, 392.0, 329.63)
    st = 0.3; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    pl = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 4 * tt)) * np.exp(-on * 12)
    bass = np.sin(2 * np.pi * np.array((98.0, 98.0, 130.81, 130.81, 110.0, 110.0, 98.0, 98.0))[(tt // 1.2).astype(int) % 8] * tt) * 0.4
    return pl * 0.6 + bass
