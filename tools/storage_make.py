"""Paper-and-gauge theme (PS5 storage full errors, e.g. CE-100028-1). Japanese.
Usage: storage_make.py
Look: warm cream graph paper, deep navy ink, tomato red and leaf green accents, Noto Sans CJK Black/Bold.
Layout: storage gauge across the top that animates as each fix frees space (red when full, green when there is room);
left column = checklist of the 4 fixes that ticks off; right = card with a vertical menu breadcrumb (items rise in one
by one, key item zooms with a tomato highlight); error code on a navy 'tag' bottom-right with a pulsing outline.
Light motion: slow zoom on the paper, gauge stripes scrolling while it changes.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

O = f"{B}/ps5_ce100028_JA"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

PAPER = (250, 244, 230); GRID = (232, 222, 200); NAVY = (28, 38, 74); TOMATO = (232, 76, 52); LEAF = (52, 158, 92)
MUTE = (140, 132, 116); CARD = (255, 252, 244); GOLD = (246, 190, 60)

CODE = "CE-100028-1"; MSG = "SSDの空き容量が足りません"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="空き容量を確認する", short="確認", rows=["設定", "ストレージ", "本体ストレージ"], key=2, use=(0.98, 0.98),
         why="足りない量がわかれば、消す量も決まります",
         say="設定、ストレージ、本体ストレージで、空きを確認します。ジーティーエーシックスには、にひゃくじゅうにギガバイト以上が必要です。"),
    dict(title="遊ばないゲームを削除", short="削除", rows=["ホーム画面", "ゲームを選ぶ", "オプションボタン", "削除"], key=3, use=(0.98, 0.78),
         why="セーブデータは別に保存されるので、進行は残ります",
         say="次に、遊ばないゲームを削除。ホーム画面でゲームを選び、オプションボタンから削除です。セーブデータは残ります。"),
    dict(title="USB拡張ストレージへ移動", short="移動", rows=["設定", "ストレージ", "本体ストレージ", "ゲームとアプリ", "アイテムを移動"], key=4, use=(0.78, 0.6),
         why="再ダウンロードせずに、本体の空きだけ増やせます",
         say="消したくないゲームは、ユーエスビーの拡張ストレージへ。本体ストレージ、ゲームとアプリから、アイテムを移動を選びます。遊ぶときは、本体に戻しましょう。"),
    dict(title="M.2 SSDを増設する", short="増設", rows=["電源を切る", "M.2 SSDを取り付け", "起動して案内どおりフォーマット"], key=1, use=(0.6, 0.35),
         why="M.2 SSDなら、増えた容量でそのまま遊べます",
         say="根本的に解決するなら、エムドットツーのエスエスディーを増設。ここに入れたゲームは、そのまま遊べます。"),
]
HOOK = "シーイー、イチゼロゼロゼロニーハチ、イチは、容量不足のエラーです。ひとつめ。"
OUTRO = dict(title="確認 › 削除 › 移動 › 増設", tip="ダウンロードは、空きを作ってからやり直しましょう",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def paper(W, H, seed=4):
    rng = np.random.default_rng(seed)
    arr = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
    arr += rng.normal(0, 2.2, (H, W))[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .5) / H) ** 2)
    arr -= (r ** 2 * 40)[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=GRID if x % 200 else (220, 206, 178), width=1)
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=GRID if y % 200 else (220, 206, 178), width=1)
    return im
BG = paper(int(W * 1.08), int(H * 1.08))

def gauge(im, used, tg, moving):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 90, 60, 1830, 150
    d.text((x0, y0 - 6), "本体ストレージ", font=bld(34), fill=NAVY, anchor="lb")
    pct = int(round(used * 100))
    col = TOMATO if used > 0.9 else (GOLD if used > 0.7 else LEAF)
    d.text((x1, y0 - 6), f"使用中 {pct}%", font=blk(36), fill=col, anchor="rb")
    d.rounded_rectangle((x0, y0 + 10, x1, y1), 22, fill=(236, 228, 210), outline=NAVY, width=4)
    w = (x1 - x0 - 12) * used
    bar = Image.new("RGB", (max(2, int(w)), y1 - y0 - 22), col); bd = ImageDraw.Draw(bar)
    off = int(tg * 60) % 40 if moving else 0
    for k in range(-40, int(w) + 40, 40):
        bd.polygon([(k + off, bar.height), (k + 16 + off, bar.height), (k + 16 + off + bar.height, 0), (k + off + bar.height, 0)], fill=tuple(min(255, c + 22) for c in col))
    m = Image.new("L", bar.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bar.width - 1, bar.height - 1), 16, fill=255)
    im.paste(bar, (x0 + 6, y0 + 16), m)

def checklist(im, cur, t, done_extra=False):
    d = ImageDraw.Draw(im)
    x0, y0 = 90, 250
    d.text((x0, y0), "対処法チェックリスト", font=bld(32), fill=MUTE, anchor="lm")
    for k, s in enumerate(STEPS):
        y = y0 + 70 + k * 130
        active = k == cur
        if active:
            d.rounded_rectangle((x0 - 20, y - 10, x0 + 560, y + 100), 24, fill=NAVY)
        d.rounded_rectangle((x0, y + 15, x0 + 60, y + 75), 14, fill=CARD if not active else (60, 74, 120), outline=NAVY if not active else CARD, width=4)
        if k < cur or done_extra:
            d.rounded_rectangle((x0, y + 15, x0 + 60, y + 75), 14, fill=LEAF)
            check(d, x0 + 30, y + 45, 34, 1.0 if k < cur - 0 and not (done_extra and k == cur) else ease(t / 0.5), CARD, 7)
        else:
            d.text((x0 + 30, y + 45), str(k + 1), font=blk(36), fill=NAVY if not active else CARD, anchor="mm")
        d.text((x0 + 90, y + 45), s["title"], font=fit(s["title"], blk if active else bld, 40, 450), fill=CARD if active else (NAVY if k > cur else MUTE), anchor="lm")

def crumbs(im, s, t, t0, first):
    x0, y0, x1, y1 = 720, 240, 1830, 800
    p = 1 if first else ease(t / 0.45)
    oy = int(60 * (1 - p))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0 + 8, y0 + 14 + oy, x1 + 8, y1 + 14 + oy), 30, fill=(90, 70, 30, 50)); sh = sh.filter(ImageFilter.GaussianBlur(12))
    im.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0 + oy, x1, y1 + oy), 30, fill=CARD, outline=NAVY, width=4)
    d.rounded_rectangle((x0, y0 + oy, x1, y0 + 100 + oy), 30, fill=NAVY); d.rectangle((x0, y0 + 60 + oy, x1, y0 + 100 + oy), fill=NAVY)
    d.text((x0 + 40, y0 + 52 + oy), s["title"], font=fit(s["title"], blk, 52, x1 - x0 - 80), fill=CARD, anchor="lm")
    rows = s["rows"]; n = len(rows)
    avail = y1 - y0 - 150; step_h = min(110, avail / n)
    fz = int(min(46, step_h * 0.48))
    yy = y0 + 130 + oy + (avail - step_h * n) / 2
    t_done = t0 + n * 0.4
    for k, r in enumerate(rows):
        q = ease((t - t0 - k * 0.4) / 0.35)
        if q <= 0: continue
        cy = yy + k * step_h + step_h / 2 + 20 * (1 - q)
        iskey = k == s["key"]; kp = ease((t - t_done) / 0.45) if iskey else 0
        z = 1 + 0.12 * kp + 0.02 * math.sin(t * 6) * kp
        f = blk(int(fz * z)) if iskey else bld(fz)
        w = tl(r, f)
        cx = x0 + 120
        if kp > 0:
            d.rounded_rectangle((cx - 24, cy - fz * 0.8 * z, cx + w + 24, cy + fz * 0.8 * z), 18, fill=TOMATO)
        d.ellipse((x0 + 50, cy - 14, x0 + 78, cy + 14), fill=TOMATO if iskey else NAVY)
        if k < n - 1 and q >= 1:
            d.line([(x0 + 64, cy + 18), (x0 + 64, cy + step_h - 18)], fill=MUTE, width=4)
        c = tuple(int(v * q + CARD[j] * (1 - q)) for j, v in enumerate(NAVY))
        d.text((cx, cy), r, font=f, fill=CARD if kp > 0.3 else c, anchor="lm")
        if iskey:
            tq = ease((t - t_done - 0.3) / 0.4)
            if tq > 0:
                bx = cx + w * z + 80
                d.ellipse((bx - 30, cy - 30, bx + 30, cy + 30), fill=LEAF); check(d, bx, cy, 30, tq, CARD, 7)
    return t_done

def tag(im, tg):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 1250, 850, 1830, 1030
    pr = 4 + 3 * (0.5 + 0.5 * math.sin(tg * 4))
    d.rounded_rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), 30, outline=TOMATO, width=4)
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=NAVY)
    d.text((x0 + 40, y0 + 40), "エラーコード", font=bld(28), fill=GOLD, anchor="lm")
    d.text((x0 + 40, y0 + 100), CODE, font=fit(CODE, blk, 70, x1 - x0 - 80), fill=CARD, anchor="lm")
    d.text((x0 + 40, y0 + 152), MSG, font=med(24), fill=(200, 206, 230), anchor="lm")

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    x = 90 + int(-40 * (1 - p))
    d.rounded_rectangle((x, 870, x + 1110, 1010), 26, fill=tuple(int(c * p + PAPER[j] * (1 - p)) for j, c in enumerate((255, 236, 200))), outline=GOLD, width=3)
    d.text((x + 36, 912), "なぜ効く？", font=bld(28), fill=TOMATO, anchor="lm")
    d.text((x + 36, 962), txt, font=fit(txt, bld, 40, 1040), fill=NAVY, anchor="lm")

def used_at(i, t, D, td):
    a, b = STEPS[i]["use"]; q = ease((t - td) / 0.8)
    return a + (b - a) * q, 0 < q < 1

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=0.1)
    first = i == 0
    t0 = -2.5 if first else 0.6
    checklist(im, i, t)
    td = crumbs(im, s, t, t0, first)
    u, mv = used_at(i, t, D, td + 0.4)
    gauge(im, u, tg, mv)
    tag(im, tg)
    why(im, s["why"], t, max(0.3 if first else 1.0, min(D * 0.5, td + 0.3)))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=0.2, dy=0.1)
    checklist(im, 4, t)
    gauge(im, 0.35, tg, False)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 720, 240, 1830, 800
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=CARD, outline=NAVY, width=4)
    d.text(((x0 + x1) / 2, y0 + 110), "この順番で試そう", font=blk(56), fill=NAVY, anchor="mm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        cx = x0 + 150 + k * 270; cy = 520
        r = 100 * (0.7 + 0.3 * p)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=LEAF if k < 3 else TOMATO)
        d.text((cx, cy - 18), f"{k + 1}", font=blk(56), fill=CARD, anchor="mm")
        d.text((cx, cy + 40), s["short"], font=blk(40), fill=CARD, anchor="mm")
        if k < 3 and p >= 1: d.text((cx + 135, cy), "›", font=blk(70), fill=MUTE, anchor="mm")
    d.text(((x0 + x1) / 2, 710), "何番で直ったか、コメントで教えてください", font=fit("何番で直ったか、コメントで教えてください", bld, 40, 1000), fill=NAVY, anchor="mm")
    tag(im, tg)
    why(im, OUTRO["tip"], t, 1.0)
    return im

def thumb():
    TW, TH = 1280, 720
    im = paper(TW, TH, seed=8); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 470, 110), 35, fill=NAVY)
    d.text((260, 75), "GTA6・PS5", font=blk(44), fill=CARD, anchor="mm")
    f = fit(CODE, blk, 160, 1180)
    d.text((56, 236), CODE, font=f, fill=NAVY, anchor="lm"); d.text((50, 230), CODE, font=f, fill=TOMATO, anchor="lm")
    d.text((50, 390), "容量不足で入らない", font=fit("容量不足で入らない", blk, 110, 900), fill=NAVY, anchor="lm")
    # gauge
    d.rounded_rectangle((50, 500, 860, 590), 26, fill=(236, 228, 210), outline=NAVY, width=6)
    d.rounded_rectangle((62, 512, 62 + 786 * 0.98, 578), 20, fill=TOMATO)
    d.text((455, 545), "98% 使用中", font=blk(48), fill=CARD, anchor="mm")
    d.text((50, 650), "空きを作る4つの方法", font=bld(54), fill=NAVY, anchor="lm")
    st = Image.new("RGBA", (360, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 356, 196), 40, fill=LEAF, outline=CARD, width=8)
    sd.text((180, 100), "解決", font=blk(110), fill=CARD, anchor="mm")
    st = st.rotate(-8, expand=True, resample=Image.BICUBIC); im.paste(st, (900, 430), st)
    im.save(f"{O}/ps5_ce100028_JA_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 0.9)); drawers.append(outro_draw)
    out, tot, marks = render(O, "ps5_ce100028_JA", W, H, parts, drawers, bed_marimba, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
