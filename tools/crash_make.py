"""Night-arcade glitch theme (PS5 game crashes, CE-108255-1). Japanese.
Usage: crash_make.py
Look: deep indigo night with a slow-drifting hex grid, violet and lime neon, faint horizontal glitch bars; Noto Sans CJK Black.
Layout: error code badge TOP-LEFT (pulsing violet outline, short glitch jitter at the start of each step), fix pips top-right,
full-width step banner that slides in from the right, menu path as horizontal chips typed in one by one (typewriter),
key chip zooms with a lime glow, 'why' line types itself along the bottom. Outro: vertical recap list with ticks.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ps5_ce108255_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

NIGHT = (16, 14, 38); INK = (236, 234, 255); VIO = (150, 96, 255); LIME = (176, 255, 72); DIM = (120, 116, 170)
CHIP = (36, 32, 78); PINK = (255, 92, 160)

CODE = "CE-108255-1"; MSG = "ゲームやアプリケーションでエラーが発生しました"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="ゲームをアップデートする", short="ゲーム更新", rows=["ホーム画面", "ゲームを選ぶ", "オプションボタン", "アップデートを確認する"], key=3,
         why="ソニー公式の最初の対処法。不具合の修正が入っていることが多い",
         say="ホーム画面でゲームを選んで、オプションボタンから、アップデートを確認する。ソニーが最初にすすめている方法です。"),
    dict(title="本体のシステムソフトウェアを更新", short="本体更新", rows=["設定", "システム", "システムソフトウェア", "システムソフトウェアアップデートと設定", "システムソフトウェアをアップデートする"], key=4,
         why="新しいゲームは、新しい本体ソフトを前提に作られています",
         say="まだ落ちるなら、本体側も最新にします。設定、システム、システムソフトウェアと進み、アップデートを実行しましょう。"),
    dict(title="セーフモードでデータベースを再構築", short="再構築", rows=["電源を切る", "電源ボタンを2回目のピッまで長押し", "USBでコントローラー接続", "データベースを再構築する"], key=3,
         why="壊れた管理情報だけを作り直すので、データは消えません",
         say="三つめは、データベースの再構築。電源を切った状態で、電源ボタンを、二回目のピッという音まで押し続けます。セーフモードが出たら、データベースを再構築するを選びます。"),
    dict(title="ゲームを削除して入れ直す", short="入れ直し", rows=["ホーム画面", "ゲームを選ぶ", "オプションボタン", "削除", "再ダウンロード"], key=3,
         why="セーブデータは別の場所にあるので、削除しても残ります",
         say="最後の手は、ゲームの入れ直しです。削除しても、セーブデータは本体に残ります。"),
]
HOOK = "シーイー、イチゼロハチニーゴーゴー、イチ。ゲームが急に落ちたら、まずこれ。"
OUTRO = dict(tip="同じ場面で何度も落ちるなら、ゲーム側の修正パッチを待つのも手です",
             say="どれで直ったか、コメントで教えてください。")

W, H = 1920, 1080

def night(W, H, seed=11):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .3) / W) ** 2 + ((yy - H * .2) / H) ** 2)
    arr = np.zeros((H, W, 3), np.float32) + np.array(NIGHT, np.float32)
    arr += (np.exp(-r * 3.2) * 46)[..., None] * np.array([0.7, 0.4, 1.0])
    arr += rng.normal(0, 1.6, (H, W))[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    s = 46
    for row in range(-1, int(H / (s * 1.5)) + 2):
        for col in range(-1, int(W / (s * 1.732)) + 2):
            cx = col * s * 1.732 + (s * 0.866 if row % 2 else 0); cy = row * s * 1.5
            pts = [(cx + s * math.cos(math.radians(60 * k + 30)), cy + s * math.sin(math.radians(60 * k + 30))) for k in range(6)]
            d.polygon(pts, outline=(90, 70, 170, 34))
    for k in range(14):
        y = int(rng.uniform(0, H)); h = int(rng.uniform(2, 7)); x = int(rng.uniform(0, W * 0.7))
        d.rectangle((x, y, x + int(rng.uniform(120, 520)), y + h), fill=(150, 96, 255, 26))
    return im
BG = night(int(W * 1.1), int(H * 1.1))

def glow_text(im, xy, txt, f, col, anchor="lm", rad=10):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text(xy, txt, font=f, fill=col + (200,), anchor=anchor)
    g = g.filter(ImageFilter.GaussianBlur(rad)); im.paste(g, (0, 0), g)
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=col, anchor=anchor)

def badge(im, tg, t):
    d = ImageDraw.Draw(im)
    jit = int(6 * math.sin(t * 90)) if t < 0.35 else 0
    x0, y0, x1, y1 = 60 + jit, 40, 800 + jit, 225
    pr = 3 + 3 * (0.5 + 0.5 * math.sin(tg * 3.5))
    d.rounded_rectangle((x0 - pr, y0 - pr, x1 + pr, y1 + pr), 28, outline=VIO, width=4)
    d.rounded_rectangle((x0, y0, x1, y1), 24, fill=(26, 22, 60))
    if t < 0.35:
        d.text((x0 + 44, y0 + 74), CODE, font=blk(84), fill=PINK, anchor="lm")
    d.text((x0 + 40, y0 + 70), CODE, font=blk(84), fill=INK, anchor="lm")
    d.text((x0 + 40, y0 + 150), MSG, font=fit(MSG, med, 28, x1 - x0 - 80), fill=DIM, anchor="lm")

def pips(im, cur):
    d = ImageDraw.Draw(im)
    for k in range(4):
        cx = 1520 + k * 92; cy = 125
        on = k <= cur
        d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=LIME if k < cur else (VIO if k == cur else CHIP), outline=INK if k == cur else None, width=3)
        if k < cur: check(d, cx, cy, 28, 1.0, NIGHT, 7)
        else: d.text((cx, cy), str(k + 1), font=blk(34), fill=INK if on else DIM, anchor="mm")

def banner(im, i, s, t, first):
    p = 1 if first else back(t / 0.5)
    x = int(60 + 1900 * (1 - p))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, 270, x + 1800, 450), 30, fill=(30, 26, 70), outline=(70, 60, 140), width=3)
    d.rounded_rectangle((x, 270, x + 230, 450), 30, fill=VIO); d.rectangle((x + 200, 270, x + 230, 450), fill=VIO)
    d.text((x + 115, 330), "対処法", font=bld(32), fill=INK, anchor="mm")
    d.text((x + 115, 395), str(i + 1), font=blk(84), fill=INK, anchor="mm")
    d.text((x + 280, 360), s["title"], font=fit(s["title"], blk, 84, 1480), fill=INK, anchor="lm")

def chips(im, s, t, t0):
    rows = s["rows"]; n = len(rows)
    d = ImageDraw.Draw(im)
    fz = 44 if n <= 4 else 38
    f = bld(fz)
    # lay out chips across up to 2 lines
    lines = [[]]; widths = [0]; maxw = 1780
    for k, r in enumerate(rows):
        w = tl(r, f) + 64 + (70 if k < n - 1 else 0)
        if widths[-1] + w > maxw and lines[-1]: lines.append([]); widths.append(0)
        lines[-1].append(k); widths[-1] += w
    per = 0.38; t_done = t0 + n * per
    y = 560 if len(lines) > 1 else 620
    for li, line in enumerate(lines):
        x = 70
        for k in line:
            r = rows[k]; st = t0 + k * per
            q = (t - st) / per
            if q <= 0: break
            nch = len(r) if q >= 1 else max(1, int(len(r) * q))
            iskey = k == s["key"]; kp = ease((t - t_done) / 0.45) if iskey else 0
            z = 1 + 0.14 * kp + 0.02 * math.sin(t * 5) * kp
            ff = blk(int(fz * z)) if iskey else f
            w = tl(r, ff) + 64
            hh = int(fz * 1.9 * z); cy = y + 50
            if kp > 0:
                g = Image.new("RGBA", im.size, (0, 0, 0, 0))
                ImageDraw.Draw(g).rounded_rectangle((x - 10, cy - hh / 2 - 10, x + w + 10, cy + hh / 2 + 10), 30, fill=LIME + (int(150 * kp),))
                g = g.filter(ImageFilter.GaussianBlur(18)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
            d.rounded_rectangle((x, cy - hh / 2, x + w, cy + hh / 2), 24, fill=LIME if kp > 0.3 else CHIP, outline=VIO, width=3)
            d.text((x + 32, cy), r[:nch] + ("▍" if q < 1 else ""), font=ff, fill=NIGHT if kp > 0.3 else INK, anchor="lm")
            x += w
            if k < n - 1 and q >= 1:
                d.text((x + 35, cy), "›", font=blk(60), fill=VIO, anchor="mm"); x += 70
        y += 150
    return t_done

def whyline(im, txt, t, start):
    q = (t - start) / 1.2
    if q <= 0: return
    d = ImageDraw.Draw(im)
    nch = len(txt) if q >= 1 else max(1, int(len(txt) * q))
    d.line([(70, 905), (1850, 905)], fill=(70, 60, 140), width=2)
    d.text((70, 975), "なぜ効く", font=blk(36), fill=LIME, anchor="lm")
    d.text((260, 975), txt[:nch], font=fit(txt, bld, 44, 1580), fill=INK, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=-0.25, dy=0.15)
    first = i == 0
    badge(im, tg, t if not first else 1.0)
    pips(im, i)
    banner(im, i, s, t, first)
    td = chips(im, s, t, -10 if first else 0.55)
    whyline(im, s["why"], t, max(0.4 if first else 1.2, min(D * 0.45, td + 0.3)))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=-0.25, dy=0.15)
    badge(im, tg, 1.0); pips(im, 4)
    d = ImageDraw.Draw(im)
    d.text((70, 300), "落ちたら、この順番", font=blk(64), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = 410 + k * 115; x = 70 + int(40 * (1 - p))
        d.rounded_rectangle((x, y, x + 1100, y + 92), 22, fill=CHIP)
        d.ellipse((x + 18, y + 14, x + 82, y + 78), fill=LIME); check(d, x + 50, y + 46, 30, ease((t - 0.5 - k * 0.3) / 0.4), NIGHT, 7)
        d.text((x + 110, y + 46), f"{k + 1}. {s['title']}", font=fit(s['title'], bld, 42, 940), fill=INK, anchor="lm")
    glow_text(im, (1500, 640), "?", blk(300), VIO, anchor="mm", rad=24)
    whyline(im, OUTRO["tip"], t, 1.4)
    return im

def thumb():
    TW, TH = 1280, 720
    im = night(TW, TH, seed=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=VIO); d.text((190, 75), "PS5", font=blk(48), fill=INK, anchor="mm")
    f = fit(CODE, blk, 170, 1180)
    d.text((58, 250), CODE, font=f, fill=PINK, anchor="lm"); glow_text(im, (50, 244), CODE, f, INK, rad=14)
    d = ImageDraw.Draw(im)
    glow_text(im, (50, 430), "ゲームが落ちる", fit("ゲームが落ちる", blk, 130, 840), LIME, rad=16)
    d = ImageDraw.Draw(im)
    d.text((50, 600), "直し方4つ｜公式の手順", font=bld(64), fill=INK, anchor="lm")
    st = Image.new("RGBA", (330, 190), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 326, 186), 40, fill=LIME, outline=INK, width=8)
    sd.text((165, 95), "解決", font=blk(104), fill=NIGHT, anchor="mm")
    st = st.rotate(8, expand=True, resample=Image.BICUBIC); im.paste(st, (930, 440), st)
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_airy, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
