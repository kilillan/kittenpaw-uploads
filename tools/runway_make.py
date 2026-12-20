"""Night runway theme (ACE COMBAT 8: WINGS OF THEVE, Steam: error code ST-3100001 in ACE COMBAT ONLINE). Japanese.
Usage: runway_make.py
Look: a runway at night seen from the threshold: near-black ground, a thin indigo horizon glow, white edge lights and
amber centre-line lights that stream toward the viewer in perspective. Taxiway-sign colours: black plates with yellow
type, yellow plates with black type; sodium amber for the item to press, green only when a step is done, red only for
the error plate. Noto Sans CJK Black for signs and titles, Noto Serif CJK for the reason line, DejaVu Sans Mono for
the code. (Deliberately unlike the daytime cockpit HUD look used for the English video on the same code.)
Layout: SPLIT SCREEN. LEFT 'symptom' column: an analog clock whose red hand drifts off the hour (the cause) and snaps
back green when synced, with the exact error code on a red plate under it for the whole video. RIGHT 'fix' column: a
row of four taxiway signs as the step counter, the step title, then a menu-path breadcrumb whose rows SLIDE in from the
right; the row to press ZOOMS up inside an amber frame. The reason line sits at the foot of the column.
Motion: streaming runway lights, drifting clock hand, sliding rows, zoom on the key row, sign flip to green.
Music: slow low pulse with a soft fifth pad and a distant two-tone beacon.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ace_combat_8_st3100001_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def sr(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)
def mono(s): return font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)

W, H = 1920, 1080
YEL = (255, 208, 0); AMBER = (255, 160, 40); WHITE = (246, 246, 240); RED = (232, 52, 52); GREEN = (70, 220, 120)
PLATE = (14, 14, 18); DIM = (150, 156, 176); INK = (10, 10, 14)
ERR = "ST-3100001"
VOICE, SPEED = "jf_alpha", 1.3
STEPS = [
    dict(sign="時刻を同期", title="Windowsの時計を同期する", lines=["設定 › 時刻と言語", "日付と時刻 › 追加の設定", "「今すぐ同期」を押す"], key=2,
         why="公式の対処法です。同期したらゲームを再起動します。",
         say="エースコンバットエイトで、エラーコード、エスティー、さんいちゼロゼロ、ゼロゼロいち、が出た時。ひとつめ。ウィンドウズの設定から、時刻と言語、日付と時刻を開いて、今すぐ同期を押します。これが公式の直し方です。同期できたら、ゲームを再起動します。"),
    dict(sign="自動に設定", title="時刻を自動にしておく", lines=["同じ「日付と時刻」の画面", "「時刻を自動的に設定する」をオン", "Steamを終了して起動し直す"], key=1,
         why="自動にしておくと、時計がまたずれるのを防げます。",
         say="ふたつめ。同じ画面で、時刻を自動的に設定する、をオンにします。そのあとスチームを完全に終了して、ゲームを起動し直します。"),
    dict(sign="OSを確認", title="対応OSかどうか確認する", lines=["正式サポートは Windows 11 だけ", "Windows 10・Linux・SteamOS は対象外", "マッチングエラーや切断の原因に"], key=0,
         why="公式ガイドの案内です。対象外のOSは切断の原因に。",
         say="みっつめ。オーエスを確認します。公式にサポートされているのは、ウィンドウズイレブンだけです。ウィンドウズテン、リナックス、スチームオーエスは対象外で、マッチングエラーや切断の原因になると案内されています。"),
    dict(sign="SSDに入れる", title="ゲームをSSDに入れる", lines=["インストール先を確認する", "かならず高速なSSDへ", "グラフィックドライバーも更新"], key=1,
         why="HDDではなくSSDへ。公式ガイドの確認項目です。",
         say="よっつめ。ゲームの入れ場所です。ハードディスクではなく、かならず高速なエスエスディーにインストールします。あわせて、起動時に案内されるグラフィックドライバーも更新しておきましょう。"),
]
OUTRO = "それでも出る時は、公式の不具合報告スレッドへ。くわしい手順は概要欄のブログにあります。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(3100)
VPX, VPY = 960, 470
def _night():
    yy = np.linspace(0, 1, H)[:, None]; hz = VPY / H
    glow = np.exp(-((yy - hz) / 0.07) ** 2)
    r = 6 + 34 * glow; g = 8 + 30 * glow; b = 20 + 74 * glow
    sky = (yy < hz)
    r = r + sky * 4; b = b + sky * 14 * (1 - yy / hz)
    a = np.repeat(np.stack([r, g, b], -1), W, axis=1) + rng.normal(0, 1.1, (H, W, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for _ in range(110):
        x = rng.uniform(0, W); y = rng.uniform(0, VPY - 60); v = int(rng.uniform(90, 200))
        d.point((x, y), fill=(v, v, min(255, v + 30)))
    return im
NIGHT = _night()

def backdrop(tg):
    im = NIGHT.copy(); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ph = (tg * 0.55) % 1.0
    for k in range(16):
        z = 0.35 + (k + 1 - ph) * 0.42          # distance: small = near
        s = 1 / z; y = VPY + 250 * s
        if y > H + 40: continue
        a = int(min(255, 60 + 220 * min(1, s)))
        for lane, col, wide in ((-1, WHITE, 1), (1, WHITE, 1), (0, AMBER, 0)):
            x = VPX + lane * 760 * s; r = max(2, 11 * s) if wide else max(2, 7 * s)
            d.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=col + (a // 6,))
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))
    for k in range(9):                           # green threshold bar at the far end
        x = VPX - 60 + k * 15; d.ellipse((x - 3, VPY + 14, x + 3, VPY + 20), fill=GREEN + (200,))
    im.paste(ov, (0, 0), ov)
    return im

def plate(im, box, fill, alpha=235, outline=None, rad=14, w=4):
    x0, y0, x1, y1 = [int(v) for v in box]; ov = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), rad, fill=fill + (alpha,), outline=outline, width=w)
    im.paste(ov, (x0, y0), ov)

CLX, CLY, CLR = 330, 330, 190
def clock(im, tg, synced_p):
    """synced_p 0 = drifting (red), 1 = synced (green)"""
    plate(im, (70, 90, 590, 600), PLATE, 225, DIM + (120,), 22)
    d = ImageDraw.Draw(im)
    d.text((330, 122), "PCの時計", font=bd(30), fill=DIM, anchor="mm")
    col = tuple(int(RED[k] + (GREEN[k] - RED[k]) * synced_p) for k in range(3))
    d.ellipse((CLX - CLR, CLY - CLR + 20, CLX + CLR, CLY + CLR + 20), fill=(22, 24, 34), outline=col, width=8)
    cy = CLY + 20
    for k in range(12):
        a = math.radians(k * 30); r0 = CLR - (34 if k % 3 == 0 else 22)
        d.line([(CLX + r0 * math.sin(a), cy - r0 * math.cos(a)), (CLX + (CLR - 12) * math.sin(a), cy - (CLR - 12) * math.cos(a))], fill=WHITE, width=6 if k % 3 == 0 else 3)
    drift = (1 - synced_p) * (34 + 10 * math.sin(tg * 1.3))     # degrees off
    d.line([(CLX, cy), (CLX + 96 * math.sin(math.radians(300)), cy - 96 * math.cos(math.radians(300)))], fill=WHITE, width=12)
    # ghost of the true position
    if synced_p < 1: d.line([(CLX, cy), (CLX, cy - 150)], fill=DIM + (0,) if False else (70, 74, 92), width=6)
    am = math.radians(drift)
    d.line([(CLX, cy), (CLX + 150 * math.sin(am), cy - 150 * math.cos(am))], fill=col, width=9)
    d.ellipse((CLX - 12, cy - 12, CLX + 12, cy + 12), fill=col)
    lab = "同期OK" if synced_p > 0.6 else "時計がずれている"
    d.text((330, 566), lab, font=bk(36), fill=col, anchor="mm")

def errplate(im, tg, fixed=False):
    col = GREEN if fixed else RED
    plate(im, (70, 630, 590, 860), PLATE, 240, col + (255,), 18, 6)
    d = ImageDraw.Draw(im)
    bl = 1 if fixed else 0.6 + 0.4 * (0.5 + 0.5 * math.sin(tg * 4))
    d.rounded_rectangle((94, 652, 566, 706), 10, fill=tuple(int(v * bl) for v in col))
    d.text((330, 678), "オンライン復帰" if fixed else "エラーコード", font=bk(34), fill=INK if fixed else WHITE, anchor="mm")
    d.text((330, 766), ERR, font=fit(ERR, mono, 74, 470), fill=WHITE, anchor="mm")
    d.text((330, 830), "ACE COMBAT 8 ・ Steam版", font=bd(28), fill=DIM, anchor="mm")

RX0, RX1 = 660, 1850
def signs(im, idx, tg, all_done=False):
    d = ImageDraw.Draw(im); n = 4; gap = 18; wd = (RX1 - RX0 - gap * (n - 1)) // n
    for k in range(n):
        x0 = RX0 + k * (wd + gap); done = k < idx or all_done; cur = k == idx and not all_done
        fill = GREEN if done else YEL if cur else PLATE; tc = INK if (done or cur) else YEL
        d.rounded_rectangle((x0, 70, x0 + wd, 150), 10, fill=fill, outline=YEL if not (done or cur) else None, width=3)
        d.text((x0 + 40, 108), str(k + 1), font=bk(46), fill=tc, anchor="mm")
        lab = STEPS[k]["sign"]; f = fit(lab, bk, 34, wd - (140 if done else 90))
        d.text((x0 + 76, 108), lab, font=f, fill=tc, anchor="lm")
        if done: check(d, x0 + wd - 30, 110, 22, 1, INK, 6)

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg)
        if i == 0: sp = ease((t - dur * 0.62) / 0.6)
        else: sp = 1.0
        clock(im, tg, sp); errplate(im, tg)
        plate(im, (RX0 - 20, 180, RX1 + 20, 1020), PLATE, 168, YEL + (90,), 22, 3)
        signs(im, i, tg)
        d = ImageDraw.Draw(im)
        p = 1.0 if i == 0 else ease(t / 0.45)
        d.text((RX0 + 20, 216 + 30), f"直し方 {i + 1}", font=bk(40), fill=YEL, anchor="lm")
        f = fit(s["title"], bk, 84, RX1 - RX0 - 40)
        d.text((RX0 + 20 + int((1 - p) * 80), 350), s["title"], font=f, fill=tuple(int(PLATE[k] + (WHITE[k] - PLATE[k]) * p) for k in range(3)), anchor="lm")
        d.line([(RX0 + 20, 420), (RX1 - 20, 420)], fill=YEL, width=4)
        n = len(s["lines"]); span = max(2.2, dur - 3.4)
        for j, ln in enumerate(s["lines"]):
            t0 = (0.3 if i else 0.0) + j * span / n * 0.75
            el = t - t0
            if i == 0 and j == 0: el = 9
            if el <= 0: continue
            q = ease(el / 0.4); key = j == s["key"]
            zoom = ease((el - 0.5) / 0.5) if key else 0
            y = 510 + j * 138; x = RX0 + 30 + int((1 - q) * 380)
            size = int(52 + 12 * zoom)
            f = fit(ln, bk if key else bd, size, RX1 - RX0 - 170)
            if key and zoom > 0:
                pu = 3 * math.sin(tg * 5)
                bx = (x - 16 - pu, y - 56 - pu, min(RX1 - 10, x + 96 + tl(ln, f) + 20 + pu), y + 56 + pu)
                d.rounded_rectangle(bx, 16, fill=(60, 42, 8), outline=AMBER, width=int(3 + 4 * zoom))
            d.rounded_rectangle((x, y - 30, x + 60, y + 30), 8, fill=AMBER if key else (44, 46, 60))
            d.text((x + 30, y - 2), str(j + 1), font=bk(38), fill=INK if key else WHITE, anchor="mm")
            c = tuple(int(PLATE[k] + ((AMBER if key else WHITE)[k] - PLATE[k]) * q) for k in range(3))
            d.text((x + 90, y - 4), ln, font=f, fill=c, anchor="lm")
        pw = ease((t - ((0.3 if i else 0.0) + span * 0.85)) / 0.6)
        if pw > 0:
            fw, wl = wrap(s["why"], sr, 40, RX1 - RX0 - 190, lines=2, cjk=True)
            d.rounded_rectangle((RX0 + 20, 918, RX0 + 136, 978), 8, fill=tuple(int(v * pw) for v in YEL))
            d.text((RX0 + 78, 946), "理由", font=bk(34), fill=INK, anchor="mm")
            for qn, l in enumerate(wl):
                d.text((RX0 + 160, 948 + qn * 50 - (25 if len(wl) > 1 else 0)), l, font=fw, fill=tuple(int(30 + (WHITE[k] - 30) * pw) for k in range(3)), anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); clock(im, tg, 1.0); errplate(im, tg, t > 0.8)
    plate(im, (RX0 - 20, 180, RX1 + 20, 1020), PLATE, 168, YEL + (90,), 22, 3)
    signs(im, 4, tg, True); d = ImageDraw.Draw(im)
    d.text((RX0 + 20, 246), "まとめ", font=bk(40), fill=YEL, anchor="lm")
    d.text((RX0 + 20, 350), "何番で直りましたか？", font=bk(84), fill=WHITE, anchor="lm")
    d.line([(RX0 + 20, 420), (RX1 - 20, 420)], fill=YEL, width=4)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = 500 + k * 100
        check(d, RX0 + 60, y, 30, ease((t - 0.45 - k * 0.3) / 0.35), GREEN, 8)
        d.text((RX0 + 120, y - 4), f"{k + 1}  {s['title']}", font=bd(52), fill=tuple(int(30 + (WHITE[q] - 30) * p) for q in range(3)), anchor="lm")
    p = ease((t - 1.6) / 0.6)
    if p > 0: d.text((RX0 + 30, 950), "番号をコメントで ・ くわしくは概要欄のブログへ", font=sr(40), fill=tuple(int(30 + (AMBER[k] - 30) * p) for k in range(3)), anchor="lm")
    return im

def bed_runway(tt):
    f0 = 73.42; beat = tt % 1.2
    pulse = np.sin(2 * np.pi * f0 * tt) * np.exp(-beat * 2.2)
    pad = (np.sin(2 * np.pi * 146.83 * tt) + 0.7 * np.sin(2 * np.pi * 220.0 * tt) + 0.3 * np.sin(2 * np.pi * 293.66 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 4.8))
    bp = tt % 4.8
    beacon = np.sin(2 * np.pi * 880 * tt) * np.exp(-bp * 6) + np.sin(2 * np.pi * 659.25 * tt) * np.exp(-((bp - 0.35) % 4.8) * 6) * (bp > 0.35)
    return pulse * 0.6 + pad * 0.22 + beacon * 0.16

def thumb(path):
    im = backdrop(1.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 520, 120), 10, fill=YEL); d.text((280, 78), "エースコンバット8", font=bk(48), fill=INK, anchor="mm")
    f = fit(ERR, mono, 190, 1200); d.text((640, 300), ERR, font=f, fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=RED)
    d.rounded_rectangle((60, 480, 760, 660), 16, fill=PLATE, outline=YEL, width=6); d.text((410, 566), "直し方4つ", font=bk(120), fill=YEL, anchor="mm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_runway, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
