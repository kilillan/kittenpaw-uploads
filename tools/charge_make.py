"""Mint battery theme (iPhone won't charge / stops at 80%). Japanese.
Usage: charge_make.py
Look: bright mint-to-white gradient with faint diagonal lightning hatch, charcoal ink, lightning yellow + mint accents.
Layout: big horizontal battery across the CENTER-TOP that fills a little more with each fix (percent counter ticks up,
lightning bolt pulses). Below: step number disc slides in from the left, title, then the instruction appears as a TYPEWRITER
line inside a rounded 'phone notification' card; key words underlined with a growing yellow marker.
Symptom tag TOP-LEFT ('iPhoneが充電できない'). Light motion: battery shimmer sweeps, bolt pulses, background hatch drifts.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_charge_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

MINT = (46, 196, 166); MINTL = (214, 246, 236); WHITE = (255, 255, 255); CHAR = (34, 40, 46); YEL = (255, 214, 10)
DIM = (120, 140, 136); RED = (240, 90, 80)

SYM = "iPhoneが充電できない"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="ケーブルと電源アダプタを変える", card="ケーブルと|電源アダプタを|変える", lines=["別のケーブル・電源アダプタで試す", "壁のコンセントに直接さす"], mark="別のケーブル", level=(0.06, 0.3),
         why="断線したケーブルが、いちばん多い原因です",
         say="まず、ケーブルと電源アダプタを、別のものに変えてみます。壁のコンセントに直接さすのがポイント。いちばん多い原因は、ケーブルの断線です。"),
    dict(title="充電端子のゴミを確認", card="充電端子の|ゴミを確認", lines=["明るい場所で端子の中を見る", "ホコリは乾いたやわらかいブラシで"], mark="ホコリ", level=(0.3, 0.52),
         why="ポケットのホコリが詰まると、端子が奥まで入りません",
         say="次に、充電端子の中をのぞいてみてください。ポケットのホコリが詰まると、ケーブルが奥まで入らず、充電できません。"),
    dict(title="強制再起動する", card="強制再起動", lines=["音量を上げる › 音量を下げる", "サイドボタンをロゴが出るまで長押し"], mark="長押し", level=(0.52, 0.76),
         why="充電の制御が止まっている時に、立ち上げ直せます",
         say="それでも充電されなければ、強制再起動。音量を上げるボタン、下げるボタンの順に押して、サイドボタンを、ロゴが出るまで長押しします。"),
    dict(title="80%で止まるなら設定を確認", card="80%で止まるなら|設定を確認", lines=["設定 › バッテリー › 充電", "充電の上限・最適化をチェック"], mark="充電の上限", level=(0.76, 0.8),
         why="故障ではなく、バッテリーを長持ちさせる機能です",
         say="八十パーセントで止まる場合は、故障ではありません。設定、バッテリー、充電で、充電の上限や最適化を確認しましょう。"),
]
HOOK = "アイフォンが充電できない時は、この順番で。"
OUTRO = dict(tip="本体が熱い時は、冷えるまで充電が止まることがあります",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def mintbg(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H * 0.6 + (1 - xx / W) * 0.4)[..., None]
    arr = np.array(WHITE, np.float32) * (1 - t) + np.array(MINTL, np.float32) * t
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for k in range(-H, W, 90):
        d.line([(k, H), (k + H, 0)], fill=(46, 196, 166, 18), width=14)
    return im
BG = mintbg(int(W * 1.08), int(H * 1.08))

def bolt(d, cx, cy, s, col):
    pts = [(cx + 0.1 * s, cy - 0.6 * s), (cx - 0.35 * s, cy + 0.08 * s), (cx - 0.02 * s, cy + 0.08 * s),
           (cx - 0.12 * s, cy + 0.6 * s), (cx + 0.35 * s, cy - 0.08 * s), (cx + 0.02 * s, cy - 0.08 * s)]
    d.polygon(pts, fill=col)

def battery(im, lvl, tg, charging=True):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 700, 110, 1700, 330
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=WHITE, outline=CHAR, width=10)
    d.rounded_rectangle((x1 + 6, y0 + 80, x1 + 40, y1 - 80), 12, fill=CHAR)
    iw = (x1 - x0 - 40) * lvl
    col = RED if lvl < 0.2 else (YEL if lvl < 0.5 else MINT)
    if iw > 4:
        bar = Image.new("RGB", (int(iw), y1 - y0 - 40), col); bd = ImageDraw.Draw(bar, "RGBA")
        sx = int(((tg * 300) % (iw + 300)) - 150)
        bd.polygon([(sx, 0), (sx + 60, 0), (sx + 10, bar.height), (sx - 50, bar.height)], fill=(255, 255, 255, 90))
        m = Image.new("L", bar.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bar.width - 1, bar.height - 1), 32, fill=255)
        im.paste(bar, (x0 + 20, y0 + 20), m)
    pct = int(round(lvl * 100))
    d.text((x1 - 60, (y0 + y1) / 2), f"{pct}%", font=blk(96), fill=CHAR, anchor="rm", stroke_width=6, stroke_fill=WHITE)
    if charging:
        s = 150 * (1 + 0.06 * math.sin(tg * 5))
        bolt(d, x0 + 140, (y0 + y1) / 2, s, CHAR)

def tag(im, tg):
    d = ImageDraw.Draw(im)
    w = tl(SYM, blk(40)) + 110
    pr = 2 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    d.rounded_rectangle((40 - pr, 30 - pr, 40 + w + pr, 110 + pr), 40, outline=RED, width=3)
    d.rounded_rectangle((40, 30, 40 + w, 110), 38, fill=CHAR)
    bolt(d, 85, 70, 50, YEL)
    d.text((120, 70), SYM, font=blk(40), fill=WHITE, anchor="lm")

def body(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.5)
    cx = int(-200 + 400 * p)
    d.ellipse((cx - 110, 410, cx + 110, 630), fill=MINT)
    d.text((cx, 520), str(i + 1), font=blk(150), fill=WHITE, anchor="mm")
    tp = 1 if first else ease((t - 0.15) / 0.4)
    c = tuple(int(CHAR[j] * tp + 240 * (1 - tp)) for j in range(3))
    d.text((360, 470), "対処法", font=bld(36), fill=MINT, anchor="lm")
    d.text((360, 545), s["title"], font=fit(s["title"], blk, 86, 1500), fill=c, anchor="lm")
    # notification card
    x0, y0, x1, y1 = 360, 660, 1860, 900
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 16, x1 + 8, y1 + 16), 40, fill=(20, 80, 70, 50))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=WHITE)
    t0 = -10 if first else 0.6
    full = "".join(s["lines"])
    tot = len(full); rate = tot / 2.2
    shown = tot if t - t0 > 2.2 else max(0, int((t - t0) * rate))
    used = 0
    for k, ln in enumerate(s["lines"]):
        n = max(0, min(len(ln), shown - used)); used += len(ln)
        y = y0 + 70 + k * 100
        f = fit(ln, bld, 52, x1 - x0 - 120)
        if n > 0:
            # yellow marker under the key phrase
            mi = ln.find(s["mark"])
            if mi >= 0 and n >= mi + len(s["mark"]):
                mp = ease((t - t0 - 2.3) / 0.5) if not first else 1
                mx0 = x0 + 60 + tl(ln[:mi], f); mx1 = mx0 + tl(s["mark"], f) * mp
                d.rectangle((mx0, y + 8, mx1, y + 30), fill=YEL)
            d.text((x0 + 60, y), ln[:n], font=f, fill=CHAR, anchor="lm")
            if n < len(ln) and int(t * 4) % 2 == 0:
                cxp = x0 + 60 + tl(ln[:n], f) + 6
                d.rectangle((cxp, y - 28, cxp + 6, y + 28), fill=MINT)

def why(im, txt, t, start, pre="なぜ効く？  "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    c = tuple(int(DIM[j] * p + 250 * (1 - p)) for j in range(3))
    d.text((380, 980), pre + txt, font=fit(pre + txt, bld, 40, 1480), fill=c, anchor="lm")
    d.rounded_rectangle((360, 955, 368, 1005), 4, fill=MINT)

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=-0.2, dy=0.1)
    first = i == 0
    a, b = s["level"]
    lv = a + (b - a) * ease((t - 1.0) / max(1, D - 2))
    battery(im, lv, tg)
    tag(im, tg)
    body(im, i, s, t, first)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=-0.2, dy=0.1)
    battery(im, min(1.0, 0.8 + 0.2 * ease(t / 2)), tg)
    tag(im, tg)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        x = 60 + k * 460; y = 430 + int(40 * (1 - p))
        d.rounded_rectangle((x, y, x + 430, y + 420), 36, fill=WHITE)
        d.ellipse((x + 30, y + 30, x + 130, y + 130), fill=MINT); check(d, x + 80, y + 80, 44, ease((t - 0.5 - k * 0.3) / 0.4), WHITE, 9)
        lines = s["card"].split("|"); f = blk(44)
        for j, ln in enumerate(lines):
            d.text((x + 30, y + 200 + j * 62), ln, font=f, fill=CHAR, anchor="lm")
    why(im, OUTRO["tip"], t, 1.3, pre="ひとこと：  ")
    return im

def thumb():
    TW, TH = 1280, 720
    im = mintbg(TW, TH); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 760, 250, 1210, 420
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=WHITE, outline=CHAR, width=10)
    d.rounded_rectangle((x1 + 4, y0 + 55, x1 + 30, y1 - 55), 10, fill=CHAR)
    d.rounded_rectangle((x0 + 18, y0 + 18, x0 + 18 + 60, y1 - 18), 24, fill=RED)
    bolt(d, x0 + 260, (y0 + y1) / 2, 130, CHAR)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=CHAR); d.text((190, 75), "iPhone", font=blk(48), fill=WHITE, anchor="mm")
    d.text((50, 240), "充電", font=blk(170), fill=CHAR, anchor="lm")
    d.text((50, 420), "できない", font=blk(150), fill=RED, anchor="lm")
    d.rounded_rectangle((50, 520, 700, 610), 45, fill=YEL)
    d.text((375, 565), "80%で止まる原因も", font=blk(52), fill=CHAR, anchor="mm")
    d.text((50, 670), "すぐ試せる4つの直し方", font=bld(46), fill=CHAR, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_pluck(tt):
    chords = ((220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94))
    bar = 2.4; idx = (tt // bar).astype(int) % 4; ph = tt % bar
    out = np.zeros_like(tt)
    for j in range(3):
        f = np.array([c[j] for c in chords])[idx]
        on = (ph - j * 0.2) % 0.8
        out += np.sin(2 * np.pi * f * 2 * tt) * np.exp(-on * 6) * 0.3
    pad = np.sin(2 * np.pi * np.array([c[0] for c in chords])[idx] * tt) * 0.3
    return out + pad

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_pluck, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
