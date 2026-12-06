"""Washi paper and hanko theme (iPhone storage full). Japanese.
Usage: washi_make.py
Look: warm washi paper with fibres, indigo (藍) ink, vermilion hanko stamps, Noto Serif CJK Black titles + Noto Sans body.
Layout: hanko-style vermilion number stamp TOP-LEFT that thumps in (scale + rotation), title in serif beside it; the menu path
is written as a vertical list of indigo brush-stroke underlined lines (fade + slide up). RIGHT: a 'shelf' of coloured blocks
(写真・App・メッセージ・その他) that slide off as each fix frees space, with the free-space number counting up.
Symptom seal TOP-RIGHT ('ストレージがいっぱい'). Light motion: paper drift, blocks wobble, stamp thump.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_storage_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ser(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)

WASHI = (244, 236, 220); AI = (30, 50, 96); VERM = (214, 66, 44); GOLD = (200, 160, 70); INK = (40, 36, 34)
BLK = [(214, 120, 120), (110, 150, 214), (120, 190, 140), (200, 170, 110)]
LBL = ["写真", "App", "メッセージ", "その他"]

SYM = "ストレージがいっぱい"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="何が容量を使っているか確認", rows=["設定 › 一般 › iPhoneストレージ", "上のグラフと、大きい順のApp一覧を見る"], free=1.0, take=None,
         why="消すものを決める前に、原因をつかむのが近道です",
         say="アイフォンのストレージがいっぱいの時は、まず、設定、一般、アイフォンストレージで、何が容量を使っているか確認します。"),
    dict(title="使っていないAppを取り除く", rows=["iPhoneストレージ › Appを選ぶ", "「Appを取り除く」", "書類とデータは残ります"], free=6.5, take=1,
         why="App本体だけ消して、データは残せる機能です",
         say="次に、使っていないアプリを、取り除きます。アプリを選んで、アプリを取り除くを押すと、データを残したまま、本体だけ消せます。"),
    dict(title="写真はiCloudで最適化", rows=["設定 › 写真", "iCloud写真をオン", "「iPhoneのストレージを最適化」"], free=18.0, take=0,
         why="元の写真はiCloudに置き、本体には軽い版だけ残します",
         say="写真が多い人は、設定、写真で、アイクラウド写真をオンにして、ストレージを最適化を選びます。"),
    dict(title="古いメッセージと削除済みを整理", rows=["設定 › メッセージ › メッセージを残す期間 › 1年", "写真 › 最近削除した項目 › 削除"], free=24.5, take=2,
         why="削除した写真は、30日間は容量を使い続けます",
         say="最後に、メッセージを残す期間を一年にして、写真アプリの、最近削除した項目も空にしましょう。消した写真は、三十日間、容量を使い続けます。"),
]
OUTRO = dict(tip="空きは容量の1割くらいを目安に残しておくと動作も安定します",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def washi(W, H, seed=4):
    rng = np.random.default_rng(seed)
    arr = np.ones((H, W, 3), np.float32) * np.array(WASHI, np.float32)
    arr += rng.normal(0, 3, (H, W))[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for k in range(400):
        x, y = rng.uniform(0, W), rng.uniform(0, H); a = rng.uniform(0, math.pi); L = rng.uniform(20, 90)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(200, 184, 150, 70), width=1)
    return im
BG = washi(int(W * 1.05), int(H * 1.05))

def hanko(im, n, p, x=170, y=200, size=230, txt=None):
    s = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((20, 20, size + 20, size + 20), 30, outline=VERM, width=12)
    d.text((size / 2 + 20, size / 2 + 20), txt or str(n), font=ser(int(size * (0.62 if not txt else 0.3))), fill=VERM, anchor="mm")
    rng = np.random.default_rng(n)
    for k in range(60):
        xx, yy = rng.uniform(20, size + 20, 2); r = rng.uniform(1, 4)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(0, 0, 0, 0))
    sc = 1.4 - 0.4 * ease(p) if p < 1 else 1.0
    rot = -8 + 4 * (1 - min(1, p))
    s = s.rotate(rot, expand=True, resample=Image.BICUBIC)
    s = s.resize((int(s.width * sc), int(s.height * sc)), Image.BICUBIC)
    a = s.split()[3].point(lambda v: int(v * min(1, p * 1.5)))
    s.putalpha(a)
    im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)

def seal(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 1300, 40, 1880, 150
    col = AI if ok else VERM
    d.rectangle((x0, y0, x1, y1), outline=col, width=6)
    d.rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), outline=col, width=2)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), "空きができた" if ok else SYM, font=ser(50), fill=col, anchor="mm")

def left(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    hanko(im, i + 1, 1 if first else t / 0.45)
    p = 1 if first else ease((t - 0.2) / 0.5)
    c = tuple(int(INK[j] * p + WASHI[j] * (1 - p)) for j in range(3))
    d.text((330, 160), "対処法", font=bld(34), fill=VERM, anchor="lm")
    f = fit(s["title"], ser, 72, 900)
    d.text((330, 235), s["title"], font=f, fill=c, anchor="lm")
    t0 = -10 if first else 0.8
    for k, r in enumerate(s["rows"]):
        q = ease((t - t0 - k * 0.6) / 0.4)
        if q <= 0: continue
        y = 420 + k * 130 + int(30 * (1 - q))
        ff = fit(r, bld, 48, 1080)
        cc = tuple(int(AI[j] * q + WASHI[j] * (1 - q)) for j in range(3))
        d.text((110, y), r, font=ff, fill=cc, anchor="lm")
        w = tl(r, ff) * q
        pts = [(110 + w * u, y + 38 + 5 * math.sin(u * 9)) for u in np.linspace(0, 1, 30)]
        d.line(pts, fill=AI, width=6)

def shelf(im, i, t, D, tg, final=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 1300, 230, 1860, 860
    d.rectangle((x0, y0, x1, y1), outline=GOLD, width=6)
    sizes = [7.0, 6.0, 5.0, 4.0]
    gone = set()
    for k in range(i):
        tk = STEPS[k]["take"]
        if tk is not None: gone.add(tk)
    leaving = STEPS[i]["take"] if not final and i < 4 else None
    lp = ease((t - 2.0) / 1.0) if leaving is not None else 0
    y = y1 - 10
    for k in range(4):
        h = sizes[k] * 24
        if k in gone and not final:
            continue
        if final: continue
        off = 0
        if k == leaving: off = int(700 * lp)
        wob = 3 * math.sin(tg * 2 + k)
        d.rounded_rectangle((x0 + 20 + off, y - h + wob, x1 - 20 + off, y + wob), 14, fill=BLK[k], outline=INK, width=3)
        if off < 300: d.text(((x0 + x1) / 2 + off, y - h / 2 + wob), LBL[k], font=blk(40), fill=(255, 255, 255), anchor="mm")
        y -= h + 10
    prev = STEPS[i - 1]["free"] if i > 0 else 0.4
    cur = STEPS[i]["free"] if i < 4 else STEPS[-1]["free"]
    val = prev + (cur - prev) * ease((t - 2.0) / 1.2) if not final else cur
    d.text((x0, y1 + 60), "空き", font=ser(48), fill=AI, anchor="lm")
    d.rectangle((x0 + 120, y1 + 40, x1, y1 + 80), outline=AI, width=4)
    d.rectangle((x0 + 124, y1 + 44, x0 + 124 + (x1 - x0 - 128) * min(1, val / 25), y1 + 76), fill=AI)

def why(im, txt, t, start, pre="なぜ効く？ "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, bld, 36, 1080)
    d.rectangle((100, 930, 100 + (tl(s, f) + 60) * p, 1010), fill=AI)
    if p > 0.7: d.text((130, 970), s, font=f, fill=WASHI, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.03, dx=0.1, dy=0.05)
    first = i == 0
    seal(im, tg)
    left(im, i, s, t, first)
    shelf(im, i, t, D, tg)
    why(im, s["why"], t, max(0.6 if first else 1.5, D * 0.6))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.03, dx=0.1, dy=0.05)
    seal(im, tg, ok=t > 0.8)
    d = ImageDraw.Draw(im)
    d.text((110, 200), "この順番で空きを作る", font=ser(72), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 360 + k * 130
        hanko(im, k + 1, p, x=170, y=y, size=100)
        d = ImageDraw.Draw(im)
        d.text((260, y), s["title"], font=fit(s["title"], ser, 50, 900), fill=INK, anchor="lm")
    shelf(im, 4, t, D, tg, final=True)
    why(im, OUTRO["tip"], t, 1.4, pre="ひとこと：")
    return im

def thumb():
    TW, TH = 1280, 720
    im = washi(TW, TH, seed=9); d = ImageDraw.Draw(im)
    d.rectangle((50, 40, 330, 110), fill=AI); d.text((190, 75), "iPhone", font=blk(48), fill=WASHI, anchor="mm")
    d.text((50, 240), "ストレージが", font=ser(110), fill=INK, anchor="lm")
    d.text((50, 400), "いっぱい", font=ser(150), fill=VERM, anchor="lm")
    d.rectangle((50, 510, 620, 600), fill=AI); d.text((335, 555), "空きを作る4つの方法", font=blk(50), fill=WASHI, anchor="mm")
    x0, y1 = 870, 640
    y = y1
    for k, h in enumerate((150, 120, 100, 80)):
        d.rounded_rectangle((x0, y - h, x0 + 340, y), 14, fill=BLK[k], outline=INK, width=4)
        d.text((x0 + 170, y - h / 2), LBL[k], font=blk(40), fill=(255, 255, 255), anchor="mm"); y -= h + 8
    hanko(im, 0, 1, x=720, y=120, size=150, txt="満杯")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_koto(tt):
    notes = (293.66, 329.63, 349.23, 440.0, 466.16, 440.0, 349.23, 329.63)
    st = 0.55; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    pl = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2 * tt) + 0.2 * np.sin(2 * np.pi * f * 3 * tt)) * np.exp(-on * 5) * 0.3
    drone = np.sin(2 * np.pi * 73.42 * tt) * 0.25
    return pl + drone

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_koto, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
