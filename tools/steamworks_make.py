"""Steam-age daylight workshop theme (レイトン教授と蒸気の新世界 ver.1.0.2 変更点, Switch 2 / Switch). Japanese.
Usage: steamworks_make.py [thumb]
Look: warm morning light on cream parchment, faint sepia gear engravings behind the text, brass and copper gears, a copper
pipe along the foot and up the right edge, soft white steam. Dark sepia Noto Serif CJK, one teal accent, green = done only.
Layout: TOP-LEFT a riveted brass nameplate with version + game name for the whole video. LEFT two thirds: title, then a
board of PUZZLE TILES (3 chapter tiles / 2 wide tiles / 3 fix tiles / 2x2 route tiles / 4 recap strips), key plate, note
at the foot. RIGHT a big pressure gauge as step counter (needle jumps one quarter per part) above a meshing gear train.
Motion: tiles FLIP from a "?" back to their face exactly when the narration names them (sentences are voiced separately, so
cues are measured, not guessed); key item gets a pulsing teal frame; gears mesh and turn, steam drifts, paper pans slowly.
Music: music-box waltz in 3/4 (F major), soft pizzicato bass on beat one.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "layton_jouki_update_102_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)
def sb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)

W, H = 1920, 1080
SEPIA = (56, 34, 18); SEPIA2 = (112, 78, 46); CREAM = (255, 249, 233); CARD = (255, 250, 236)
TEAL = (0, 116, 120); DONE = (52, 132, 66); BRASS = (205, 160, 78); BRASSD = (128, 88, 34); COPPER = (190, 108, 66)
VOICE, SPEED = "jf_alpha", 1.26
GAME = "レイトン教授と蒸気の新世界"

# say = sentences (each voiced on its own); cue = (sentence, fraction inside it) for each tile
STEPS = [
    dict(title="第3章の終わりまで撮影できる", key="本体のキャプチャー機能で撮影OK", kind="chap",
         note="投稿する前に、公式の「投稿ガイドライン」を確認",
         cues=[(1, 0.45), (1, 0.55), (1, 0.65)], kcue=(1, 0.8), ncue=(2, 0.45),
         say=["レイトン教授と蒸気の新世界、バージョン、イッテンゼロテンニ。",
              "スイッチで撮影できる範囲が、第三章の終わりまで広がりました。",
              "好きな場面を残せますが、投稿する前に、公式の投稿ガイドラインを確認しましょう。"]),
    dict(title="一部のナゾを手直し", key="一部のナゾで文章とイラストを調整", kind="puz",
         note="PS5・Steam版の ver.1.0.2 にも入っている調整です",
         cues=[(0, 0.42), (0, 0.6)], kcue=(0, 0.78), ncue=(1, 0.0),
         say=["続いて、一部のナゾで、文章とイラストが調整されました。",
              "ピーエスファイブやスチームと同じ調整です。"]),
    dict(title="Switch 2版の不具合を修正", key=None, kind="fix",
         note="更新後に「解いたナゾ」などの数が変わることがあります",
         cues=[(1, 0.0), (2, 0.25), (3, 0.1)], kcue=(4, 0.0), ncue=(4, 0.1),
         say=["スイッチツー版では、おもに三つの不具合を修正。", "エイチディーアールをオンにした時の、色の表示。",
              "日刊ナゾ通信の分が、解いたナゾや見つけたナゾの数に混ざる問題。", "そして、一部のイベントシーンの表示です。",
              "更新後に数字が変わったら、この修正の影響かもしれません。"]),
    dict(title="更新のやり方", key=None, kind="route",
         note="ソフト名の下の数字が「1.0.2」なら更新済み",
         cues=[(0, 0.2), (0, 0.72), (1, 0.0), (1, 0.35)], kcue=(1, 0.7), ncue=(2, 0.0),
         say=["更新は、ホームメニューでソフトにカーソルを合わせて、プラスボタン。", "ソフトの更新、インターネットで更新、と進みます。",
              "ソフト名の下の数字が、イッテンゼロテンニなら完了です。"]),
]
OUTRO = ["ピーエスファイブとスチームは、十二月十七日に配信済みです。", "機種ごとの違いは、概要欄のブログへ。", "気づいた変化を、コメントで教えてください。"]

rng = np.random.default_rng(102)
SS = 2

# ---------- paper + daylight ----------
def _paper(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype("float32"); yy /= h; xx /= w
    g = np.clip(1 - np.hypot((xx - 0.22) * 1.1, (yy - 0.05) * 1.0), 0, 1) ** 1.3
    base = np.array((236, 214, 172), "float32"); lite = np.array((255, 247, 226), "float32")
    a = base + (lite - base) * g[..., None]
    beam = 0
    for c0, wd in ((0.18, 0.06), (0.42, 0.09), (0.70, 0.05)):           # window light falling to the right
        beam = beam + np.exp(-(((xx - yy * 0.45) - c0) / wd) ** 2)
    a += beam[..., None] * np.array((9, 8, 5), "float32")
    lo = Image.fromarray((rng.random((h // 24, w // 24)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    a += (np.asarray(lo, "float32")[..., None] / 255 - 0.5) * 9 + rng.normal(0, 1.5, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
PAPER = _paper(2100, 1181)

# ---------- gears ----------
def gear_pts(cx, cy, r, n, add):
    p = []; st = 2 * math.pi / n
    for k in range(n):
        a = k * st
        for off, rr in ((-0.27, r - add), (-0.15, r + add), (0.15, r + add), (0.27, r - add)):
            p.append((cx + rr * math.cos(a + off * st), cy + rr * math.sin(a + off * st)))
    return p
def gear(r, n, col, spokes=5, add=None, label=None):
    """tooth centre at angle 0; r = pitch radius"""
    add = add or r * 2 / n; s = SS; half = int(r + add + 6); c = half * s; sz = c * 2
    m = Image.new("L", (sz, sz), 0); d = ImageDraw.Draw(m)
    d.polygon(gear_pts(c, c, r * s, n, add * s), fill=255)
    ri, rh = r * 0.70, r * 0.30
    d.ellipse((c - ri * s, c - ri * s, c + ri * s, c + ri * s), fill=0)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes; dx, dy = math.cos(a), math.sin(a); w0, w1 = r * 0.13 * s, r * 0.085 * s
        e = (ri + 4) * s
        d.polygon([(c - dy * w0, c + dx * w0), (c + dx * e - dy * w1, c + dy * e + dx * w1), (c + dx * e + dy * w1, c + dy * e - dx * w1), (c + dy * w0, c - dx * w0)], fill=255)
    d.ellipse((c - rh * s, c - rh * s, c + rh * s, c + rh * s), fill=255)
    yy, xx = np.mgrid[0:sz, 0:sz].astype("float32"); rad = np.hypot(xx - c, yy - c) / (r * s)
    shade = 0.94 + 0.10 * np.cos(rad * 22) * 0.5 + 0.08 * (rad < 0.98)
    a = np.clip(np.array(col, "float32") * shade[..., None], 0, 255).astype("uint8")
    im = Image.fromarray(a).convert("RGBA"); im.putalpha(m)
    edge = m.filter(ImageFilter.MinFilter(9)); rim = Image.new("RGBA", (sz, sz), tuple(int(v * 0.58) for v in col) + (255,))
    rim.putalpha(m); rim.paste(im, (0, 0), edge); d = ImageDraw.Draw(rim)
    dk = tuple(int(v * 0.55) for v in col); hi = tuple(min(255, int(v * 1.22)) for v in col)
    d.ellipse((c - r * .86 * s, c - r * .86 * s, c + r * .86 * s, c + r * .86 * s), outline=hi, width=2 * s)
    d.ellipse((c - rh * .62 * s, c - rh * .62 * s, c + rh * .62 * s, c + rh * .62 * s), fill=hi, outline=dk, width=2 * s)
    d.ellipse((c - rh * .24 * s, c - rh * .24 * s, c + rh * .24 * s, c + rh * .24 * s), fill=dk)
    for k in range(spokes):
        a = 2 * math.pi * (k + .5) / spokes; x, y = c + r * .78 * s * math.cos(a), c + r * .78 * s * math.sin(a); q = r * .035 * s
        d.ellipse((x - q, y - q, x + q, y + q), fill=dk)
    return rim.resize((half * 2, half * 2), Image.LANCZOS)
def shadow_of(im, blur=9, op=0.32, pad=0):
    a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0); a.paste(im.getchannel("A"), (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op)); s = Image.new("RGBA", a.size, (70, 40, 16, 0)); s.putalpha(a); return s
def put_gear(im, g, cx, cy, ang, sh=None):
    if sh: im.paste(sh, (int(cx - sh.width / 2 + 8), int(cy - sh.height / 2 + 12)), sh)
    r = g.rotate(-math.degrees(ang), resample=Image.BICUBIC); im.paste(r, (int(cx - g.width / 2), int(cy - g.height / 2)), r)
def mesh(phi1, n1, th, n2): return th + math.pi + (math.pi - (phi1 - th) * n1) / n2

GA, GB, GC = gear(180, 24, BRASS, 6, 13), gear(120, 16, COPPER, 5, 13), gear(90, 12, (214, 178, 102), 4, 13)
SA, SB, SC = [shadow_of(g, pad=30) for g in (GA, GB, GC)]
PA = (1500, 800); PB = (PA[0] + 301 * math.cos(-0.435), PA[1] + 301 * math.sin(-0.435)); PC = (PB[0] + 211 * math.cos(1.44), PB[1] + 211 * math.sin(1.44))
def faint(r, n, sp, op):
    g = gear(r, n, (150, 108, 62), sp); g.putalpha(g.getchannel("A").point(lambda v: int(v * op))); return g
F1, F2 = faint(330, 30, 6, 0.10), faint(220, 20, 5, 0.09)

# ---------- pipes (static sprite) ----------
def _hgrad(w, h, col, vert=False):
    n = w if vert else h; t = np.linspace(0, 1, n)
    k = 0.55 + 0.75 * np.exp(-((t - 0.32) / 0.2) ** 2) + 0.12 * t
    a = np.clip(np.array(col)[None] * k[:, None], 0, 255)
    a = np.repeat(a[None] if vert else a[:, None], h if vert else w, axis=0 if vert else 1)
    return Image.fromarray(a.astype("uint8"))
def _pipes():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.paste(_hgrad(W, 34, COPPER), (0, 1026)); im.paste(_hgrad(30, 1030, COPPER, True), (1882, 0))
    for x in (90, 640, 1180, 1330): im.paste(_hgrad(30, 50, BRASS), (x, 1018))
    for y in (150, 600): im.paste(_hgrad(46, 30, BRASS, True), (1874, y))
    im.paste(_hgrad(60, 58, BRASS), (1860, 1014))
    for x in (1240,): im.paste(_hgrad(26, 40, BRASS, True), (x, 990)); im.paste(_hgrad(44, 12, BRASS), (x - 9, 982))
    im.paste(_hgrad(26, 40, BRASS, True), (30, 990)); im.paste(_hgrad(44, 12, BRASS), (21, 982))
    sh = shadow_of(im, 8, 0.3); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.paste(sh, (4, 8), sh); o.alpha_composite(im); return o
PIPES = _pipes()

# ---------- steam ----------
def _puffs():
    out = []
    for v in range(3):
        r = np.random.default_rng(40 + v); m = Image.new("L", (240, 240), 0); d = ImageDraw.Draw(m)
        for _ in range(9):
            x, y, q = 120 + r.normal(0, 30), 120 + r.normal(0, 24), r.uniform(26, 48); d.ellipse((x - q, y - q, x + q, y + q), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(20)); row = []
        for k in range(48):
            f = k / 47; s = int(50 + 210 * f ** 0.8); al = 0.85 * min(1, f / 0.12) * (1 - f) ** 1.2
            p = Image.new("RGBA", (s, s), (255, 255, 255, 0)); p.putalpha(m.resize((s, s), Image.BILINEAR).point(lambda q: int(q * al))); row.append(p)
        out.append(row)
    return out
PUFF = _puffs()
def steam(im, tg, x, y, rate=0.55, life=4.2, drift=46, rise=62, ph=0.0):
    k0 = int(math.floor((tg + ph) / rate))
    for k in range(k0 - int(life / rate), k0 + 1):
        age = tg + ph - k * rate
        if age < 0 or age >= life: continue
        f = age / life; p = PUFF[k % 3][int(f * 47)]
        xx = x + drift * age + 16 * math.sin(age * 1.7 + k); yy = y - rise * age * (1 - 0.35 * f)
        im.paste(p, (int(xx - p.width / 2), int(yy - p.height / 2)), p)

# ---------- brass nameplate ----------
def _plate(done):
    w, h = 1230, 158; s = SS; im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * s - 1, h * s - 1), 20 * s, fill=255)
    t = np.linspace(0, 1, h * s)[:, None]; x = np.linspace(0, 1, w * s)[None]
    k = 1.10 - 0.26 * t + 0.13 * np.exp(-(((x - t * 0.12) - 0.3) / 0.07) ** 2)
    a = np.clip(np.array((226, 184, 102), "float32") * k[..., None] + np.random.default_rng(1).normal(0, 2.4, (h * s, 1, 1)), 0, 255)
    im.paste(Image.fromarray(a.astype("uint8")), (0, 0), m); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), 20 * s, outline=BRASSD, width=4 * s)
    d.rounded_rectangle((11 * s, 11 * s, (w - 11) * s, (h - 11) * s), 12 * s, outline=(156, 110, 46), width=2 * s)
    for rx in (30, w - 30):
        for ry in (30, h - 30):
            d.ellipse(((rx - 9) * s, (ry - 9) * s, (rx + 9) * s, (ry + 9) * s), fill=(150, 106, 46)); d.ellipse(((rx - 7) * s, (ry - 8) * s, (rx + 4) * s, (ry + 3) * s), fill=(246, 216, 146))
    def T(x, y, tx, f, col):
        d.text((x * s, (y + 2) * s), tx, font=f, fill=(250, 222, 156), anchor="lm"); d.text((x * s, y * s), tx, font=f, fill=col, anchor="lm")
    f = fit("ver.1.0.2", bk, 100 * s, 420 * s); T(60, h / 2 - 5, "ver.1.0.2", f, SEPIA)
    d.line((508 * s, 30 * s, 508 * s, (h - 30) * s), fill=BRASSD, width=3 * s)
    T(536, 54, GAME, fit(GAME, bk, 50 * s, 640 * s), SEPIA)
    T(536, 111, "Switch 2 / Switch ・ 12月21日配信", fit("Switch 2 / Switch ・ 12月21日配信", sb, 34 * s, 640 * s), SEPIA)
    im = im.resize((w, h), Image.LANCZOS)
    o = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); o.paste(im, (20, 14), im); sh = shadow_of(o, 8, 0.45); r = Image.new("RGBA", o.size, (0, 0, 0, 0)); r.paste(sh, (0, 8), sh); r.alpha_composite(o); return r
PLATE = _plate(False)

# ---------- pressure gauge ----------
GX, GY, GR = 1606, 292, 236
A0, SWEEP = math.radians(135), math.radians(270)      # y-down angles, clockwise
def _gauge(idx, done_all=False):
    s = SS; n = GR * 2 + 20; c = n * s / 2; im = Image.new("RGBA", (n * s, n * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def E(r, **k): d.ellipse((c - r * s, c - r * s, c + r * s, c + r * s), **k)
    E(GR, fill=(120, 82, 32)); E(GR - 4, fill=(222, 180, 98)); E(GR - 14, fill=(184, 138, 62)); E(GR - 24, fill=(120, 82, 32)); E(GR - 28, fill=(255, 251, 239))
    for k in range(12):
        a = 2 * math.pi * k / 12 + .26; x, y = c + (GR - 14) * s * math.cos(a), c + (GR - 14) * s * math.sin(a); d.ellipse((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), fill=(132, 92, 38))
    R = GR - 44
    for k in range(4):
        a = math.degrees(A0 + SWEEP * k / 4) + 1.6; b = math.degrees(A0 + SWEEP * (k + 1) / 4) - 1.6
        col = DONE if (k < idx or done_all) else (TEAL if k == idx else (222, 205, 170))
        d.arc((c - R * s, c - R * s, c + R * s, c + R * s), a, b, fill=col, width=30 * s)
        am = math.radians((a + b) / 2); x, y = c + (R - 62) * s * math.cos(am), c + (R - 62) * s * math.sin(am)
        d.text((x, y), str(k + 1), font=bk(46 * s), fill=col if (k <= idx or done_all) else (176, 150, 110), anchor="mm")
    for k in range(21):
        a = A0 + SWEEP * k / 20; r0, r1 = R - 33, R - (46 if k % 5 == 0 else 40)
        d.line((c + r0 * s * math.cos(a), c + r0 * s * math.sin(a), c + r1 * s * math.cos(a), c + r1 * s * math.sin(a)), fill=SEPIA, width=(4 if k % 5 == 0 else 2) * s)
    d.text((c, c + 132 * s), "全部確認" if done_all else f"{idx + 1} / 4", font=bk((44 if done_all else 54) * s), fill=DONE if done_all else SEPIA, anchor="mm")
    im = im.resize((n, n), Image.LANCZOS); sh = shadow_of(im, 10, 0.4); o = Image.new("RGBA", (n + 30, n + 30), (0, 0, 0, 0)); o.paste(sh, (6, 14), sh); o.alpha_composite(im); return o
GAUGE = [_gauge(i) for i in range(4)] + [_gauge(4, True)]
def _needle():
    s = SS; n = 340; c = n * s / 2; im = Image.new("RGBA", (n * s, n * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(c - 44 * s, c - 9 * s), (c - 44 * s, c + 9 * s), (c + 104 * s, c + 1.5 * s), (c + 104 * s, c - 1.5 * s)], fill=(150, 44, 30))
    d.ellipse((c - 20 * s, c - 20 * s, c + 20 * s, c + 20 * s), fill=(184, 138, 62), outline=SEPIA, width=3 * s); return im.resize((n, n), Image.LANCZOS)
NEEDLE = _needle()
def gauge(im, idx, t, tg):
    g = GAUGE[idx]; im.paste(g, (GX - GR - 10, GY - GR - 10), g)
    v0, v1 = (idx - 0.5) / 4 if idx else 0.0, (idx + 0.5) / 4
    if idx == 4: v0, v1 = 3.5 / 4, 1.0
    v = v0 + (v1 - v0) * back(t / 0.9) + 0.004 * math.sin(tg * 11) + 0.003 * math.sin(tg * 5.3)
    r = NEEDLE.rotate(-math.degrees(A0 + SWEEP * min(1.01, v)), resample=Image.BICUBIC); im.paste(r, (GX - 170, GY - 170), r)

# ---------- puzzle tiles ----------
def tile_base(w, h, fill=CARD, border=BRASS):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), 18 * s, fill=fill, outline=BRASSD, width=3 * s)
    d.rounded_rectangle((8 * s, 8 * s, (w - 8) * s, (h - 8) * s), 12 * s, outline=border, width=3 * s); return im, d
def tile_back(w, h):
    im, d = tile_base(w, h, (178, 126, 74), (222, 182, 108)); s = SS; cx, cy = w * s / 2, h * s / 2; q = min(w, h) * 0.32 * s
    d.polygon(gear_pts(cx, cy, q, 14, q * .1), fill=(222, 182, 108)); d.ellipse((cx - q * .78, cy - q * .78, cx + q * .78, cy + q * .78), fill=(178, 126, 74))
    d.text((cx, cy), "?", font=bk(int(q * 1.15)), fill=(255, 236, 190), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)
def camera(d, cx, cy, u, col):
    d.rounded_rectangle((cx - 60 * u, cy - 36 * u, cx + 60 * u, cy + 42 * u), 12 * u, fill=col); d.polygon([(cx - 28 * u, cy - 36 * u), (cx - 18 * u, cy - 54 * u), (cx + 18 * u, cy - 54 * u), (cx + 28 * u, cy - 36 * u)], fill=col)
    d.ellipse((cx - 28 * u, cy - 25 * u, cx + 28 * u, cy + 31 * u), fill=CARD); d.ellipse((cx - 17 * u, cy - 14 * u, cx + 17 * u, cy + 20 * u), fill=col); d.ellipse((cx + 40 * u, cy - 28 * u, cx + 50 * u, cy - 18 * u), fill=CARD)
def tag(d, cx, cy, tx, col, size):
    f = sb(size); w = tl(tx, f); d.rounded_rectangle((cx - w / 2 - size * .7, cy - size * .75, cx + w / 2 + size * .7, cy + size * .75), size * .35, fill=col); d.text((cx, cy - size * .04), tx, font=f, fill=(255, 255, 255), anchor="mm")
def lines_txt(d, cx, y, ls, ff, size, maxw, gap, col=SEPIA):
    f = min((fit(l, ff, size, maxw) for l in ls), key=lambda q: q.size)
    for k, l in enumerate(ls): d.text((cx, y + k * gap), l, font=f, fill=col, anchor="mm")

TX0, TX1, TY0 = 60, 1290, 356
def tiles_for(kind):
    s = SS; out = []
    if kind == "chap":
        w, h = 390, 330
        for k in range(3):
            im, d = tile_base(w, h); d.text((w * s / 2, 64 * s), f"第{k + 1}章", font=bk(76 * s), fill=SEPIA, anchor="mm")
            camera(d, w * s / 2, 184 * s, 0.95 * s, TEAL); tag(d, w * s / 2, 278 * s, "終わりまでOK" if k == 2 else "撮影OK", TEAL, 34 * s); out.append((im, TX0 + k * 420, TY0))
    elif kind == "puz":
        w, h = 600, 330
        for k in range(2):
            im, d = tile_base(w, h); x0, y0 = 50 * s, 60 * s
            if k == 0:                                   # sheet of text with a pencil mark
                d.rounded_rectangle((x0, y0, x0 + 170 * s, y0 + 210 * s), 10 * s, fill=(246, 230, 194), outline=SEPIA2, width=4 * s)
                for j, q in enumerate((1, .85, 1, .6, .9)): d.line((x0 + 24 * s, y0 + (36 + j * 34) * s, x0 + (24 + 122 * q) * s, y0 + (36 + j * 34) * s), fill=TEAL if j == 2 else SEPIA2, width=8 * s)
            else:                                        # framed picture
                d.rounded_rectangle((x0, y0 + 14 * s, x0 + 200 * s, y0 + 194 * s), 8 * s, fill=(214, 232, 226), outline=SEPIA2, width=8 * s)
                d.ellipse((x0 + 130 * s, y0 + 42 * s, x0 + 168 * s, y0 + 80 * s), fill=(236, 178, 66)); d.polygon([(x0 + 8 * s, y0 + 186 * s), (x0 + 72 * s, y0 + 88 * s), (x0 + 130 * s, y0 + 186 * s)], fill=TEAL)
                d.polygon([(x0 + 88 * s, y0 + 186 * s), (x0 + 142 * s, y0 + 116 * s), (x0 + 192 * s, y0 + 186 * s)], fill=(70, 150, 146))
            lb = ("文章", "イラスト")[k]; d.text((420 * s, 128 * s), lb, font=fit(lb, bk, 88 * s, 300 * s), fill=SEPIA, anchor="mm"); tag(d, 420 * s, 232 * s, "調整", TEAL, 42 * s)
            out.append((im, TX0 + k * 630, TY0))
    elif kind == "fix":
        w, h = 390, 440
        for k in range(3):
            im, d = tile_base(w, h); cx = w * s / 2
            if k == 0:
                for j, c in enumerate(((214, 84, 62), (238, 172, 58), (92, 162, 92), (40, 140, 150), (92, 88, 156))): d.rectangle((cx + (-130 + j * 52) * s, 44 * s, cx + (-78 + j * 52) * s, 158 * s), fill=c)
                d.rounded_rectangle((cx - 134 * s, 40 * s, cx + 134 * s, 162 * s), 8 * s, outline=SEPIA, width=7 * s)
            elif k == 1:
                d.rounded_rectangle((cx - 134 * s, 40 * s, cx + 134 * s, 162 * s), 14 * s, fill=SEPIA)
                for j in range(3):
                    x = cx + (-80 + j * 80) * s; d.rounded_rectangle((x - 34 * s, 54 * s, x + 34 * s, 148 * s), 6 * s, fill=(250, 238, 208)); d.text((x, 99 * s), "?", font=bk(64 * s), fill=SEPIA, anchor="mm")
            else:
                d.rounded_rectangle((cx - 134 * s, 40 * s, cx + 134 * s, 162 * s), 8 * s, fill=SEPIA)
                for j in range(7):
                    for y in (47, 141): d.rectangle((cx + (-120 + j * 36) * s, y * s, cx + (-102 + j * 36) * s, (y + 14) * s), fill=(250, 238, 208))
                d.rectangle((cx - 120 * s, 69 * s, cx + 120 * s, 133 * s), fill=(214, 232, 226)); d.polygon([(cx - 18 * s, 78 * s), (cx - 18 * s, 124 * s), (cx + 26 * s, 101 * s)], fill=TEAL)
            ls = (("HDRがオンの時の", "色の表示"), ("解いたナゾ／", "見つけたナゾの数"), ("一部のイベント", "シーンの表示"))[k]
            lines_txt(d, cx, 222 * s, ls, bk, 44 * s, 330 * s, 62 * s); tag(d, cx, 374 * s, "修正", DONE, 40 * s); out.append((im, TX0 + k * 420, TY0))
    else:
        w, h = 585, 205
        for k, tx in enumerate((("HOMEメニューで", "ソフトを選ぶ"), ("＋ボタン", "（オプション）"), ("ソフトの更新",), ("インターネットで", "更新"))):
            im, d = tile_base(w, h); d.ellipse((30 * s, 55 * s, 126 * s, 151 * s), fill=TEAL); d.text((78 * s, 101 * s), str(k + 1), font=bk(62 * s), fill=(255, 255, 255), anchor="mm")
            f = fit(max(tx, key=len), bk, 54 * s, 400 * s)
            for j, l in enumerate(tx): d.text((154 * s, (103 + (j - (len(tx) - 1) / 2) * 70) * s), l, font=f, fill=SEPIA, anchor="lm")
            out.append((im, TX0 + (k % 2) * 645, TY0 + (k // 2) * 235))
    r = []
    for im, x, y in out:
        im = im.resize((im.width // s, im.height // s), Image.LANCZOS); r.append((im, tile_back(*im.size), x, y))
    return r
TILES = [tiles_for(s["kind"]) for s in STEPS]
_shc = {}
def tshadow(w, h):
    k = (w // 6, h)
    if k not in _shc:
        q = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(q).rounded_rectangle((30, 30, 30 + w, 30 + h), 18, fill=(80, 46, 18, 105)); _shc[k] = q.filter(ImageFilter.GaussianBlur(10))
    return _shc[k]
def put_tile(im, tile, p, hot=0.0, tg=0.0):
    face, bk_, x, y = tile; w, h = face.size; p = max(0, min(1, p)); c = math.cos(math.pi * ease(p))
    src = bk_ if c > 0 else face; ww = max(4, int(w * abs(c))); lift = int(20 * math.sin(math.pi * ease(p)))
    if ww < w: src = src.resize((ww, h + 0), Image.BILINEAR)
    xx = x + (w - ww) // 2; sh = tshadow(ww, h); im.paste(sh, (xx - 26, y - 20), sh); im.paste(src, (xx, y - lift), src)
    if hot > 0: frame(im, (x, y, x + w, y + h), hot, tg)
def frame(im, box, a, tg, r=20):
    d = ImageDraw.Draw(im, "RGBA"); q = 0.5 + 0.5 * math.sin(tg * 4.2)
    for k in range(4): e = 7 + k * 3 + int(5 * q); d.rounded_rectangle((box[0] - e, box[1] - e, box[2] + e, box[3] + e), r + e, outline=TEAL + (int(a * (70 - k * 14) * (0.5 + q)),), width=4)
    d.rounded_rectangle((box[0] - 5, box[1] - 5, box[2] + 5, box[3] + 5), r + 4, outline=TEAL + (int(255 * a),), width=6 + int(2 * q))

# ---------- scene ----------
def backdrop(tg):
    f = min(1, tg / 60); im = pan(PAPER, W, H, f, 0.05, 0.6, 0.4)
    put_gear(im, F1, 180, 800, tg * 0.07); put_gear(im, F2, 1130, 300, -tg * 0.09)
    im.paste(PIPES, (0, 0), PIPES)
    pa = tg * 0.22; pb = mesh(pa, 24, -0.435, 16); pc = mesh(pb, 16, 1.44, 12)
    put_gear(im, GC, *PC, pc, SC); put_gear(im, GA, *PA, pa, SA); put_gear(im, GB, *PB, pb, SB)
    return im
def front(im, idx, t, tg):
    im.paste(PLATE, (40, 26), PLATE); gauge(im, idx, t, tg)
    steam(im, tg, 1253, 976, ph=3.0); steam(im, tg, 43, 976, rate=0.8, drift=-6, rise=50, life=3.2, ph=2.2)

CUES = [None] * 5       # sentence start/len per part, filled in main
def cue(i, c): st, ln = CUES[i][c[0]]; return st + ln * c[1]
def note(d, tx, a):
    if a <= 0: return
    y = 940; f = fit("※ " + tx, bd, 38, 1110); w = tl("※ " + tx, f) ; A = int(255 * a)
    d.rounded_rectangle((60, y - 35, 60 + w + 56, y + 35), 10, fill=(255, 246, 222, int(235 * a)), outline=SEPIA2 + (A,), width=2)
    d.rectangle((60, y - 35, 72, y + 35), fill=SEPIA2 + (A,)); d.text((94, y - 2), "※ " + tx, font=f, fill=SEPIA + (A,), anchor="lm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
        p = 1.0 if i == 0 else ease(t / 0.5); A = int(255 * p); x = 60 - int(40 * (1 - p))
        d.text((x, 272), s["title"], font=fit(s["title"], bk, 80, 1220), fill=SEPIA + (A,), anchor="lm")
        d.line((62, 327, 62 + 1226 * (1 if i == 0 else ease(t / 0.8)), 327), fill=BRASSD + (255,), width=4)
        kc = cue(i, s["kcue"]); hot = ease((t - kc) / 0.4)
        for k, tl_ in enumerate(TILES[i]):
            c = cue(i, s["cues"][k]) - 0.15
            pf = (t - c) / 0.55
            if i == 0 and k < 2: pf = 1.0                 # change 1 is already on the board in frame 1
            hk = hot if (s["kind"] == "fix" and k == 1) or (s["kind"] == "route" and k == 3) else 0
            put_tile(im, tl_, pf, hk, tg)
        d = ImageDraw.Draw(im, "RGBA")
        if s["key"]:
            pk = 1.0 if i == 0 else ease((t - cue(i, s["kcue"]) + 0.3) / 0.45)
            if pk > 0:
                y0, y1 = 734, 846; yy = int(24 * (1 - pk)); a = int(255 * pk)
                d.rounded_rectangle((68, y0 + yy, 1282, y1 + yy), 18, fill=(255, 252, 242, int(245 * pk)))
                d.text((675, (y0 + y1) / 2 - 4 + yy), s["key"], font=fit(s["key"], bk, 62, 1140), fill=TEAL + (a,), anchor="mm"); frame(im, (68, y0 + yy, 1282, y1 + yy), pk, tg, 18)
        note(ImageDraw.Draw(im, "RGBA"), s["note"], ease((t - cue(i, s["ncue"])) / 0.5))
        front(im, i, t, tg); return im
    return draw

REC = ["第3章の終わりまで撮影できる", "一部のナゾの文章とイラスト", "Switch 2版の不具合を修正", "ソフトの更新 › インターネットで更新"]
def _recs():
    r = []
    for k, tx in enumerate(REC):
        w, h = 1230, 96; s = SS; im, d = tile_base(w, h); d.ellipse((26 * s, 16 * s, 90 * s, 80 * s), fill=DONE); check(d, 57 * s, 48 * s, 34 * s, 1, (255, 255, 255), 7 * s)
        d.text((118 * s, 45 * s), tx, font=fit(tx, bk, 50 * s, 1070 * s), fill=SEPIA, anchor="lm"); im = im.resize((w, h), Image.LANCZOS); r.append((im, tile_back(w, h), TX0, 350 + k * 112))
    return r
RECS = _recs()
def outro(t, dur, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA"); A = int(255 * ease(t / 0.5)); tx = "PS5・Steamは12月17日に配信済み"
    d.text((60, 272), tx, font=fit(tx, bk, 74, 1220), fill=SEPIA + (A,), anchor="lm"); d.line((62, 327, 1288, 327), fill=BRASSD + (255,), width=4)
    for k, r in enumerate(RECS):                         # strips flip top to bottom
        face, b, x, y = r; c = math.cos(math.pi * ease((t - 0.5 - k * 0.28) / 0.5)); src = b if c > 0 else face; hh = max(4, int(96 * abs(c)))
        sh = tshadow(1230, 96); im.paste(sh, (x - 26, y - 22), sh); src = src if hh == 96 else src.resize((1230, hh), Image.BILINEAR); im.paste(src, (x, y + (96 - hh) // 2), src)
    p = ease((t - cue(4, (2, 0.0))) / 0.5)
    if p > 0:
        d = ImageDraw.Draw(im, "RGBA"); q = "どの変化に気づきましたか？ コメントで教えてください"
        d.rounded_rectangle((68, 826, 1282, 926), 18, fill=TEAL + (int(255 * p),)); d.text((675, 873), q, font=fit(q, sb, 46, 1150), fill=(255, 255, 255, int(255 * p)), anchor="mm"); frame(im, (68, 826, 1282, 926), p, tg, 18)
    front(im, 4, t, tg); return im

# ---------- music box waltz, 3/4 ----------
def bed_waltz(tt):
    n = len(tt); out = np.zeros(n + SR * 3); beat = 0.46; ln = int(1.9 * SR); x = np.arange(ln) / SR
    M = lambda m: 440 * 2 ** ((m - 69) / 12)
    def box(m, v):
        f = M(m); return v * (np.sin(2 * np.pi * f * x) * np.exp(-x * 3.2) + .28 * np.sin(2 * np.pi * f * 3.01 * x) * np.exp(-x * 9) + .10 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 20)) * np.minimum(1, x / 0.003)
    def bass(m, v): return v * (np.sin(2 * np.pi * M(m) * x) + .3 * np.sin(4 * np.pi * M(m) * x)) * np.exp(-x * 4) * np.minimum(1, x / 0.008)
    # F Dm Bb C | F Am Bb-C F ; melody: (beat, midi)
    bars = [(41, (65, 69), ((0, 84), (2, 81))), (38, (65, 69), ((0, 77), (1, 81), (2, 86))), (46, (65, 70), ((0, 86), (1.5, 84), (2, 82))), (48, (64, 70), ((0, 79),)),
            (41, (65, 69), ((0, 81), (1, 84), (2, 89))), (45, (64, 69), ((0, 88), (2, 84))), (46, (65, 70), ((0, 82), (1, 86), (2, 82))), (48, (64, 67), ((0, 84), (1, 79), (2, 76)))]
    k = 0; T = n / SR
    while k * 3 * beat < T:
        b, ch, mel = bars[k % 8]; t0 = k * 3 * beat
        ev = [(0, bass(b, .55))] + [(q, box(m, .16)) for q in (1, 2) for m in ch] + [(q, box(m, .5)) for q, m in mel]
        for q, a in ev:
            j = int((t0 + q * beat) * SR); e = min(ln, len(out) - j); out[j:j + e] += a[:e]
        k += 1
    return out[:n] / np.abs(out).max()

def thumb(path):
    w, h = 1280, 720; im = PAPER.resize((w, h), Image.LANCZOS)
    put_gear(im, F1, 200, 640, .1)
    im.paste(_hgrad(w, 34, COPPER), (0, 686))
    for x in (120, 700): im.paste(_hgrad(30, 48, BRASS), (x, 678))
    big, mid, sm = gear(250, 24, BRASS, 6, 21), gear(146, 14, COPPER, 5, 21), gear(104, 10, (214, 178, 102), 4, 21)
    a = 0.1; th = -1.12; c1 = (1090, 560); c2 = (c1[0] + 397 * math.cos(th), c1[1] + 397 * math.sin(th))
    put_gear(im, big, *c1, a, shadow_of(big, 12, pad=40)); put_gear(im, mid, *c2, mesh(a, 24, th, 14), shadow_of(mid, 12, pad=40))
    for x, y, k, v in ((760, 640, 26, 0), (700, 590, 34, 1), (840, 600, 30, 2)): p = PUFF[v][k]; im.paste(p, (x - p.width // 2, y - p.height // 2), p)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((40, 36, 760, 112), 14, fill=(226, 184, 102), outline=BRASSD, width=4); d.text((400, 72), "蒸気の新世界 ・ Switch2 / Switch", font=fit("蒸気の新世界 ・ Switch2 / Switch", bk, 44, 670), fill=SEPIA, anchor="mm")
    def T(x, y, tx, f, col, sw): d.text((x, y), tx, font=f, fill=col, anchor="lm", stroke_width=sw, stroke_fill=(255, 250, 236))
    T(36, 262, "ver.1.0.2", fit("ver.1.0.2", bk, 280, 1190), SEPIA, 14)
    T(40, 476, "変更点まとめ", fit("変更点まとめ", bk, 170, 900), TEAL, 14)
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle((44, 582, 474, 668), 16, fill=SEPIA); d.text((259, 623), "12月21日配信", font=bk(56), fill=(255, 240, 206), anchor="mm")
    im.save(path, quality=93)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if "thumb" in sys.argv: sys.exit()
    segs = []
    for i, ss in enumerate([s["say"] for s in STEPS] + [OUTRO]):
        lead = 0.05 if i == 0 else 0.25; parts = [np.zeros(int(lead * SR))]; pos = lead; cs = []
        for q in ss:
            a = say(q, VOICE, SPEED, "JA"); nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 600):nz[-1] + 1400]
            cs.append((pos, len(a) / SR)); parts += [a, np.zeros(int(0.16 * SR))]; pos += len(a) / SR + 0.16
        parts.append(np.zeros(int((0.25 if i < 4 else 1.1) * SR))); segs.append(np.concatenate(parts)); CUES[i] = cs
    print("cues", [[(round(a, 1), round(b, 1)) for a, b in c] for c in CUES])
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_waltz, -23)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
