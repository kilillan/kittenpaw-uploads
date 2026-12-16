"""Emerald hall and silver bridge theme (白銀の城 / Silver Palace on PS5: save data will not carry over). Japanese.
Usage: bridge_make.py
Look: a dark emerald palace hall: green velvet gradient, thin brass art-deco fan lines in the corners, slow drifting
silver sparkles. Silver + brass accents, wine red only for the symptom plate, mint for 'done'.
Noto Serif CJK Black titles, Noto Sans CJK body.
Layout: TOP = two device tiles (left スマホ・PC, right PS5) joined by a BRIDGE of four silver spans; one span is laid for
each finished step and a small key travels along the finished part. The symptom plate sits TOP-CENTRE above the bridge
and stays on screen for the whole video. BOTTOM = a full-width step banner: big numeral in a brass ring at left, the
title beside it, and under it the menu path TYPED OUT chip by chip (typewriter), the key chip keeps a pulsing brass frame.
The 'why' line slides up at the foot. Motion: sparkle drift, slow hall zoom, span laying, key travel, typewriter, pulse.
Music: celesta-style arpeggio over a soft bowed pad, 4/4, D minor to F.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "silverpalace_ps5_link_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def sb(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def md(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)

W, H = 1920, 1080
SILVER = (214, 222, 230); BRASS = (214, 170, 92); WINE = (150, 36, 58); MINT = (130, 226, 180); DEEP = (8, 30, 26); PANEL = (14, 46, 40); DIM = (120, 150, 142)
SYMPTOM = "PS5でデータ引き継ぎできない"
VOICE, SPEED = "jf_alpha", 1.18
STEPS = [
    dict(title="スマホ・PC版でメールを登録", chips=["設定（歯車）", "アカウント", "マイページ", "アカウント管理", "メールとパスワードを登録"], key=4,
         why="PS5のログイン画面では Google・Apple・Facebook を選べないため",
         say="はくぎんのしろ、ピーエスファイブでデータが引き継げない時。ひとつめ。先にスマホかピーシー版で、設定、アカウント、マイページ、アカウント管理と進み、メールアドレスとパスワードを登録します。ピーエスファイブではグーグルやアップルでログインできないからです。"),
    dict(title="PS5では「すでにお持ちの方」を選ぶ", chips=["PS5でゲームを起動", "アカウント選択画面", "すでにElementaアカウントをお持ちの方"], key=2,
         why="新規作成を選ぶと、PSアカウントが新しいデータに結びついてしまう",
         say="ふたつめ。ピーエスファイブで起動したら、すでにエレメンタアカウントをお持ちの方、を選びます。新規作成は押さないでください。押すと、まっさらなデータに結びついてしまいます。"),
    dict(title="登録したメールでログイン", chips=["メールアドレスを入力", "パスワードを入力", "ログインと同時にPSアカウントと連携"], key=2,
         why="このログインで、元のデータとPS5がつながる",
         say="みっつめ。さきほど登録したメールアドレスとパスワードでログインします。このタイミングで、元のデータとピーエスファイブがつながります。"),
    dict(title="元の端末と同じサーバーを選ぶ", chips=["サーバー選択", "スマホ・PCで使っていたサーバー", "同じものを選んで開始"], key=1,
         why="サーバーが違うと、データはあっても最初から始まる",
         say="よっつめ。サーバーは、スマホやピーシーで使っていたものと同じにします。ここが違うと、データが残っていても最初から始まってしまいます。"),
]
OUTRO = "すでに新規で始めてしまった場合、連携の解除は一回だけと言われています。解除や作り直しをくり返さないでください。くわしくは概要欄のブログへ。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1218)
def _hall():
    yy = np.linspace(0, 1, H + 80)[:, None]; xx = np.linspace(-1, 1, W + 140)[None, :]
    v = 1 - 0.55 * (xx ** 2) - 0.35 * (yy - 0.35) ** 2
    a = np.stack([8 + 14 * v, 34 + 44 * v, 30 + 34 * v], -1) + rng.normal(0, 1.4, (H + 80, W + 140, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for x in range(0, W + 140, 96): d.line([(x, 0), (x, H + 80)], fill=(14, 52, 44), width=2)
    return im
HALL = _hall()
SPK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(12, 40), rng.uniform(0, 6.28), rng.uniform(2, 5)) for _ in range(70)]

def backdrop(tg):
    im = pan(HALL, W, H, min(1, tg / 60), zoom=0.06, dx=0.5)
    d = ImageDraw.Draw(im)
    for (x, y, sp, ph, r) in SPK:
        yy = (y - tg * sp) % H; xx = (x + 30 * math.sin(tg * 0.4 + ph)) % W
        b = 0.5 + 0.5 * math.sin(tg * 2.2 + ph); c = tuple(int(40 + (SILVER[k] - 40) * b * 0.7) for k in range(3))
        d.line([(xx - r, yy), (xx + r, yy)], fill=c, width=1); d.line([(xx, yy - r), (xx, yy + r)], fill=c, width=1)
    for (cx, cy, a0) in ((0, 0, 0), (W, 0, 90), (W, H, 180), (0, H, 270)):
        for r in range(60, 260, 40): d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 90, fill=(120, 98, 56), width=2)
    return im, d

# ---- top: devices + bridge ----
BX0, BX1, BY = 470, 1450, 330
def device(d, cx, label, sub, lit, tg):
    pu = 0.5 + 0.5 * math.sin(tg * 3)
    oc = MINT if lit else SILVER
    d.rounded_rectangle((cx - 190, 150, cx + 190, 410), 22, fill=PANEL, outline=oc, width=5)
    d.rounded_rectangle((cx - 150, 182, cx + 150, 300), 10, fill=(10, 34, 30), outline=(70, 110, 100), width=2)
    for k in range(3):
        wv = 0.5 + 0.5 * math.sin(tg * 2 + k)
        d.rectangle((cx - 120, 206 + k * 28, cx - 120 + (120 + 100 * wv) * (1 if lit else 0.45), 218 + k * 28), fill=(MINT if lit else (70, 110, 100)))
    d.text((cx, 340), label, font=bk(44), fill=SILVER, anchor="mm")
    d.text((cx, 386), sub, font=md(24), fill=MINT if lit else DIM, anchor="mm")

def bridge(d, done, p, tg):
    """done = finished spans (0..4); p = progress of the span being laid now (0..1)"""
    n = 4; sw = (BX1 - BX0) / n
    for k in range(n):
        x0 = BX0 + k * sw + 8; x1 = BX0 + (k + 1) * sw - 8
        d.rounded_rectangle((x0, BY - 6, x1, BY + 6), 6, outline=(60, 96, 86), width=2)
        f = 1.0 if k < done else (p if k == done else 0)
        if f > 0:
            d.rounded_rectangle((x0, BY - 10, x0 + (x1 - x0) * f, BY + 10), 8, fill=SILVER)
            d.arc((x0, BY - 2, x1, BY + 90), 180, 180 + 180 * f, fill=SILVER, width=4)
        d.ellipse((x0 - 16, BY - 16, x0 + 16, BY + 16), fill=PANEL, outline=BRASS, width=3)
        d.text((x0, BY - 1), str(k + 1), font=an(20), fill=BRASS if k >= done else MINT, anchor="mm")
    d.ellipse((BX1 - 24, BY - 16, BX1 + 8, BY + 16), fill=PANEL, outline=BRASS, width=3)
    reach = BX0 + sw * (done + p)
    if reach > BX0 + 30:
        kx = BX0 + 20 + (reach - BX0 - 40) * (0.5 + 0.5 * math.sin(tg * 1.3)); ky = BY - 34
        d.ellipse((kx - 14, ky - 14, kx + 14, ky + 14), outline=BRASS, width=5)
        d.line([(kx + 14, ky), (kx + 54, ky)], fill=BRASS, width=5); d.line([(kx + 40, ky), (kx + 40, ky + 12)], fill=BRASS, width=5); d.line([(kx + 52, ky), (kx + 52, ky + 10)], fill=BRASS, width=5)

def symptom(d, tg, ok=False):
    pu = 0.5 + 0.5 * math.sin(tg * 3.2)
    col = (30, 110, 84) if ok else tuple(int(WINE[k] * (0.82 + 0.18 * pu)) for k in range(3))
    d.rounded_rectangle((500, 44, 1420, 132), 12, fill=col, outline=SILVER, width=3)
    d.text((960, 86), "引き継ぎ完了  ·  続きから遊べる" if ok else SYMPTOM, font=bk(48), fill=(255, 250, 244), anchor="mm")
    d.text((960, 232), "白銀の城", font=sb(44), fill=BRASS, anchor="mm")
    d.text((960, 280), "連携の順番", font=md(24), fill=DIM, anchor="mm")

BY0 = 470
def banner(d, i, a):
    d.rounded_rectangle((70, BY0, W - 70, H - 60), 26, fill=(10, 36, 32), outline=(120, 98, 56), width=3)
    cx, cy = 190, BY0 + 110
    d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=PANEL, outline=BRASS, width=6)
    d.arc((cx - 96, cy - 96, cx + 96, cy + 96), -90, -90 + 360 * a, fill=SILVER, width=4)
    d.text((cx, cy - 6), str(i + 1), font=an(110), fill=SILVER, anchor="mm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im, d = backdrop(tg)
        lay = ease((t - dur * 0.55) / (dur * 0.35))
        symptom(d, tg); device(d, 280, "スマホ・PC", "元のデータ", True, tg); device(d, 1640, "PS5", "まだつながっていない", False, tg); bridge(d, i, lay, tg)
        a = 1.0 if i == 0 else ease(t / 0.5)
        banner(d, i, a)
        ft = fit(s["title"], sb, 76, 1500)
        d.text((310, BY0 + 104), s["title"], font=ft, fill=tuple(int(DEEP[k] + (SILVER[k] - DEEP[k]) * a) for k in range(3)), anchor="lm")
        # typewriter chips, wrapped onto rows
        x, y = 110, BY0 + 230; t0 = 0.0 if i == 0 else 0.5; cps = 16.0; used = 0
        for j, c in enumerate(s["chips"]):
            f = fit(c, bd, 44, 1500); wd = tl(c, f) + 56
            if x + wd > W - 110: x = 110; y += 96
            shown = int(max(0, (t - t0) * cps - used)) if (i or j) else len(c)
            if i == 0 and j: shown = int(max(0, t * cps - used + len(s["chips"][0])))
            used += len(c) + 2
            if shown <= 0: break
            key = j == s["key"]; pu = 0.5 + 0.5 * math.sin(tg * 4.6)
            oc = tuple(int(BRASS[k] * (0.6 + 0.4 * pu)) for k in range(3)) if key else (70, 110, 100)
            d.rounded_rectangle((x, y, x + wd, y + 78), 14, fill=(64, 48, 18) if key else PANEL, outline=oc, width=5 if key else 2)
            part = c[:shown]
            d.text((x + 28, y + 37), part, font=f, fill=(255, 240, 206) if key else SILVER, anchor="lm")
            if shown < len(c): d.rectangle((x + 30 + tl(part, f), y + 16, x + 34 + tl(part, f), y + 60), fill=BRASS)
            x += wd + 22
            if j < len(s["chips"]) - 1 and shown >= len(c) and x + 40 < W - 110:
                d.text((x + 6, y + 36), "›", font=bk(50), fill=BRASS, anchor="mm"); x += 40
        pw = ease((t - dur * 0.6) / 0.6)
        if pw > 0:
            yy = H - 128 + (1 - pw) * 30
            d.text((110, yy), "なぜ？ " + s["why"], font=fit("なぜ？ " + s["why"], md, 36, 1680), fill=tuple(int(c * pw) for c in BRASS), anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im, d = backdrop(tg)
    ok = t > 1.0
    symptom(d, tg, ok); device(d, 280, "スマホ・PC", "元のデータ", True, tg); device(d, 1640, "PS5", "同じデータで再開" if ok else "まだつながっていない", ok, tg); bridge(d, 4, 0, tg)
    d.rounded_rectangle((70, BY0, W - 70, H - 60), 26, fill=(10, 36, 32), outline=(120, 98, 56), width=3)
    d.text((120, BY0 + 70), "PS5で新規作成してしまった時", font=sb(60), fill=SILVER, anchor="lm")
    for j, ln in enumerate(["PSアカウント連携の解除は 1回だけ（やり直し不可）", "解除や作り直しをくり返さない。サーバーとログイン方法を先に確認", "くわしい手順はブログへ（概要欄）", "何番で直ったか、コメントで教えてください"]):
        p = ease((t - 0.5 - j * 0.9) / 0.5)
        if p <= 0: continue
        y = BY0 + 140 + j * 96; x = 120 + (1 - p) * 120; warn = j < 2
        d.rounded_rectangle((x, y, x + 1640, y + 78), 14, fill=(70, 24, 34) if j == 0 else PANEL, outline=BRASS if not warn else SILVER, width=3)
        d.text((x + 32, y + 37), ln, font=fit(ln, bd, 40, 1570), fill=(255, 240, 206) if not warn else SILVER, anchor="lm")
    return im

def bed_celesta(tt):
    st = 0.3; bar_ = st * 8
    prog = ((146.83, (293.66, 349.23, 440.0, 587.33)), (116.54, (233.08, 293.66, 349.23, 466.16)), (174.61, (261.63, 349.23, 440.0, 523.25)), (130.81, (261.63, 329.63, 392.0, 523.25)))
    bi = (tt // bar_).astype(int) % 4; ph = tt % bar_; s = (ph // st).astype(int); on = ph % st
    order = np.array((0, 1, 2, 3, 2, 1, 2, 3))[s]
    f = np.array([p[1] for p in prog])[bi, order] * 2
    cel = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt) + 0.2 * np.sin(2 * np.pi * f * 4.02 * tt) * np.exp(-on * 20)) * np.exp(-on * 6)
    pad = np.zeros_like(tt)
    for j in range(3):
        pf = np.array([p[1][j] for p in prog])[bi]
        pad += np.sin(2 * np.pi * pf * tt + 0.3 * np.sin(2 * np.pi * 5 * tt)) * 0.16
    sw = np.minimum(1, ph / 0.5) * np.minimum(1, (bar_ - ph) / 0.5)
    bass = np.sin(2 * np.pi * np.array([p[0] for p in prog])[bi] * tt) * 0.5 * sw
    return cel * 0.5 + pad * sw + bass * 0.5

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_celesta, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
