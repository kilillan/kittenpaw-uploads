"""Storage platter theme (PS5 エラー CE-108262-9: システムソフトウェアまたはアプリケーションデータの読み取り中にエラーが発生しました). Japanese.
Usage: platter_make.py [frames|voice]
Look: the inside of a storage device. Graphite black with a faint blue cast; a huge data platter turns slowly at the
lower right, its rings made of short data dashes, one sector glowing coral where the "read error" sits, and a thin
read arm that sweeps back and forth over it. Small square data blocks drift upward. White text, electric blue ONLY for
the item to act on, coral ONLY for the error, mint for finished. Archivo Black numerals and code, Noto Sans CJK text.
Layout: CHECKLIST THAT FILLS IN down the left (four rows, the current one lit, finished ones ticked); to its right a
tall card with the step title and the menu path as a LADDER of rungs that slide in one under the other, each indented
a little more. The error code lives on a label at the BOTTOM LEFT with the exact message running along the bottom.
Motion: turning platter, sweeping read arm, drifting blocks, rungs sliding in from the right, checkmark ticks drawing
themselves, key rung pulsing, a slow diagonal drift of the whole platter.
Music: soft pulsing synth eighth notes in D minor with a round sub and a slow filter swell. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ps5_ce108262_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
AB = GF + "/archivoblack/ArchivoBlack-Regular.ttf"
def ab(s): return font(AB, s)
def nk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def nb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def nm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
BG0 = (13, 15, 22); BG1 = (24, 29, 44); WHITE = (244, 247, 252); DIM = (138, 150, 176); LINE = (58, 68, 96)
BLUE = (64, 156, 255); CORAL = (255, 110, 96); MINT = (96, 226, 176); CARD = (20, 24, 38)
CODE = "CE-108262-9"
MSG = "システムソフトウェアまたはアプリケーションデータの読み取り中にエラーが発生しました。"
VOICE, SPEED = "jf_alpha", 1.28

STEPS = [
    dict(short="本体をアップデート", title="本体を最新にアップデート", key=4, span=(0.30, 0.66),
         path=["設定", "システム", "システムソフトウェア", "システムソフトウェアアップデートと設定", "システムソフトウェアをアップデート"],
         why="読み取りの不具合が、更新で直ることがあります",
         say="ピーエスファイブで、シーイー、イチゼロハチニーロクニー、のキュー、が出たら。まず、本体を最新にします。"
             "設定から、システム、システムソフトウェア、と進み、アップデート。読み取りの不具合が、更新で直ることがあるためです。"),
    dict(short="ゲームを入れ直す", title="そのゲームを削除して入れ直す", key=2, span=(0.30, 0.62),
         path=["設定", "ストレージ", "エラーが出るゲームを削除", "もう一度インストール"],
         why="壊れたアプリのデータを、新しく入れ替えます",
         say="決まったゲームを起動した時だけ出るなら、そのゲームを入れ直します。設定の、ストレージから削除して、"
             "もう一度インストール。壊れたデータを、新しく入れ替えるわけです。"),
    dict(short="データベースを再構築", title="セーフモードでデータベースを再構築", key=4, span=(0.14, 0.72),
         path=["電源を切る", "電源ボタンを長押し、2回目の「ピッ」で離す", "コントローラーをUSBでつなぎ、PSボタン", "キャッシュの消去とデータベースの再構築", "データベースを再構築"],
         why="本体の中のデータの並びを、整理し直す作業です",
         say="みっつめは、セーフモード。電源を切って、電源ボタンを長押しします。二回目の、ピッという音で指を離してください。"
             "コントローラーをケーブルでつなぎ、データベースを再構築、を選びます。データの並びを、整理し直す作業です。"),
    dict(short="PS5を初期化（最後）", title="最後の手段：PS5を初期化", key=4, span=(0.42, 0.78),
         path=["先にバックアップを取る", "設定", "システム", "システムソフトウェア", "初期化 › PS5を初期化"],
         why="本体ストレージのデータは、すべて消えます",
         say="ここまでで直らない時の、最後の手段が初期化です。本体のデータは、すべて消えます。先にバックアップを取ってから、"
             "設定、システム、システムソフトウェア、初期化、と進みます。終わったら、ゲームを入れ直してください。"),
]
OUTRO = "よっつとも、ソニー公式の手順です。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1229)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

# ---------- platter (drawn once, rotated per frame) ----------
PR = 640
def _platter():
    S = 2; n = PR * 2 * S; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    d.ellipse((0, 0, n - 1, n - 1), fill=(22, 27, 42, 255), outline=(70, 84, 120, 255), width=3 * S)
    for k, r in enumerate(range(150, PR - 20, 34)):
        rr = r * S; segs = 10 + k * 3; off = rng.uniform(0, 360)
        for j in range(segs):
            a0 = off + j * 360 / segs; ln = rng.uniform(0.25, 0.8) * 360 / segs
            if rng.uniform() < 0.82:
                col = (74, 90, 134, 255) if rng.uniform() < 0.75 else (72, 132, 226, 255)
                d.arc((c - rr, c - rr, c + rr, c + rr), a0, a0 + ln, fill=col, width=5 * S)
    # the damaged sector
    for r in range(320, 520, 34):
        rr = r * S; d.arc((c - rr, c - rr, c + rr, c + rr), 200, 222, fill=CORAL + (255,), width=7 * S)
    d.ellipse((c - 110 * S, c - 110 * S, c + 110 * S, c + 110 * S), fill=(34, 42, 66, 255), outline=(96, 112, 156, 255), width=3 * S)
    d.ellipse((c - 34 * S, c - 34 * S, c + 34 * S, c + 34 * S), fill=BG0 + (255,))
    return im.resize((PR * 2, PR * 2), Image.LANCZOS)
PLAT = _platter()

def _base():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    q = np.clip(0.25 + 0.75 * (x * 0.6 + y * 0.4), 0, 1)[..., None]
    arr = np.array(BG0, float) + (np.array(BG1, float) - np.array(BG0, float)) * q + rng.normal(0, 1.1, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()
BLOCKS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(5, 13), rng.uniform(14, 40), rng.uniform(0, 6.28)) for _ in range(46)]

def backdrop(tg):
    im = BASE.copy()
    cx = 1560 + 26 * math.sin(tg * 0.10); cy = 760 + 20 * math.cos(tg * 0.08)
    p = PLAT.rotate(-tg * 7.0, Image.BICUBIC)
    im.paste(p, (int(cx - PR), int(cy - PR)), p)
    d = ImageDraw.Draw(im, "RGBA")
    # read arm: pivots off the upper right, sweeps over the platter
    px, py = 1900, 150; a = math.radians(118 + 13 * math.sin(tg * 0.55)); L = 720
    ex, ey = px + L * math.cos(a), py + L * math.sin(a)
    d.line((px, py, ex, ey), fill=(120, 136, 176, 255), width=14); d.line((px, py, ex, ey), fill=(40, 48, 74, 255), width=6)
    d.ellipse((px - 46, py - 46, px + 46, py + 46), fill=(44, 54, 84, 255), outline=(120, 136, 176, 255), width=4)
    g = 0.5 + 0.5 * math.sin(tg * 3.1)
    d.ellipse((ex - 20, ey - 20, ex + 20, ey + 20), fill=mix((120, 136, 176), CORAL, g) + (255,))
    for x, y, s, v, ph in BLOCKS:
        yy = (y - tg * v) % (H + 40) - 20; xx = x + 14 * math.sin(tg * 0.4 + ph); al = int(34 + 30 * math.sin(tg * 0.9 + ph))
        d.rectangle((xx, yy, xx + s, yy + s), fill=(120, 160, 230, max(8, al)))
    # dark veil so text reads over the platter
    veil = Image.new("L", (W, H), 0); ImageDraw.Draw(veil).rectangle((0, 0, 1100, H), fill=90)
    im.paste(BG0, (0, 0), veil.filter(ImageFilter.GaussianBlur(120)))
    return im

# ---------- error label (bottom) ----------
def label(im, tg):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 936, W, H), fill=(8, 9, 14, 236)); d.rectangle((0, 936, W, 940), fill=CORAL + (255,))
    f = ab(78); w = tl(CODE, f)
    d.text((50, 1004), CODE, font=f, fill=CORAL, anchor="lm")
    g = 0.5 + 0.5 * math.sin(tg * 2.6); d.ellipse((50 + w + 22, 992, 50 + w + 46, 1016), fill=mix((120, 50, 46), CORAL, g))
    x0 = 50 + w + 76
    d.text((x0, 980), "PS5のエラー", font=nb(28), fill=DIM, anchor="lm")
    d.text((x0, 1026), MSG, font=fit(MSG, nb, 36, W - x0 - 40), fill=WHITE, anchor="lm")

# ---------- checklist (left) ----------
LX0, LX1 = 50, 600
def checklist(im, idx, t, tg, final=False):
    d = ImageDraw.Draw(im, "RGBA")
    d.text((LX0, 84), "直し方", font=nk(46), fill=DIM, anchor="lm"); d.text((LX0 + 150, 86), "やさしい順に4つ", font=nm(30), fill=DIM, anchor="lm")
    for k, s in enumerate(STEPS):
        y = 150 + k * 186; cur = (k == idx) and not final; done = k < idx or final
        pd = 1.0 if (done and not (k == idx - 1 and not final)) else (ease(t / 0.7) if done else 0.0)
        if final: pd = 1.0 if k < 3 else ease(t / 0.7)
        fillc = (30, 44, 78, 240) if cur else CARD + (210,)
        d.rounded_rectangle((LX0, y, LX1, y + 160), 18, fill=fillc, outline=(BLUE if cur else LINE) + (255,), width=4 if cur else 2)
        if cur:
            g = 0.5 + 0.5 * math.sin(tg * 3.6); d.rounded_rectangle((LX0 - 7, y - 7, LX1 + 7, y + 167), 23, outline=BLUE + (int(40 + 120 * g),), width=3)
        cx, cy = LX0 + 66, y + 80
        d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), outline=(MINT if done else BLUE if cur else LINE) + (255,), width=5)
        if done: check(d, cx, cy, 44, pd, MINT, 9)
        else: d.text((cx, cy - 2), str(k + 1), font=ab(44), fill=WHITE if cur else DIM, anchor="mm")
        f, lines = wrap(s["short"], nb, 40, LX1 - LX0 - 150, 2, cjk=True)
        col = WHITE if cur else (mix(DIM, MINT, 0.5) if done else DIM)
        for j, l in enumerate(lines):
            d.text((LX0 + 128, cy - 2 + (j - (len(lines) - 1) / 2) * 50), l, font=f, fill=col, anchor="lm")

# ---------- step card with the ladder (right) ----------
CX0, CX1, CY0, CY1 = 650, 1870, 60, 900
def card(im):
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 26, fill=CARD + (176,), outline=LINE + (255,), width=2)
    return d

def step_drawer(i):
    s = STEPS[i]; n = len(s["path"])
    def draw(t, D, tg):
        first = i == 0
        im = backdrop(tg); checklist(im, i, t, tg); label(im, tg); d = card(im)
        p = 1.0 if first else ease(t / 0.4)
        d.text((CX0 + 50, CY0 + 92), str(i + 1), font=ab(130), fill=BLUE + (int(255 * p),), anchor="lm")
        f = fit(s["title"], nk, 68, CX1 - CX0 - 210)
        d.text((CX0 + 160 + int(40 * (1 - p)), CY0 + 88), s["title"], font=f, fill=WHITE + (int(255 * p),), anchor="lm")
        d.line((CX0 + 50, CY0 + 170, CX1 - 50, CY0 + 170), fill=LINE + (255,), width=2)
        a, b = s["span"]; rh = 104 if n >= 5 else 118; y0 = CY0 + 196
        for k, c in enumerate(s["path"]):
            tk = b * D * k / max(1, n - 1) if first else a * D + (b - a) * D * k / max(1, n - 1)
            q = 1.0 if (first and k == 0) else (back(min(1, (t - tk) / 0.45)) if t >= tk else 0)
            if q <= 0: continue
            key = k == s["key"]; ind = 46 * k; x = CX0 + 60 + ind + int(260 * (1 - q)); y = y0 + k * rh
            fz = fit(c, nk if key else nb, 52 if key else 48, CX1 - 60 - (CX0 + 60 + ind) - 110)
            w = tl(c, fz) + 96; al = int(255 * min(1, q))
            if key:
                g = 0.5 + 0.5 * math.sin(tg * 4.2)
                d.rounded_rectangle((x - 8, y - 8, x + w + 8, y + rh - 14), 20, outline=BLUE + (int(60 + 150 * g),), width=4)
                d.rounded_rectangle((x, y, x + w, y + rh - 22), 14, fill=BLUE + (al,))
                d.text((x + 76, y + (rh - 22) / 2 - 2), c, font=fz, fill=(8, 14, 30, al), anchor="lm")
                d.text((x + 38, y + (rh - 22) / 2 - 2), "▶", font=nb(30), fill=(8, 14, 30, al), anchor="mm")
            else:
                d.rounded_rectangle((x, y, x + w, y + rh - 22), 14, fill=(34, 42, 66, al), outline=LINE + (al,), width=2)
                d.text((x + 38, y + (rh - 22) / 2 - 3), str(k + 1), font=ab(30), fill=DIM + (al,), anchor="mm")
                d.text((x + 76, y + (rh - 22) / 2 - 2), c, font=fz, fill=WHITE + (al,), anchor="lm")
            if k < n - 1 and q > 0.9:
                d.line((CX0 + 60 + ind + 30, y + rh - 22, CX0 + 60 + ind + 30, y + rh - 4, CX0 + 60 + ind + 46, y + rh - 4), fill=DIM + (255,), width=3)
        q = ease((t - D * min(0.9, b + 0.06)) / 0.5)
        if q > 0:
            y = CY1 - 62; col = CORAL if i == 3 else MINT
            d.rounded_rectangle((CX0 + 50, y - 40, CX0 + 190, y + 40), 12, fill=col + (int(255 * q),))
            d.text((CX0 + 120, y - 3), "注意" if i == 3 else "なぜ？", font=nk(38), fill=(10, 14, 24, int(255 * q)), anchor="mm")
            d.text((CX0 + 216 + int(24 * (1 - q)), y - 2), s["why"], font=fit(s["why"], nb, 44, CX1 - CX0 - 280), fill=WHITE + (int(255 * q),), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im = backdrop(tg); checklist(im, 4, t, tg, True); label(im, tg); d = card(im)
    d.text(((CX0 + CX1) / 2, CY0 + 150), "何番で直りましたか？", font=nk(96), fill=WHITE, anchor="mm")
    d.text(((CX0 + CX1) / 2, CY0 + 260), "4つとも、ソニー公式サポートの手順です", font=nb(44), fill=DIM, anchor="mm")
    hot = int(t / 0.7) % 4
    for k in range(4):
        q = back(min(1, max(0, (t - 0.2 - k * 0.15) / 0.4)))
        if q <= 0: continue
        x = CX0 + 110 + k * 262; y = CY0 + 400 + int(60 * (1 - q)); on = k == hot
        d.rounded_rectangle((x, y, x + 220, y + 240), 24, fill=(BLUE if on else (34, 42, 66)) + (255,), outline=(WHITE if on else LINE) + (255,), width=4)
        d.text((x + 110, y + 112), str(k + 1), font=ab(150), fill=(8, 14, 30) if on else WHITE, anchor="mm")
    d.text(((CX0 + CX1) / 2, CY1 - 90), "コメントで教えてください", font=nb(52), fill=MINT, anchor="mm")
    return im

# ---------- music ----------
def bed_pulse(tt):
    roots = np.array((146.83, 116.54, 174.61, 130.81))  # D, Bb, F, C
    thirds = np.array((174.61, 146.83, 220.0, 164.81)); fifths = np.array((220.0, 174.61, 261.63, 196.0))
    bar = 3.6; idx = (tt // bar).astype(int) % 4; st = 0.225; k = (tt // st).astype(int) % 4; on = tt % st
    tones = np.stack([roots, fifths, thirds * 2, fifths])[k, idx]
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 14.4 - 1.2)
    pl = (np.sin(2 * np.pi * tones * tt) + 0.35 * sw * np.sin(2 * np.pi * tones * 2 * tt) + 0.15 * sw * np.sin(2 * np.pi * tones * 3 * tt)) * np.exp(-on * 9) * np.minimum(1, on / 0.006)
    sub = np.sin(2 * np.pi * roots[idx] / 2 * tt) * (0.7 + 0.3 * np.sin(np.pi * (tt % bar) / bar))
    pad = np.sin(2 * np.pi * thirds[idx] * tt) * 0.5 + np.sin(2 * np.pi * fifths[idx] * 1.002 * tt) * 0.5
    return pl * 0.55 + sub * 0.4 + pad * 0.16

def thumb(path):
    STATE["total"] = 55; im = backdrop(4.0).resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, 1280, 720), fill=(8, 9, 14, 120))
    d.rounded_rectangle((48, 44, 300, 124), 12, fill=WHITE); d.text((174, 82), "PS5", font=ab(60), fill=BG0, anchor="mm")
    d.text((44, 300), CODE, font=fit(CODE, ab, 200, 1190), fill=CORAL, anchor="lm", stroke_width=6, stroke_fill=BG0)
    d.text((44, 510), "直し方4つ", font=nk(170), fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=BG0)
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 55
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 14), ("b", step_drawer(0), 11.0, 14), ("c", step_drawer(1), 9.0, 11), ("d", step_drawer(2), 12.5, 15), ("e", step_drawer(3), 13.0, 14), ("f", outro, 3.0, 6)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.25) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_pulse, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
