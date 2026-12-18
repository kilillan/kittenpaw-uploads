"""Dusk camp theme (パルワールド Ver.1.1, PS5 / PC: 「マルチプレイのホスティングに失敗しました。」). Japanese.
Usage: campfire_make.py
Look: a survival-craft camp at dusk: deep teal sky fading to an orange horizon, two layers of far hills, black pine
silhouettes at both edges that sway a little, drifting fireflies. Warm cream + campfire orange accents, leaf green for
'done', brick red only for the error. Noto Sans CJK Black titles, Noto Serif CJK for the note line.
Layout: TOP-CENTRE a wooden signboard hangs from two ropes and sways; it carries the exact error text for the whole
video. MIDDLE a wide parchment note pinned with two nails: step number in a round wooden badge, the title, and three
lines that SLIDE UP one by one; the key line sits on an orange plate and gets a STAMPED tick (scale-down thump).
Fix 1 also shows a drawn ON/OFF switch that flips while the lines appear. BOTTOM a row of four small campfires, one per
fix: the current one flickers small, finished ones burn tall, the rest are unlit logs.
Motion: firefly drift, pine sway, sign sway, sliding lines, stamp, switch flip, flame flicker.
Music: gentle pentatonic kalimba pluck over a soft shaker and a low hum.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "palworld_hosting_failed_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def sf_(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)

W, H = 1920, 1080
CREAM = (252, 240, 214); PAPER = (244, 230, 198); INKC = (62, 40, 24); ORANGE = (255, 138, 40); LEAF = (70, 168, 96)
BRICK = (188, 54, 40); WOOD = (122, 78, 44); WOOD2 = (92, 58, 32); DIMC = (150, 122, 96)
ERR1 = "マルチプレイのホスティングに"; ERR2 = "失敗しました。"
VOICE, SPEED = "jf_alpha", 1.2
STEPS = [
    dict(title="マルチプレイ設定を切り替える", lines=["ワールド選択画面で「設定変更」", "マルチプレイを OFF にして開始", "タイトルに戻って ON に戻す"], key=1,
         why="いちど設定を作り直すと、ONのままでも始められることがあります。",
         say="パルワールドで、マルチプレイのホスティングに失敗しました、と出たら、まず設定の切り替えです。ワールド選択画面で設定変更を開き、マルチプレイをオフにして開始。タイトルに戻って、もう一度オンにします。"),
    dict(title="時間をおいて数回やり直す", lines=["タイトルに戻ってもう一度開始", "だめなら数分あけて 2〜3回", "大型アップデート直後は混みやすい"], key=1,
         why="混雑でマルチプレイが一時的に不安定なだけ、ということが多いエラーです。",
         say="ふたつめ。直らなければ、数分あけて、に、さんかい、やり直します。混雑で一時的に不安定になっているだけ、ということも多いエラーです。"),
    dict(title="再起動して回線を確かめる", lines=["ゲームを完全に終了する", "PS5・PCを再起動する", "PS5：設定 › ネットワーク › 接続状況"], key=1,
         why="エラー文にも「接続の確認」と「再起動」が案内されています。",
         say="みっつめ。ゲームを完全に終了して、ピーエスファイブやパソコンを再起動します。エラー文の案内どおり、インターネット接続も確かめましょう。"),
    dict(title="ゲームを最新版にそろえる", lines=["PS5：ゲームでOPTIONSボタン", "「アップデートを確認」を選ぶ", "フレンドと同じバージョンにする"], key=1,
         why="バージョンが違うと、同じワールドに集まれません。",
         say="よっつめ。ゲームを最新版に更新します。ピーエスファイブなら、ゲームにカーソルを合わせてオプションボタン、アップデートを確認。フレンドとバージョンをそろえましょう。"),
]
OUTRO = "くわしい手順は概要欄のブログにまとめました。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1219)
def _sky():
    yy = np.linspace(0, 1, H)[:, None]
    stops = [(0.0, (8, 40, 52)), (0.4, (18, 70, 78)), (0.62, (96, 96, 78)), (0.76, (236, 128, 52)), (0.86, (250, 164, 80)), (1.0, (40, 30, 30))]
    a = np.zeros((H, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (yy >= p0) & (yy <= p1); f = np.clip((yy - p0) / (p1 - p0), 0, 1)
        for i in range(3): a[:, :, i] = np.where(m, c0[i] + (c1[i] - c0[i]) * f, a[:, :, i])
    a = np.repeat(a, W, axis=1) + rng.normal(0, 1.4, (H, W, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    xs = np.arange(0, W + 8, 8)
    for seed, base, amp, col in ((5, 800, 40, (30, 74, 80)), (6, 860, 50, (16, 48, 54)), (7, 960, 26, (10, 22, 24))):
        r = np.random.default_rng(seed)
        y = base + amp * (np.sin(xs / 280 + r.uniform(0, 6)) * 0.7 + np.sin(xs / 97 + r.uniform(0, 6)) * 0.3)
        d.polygon([(0, H)] + list(zip(xs.tolist(), y.tolist())) + [(W, H)], fill=col)
    return im
SKY = _sky()
def _pine(h, col=(8, 18, 20)):
    w = int(h * 0.46); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((w // 2 - 6, h * 0.8, w // 2 + 6, h), fill=col)
    n = 7
    for k in range(n):
        y0 = h * 0.02 + k * h * 0.115; hw = w * (0.12 + 0.38 * (k + 1) / n)
        d.polygon([(w / 2, y0), (w / 2 - hw, y0 + h * 0.2), (w / 2 + hw, y0 + h * 0.2)], fill=col)
    return im
PINES = [(_pine(h), x, ph) for h, x, ph in ((620, -40, 0.0), (460, 150, 1.3), (540, 1690, 2.1), (700, 1790, 0.7), (380, 1560, 2.9))]
FLY = [(rng.uniform(0, W), rng.uniform(380, 1000), rng.uniform(8, 26), rng.uniform(1.5, 3.5), rng.uniform(0, 6.28)) for _ in range(46)]

def backdrop(tg):
    im = SKY.copy()
    for pim, x, ph in PINES:
        sh = math.sin(tg * 0.9 + ph) * 1.6
        r = pim.rotate(sh, resample=Image.BILINEAR, center=(pim.width / 2, pim.height))
        im.paste(r, (x, H - pim.height - 20), r)
    d = ImageDraw.Draw(im, "RGBA")
    for (x, y, sp, r, ph) in FLY:
        xx = (x + sp * tg + 30 * math.sin(tg * 0.7 + ph)) % W; yy = y + 26 * math.sin(tg * 0.9 + ph * 2)
        b = 0.3 + 0.7 * math.sin(tg * 1.6 + ph) ** 2
        d.ellipse((xx - r * 3, yy - r * 3, xx + r * 3, yy + r * 3), fill=(255, 220, 120, int(40 * b)))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 236, 160, int(255 * b)))
    return im

def _board(fixed):
    bw, bh = 1180, 230; im = Image.new("RGBA", (bw + 40, bh + 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for rx in (150, bw - 110): d.line([(rx + 20, 0), (rx + 20, 140)], fill=(214, 190, 150), width=8)
    d.rounded_rectangle((20, 130, bw + 20, 130 + bh), 22, fill=WOOD, outline=WOOD2, width=8)
    for k in range(1, 4): d.line([(34, 130 + k * bh // 4), (bw + 6, 130 + k * bh // 4)], fill=(110, 70, 40), width=3)
    for nx in (56, bw - 16): d.ellipse((nx - 10, 150, nx + 10, 170), fill=(60, 40, 26)); d.ellipse((nx - 10, 320, nx + 10, 340), fill=(60, 40, 26))
    col = LEAF if fixed else BRICK
    d.rounded_rectangle((70, 152, 330, 204), 16, fill=col)
    d.text((200, 177), "解決！" if fixed else "エラー表示", font=bk(32), fill=CREAM, anchor="mm")
    d.text((350, 178), "パルワールド Ver.1.1 ｜ PS5・PC", font=bd(32), fill=(238, 214, 176), anchor="lm")
    d.text((bw // 2 + 20, 262), ERR1 + ERR2, font=fit(ERR1 + ERR2, bk, 66, bw - 110), fill=CREAM, anchor="mm")
    return im
BOARD = {False: _board(False), True: _board(True)}
def sign(im, tg, fixed=False):
    b = BOARD[fixed].rotate(1.5 * math.sin(tg * 1.1), resample=Image.BICUBIC, center=(BOARD[fixed].width / 2, 0))
    im.paste(b, ((W - b.width) // 2, -10), b)

NX0, NY0, NX1, NY1 = 250, 390, 1670, 900
def note(im):
    sh = Image.new("RGBA", (NX1 - NX0 + 80, NY1 - NY0 + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 52, NX1 - NX0 + 40, NY1 - NY0 + 52), 18, fill=(0, 0, 0, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); im.paste(sh, (NX0 - 40, NY0 - 40), sh)
    d = ImageDraw.Draw(im); d.rounded_rectangle((NX0, NY0, NX1, NY1), 18, fill=PAPER, outline=(206, 184, 142), width=4)
    for nx in (NX0 + 34, NX1 - 34): d.ellipse((nx - 12, NY0 + 22, nx + 12, NY0 + 46), fill=(120, 110, 100), outline=(70, 62, 56), width=3)
    return d

def fire(d, cx, cy, state, tg, k):
    d.rounded_rectangle((cx - 44, cy + 8, cx + 44, cy + 24), 8, fill=WOOD2); d.rounded_rectangle((cx - 36, cy - 4, cx + 36, cy + 12), 8, fill=WOOD)
    if state == 0: return
    hgt = (46 if state == 1 else 92) * (0.86 + 0.14 * math.sin(tg * 9 + k * 1.7)) ; wob = 7 * math.sin(tg * 6 + k)
    for sc, col in ((1.0, (255, 120, 30)), (0.66, (255, 178, 50)), (0.36, (255, 236, 150))):
        hh = hgt * sc; ww = 30 * sc * (1.0 if state == 2 else 0.8)
        d.polygon([(cx - ww, cy - 2), (cx - ww * 0.7, cy - hh * 0.5), (cx + wob * sc, cy - hh), (cx + ww * 0.7, cy - hh * 0.5), (cx + ww, cy - 2)], fill=col)
        d.ellipse((cx - ww, cy - 2 - ww * 0.7, cx + ww, cy - 2 + ww * 0.5), fill=col)
def fires(im, idx, tg, done_all=False):
    d = ImageDraw.Draw(im)
    for k in range(4):
        cx = 600 + k * 240; cy = 1010
        st = 2 if (k < idx or done_all) else (1 if k == idx else 0)
        if st:
            g = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((30, 30, 190, 190), fill=(255, 150, 50, 60 if st == 1 else 100))
            g = g.filter(ImageFilter.GaussianBlur(26)); im.paste(g, (cx - 110, cy - 150), g); d = ImageDraw.Draw(im)
        fire(d, cx, cy, st, tg, k)
        d.text((cx + 62, cy + 6), str(k + 1), font=bk(34), fill=CREAM if st else (150, 150, 140), anchor="lm")

def switch(d, x, y, on_p):
    w, h = 200, 92; off = (150, 140, 128)
    col = tuple(int(off[i] + (LEAF[i] - off[i]) * on_p) for i in range(3))
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=col)
    kx = x + 46 + (w - 92) * on_p
    d.ellipse((kx - 36, y + 10, kx + 36, y + h - 10), fill=CREAM)
    d.text((x + w + 26, y + h // 2), "ON" if on_p > 0.5 else "OFF", font=bk(50), fill=LEAF if on_p > 0.5 else BRICK, anchor="lm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); d = note(im)
        bx, by = NX0 + 96, NY0 + 96
        d.ellipse((bx - 58, by - 58, bx + 58, by + 58), fill=WOOD, outline=WOOD2, width=6)
        d.text((bx, by - 4), str(i + 1), font=bk(72), fill=CREAM, anchor="mm")
        tw = NX1 - NX0 - 250 - (380 if i == 0 else 0)
        d.text((NX0 + 180, by - 4), s["title"], font=fit(s["title"], bk, 70, tw), fill=INKC, anchor="lm")
        d.line([(NX0 + 40, NY0 + 178), (NX0 + 40 + (NX1 - NX0 - 80) * (1 if i == 0 else ease(t / 0.7)), NY0 + 178)], fill=(206, 184, 142), width=4)
        n = len(s["lines"]); span = max(2.2, dur - 3.0)
        t0s = [(0.4 if i else 0.0) + j * span / n * 0.85 for j in range(n)]
        if i == 0:
            # ON -> OFF around line 2, OFF -> ON around line 3
            a = ease((t - (t0s[1] + 0.5)) / 0.4); b = ease((t - (t0s[2] + 0.5)) / 0.4)
            switch(d, NX1 - 400, NY0 + 50, 1 - a + b)
        for j, ln in enumerate(s["lines"]):
            p = ease((t - t0s[j]) / 0.45) if (i or j) else 1.0
            if p <= 0: continue
            y = NY0 + 236 + j * 80 + int((1 - p) * 46)
            key = j == s["key"]
            col = tuple(int(PAPER[k] + ((INKC if not key else (255, 250, 236))[k] - PAPER[k]) * p) for k in range(3))
            f = fit(ln, bk if key else bd, 50 if key else 46, NX1 - NX0 - 300)
            if key:
                pc = tuple(int(PAPER[k] + (ORANGE[k] - PAPER[k]) * p) for k in range(3))
                d.rounded_rectangle((NX0 + 110, y - 38, NX0 + 150 + tl(ln, f) + 30, y + 38), 14, fill=pc)
                ps = (t - (t0s[j] + 0.9)) / 0.3                    # stamp
                if ps > 0:
                    sc = 1.0 + 1.2 * (1 - ease(ps)); cx = NX0 + 150 + tl(ln, f) + 110; r = 40 * sc
                    d.ellipse((cx - r, y - r, cx + r, y + r), outline=LEAF, width=int(7 * sc)); check(d, cx, y, 34 * sc, 1, LEAF, int(8 * sc))
            d.text((NX0 + 70, y), "・" if not key else "▶", font=bd(40), fill=tuple(int(PAPER[k] + (ORANGE[k] - PAPER[k]) * p) for k in range(3)) if not key else pc, anchor="mm")
            d.text((NX0 + 136, y - 3), ln, font=f, fill=col, anchor="lm")
        pw = ease((t - ((0.4 if i else 0.0) + span * 0.92)) / 0.6)
        if pw > 0:
            fw, wl = wrap("メモ： " + s["why"], sf_, 36, NX1 - NX0 - 120, lines=1, cjk=True)
            d.text((NX0 + 56, NY1 - 42), wl[0], font=fw, fill=tuple(int(PAPER[k] + (WOOD2[k] - PAPER[k]) * pw) for k in range(3)), anchor="lm")
        sign(im, tg); fires(im, i, tg)
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); d = note(im)
    d.text((NX0 + 60, NY0 + 62), "まとめ", font=bk(48), fill=LEAF, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = NY0 + 140 + k * 70
        check(d, NX0 + 84, y, 26, ease((t - 0.45 - k * 0.3) / 0.35), LEAF, 7)
        d.text((NX0 + 136, y - 2), f"{k + 1}. " + s["title"], font=bd(44), fill=tuple(int(PAPER[i] + (INKC[i] - PAPER[i]) * p) for i in range(3)), anchor="lm")
    p = ease((t - 1.7) / 0.6)
    if p > 0:
        d.rounded_rectangle((NX0 + 40, NY1 - 96, NX1 - 40, NY1 - 20), 14, fill=tuple(int(PAPER[i] + (ORANGE[i] - PAPER[i]) * p) for i in range(3)))
        d.text(((NX0 + NX1) // 2, NY1 - 60), "何番で直ったか、コメントで教えてください", font=bk(44), fill=tuple(int(PAPER[i] + ((255, 250, 236)[i] - PAPER[i]) * p) for i in range(3)), anchor="mm")
    sign(im, tg, t > 0.6); fires(im, 4, tg, True)
    return im

def bed_camp(tt):
    notes = (392.0, 440.0, 523.25, 587.33, 659.25, 587.33, 523.25, 440.0, 392.0, 329.63, 392.0, 440.0)   # G major pentatonic
    st = 0.5; k = (tt // st).astype(int); on = tt % st; f = np.array(notes)[k % len(notes)]
    gate = np.array((1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1))[k % 12]
    kal = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 3.0 * tt) * np.exp(-on * 18)) * np.exp(-on * 5) * gate
    hum = np.sin(2 * np.pi * 98.0 * tt) * 0.3 + np.sin(2 * np.pi * 146.83 * tt) * 0.18 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 6))
    sh_on = tt % 0.25; noise = np.random.default_rng(3).normal(0, 1, len(tt))
    shaker = noise * np.exp(-sh_on * 40) * 0.05 * (((tt // 0.25).astype(int) % 4) != 0)
    return kal * 0.45 + hum * 0.5 + shaker

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_camp, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
