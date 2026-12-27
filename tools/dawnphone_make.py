"""Paddock-at-dawn phone upgrade theme (ウマ娘 Android版: アップデートできない, 対応OS「Android 12以上」). Japanese.
Usage: dawnphone_make.py [frames]
Look: a warm peach to soft lavender sunrise with slow turning light rays and tiny rising sparkles. Deep plum ink,
ONE carrot-orange accent for the thing to tap, mint only for 'done'. Noto Sans CJK text, Montserrat numerals.
No logos, characters, horses, real UI or game art: the phone is an invented neutral outline.
Layout: TOP LEFT four small gate markers that fill as fixes finish. TOP RIGHT a two-tone pill with the problem text for
the whole video. CENTRE-LEFT a big phone whose screen acts out each fix. RIGHT a step card with three check rows.
Motion: odometer roll 11 to 12, key settings row zooms and pulses, tap ring, data dots travelling between devices,
letter lifting out of the phone, rows slide up, tick is drawn when the narration has passed the row, slow push-in.
Music: gentle marimba and pizzicato pattern in F major, 4/4, no drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "umamusume_android12_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", int(s))
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", int(s))
import glob
_MS = [p for p in glob.glob(f"{GF}/montserrat/*.ttf") if "Italic" not in p][0]
def mo(s): return font(_MS, int(s), 900)

W, H = 1920, 1080
PLUM = (62, 26, 74); PLUM2 = (120, 88, 134); PALE = (247, 238, 246); LINE = (226, 208, 226)
WHITE = (255, 255, 255); CARROT = (228, 94, 18); MINT = (26, 158, 122); CREAM = (255, 251, 247)
VOICE, SPEED = "jf_alpha", 1.26

STEPS = [
    dict(gate="確認", title=["Androidの", "バージョンを確認"], path=["設定", "デバイス情報"],
         rows=[("「設定」アプリを開く", ""),
               ("「デバイス情報」へ進む", "機種によっては「端末情報」"),
               ("Androidバージョンの数字を見る", "11以下はアプリを更新できないと報道")],
         why="Google Playに表示される対応OSが、|「Android 12以上」になっているため",
         say=["アンドロイド版のウマ娘がアップデートできないなら、まずスマホの設定を開きます。",
              "デバイス情報、または端末情報へ。",
              "バージョンがじゅういち以下だと、更新できないと報じられています。ストアの対応は、じゅうに以上です。"]),
    dict(gate="OS更新", title=["システム更新で", "Android 12以上に"], path=["設定", "システム", "ソフトウェアアップデート"],
         rows=[("ソフトウェアアップデートを実行", "「システムアップデート」の機種も"),
               ("12以上になるまで続けて更新", "何回か必要な機種もある（ユーザー報告）"),
               ("Wi-Fiでゲームをアップデート", "最大約2GBの再ダウンロードあり")],
         why="例：Pixel 3・Galaxy S10はAndroid 12に上げられる",
         say=["数字が足りなければ、設定のシステムから、ソフトウェアアップデートへ。",
              "何回か続けて更新する機種もあります。",
              "じゅうにになったら、ワイファイでゲームを更新。再ダウンロードは、最大やくにギガです。"]),
    dict(gate="引き継ぎ", title=["上げられない機種は", "アカウント連携で移す"], path=["連携済みアカウント", "別の端末・PC版"],
         rows=[("対応端末で同じアカウントにログイン", "Google Play、Cygames IDなど連携済みの人"),
               ("PC版でもデータを読み込める", "DMM GAMES版・Steam版"),
               ("古い連携パスワードは使えない", "12/7までの設定分は、すべて無効")],
         why="例：初代Xperia 1は11まで、|Galaxy S9は10までしか上がらない",
         say=["じゅうにまで上がらない機種なら、別の端末で、連携ずみの同じアカウントにログイン。",
              "ピーシーの、ディーエムエム版やスチーム版でも、データを読み込めます。",
              "古い連携パスワードは無効なので、この方法が近道です。"]),
    dict(gate="サポート", title=["引き継げない時は", "公式サポートへ"], path=["公式サポート", "お問い合わせ"],
         rows=[("「お問い合わせ」から相談する", "support.umamusume.jp"),
               ("トレーナーID・購入の記録を添える", "本人だと分かる情報は多いほどよい"),
               ("外部サイトのAPKは使わない", "アプリの更新はGoogle Playから")],
         why="手がかりが多いほど、|自分のデータだと確認してもらいやすい",
         say=["どれも無理なら、公式サポートのお問い合わせへ。",
              "トレーナーアイディーや購入の記録が、本人確認の手がかりになります。",
              "外部サイトのエーピーケーは、使わないでください。"]),
]
OUTRO = "あなたの機種は、何番で遊べましたか。番号をコメントに残してください。"
GAP = 0.14
# phrase (start, end) times inside each segment; replaced by the real speech timing before rendering
TIMES = [[(0.05, 4.5), (4.7, 7.8), (8.0, 14.0)] for _ in STEPS]

# ---------- scaled painter: draw at 2x, shrink for smooth edges ----------
S = 2
class P:
    def __init__(s, w, h): s.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im, "RGBA")
    def rr(s, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        if x1 - x0 < 1 or y1 - y0 < 1: return
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        s.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=r * S, fill=fill, outline=outline, width=int(width * S))
    def el(s, cx, cy, r, fill=None, outline=None, width=0):
        s.d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=fill, outline=outline, width=int(width * S))
    def ln(s, pts, fill, width): s.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")
    def pg(s, pts, fill): s.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    def tx(s, x, y, t, ff, size, fill, anchor="lm", maxw=None):
        f = fit(t, ff, int(size * S), maxw * S) if maxw else ff(size * S)
        s.d.text((x * S, y * S), t, font=f, fill=fill, anchor=anchor)
    def tick(s, cx, cy, sz, p, col, w): check(s.d, cx * S, cy * S, sz * S, min(1.0, p), col, w=int(w * S))
    def out(s, z=1.0):
        w, h = s.im.size
        if z == 1.0: return s.im.reduce(S)
        cw, ch = w / z, h / z
        return s.im.resize((w // S, h // S), Image.BILINEAR, box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2), reducing_gap=2.0)

def mix(a, b, p): return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))
def al(c, a): return c + (int(255 * max(0, min(1, a))),)

# ---------- sunrise ----------
LW, LH = 480, 270
_y, _x = np.mgrid[0:LH, 0:LW].astype(np.float32)
SUNX, SUNY = 118.0, 250.0
def _grad():
    v = (_y / LH)[..., None]; h = (_x / LW)[..., None]
    top = np.array((206, 190, 236), np.float32); mid = np.array((250, 208, 206), np.float32); low = np.array((255, 206, 160), np.float32)
    a = np.where(v < 0.5, top + (mid - top) * (v / 0.5), mid + (low - mid) * ((v - 0.5) / 0.5))
    a += (np.array((226, 206, 240), np.float32) - a) * h * 0.35
    r = np.hypot(_x - SUNX, (_y - SUNY) * 1.1)[..., None]
    return a + (np.array((255, 246, 218), np.float32) - a) * np.exp(-(r / 95) ** 2) * 0.85
GRAD = _grad(); ANG = np.arctan2(_y - SUNY, _x - SUNX); RAD = np.hypot(_x - SUNX, _y - SUNY)
_r = np.random.default_rng(21)
SPK = [(_r.uniform(0, W), _r.uniform(0, 1), _r.uniform(0.018, 0.045), _r.uniform(0, 6.28), _r.uniform(3, 8)) for _ in range(46)]
def backdrop(tg):
    a = ANG + tg * 0.022
    ray = np.clip(np.sin(a * 11) * 0.6 + np.sin(a * 17 + 1.3 - tg * 0.05) * 0.4, 0, 1) * np.exp(-RAD / 330)
    im = Image.fromarray((GRAD + ray[..., None] * np.array((60, 48, 30), np.float32)).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    d = ImageDraw.Draw(im, "RGBA")
    for x, ph, sp, wob, sz in SPK:
        u = (ph + tg * sp) % 1.0; y = H + 20 - u * (H + 40); xx = x + 26 * math.sin(u * 7 + wob)
        tw = 0.35 + 0.65 * abs(math.sin(tg * 1.7 + wob)); aa = int(210 * tw * math.sin(math.pi * u))
        d.polygon([(xx, y - sz), (xx + sz * .25, y - sz * .25), (xx + sz, y), (xx + sz * .25, y + sz * .25), (xx, y + sz), (xx - sz * .25, y + sz * .25), (xx - sz, y), (xx - sz * .25, y - sz * .25)], fill=(255, 255, 250, aa))
    return im
def shadow(w, h, r, a=70, blur=22):
    k = (w, h, r)
    if k not in _SH:
        m = Image.new("L", (w + 120, h + 120), 0); ImageDraw.Draw(m).rounded_rectangle((60, 60, 60 + w, 60 + h), radius=r, fill=a)
        _SH[k] = m.filter(ImageFilter.GaussianBlur(blur))
    return _SH[k]
_SH = {}
def drop(im, x, y, w, h, r): m = shadow(w, h, r); im.paste(PLUM, (x - 60, y - 44), m)

# ---------- top bar ----------
def topbar(im, i, t, D, final=False):
    p = P(1800, 110)
    for k in range(4):
        x = 4 + k * 202; done = final or k < i or (k == i and t > D - 0.55)
        q = 1.0 if (final or k < i) else ease((t - (D - 0.55)) / 0.4) if k == i else 0.0
        cur = k == i and not final
        col = mix(PLUM if cur else PLUM2, MINT, q)
        # gate: two posts, a bar, and a panel that fills
        p.rr(x, 20, x + 9, 92, 4, fill=col); p.rr(x + 63, 20, x + 72, 92, 4, fill=col); p.rr(x - 4, 14, x + 76, 26, 6, fill=col)
        p.rr(x + 13, 32, x + 59, 88, 6, fill=al(WHITE, 0.75))
        if q > 0: p.rr(x + 13, 88 - 56 * q, x + 59, 88, 6, fill=MINT)
        if done and q > 0.3: p.tick(x + 36, 60, 28, (q - 0.3) / 0.7, WHITE, 5)
        else: p.tx(x + 36, 60, str(k + 1), mo, 34, col, "mm")
        p.tx(x + 86, 56, STEPS[k]["gate"], bk, 27, PLUM if (cur or done) else PLUM2, "lm", maxw=100)
    x0 = 846
    p.rr(x0, 4, 1796, 104, 50, fill=CARROT)
    p.rr(x0, 4, x0 + 548, 104, 50, fill=PLUM); p.rr(x0 + 480, 4, x0 + 548, 104, 0, fill=PLUM)
    p.pg([(x0 + 547, 4), (x0 + 582, 54), (x0 + 547, 104)], PLUM)
    p.tx(x0 + 282, 52, "アップデートできない", bk, 47, WHITE, "mm")
    p.tx(x0 + 758, 52, "Android 12以上", bk, 41, WHITE, "mm")
    o = p.out(); im.paste(o, (60, 34), o)

# ---------- step card ----------
CX, CY, CW, CH = 906, 172, 950, 872
def card(im, i, s, t, D, tg, first):
    drop(im, CX, CY, CW, CH, 40)
    p = P(CW, CH); p.rr(0, 0, CW, CH, 40, fill=CREAM)
    a = 1.0 if first else ease(t / 0.3); dy = 0 if first else 14 * (1 - a)
    c = lambda col: mix(CREAM, col, a)
    p.rr(44, 48, 192, 196, 38, fill=PLUM); p.tx(118, 120 + dy, str(i + 1), mo, 108, mix(PLUM, WHITE, a), "mm")
    for k, ln in enumerate(s["title"]): p.tx(228, 82 + k * 82 + dy, ln, bk, 66, c(PLUM), "lm", maxw=680)
    # path line
    x = 48; f = 34; full = sum(tl(q, bd(f * S)) / S for q in s["path"]) + 60 * (len(s["path"]) - 1) + 36
    for k, q in enumerate(s["path"]):
        key = k == len(s["path"]) - 1; w = tl(q, bd(f * S)) / S
        if key:
            g = 0.5 + 0.5 * math.sin(tg * 3.4)
            p.rr(x - 4 - 5 * g, 230 - 5 * g, x + w + 36 + 5 * g, 292 + 5 * g, 34, fill=mix(CREAM, CARROT, 0.22 * a))
            p.rr(x - 4, 230, x + w + 36, 292, 31, fill=c(CARROT)); p.tx(x + 16, 259, q, bd, f, mix(CREAM, WHITE, a), "lm")
        else:
            p.tx(x, 259, q, bd, f, c(PLUM2), "lm"); p.tx(x + w + 26, 257, "›", bk, 40, c(PLUM2), "mm")
        x += w + 56
    p.rr(44, 318, CW - 44, 321, 1, fill=LINE)
    # check rows
    for k, (m, sub) in enumerate(s["rows"]):
        st, en = TIMES[i][k]
        q = 1.0 if first else ease((t - (st - 0.1)) / 0.45)
        if q <= 0: continue
        y = 392 + k * 122 + 40 * (1 - q); cc = lambda col: mix(CREAM, col, q)
        on = st <= t < en; dn = ease((t - en + 0.15) / 0.45)
        if on: p.rr(30, y - 56, CW - 30, y + 56, 22, fill=mix(CREAM, (255, 226, 204), min(1, q) * 0.75))
        p.rr(48, y - 30, 108, y + 30, 17, fill=mix(CREAM, WHITE, q), outline=cc(mix(PLUM2, MINT, dn)), width=5)
        if dn > 0: p.rr(48 , y - 30, 108, y + 30, 17, fill=mix(WHITE, MINT, dn)); p.tick(78, y, 34, dn, WHITE, 7)
        p.tx(134, y - (21 if sub else 0), m, bk, 43, cc(PLUM), "lm", maxw=CW - 134 - 44)
        if sub: p.tx(134, y + 29, sub, bd, 32, cc(PLUM2), "lm", maxw=CW - 134 - 44)
    # reason / example
    q = 1.0 if first else ease((t - 1.2) / 0.5)
    if q > 0:
        p.rr(30, 740, CW - 30, 842, 26, fill=mix(CREAM, (236, 224, 244), q))
        p.rr(30, 740, 42, 842, 6, fill=mix(CREAM, PLUM, q))
        lab = s["why"].startswith("例："); txt = s["why"][2:] if lab else s["why"]
        p.rr(62, 766, 146, 816, 14, fill=mix(CREAM, PLUM, q)); p.tx(104, 790, "例" if lab else "理由", bk, 30, WHITE, "mm")
        ls = txt.split("|")
        for k, ln in enumerate(ls): p.tx(166, 790 + (k - (len(ls) - 1) / 2) * 44, ln, bd, 34, mix(CREAM, PLUM, q), "lm", maxw=CW - 166 - 50)
    o = p.out(); im.paste(o, (CX, CY), o)

# ---------- stage: invented phone ----------
SX, SY, SW, SH = 56, 168, 820, 880
PX, PY, PW, PH = 170, 10, 480, 830     # phone inside the stage
def body(p, x, y, w, h, r=56, b=14):
    p.rr(x, y, x + w, y + h, r, fill=PLUM); p.rr(x + b, y + b, x + w - b, y + h - b, r - b, fill=WHITE)
def screen_header(p, title, dx=0):
    p.tx(PX + 44 + dx, PY + 82, title, bk, 42, PLUM, "lm", maxw=PW - 88); p.rr(PX + 40, PY + 122, PX + PW - 40, PY + 125, 1, fill=LINE)
def rows(p, names, key, t, tg, tap):
    y = PY + 178; kz = back(min(1, max(0, (t - 0.0) / 0.5))) if tap is not None else 1
    order = [k for k in range(len(names)) if k != key] + [key]
    for k in order:
        yy = y + k * 112; n = names[k]
        if k == key:
            g = 0.5 + 0.5 * math.sin(tg * 3.4); z = 12 * kz
            p.rr(PX + 24 - z * 1.0 - 8 * g, yy - 50 - z * .5 - 8 * g, PX + PW - 24 + z + 8 * g, yy + 50 + z * .5 + 8 * g, 40, fill=al(CARROT, 0.25))
            p.rr(PX + 24 - z, yy - 50 - z * .5, PX + PW - 24 + z, yy + 50 + z * .5, 34, fill=CARROT)
            p.el(PX + 60, yy, 19, fill=WHITE); p.tx(PX + 96, yy - 1, n, bk, 40, WHITE, "lm", maxw=PW - 110)
            if tap is not None:
                q = (t - tap) / 0.55
                if 0 < q < 1: p.el(PX + PW * 0.62, yy, 20 + 60 * q, outline=al(WHITE, 1 - q), width=8)
        else:
            p.rr(PX + 30, yy - 44, PX + PW - 30, yy + 44, 26, fill=PALE); p.el(PX + 64, yy, 17, fill=(206, 184, 212))
            p.tx(PX + 98, yy - 1, n, bd, 34, PLUM2, "lm", maxw=PW - 150)
def odometer(p, cx, cy, v, size, col):
    """v 11.0 .. 12.0: tens digit fixed, units digit rolls inside a clipped window"""
    w = size * 0.78; h = size * 1.16; g = 10
    for k in range(2):
        x0 = cx - w - g / 2 if k == 0 else cx + g / 2
        win = Image.new("RGBA", (int(w * S), int(h * S)), PALE + (255,)); dd = ImageDraw.Draw(win); f = mo(size * S)
        if k == 0: dd.text((w * S / 2, h * S / 2), "1", font=f, fill=col, anchor="mm")
        else:
            u = v - 11
            for n in (0, 1, 2, 3): dd.text((w * S / 2, h * S / 2 + (n - 1 - u) * h * S), str(n), font=f, fill=col, anchor="mm")
        # drum shading
        sh = Image.new("L", (1, 64)); sh.putdata([int(120 * abs((j - 31.5) / 31.5) ** 3) for j in range(64)])
        win.paste(PLUM2, (0, 0), sh.resize(win.size)); m = Image.new("L", win.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, win.size[0] - 1, win.size[1] - 1), radius=26 * S, fill=255)
        p.im.paste(win, (int(x0 * S), int((cy - h / 2) * S)), m)
        p.rr(x0, cy - h / 2, x0 + w, cy + h / 2, 26, outline=PLUM, width=5)
def wipe(p, q):
    """white veil used to swap phone screens"""
    if q > 0: p.rr(PX + 14, PY + 14, PX + PW - 14, PY + PH - 14, 42, fill=al(WHITE, q))
def mini_phone(p, x, y, w, h, num, col, ok):
    body(p, x, y, w, h, 36, 10); p.tx(x + w / 2, y + h * 0.22, "Android", bk, 32, PLUM2, "mm", maxw=w - 40)
    p.tx(x + w / 2, y + h * 0.45, num, mo, 96, col, "mm"); return

def stage(im, i, t, D, tg):
    p = P(SW, SH); T = TIMES[i]; cx = PX + PW / 2
    if i == 0:
        body(p, PX, PY, PW, PH); sw = T[1][1] - 0.2
        if t < sw + 0.2:
            screen_header(p, "設定"); rows(p, ["ネットワーク", "ディスプレイ", "バッテリー", "システム", "デバイス情報"], 4, 9, tg, T[1][0] + 0.9)
            p.tx(cx, PY + 756, "または「端末情報」", bd, 30, PLUM2, "mm"); wipe(p, ease((t - sw) / 0.2))
        else:
            screen_header(p, "デバイス情報"); p.tx(cx, PY + 206, "Androidバージョン", bk, 38, PLUM, "mm")
            odometer(p, cx, PY + 370, 11.0, 200, PLUM)
            g = 0.5 + 0.5 * math.sin(tg * 3.4)
            p.rr(PX + 54 - 6 * g, PY + 536 - 6 * g, PX + PW - 54 + 6 * g, PY + 632 + 6 * g, 54, fill=al(CARROT, 0.25))
            p.rr(PX + 54, PY + 536, PX + PW - 54, PY + 632, 48, fill=CARROT); p.tx(cx, PY + 582, "12以上が必要", bk, 44, WHITE, "mm")
            p.tx(cx, PY + 700, "11以下は", bd, 34, PLUM2, "mm"); p.tx(cx, PY + 746, "更新できない（報道）", bd, 34, PLUM2, "mm")
            wipe(p, 1 - ease((t - sw - 0.2) / 0.25))
    elif i == 1:
        body(p, PX, PY, PW, PH); sw = T[0][1]
        if t < sw + 0.2:
            screen_header(p, "システム"); rows(p, ["言語と入力", "日付と時刻", "ソフトウェアアップデート", "バックアップ"], 2, t, tg, T[0][1] - 0.9)
            p.tx(cx, PY + 690, "機種によって名前や", bd, 30, PLUM2, "mm"); p.tx(cx, PY + 734, "場所が少し違います", bd, 30, PLUM2, "mm"); wipe(p, ease((t - sw) / 0.2))
        else:
            u = max(0, min(1, (t - T[1][0]) / max(0.1, T[1][1] - T[1][0]))); done = t > T[1][1]
            v = 11 + back(min(1, max(0, (u - 0.72) / 0.28))) if u < 1 else 12.0
            screen_header(p, "ソフトウェアアップデート"); p.tx(cx, PY + 190, "Androidバージョン", bk, 38, PLUM, "mm")
            odometer(p, cx, PY + 346, v, 200, mix(PLUM, MINT, ease((u - 0.8) / 0.2)))
            rr_ = min(2.999, u * 3); fr = 1.0 if done else rr_ % 1.0
            p.rr(PX + 54, PY + 500, PX + PW - 54, PY + 528, 14, fill=PALE)
            p.rr(PX + 54, PY + 500, PX + 54 + (PW - 108) * max(0.06, fr), PY + 528, 14, fill=MINT if done else CARROT)
            if not done: p.tx(cx, PY + 574, "更新 → 再起動 → もう一度", bd, 30, PLUM2, "mm")
            else:
                q = back((t - T[1][1]) / 0.4); hh = 52 * q
                p.rr(cx - 180 * q, PY + 610 - hh, cx + 180 * q, PY + 610 + hh, 52, fill=MINT)
                if q > 0.7: p.tick(cx - 120, PY + 610, 40, (t - T[1][1] - 0.25) / 0.4, WHITE, 8); p.tx(cx + 26, PY + 608, "12以上OK", bk, 42, WHITE, "mm")
                q2 = ease((t - T[2][0] - 0.8) / 0.5)
                if q2 > 0: p.tx(cx, PY + 706, "次はゲームを更新", bk, 34, mix(WHITE, PLUM, q2), "mm"); p.tx(cx, PY + 752, "最大約2GB・Wi-Fiで", bd, 32, mix(WHITE, PLUM2, q2), "mm")
            wipe(p, 1 - ease((t - sw - 0.2) / 0.25))
    elif i == 2:
        q1 = ease((t - 0.1) / 0.5); q2 = ease((t - T[0][0] - (T[0][1] - T[0][0]) * 0.45) / 0.5); q3 = ease((t - T[1][0]) / 0.5)
        mini_phone(p, 20, 190, 260, 480, "11", PLUM, False)
        p.rr(52, 500, 248, 566, 20, fill=PALE); p.tx(150, 532, "上がらない", bk, 32, PLUM2, "mm")
        p.tx(150, 712, "今のスマホ", bk, 36, PLUM, "mm")
        def route(a, b, q, on):
            if q <= 0: return
            n = 9
            for k in range(n):
                f = k / (n - 1)
                if f <= q: p.el(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 6, fill=mix(LINE, CARROT, 0.55))
            if q >= 1:
                an = math.atan2(b[1] - a[1], b[0] - a[0])
                p.pg([(b[0] + 26 * math.cos(an), b[1] + 26 * math.sin(an))] + [(b[0] + 24 * math.cos(an + s_), b[1] + 24 * math.sin(an + s_)) for s_ in (2.1, -2.1)], CARROT)
                for o in (0, 0.5):
                    f = (tg * 0.6 + o) % 1; p.el(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 13, fill=CARROT)
        route((302, 350), (500, 240), q2, 1); route((302, 520), (420, 640), q3, 1)
        if q2 > 0:
            oy = 30 * (1 - q2); mini_phone(p, 550, 10 + oy, 230, 420, "12", MINT, True)
            p.rr(578, 278 + oy, 752, 344 + oy, 33, fill=CARROT); p.tx(665, 310 + oy, "ログイン", bk, 34, WHITE, "mm")
            p.tx(665, 385 + oy, "同じアカウント", bd, 26, PLUM2, "mm", maxw=196); p.tx(665, 466 + oy, "別の端末", bk, 36, PLUM, "mm")
        if q3 > 0:
            oy = 30 * (1 - q3); x0 = 462
            p.rr(x0, 536 + oy, x0 + 340, 756 + oy, 22, fill=PLUM); p.rr(x0 + 12, 548 + oy, x0 + 328, 744 + oy, 12, fill=WHITE)
            p.pg([(x0 - 14, 756 + oy), (x0 + 354, 756 + oy), (x0 + 340, 786 + oy), (x0, 786 + oy)], PLUM2)
            p.tx(x0 + 170, 610 + oy, "DMM GAMES版", bk, 36, PLUM, "mm"); p.tx(x0 + 170, 680 + oy, "Steam版", bk, 36, PLUM, "mm")
            p.tx(x0 + 170, 822 + oy, "PC版", bk, 36, PLUM, "mm")
    elif i == 3:
        body(p, PX, PY, PW, PH); screen_header(p, "お問い合わせ")
        L, R = PX + 44, PX + PW - 44
        p.rr(L, PY + 156, R, PY + 276, 24, fill=PALE); p.tx(L + 24, PY + 192, "相談の内容", bd, 28, PLUM2, "lm"); p.tx(L + 24, PY + 238, "データを引き継ぎたい", bk, 32, PLUM, "lm", maxw=R - L - 48)
        for k, (n, w) in enumerate((("トレーナーID", 0), ("購入の記録", 1))):
            q = ease((t - T[1][0] - 0.2 - k * 1.1) / 0.5); y = PY + 300 + k * 128
            p.rr(L, y, R, y + 108, 24, fill=mix(PALE, (255, 226, 204), q)); p.tx(L + 24, y + 36, n, bd, 28, PLUM2, "lm")
            for j in range(9):
                if q * 9 > j: p.el(L + 36 + j * 34 , y + 76, 9, fill=PLUM)
            if q > 0: p.el(R - 38, y + 40, 22, fill=mix(PALE, MINT, q)); p.tick(R - 38, y + 40, 22, q, WHITE, 5)
        g = 0.5 + 0.5 * math.sin(tg * 3.4)
        p.rr(L - 6 * g, PY + 580 - 6 * g, R + 6 * g, PY + 672 + 6 * g, 52, fill=al(CARROT, 0.25)); p.rr(L, PY + 580, R, PY + 672, 46, fill=CARROT); p.tx(cx, PY + 624, "送信する", bk, 40, WHITE, "mm")
        # letter lifts to the support bubble on the right
        q = ease((t - T[1][1] + 0.7) / 0.9); ex, ey = 700, 300 - 110 * q
        if q > 0:
            p.rr(ex - 86, ey - 58, ex + 86, ey + 58, 14, fill=CREAM, outline=PLUM, width=6); p.ln([(ex - 80, ey - 48), (ex, ey + 14), (ex + 80, ey - 48)], PLUM, 6)
            p.rr(ex - 100, ey - 146, ex + 100, ey - 80, 30, fill=PLUM); p.tx(ex, ey - 114, "サポートへ", bk, 32, WHITE, "mm")
        # external APK warning
        q = back((t - T[2][0]) / 0.45) if t > T[2][0] else 0
        if q > 0:
            bx, by, r = 118, 740, 96 * q
            p.el(bx, by, r, fill=CREAM, outline=PLUM, width=11 * q); p.tx(bx, by - 2, "APK", mo, max(8, 60 * q), PLUM, "mm")
            p.ln([(bx - r * .66, by - r * .66), (bx + r * .66, by + r * .66)], PLUM, 11 * q)
            p.tx(PX + PW / 2, PY + 746, "外部サイトの物は使わない", bk, 30, PLUM, "mm", maxw=PW - 130)
    z = 1.0 + 0.022 * ease(t / D) if i != 2 else 1.0
    if i != 2: drop(im, SX + PX, SY + PY, PW, PH, 56)
    o = p.out(z); im.paste(o, (SX, SY), o)
    note(im)
def note(im):
    ImageDraw.Draw(im).text((66, 1046), "ウマ娘 Android版｜12/23のサービス再開後　※画面はイメージです", font=bd(23), fill=PLUM, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); topbar(im, i, t, D); card(im, i, s, t, D, tg, i == 0); stage(im, i, t, D, tg); return im

def outro_draw(t, D, tg):
    im = backdrop(tg); topbar(im, 4, t, D, True)
    drop(im, SX + PX, SY + PY, PW, PH, 56); p = P(SW, SH); body(p, PX, PY, PW, PH); cx = PX + PW / 2
    screen_header(p, "確認できた"); p.tx(cx, PY + 206, "Androidバージョン", bk, 38, PLUM, "mm"); odometer(p, cx, PY + 370, 12.0, 200, MINT)
    q = back(max(0, (t - 0.15) / 0.45)) if t > 0.15 else 0
    if q > 0: p.el(cx, PY + 626, 74 * q, fill=MINT); p.tick(cx, PY + 626, 70 * q, (t - 0.4) / 0.45, WHITE, 13)
    o = p.out(1 + 0.02 * ease(t / D)); im.paste(o, (SX, SY), o); note(im)
    drop(im, CX, CY, CW, CH, 40); p = P(CW, CH); p.rr(0, 0, CW, CH, 40, fill=CREAM)
    p.tx(CW / 2, 120, "何番で遊べるように", bk, 74, PLUM, "mm", maxw=CW - 100); p.tx(CW / 2, 216, "なりましたか？", bk, 74, PLUM, "mm", maxw=CW - 100)
    for k, n in enumerate(("Androidのバージョン確認", "システムアップデート", "アカウント連携で引き継ぎ", "公式サポートに相談")):
        q = ease((t - 0.1 - k * 0.22) / 0.4); y = 340 + k * 104 + 30 * (1 - q)
        if q <= 0: continue
        p.rr(70, y - 44, CW - 70, y + 44, 30, fill=mix(CREAM, PALE, q)); p.rr(82, y - 34, 150, y + 34, 22, fill=mix(CREAM, PLUM, q))
        p.tx(116, y - 1, str(k + 1), mo, 42, WHITE, "mm"); p.tx(180, y - 2, n, bk, 42, mix(CREAM, PLUM, q), "lm", maxw=CW - 270)
    g = 0.5 + 0.5 * math.sin(tg * 3.4)
    p.rr(120 - 7 * g, 738 - 7 * g, CW - 120 + 7 * g, 834 + 7 * g, 56, fill=al(CARROT, 0.25)); p.rr(120, 738, CW - 120, 834, 48, fill=CARROT)
    p.tx(CW / 2, 784, "番号をコメントで教えてください", bk, 42, WHITE, "mm", maxw=CW - 300)
    o = p.out(); im.paste(o, (CX, CY), o); return im

# ---------- music: marimba and pizzicato, F major, 4/4 at 92 bpm ----------
def bed_dawn(tt):
    out = np.zeros(len(tt) + SR * 3); q = 60 / 92
    N = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    def add(at, f, amp, dec, kind):
        k = int(at * SR); n = int(min(2.5, 6 / dec) * SR)
        if k >= len(tt): return
        x = np.arange(n) / SR; e = np.exp(-x * dec) * np.minimum(1, x / 0.004)
        if kind == "mar": w = np.sin(2 * np.pi * f * x) + 0.28 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 22)
        else: w = sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * 5 * h) / h ** 1.3 for h in range(1, 6))
        out[k:k + n] += (w * e * amp)[:len(out) - k]
    prog = [(53, (65, 69, 72, 76)), (50, (62, 69, 72, 77)), (46, (62, 65, 70, 74)), (48, (64, 67, 70, 76))]  # F D- Bb C
    pat = [(0, 0), (.5, 2), (1, 1), (1.5, 3), (2.5, 2), (3, 1), (3.5, 2)]
    lead = [[(0, 81), (1.5, 79), (2, 77)], [(0, 77), (2, 76), (3, 74)], [(0, 74), (1, 77), (2.5, 79)], [(0, 79), (2, 76)]]
    bar = 0; t0 = 0.0
    while t0 < tt[-1]:
        root, ch = prog[bar % 4]
        for b, k in pat: add(t0 + b * q, N(ch[k]), 0.30 if b in (0, 2.5) else 0.22, 7.5, "mar")
        for b, m in ((0, root), (2, root + 7), (3, root)): add(t0 + b * q, N(m), 0.42, 4.5, "piz")
        if (bar // 4) % 2 == 1:
            for b, m in lead[bar % 4]: add(t0 + b * q, N(m), 0.20, 4.0, "piz")
        t0 += 4 * q; bar += 1
    return out[:len(tt)]

def thumb(path):
    im = backdrop(6.0); drop(im, 90, 90, 470, 850, 56)
    p = P(1920, 1080); body(p, 90, 90, 470, 850); p.tx(325, 230, "Android", bk, 62, PLUM, "mm"); odometer(p, 325, 430, 11.0, 210, PLUM)
    p.rr(140, 620, 510, 730, 55, fill=CARROT); p.tx(325, 673, "更新不可", bk, 58, WHITE, "mm")
    p.rr(620, 90, 1850, 200, 55, fill=PLUM); p.tx(1235, 143, "ウマ娘｜12/23 再開後", bk, 66, WHITE, "mm")
    p.tx(1235, 350, "アップデート", bk, 190, PLUM, "mm", maxw=1230); p.tx(1235, 560, "できない", bk, 210, PLUM, "mm", maxw=1230)
    p.rr(620, 720, 1850, 940, 70, fill=CARROT); p.tx(1235, 826, "Android 12以上が必要", bk, 112, WHITE, "mm", maxw=1130)
    o = p.out(); im.paste(o, (0, 0), o); im.resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm, i, t in (("a0", 0, 0.0), ("a1", 0, 10), ("b0", 1, 3.5), ("b1", 1, 7.5), ("b2", 1, 12), ("c1", 2, 12), ("d1", 3, 13)):
            step_draw(i, STEPS[i], t, 14.4, i * 14 + t).save(f"{O}/test_{nm}.jpg", quality=88)
        outro_draw(2.5, 7, 55).save(f"{O}/test_e.jpg", quality=88); sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        lead = 0.05 if i == 0 else 0.25; au = [np.zeros(int(lead * SR))]; pos = lead; TIMES[i] = []
        for q in s["say"]:
            a = say(q, VOICE, SPEED, "JA"); a = np.trim_zeros(np.where(np.abs(a) < 0.004, 0, a)); n = len(a) / SR
            TIMES[i].append((pos, pos + n)); au += [a, np.zeros(int(GAP * SR))]; pos += n + GAP
        au.append(np.zeros(int(0.45 * SR))); parts.append(np.concatenate(au))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1)); drawers.append(outro_draw)
    print("lens", [round(len(a) / SR, 2) for a in parts], round(sum(map(len, parts)) / SR, 2), TIMES, flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from misaki import ja; G = ja.JAG2P()
        for q in [x for s in STEPS for x in s["say"]] + [OUTRO]: r = G(q); print(q, "=>", r[0] if isinstance(r, tuple) else r)
        sys.exit()
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_dawn, -27)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
