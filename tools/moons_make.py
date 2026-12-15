"""Two-moon night desert theme (Dune: Awakening on PS5: 'Invalid selection 3Q2', cannot join the server). Japanese.
Usage: moons_make.py
Look: desert at night: indigo sky fading to a burnt-orange horizon, two pale moons, twinkling stars, three layers of
near-black dune silhouettes drifting at different speeds, amber sand specks blowing across. Smoked-glass panels,
amber + pale sand accents, teal for 'done'. Noto Sans CJK Black titles, Anonymous Pro for the error text.
Layout: error text sits in a full-width BOTTOM band (always on screen, blinking warning triangle, patch number on the
right). LEFT: a vertical route line with four waypoints (current one pulses, finished ones get a drawn tick, a marker
travels down the line). CENTRE-RIGHT: one large glass card with the fix title; its menu-path lines ZOOM in one by one
(big to normal size while fading in) and the key line keeps a breathing amber frame. 'Why' line fades in at the card foot.
Motion: dune parallax, drifting specks, star twinkle, travelling marker, zoom-in lines, breathing frame.
Music: low desert drone, soft frame-drum pulse, slow reed-like melody.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "dune_3q2_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def md(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)
def mono(s): return font(GF + "/anonymouspro/AnonymousPro-Bold.ttf", s)

W, H = 1920, 1080
AMBER = (255, 176, 64); SAND = (240, 222, 190); TEAL = (96, 214, 190); DIM = (150, 140, 150); GLASS = (16, 14, 30)
ERR = "Invalid selection 3Q2"
VOICE, SPEED = "jf_alpha", 1.2
STEPS = [
    dict(title="ゲームを最新版に更新する", lines=["ホーム画面でゲームにカーソルを合わせる", "OPTIONSボタン › アップデートを確認", "バージョン 1.000.027 になれば完了"], key=1,
         why="12月11日配信のパッチで、公式に修正されたエラーです。",
         say="インバリッド セレクション、スリー キュー ツー で入れない時は、まずゲームを更新します。ホーム画面でゲームを選び、オプションボタンから、アップデートを確認。最新パッチで公式に修正されています。"),
    dict(title="ゲームを完全に終了して入り直す", lines=["PSボタンを押す", "ゲームのカードでOPTIONSボタン", "「ゲームを終了」› もう一度起動"], key=2,
         why="更新後も出た人が、起動し直して入れたという報告があります。",
         say="二つ目。更新しても出るなら、ゲームを完全に終了します。ピーエスボタンを押し、ゲームのカードでオプションボタン、ゲームを終了。そして起動し直します。"),
    dict(title="PS5を再起動して接続を診断", lines=["PSボタン › 電源 › PS5を再起動", "設定 › ネットワーク › 接続状況", "インターネット接続を診断"], key=2,
         why="本体と回線をつなぎ直し、PSNへのサインインを確かめます。",
         say="三つ目。本体を再起動して、設定のネットワーク、接続状況から、インターネット接続を診断、を実行します。"),
    dict(title="サーバーが満員なら時間をおく", lines=["読み込み中に「サーバーステータス：満員」", "混雑時は数分おいて「再開」を押す", "メンテナンスは公式のお知らせで確認"], key=0,
         why="同じパッチで、満員の時はその表示が出るように変わりました。",
         say="四つ目。サーバーステータス、満員、と出る時は混雑です。数分おいて、もう一度、再開、を押してください。"),
]
OUTRO = "くわしい手順は概要欄のブログへ。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1216)
def _sky():
    yy = np.linspace(0, 1, H)[:, None]
    stops = [(0.0, (14, 13, 40)), (0.45, (44, 30, 72)), (0.72, (120, 58, 62)), (0.86, (196, 104, 52)), (1.0, (120, 60, 40))]
    a = np.zeros((H, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (yy >= p0) & (yy <= p1); f = np.clip((yy - p0) / (p1 - p0), 0, 1)
        for i in range(3): a[:, :, i] = np.where(m, c0[i] + (c1[i] - c0[i]) * f, a[:, :, i])
    a = np.repeat(a, W, axis=1) + rng.normal(0, 1.6, (H, W, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    glow = Image.new("L", (W, H), 0); g = ImageDraw.Draw(glow)
    for (cx, cy, r) in ((1530, 210, 96), (1700, 340, 40)): g.ellipse((cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(50)); im.paste(Image.new("RGB", (W, H), (255, 232, 200)), (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse((1530 - 96, 210 - 96, 1530 + 96, 210 + 96), fill=(244, 232, 210)); d.ellipse((1500, 170, 1540, 204), fill=(226, 212, 190)); d.ellipse((1560, 236, 1590, 262), fill=(228, 214, 192))
    d.ellipse((1700 - 40, 340 - 40, 1700 + 40, 340 + 40), fill=(226, 190, 160))
    return im
SKY = _sky()
STARS = [(rng.uniform(0, W), rng.uniform(0, 560), rng.uniform(1, 2.6), rng.uniform(0, 6.28)) for _ in range(120)]
SPECK = [(rng.uniform(0, W), rng.uniform(420, 930), rng.uniform(60, 190), rng.uniform(1.2, 3.2), rng.uniform(0, 6.28)) for _ in range(60)]
def _dune(seed, base, amp, col):
    r = np.random.default_rng(seed); xs = np.arange(0, W * 2 + 8, 8)
    y = base + amp * (np.sin(xs / 310 + r.uniform(0, 6)) * 0.6 + np.sin(xs / 127 + r.uniform(0, 6)) * 0.3 + np.sin(xs / 61 + r.uniform(0, 6)) * 0.1)
    im = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, H)] + list(zip(xs.tolist(), y.tolist())) + [(W * 2, H)], fill=col + (255,))
    return im
DUNES = [(_dune(1, 700, 46, (74, 38, 48)), 10), (_dune(2, 780, 60, (40, 24, 40)), 24), (_dune(3, 870, 50, (18, 13, 26)), 46)]
def _glass(w, h, a=200):
    return Image.new("RGBA", (w, h), GLASS + (a,))

def backdrop(tg):
    im = SKY.copy(); d = ImageDraw.Draw(im)
    for (x, y, r, ph) in STARS:
        b = 0.35 + 0.65 * math.sin(tg * 1.7 + ph) ** 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * b) for c in (240, 236, 255)))
    for layer, sp in DUNES:
        off = int(tg * sp) % W
        im.paste(layer.crop((off, 0, off + W, H)), (0, 0), layer.crop((off, 0, off + W, H)))
    d = ImageDraw.Draw(im)
    for (x, y, sp, r, ph) in SPECK:
        xx = (x + tg * sp) % W; yy = y + 14 * math.sin(tg * 1.3 + ph)
        d.ellipse((xx - r * 2.4, yy - r * 0.6, xx + r * 2.4, yy + r * 0.6), fill=(232, 150, 70))
    return im

def band(im, d, tg, fixed):
    im.paste(_glass(W, 160, 232), (0, 920), _glass(W, 160, 232)); d.rectangle((0, 920, W, 924), fill=TEAL if fixed else AMBER)
    bl = 0.5 + 0.5 * math.sin(tg * 5)
    cx, cy = 96, 1000
    if fixed:
        d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), outline=TEAL, width=6); check(d, cx, cy, 34, 1, TEAL, 8)
    else:
        col = tuple(int(AMBER[i] * (0.55 + 0.45 * bl)) for i in range(3))
        d.polygon([(cx, cy - 50), (cx - 54, cy + 40), (cx + 54, cy + 40)], outline=col, width=7)
        d.text((cx, cy + 8), "!", font=mono(60), fill=col, anchor="mm")
    d.text((180, 962), "PS5  ｜  Dune: Awakening  ｜  サーバーに入れない", font=md(30), fill=DIM, anchor="lm")
    d.text((180, 1020), ERR, font=mono(66), fill=TEAL if fixed else AMBER, anchor="lm")
    d.text((W - 60, 962), "公式修正パッチ", font=md(30), fill=DIM, anchor="rm")
    d.text((W - 60, 1020), "1.000.027", font=mono(60), fill=SAND, anchor="rm")

RX, RY0, RY1 = 150, 170, 800
def route(d, idx, p, tg, done_all=False):
    d.line([(RX, RY0), (RX, RY1)], fill=(110, 96, 110), width=6)
    frac = 1.0 if done_all else (idx + ease(p * 1.0)) / 4 * (3 / 3)
    ny = lambda k: RY0 + (RY1 - RY0) * k / 3
    ymark = RY0 + (RY1 - RY0) * min(1.0, (idx + (0 if done_all else 0)) / 3) if not done_all else RY1
    d.line([(RX, RY0), (RX, ymark)], fill=TEAL, width=6)
    for k in range(4):
        y = ny(k); done = k < idx or done_all; cur = k == idx and not done_all
        if cur:
            pu = 0.5 + 0.5 * math.sin(tg * 4); r = 52 + 10 * pu
            d.ellipse((RX - r, y - r, RX + r, y + r), outline=tuple(int(c * (0.5 + 0.5 * pu)) for c in AMBER), width=5)
        d.ellipse((RX - 40, y - 40, RX + 40, y + 40), fill=(30, 60, 58) if done else ((70, 44, 20) if cur else (34, 30, 48)), outline=TEAL if done else (AMBER if cur else (110, 96, 110)), width=5)
        if done: check(d, RX, y, 30, 1.0 if (k < idx - 1 or done_all) else ease((p * 6)), TEAL, 7)
        else: d.text((RX, y - 3), str(k + 1), font=bk(44), fill=SAND if cur else DIM, anchor="mm")

CX0, CY0, CX1, CY1 = 290, 90, 1840, 870
def card(im, tg):
    g = _glass(CX1 - CX0, CY1 - CY0, 196); im.paste(g, (CX0, CY0), g)
    d = ImageDraw.Draw(im); d.rectangle((CX0, CY0, CX1, CY1), outline=(120, 104, 110), width=2); d.rectangle((CX0, CY0, CX0 + 10, CY1), fill=AMBER)
    return d

def zoom_text(d, xy, text, ff, size, maxw, p, col):
    if p <= 0: return 0
    base = fit(text, ff, size, maxw).size
    s = int(base * (1.0 + 0.32 * (1 - ease(p))))
    c = tuple(int(GLASS[i] + (col[i] - GLASS[i]) * ease(p)) for i in range(3))
    d.text(xy, text, font=ff(s), fill=c, anchor="lm"); return tl(text, ff(base))

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); d = card(im, tg)
        sl = int((1 - ease(t / 0.45)) * 60) if i else 0
        d.text((CX0 + 60 + sl, CY0 + 70), f"対処 {i + 1} / 4", font=bd(40), fill=AMBER, anchor="lm")
        d.text((CX0 + 60 + sl, CY0 + 170), s["title"], font=fit(s["title"], bk, 84, CX1 - CX0 - 120), fill=SAND, anchor="lm")
        d.rectangle((CX0 + 60, CY0 + 240, CX0 + 60 + (CX1 - CX0 - 120) * ease(t / 0.8), CY0 + 244), fill=(120, 104, 110))
        n = len(s["lines"]); span = max(2.0, dur - 3.0)
        for j, ln in enumerate(s["lines"]):
            t0 = (0.5 if i else 0.0) + j * span / n * 0.85
            p = (t - t0) / 0.5 if (i or j) else 1.0
            y = CY0 + 330 + j * 118
            if p <= 0: continue
            d.text((CX0 + 84, y), "›", font=bk(54), fill=tuple(int(c * ease(p)) for c in AMBER), anchor="mm")
            key = j == s["key"]
            wtx = zoom_text(d, (CX0 + 130, y), ln, bk if key else bd, 58 if key else 52, CX1 - CX0 - 220, p, (255, 244, 220) if key else SAND)
            if key and p >= 1:
                pu = 0.5 + 0.5 * math.sin(tg * 4.2); g = 8 + 6 * pu
                d.rounded_rectangle((CX0 + 112 - g, y - 50 - g, CX0 + 148 + wtx + g, y + 50 + g), 14, outline=tuple(int(AMBER[k] * (0.6 + 0.4 * pu)) for k in range(3)), width=5)
        pw = ease((t - ((0.5 if i else 0.0) + span * 0.9)) / 0.7)
        if pw > 0:
            fw, wl = wrap("なぜ効く？ " + s["why"], md, 38, CX1 - CX0 - 130, lines=2, cjk=True)
            for j, ln in enumerate(wl):
                d.text((CX0 + 60, CY1 - 96 + j * 50), ln, font=fw, fill=tuple(int(GLASS[k] + (TEAL[k] - GLASS[k]) * pw) for k in range(3)), anchor="lm")
        route(d, i, t / dur, tg); band(im, d, tg, False)
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); d = card(im, tg)
    d.text((CX0 + 60, CY0 + 80), "まとめ", font=bd(40), fill=TEAL, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.35) / 0.4)
        if p <= 0: continue
        y = CY0 + 190 + k * 112
        d.text((CX0 + 150, y), s["title"], font=fit(s["title"], bk, 58, 1280), fill=tuple(int(GLASS[i] + (SAND[i] - GLASS[i]) * p) for i in range(3)), anchor="lm")
        check(d, CX0 + 96, y, 34, ease((t - 0.5 - k * 0.35) / 0.4), TEAL, 8)
    p = ease((t - 1.8) / 0.6)
    if p > 0:
        d.text((CX0 + 60, CY1 - 120), "何番で直ったか、コメントで教えてください", font=bk(52), fill=tuple(int(GLASS[i] + (AMBER[i] - GLASS[i]) * p) for i in range(3)), anchor="lm")
        d.text((CX0 + 60, CY1 - 54), "くわしい手順は概要欄のブログへ", font=md(36), fill=tuple(int(GLASS[i] + (SAND[i] - GLASS[i]) * p) for i in range(3)), anchor="lm")
    route(d, 4, 1, tg, True); band(im, d, tg, t > 0.6)
    return im

def bed_desert(tt):
    drone = np.sin(2 * np.pi * 73.42 * tt) * 0.5 + np.sin(2 * np.pi * 110.0 * tt) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 7))
    bar = 3.0; ph = tt % bar; drum = np.zeros_like(tt)
    for hit, g, f0 in ((0.0, 1.0, 62), (0.75, 0.35, 150), (1.5, 0.7, 62), (2.25, 0.35, 150), (2.625, 0.3, 150)):
        o = np.maximum(ph - hit, 0); m = ph >= hit
        drum += m * np.sin(2 * np.pi * (f0 + 30 * np.exp(-o * 20)) * o) * np.exp(-o * 9) * g
    notes = (293.66, 311.13, 369.99, 392.0, 369.99, 311.13, 293.66, 220.0)   # D phrygian-dominant colour
    st = 1.5; idx = (tt // st).astype(int) % len(notes); on = tt % st; f = np.array(notes)[idx]
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt)
    reed = (np.sin(2 * np.pi * f * vib * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * vib * tt) + 0.15 * np.sin(2 * np.pi * f * 3 * vib * tt)) * np.minimum(1, on / 0.18) * np.exp(-on * 0.9)
    return drone * 0.45 + drum * 0.6 + reed * 0.2

if __name__ == "__main__":
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_desert, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
