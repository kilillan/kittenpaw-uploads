#!/usr/bin/env python3
"""English Jobs Japan video maker: long-form (1920x1080) and, with "format": "vertical" in the spec, Shorts (1080x1920). 30 fps.

    python3 ejj_video.py SPEC.json            full render -> /home/claude/tts/ejj_<slug>/<slug>.mp4
    python3 ejj_video.py SPEC.json --stills   only a few preview frames (fast layout check)

The spec is a list of scenes; each scene has a type (see tools/ejj/stage.html), its data, a short "chapter" name and
"beats". A beat is one narrated sentence (optional "hl": N puts the spotlight on item N of the scene while it is read): "say" is what the voice reads (write numbers and symbols the way they
should be spoken), optional "cap" is what the caption shows (use digits and yen signs there), and "show" is how many
of the scene's items are visible from that sentence on. Narration is Kokoro TTS; visuals are drawn by stage.html in
headless Chrome and captured frame by frame, so everything moves with the voice.
Needs: kokoro-onnx + soundfile (models in /home/claude/tts, see tools/README.md), playwright, google-chrome, ffmpeg.
"""
import sys, os, json, re, subprocess, math, pathlib
import numpy as np, soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
TTS = "/home/claude/tts"; SR = 24000; FPS = 30
# Pace (Sam, 2026-12-11: "more fast paced so people don't click away"). Defaults are brisk; a spec may override them.
VOICE, SPEED = "af_heart", 1.08       # default voice and speaking rate
GAP, SCENE_GAP, TAIL = .12, .26, 1.8  # silence after a sentence, after a scene, and after the last line (seconds)
MAX_STILL = 4.5                        # longest the picture may go without something new appearing (seconds)
spec = json.load(open(sys.argv[1], encoding="utf-8")); STILLS = "--stills" in sys.argv
VERT = spec.get("format") == "vertical"; W, H = (1080, 1920) if VERT else (1920, 1080)   # Shorts: 1080x1920, larger type, single column (stage.html body.v)
slug = spec["slug"]; OUT = f"{TTS}/ejj_{slug}"; os.makedirs(OUT, exist_ok=True)

# ---------- narration ----------
from kokoro_onnx import Kokoro
K = Kokoro(f"{TTS}/kokoro-v1.0.fp16.onnx", f"{TTS}/voices-v1.0.bin")
def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(.02 * SR)): min(len(a), idx[-1] + int(.06 * SR))]
import hashlib
def say(t):
    v, sp = spec.get("voice", VOICE), spec.get("speed", SPEED)
    f = f"{OUT}/tts_{hashlib.md5(f'{v}|{sp}|{t}'.encode()).hexdigest()[:12]}.npy"      # cache, so re-renders after a layout fix are quick
    if os.path.exists(f): return np.load(f)
    a, _ = K.create(t, voice=v, speed=sp, lang="en-us"); a = trim(a.astype(np.float32)); np.save(f, a); return a
def chunks(text, n=spec.get("cap_chars", 24 if VERT else 54)):
    """Caption text in pieces of up to n characters, breaking after punctuation when possible."""
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
        if cur and cur[-1] in ".?!:;" and len(cur) > n * .45: out.append(cur); cur = ""
    if cur: out.append(cur)
    return out

parts, beats, scenes, t = [np.zeros(int(.15 * SR), np.float32)], [], [], .15
for si, sc in enumerate(spec["scenes"]):
    t0 = t
    for bi, b in enumerate(sc["beats"]):
        a = say(b["say"]); d = len(a) / SR; cs = chunks(b.get("cap", b["say"]))
        w = [len(c) + 3 for c in cs]; c0 = t; ch = []
        for c, wt in zip(cs, w): c1 = c0 + d * wt / sum(w); ch.append(dict(t0=round(c0, 3), t1=round(c1, 3), text=c)); c0 = c1
        last = bi == len(sc["beats"]) - 1
        gap = b.get("gap", spec.get("scene_gap", SCENE_GAP) if last else spec.get("gap", GAP))
        beats.append(dict(scene=si, show=b.get("show", 99), hl=b.get("hl", 0), t0=round(t, 3), t1=round(t + d, 3), tEnd=round(t + d + gap, 3), chunks=ch))
        parts += [a, np.zeros(int(gap * SR), np.float32)]; t += d + gap
    scenes.append(dict(t0=round(t0, 3), t1=round(t, 3)))
