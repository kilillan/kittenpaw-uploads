"""Sunlit dunes and item-box theme (Monster Hunter Wilds on Switch 2: not enough storage, 40GB). Japanese.
Usage: dunes_make.py
Look: bright desert plain: pale turquoise sky fading to sand, three layers of ochre / sienna dunes that drift at different
speeds, thin wind streaks and sand specks blowing left to right. Bone-white 'quest slips' with a teal header band.
Layout: LEFT column is an 'item box' grid of 40 cells (1 cell = 1GB) under the fixed label 必要な空き 40GB以上; cells are
sienna (used) or teal (free) and change per step (scan sweep, cells freeing one by one, a second box for the microSD
Express card rising in, cells hopping across). RIGHT column: slanted step number tab, title, then menu-path slips that
slide in from the right one by one; the key slip gets a pulsing ring. Why-strip along the bottom wipes in.
Motion: dune parallax, wind streaks, cell flips, slip slide-ins, pulsing ring, final 40GB stamp.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "mhwilds_switch2_storage_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def ant(s): return font(GF + "/anton/Anton-Regular.ttf", s)

SKY = (168, 222, 216); SAND = (244, 226, 184); OCH = (222, 170, 88); SIEN = (176, 96, 52); DEEP = (104, 56, 36)
TEAL = (22, 128, 122); BONE = (252, 246, 232); INK = (58, 36, 26); LIME = (140, 196, 80)

NEED = "必要な空き 40GB以上"
VOICE, SPEED = "jf_alpha", 1.12
STEPS = [
    dict(title="空き容量を確認する", card="空き容量を|確認", path=["HOMEメニュー", "設定", "データ管理"], key=2,
         why="製品版のダウンロードには、40GB以上の空きが必要です",
         say="スイッチツーで、モンハンワイルズの容量が足りない時は、まず空きを確認。ホームメニューの設定から、データ管理を開きます。製品版には、よんじゅうギガ以上の空きが必要です。"),
    dict(title="遊んでいないソフトを整理", card="遊ばないソフトを|整理", path=["ソフトを選んで ＋ボタン", "データ管理", "データの整理"], key=2,
         why="セーブデータとアイコンは残るので、あとで入れ直せます",
         say="足りなければ、遊んでいないソフトを整理します。ホームでソフトを選んでプラスボタン、データ管理から、データの整理。セーブデータは残るので安心です。ワイルズの体験版も、ここで整理できます。"),
    dict(title="microSD Expressカードを足す", card="microSD Express|カードを足す", path=["使えるのは microSD Express だけ", "最大 2TB まで", "従来の microSD は不可"], key=0,
         why="カードを入れると、ダウンロードの保存先が自動でカードになります",
         say="それでも足りないなら、マイクロエスディー、エクスプレスカードを足します。スイッチツーでソフトを入れられるのは、エクスプレス対応のカードだけ。今までのマイクロエスディーカードは使えません。"),
    dict(title="本体のソフトをカードへ移す", card="ソフトを|カードへ移す", path=["設定", "データ管理", "本体とカードの間でデータ移動"], key=2,
         why="セーブデータは移動できず、本体保存メモリーに残ります",
         say="カードを入れたら、設定のデータ管理から、本体のソフトをカードへ移動します。本体保存メモリーが空いて、ワイルズをダウンロードできます。"),
]
OUTRO = dict(tip="パッケージ版もキーカードなので、ダウンロードと40GB以上の空きが必要です",
             say="パッケージ版もキーカードなので、ダウンロードは必要です。何番で解決したか、コメントで教えてください。")
# item box: how many of the 40 cells are free at the start / end of each step, and card cells
FREE = [(12, 12), (12, 26), (26, 26), (26, 40)]

W, H = 1920, 1080

def sky(Wd, Hd):
    a = np.linspace(0, 1, Hd)[:, None, None]
    top = np.array(SKY, float); bot = np.array(SAND, float)
    return Image.fromarray(np.broadcast_to(top * (1 - a) + bot * a, (Hd, Wd, 3)).astype(np.uint8))
SKYIM = sky(W, H)

def dune(d, tg, base, amp, wl, speed, col, Wd=W, Hd=H):
    pts = [(0, Hd)]
    for x in range(0, Wd + 40, 40):
        y = base + amp * math.sin((x + tg * speed) / wl) + amp * 0.4 * math.sin((x + tg * speed * 1.7) / (wl * 0.37) + 1.3)
        pts.append((x, y))
    pts.append((Wd, Hd)); d.polygon(pts, fill=col)

RNG = np.random.default_rng(7)
SPECK = RNG.random((70, 4))
def scene(tg):
    im = SKYIM.copy(); d = ImageDraw.Draw(im)
    # pale sun disc, top right
    d.ellipse((1660, 330, 1840, 510), fill=(255, 246, 222))
    dune(d, tg, 640, 46, 330, 14, (236, 200, 132))
    dune(d, tg, 760, 60, 420, 26, OCH)
    dune(d, tg, 930, 50, 300, 44, (200, 134, 70))
    for k, (a, b, c, e) in enumerate(SPECK):
        x = (a * W + tg * (120 + 220 * c)) % (W + 200) - 100; y = 80 + b * 960 + 14 * math.sin(tg * 1.3 + k)
        ln = 30 + 90 * e
        d.line([(x, y), (x + ln, y - 3)], fill=(255, 250, 236) if k % 3 else (214, 170, 110), width=2 if k % 4 else 3)
    return im

def cellbox(d, x0, y0, cols, rows, cs, gap, free, tg, label, scan=None, hop=None):
    w = cols * cs + (cols - 1) * gap + 40; h = rows * cs + (rows - 1) * gap + 40
    d.rounded_rectangle((x0 - 8, y0 - 62, x0 + w + 8, y0 + h + 8), 22, fill=DEEP)
    d.text((x0 + 14, y0 - 32), label, font=bld(30), fill=BONE, anchor="lm")
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 16, fill=(236, 214, 170))
    n = cols * rows
    for k in range(n):
        cx = x0 + 20 + (k % cols) * (cs + gap); cy = y0 + 20 + (k // cols) * (cs + gap)
        fl = free - (n - k) + 1  # >=1 free, 0..1 flipping, <=0 used
        col = TEAL if fl >= 1 else SIEN
        if 0 < fl < 1:
            s = abs(math.cos(fl * math.pi)); col = LIME if fl > 0.5 else SIEN
            d.rounded_rectangle((cx + cs * (1 - s) / 2, cy, cx + cs - cs * (1 - s) / 2, cy + cs), 8, fill=col); continue
        d.rounded_rectangle((cx, cy, cx + cs, cy + cs), 8, fill=col)
        if scan is not None and abs((k % cols) - scan) < 0.8:
            d.rounded_rectangle((cx - 3, cy - 3, cx + cs + 3, cy + cs + 3), 10, outline=BONE, width=4)
    return w, h

def left(im, i, t, D, tg, first):
    d = ImageDraw.Draw(im)
    x0, y0 = 90, 250
    d.rounded_rectangle((70, 70, 700, 160), 18, fill=TEAL)
    d.text((385, 115), NEED, font=fit(NEED, blk, 52, 590), fill=BONE, anchor="mm")
    f0, f1 = FREE[i]
    p = ease((t - (0.2 if first else 1.2)) / max(1.5, D * 0.45))
    free = f0 + (f1 - f0) * p
    if abs(free - round(free)) < 0.02: free = round(free)
    scan = (tg * 5) % 10 if i == 0 else None
    w, h = cellbox(d, x0, y0, 8, 5, 58, 10, free, tg, "本体保存メモリー（1マス＝1GB）", scan=scan)
    nfree = int(free + 0.001)
    ok = nfree >= 40
    d.text((x0, y0 + h + 62), f"空き {nfree}GB", font=blk(64), fill=TEAL if ok else DEEP, anchor="lm")
    if ok:
        sp = back((t - D * 0.55) / 0.5)
        if sp > 0:
            r = int(74 * sp)
            d.ellipse((560 - r, y0 + h + 62 - r, 560 + r, y0 + h + 62 + r), outline=(204, 52, 40), width=9)
            d.text((560, y0 + h + 62), "OK", font=ant(int(70 * min(1, sp))), fill=(204, 52, 40), anchor="mm")
    else:
        d.text((x0 + 330, y0 + h + 66), f"あと {40 - nfree}GB", font=bld(38), fill=SIEN, anchor="lm")
    if i >= 2:
        # microSD Express card rises in under the box
        rp = ease((t - 0.6) / 0.7) if i == 2 else 1
        cy = 790 + int(260 * (1 - rp))
        d.rounded_rectangle((x0, cy, x0 + 596, cy + 200), 20, fill=(40, 44, 52))
        d.polygon([(x0 + 596, cy + 40), (x0 + 556, cy), (x0 + 596, cy)], fill=OCH)
        d.text((x0 + 30, cy + 54), "microSD Express", font=ant(58), fill=BONE, anchor="lm")
        moved = max(0, nfree - 26) if i == 3 else 0
        for k in range(14):
            cx = x0 + 30 + k * 39; on = k < moved
            hopy = 0
            if i == 3 and k == moved and free % 1 > 0: hopy = -int(26 * math.sin((free % 1) * math.pi))
            d.rounded_rectangle((cx, cy + 110 + hopy, cx + 30, cy + 160 + hopy), 6, fill=LIME if on else (86, 92, 104))

def right(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im)
    X = 800
    p = 1 if first else back(t / 0.5)
    # slanted number tab
    sz = int(150 * min(1.08, p))
    d.polygon([(X, 70), (X + sz + 30, 70), (X + sz, 70 + sz), (X - 30, 70 + sz)], fill=SIEN)
    d.text((X + sz / 2, 70 + sz / 2 - 4), str(i + 1), font=ant(int(sz * 0.8)), fill=BONE, anchor="mm")
    d.text((X + 200, 96), "モンハンワイルズ（Switch 2）対処法", font=bld(34), fill=DEEP, anchor="lm")
    d.text((X + 200, 170), s["title"], font=fit(s["title"], blk, 74, 880), fill=INK, anchor="lm")
    t0 = -10 if first else 0.6
    for k, it in enumerate(s["path"]):
        q = ease((t - t0 - k * 0.55) / 0.45)
        if q <= 0: continue
        y = 300 + k * 170; x = X + int(500 * (1 - q))
        d.rounded_rectangle((x + 8, y + 8, x + 1048, y + 138), 20, fill=(150, 96, 52))
        d.rounded_rectangle((x, y, x + 1040, y + 130), 20, fill=BONE)
        d.rounded_rectangle((x, y, x + 96, y + 130), 20, fill=TEAL); d.rectangle((x + 60, y, x + 96, y + 130), fill=TEAL)
        d.text((x + 48, y + 65), "›" if k else "●", font=blk(54 if k else 30), fill=BONE, anchor="mm")
        d.text((x + 126, y + 65), it, font=fit(it, blk, 58, 880), fill=INK, anchor="lm")
        if k == s["key"]:
            kp = ease((t - t0 - len(s["path"]) * 0.55) / 0.4)
            if kp > 0:
                pr = 6 + 5 * math.sin(tg * 6)
                d.rounded_rectangle((x - pr, y - pr, x + 1040 + pr, y + 130 + pr), 24, outline=(204, 52, 40), width=7)

def why(im, txt, t, start, pre="なぜ？ "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im); s = pre + txt; f = fit(s, bld, 38, 985)
    d.rectangle((800, 880, 800 + int(1050 * p), 960), fill=DEEP)
    d.rectangle((800, 880, 812, 960), fill=LIME)
    if p > 0.75: d.text((836, 920), s, font=f, fill=BONE, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = scene(tg); first = i == 0
    left(im, i, t, D, tg, first); right(im, i, s, t, D, tg, first)
    why(im, s["why"], t, max(0.5 if first else 2.2, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = scene(tg); d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 70, 700, 160), 18, fill=TEAL)
    d.text((385, 115), NEED, font=fit(NEED, blk, 52, 590), fill=BONE, anchor="mm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.15 - k * 0.28) / 0.4)
        if p <= 0: continue
        x = 90 + (k % 2) * 890; y = 230 + (k // 2) * 300 - int(40 * (1 - p))
        d.rounded_rectangle((x + 8, y + 8, x + 858, y + 258), 22, fill=(150, 96, 52))
        d.rounded_rectangle((x, y, x + 850, y + 250), 22, fill=BONE)
        d.polygon([(x, y), (x + 150, y), (x + 120, y + 250), (x, y + 250)], fill=SIEN)
        d.text((x + 62, y + 122), str(k + 1), font=ant(120), fill=BONE, anchor="mm")
        for j, ln in enumerate(s["card"].split("|")):
            d.text((x + 180, y + 86 + j * 80), ln, font=fit(ln, blk, 62, 640), fill=INK, anchor="lm")
        check(d, x + 780, y + 60, 50, ease((t - 0.6 - k * 0.28) / 0.4), TEAL, 9)
    p = ease((t - 1.5) / 0.5)
    if p > 0:
        s = "ひとこと： " + OUTRO["tip"]; f = fit(s, bld, 40, 1660)
        d.rectangle((90, 860, 90 + int(1740 * p), 950), fill=DEEP)
        if p > 0.75: d.text((130, 905), s, font=f, fill=BONE, anchor="lm")
    return im

def thumb():
    """PIL fallback thumbnail (the Canva one is used when available)."""
    TW, TH = 1280, 720
    im = sky(TW, TH); d = ImageDraw.Draw(im)
    dune(d, 3, 470, 34, 240, 14, (236, 200, 132), TW, TH); dune(d, 3, 560, 40, 300, 26, OCH, TW, TH); dune(d, 3, 650, 30, 210, 44, (200, 134, 70), TW, TH)
    d.rounded_rectangle((50, 40, 520, 112), 16, fill=TEAL); d.text((285, 76), "モンハンワイルズ Switch 2", font=blk(34), fill=BONE, anchor="mm")
    d.text((50, 240), "容量が", font=blk(130), fill=INK, anchor="lm")
    d.text((50, 400), "足りない", font=blk(150), fill=(204, 52, 40), anchor="lm")
    d.rounded_rectangle((50, 520, 600, 620), 20, fill=DEEP); d.text((325, 570), "40GB以上が必要", font=blk(56), fill=BONE, anchor="mm")
    for k in range(20):
        cx = 800 + (k % 5) * 84; cy = 200 + (k // 5) * 84
        d.rounded_rectangle((cx, cy, cx + 70, cy + 70), 10, fill=TEAL if k >= 14 else SIEN)
    im.save(f"{O}/{NAME}_pil_thumb.jpg", quality=92)

def bed_plains(tt):
    # frame-drum heartbeat with a slow pentatonic reed line (open plains, expedition mood)
    beat = 0.75; ph = tt % beat; bar = (tt // beat).astype(int) % 4
    drum = np.sin(2 * np.pi * (62 + 50 * np.exp(-ph * 26)) * ph) * np.exp(-ph * 7) * np.where(bar == 2, 0.55, 1.0)
    tap = np.sin(2 * np.pi * 310 * tt) * np.exp(-((tt + beat / 2) % beat) * 40) * 0.25
    notes = np.array((293.66, 349.23, 392.0, 440.0, 523.25, 440.0, 392.0, 349.23))
    st = 1.5; f = notes[(tt // st).astype(int) % 8]; on = tt % st
    reed = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * tt) + 0.12 * np.sin(2 * np.pi * f * 3 * tt)) * np.minimum(1, on / 0.15) * np.exp(-on * 1.1)
    drone = np.sin(2 * np.pi * 73.42 * tt) * 0.3
    return drum * 0.7 + tap + reed * 0.4 + drone

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_plains, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
