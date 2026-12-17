"""Field-map theme (Attack on Titan 3, Steam: controller not responding). Japanese.
Usage: fieldmap_make.py
Look: an expedition field map on worn parchment: tan paper grain, olive contour lines, a dashed route, a slowly turning
compass rose, stitched leather edge. Olive green + parchment + signal red, cream text. Noto Sans CJK Black titles,
Noto Serif CJK for notes. No logos, characters or game art.
Layout: LEFT a plain drawn gamepad with red 'no signal' rings that pulse; a stencil plate under it keeps the symptom
text on screen all video. RIGHT: a full-width olive ribbon slides in from the right carrying the step number and title,
then a big KEY plate (the one thing to press or pick) pops in with an overshoot, then numbered notes fade up one by one.
TOP RIGHT: four route flags, the current one raised. When a step is nearly done the gamepad rings turn green with a tick.
Motion: slow map pan, turning compass, sliding ribbon, popping key plate, pulsing rings, flags.
Music: soft marching pulse (low drum + open fifths) with a plucked melody.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "aot3_steam_controller_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def sr(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)

W, H = 1920, 1080
PAPER = (222, 204, 166); OLIVE = (62, 78, 48); DOLIVE = (38, 50, 32); RED = (188, 44, 40); CREAM = (248, 240, 220); BROWN = (92, 62, 38); GREEN = (64, 150, 84); INKC = (40, 32, 24)
ERR = "コントローラーが反応しない"
GAME = "進撃の巨人3  Steam版"
VOICE, SPEED = "jf_alpha", 1.2
STEPS = [
    dict(title="デスクトップに切り替えて戻る", key="Alt + Tab", notes=["Alt と Tab を同時に押す", "デスクトップに切り替わる", "もう一度ゲームの画面を選ぶ"],
         why="入力が別のウィンドウに取られているだけの場合に効きます",
         say="進撃の巨人スリー、スチーム版でコントローラーが反応しない？その一。キーボードのオルトとタブを同時に押してデスクトップに切り替え、もう一度ゲームの画面に戻ります。入力が別のウィンドウに取られているだけなら、これで動きます。"),
    dict(title="Steam入力を切り替える", key="Steam入力を無効にする", notes=["ライブラリでゲームを右クリック", "プロパティ › コントローラ", "変わらなければ「有効」も試す"],
         why="コーエーテクモのサポートが案内している手順です",
         say="その二。スチームのライブラリでゲームを右クリックして、プロパティ、コントローラの順に開き、スチーム入力を無効にする、を選びます。コーエーテクモのサポートが案内している方法です。だめなら、有効も試します。"),
    dict(title="つないでから起動し直す", key="USBケーブルで有線接続", notes=["ゲームを完全に終了する", "コントローラーを先につなぐ", "そのあとでゲームを起動"],
         why="途中でスリープしたコントローラーは再起動まで認識されません",
         say="その三。ゲームを完全に終了し、コントローラーをユーエスビーケーブルでつないでから、起動し直します。途中でスリープしたコントローラーは、ゲームを再起動するまで認識されないためです。"),
    dict(title="Steamを管理者として実行", key="管理者として実行", notes=["Steamを終了する", "ショートカットを右クリック", "だめならBig Pictureから起動"],
         why="権限不足で入力が届かない場合があります",
         say="その四。スチームをいったん終了し、ショートカットを右クリックして、管理者として実行、を選びます。それでもだめなら、ビッグピクチャーモードから一度起動してみてください。"),
]
OUTRO = "何番で直ったか、コメントで教えてください。くわしい手順は概要欄のブログへ。"

rng = np.random.default_rng(1218)
BW, BH = 2200, 1240
def _paper():
    g = rng.normal(0, 5, (BH, BW, 1)); coarse = np.array(Image.fromarray((rng.random((BH // 40 + 2, BW // 40 + 2)) * 255).astype("uint8")).resize((BW, BH), Image.BICUBIC), dtype=float)[..., None] / 255
    a = np.array(PAPER, dtype=float)[None, None, :] + g + (coarse - 0.5) * 26
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im, "RGBA")
    for cx, cy, n in ((BW * 0.2, BH * 0.3, 7), (BW * 0.8, BH * 0.72, 8), (BW * 0.6, BH * 0.15, 5)):
        for r in range(1, n + 1):
            R = r * 62
            pts = [(cx + R * math.cos(a / 72 * 6.283) * (1 + 0.14 * math.sin(a / 9 + r)), cy + R * 0.7 * math.sin(a / 72 * 6.283) * (1 + 0.12 * math.cos(a / 6 + r))) for a in range(73)]
            d.line(pts, fill=(96, 110, 70, 120), width=2)
    for x in range(0, BW, 110): d.line([(x, 0), (x, BH)], fill=(120, 100, 70, 46), width=1)
    for y in range(0, BH, 110): d.line([(0, y), (BW, y)], fill=(120, 100, 70, 46), width=1)
    px, py = 0, BH * 0.86
    for k in range(60):
        nx, ny = px + 38, BH * 0.86 - 260 * math.sin(k / 9) - k * 4
        if k % 2 == 0: d.line([(px, py), (nx, ny)], fill=(150, 50, 40, 170), width=5)
        px, py = nx, ny
    yy = np.linspace(-1, 1, BH)[:, None]; xx = np.linspace(-1, 1, BW)[None, :]
    v = 1 - np.clip(xx ** 2 * 0.5 + yy ** 2 * 0.6, 0, 1) * 0.42
    return Image.fromarray((np.array(im, dtype=float) * v[..., None]).astype("uint8"))
BG = _paper()

def compass(d, cx, cy, R, ang):
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=BROWN + (150,), width=4); d.ellipse((cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78), outline=BROWN + (90,), width=2)
    for k in range(8):
        a = ang + k * math.pi / 4; L = R * (0.95 if k % 2 == 0 else 0.55); wd = R * 0.13
        tip = (cx + math.cos(a) * L, cy + math.sin(a) * L); l = (cx + math.cos(a + 1.57) * wd, cy + math.sin(a + 1.57) * wd); r = (cx + math.cos(a - 1.57) * wd, cy + math.sin(a - 1.57) * wd)
        d.polygon([tip, l, (cx, cy)], fill=(RED if k == 6 else BROWN) + (170,)); d.polygon([tip, r, (cx, cy)], fill=(120, 90, 60, 120))

def gamepad(d, cx, cy, s, col):
    d.rounded_rectangle((cx - 150 * s, cy - 70 * s, cx + 150 * s, cy + 40 * s), int(50 * s), fill=col)
    for sg in (-1, 1):
        d.ellipse((cx + sg * 150 * s - 78 * s, cy - 40 * s, cx + sg * 150 * s + 78 * s, cy + 130 * s), fill=col)
    d.rectangle((cx - 124 * s, cy - 26 * s, cx - 76 * s, cy - 10 * s), fill=PAPER); d.rectangle((cx - 108 * s, cy - 42 * s, cx - 92 * s, cy + 6 * s), fill=PAPER)
    for ax, ay in ((100, -40), (128, -18), (72, -18), (100, 4)): d.ellipse((cx + ax * s - 11 * s, cy + ay * s - 11 * s, cx + ax * s + 11 * s, cy + ay * s + 11 * s), fill=PAPER)
    for sg in (-1, 1): d.ellipse((cx + sg * 48 * s - 22 * s, cy + 14 * s, cx + sg * 48 * s + 22 * s, cy + 58 * s), fill=PAPER, outline=DOLIVE, width=3)

def left(im, tg, okp):
    d = ImageDraw.Draw(im, "RGBA"); cx, cy = 360, 500
    col = GREEN if okp > 0 else RED
    for k in range(3):
        ph = (tg * 0.8 + k / 3) % 1; R = 150 + ph * 150
        d.ellipse((cx - R, cy - 20 - R, cx + R, cy - 20 + R), outline=col + (int(190 * (1 - ph)),), width=6)
    wob = math.sin(tg * 2.2) * 5 * (1 - okp)
    gamepad(d, cx + wob, cy, 1.25, DOLIVE)
    if okp > 0:
        d.ellipse((cx + 120, cy - 220, cx + 240, cy - 100), fill=GREEN + (int(255 * min(1, okp * 2)),)); check(d, cx + 180, cy - 158, 60, okp, CREAM, 11)
    else:
        d.ellipse((cx + 120, cy - 220, cx + 240, cy - 100), fill=RED); d.line([(cx + 152, cy - 188), (cx + 208, cy - 132)], fill=CREAM, width=12); d.line([(cx + 208, cy - 188), (cx + 152, cy - 132)], fill=CREAM, width=12)
    d.rounded_rectangle((70, 760, 650, 990), 10, fill=DOLIVE + (245,), outline=BROWN, width=5)
    for x in range(86, 640, 26): d.line([(x, 772), (x + 12, 772)], fill=(200, 180, 140, 160), width=2); d.line([(x, 978), (x + 12, 978)], fill=(200, 180, 140, 160), width=2)
    d.text((360, 826), GAME, font=bd(38), fill=(214, 196, 150), anchor="mm")
    d.text((360, 912), ERR, font=fit(ERR, bk, 50, 540), fill=CREAM, anchor="mm")

def flags(d, idx, done_all=False):
    for i in range(len(STEPS)):
        x = 1420 + i * 112; act = i == idx and not done_all; done = i < idx or done_all; y = 84 - (16 if act else 0)
        d.line([(x, y - 26), (x, 124)], fill=BROWN, width=6)
        d.polygon([(x + 3, y - 26), (x + 76, y - 4), (x + 3, y + 20)], fill=(RED if act else GREEN if done else (150, 136, 104)) + (255,))
        d.text((x + 26, y - 4), str(i + 1), font=bk(26), fill=CREAM, anchor="mm")

def step_frame(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = pan(BG, W, H, (tg / 60) % 1, zoom=0.05, dx=0.5, dy=0.3)
        d = ImageDraw.Draw(im, "RGBA"); compass(d, 1150, 120, 78, tg * 0.12)
        okp = ease((t - dur * 0.86) / 0.4)
        left(im, tg, okp); flags(d, i)
        sl = 0 if i == 0 else int((1 - ease(t / 0.5)) * 1300)
        x0 = 720 + sl
        d.polygon([(x0, 190), (W + 20 + sl, 190), (W + 20 + sl, 340), (x0, 340), (x0 + 34, 265)], fill=OLIVE + (250,))
        d.line([(x0 + 20, 204), (W + sl, 204)], fill=(214, 196, 150, 150), width=2); d.line([(x0 + 20, 326), (W + sl, 326)], fill=(214, 196, 150, 150), width=2)
        d.rounded_rectangle((x0 + 70, 222, x0 + 250, 308), 12, fill=RED); d.text((x0 + 160, 263), f"その{i + 1}", font=bk(58), fill=CREAM, anchor="mm")
        d.text((x0 + 284, 263), s["title"], font=fit(s["title"], bk, 68, 880), fill=CREAM, anchor="lm")
        kp = 1.0 if i == 0 else back((t - 0.55) / 0.45) if t > 0.55 else 0
        if kp > 0:
            f = fit(s["key"], bk, 104, 980); tw = tl(s["key"], f); cx, cy = 1290, 480
            hw = (tw / 2 + 60) * kp; hh = 82 * kp; br = 0.5 + 0.5 * math.sin(tg * 3.2)
            d.rounded_rectangle((cx - hw - 8, cy - hh - 8, cx + hw + 8, cy + hh + 8), 22, outline=RED + (int(110 + 120 * br),), width=5)
            d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 18, fill=CREAM + (250,), outline=INKC, width=5)
            if kp > 0.9: d.text((cx, cy - 4), s["key"], font=f, fill=INKC, anchor="mm")
        for k, nt in enumerate(s["notes"]):
            st = (0.5 if i == 0 else 1.2) + (dur * 0.52) * k / len(s["notes"]); p = ease((t - st) / 0.5)
            if p <= 0: continue
            y = 640 + k * 92 + int((1 - p) * 26)
            d.ellipse((770, y - 30, 830, y + 30), fill=OLIVE + (int(255 * p),)); d.text((800, y - 2), str(k + 1), font=bk(36), fill=CREAM + (int(255 * p),), anchor="mm")
            d.text((860, y - 2), nt, font=fit(nt, bd, 52, 960), fill=INKC + (int(255 * p),), anchor="lm")
        wp = ease((t - dur * 0.7) / 0.5)
        if wp > 0:
            d.rounded_rectangle((740, 930, 1850, 1010), 10, fill=(248, 240, 220, int(215 * wp)), outline=BROWN + (int(255 * wp),), width=3)
            d.text((770, 968), "なぜ効く：" + s["why"], font=fit("なぜ効く：" + s["why"], sr, 36, 1050), fill=BROWN + (int(255 * wp),), anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im = pan(BG, W, H, (tg / 60) % 1, zoom=0.05, dx=0.5, dy=0.3); d = ImageDraw.Draw(im, "RGBA"); compass(d, 1150, 120, 78, tg * 0.12)
    left(im, tg, 1.0); flags(d, 9, True)
    d.polygon([(720, 190), (W + 20, 190), (W + 20, 340), (720, 340), (754, 265)], fill=OLIVE + (250,))
    d.text((800, 263), "何番で直りましたか？", font=bk(76), fill=CREAM, anchor="lm")
    for i, s in enumerate(STEPS):
        p = ease((t - 0.2 - i * 0.3) / 0.4)
        if p <= 0: continue
        y = 450 + i * 124
        d.rounded_rectangle((760, y - 46, 880, y + 46), 12, fill=RED + (int(255 * p),)); d.text((820, y - 2), str(i + 1), font=bk(60), fill=CREAM + (int(255 * p),), anchor="mm")
        d.text((910, y - 2), s["title"], font=fit(s["title"], bk, 58, 920), fill=INKC + (int(255 * p),), anchor="lm")
    return im

def bed(tt):
    beat = 0.5; ph = tt % beat; n = (tt // beat).astype(int)
    drum = np.sin(2 * np.pi * (60 + 50 * np.exp(-ph * 26)) * ph) * np.exp(-ph * 10) * np.where(n % 4 == 3, 0.5, 1.0)
    roots = np.array((146.83, 146.83, 130.81, 110.0))[(tt // (beat * 4)).astype(int) % 4]
    pad = (np.sin(2 * np.pi * roots * tt) + 0.7 * np.sin(2 * np.pi * roots * 1.5 * tt)) * 0.3
    mel = np.array((293.66, 349.23, 440.0, 392.0, 349.23, 293.66, 261.63, 329.63))[(tt // (beat / 2 * 2)).astype(int) % 8]
    pl = np.sin(2 * np.pi * mel * tt) * np.exp(-(tt % beat) * 6) * 0.4
    return drum * 0.5 + pad + pl

def thumb():
    im = pan(BG, W, H, 0.3, zoom=0.05, dx=0.5, dy=0.3); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 120, W, 520), fill=OLIVE + (250,))
    d.text((W // 2, 250), "コントローラーが", font=bk(170), fill=CREAM, anchor="mm"); d.text((W // 2, 420), "反応しない", font=bk(170), fill=(255, 214, 120), anchor="mm")
    d.text((120, 640), "進撃の巨人3 Steam版", font=bk(90), fill=INKC, anchor="lm")
    d.rounded_rectangle((120, 760, 760, 960), 20, fill=RED); d.text((440, 856), "直し方4つ", font=bk(120), fill=CREAM, anchor="mm")
    gamepad(d, 1450, 800, 1.5, DOLIVE)
    im.resize((1280, 720), Image.LANCZOS).save(f"{O}/{NAME}_thumb_pil.jpg", quality=92)

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS): segs.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.4))
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, total, starts = render(O, NAME, W, H, segs, [step_frame(i) for i in range(len(STEPS))] + [outro], bed, music_db=-30)
    thumb()
    print(out, round(total, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in starts])
