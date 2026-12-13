"""Newsprint 'gogai' (号外, newspaper extra) theme (GTA6 update 1.003.001, 8 Dec 2026 change summary). Japanese.
Usage: gogai_make.py
Look: cream newsprint with grain and faint column rules, black ink, one vermilion spot colour; Noto Serif CJK Black
headlines like a tabloid front page, Noto Sans for body. A halftone dot block drifts slowly in the corner.
Layout: masthead across the TOP (号外 block left, paper title centre, the version box 'PS5版 1.003.001' TOP-RIGHT, always
on screen). LEFT: big black number disc + serif headline revealed by an ink-roller wipe from the left. RIGHT: an article
column where each fixed item rises in and gets a red pen tick. BOTTOM: black ticker strip whose text scrolls (how to
install the update). Light motion: slow paper pan, drifting halftone, wipe, pen ticks, ticker.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "gta6_update_1003001_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ser(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
PAPER = (238, 232, 214); INK = (24, 22, 20); VERM = (206, 52, 40); GREY = (120, 112, 100); RULE = (200, 192, 170)
VER = "1.003.001"
VOICE, SPEED = "jf_alpha", 1.18
TICK = "入れ方：ホーム画面でGTA6を選ぶ  ›  OPTIONSボタン  ›  「アップデートを確認」　　　●　　　PS5版 バージョン 1.003.001（2026年12月8日配信）　　　●　　　"
STEPS = [
    dict(kicker="ストーリー", head=["進行不能ミッション", "３つを修正"],
         rows=["Fully Catered｜二重に表示、クリア時に落ちる", "Power Play｜撮影・ホワイトボード操作が不可", "The Cartel Heist｜バンから爆薬バッグが消える"],
         say="ジーティーエーシックス、じゅうにがつようかのアップデート。変更点、ひとつめ。進めなくなるミッション、みっつが直りました。同じミッションがふたつ出て、クリアで落ちる。写真が撮れない。やられた後、バンから爆薬バッグが消える。このみっつです。"),
    dict(kicker="セーブ", head=["オートセーブの", "動作を改善"],
         rows=["オートセーブが期待どおりに動かない問題を改善", "公式の表現は「修正」ではなく「改善」", "大事な場面の前は手動セーブも残すと安心"],
         say="ふたつめ。オートセーブが、うまく動かない問題が改善されました。ただし公式の書き方は、修正ではなく改善。大事な場面の前は、手動セーブも残しておくと安心です。"),
    dict(kicker="グラフィック", head=["見た目のバグを", "まとめて修正"],
         rows=["キャラクターが透明になる", "キャラクター同士が重なって表示される", "陽炎（かげろう）エフェクトの乱れ", "遠くの景色が急に切り替わる（LOD）"],
         say="みっつめは、見た目のバグ。キャラクターが透明になる、ふたりが重なって見える、かげろうの表示が乱れる、遠くの景色が急に切り替わる。これらが修正されました。"),
    dict(kicker="そのほか", head=["動けない・すり抜け", "手配度も修正"],
         rows=["Joey's Mod Shop の中で動けなくなる", "スマホを使うとマップをすり抜ける", "手配度が正しく付かない", "ゲーム内テキスト、ストアのリンク違い"],
         say="よっつめ。ジョーイズ・モッドショップで動けなくなる、スマホを使うとマップをすり抜ける、手配度が正しく付かない。この不具合も直っています。"),
]
OUT = dict(kicker="PS5での手順", head=["アップデートの", "入れ方"],
           rows=["ホーム画面で GTA6 を選ぶ", "OPTIONSボタンを押す", "「アップデートを確認」を選ぶ", "PS5版のバージョンは 1.003.001"],
           say="入れ方は、ホーム画面でジーティーエーシックスを選び、オプションボタンから、アップデートを確認。あなたのバグは直りましたか。コメントで教えてください。")

# ---------- paper ----------
rng = np.random.default_rng(1208)
BW, BH = 2080, 1170
_n = rng.normal(0, 5, (BH, BW, 1)).repeat(3, 2)
_base = np.ones((BH, BW, 3)) * np.array(PAPER) + _n
_base[:, :, :] -= (np.linspace(0, 1, BH)[:, None, None] ** 2) * 10
BG = Image.fromarray(np.clip(_base, 0, 255).astype("uint8")); _bd = ImageDraw.Draw(BG)
for x in range(120, BW, 240): _bd.line([(x, 0), (x, BH)], fill=(228, 221, 201), width=2)
for _ in range(160):
    x, y = rng.uniform(0, BW), rng.uniform(0, BH); L = rng.uniform(8, 30); a = rng.uniform(0, 6.28)
    _bd.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(226, 218, 196), width=1)

def halftone(d, tg):
    ox = 1500 + 20 * math.sin(tg * 0.25); oy = 760 + 12 * math.cos(tg * 0.2)
    for r in range(11):
        for c in range(16):
            s = max(0, 9 - 0.55 * (r + (15 - c)) * 0.9)
            if s > 1: d.ellipse((ox + c * 26 - s, oy + r * 26 - s, ox + c * 26 + s, oy + r * 26 + s), fill=(224, 214, 190))

def masthead(d, tg):
    d.rectangle((60, 40, 1860, 50), fill=INK); d.rectangle((60, 56, 1860, 59), fill=INK)
    d.rectangle((60, 190, 1860, 193), fill=INK)
    # gogai block
    d.rectangle((80, 78, 250, 172), fill=VERM); d.text((165, 123), "号外", font=ser(66), fill=PAPER, anchor="mm")
    d.text((290, 104), "GTA6 アップデート速報", font=ser(64), fill=INK, anchor="lm")
    d.text((292, 160), "2026年12月8日 配信分　変更点まとめ　PlayStation 5 / Xbox Series X|S", font=med(26), fill=GREY, anchor="lm")
    # version box (top right, always visible)
    d.rectangle((1420, 74, 1840, 176), outline=INK, width=5); d.rectangle((1420, 74, 1560, 176), fill=INK)
    d.text((1490, 108), "PS5版", font=blk(32), fill=PAPER, anchor="mm"); d.text((1490, 148), "Ver.", font=bld(26), fill=PAPER, anchor="mm")
    pu = 0.5 + 0.5 * math.sin(tg * 2.6)
    d.text((1700, 124), VER, font=blk(54), fill=tuple(int(INK[k] + (VERM[k] - INK[k]) * pu) for k in range(3)), anchor="mm")

def ticker(d, tg):
    d.rectangle((0, 980, W, 1080), fill=INK); d.rectangle((0, 980, 250, 1080), fill=VERM)
    f = bld(40); w = tl(TICK, f); x = 290 - (tg * 150) % w
    while x < W:
        d.text((x, 1030), TICK, font=f, fill=PAPER, anchor="lm"); x += w
    d.rectangle((0, 980, 250, 1080), fill=VERM); d.text((125, 1030), "入れ方", font=blk(50), fill=PAPER, anchor="mm")

def pen_tick(d, x, y, p):
    if p <= 0: return
    d.rectangle((x - 22, y - 22, x + 22, y + 22), outline=INK, width=4)
    check(d, x + 4, y - 4, 30, p, VERM, 8)

def page(spec, num, last=False):
    def draw(t, dur, tg):
        f = tg / max(1e-6, STATE.get("total", 60))
        im = pan(BG, W, H, f, zoom=0.05, dx=0.5, dy=0.3); d = ImageDraw.Draw(im)
        halftone(d, tg); masthead(d, tg)
        # left: number disc + kicker + headline with ink-roller wipe
        d.ellipse((90, 250, 290, 450), fill=VERM if last else INK)
        d.text((190, 344), num, font=ser(130), fill=PAPER, anchor="mm")
        d.text((330, 300), "変更点" if not last else "最後に", font=blk(40), fill=VERM, anchor="lm")
        d.text((330, 372), spec["kicker"], font=blk(64), fill=INK, anchor="lm")
        d.rectangle((330, 420, 330 + 560 * ease(t / 0.8), 426), fill=INK)
        size = 104
        while max(tl(h, ser(size)) for h in spec["head"]) > 820: size -= 4
        wp = 1.0 if (num == "1" and t < 0.01) else ease(t / 0.7)
        if num == "1": wp = 1.0
        layer = Image.new("RGB", (W, H), PAPER); ld = ImageDraw.Draw(layer)
        for k, h in enumerate(spec["head"]):
            y = 560 + k * (size + 30); d.text((96, y), h, font=ser(size), fill=INK, anchor="lm")
        if wp < 1.0:
            xw = int(90 + 860 * wp)
            d.rectangle((xw, 470, 960, 470 + 2 * (size + 40)), fill=PAPER)
            d.rectangle((xw, 470, xw + 14, 470 + 2 * (size + 40)), fill=VERM)
        # right: article column
        d.rectangle((1000, 232, 1003, 940), fill=INK)
        d.text((1050, 268), "修正された内容" if not last else "手順", font=blk(38), fill=GREY, anchor="lm")
        d.rectangle((1050, 300, 1840, 303), fill=RULE)
        n = len(spec["rows"]); gap = min(150, 600 // n)
        span = max(1.0, dur - 2.2)
        for k, r in enumerate(spec["rows"]):
            t0 = 0.5 + k * span / n * 0.8
            p = ease((t - t0) / 0.45)
            if p <= 0: continue
            y = 380 + k * gap + (1 - p) * 30
            col = tuple(int(PAPER[c] + (INK[c] - PAPER[c]) * p) for c in range(3))
            if "｜" in r:
                a_, b_ = r.split("｜"); fr = fit(b_, bld, 40, 690); lines = [a_, b_]
            else:
                fr = fit(r, bld, 42, 690); lines = [r]
            for j, ln in enumerate(lines): d.text((1130, y + j * 54 - (len(lines) - 1) * 27), ln, font=blk(42) if (len(lines) == 2 and j == 0) else fr, fill=(VERM if p >= 1 else col) if (len(lines) == 2 and j == 0) else col, anchor="lm")
            if last: d.text((1076, y), str(k + 1), font=ser(54), fill=VERM, anchor="mm")
            else: pen_tick(d, 1076, y, ease((t - t0 - 0.35) / 0.4))
            d.line([(1050, y + gap / 2 - 6), (1840, y + gap / 2 - 6)], fill=RULE, width=2)
        ticker(d, tg)
        return im
    return draw

def bed_swing(tt):
    # light newsroom swing: pizzicato walking bass + soft brushed off-beats + muted piano stabs
    beat = 0.46
    walk = (98.0, 110.0, 123.47, 130.81, 146.83, 130.81, 123.47, 110.0, 87.31, 98.0, 110.0, 116.54, 123.47, 110.0, 98.0, 92.5)
    idx = (tt // beat).astype(int) % len(walk); on = tt % beat
    f = np.array(walk)[idx]
    bass = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-on * 6)
    noise = np.random.default_rng(3).normal(0, 1, len(tt))
    sw = (tt + beat * 0.34) % beat
    brush = noise * (np.exp(-on * 40) * 0.5 + np.exp(-sw * 55) * 0.35) * 0.25
    bar = beat * 4; pb = tt % bar; ci = (tt // bar).astype(int) % 2
    stab_on = (pb - beat * 1.5) % bar
    ch = ((392.0, 493.88, 587.33), (349.23, 440.0, 523.25))
    stab = np.zeros_like(tt)
    for j in range(3):
        fj = np.array([c[j] for c in ch])[ci]
        stab += np.sin(2 * np.pi * fj * tt) * np.exp(-stab_on * 9) * (stab_on < 0.5)
    return bass * 0.7 + brush + stab * 0.16

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS):
        segs.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.3))
    segs.append(seg(say(OUT["say"], VOICE, SPEED, "JA"), 0.25, 0.9))
    drawers = [page(s, str(i + 1)) for i, s in enumerate(STEPS)] + [page(OUT, "＋", last=True)]
    out, tot, marks = render(O, NAME, W, H, segs, drawers, bed_swing, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
