"""Handoff theme (Nintendo Switch to Switch 2 'まるごと転送' stops with error 2011-0301 / 2168-0002). Japanese.
Usage: handoff_make.py
Look: LIGHT and playful, like a tidy toy shelf on a winter morning: warm cream wall, big soft coral and sky-blue discs
that drift slowly, tiny snow dots falling. Charcoal ink, coral for the error and the key line, sky blue for data, mint
only for 'done'. Noto Sans CJK Black titles, Noto Sans CJK Bold pills. No logos, characters or console art: the two
consoles are plain rounded slabs with text labels.
Layout: TOP half is the picture: old console LEFT, new console RIGHT, a dotted lane between them. Data packets leave the
old console, hit a coral gate in the middle and bounce back; the error-code plate hangs under the gate for the whole
video. The new console's screen holds a four-part meter that fills as fixes finish, and at the end of each fix a few
packets get through. BOTTOM half is the instruction: a number bubble that bounces in, the title, and three rounded
PILLS that pop in one by one with an overshoot; the key pill is coral and its outline breathes. The reason line
fades in under the pills. Four small dots in the top-left corner show progress.
Motion: drifting discs, falling snow, travelling and bouncing packets, popping pills, breathing outline, meter fill.
Music: light music-box-like pluck in a major key over a soft two-note bass, medium tempo.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "switch2_marugoto_tensou_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

CREAM = (250, 246, 238); INK = (46, 48, 56); CORAL = (232, 84, 72); SKY = (64, 150, 226); MINT = (40, 176, 130)
SOFT = (255, 255, 255); GREY = (120, 124, 134); SLAB = (58, 62, 72)

CODE = "2011-0301 / 2168-0002"
VOICE, SPEED = "jf_alpha", 1.14
STEPS = [
    dict(title="両方の本体を最新に更新する", key=0,
         rows=["設定 › 本体 › 本体の更新", "SwitchとSwitch 2、両方で行う", "Ver.21.0.1以降でこのエラーは修正済み"],
         why="転送中にこの2つのコードが繰り返し出る問題は、本体更新で直されています",
         say="スイッチツーへのまるごと転送が、エラーで止まる時は、まず、両方の本体を最新に更新します。設定、本体、本体の更新です。"
             "エラーコード、ニーゼロイチイチ、ゼロサンゼロイチと、ニーイチロクハチ、ゼロゼロゼロニーは、本体更新で修正されています。"),
    dict(title="止まっても初期化せず、再起動する", key=0,
         rows=["両方の電源ボタンを12秒長押し", "もう一度電源を入れる", "画面の案内に従って転送を再開"],
         why="任天堂は「初期化は行わないように」と案内しています",
         say="二つ目。途中で進まなくなっても、初期化はしないでください。両方の本体の電源ボタンを、十二秒、長押しして切り、"
             "もう一度電源を入れると、転送を再開する案内が出ます。"),
    dict(title="ACアダプターと通信を整える", key=0,
         rows=["付属のACアダプターを両方につなぐ", "2台を近くに並べて置く", "どちらもインターネットに接続する"],
         why="アカウントの確認にインターネットを使うためです",
         say="三つ目は、環境です。本体に付属のエーシーアダプターを、両方につなぎ、二台を近くに並べます。"
             "アカウントの確認に使うので、どちらもインターネットにつないでおきます。"),
    dict(title="同じニンテンドーアカウントでログイン", key=2,
         rows=["Switch 2 の初回設定でログインする", "Switchで連携しているアカウントを使う", "「まるごと転送に進む」を選ぶ"],
         why="まるごと転送が使えるのは、Switch 2 の初回起動の時だけです",
         say="最後に、スイッチツーの初回設定では、今までのスイッチで連携している、ニンテンドーアカウントでログインして、"
             "まるごと転送に進む、を選びます。まるごと転送が使えるのは、初回起動の時だけです。"),
]
OUTRO = dict(tip="みまもり設定は、転送の前にSwitchで「最新のみまもり設定を取得」をしておくと安心です",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def wall(W, H):
    rng = np.random.default_rng(3)
    arr = np.ones((H, W, 3), np.float32) * np.array(CREAM, np.float32)
    arr += rng.normal(0, 1.6, (H, W))[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = wall(W, H)
DISCS = [(260, 250, 330, CORAL, 0.05, 0.0), (1650, 180, 280, SKY, 0.04, 1.7), (1120, 900, 380, SKY, 0.03, 3.1),
         (420, 980, 260, CORAL, 0.045, 4.4), (1850, 760, 200, MINT, 0.05, 2.2)]
_rs = np.random.default_rng(11)
SNOW = [(_rs.uniform(0, W), _rs.uniform(0, H), _rs.uniform(2, 5), _rs.uniform(18, 46), _rs.uniform(0, 6.28)) for _ in range(70)]

def backdrop(tg):
    im = BG.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for x, y, r, c, sp, ph in DISCS:
        cx = x + 60 * math.sin(tg * sp * 6.28 + ph); cy = y + 40 * math.cos(tg * sp * 6.28 * 0.8 + ph)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (30,))
    for x, y, r, v, ph in SNOW:
        yy = (y + tg * v) % (H + 20) - 10; xx = x + 14 * math.sin(tg * 0.7 + ph)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 230))
        d.ellipse((xx - r - 1, yy - r - 1, xx + r + 1, yy + r + 1), outline=(200, 206, 220, 120))
    im.paste(ov, (0, 0), ov)
    return im

def console(d, cx, cy, w, h, label, big=False):
    d.rounded_rectangle((cx - w / 2 + 8, cy - h / 2 + 12, cx + w / 2 + 8, cy + h / 2 + 12), 34, fill=(214, 208, 198))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 34, fill=SLAB)
    side = int(w * 0.14)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx - w / 2 + side, cy + h / 2), 34, fill=(88, 94, 108))
    d.rounded_rectangle((cx + w / 2 - side, cy - h / 2, cx + w / 2, cy + h / 2), 34, fill=(88, 94, 108))
    d.ellipse((cx - w / 2 + side / 2 - 14, cy - 44, cx - w / 2 + side / 2 + 14, cy - 16), fill=(150, 156, 170))
    d.ellipse((cx + w / 2 - side / 2 - 14, cy + 16, cx + w / 2 - side / 2 + 14, cy + 44), fill=(150, 156, 170))
    sx0, sy0, sx1, sy1 = cx - w / 2 + side + 10, cy - h / 2 + 14, cx + w / 2 - side - 10, cy + h / 2 - 14
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 10, fill=(244, 246, 250))
    d.text((cx, cy + h / 2 + 52), label, font=blk(40), fill=INK, anchor="mm")
    return sx0, sy0, sx1, sy1

LX, RX, CY = 330, 1560, 250
GX = 960

def picture(im, i, t, D, tg, final=False):
    d = ImageDraw.Draw(im)
    a = console(d, LX, CY, 400, 220, "Switch")
    b = console(d, RX, CY, 470, 250, "Switch 2")
    d.text(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), "送る", font=blk(54), fill=SKY, anchor="mm")
    # meter on the new console
    done = 4 if final else i + (1 if t > D * 0.82 else 0)
    mw = (b[2] - b[0] - 50) / 4
    for k in range(4):
        x0 = b[0] + 20 + k * (mw + 3.3)
        on = k < done
        d.rounded_rectangle((x0, b[1] + 70, x0 + mw, b[3] - 36), 8, fill=MINT if on else (222, 226, 232))
    d.text(((b[0] + b[2]) / 2, b[1] + 38), "転送完了" if final else "受け取り中", font=bld(30), fill=MINT if final else GREY, anchor="mm")
    # lane
    x0, x1 = LX + 230, RX - 265
    for k in range(34):
        x = x0 + (x1 - x0) * k / 33
        d.ellipse((x - 4, CY - 4, x + 4, CY + 4), fill=(206, 204, 198))
    opened = final or t > D * 0.82
    # packets
    for k in range(6):
        ph = (tg * 0.55 + k / 6) % 1.0
        if opened:
            x = x0 + (x1 - x0) * ph; y = CY; col = SKY
        else:
            lim = (GX - 60 - x0) / (x1 - x0)
            if ph < 0.6:
                u = ph / 0.6; x = x0 + (x1 - x0) * lim * u; y = CY; col = SKY
            else:
                u = (ph - 0.6) / 0.4; x = x0 + (x1 - x0) * lim * (1 - 0.35 * u); y = CY - 90 * math.sin(u * math.pi) ; col = CORAL
        d.rounded_rectangle((x - 17, y - 17, x + 17, y + 17), 8, fill=col)
    # gate
    if opened:
        d.rounded_rectangle((GX - 12, CY - 96, GX + 12, CY - 60), 8, fill=MINT)
        d.rounded_rectangle((GX - 12, CY + 60, GX + 12, CY + 96), 8, fill=MINT)
    else:
        sh = 3 * math.sin(tg * 9) if (tg * 0.55 * 6) % 1 > 0.55 else 0
        d.rounded_rectangle((GX - 14 + sh, CY - 96, GX + 14 + sh, CY + 96), 10, fill=CORAL)
        d.ellipse((GX - 40 + sh, CY - 40, GX + 40 + sh, CY + 40), fill=CORAL, outline=CREAM, width=6)
        d.line((GX - 16 + sh, CY - 16, GX + 16 + sh, CY + 16), fill=SOFT, width=9)
        d.line((GX - 16 + sh, CY + 16, GX + 16 + sh, CY - 16), fill=SOFT, width=9)
    # code plate, always on screen
    pw = 900
    d.rounded_rectangle((GX - pw / 2, 392, GX + pw / 2, 500), 26, fill=SOFT, outline=CORAL, width=6)
    d.rounded_rectangle((GX - pw / 2 + 16, 410, GX - pw / 2 + 206, 482), 18, fill=CORAL)
    d.text((GX - pw / 2 + 111, 445), "エラーコード", font=blk(28), fill=SOFT, anchor="mm")
    d.text((GX + 105, 444), CODE, font=blk(50), fill=CORAL, anchor="mm")
    # label
    d.text((GX, 70), "まるごと転送が止まる", font=blk(44), fill=INK, anchor="mm")
    # progress dots
    for k in range(4):
        cx = 70 + k * 44
        col = MINT if k < done else (CORAL if k == i and not final else (214, 210, 202))
        d.ellipse((cx - 14, 56, cx + 14, 84), fill=col)

def pill(im, x, y, w, h, text, p, key, tg):
    if p <= 0: return
    sc = back(p)
    ww, hh = int(w * sc), int(h * sc)
    cx, cy = x + w / 2, y + h / 2
    d = ImageDraw.Draw(im, "RGBA")
    fillc = CORAL if key else SOFT
    d.rounded_rectangle((cx - ww / 2 + 5, cy - hh / 2 + 8, cx + ww / 2 + 5, cy + hh / 2 + 8), hh // 2, fill=(60, 50, 40, 40))
    d.rounded_rectangle((cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2), hh // 2, fill=fillc, outline=None if key else (226, 220, 208), width=3)
    if key and p >= 1:
        g = 8 + 6 * math.sin(tg * 3.2)
        d.rounded_rectangle((cx - ww / 2 - g, cy - hh / 2 - g, cx + ww / 2 + g, cy + hh / 2 + g), int(hh / 2 + g), outline=CORAL + (150,), width=5)
    if p > 0.5:
        f = fit(text, blk if key else bld, 50 if key else 46, w - 110)
        d.text((cx, cy - 3), text, font=f, fill=SOFT if key else INK, anchor="mm")

def instruction(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im)
    # number bubble
    p = 1.0 if first else min(1.0, t / 0.45)
    r = int(82 * (back(p) if not first else 1))
    by = 640 - (0 if first else int(40 * math.sin(min(1, t / 0.45) * math.pi)))
    d.ellipse((150 - r, by - r, 150 + r, by + r), fill=SKY)
    d.text((150, by - 6), str(i + 1), font=blk(int(r * 1.3)), fill=SOFT, anchor="mm")
    d.text((150, 760), "対処法", font=bld(34), fill=SKY, anchor="mm")
    q = 1.0 if first else ease((t - 0.15) / 0.4)
    col = tuple(int(INK[j] * q + CREAM[j] * (1 - q)) for j in range(3))
    f = fit(s["title"], blk, 78, 1560)
    d.text((270 + int(30 * (1 - q)), 602), s["title"], font=f, fill=col, anchor="lm")
    t0 = -9 if first else 0.75
    for k, r_ in enumerate(s["rows"]):
        pp = (t - t0 - k * 0.55) / 0.4
        pill(im, 270, 676 + k * 104, 1480, 88, r_, min(1.0, pp), k == s["key"], tg)
    whyline(im, s["why"], t, max(1.0 if first else 2.4, D * 0.62))

def whyline(im, txt, t, start, pre="理由："):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im, "RGBA")
    s = pre + txt
    f = fit(s, med, 36, 1700)
    d.text((960, 1028 + int(14 * (1 - p))), s, font=f, fill=INK + (int(255 * p),), anchor="mm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg)
    picture(im, i, t, D, tg)
    instruction(im, i, s, t, D, tg, i == 0)
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg)
    picture(im, 4, t, D, tg, final=True)
    d = ImageDraw.Draw(im)
    d.text((960, 590), "この順番で試す", font=blk(64), fill=INK, anchor="mm")
    for k, s in enumerate(STEPS):
        p = min(1.0, (t - 0.15 - k * 0.22) / 0.35)
        if p <= 0: continue
        x = 110 + (k % 2) * 870; y = 660 + (k // 2) * 120
        pill(im, x, y, 830, 96, f"{k + 1}　{s['title']}", p, False, tg)
    whyline(im, OUTRO["tip"], t, 1.2, pre="ひとこと：")
    return im

def bed_box(tt):
    mel = np.array((523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.0, 698.46, 493.88, 587.33, 783.99, 587.33, 523.25, 659.25, 783.99, 1046.5))
    st = 0.3; idx = (tt // st).astype(int) % len(mel); on = tt % st
    f = mel[idx]
    box = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.0 * tt)) * np.exp(-on * 9)
    bn = np.array((130.81, 146.83, 123.47, 130.81))[(tt // 1.2).astype(int) % 4]
    bon = tt % 0.6
    bass = np.sin(2 * np.pi * bn * tt) * np.exp(-bon * 3.5)
    return box * 0.5 + bass * 0.45

def thumb(path):
    im = backdrop(2.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 330, 112), 36, fill=SKY); d.text((190, 74), "Switch 2", font=blk(44), fill=SOFT, anchor="mm")
    d.text((50, 210), "まるごと転送", font=blk(120), fill=INK, anchor="lm")
    d.text((50, 360), "できない", font=blk(150), fill=CORAL, anchor="lm")
    d.rounded_rectangle((50, 470, 900, 570), 24, fill=SOFT, outline=CORAL, width=6)
    d.text((475, 518), CODE, font=blk(62), fill=CORAL, anchor="mm")
    d.rounded_rectangle((50, 600, 420, 684), 42, fill=INK); d.text((235, 640), "直し方4つ", font=blk(50), fill=SOFT, anchor="mm")
    d.ellipse((1000, 120, 1200, 320), fill=CORAL); d.line((1050, 170, 1150, 270), fill=SOFT, width=26); d.line((1050, 270, 1150, 170), fill=SOFT, width=26)
    im.save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 50
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 14, 0.0)), ("b", step_draw(1, STEPS[1], 3.2, 10, 17.0)),
                       ("c", step_draw(3, STEPS[3], 10.5, 12, 44.0)), ("d", outro_draw(2.5, 4, 52.0))):
            im.save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_box, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