tail = spec.get("tail", TAIL); parts.append(np.zeros(int(tail * SR), np.float32)); t += tail
scenes[-1]["t1"] = round(t, 3); beats[-1]["tEnd"] = round(t, 3)
TOTAL = round(t, 3); voice = np.concatenate(parts); N = len(voice)
TL = dict(total=TOTAL, beats=beats, scenes=scenes)
json.dump(TL, open(f"{OUT}/timeline.json", "w"), indent=1)
def mmss(x): return f"{int(x // 60)}:{int(x % 60):02d}"
chap = "\n".join(f"{mmss(s['t0'] if i else 0)} {spec['scenes'][i].get('chapter_title') or spec['scenes'][i].get('chapter', '')}" for i, s in enumerate(scenes))
open(f"{OUT}/chapters.txt", "w").write(chap + "\n")
print("duration", mmss(TOTAL), f"({TOTAL}s)", "| words", sum(len(b["say"].split()) for s in spec["scenes"] for b in s["beats"]))
print(chap)
# pace report: how fast it talks, how long each scene lasts, and every stretch where nothing new appears on screen
words = sum(len(b["say"].split()) for s in spec["scenes"] for b in s["beats"]); talk = sum(b["t1"] - b["t0"] for b in beats)
print(f"pace: {words / talk * 60:.0f} words a minute while speaking, {words / TOTAL * 60:.0f} overall | scenes average {TOTAL / len(scenes):.1f}s, longest {max(s['t1'] - s['t0'] for s in scenes):.1f}s")
chg, prev = [], None
for b in beats:
    k = (b["scene"], b["show"], b["hl"])
    if prev is None or k[0] != prev[0] or k[1] > prev[1] or (k[2] and k[2] != prev[2]): chg.append(b["t0"])
    prev = k
chg.append(TOTAL - tail); slow = [(a, z) for a, z in zip(chg, chg[1:]) if z - a > MAX_STILL]
print(f"pace: something new on screen every {(TOTAL - tail) / (len(chg) - 1):.1f}s on average, longest wait {max(z - a for a, z in zip(chg, chg[1:])):.1f}s")
for a, z in slow: print(f"  PACE WARNING: nothing new on screen from {mmss(a)} to {mmss(z)} ({z - a:.1f}s). Split the sentence, reveal an item, or add \"hl\".")
long_ = [b for s in spec["scenes"] for b in s["beats"] if len(b["say"].split()) > 18]
for b in long_: print(f"  PACE WARNING: sentence over 18 words: {b['say'][:70]}...")

