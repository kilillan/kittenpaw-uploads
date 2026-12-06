"""Retro living-room TV theme (Nintendo Switch not showing on TV). Japanese.
Usage: tv_make.py
Look: warm 70s living room: mustard / burnt orange / chocolate stripes on a cream wall, a rounded CRT-style TV outline at
the TOP-CENTER whose screen shows the symptom (static noise + '信号がありません') until the outro, when it turns into
a colourful test card. Layout: below the TV a horizontal 'connection chain' of chips (e.g. コンセント › ACアダプター › ドック ›
HDMI › テレビ) that light up one by one in the correct order with a moving spark along the cable line; key chip zooms.
Step number on a round orange badge at left with the title. Light motion: TV noise flicker, spark travel, slow zoom.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "switch_tv_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)

CREAM = (250, 238, 214); MUST = (232, 178, 46); ORNG = (222, 104, 38); CHOC = (86, 52, 34); TEAL = (40, 140, 140); INK = (50, 32, 24)

SYM = "信号がありません"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="テレビの入力切替を確認", card="テレビの|入力切替", chain=["テレビのリモコン", "入力切替", "ドックをつないだHDMI"], key=2,
         why="HDMIの番号がちがうと、何も映りません",
         say="スイッチがテレビに映らない時は、まずテレビの入力切替。ドックをつないだ、エイチディーエムアイの番号になっているか確認します。"),
    dict(title="正しい順番でつなぎ直す", card="正しい順番で|つなぎ直す", chain=["ACアダプター › ドック", "ACアダプター › コンセント", "HDMI › ドックとテレビ", "本体をドックへ"], key=3,
         why="この順番だと、ドックが正しく映像を出せます",
         say="次は、つなぎ直し。いったん全部抜いて、エーシーアダプターをドックとコンセントへ。それからエイチディーエムアイをつなぎ、最後に本体をドックに置きます。"),
    dict(title="本体を強制終了して再起動", card="強制終了して|再起動", chain=["電源ボタンを12秒以上長押し", "電源が切れたら少し待つ", "電源ボタンを押して起動"], key=0,
         why="フリーズした映像出力を、立ち上げ直せます",
         say="それでも映らなければ、本体の電源ボタンを、十二秒以上長押しして強制終了。もう一度電源を入れて、ドックに置き直します。"),
    dict(title="HDMIケーブルとテレビ側を変える", card="HDMIケーブルと|端子を変える", chain=["付属のHDMIケーブルを使う", "テレビの別のHDMI端子にさす", "別のテレビでも試す"], key=0,
         why="ケーブルや端子の相性で映らないことがあります",
         say="最後に、ケーブルを疑います。付属のエイチディーエムアイケーブルを使い、テレビの別の端子や、別のテレビでも試してみてください。"),
]
OUTRO = dict(tip="携帯モードで映るなら、本体は正常です。ドックまわりを確認しましょう",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def room(W, H, frac=0.535):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    y = int(H * frac)
    for k, c in enumerate((MUST, ORNG, CHOC)):
        d.rectangle((0, y + k * 26, W, y + k * 26 + 22), fill=c)
    d.rectangle((0, y + 3 * 26, W, H), fill=(236, 220, 190))
    rng = np.random.default_rng(1)
    for k in range(40):
        x = rng.uniform(0, W); yy = rng.uniform(0, y - 20); r = rng.uniform(10, 26)
        d.ellipse((x - r, yy - r, x + r, yy + r), outline=(236, 216, 180), width=4)
    return im
BG = room(int(W * 1.05), int(H * 1.05))

NOISE = [Image.fromarray((np.random.default_rng(k).random((90, 160)) * 255).astype(np.uint8)).resize((640, 360), Image.NEAREST) for k in range(6)]

def tv(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 590, 40, 1330, 500
    d.rounded_rectangle((x0, y0, x1, y1), 60, fill=CHOC)
    d.line([(x0 + 200, y1), (x0 + 150, y1 + 60)], fill=CHOC, width=14); d.line([(x1 - 200, y1), (x1 - 150, y1 + 60)], fill=CHOC, width=14)
    sx0, sy0, sx1, sy1 = x0 + 50, y0 + 45, x1 - 50, y1 - 45
    sw, sh = int(sx1 - sx0), int(sy1 - sy0)
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), 46, fill=255)
    if ok:
        scr = Image.new("RGB", (sw, sh)); sd = ImageDraw.Draw(scr)
        bars = [(240, 240, 240), (240, 220, 40), (40, 210, 220), (40, 200, 60), (220, 40, 200), (220, 40, 40), (40, 40, 220)]
        bw = sw / 7
        for k, c in enumerate(bars): sd.rectangle((k * bw, 0, (k + 1) * bw, sh), fill=c)
        sd.rounded_rectangle((sw / 2 - 180, sh / 2 - 50, sw / 2 + 180, sh / 2 + 50), 20, fill=(30, 30, 30))
        sd.text((sw / 2, sh / 2), "映った！", font=blk(60), fill=(255, 255, 255), anchor="mm")
    else:
        n = NOISE[int(tg * 12) % 6].resize((sw, sh), Image.NEAREST).convert("RGB")
        scr = Image.blend(n, Image.new("RGB", (sw, sh), (20, 20, 30)), 0.65)
        sd = ImageDraw.Draw(scr)
        pr = 0.5 + 0.5 * math.sin(tg * 3)
        sd.rounded_rectangle((sw / 2 - 260, sh / 2 - 60, sw / 2 + 260, sh / 2 + 60), 20, fill=(10, 10, 16), outline=(int(200 + 55 * pr), 120, 60), width=4)
        sd.text((sw / 2, sh / 2), SYM, font=blk(58), fill=(255, 255, 255), anchor="mm")
    im.paste(scr, (int(sx0), int(sy0)), m)
    for k in range(2):
        d.ellipse((x1 - 30, y0 + 70 + k * 50, x1 - 10, y0 + 90 + k * 50), fill=MUST)

def header(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.5)
    r = 80 * min(1.1, p)
    d.ellipse((150 - r, 715 - r, 150 + r, 715 + r), fill=ORNG)
    d.text((150, 715), str(i + 1), font=blk(int(100 * min(1, p))), fill=CREAM, anchor="mm")
    d.text((260, 678), "対処法", font=bld(32), fill=CHOC, anchor="lm")
    d.text((260, 742), s["title"], font=fit(s["title"], blk, 76, 1560), fill=INK, anchor="lm")

def chain(im, s, t, tg, first):
    d = ImageDraw.Draw(im)
    items = s["chain"]; n = len(items)
    f = bld(36 if n >= 4 else 40)
    widths = [tl(x, f) + 70 for x in items]
    gap = 70
    total = sum(widths) + gap * (n - 1)
    sc = min(1, 1800 / total)
    x = (W - total * sc) / 2; y = 880
    t0 = -10 if first else 0.7; per = 0.55
    centers = []
    for k, it in enumerate(items):
        w = widths[k] * sc
        centers.append((x, x + w))
        x += w + gap * sc
    # cable line
    d.line([(centers[0][0], y), (centers[-1][1], y)], fill=(200, 180, 150), width=10)
    lit = min(n, max(0, (t - t0) / per))
    if lit > 0:
        xe = centers[min(n - 1, int(lit))][1] if lit >= n else centers[int(lit)][0] + (centers[int(lit)][1] - centers[int(lit)][0]) * (lit % 1)
        d.line([(centers[0][0], y), (xe, y)], fill=TEAL, width=10)
        sp = 12 + 4 * math.sin(tg * 12)
        d.ellipse((xe - sp, y - sp, xe + sp, y + sp), fill=MUST)
    for k, it in enumerate(items):
        a, b = centers[k]
        on = lit > k
        iskey = k == s["key"]
        kp = ease((t - t0 - n * per) / 0.4) if iskey else 0
        z = 1 + 0.12 * kp
        hh = 46 * z
        col = ORNG if kp > 0.3 else (TEAL if on else CREAM)
        d.rounded_rectangle((a - 6 * kp, y - hh, b + 6 * kp, y + hh), 22, fill=col, outline=CHOC, width=4)
        d.text(((a + b) / 2, y), it, font=bld(int((36 if n >= 4 else 40) * sc * z)), fill=CREAM if (on or kp > 0.3) else INK, anchor="mm")
        if k < n - 1:
            d.text((b + gap * sc / 2, y - 2), "›", font=blk(48), fill=CHOC, anchor="mm")

def why(im, txt, t, start, pre="なぜ効く？ "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, bld, 34, 1500)
    w = tl(s, f) + 70
    x0 = W / 2 - w / 2
    d.rounded_rectangle((x0, 980, x0 + w * p, 1050), 35, fill=CHOC)
    if p > 0.7: d.text((W / 2, 1015), s, font=f, fill=CREAM, anchor="mm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.05)
    first = i == 0
    tv(im, tg)
    header(im, i, s, t, first)
    chain(im, s, t, tg, first)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.6))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.05)
    tv(im, tg, ok=t > 0.6)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        x = 70 + k * 450; y = 620 + int(30 * (1 - p))
        d.rounded_rectangle((x, y, x + 420, y + 300), 30, fill=CREAM, outline=CHOC, width=5)
        d.ellipse((x + 20, y + 20, x + 100, y + 100), fill=ORNG); d.text((x + 60, y + 60), str(k + 1), font=blk(54), fill=CREAM, anchor="mm")
        lines = s["card"].split("|")
        for j, ln in enumerate(lines): d.text((x + 30, y + 160 + j * 56), ln, font=blk(42), fill=INK, anchor="lm")
    why(im, OUTRO["tip"], t, 1.3, pre="ひとこと：")
    return im

def thumb():
    TW, TH = 1280, 720
    im = room(TW, TH, 0.86); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 700, 120, 1230, 460
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=CHOC)
    n = NOISE[2].resize((x1 - x0 - 70, y1 - y0 - 70)).convert("RGB")
    n = Image.blend(n, Image.new("RGB", n.size, (20, 20, 30)), 0.6)
    m = Image.new("L", n.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n.width - 1, n.height - 1), 36, fill=255)
    im.paste(n, (x0 + 35, y0 + 35), m); d = ImageDraw.Draw(im)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), SYM, font=blk(46), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((50, 40, 470, 110), 35, fill=ORNG); d.text((260, 75), "Nintendo Switch", font=blk(38), fill=CREAM, anchor="mm")
    d.text((50, 230), "テレビに", font=blk(120), fill=INK, anchor="lm")
    d.text((50, 380), "映らない", font=blk(140), fill=ORNG, anchor="lm")
    d.rounded_rectangle((50, 490, 640, 580), 45, fill=CHOC); d.text((345, 535), "つなぐ順番が大事", font=blk(52), fill=CREAM, anchor="mm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_marimba, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
