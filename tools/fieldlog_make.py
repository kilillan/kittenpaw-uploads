"""Expedition field-log theme (進撃の巨人3 on Switch 2: 突然ゲームが終了する). Japanese.
Usage: fieldlog_make.py [frames|voice]
Look: an open notebook of warm kraft / parchment paper lying on dark forest-green cloth. Ink-brown text, deep green for
progress, vermilion ONLY for the symptom stamp and the brush stroke under the thing to press. Noto Serif CJK titles,
Noto Sans CJK for small text. No logos, characters, emblems, console art or real UI.
Layout: LEFT page = symptom rubber stamp (whole video) and a five-item CHECKLIST with ink boxes that get brushed ticks.
RIGHT page = number in a hand-drawn ring, serif title, a small ink sketch that moves, the menu path as paper slips, the
key item large with a vermilion brush underline, and a margin note.
Motion: the right page TURNS between fixes, slips slide in on the spoken word, brush stroke paints itself then pulses,
leaf shadows and dust drift, very slow camera push.
Music: breathy flute-like line over a low pad with sparse soft plucks (D minor pentatonic). No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import kp_common as kp
from kp_common import *

NAME = "aot3_switch2_crash_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def sk(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def sb(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)
def nb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def nm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
PAPER = (238, 223, 190); SLIP = (250, 241, 218); INK = (58, 38, 24); SOFT = (112, 86, 60); GREEN = (30, 84, 54); VERM = (204, 54, 30)
VOICE, SPEED = "jf_alpha", 1.28

# path: (text, spoken cue, is_key). The cue is found in `say`; the slip arrives when that word is spoken.
STEPS = [
    dict(short="本体の更新", title="本体を更新する", icon="up",
         path=[("HOMEメニュー", None, 0), ("設定", "設定から", 0), ("本体", "本体、本体の", 0), ("本体の更新", "本体の更新へ", 1)],
         note=("最新の本体バージョンは 23.6.0（2026年12月10日配信）", "最新は"),
         say="スイッチツーの進撃の巨人スリーが突然終了するなら、まず本体の更新。"
             "ホームメニューの設定から、本体、本体の更新へ。最新は、バージョンにじゅうさんてんろくてんゼロです。"),
    dict(short="ソフトの更新", title="ソフトを更新する", icon="pm",
         path=[("HOMEメニューでソフトに合わせる", "アイコンに", 0), ("＋ボタン か －ボタン", "プラスか", 0), ("ソフトの更新", "ソフトの更新、", 0), ("インターネットで更新", "インターネットで", 1)],
         note=("本体の更新とは別のメニュー。両方とも確認します", "本体とは別"),
         say="次はゲーム側。アイコンに合わせて、プラスかマイナスボタンを押し、ソフトの更新、インターネットで更新。"
             "本体とは別なので、両方見ます。"),
    dict(short="電源を完全に切る", title="電源を完全に切る", icon="pw",
         path=[("電源ボタンを3秒以上長押し", "電源ボタンを", 0), ("電源オプション", "電源オプション", 0), ("電源OFF", "電源オフ。", 1), ("数分待つ", "数分", 0), ("電源を入れ直す", "入れ直し", 0)],
         note=("スリープは、電源を切ったことになりません", "スリープでは"),
         say="スリープでは、電源を切ったことになりません。電源ボタンをさんびょう以上、ながおし。電源オプションから、電源オフ。"
             "数分待って、入れ直します。"),
    dict(short="データの破損チェック", title="データの破損を調べる", icon="mg",
         path=[("HOMEメニュー", None, 0), ("設定", "設定、", 0), ("データ管理", "データ管理", 0), ("ソフトの詳細管理", "ソフトの詳細", 0), ("進撃の巨人3 を選ぶ", "ゲームを選", 0), ("データの破損チェック", "データの破損", 1)],
         note=("ゲームのデータが壊れていないかを調べる機能です", "壊れて"),
         say="まだ落ちるなら、データが壊れていないか調べます。設定、データ管理、ソフトの詳細管理でゲームを選び、データの破損チェックへ。"),
    dict(short="ソフトを入れ直す", title="ソフトを入れ直す", icon="re",
         path=[("ソフトに合わせて ＋ か －", "プラスか", 0), ("データ管理", "データ管理", 0), ("ソフトの消去", "ソフトの消去", 1), ("再ダウンロード（追加コンテンツも）", "追加コンテンツ", 0)],
         note=("セーブデータは消えません", "セーブデータ"),
         say="最後は、入れ直し。プラスかマイナスボタンから、データ管理、ソフトの消去。"
             "追加コンテンツもふくめて再ダウンロードします。セーブデータは消えません。"),
]
OUTRO = ("どれも、コーエーテクモのサポートが案内する、スイッチツー共通の手順です。だめなら、お問い合わせフォームへ。"
         "何番で直ったか、コメントで教えてください。")

rng = np.random.default_rng(1231)

# ---------- supersampled, cached sprites ----------
_S = {}
def sprite(key, w, h, fn, ss=3):
    if key not in _S:
        im = Image.new("RGBA", (int(w * ss), int(h * ss)), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), ss, im)
        _S[key] = im.convert("RGBa").resize((int(w), int(h)), Image.LANCZOS).convert("RGBA")
    return _S[key]
def put(im, sp, x, y, a=1.0):
    if a <= 0.01: return
    if a < 0.99:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
    im.paste(sp, (int(round(x)), int(round(y))), sp)
def ink(d, pts, w, col, ss, seed=0, amp=1.2):
    """pen stroke: slight wobble and width changes"""
    r = np.random.default_rng(seed); P = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1))
        for j in range(n + 1): P.append((x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n))
    ph = r.uniform(0, 6.28, 4)
    for j, (x, y) in enumerate(P):
        x += amp * math.sin(j * 0.025 + ph[0]); y += amp * math.sin(j * 0.02 + ph[1])
        rr = w / 2 * (0.86 + 0.2 * math.sin(j * 0.04 + ph[2])) * ss
        d.ellipse((x * ss - rr, y * ss - rr, x * ss + rr, y * ss + rr), fill=col)
def arc_pts(cx, cy, r, a0, a1, n=60, rx=1.0):
    return [(cx + r * rx * math.cos(math.radians(a0 + (a1 - a0) * j / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)]
def box_spr(col, w):
    return sprite(("box", col, w), 64, 64, lambda d, s, i: ink(d, [(8, 9), (56, 7), (57, 56), (7, 57), (8, 6)], w, col, s, 5))
def tick_spr(p):
    q = int(round(p * 14))
    def fn(d, s, i):
        A, Bp, C = (12, 48), (34, 72), (88, 10); r = 0
        for j in range(int(120 * q / 14)):
            u = j / 120
            x, y = (A[0] + (Bp[0] - A[0]) * u / 0.3, A[1] + (Bp[1] - A[1]) * u / 0.3) if u < 0.3 else (Bp[0] + (C[0] - Bp[0]) * (u - 0.3) / 0.7, Bp[1] + (C[1] - Bp[1]) * ((u - 0.3) / 0.7) ** 0.85)
            r = (4 + 4 * u / 0.3 if u < 0.3 else 8 - 5.5 * (u - 0.3) / 0.7) * s
            d.ellipse((x * s - r, y * s - r, x * s + r, y * s + r), fill=GREEN + (255,))
    return sprite(("tick", q), 100, 90, fn)
def brush_spr(w):
    """vermilion brush stroke, full width; revealed by cropping"""
    def fn(d, s, im):
        r = np.random.default_rng(int(w)); n = int(w * s); hh = 46 * s
        x = np.arange(n) / n; mid = hh * (0.52 - 0.10 * np.sin(x * 3.0) - 0.05 * x)
        th = hh * (0.30 * np.minimum(1, x / 0.03) ** 0.5 * (1 - 0.55 * x ** 2) + 0.02 * np.sin(x * 40))
        yy = np.arange(int(hh))[:, None]; e = 1 - np.abs(yy - mid[None]) / np.maximum(th[None], 1)
        streak = np.repeat(r.random((int(hh) // 5 + 1, 1)), 5, 0)[:int(hh)]
        dry = np.clip((x[None] - 0.55 - streak * 0.5) * 6, 0, 0.85)
        a = np.clip(e * 5, 0, 1) * (1 - dry); arr = np.zeros((int(hh), n, 4), "uint8"); arr[..., :3] = VERM; arr[..., 3] = (a * 235).astype("uint8")
        im.paste(Image.fromarray(arr, "RGBA"), (0, 0))
    return sprite(("brush", int(w)), int(w), 46, fn, 2)
def chev(): return sprite("chev", 34, 50, lambda d, s, i: ink(d, [(8, 8), (26, 25), (8, 42)], 5, GREEN + (255,), s, 3, 0.6))
def rule(w, col, seed): return sprite(("rule", w, col, seed), w, 14, lambda d, s, i: ink(d, [(4, 7), (w - 4, 7)], 3, col + (255,), s, seed, 1.6), 2)
def ring(n, r, col, filled=False):
    def fn(d, s, i):
        c = r + 10
        if filled: d.ellipse(((c - r) * s, (c - r) * s, (c + r) * s, (c + r) * s), fill=GREEN + (255,))
        ink(d, arc_pts(c, c, r, -110, 268), 6, col + (255,), s, n + 7, 1.5)
        d.text((c * s, (c - r * 0.06) * s), str(n), font=sk(int(r * 1.35 * s)), fill=(SLIP if filled else col) + (255,), anchor="mm")
    return sprite(("ring", n, r, col, filled), 2 * r + 20, 2 * r + 20, fn)

# ---------- textures ----------
def noise(w, h, cell, a):
    g = rng.normal(0, 1, (h // cell + 3, w // cell + 3)); lo, hi = g.min(), g.max()
    im = Image.fromarray(((g - lo) / (hi - lo) * 255).astype("uint8")).resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC).crop((0, 0, w, h))
    return (np.asarray(im, float) / 255 - 0.5) * 2 * a
PX0, PX1, PY0, PY1, SPX = 60, 1860, 44, 1036, 690   # page bounds and spine
def _base():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    weave = 5 * np.sin(xx * 2 * np.pi / 5) * np.sin(yy * 2 * np.pi / 5) + 3 * np.sin((xx + yy) * 2 * np.pi / 9)
    cloth = np.array((24, 54, 40.0)) + (weave + noise(W, H, 90, 9) + rng.normal(0, 2.5, (H, W)))[..., None]
    im = Image.fromarray(cloth.clip(0, 255).astype("uint8"))
    g = np.zeros((H, W)) + noise(W, H, 160, 10) + noise(W, H, 24, 4) + noise(W, H, 5, 3.5) + rng.normal(0, 2.4, (H, W))
    # fibres
    fb_ = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(fb_)
    for _ in range(900):
        x, y, a, l = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 3.14), rng.uniform(6, 26)
        fd.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=int(rng.uniform(8, 26)))
    g -= np.asarray(fb_, float) * 0.7
    edge = np.minimum(np.minimum(xx - PX0, PX1 - xx), np.minimum(yy - PY0, PY1 - yy)); g -= 34 * np.exp(-np.maximum(edge, 0) / 34)
    g -= 62 * np.exp(-np.abs(xx - SPX) / 16) ; g -= 20 * np.exp(-np.abs(xx - SPX) / 60)
    pap = (np.array(PAPER, float) + g[..., None] * np.array((0.9, 1.0, 1.15))).clip(0, 255).astype("uint8")
    # deckled mask
    m = Image.new("L", (W, H), 0); pts = []
    def side(a, b, n):
        for j in range(n):
            u = j / n; pts.append((a[0] + (b[0] - a[0]) * u + rng.normal(0, 1.5), a[1] + (b[1] - a[1]) * u + rng.normal(0, 1.5)))
    side((PX0, PY0), (PX1, PY0), 260); side((PX1, PY0), (PX1, PY1), 140); side((PX1, PY1), (PX0, PY1), 260); side((PX0, PY1), (PX0, PY0), 140)
    ImageDraw.Draw(m).polygon(pts, fill=255); m = m.filter(ImageFilter.GaussianBlur(0.8))
    sh = Image.new("L", (W, H), 0); sh.paste(m.point(lambda v: int(v * 0.62)), (10, 16)); sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.paste(Image.new("RGB", (W, H), (4, 14, 10)), (0, 0), sh); im.paste(Image.fromarray(pap), (0, 0), m)
    d = ImageDraw.Draw(im)
    for y in range(PY0 + 60, PY1 - 40, 118):       # thread stitches in the spine
        d.line((SPX, y, SPX, y + 58), fill=(196, 168, 120), width=5); d.line((SPX + 2, y + 2, SPX + 2, y + 58), fill=(120, 92, 58), width=1)
    return im
BASE = _base()

def _leaf():
    """soft leaf shadow plate, larger than the frame so it can drift"""
    w, h = W + 500, H + 300; m = Image.new("L", (w // 4, h // 4), 255); d = ImageDraw.Draw(m)
    for _ in range(46):
        x, y = rng.uniform(0, w / 4), rng.uniform(0, h / 4); a = rng.uniform(0, 3.14); L = rng.uniform(26, 60); q = L * 0.26; v = int(rng.uniform(214, 238))
        c, s = math.cos(a), math.sin(a)
        d.polygon([(x + c * L * u - s * q * k * math.sin(math.pi * (u + 1) / 2), y + s * L * u + c * q * k * math.sin(math.pi * (u + 1) / 2)) for k, us in ((1, np.linspace(-1, 1, 12)), (-1, np.linspace(1, -1, 12))) for u in us], fill=v)
    m = m.filter(ImageFilter.GaussianBlur(7)).resize((w, h), Image.BICUBIC)
    return Image.merge("RGB", (m.point(lambda v: min(255, v + 4)), m.point(lambda v: min(255, v + 5)), m))
LEAF = _leaf()
MOTE = [Image.new("RGBA", (z, z), (255, 244, 206, 0)) for z in (10, 16, 24)]
for m_ in MOTE:
    z = m_.size[0]; yy, xx = np.mgrid[0:z, 0:z]; r = np.hypot(xx - z / 2 + .5, yy - z / 2 + .5) / (z / 2)
    m_.putalpha(Image.fromarray((np.clip(1 - r, 0, 1) ** 1.5 * 210).astype("uint8")))
DUST = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(5, 16), rng.uniform(4, 12), rng.uniform(0, 6.28), int(rng.integers(0, 3))) for _ in range(46)]

# ---------- left page ----------
def stamp():
    w, h = 580, 196
    def fn(d, s, im):
        c = VERM + (255,)
        d.rounded_rectangle((5 * s, 5 * s, (w - 5) * s, (h - 5) * s), 12 * s, outline=c, width=6 * s)
        d.rounded_rectangle((15 * s, 15 * s, (w - 15) * s, (h - 15) * s), 7 * s, outline=c, width=2 * s)
        d.text((w / 2 * s, 56 * s), "進撃の巨人3 / Switch 2", font=nb(36 * s), fill=c, anchor="mm")
        d.line((40 * s, 90 * s, (w - 40) * s, 90 * s), fill=c, width=2 * s)
        d.text((w / 2 * s, 134 * s), "突然ゲームが終了する", font=fit("突然ゲームが終了する", sk, 54 * s, (w - 56) * s), fill=c, anchor="mm")
        a = np.asarray(im.getchannel("A"), float); hh, ww = a.shape      # uneven rubber ink
        n = np.clip(1.02 - np.clip(noise(ww, hh, 7, 1.0) - 0.42, 0, 1) * 1.3 - np.clip(noise(ww, hh, 60, 0.5), 0, 1) * 0.3, 0.5, 1)
        im.putalpha(Image.fromarray((a * n).clip(0, 255).astype("uint8")))
    return sprite("stamp", w, h, fn).rotate(2.2, expand=True, resample=Image.BICUBIC)

LY0, LSTEP = 378, 112
def _left_static():
    im = BASE.copy(); d = ImageDraw.Draw(im)
    sp = stamp(); im.paste(sp, (84, 74), sp)
    d.text((104, 330), "確認リスト", font=sk(38), fill=GREEN, anchor="lm"); put(im, rule(330, SOFT, 4), 316, 324)
    d.text((104, 970), "コーエーテクモのサポートが案内している", font=nm(25), fill=SOFT, anchor="lm"); d.text((104, 1002), "Switch 2共通の手順", font=nm(25), fill=SOFT, anchor="lm")
    return im
LEFT = _left_static()
def checklist(im, idx, t, tg, final=False):
    d = ImageDraw.Draw(im, "RGBA")
    for k, s in enumerate(STEPS):
        y = LY0 + k * LSTEP; cy = y + LSTEP / 2; cur = k == idx and not final; done = k < idx or final
        if cur:
            g = 0.5 + 0.5 * math.sin(tg * 2.6)
            d.rounded_rectangle((88, y + 8, 664, y + LSTEP - 8), 14, fill=GREEN + (int(34 + 26 * g),))
            d.rounded_rectangle((88, y + 8, 97, y + LSTEP - 8), 4, fill=GREEN + (255,))
        put(im, box_spr((GREEN if done or cur else SOFT) + (255,), 6 if cur else 4), 114, cy - 32)
        f = fit(f"{k + 1}. " + s["short"], sk if cur else sb, 42, 450)
        d.text((200, cy - 2), f"{k + 1}. " + s["short"], font=f, fill=(INK if cur else GREEN if done else SOFT) + (255,), anchor="lm")
        if done:
            fresh = (k == idx - 1) or (final and k == len(STEPS) - 1)
            put(im, tick_spr(ease((t - 0.35) / 0.55) if fresh else 1.0), 108, cy - 56)
        if k < 4: put(im, rule(540, (196, 172, 130), 20 + k), 108, y + LSTEP - 7)

# ---------- small moving ink sketches (top right) ----------
IX, IY = 1700, 200
def icon(im, kind, t, tg):
    I = INK + (255,); G = GREEN + (255,); V = VERM + (255,)
    def S(key, fn, x=0, y=0, w=220, h=220, a=1.0): put(im, sprite(("ic", key), w, h, fn), IX - w / 2 + x, IY - h / 2 + y, a)
    if kind == "up":       # tray with an arrow dropping in
        S("tray", lambda d, s, i: ink(d, [(40, 130), (40, 186), (180, 186), (180, 130)], 8, I, s, 1))
        S("arr", lambda d, s, i: (ink(d, [(110, 30), (110, 140)], 9, G, s, 2), ink(d, [(76, 108), (110, 146), (144, 108)], 9, G, s, 3)), 0, 9 * math.sin(tg * 3))
    elif kind == "pm":     # plus and minus keys pressed in turn
        a = (tg * 1.1) % 2 < 1
        S("plus", lambda d, s, i: (ink(d, arc_pts(110, 110, 46, -90, 275), 7, I, s, 4), ink(d, [(86, 110), (134, 110)], 9, G, s, 5, .5), ink(d, [(110, 86), (110, 134)], 9, G, s, 6, .5)), -52, 8 if a else 0)
        S("minus", lambda d, s, i: (ink(d, arc_pts(110, 110, 46, -90, 275), 7, I, s, 8), ink(d, [(86, 110), (134, 110)], 9, G, s, 9, .5)), 58, 0 if a else 8)
    elif kind == "pw":     # power mark, breathing ring
        S("pwr", lambda d, s, i: (ink(d, arc_pts(110, 118, 58, -52, 232), 10, I, s, 10), ink(d, [(110, 34), (110, 108)], 10, G, s, 11, .6)))
        g = (tg * 0.6) % 1
        q = int(g * 16); S(("halo", q), lambda d, s, i: ink(d, arc_pts(110, 112, 72 + 26 * q / 16, -90, 270), 3, GREEN + (int(170 * (1 - q / 16)),), s, 12, .8))
    elif kind == "mg":     # sheet and a glass moving over it
        S("sheet", lambda d, s, i: (ink(d, [(56, 24), (148, 24), (166, 44), (166, 196), (56, 196), (56, 22)], 7, I, s, 13), [ink(d, [(78, y), (144, y)], 4, SOFT + (255,), s, y, .8) for y in (66, 96, 126, 156)]))
        S("glass", lambda d, s, i: (d.ellipse((62 * s, 62 * s, 134 * s, 134 * s), fill=(255, 250, 232, 120)), ink(d, arc_pts(98, 98, 38, -90, 272), 8, G, s, 14), ink(d, [(126, 126), (164, 166)], 12, G, s, 15, .6)), 18 + 26 * math.sin(tg * 1.7), 6 + 34 * math.sin(tg * 1.1))
    else:                  # box with a turning arrow
        S("box5", lambda d, s, i: (ink(d, [(48, 92), (172, 92), (172, 194), (48, 194), (48, 90)], 8, I, s, 16), ink(d, [(48, 92), (72, 62), (148, 62), (172, 92)], 6, I, s, 17)))
        q = int((tg * 14) % 36)
        def fn(d, s, i):
            a = q * 10; ink(d, arc_pts(60, 60, 30, a, a + 280, 40), 7, G, s, 18, .5); e = math.radians(a + 288); x, y = 60 + 30 * math.cos(e), 60 + 30 * math.sin(e); tx, ty = -math.sin(e), math.cos(e); nx, ny = math.cos(e), math.sin(e)
            d.polygon([((x + tx * 16) * s, (y + ty * 16) * s), ((x + nx * 13) * s, (y + ny * 13) * s), ((x - nx * 13) * s, (y - ny * 13) * s)], fill=G)
        put(im, sprite(("ic5", q), 120, 120, fn), IX - 60, IY - 27)

# ---------- right page ----------
RX0, RX1 = 760, 1800
SLH, KEYH = 88, 142
def slip(text):
    f = fit(text, nb, 46, RX1 - RX0 - 60); w = int(tl(text, f)) + 52; sz = f.size
    def fn(d, s, im):
        d.rectangle((4 * s, 6 * s, (w + 4) * s, (SLH + 4) * s), fill=(70, 46, 24, 70))
        d.rectangle((0, 0, w * s, (SLH - 4) * s), fill=SLIP + (255,))
        ink(d, [(3, 3), (w - 3, 3), (w - 3, SLH - 7), (3, SLH - 7), (3, 2)], 2.4, SOFT + (255,), s, w, 0.7)
        d.text((w / 2 * s, (SLH / 2 - 4) * s), text, font=nb(sz * s), fill=INK + (255,), anchor="mm")
    return sprite(("slip", text), w + 8, SLH + 6, fn, 2)
def layout(s):
    """flow: slips wrap, the key item sits alone on its own large line"""
    L = []; line = []; x = RX0
    for k, (txt, cue, key) in enumerate(s["path"]):
        w = min(RX1 - RX0, int(tl(txt, sk(82))) + 60) if key else slip(txt).size[0]
        lead = 46 if k else 0
        if line and (key or line[-1][3] or x + lead + w > RX1): L.append(line); line = []; x = RX0
        line.append((k, x + lead, w, key)); x += lead + w + 12
    L.append(line)
    hs = [KEYH if l[0][3] else SLH for l in L]; free = 826 - 344 - sum(hs); gap = min(46, free / max(1, len(L) - 1)) if len(L) > 1 else 0
    y = 344 + max(0, (free - gap * (len(L) - 1)) / 2); out = {}
    for l, h in zip(L, hs):
        for k, x, w, key in l: out[k] = (x, y, w, key)
        y += h + gap
    assert y - gap <= 850, (s["title"], y)
    return out

def right_page(im, i, t, D, tg):
    s = STEPS[i]; d = ImageDraw.Draw(im, "RGBA")
    put(im, ring(i + 1, 66, GREEN, True), RX0 - 6, 118)
    f = fit(s["title"], sk, 86, IX - 150 - (RX0 + 170)); d.text((RX0 + 172, 192), s["title"], font=f, fill=INK + (255,), anchor="lm")
    icon(im, s["icon"], t, tg); put(im, rule(RX1 - RX0, INK, 40 + i), RX0, 306)
    for k, (txt, cue, key) in enumerate(s["path"]):
        x, y, w, _ = s["lay"][k]; tk = s["cues"][k] - 0.12
        q = 1.0 if tk <= 0 else ease((t - tk) / 0.38)
        if q <= 0: continue
        dx = 150 * (1 - q)
        if k: put(im, chev(), x - 42 + dx, y + ((KEYH - 30) if key else SLH) / 2 - 27, q)
        if key:
            g = 0.5 + 0.5 * math.sin(tg * 4.2); br = brush_spr(w); p = ease((t - tk - 0.3) / 0.55)
            if p > 0: put(im, br.crop((0, 0, max(1, int(w * p)), 46)), x - 4, y + 100 - 6, 0.62 + 0.38 * g)
            d.text((x + 10 + dx, y + 56), txt, font=fit(txt, sk, 82, RX1 - x - 20), fill=INK + (int(255 * q),), anchor="lm")
        else: put(im, slip(txt), x + dx, y, q)
    txt, _ = s["note"]; q = ease((t - s["ncue"] + 0.1) / 0.5)
    if q > 0:
        y = 908; d.rectangle((RX0 + 4, y - 32, RX0 + 12, y - 32 + 64 * q), fill=GREEN + (255,))
        d.text((RX0 + 34, y - 2), txt, font=fit(txt, sb, 42, RX1 - RX0 - 50), fill=GREEN + (int(255 * q),), anchor="lm")

def outro_page(im, t, D, tg):
    d = ImageDraw.Draw(im, "RGBA"); cx = (RX0 + RX1) / 2
    d.text((cx, 190), "何番で直りましたか？", font=fit("何番で直りましたか？", sk, 98, RX1 - RX0), fill=INK + (255,), anchor="mm")
    put(im, rule(RX1 - RX0, INK, 60), RX0, 286); hot = int(t / 0.6) % 5
    for k in range(5):
        q = 1.0 if t < 0 else back((t - 0.25 - k * 0.12) / 0.4) if t > 0.25 + k * 0.12 else 0
        if q > 0: put(im, ring(k + 1, 74, GREEN, k == hot), cx - 480 + k * 198, 370 + 50 * (1 - q) - (10 if k == hot else 0), min(1, q))
    d.text((cx, 612), "コメントで教えてください", font=sb(56), fill=GREEN + (255,), anchor="mm")
    br = brush_spr(700); put(im, br.crop((0, 0, max(1, int(700 * ease((t - 0.8) / 0.8))), 46)), cx - 350, 646, 0.7 + 0.3 * math.sin(tg * 4.2) ** 2 if t > 0.8 else 0)
    d.rounded_rectangle((RX0 + 40, 750, RX1 - 40, 926), 10, fill=SLIP + (190,), outline=SOFT + (255,), width=3)
    d.text((cx, 800), "それでも直らない時は、コーエーテクモの", font=nb(38), fill=INK + (255,), anchor="mm")
    d.text((cx, 868), "お問い合わせフォームへ（support.gamecity.ne.jp）", font=fit("お問い合わせフォームへ（support.gamecity.ne.jp）", nb, 40, 880), fill=INK + (255,), anchor="mm")

# ---------- compose ----------
LAST = {"im": None}
def finish(im, tg):
    ox = int(250 + 240 * math.sin(tg * 0.10)); oy = int(150 + 140 * math.sin(tg * 0.075 + 1))
    im = ImageChops.multiply(im, LEAF.crop((ox, oy, ox + W, oy + H)))
    for x, y, vx, vy, ph, z in DUST:
        X = (x + vx * tg + 14 * math.sin(tg * 0.7 + ph)) % W; Y = (y - vy * tg) % H
        put(im, MOTE[z], X, Y, 0.35 + 0.3 * math.sin(tg * 1.3 + ph))
    f = tg / max(1, kp.STATE.get("total", 60)); z = 1 / (1.0 + 0.022 * f); mx = W * (1 - z) / 2 + 3 * math.sin(tg * 0.3) * f; my = H * (1 - z) / 2
    return im.transform((W, H), Image.AFFINE, (z, 0, mx, 0, z, my), Image.BICUBIC)
def turn(new, old, t):
    """old right page folds over towards the spine"""
    T = 0.5
    if t >= T or old is None: return new
    p = ease(t / T); e = int(PX1 - (PX1 - SPX) * p)
    if e - SPX > 4: new.paste(old.crop((SPX, 0, e, H)), (SPX, 0))
    cw = int(300 * math.sin(math.pi * min(1, p * 0.95 + 0.05))) ; x0 = max(SPX, e - cw)
    if e - x0 > 6:
        u = np.linspace(0, 1, e - x0); sh = 226 + 24 * np.sin(u * 3.0) - 60 * u ** 6 - 46 * (1 - u) ** 5
        arr = np.repeat((sh[None, :, None] * np.array((1.0, 0.94, 0.80))[None, None]), PY1 - PY0, 0).clip(0, 255).astype("uint8")
        new.paste(Image.fromarray(arr), (x0, PY0))
    sw = min(90, PX1 - e)
    if sw > 2:
        a = np.repeat((np.linspace(1, 0, sw) ** 2 * 120)[None], PY1 - PY0, 0).astype("uint8"); new.paste(Image.new("RGB", (sw, PY1 - PY0), (40, 24, 10)), (e, PY0), Image.fromarray(a))
    return new
def step_drawer(i):
    def draw(t, D, tg):
        im = LEFT.copy(); checklist(im, i, t, tg); right_page(im, i, t, D, tg)
        im = turn(im, LAST["im"] if i else None, t)
        if t > 1: LAST["im"] = im
        return finish(im, tg)
    return draw
def outro(t, D, tg):
    im = LEFT.copy(); checklist(im, 5, t, tg, True); outro_page(im, t, D, tg)
    return finish(turn(im, LAST["im"], t), tg)

# ---------- music ----------
def bed_flute(tt):
    n = len(tt); out = np.zeros(n); r = np.random.default_rng(3); tot = n / SR
    chords = ((73.42, 146.83, 220.0, 293.66), (58.27, 146.83, 233.08, 293.66), (87.31, 130.81, 220.0, 261.63), (65.41, 130.81, 196.0, 329.63)); bar = 4.8
    def add(sig, at):
        a = int(at * SR)
        if a < n: b = min(n, a + len(sig)); out[a:b] += sig[:b - a]
    for k in range(int(tot / bar) + 1):
        t = np.arange(int((bar + 1.2) * SR)) / SR; env = np.minimum(1, t / 1.2) * np.minimum(1, (t[-1] - t) / 1.2)
        add(sum(np.sin(2 * np.pi * f * (1 + 0.0015 * j) * t) * w for j, (f, w) in enumerate(zip(chords[k % 4], (.30, .14, .10, .07)))) * env, k * bar)
        for j, at in enumerate((0, 1.2, 2.4, 3.6)):     # sparse plucks
            t2 = np.arange(int(1.6 * SR)) / SR; f = chords[k % 4][1 + (j + k) % 3] * 2
            add((np.sin(2 * np.pi * f * t2) + 0.35 * np.sin(4 * np.pi * f * t2) * np.exp(-t2 * 5)) * np.exp(-t2 * 4.2) * np.minimum(1, t2 / 0.006) * 0.13, k * bar + at)
    mel = ((587.33, 2.4), (698.46, 1.2), (783.99, 1.2), (880.0, 3.6), (783.99, 1.2), (698.46, 2.4), (587.33, 1.2), (523.25, 1.2), (659.26, 3.6), (0, 1.2),
           (440.0, 1.2), (587.33, 2.4), (698.46, 1.2), (587.33, 2.4), (523.25, 2.4), (698.46, 1.8), (659.26, .6), (587.33, 2.4), (523.25, 3.6), (0, 1.2))
    at = 1.2; k = 0
    while at < tot:
        f, L = mel[k % len(mel)]; k += 1
        if f:
            t = np.arange(int((L + 0.25) * SR)) / SR; vib = 0.006 * np.minimum(1, t / 0.9) * np.sin(2 * np.pi * 4.8 * t)
            ph = 2 * np.pi * np.cumsum(f * (1 + vib)) / SR; env = np.minimum(1, t / 0.14) * np.minimum(1, (t[-1] - t) / 0.3)
            br = np.convolve(r.normal(0, 1, len(t)), np.ones(6) / 6, "same") * 0.035
            add((np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph) + br) * env * 0.26, at)
        at += L
    return out / np.abs(out).max()

# ---------- narration timing ----------
LEAD0, LEAD = 0.05, 0.3
def cues(s, a, lead):
    """time of each cue word = share of phonemes spoken before it"""
    g = lambda x: len((lambda r: r[0] if isinstance(r, tuple) else r)(kp._G(x))) if x else 0
    tot = g(s["say"]); D = len(a) / SR
    def at(c):
        if c is None: return 0.0
        j = s["say"].find(c); assert j >= 0, c
        return lead + D * g(s["say"][:j]) / tot
    s["cues"] = [at(c) for _, c, _ in s["path"]]; s["ncue"] = at(s["note"][1])

if __name__ == "__main__":
    for s in STEPS: s["lay"] = layout(s)
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "frames":
        kp.STATE["total"] = 58
        for s in STEPS: s["cues"] = [0.3 * k for k in range(len(s["path"]))]; s["ncue"] = 2
        for i in range(5): step_drawer(i)(6.0, 11, 6 + i * 11).save(f"{O}/test_{i + 1}.jpg", quality=88)
        LAST["im"] = LEFT; step_drawer(1)(0.22, 11, 11).save(f"{O}/test_turn.jpg"); outro(3, 8, 55).save(f"{O}/test_6.jpg", quality=88); sys.exit()
    segs = []
    for i, s in enumerate(STEPS):
        a = say(s["say"], VOICE, SPEED, "JA"); lead = LEAD if i else LEAD0; cues(s, a, lead); segs.append(seg(a, lead, 0.25))
        print(i + 1, round(len(a) / SR, 1), [round(c, 1) for c in s["cues"]], round(s["ncue"], 1))
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), LEAD, 1.4))
    print("total", round(sum(len(a) for a in segs) / SR, 1))
    if mode == "voice": sf.write(f"{O}/voice.wav", np.concatenate(segs), SR); sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(5)] + [outro], bed_flute, -25)
    print(out, round(tot, 2), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