# ---------- music and mix ----------
def music(n, seed):
    """Quiet pad with a soft plucked pattern. The chord set and tempo change with the seed so videos do not share a bed."""
    rng = np.random.default_rng(seed); tt = np.arange(n) / SR; out = np.zeros(n, np.float32)
    prog = [[[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 60, 64], [55, 59, 62, 67]],
            [[50, 57, 62, 65], [55, 59, 62, 67], [48, 55, 60, 64], [45, 52, 57, 60]],
            [[52, 59, 64, 67], [48, 55, 60, 64], [55, 59, 62, 66], [50, 57, 62, 66]]][seed % 3]
    bpm = [80, 86, 92][(seed // 3) % 3]; bar = 4 * 60 / bpm; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    nb = int(math.ceil(n / SR / bar))
    for k in range(nb):
        ch = prog[(k // 2) % len(prog)]; s0 = int(k * bar * SR); s1 = min(n, int((k + 1) * bar * SR) + int(.6 * SR))
        if s0 >= n: break
        x = tt[s0:s1] - k * bar; env = np.clip(x / .5, 0, 1) * np.clip((bar + .6 - x) / .8, 0, 1)
        pad = sum(np.sin(2 * np.pi * hz(m - 12) * x) * .22 + np.sin(2 * np.pi * hz(m) * x) * .1 for m in ch)
        out[s0:s1] += (pad * env).astype(np.float32)
        for q in range(8):
            if rng.random() < .22: continue
            p0 = s0 + int(q * bar / 8 * SR); p1 = min(n, p0 + int(.5 * SR))
            if p0 >= n: break
            y = tt[p0:p1] - tt[p0]; m = ch[int(rng.integers(0, len(ch)))] + 12
            out[p0:p1] += (np.sin(2 * np.pi * hz(m) * y) * np.exp(-y * 7) * .16).astype(np.float32)
    return out
rms = lambda a: float(np.sqrt(np.mean(a ** 2)) + 1e-9)
voice = voice / (np.max(np.abs(voice)) + 1e-9) * .82
seed = sum(map(ord, slug))
m = music(N, seed); act = np.abs(voice) > .02
m *= rms(voice[act]) * 10 ** (spec.get("music_db", -21) / 20) / rms(m)
fade = np.minimum(np.clip(np.arange(N) / (SR * .8), 0, 1), np.clip((N - np.arange(N)) / (SR * 2.2), 0, 1)); m *= fade
tick = np.zeros(N, np.float32)
for b in beats:                      # a soft tick when something new appears
    p0 = int(b["t0"] * SR); y = np.arange(int(.07 * SR)) / SR
    if p0 + len(y) < N: tick[p0:p0 + len(y)] += (np.sin(2 * np.pi * 1320 * y) * np.exp(-y * 60) * .035).astype(np.float32)
mix = np.tanh((voice + m + tick) * 1.05) / np.tanh(1.05) * .92
sf.write(f"{OUT}/audio.wav", mix, SR)
print(f"audio: voice {20 * math.log10(rms(voice[act])):.1f} dB, music {20 * math.log10(rms(m)):.1f} dB, mix peak {np.max(np.abs(mix)):.2f}")

# ---------- frames ----------
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--font-render-hinting=none"])
    pg = br.new_page(viewport={"width": W, "height": H}); pg.goto((HERE / "ejj" / "stage.html").as_uri())
    pg.evaluate("([s,t])=>STAGE.load(s,t)", [spec, TL]); pg.wait_for_timeout(300)
    if STILLS:
        ts = sorted(set([.05, 1.2] + [round((s["t0"] + s["t1"]) / 2, 2) for s in scenes] + [round(s["t1"] - .7, 2) for s in scenes] + [TOTAL - .5]))
        for i, x in enumerate(ts):
            pg.evaluate("t=>STAGE.seek(t)", x); pg.screenshot(path=f"{OUT}/still_{i:02d}_{x:07.2f}.png")
        print("stills", len(ts), OUT); br.close(); sys.exit(0)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-", "-i", f"{OUT}/audio.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                           "-shortest", "-movflags", "+faststart", f"{OUT}/{slug}.mp4"], stdin=subprocess.PIPE)
    last, buf, shots = None, None, 0
    for f in range(int(TOTAL * FPS)):
        key = pg.evaluate("t=>STAGE.seek(t)", f / FPS)
        if key != last: buf = pg.screenshot(type="jpeg", quality=93); last = key; shots += 1
        ff.stdin.write(buf)
    ff.stdin.close(); ff.wait()
    pg.evaluate("t=>STAGE.seek(t)", scenes[0]["t1"] - .8); pg.screenshot(path=f"{OUT}/frame_open.png")
    br.close()
print("done", f"{OUT}/{slug}.mp4", "| drawn frames", shots, "of", int(TOTAL * FPS))
