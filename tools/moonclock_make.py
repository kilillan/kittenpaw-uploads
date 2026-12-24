"""Moonlit clock tower theme (白銀の城 / Silver Palace PC版: Fatal error! The UE-SilverPalace Game has crashed and will close). Japanese.
Usage: moonclock_make.py [frames]
Look: a deep sapphire-to-violet night with stars and soft snow; a huge pale silver clock face set in a dark gothic
tower glows on the right like a moon. Silver and ice blue, with ONE warm candle-gold accent kept for the item to act on.
Noto Serif CJK Black titles and numerals, Noto Sans CJK for menu names and file text.
Layout: TOP a pale silver ribbon with the exact error text for the whole video, four small moons at its right end that
turn full as fixes finish, and a thin status strip under it. UPPER LEFT a small night-glass window that acts out the
fix (launcher buttons / file and GPU choice / overlay switches going off / Engine.ini being typed). LOWER HALF a
full-width step banner: giant silver numeral, serif title, the menu path TYPED as a breadcrumb, then the reason line.
Motion: turning clock hands with a ticking second hand, three parallax snow layers, slow sub-pixel sky and tower push,
twinkling stars, moonlight glint crossing the banner, typewriter path, key crumb zooms in and then breathes.
Music: slow celesta broken chords in E minor with a glassy echo, a low bowed pad and a very quiet clock tick.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from kp_common import *

NAME = "silverpalace_pc_fatal_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def sf_(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def sb_(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)
def nb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def nk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def nm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
NIGHT = (10, 16, 44); GLASS = (13, 20, 54); SILV = (222, 230, 244); ICE = (158, 200, 240); DIM = (150, 166, 204)
WHITE = (250, 252, 255); GOLD = (255, 205, 112); INK = (18, 26, 62)
ERR1 = "Fatal error!"; ERR2 = "The UE-SilverPalace Game has crashed and will close"
STATUS = "白銀の城 PC版 ・ 公式の修正はまだ発表なし（2026年12月25日時点）"
VOICE, SPEED = "jf_alpha", 1.24

STEPS = [
    dict(title="ゲームのファイルを修復する", key=(0, 3), span=(0.0, 0.66),
         path=[["ランチャー", "Game Settings", "More Actions", "Quick Fix"]],
         sub="Epic Games版：ライブラリ › 白銀の城の「…」 › 管理 › 検証",
         why="壊れたファイルだけを探して、ダウンロードし直すためです",
         say="はくぎんのしろが、フェイタルエラーで落ちる時。まずは、ファイルの修復です。ランチャーのゲームセッティングスから、"
             "モアアクションズ、クイックフィックスと進みます。壊れたファイルだけを、入れ直してくれます。"),
    dict(title="高性能なGPUで動かす", key=(1, 2), span=(0.12, 0.62),
         path=[["Windowsの設定", "システム", "ディスプレイ", "グラフィック", "参照"], ["ゲームを選ぶ", "オプション", "高パフォーマンス", "保存"]],
         why="ノートPCでは、非力な内蔵GPUで起動してしまうことがあります",
         say="つぎは、ジーピーユーの指定。設定から、システム、ディスプレイ、グラフィックと開いて、"
             "ゲームの実行ファイルを追加し、高パフォーマンスを選びます。ノートピーシーは、内蔵ジーピーユーで動いてしまうことがあるからです。"),
    dict(title="オーバーレイを閉じ、ドライバーを更新", key=(0, 0), span=(0.05, 0.6),
         path=[["オーバーレイを全部閉じる", "GPUドライバーを最新に", "起動"]],
         sub="ドライバーは NVIDIA / AMD / Intel の公式サイトから",
         why="オーバーレイはゲームの描画に割り込むため、落ちる原因を減らせます",
         say="みっつめ。ディスコードや、アフターバーナーなどのオーバーレイは、描画に割り込みます。起動する前に全部閉じて、"
             "グラフィックドライバーも最新にしておきましょう。"),
    dict(title="DirectX 11 に切り替える", key=(0, 5), span=(0.12, 0.5),
         path=[["Silver Palace", "SilverPalace", "Saved", "Config", "WindowsClient", "Engine.ini"]],
         sub="無い時：Windows + R › %LOCALAPPDATA%\\SilverPalace\\Saved\\Config\\WindowsClient",
         why="落ちているのは DirectX 12 の描画部分。初回の黒い画面は2〜5分待ちます",
         say="それでも落ちるなら、ダイレクトエックス、イレブンへ。エラーは、トゥエルブ側の描画で起きているためです。"
             "ゲームを閉じ、エンジン、ドットアイエヌアイの一番下に、この二行を足して保存。最初の起動は、黒い画面のまま、二分から五分ほど待ちます。"),
]
SHORT = ["ファイルを修復", "高性能なGPUを指定", "オーバーレイとドライバー", "DirectX 11 に切り替え"]
OUTRO = "公式の修正は、まだ発表されていません。何番で直ったか、コメントで教えてください。"
INI = ["[/Script/WindowsTargetPlatform.WindowsTargetSettings]", "DefaultGraphicsRHI=DefaultGraphicsRHI_DX11"]

rng = np.random.default_rng(1225)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

# ---------- scene (drawn once, larger than the frame) ----------
BW, BH = 2080, 1170
CX, CY, R = 1500, 500, 455   # clock in scene coordinates
def _glow(cx, cy, r, blur, v):
    m = Image.new("L", (BW // 4, BH // 4), 0)
    ImageDraw.Draw(m).ellipse(((cx - r) / 4, (cy - r) / 4, (cx + r) / 4, (cy + r) / 4), fill=v)
    return m.filter(ImageFilter.GaussianBlur(blur / 4)).resize((BW, BH), Image.BICUBIC)

def _scene():
    y = np.linspace(0, 1, BH)[:, None]; x = np.linspace(0, 1, BW)[None, :]
    a, b, c = np.array((9, 18, 58.)), np.array((34, 38, 108.)), np.array((74, 52, 128.))
    q = np.clip(y * 0.85 + x * 0.15, 0, 1)[..., None]
    arr = np.where(q < 0.55, a + (b - a) * (q / 0.55), b + (c - b) * ((q - 0.55) / 0.45))
    arr = arr + rng.normal(0, 1.3, (BH, BW, 1))
    im = Image.fromarray(arr.clip(0, 255).astype("uint8"))
    im.paste((96, 128, 214), (0, 0), _glow(CX, CY, 560, 170, 150))
    S = 2; big = im.resize((BW * S, BH * S), Image.BICUBIC); d = ImageDraw.Draw(big)
    def P(pts, col): d.polygon([(px * S, py * S) for px, py in pts], fill=col)
    # distant spires on the left, then the tower that carries the clock
    far = (27, 32, 88)
    for sx, w, top in ((60, 90, 470), (210, 60, 360), (330, 110, 540), (520, 70, 420), (690, 100, 560), (850, 56, 440)):
        P([(sx - w / 2, BH), (sx - w / 2, top + 130), (sx, top), (sx + w / 2, top + 130), (sx + w / 2, BH)], far)
        d.line((sx * S, (top - 26) * S, sx * S, (top + 8) * S), fill=far, width=3 * S)
    st = (20, 25, 68); st2 = (33, 40, 96)
    P([(CX - 520, BH), (CX - 520, 250), (CX - 300, -60), (CX + 300, -60), (CX + 520, 250), (CX + 520, BH)], st)
    for sgn in (-1, 1):
        bx = CX + sgn * 520
        P([(bx - 38, BH), (bx - 38, 210), (bx, 40), (bx + 38, 210), (bx + 38, BH)], st2)
        for yy in range(260, BH, 120): d.line(((bx - 38) * S, yy * S, (bx + 38) * S, yy * S), fill=st, width=3 * S)
    # face
    def ring(r, **k): d.ellipse(((CX - r) * S, (CY - r) * S, (CX + r) * S, (CY + r) * S), **k)
    ring(R + 34, fill=(52, 60, 122)); ring(R + 24, fill=(126, 142, 190)); ring(R + 12, fill=(38, 46, 102)); ring(R, fill=(206, 218, 238))
    big = big.resize((BW, BH), Image.LANCZOS)
    face = Image.new("L", (BW, BH), 0); ImageDraw.Draw(face).ellipse((CX - R, CY - R, CX + R, CY + R), fill=255); face = face.filter(ImageFilter.GaussianBlur(0.8))
    yy, xx = np.mgrid[0:BH, 0:BW]
    sh = np.clip(1 - np.hypot(xx - (CX - 120), yy - (CY - 150)) / (R * 1.75), 0, 1)
    tex = np.array(Image.fromarray(rng.integers(0, 255, (18, 32)).astype("uint8")).resize((BW, BH), Image.BICUBIC), float) / 255 - 0.5
    v = 0.62 + 0.42 * sh + 0.07 * tex
    fc = (np.array((214, 225, 246.))[None, None] * v[..., None]).clip(0, 255).astype("uint8")
    big.paste(Image.fromarray(fc), (0, 0), face)
    big2 = big.resize((BW * S, BH * S), Image.BICUBIC); d = ImageDraw.Draw(big2)
    col = (52, 64, 122)
    ring(R - 14, outline=col, width=3 * S); ring(R - 58, outline=col, width=2 * S); ring(R - 160, outline=(140, 154, 196), width=2 * S)
    for k in range(60):
        t = k * math.pi / 30; r0 = R - (58 if k % 5 == 0 else 34); w = 9 if k % 5 == 0 else 3
        d.line(((CX + r0 * math.sin(t)) * S, (CY - r0 * math.cos(t)) * S, (CX + (R - 16) * math.sin(t)) * S, (CY - (R - 16) * math.cos(t)) * S), fill=col, width=w * S)
    for k in range(12):   # rose-window petals
        t = k * math.pi / 6 + math.pi / 12; r1 = R - 236
        px, py = CX + r1 * math.sin(t), CY - r1 * math.cos(t)
        d.ellipse(((px - 52) * S, (py - 52) * S, (px + 52) * S, (py + 52) * S), outline=(150, 164, 204), width=2 * S)
    for k in range(1, 13):
        t = k * math.pi / 6; rr = R - 108
        d.text(((CX + rr * math.sin(t)) * S, (CY - rr * math.cos(t) - 4) * S), str(k), font=sf_(70 * S), fill=col, anchor="mm")
    return big2.resize((BW, BH), Image.LANCZOS)
SCENE = _scene()

STARS = [(rng.uniform(0, 1000), rng.uniform(150, 640), rng.uniform(1, 2.6), rng.uniform(0, 6.28), rng.uniform(0.8, 2.4)) for _ in range(60)]
def _snow(n, r0, r1, blur, seed):
    r = np.random.default_rng(seed); m = Image.new("L", (W + 160, H), 0); d = ImageDraw.Draw(m)
    for _ in range(n):
        q = r.uniform(r0, r1); x = r.uniform(0, W + 160); y = r.uniform(q + 4, H - q - 4)
        d.ellipse((x - q, y - q, x + q, y + q), fill=int(r.uniform(130, 235)))
    m = m.filter(ImageFilter.GaussianBlur(blur)); t = Image.new("L", (W + 160, H * 2)); t.paste(m, (0, 0)); t.paste(m, (0, H)); return t
SNOW = [(_snow(150, 1.5, 2.6, 0.8, 1), 34, 0.5, 16), (_snow(80, 2.8, 4.4, 1.2, 2), 62, 0.37, 30), (_snow(26, 5, 8.5, 2.4, 3), 108, 0.29, 48)]

def backdrop(tg):
    f = tg / max(1.0, STATE.get("total", 55.0))
    z = 1.075 - 0.065 * ease(f)                       # scene pixels per screen pixel: a slow push in
    ox = (BW - W * z) * (0.5 + 0.32 * math.sin(tg * 0.11)); oy = (BH - H * z) * (0.35 + 0.2 * math.sin(tg * 0.09 + 1))
    im = SCENE.transform((W, H), Image.AFFINE, (z, 0, ox, 0, z, oy), Image.BILINEAR)
    d = ImageDraw.Draw(im)
    for x, y, r, ph, sp in STARS:
        b = 0.5 + 0.5 * math.sin(tg * sp + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=mix((46, 54, 118), (226, 236, 255), b))
    # hands, drawn at 2x on a mask
    cx, cy, r = (CX - ox) / z, (CY - oy) / z, R / z
    x0, y0, n = int(cx - r), int(cy - r), int(2 * r)
    m = Image.new("L", (n * 2, n * 2), 0); g = Image.new("L", (n * 2, n * 2), 0)
    c0, c1 = (cx - x0) * 2, (cy - y0) * 2
    def hand(dr, ang, L, w, tail, tip=True):
        s_, c_ = math.sin(ang), math.cos(ang)
        def q(u, v): return (c0 + (u * s_ + v * c_) * 2, c1 + (-u * c_ + v * s_) * 2)
        pts = [q(-tail, -w * .6), q(L * .62, -w * .45), q(L * .7, -w * 1.5), q(L, 0), q(L * .7, w * 1.5), q(L * .62, w * .45), q(-tail, w * .6)] if tip else [q(-tail, -w), q(L, -w * .5), q(L, w * .5), q(-tail, w)]
        dr.polygon(pts, fill=255)
    dm = ImageDraw.Draw(m); mn = 0.97 * 2 * math.pi + tg * 0.028
    hand(dm, mn, r * 0.8, 11, 60); hand(dm, 11.55 / 12 * 2 * math.pi - 0.9 + tg * 0.0045, r * 0.55, 15, 46)
    dm.ellipse((c0 - 46, c1 - 46, c0 + 46, c1 + 46), fill=255)
    sec = math.floor(tg) + ease((tg % 1.0) / 0.16) ; dg = ImageDraw.Draw(g)
    hand(dg, 0.6 + sec * math.pi / 30, r * 0.84, 4, 80, False); dg.ellipse((c0 - 20, c1 - 20, c0 + 20, c1 + 20), fill=255)
    m = m.reduce(2); g = g.reduce(2)
    im.paste((120, 134, 180), (x0 + 7, y0 + 9), m.point(lambda v: v * 0.5)); im.paste((26, 34, 84), (x0, y0), m); im.paste((214, 150, 60), (x0, y0), g)
    for lay, v, sp, amp in SNOW:
        im.paste(WHITE, (0, 0), lay.transform((W, H), Image.AFFINE, (1, 0, 80 + amp * math.sin(tg * sp), 0, 1, H - (tg * v) % H), Image.BILINEAR))
    return im

# ---------- ribbon ----------
def _ribbon():
    im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 34), (W, 34), (W, 140), (0, 140)], fill=(6, 10, 34, 120)); im = im.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(im)
    for y in range(22, 128):
        q = (y - 22) / 106; d.line((0, y, W, y), fill=mix((240, 245, 253), (196, 208, 230), q) + (255,))
    for y in (30, 119): d.line((0, y, W, y), fill=(120, 136, 182, 255), width=2)
    f1, f2 = sf_(64), nb(42)
    d.text((50, 72), ERR1, font=f1, fill=INK, anchor="lm")
    x = 50 + tl(ERR1, f1) + 34; d.line((x, 44, x, 106), fill=(120, 136, 182, 255), width=3)
    d.text((x + 34, 73), ERR2, font=f2, fill=INK, anchor="lm")
    return im
RIB = _ribbon()

def ribbon(im, idx, t, final=False):
    im.paste(RIB, (0, 0), RIB)
    s = Image.new("L", (250 * 2, 64 * 2), 0); full = Image.new("L", s.size, 0); d = ImageDraw.Draw(s); e = ImageDraw.Draw(full)
    for k in range(4):   # moons fill as fixes finish
        c = (32 + k * 62) * 2; r = 42
        ph = 1.0 if (k < idx - 1 or final and k < 3) else (ease(t / 0.8) if k == idx - 1 else 0.0)
        d.ellipse((c - r, 64 - r, c + r, 64 + r), fill=255)
        e.ellipse((c - r + 8, 64 - r + 8, c + r - 8, 64 + r - 8), fill=255)
        if ph > 0:
            cut = Image.new("L", s.size, 0); ImageDraw.Draw(cut).ellipse((c - r + 8 + 2 * r * ph, 64 - r + 8, c + r - 8 + 2 * r * ph, 64 + r - 8), fill=255)
            lit = Image.new("L", s.size, 0); ImageDraw.Draw(lit).ellipse((c - r + 8, 64 - r + 8, c + r - 8, 64 + r - 8), fill=255)
            full = ImageChops.subtract(full, ImageChops.subtract(lit, cut))
        e = ImageDraw.Draw(full)
    im.paste(INK, (W - 280, 42), s.reduce(2)); im.paste((66, 78, 134), (W - 280, 42), full.reduce(2))
    lit = ImageChops.subtract(s, full).reduce(2)
    # moons that are lit shine silver-white inside the dark rim
    inner = Image.new("L", s.size, 0); di = ImageDraw.Draw(inner)
    for k in range(4):
        c = (32 + k * 62) * 2; di.ellipse((c - 34, 30, c + 34, 98), fill=255)
    im.paste(WHITE, (W - 280, 42), ImageChops.multiply(inner.reduce(2), lit))
    d = ImageDraw.Draw(im, "RGBA"); f = nb(30); w = tl(STATUS, f)
    d.polygon([(0, 140), (w + 110, 140), (w + 80, 194), (0, 194)], fill=GLASS + (225,)); d.text((50, 165), STATUS, font=f, fill=SILV, anchor="lm")

# ---------- glass window ----------
def glass(im, x0, y0, x1, y1, head):
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((x0, y0, x1, y1), 16, fill=GLASS + (236,), outline=ICE + (170,), width=2)
    d.rounded_rectangle((x0, y0, x1, y0 + 56), 16, fill=(44, 56, 116, 255), corners=(True, True, False, False))
    d.text((x0 + 26, y0 + 27), head, font=nb(29), fill=SILV, anchor="lm")
    for k in range(3): d.ellipse((x1 - 34 - k * 30, y0 + 20, x1 - 18 - k * 30, y0 + 36), outline=DIM + (255,), width=2)
    return d

GY0, GY1 = 218, 560
def win_launcher(im, t, D, tg):
    d = glass(im, 50, GY0, 960, GY1, "Silver Palace ランチャー")
    stage = 0 if t < D * 0.3 else 1 if t < D * 0.52 else 2
    d.rounded_rectangle((90, 304, 440, 384), 14, fill=(52, 66, 130)); d.text((265, 342), "Start Game", font=nb(40), fill=DIM, anchor="mm")
    def b(box, txt, on, sz=40):
        g = 0.5 + 0.5 * math.sin(tg * 4)
        d.rounded_rectangle(box, 14, fill=GOLD if on else (38, 50, 108), outline=GOLD if on else ICE, width=3)
        if on: d.rounded_rectangle((box[0] - 7, box[1] - 7, box[2] + 7, box[3] + 7), 20, outline=GOLD + (int(70 + 150 * g),), width=3)
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 - 2), txt, font=nb(sz), fill=INK if on else SILV, anchor="mm")
    b((470, 304, 920, 384), "Game Settings", stage == 0)
    b((90, 408, 440, 488), "More Actions", stage == 1); b((470, 408, 920, 488), "Quick Fix", stage == 2)
    d.text((90, 524), "名前は版で変わります（例：One-Click Repair）", font=nm(29), fill=DIM, anchor="lm")

def win_gpu(im, t, D, tg):
    d = glass(im, 50, GY0, 960, GY1, "アプリの追加 › 参照 で選ぶファイル")
    d.text((90, 306), "Silver Palace › SilverPalace › Binaries › Win64", font=nm(35), fill=SILV, anchor="lm")
    f = fit("SilverPalaceClient-Win64-Shipping.exe", nb, 48, 790)
    n = int(37 * ease((t - 0.8) / 1.6)); d.rounded_rectangle((84, 338, 926, 412), 10, outline=GOLD, width=3)
    d.text((108, 373), "SilverPalaceClient-Win64-Shipping.exe"[:n], font=f, fill=GOLD, anchor="lm")
    on = t > D * 0.55
    for k, s in enumerate(("自動", "高パフォーマンス")):
        x = 106 + k * 280; sel = (k == 1) == on; c = GOLD if sel and k else SILV if sel else DIM
        d.ellipse((x - 16, 446, x + 16, 478), outline=c, width=4)
        if sel: d.ellipse((x - 8, 454, x + 8, 470), fill=c)
        d.text((x + 32, 460), s, font=nb(37), fill=c, anchor="lm")
    d.text((90, 522), "デスクトップPC：映像ケーブルはグラボ側に挿す", font=nm(31), fill=DIM, anchor="lm")

def win_overlay(im, t, D, tg):
    d = glass(im, 50, GY0, 960, GY1, "起動の前に閉じるもの")
    for k, s in enumerate(("Discord のオーバーレイ", "MSI Afterburner / RivaTuner", "NVIDIA / AMD のオーバーレイ")):
        y = 322 + k * 88; p = ease((t - 1.0 - k * 1.0) / 0.35)
        d.text((90, y), s, font=nb(41), fill=mix(WHITE, DIM, p), anchor="lm")
        d.rounded_rectangle((796, y - 27, 916, y + 27), 27, fill=mix((84, 150, 226), (56, 64, 104), p))
        kx = 889 - 66 * p; d.ellipse((kx - 21, y - 21, kx + 21, y + 21), fill=WHITE)
        s2 = "OFF" if p > 0.5 else "ON"; d.text((874 if p > 0.5 else 834, y - 1), s2, font=nk(24), fill=WHITE, anchor="mm")
        if k < 2: d.line((90, y + 44, 920, y + 44), fill=(60, 72, 130), width=2)

def win_ini(im, t, D, tg):
    d = glass(im, 50, GY0, 1240, GY1, "Engine.ini - メモ帳")
    d.text((86, 312), "いちばん下に、この2行を追加", font=nb(35), fill=SILV, anchor="lm")
    t0 = D * 0.46; f = fit(INI[0], nb, 46, 1090); tot = len(INI[0]) + len(INI[1])
    d.rounded_rectangle((76, 346, 1214, 482), 10, fill=(232, 238, 249))
    n = int(tot * min(1, max(0, (t - t0 + 3.2) / 3.0)))
    a, b = INI[0][:n], INI[1][:max(0, n - len(INI[0]))]
    d.text((98, 382), a, font=f, fill=INK, anchor="lm"); d.text((98, 444), b, font=f, fill=INK, anchor="lm")
    if (tg * 1.6) % 1 < 0.55:
        l, yy = (b, 444) if n > len(INI[0]) else (a, 382); cx = 100 + tl(l, f); d.line((cx, yy - 20, cx, yy + 22), fill=(180, 110, 20), width=4)
    d.text((86, 522), "ゲームとランチャーを閉じてから編集。戻す時は2行を消すだけ", font=nm(31), fill=DIM, anchor="lm")
WINS = [win_launcher, win_gpu, win_overlay, win_ini]

# ---------- banner ----------
BY0, BY1 = 590, 1048
def _banner():
    im = Image.new("RGBA", (W, BY1 - BY0), (0, 0, 0, 0)); d = ImageDraw.Draw(im); h = BY1 - BY0
    for y in range(h): d.line((0, y, W, y), fill=mix((20, 28, 76), (10, 14, 44), y / h) + (238,))
    for y, w_ in ((0, 5), (11, 2), (h - 13, 2), (h - 5, 5)): d.rectangle((0, y, W, y + w_ - 1), fill=(188, 202, 230, 255))
    return im
BAN = _banner()
def _numeral(n):
    m = Image.new("L", (330, 400), 0); ImageDraw.Draw(m).text((165, 196), str(n), font=sf_(350), fill=255, anchor="mm")
    g = Image.new("RGB", m.size); d = ImageDraw.Draw(g)
    for y in range(400): d.line((0, y, 330, y), fill=mix((252, 254, 255), (128, 156, 214), (y - 60) / 270))
    return g, m
NUMS = [_numeral(k + 1) for k in range(4)]
def _glint():
    m = Image.new("L", (420, BY1 - BY0), 0); h = BY1 - BY0; ImageDraw.Draw(m).polygon([(230, 0), (300, 0), (170, h), (100, h)], fill=70)
    return m.filter(ImageFilter.GaussianBlur(26))
GLINT = _glint()

def banner(im, t):
    im.paste(BAN, (0, BY0), BAN)
    im.paste((190, 214, 255), (int(-420 + ((t + 0.4) % 7.0) / 2.2 * (W + 420)), BY0), GLINT)

BX = 372; MAXW = W - BX - 60
def crumbs(im, s, t, D, tg, first):
    two = len(s["path"]) > 1
    size = 50 if not two else 46
    def rowlen(r, z): return sum(tl(c, nb(z)) for c in r) + (len(r) - 1) * (z * 1.1) + 60
    while max(rowlen(r, size) for r in s["path"]) > MAXW: size -= 1
    a, b = s["span"]; t0 = a * D; tot = sum(len(c) for r in s["path"] for c in r)
    n = tot * (t - t0) / max(0.1, (b - a) * D) + (5 if first else 0)
    d = ImageDraw.Draw(im, "RGBA"); f = nb(size); seen = 0
    for j, r in enumerate(s["path"]):
        y = (820 if not two else 794 + j * 84); x = BX
        for k, c in enumerate(r):
            key = (j, k) == s["key"]; w = tl(c, f)
            if n > seen:
                vis = c[:max(1, int(n - seen))]
                if key:
                    dn = (n - seen) / len(c)
                    zt = max(0.0, (n - seen - 1) * (b - a) * D / tot)       # seconds since the key crumb began
                    e = 14 * (1 - ease(zt / 0.5)) + 3 * (0.5 + 0.5 * math.sin(tg * 4))
                    d.rounded_rectangle((x + 4 - e, y - size * .72 - e, x + w + 56 + e, y + size * .72 + e), 18, outline=GOLD + (int(90 + 110 * (0.5 + 0.5 * math.sin(tg * 4))),), width=4)
                    d.rounded_rectangle((x + 4, y - size * .72, x + w + 56, y + size * .72), 14, fill=GOLD)
                    zf = nk(int(size * (1 + 0.28 * (1 - ease(zt / 0.45))))) if zt < 0.45 else f
                    d.text((x + 30 + w / 2, y - 3), c, font=zf, fill=INK, anchor="mm")
                else: d.text((x, y - 3), vis, font=f, fill=WHITE, anchor="lm")
                if not key and n - seen < len(c) and (tg * 3) % 1 < 0.6:
                    q = x + tl(vis, f) + 6; d.line((q, y - size * .45, q, y + size * .45), fill=GOLD, width=4)
            x += w + (60 if key else 0); seen += len(c)
            if k < len(r) - 1:
                if n >= seen: d.text((x + size * .55, y - 5), "›", font=f, fill=ICE, anchor="mm")
                x += size * 1.1
    return n >= tot

def step_drawer(i):
    s = STEPS[i]
    def draw(t, D, tg):
        first = i == 0
        im = backdrop(tg); ribbon(im, i, t)
        WINS[i](im, t, D, tg); banner(im, t)
        p = 1.0 if first else ease(t / 0.45); g, m = NUMS[i]
        if p < 1: m = m.point(lambda v: int(v * p))
        im.paste(g, (14, 616 + int(46 * (1 - p))), m)
        d = ImageDraw.Draw(im, "RGBA")
        d.line((342, BY0 + 40, 342, BY0 + 40 + int(378 * p)), fill=(120, 140, 196, 255), width=2)
        f = fit(s["title"], sf_, 88, MAXW)
        d.text((BX + int(40 * (1 - p)), 676), s["title"], font=f, fill=WHITE + (int(255 * p),), anchor="lm")
        crumbs(im, s, t, D, tg, first)
        if s.get("sub"):
            q = ease((t - D * s["span"][1] * 0.75) / 0.5); fs = fit(s["sub"], nm, 35, MAXW)
            if q > 0: d.text((BX, 905), s["sub"], font=fs, fill=DIM + (int(255 * q),), anchor="lm")
        q = ease((t - D * (s["span"][1] + 0.04)) / 0.5)
        if q > 0:
            y = 985; d.text((BX, y), "なぜ？", font=sf_(42), fill=GOLD + (int(255 * q),), anchor="lm")
            d.text((BX + 146 + int(24 * (1 - q)), y), s["why"], font=fit(s["why"], nb, 41, MAXW - 150), fill=SILV + (int(255 * q),), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im = backdrop(tg); ribbon(im, 4, t, True)
    d = glass(im, 50, GY0, 960, GY1, "いま分かっていること")
    for k, l in enumerate(("公式の修正・原因の発表は、まだありません", "4つとも、複数の攻略サイトで一致している対処です", "Ver.1.1（2027年1月25日予定）で、一部の端末の", "落ちる問題が直ると伝えられています")):
        d.text((90, 318 + k * 58 + (8 if k > 1 else 0)), l, font=nb(35), fill=WHITE if k == 0 else SILV, anchor="lm")
    banner(im, t); d = ImageDraw.Draw(im, "RGBA")
    d.text((960, 672), "何番で直りましたか？", font=sf_(88), fill=WHITE, anchor="mm")
    hot = int(t / 0.7) % 4
    for k, s in enumerate(SHORT):
        x = 90 + (k % 2) * 890; y = 756 + (k // 2) * 130; on = k == hot; c = ease((t + 0.3 - k * 0.12) / 0.3)
        if c <= 0: continue
        d.rounded_rectangle((x, y, x + 850, y + 108), 16, fill=(40, 52, 112, int(255 * c)), outline=(GOLD if on else ICE) + (int((255 if on else 120) * c),), width=4)
        d.text((x + 62, y + 50), str(k + 1), font=sf_(76), fill=(GOLD if on else SILV) + (int(255 * c),), anchor="mm")
        d.text((x + 128, y + 51), s, font=nb(50), fill=WHITE + (int(255 * c),), anchor="lm")
    return im

# ---------- music ----------
def bed_celesta(tt):
    ch = np.array(((329.63, 392.0, 493.88, 659.25), (261.63, 329.63, 392.0, 659.25), (220.0, 329.63, 440.0, 523.25), (246.94, 369.99, 493.88, 622.25)))
    pat = np.array((0, 2, 1, 3, 2, 1)); st = 0.42; bar = st * 6
    def cel(x):
        ok = x >= 0; x = np.maximum(x, 0); f = ch[(x // bar).astype(int) % 4, pat[(x // st).astype(int) % 6]] * 2; on = x % st
        a = np.minimum(1, on / 0.004)
        return ok * a * (np.sin(2 * np.pi * f * on) * np.exp(-on * 5) + 0.28 * np.sin(2 * np.pi * f * 4 * on) * np.exp(-on * 12)) * np.minimum(1, (st - on) / 0.03)
    root = np.array((82.41, 65.41 * 2, 110.0, 123.47))[(tt // bar).astype(int) % 4]; ph = tt % bar
    sw = np.sin(np.pi * ph / bar) ** 0.7
    pad = (np.sin(2 * np.pi * root * ph) + 0.4 * np.sin(2 * np.pi * root * 1.5 * ph) + 0.2 * np.sin(2 * np.pi * root * 2.004 * ph)) * sw
    k = tt % 1.0; tick = np.sin(2 * np.pi * 2100 * k) * np.exp(-k * 160)
    return cel(tt) * 0.5 + cel(tt - 0.63) * 0.17 + pad * 0.3 + tick * 0.12

def thumb(path):
    STATE["total"] = 55; im = backdrop(9.0).resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(im, "RGBA")
    sh = Image.new("L", (1280, 720)); q = np.clip(1.15 - np.linspace(0, 1, 1280) * 1.0, 0, 1) * 215
    sh = Image.fromarray(np.tile(q.astype("uint8"), (720, 1))); im.paste((9, 13, 42), (0, 0), sh); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((46, 40, 470, 122), 12, fill=(226, 234, 248)); d.text((258, 79), "白銀の城 PC版", font=nk(52), fill=INK, anchor="mm")
    d.text((44, 268), ERR1, font=fit(ERR1, sf_, 210, 1190), fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=(8, 12, 40))
    d.text((44, 500), "直し方4つ", font=sf_(200), fill=GOLD, anchor="lm", stroke_width=6, stroke_fill=(8, 12, 40))
    d.rectangle((0, 640, 1280, 720), fill=(214, 224, 242)); d.text((640, 678), ERR2, font=fit(ERR2, nk, 50, 1200), fill=INK, anchor="mm")
    im.save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 13), ("b", step_drawer(1), 9.0, 13), ("c", step_drawer(2), 7.5, 11), ("d", step_drawer(3), 11.0, 16), ("e", outro, 3.0, 6), ("f", step_drawer(0), 11.0, 13)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.25) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_celesta, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
