"""Blueprint drawing theme (Switch 2: 「ゲームカードが読み込めませんでした」 game card read error). Japanese.
Usage: blueprint_make.py [frames|voice]
Look: a technical drawing sheet. Cobalt blueprint paper with a white grid that drifts very slowly, dimension lines,
a compass rose that turns in the corner and small registration crosses. Everything is white LINE ART: an invented,
blank game card (rounded rectangle, a row of contact pins, no label) and a plain slot. Yellow marker ONLY for the
thing to do, orange-red ONLY for the error tag, mint for finished. Noto Sans CJK text, Anonymous Pro for numerals.
No logos, characters, console art or real UI.
Layout: TOP a full-width title block (like the corner block of a drawing) with the exact error message for the whole
video. LEFT a drawing area where the line-art card ACTS OUT each fix (lifts out and clicks back in, receives an
update, is wiped by a cloth, is swapped with a second card). RIGHT the fix number, title and the steps as rows that
slide up one by one; the key row is marked in yellow and pulses. BOTTOM four slot notches that fill as fixes finish.
Motion: drifting grid, turning compass, card animation per fix, rows sliding up, marker swipe on the key row, pulsing
key row, ticks drawing themselves.
Music: light sine plucks in A major over a soft pad, with a slow sub. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "switch2_game_card_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
AP = GF + "/anonymouspro/AnonymousPro-Bold.ttf"
def ap(s): return font(AP, s)
def nk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def nb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def nm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
BP0 = (18, 62, 150); BP1 = (10, 40, 110); WHITE = (240, 246, 255); FAINT = (120, 160, 230); YEL = (255, 222, 60)
RED = (255, 112, 67); MINT = (120, 240, 190); INK = (8, 28, 80); GOLD = (255, 200, 90)
MSG = "ゲームカードが読み込めませんでした"
VOICE, SPEED = "jf_alpha", 1.28

STEPS = [
    dict(short="抜いて再起動", title="カードを抜いて、本体を再起動", tl2=["カードを抜いて、", "本体を再起動"], key=3, span=(0.22, 0.80),
         rows=["HOMEメニューでカードを抜く", "電源ボタンを3秒長押し", "電源オプション", "再起動", "カチッと鳴るまで差し直す"],
         why="いちばん手軽で、任天堂の手順でも最初の確認です",
         say="スイッチツーで、ゲームカードが読み込めませんでした、と出たら。ホームメニューに戻って、カードを抜きます。"
             "電源ボタンを三秒長押しして、電源オプションから、再起動。起動したら、カチッと音がするまで、まっすぐ差し直してください。"),
    dict(short="本体とソフトを更新", title="本体とソフトを最新に更新", key=2, span=(0.12, 0.72),
         rows=["設定 › 本体", "本体の更新", "ソフトに合わせて ＋ボタン", "ソフトの更新 › インターネットで更新"],
         why="本体の更新とソフトの更新は、別々に確認します",
         say="つぎは更新です。設定から、本体、本体の更新、と進みます。ソフトのほうは、アイコンに合わせてプラスボタンを押し、"
             "ソフトの更新、インターネットで更新、を選びます。本体とソフトは、別々に確認するのがポイントです。"),
    dict(short="端子を乾いた布で拭く", title="カードの端子を、乾いた布で拭く", tl2=["カードの端子を、", "乾いた布で拭く"], key=1, span=(0.14, 0.70),
         rows=["カードを抜く", "金色の端子を、乾いたやわらかい布で拭く", "水・アルコールなど液体は使わない", "差し直して確認"],
         why="1枚だけ読めない時に、任天堂が案内している方法です",
         say="みっつめ。カードを抜いて、裏にある金色の端子を、乾いたやわらかい布でそっと拭きます。"
             "水やアルコールなど、液体は使わないでください。拭いたら、もう一度差し直して確かめます。"),
    dict(short="別のカードで切り分け", title="別のカードで、原因を切り分ける", tl2=["別のカードで、", "原因を切り分ける"], key=0, span=(0.10, 0.62),
         rows=["別のゲームカードを差してみる", "どれも読めない → 本体の修理へ", "1枚だけ読めない → カード側の問題"],
         why="直らない時は、任天堂の修理受付に相談します",
         say="最後は切り分けです。別のゲームカードがあれば、差してみてください。どのカードも読めないなら本体、"
             "一枚だけ読めないなら、そのカードに原因があります。直らない時は、任天堂の修理受付に相談しましょう。"),
]
OUTRO = "よっつとも、任天堂のサポートが案内している確認です。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1230)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

def _base():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    q = np.clip(0.15 + 0.85 * ((x - 0.4) ** 2 + (y - 0.45) ** 2) * 1.6, 0, 1)[..., None]
    arr = np.array(BP0, float) + (np.array(BP1, float) - np.array(BP0, float)) * q + rng.normal(0, 1.4, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()

def backdrop(tg):
    im = BASE.copy(); d = ImageDraw.Draw(im, "RGBA")
    ox = (tg * 6) % 60; oy = (tg * 3.5) % 60
    for k in range(-1, W // 60 + 2):
        x = k * 60 + ox; d.line((x, 0, x, H), fill=(170, 200, 255, 46 if (k % 4) else 80), width=1)
    for k in range(-1, H // 60 + 2):
        y = k * 60 + oy; d.line((0, y, W, y), fill=(170, 200, 255, 46 if (k % 4) else 80), width=1)
    # compass rose, bottom right
    cx, cy, r = 752, 282, 42; a = tg * 0.35
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(200, 220, 255, 120), width=2)
    for j in range(8):
        aa = a + j * math.pi / 4; rr = r + (16 if j % 2 == 0 else 6)
        d.line((cx + (r - 14) * math.cos(aa), cy + (r - 14) * math.sin(aa), cx + rr * math.cos(aa), cy + rr * math.sin(aa)), fill=(200, 220, 255, 150), width=2)
    d.line((cx, cy, cx + (r - 8) * math.cos(-a * 1.6), cy + (r - 8) * math.sin(-a * 1.6)), fill=YEL + (200,), width=3)
    # registration crosses
    for x, y in ((40, 200), (40, 900), (1880, 200), (860, 900)):
        d.line((x - 12, y, x + 12, y), fill=(200, 220, 255, 150), width=2); d.line((x, y - 12, x, y + 12), fill=(200, 220, 255, 150), width=2)
    return im, d

# ---------- title block with the error (top) ----------
def titleblock(d, tg):
    d.rectangle((50, 36, W - 50, 166), fill=INK + (200,), outline=WHITE + (255,), width=3)
    d.line((330, 36, 330, 166), fill=WHITE + (255,), width=3)
    g = 0.5 + 0.5 * math.sin(tg * 2.8)
    d.rounded_rectangle((76, 60, 304, 142), 10, fill=mix((190, 70, 40), RED, g) + (255,))
    d.text((190, 99), "Switch 2", font=nk(44), fill=INK, anchor="mm")
    d.text((366, 99), "「" + MSG + "」", font=fit("「" + MSG + "」", nk, 68, W - 50 - 366 - 240), fill=WHITE, anchor="lm")
    d.text((W - 76, 82), "エラーの", font=nb(26), fill=FAINT, anchor="rm"); d.text((W - 76, 122), "直し方 4つ", font=nb(34), fill=YEL, anchor="rm")

# ---------- progress notches (bottom) ----------
def notches(d, idx, t, tg, final=False):
    x0, x1, y = 60, 1660, 986; n = 4; gap = 22; w = (x1 - x0 - gap * (n - 1)) / n
    for k, s in enumerate(STEPS):
        xa = x0 + k * (w + gap); cur = (k == idx) and not final; done = k < idx or final
        pd = (ease(t / 0.7) if (k == idx - 1 or (final and k == 3)) else 1.0) if done else 0.0
        d.rounded_rectangle((xa, y - 44, xa + w, y + 44), 10, fill=(INK + (210,)), outline=(YEL if cur else MINT if done else FAINT) + (255,), width=4 if cur else 2)
        d.text((xa + 44, y - 2), str(k + 1), font=ap(46), fill=YEL if cur else (MINT if done else FAINT), anchor="mm")
        d.text((xa + 84, y - 2), s["short"], font=fit(s["short"], nb, 32, w - 150), fill=WHITE if cur else (MINT if done else FAINT), anchor="lm")
        if done: check(d, xa + w - 40, y, 34, pd, MINT, 7)

# ---------- line-art pieces ----------
def card_shape(d, cx, cy, s=1.0, ang=0.0, col=WHITE, pins=True, tag=None, w=5):
    """Blank game card: rounded rect 200x250 with a notch line and contact pins."""
    cw, ch = 200 * s, 250 * s
    def R(px, py):
        ca, sa = math.cos(ang), math.sin(ang); return (cx + px * ca - py * sa, cy + px * sa + py * ca)
    pts = [(-cw / 2 + 18 * s, -ch / 2), (cw / 2 - 18 * s, -ch / 2), (cw / 2, -ch / 2 + 18 * s), (cw / 2, ch / 2), (-cw / 2, ch / 2), (-cw / 2, -ch / 2 + 18 * s)]
    P = [R(*p) for p in pts]; d.line(P + [P[0]], fill=col + (255,), width=w, joint="curve")
    d.line([R(-cw / 2 + 24 * s, -ch / 2 + 40 * s), R(cw / 2 - 24 * s, -ch / 2 + 40 * s)], fill=col + (150,), width=3)
    if pins:
        for j in range(8):
            px = -cw / 2 + 26 * s + j * (cw - 52 * s) / 7
            d.line([R(px, ch / 2 - 60 * s), R(px, ch / 2 - 14 * s)], fill=GOLD + (255,), width=max(4, int(9 * s)))
    if tag:
        d.text(R(0, -10 * s), tag, font=ap(int(80 * s)), fill=col + (255,), anchor="mm")

def slot(d, cx, y, col=WHITE):
    d.line((cx - 330, y, cx - 130, y), fill=col + (255,), width=6); d.line((cx + 130, y, cx + 330, y), fill=col + (255,), width=6)
    d.line((cx - 130, y, cx - 130, y + 40), fill=col + (255,), width=6); d.line((cx + 130, y, cx + 130, y + 40), fill=col + (255,), width=6)
    d.rounded_rectangle((cx - 330, y, cx + 330, y + 170), 24, outline=col + (140,), width=3)
    d.text((cx + 310, y + 140), "本体", font=nb(26), fill=FAINT, anchor="rm")

DX, DY = 440, 560   # centre of the drawing area
def caption(d, txt, col=WHITE, y=868):
    d.text((DX, y), txt, font=fit(txt, nb, 40, 720), fill=col, anchor="mm")

def act0(d, t, D, tg):
    p = t / D; slot(d, DX, 640)
    if p < 0.30: lift = ease(p / 0.22) * 250; cap = "① HOMEメニューで抜く"
    elif p < 0.72: lift = 250; cap = "② 電源オプション › 再起動"
    else: lift = 250 * (1 - back(min(1, (p - 0.72) / 0.10))); cap = "③ カチッと鳴るまで差す"
    card_shape(d, DX, 600 - lift, 1.0)
    if 0.30 <= p < 0.72:
        a = tg * 3.0; r = 70; cx, cy = DX + 230, 420
        d.arc((cx - r, cy - r, cx + r, cy + r), math.degrees(a), math.degrees(a) + 280, fill=YEL + (255,), width=8)
        ex, ey = cx + r * math.cos(a + math.radians(280)), cy + r * math.sin(a + math.radians(280))
        d.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=YEL + (255,))
    if p >= 0.80:
        q = ease((p - 0.80) / 0.05); d.text((DX + 250, 560), "カチッ", font=nk(54), fill=YEL + (int(255 * q),), anchor="mm")
        for j in (-1, 0, 1): d.line((DX + 150, 600 + j * 26, DX + 180, 600 + j * 36), fill=YEL + (int(255 * q),), width=5)
    caption(d, cap, YEL)

def act1(d, t, D, tg):
    p = t / D; two = p > 0.45
    for k, (nm_, cx) in enumerate((("本体", DX - 190), ("ソフト", DX + 190))):
        on = (k == 0 and not two) or (k == 1 and two); col = WHITE if on else FAINT
        d.rounded_rectangle((cx - 150, 400, cx + 150, 700), 22, outline=col + (255,), width=5 if on else 3)
        d.text((cx, 440), nm_, font=nb(40), fill=col, anchor="mm")
        q = min(1, p / 0.40) if k == 0 else max(0, min(1, (p - 0.50) / 0.38))
        d.rounded_rectangle((cx - 110, 610, cx + 110, 640), 8, outline=col + (255,), width=3)
        if q > 0: d.rounded_rectangle((cx - 106, 614, cx - 106 + 212 * q, 636), 6, fill=(MINT if q >= 1 else YEL) + (255,))
        ay = 500 + (12 * math.sin(tg * 5) if on and q < 1 else 0)
        if q >= 1: check(d, cx, 540, 70, 1, MINT, 10)
        else:
            d.line((cx, ay - 40, cx, ay + 40), fill=col + (255,), width=8); d.line((cx - 30, ay + 12, cx, ay + 42, cx + 30, ay + 12), fill=col + (255,), width=8)
    caption(d, "本体 と ソフト、2か所を更新", YEL)

def act2(d, t, D, tg):
    p = t / D
    card_shape(d, DX - 60, 560, 1.5)
    if 0.16 < p < 0.62:
        sx = DX - 60 + 110 * math.sin(tg * 5.0); y = 678
        d.rounded_rectangle((sx - 80, y - 46, sx + 80, y + 46), 16, fill=(240, 246, 255, 60), outline=YEL + (255,), width=5)
        for j in range(-2, 3): d.line((sx + j * 28 - 16, y + 30, sx + j * 28 + 16, y - 30), fill=YEL + (170,), width=3)
        d.text((sx, y - 78), "乾いた布", font=nb(34), fill=YEL, anchor="mm")
    if p >= 0.50:
        q = back(min(1, (p - 0.50) / 0.08)); cx, cy, r = DX + 270, 470, int(78 * q)
        if r > 6:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (255,), width=8)
            d.polygon([(cx, cy - 40 * q), (cx - 26 * q, cy + 10 * q), (cx, cy + 36 * q), (cx + 26 * q, cy + 10 * q)], outline=WHITE + (255,))
            d.line((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), fill=RED + (255,), width=8)
            d.text((cx, cy + 112), "液体は ×", font=nk(40), fill=RED, anchor="mm")
    caption(d, "金色の端子を、そっと拭く", YEL)

def act3(d, t, D, tg):
    p = t / D; slot(d, DX, 660)
    ph = (tg * 0.45) % 2; a_in = ph < 1; q = ease(min(1, (ph % 1) / 0.35))
    ya = 620 - 230 * ((1 - q) if a_in else q); yb = 620 - 230 * (q if a_in else (1 - q))
    card_shape(d, DX - 120, ya - 20 if not a_in else ya, 0.82, 0, WHITE, True, "A")
    card_shape(d, DX + 120, yb - 20 if a_in else yb, 0.82, 0, YEL, True, "B")
    caption(d, "別のカードと入れ替えて確認", YEL)
ACTS = [act0, act1, act2, act3]

# ---------- right column ----------
RX0, RX1 = 900, 1860
def step_drawer(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg); titleblock(d, tg); notches(d, i, t, tg)
        d.rounded_rectangle((60, 210, 820, 906), 6, outline=(200, 220, 255, 110), width=2)
        d.text((80, 236), f"図{i + 1}", font=nb(28), fill=FAINT, anchor="lm")
        ACTS[i](d, t, D, tg)
        p = 1.0 if first else ease(t / 0.4)
        d.text((RX0, 290), f"{i + 1}", font=ap(190), fill=YEL + (int(255 * p),), anchor="lm")
        lines = s.get("tl2", [s["title"]]); f = fit(max(lines, key=len), nk, 62, RX1 - RX0 - 150)
        for j, l in enumerate(lines):
            d.text((RX0 + 140 + int(40 * (1 - p)), 290 + (j - (len(lines) - 1) / 2) * 76), l, font=f, fill=WHITE + (int(255 * p),), anchor="lm")
        d.line((RX0, 392, RX1, 392), fill=WHITE + (int(200 * p),), width=3)
        a, b = s["span"]; rh = 80 if n >= 5 else 98; y0 = 420
        for k, c in enumerate(s["rows"]):
            tk = (b * D * k / max(1, n - 1)) if first else a * D + (b - a) * D * k / max(1, n - 1)
            q = 1.0 if (first and k == 0) else (ease(min(1, (t - tk) / 0.4)) if t >= tk else 0)
            if q <= 0: continue
            key = k == s["key"]; y = y0 + k * rh + int(46 * (1 - q)); al = int(255 * q)
            fz = fit(c, nk if key else nb, 46, RX1 - RX0 - 110); tw = tl(c, fz)
            if key:
                sw = ease(min(1, (t - tk - 0.25) / 0.45)); g = 0.5 + 0.5 * math.sin(tg * 4.4)
                if sw > 0:
                    d.rounded_rectangle((RX0 + 70, y + 6, RX0 + 70 + (tw + 44) * sw, y + rh - 14), 8, fill=YEL + (255,))
                    d.rounded_rectangle((RX0 + 62, y - 2, RX0 + 78 + (tw + 44) * sw, y + rh - 6), 12, outline=YEL + (int(50 + 150 * g),), width=3)
                d.text((RX0 + 92, y + rh / 2 - 6), c, font=fz, fill=(INK if sw > 0.6 else WHITE) + (al,), anchor="lm")
            else:
                d.text((RX0 + 92, y + rh / 2 - 6), c, font=fz, fill=WHITE + (al,), anchor="lm")
            d.rounded_rectangle((RX0, y + 14, RX0 + 52, y + rh - 22), 6, outline=(YEL if key else WHITE) + (al,), width=3)
            d.text((RX0 + 26, y + rh / 2 - 6), str(k + 1), font=ap(34), fill=(YEL if key else WHITE) + (al,), anchor="mm")
        q = ease((t - D * min(0.9, b + 0.08)) / 0.5)
        if q > 0:
            y = 868
            d.rounded_rectangle((RX0, y - 38, RX0 + 150, y + 38), 8, fill=MINT + (int(255 * q),))
            d.text((RX0 + 75, y - 3), "メモ", font=nk(38), fill=INK + (int(255 * q),), anchor="mm")
            d.text((RX0 + 172 + int(24 * (1 - q)), y - 2), s["why"], font=fit(s["why"], nb, 38, RX1 - RX0 - 180), fill=WHITE + (int(255 * q),), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); titleblock(d, tg); notches(d, 4, t, tg, True)
    d.text((W / 2, 330), "何番で直りましたか？", font=nk(110), fill=WHITE, anchor="mm")
    d.text((W / 2, 450), "4つとも、任天堂サポートが案内している確認です", font=nb(44), fill=FAINT, anchor="mm")
    hot = int(t / 0.7) % 4
    for k in range(4):
        q = back(min(1, max(0, (t - 0.2 - k * 0.15) / 0.4)))
        if q <= 0: continue
        cx = W / 2 - 480 + k * 320; cy = 660 + int(60 * (1 - q))
        card_shape(d, cx, cy, 0.9, 0.05 * math.sin(tg * 2 + k), YEL if k == hot else WHITE, True, str(k + 1), 7 if k == hot else 5)
    d.text((W / 2, 880), "コメントで教えてください", font=nb(50), fill=MINT, anchor="mm")
    return im

def bed_plucks(tt):
    roots = np.array((220.0, 164.81, 185.0, 146.83))   # A, E, F#m, D
    thirds = np.array((277.18, 207.65, 220.0, 185.0)); fifths = np.array((329.63, 246.94, 277.18, 220.0))
    bar = 3.2; idx = (tt // bar).astype(int) % 4; st = 0.4; k = (tt // st).astype(int) % 8; on = tt % st
    pat = np.stack([roots * 2, fifths * 2, thirds * 2, fifths * 2, roots * 4, fifths * 2, thirds * 2, fifths])[k, idx]
    pl = (np.sin(2 * np.pi * pat * tt) + 0.2 * np.sin(2 * np.pi * pat * 2 * tt)) * np.exp(-on * 6.5) * np.minimum(1, on / 0.008)
    pad = np.sin(2 * np.pi * thirds[idx] * tt) * 0.5 + np.sin(2 * np.pi * fifths[idx] * 1.003 * tt) * 0.5
    sub = np.sin(2 * np.pi * roots[idx] / 2 * tt) * (0.6 + 0.4 * np.sin(np.pi * (tt % bar) / bar))
    return pl * 0.6 + pad * 0.2 + sub * 0.35

def thumb(path):
    im, d = backdrop(4.0); card_shape(d, 1500, 600, 2.2, 0.12)
    d.text((80, 330), "ゲームカードが", font=nk(170), fill=WHITE, anchor="lm"); d.text((80, 540), "読み込めません", font=nk(170), fill=WHITE, anchor="lm")
    d.text((80, 800), "直し方4つ", font=nk(190), fill=YEL, anchor="lm")
    d.rounded_rectangle((80, 80, 420, 180), 16, fill=WHITE); d.text((250, 126), "Switch 2", font=nk(64), fill=INK, anchor="mm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 55
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 14), ("a2", step_drawer(0), 6.0, 14), ("b", step_drawer(0), 12.5, 14), ("c", step_drawer(1), 10.0, 13), ("d", step_drawer(2), 9.0, 12), ("e", step_drawer(3), 11.0, 13), ("f", outro, 3.0, 6)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.25) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_plucks, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
