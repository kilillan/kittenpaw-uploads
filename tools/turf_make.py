"""Sunny racecourse turf theme (ウマ娘 プリティーダービー: 12/23再開後、連携パスワードが無効でデータ連携できない). Japanese.
Usage: turf_make.py [frames]
Look: BRIGHT daytime. A clear sky-blue backdrop with slow clouds, a white running rail that scrolls along the horizon,
mown turf stripes below it, and a light fall of pink and gold paper confetti. White, navy ink, turf green, one hot
pink accent for the thing to tap, gold for 'done', signal red only for the invalid stamp. Noto Sans CJK Black for
titles and numerals, Bold for the rest. No logos, characters, horses or game art.
Layout: RIGHT a tall white marker board with the problem written VERTICALLY (連携パスワード / が無効に) and a red
round stamp that thumps; it stays for the whole video. LEFT-CENTRE a big white number-cloth card: navy numeral block,
title, then the menu path as rounded chips that POP in one by one (overshoot), the last chip is pink and pulses,
then the action lines slide up and the reason line fades in. BOTTOM a course strip with four distance posts; a gold
marker runs along it and each post turns gold with a tick as its fix is finished.
Motion: drifting clouds, scrolling rail posts, sliding turf stripes, falling confetti, chip pops, pulsing key chip,
running marker, stamp thump.
Music: bright skipping major-key pluck with hand claps and a soft brass-like stab at the top of each bar.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "umamusume_renkei_password_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)

SKY1 = (92, 176, 248); SKY2 = (206, 236, 255); TURF = (58, 164, 86); TURF2 = (74, 184, 102)
WHITE = (255, 255, 255); NAVY = (22, 38, 92); PINK = (255, 78, 138); GOLD = (255, 190, 30); RED = (228, 44, 58)
GREY = (120, 132, 160); PALE = (236, 243, 255)

VOICE, SPEED = "jf_alpha", 1.2
STEPS = [
    dict(title="新しい連携パスワードを設定", path=["ホーム画面", "メニュー", "データ連携"],
         acts=["元の端末で、新しい連携パスワードを設定する", "トレーナーIDもいっしょにメモ"],
         why="12/7までに設定した連携パスワードは、すべて無効化されました。",
         say="ウマ娘でデータ連携ができないのは、じゅうにがつなのかまでの連携パスワードが、すべて無効になったからです。"
             "元の端末で、ホーム画面のメニューからデータ連携を開き、新しい連携パスワードを設定してください。"),
    dict(title="引き継ぎ先で入力\nIDと新しいパスワード", path=["タイトル画面", "メニュー", "データ連携"],
         acts=["トレーナーIDと新しい連携パスワードを入力", "Steam版・DMM GAMES版もこの方法"],
         why="注意：入力を何度も間違えると、一定時間データ連携ができなくなります。",
         say="次は引き継ぎ先です。スチーム版やディーエムエム版も同じで、タイトル画面のメニューからデータ連携を選び、"
             "トレーナーアイディーと新しいパスワードを入れます。何度も間違えると、しばらく連携できなくなるので注意です。"),
    dict(title="スマホ同士なら\nアカウント連携が簡単", path=["メニュー", "アカウント連携"],
         acts=["Cygames ID・Apple・Google Play・Facebook", "連携パスワードなしで機種変更できる"],
         why="Steam版・DMM GAMES版への引き継ぎは、連携パスワードを使います。",
         say="スマホの機種変更なら、アカウント連携のほうが簡単です。メニューのアカウント連携から、"
             "サイゲームスアイディーや、アップル、グーグルプレイとつないでおけば、パスワードなしで移せます。"),
    dict(title="連携が終わるまで\nアプリを消さない", path=["タイトル画面", "右下のメニュー", "お問い合わせ"],
         acts=["元の端末のアプリは、連携が終わるまで残す", "再開後は更新と最大約2GBの再ダウンロード"],
         why="元の端末がもう無い時は、上の「お問い合わせ」から相談できます。",
         say="連携が終わるまで、元の端末のアプリは消さないでください。"
             "再開後は、最大およそにギガバイトの再ダウンロードも必要です。"
             "元の端末がもう無い時は、タイトル画面のメニューにある、お問い合わせへ。"),
]
OUTRO = dict(say="何番で引き継げましたか。コメントで教えてください。")

W, H = 1920, 1080
HZ = 852  # horizon

def sky():
    yy = np.linspace(0, 1, H)[:, None, None]
    a = np.array(SKY1, np.float32) * (1 - yy) + np.array(SKY2, np.float32) * yy
    return Image.fromarray(np.repeat(a, W, axis=1).clip(0, 255).astype(np.uint8))
SKY = sky()
def clouds():
    rng = np.random.default_rng(5)
    im = Image.new("RGBA", (W * 2, HZ), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(15):
        cx = rng.uniform(0, W * 2); cy = rng.uniform(40, HZ - 120); s = rng.uniform(70, 150)
        for k in range(5):
            ox = (k - 2) * s * 0.55; r = s * (0.9 - 0.16 * abs(k - 2))
            for xx in (cx, cx - W * 2, cx + W * 2):
                d.ellipse((xx + ox - r, cy - r * 0.62, xx + ox + r, cy + r * 0.62), fill=(255, 255, 255, 150))
    return im.filter(ImageFilter.GaussianBlur(14))
CLOUD = clouds()
_r = np.random.default_rng(8)
CONF = [(_r.uniform(0, W), _r.uniform(0, 1), _r.uniform(0.03, 0.07), _r.uniform(0, 6.28), _r.uniform(5, 10), int(_r.integers(0, 3))) for _ in range(34)]

def backdrop(tg):
    im = SKY.copy()
    off = int(tg * 16) % (W * 2)
    c = CLOUD.crop((off, 0, off + W, HZ)) if off + W <= W * 2 else None
    if c is None:
        c = Image.new("RGBA", (W, HZ), (0, 0, 0, 0))
        a = CLOUD.crop((off, 0, W * 2, HZ)); c.paste(a, (0, 0)); c.paste(CLOUD.crop((0, 0, off + W - W * 2, HZ)), (W * 2 - off, 0))
    im.paste(c, (0, 0), c)
    d = ImageDraw.Draw(im, "RGBA")
    # turf with sliding mown stripes
    d.rectangle((0, HZ, W, H), fill=TURF)
    sh = (tg * 46) % 240
    for k in range(-2, 12):
        x0 = k * 240 - sh
        d.polygon([(x0 + 60, HZ), (x0 + 180, HZ), (x0 + 60, H), (x0 - 140, H)], fill=TURF2)
    # running rail
    d.rectangle((0, HZ - 44, W, HZ - 30), fill=WHITE); d.rectangle((0, HZ - 30, W, HZ - 26), fill=(190, 206, 226))
    ps = (tg * 60) % 170
    for k in range(-1, 13):
        x = k * 170 - ps
        d.rectangle((x, HZ - 30, x + 12, HZ + 8), fill=WHITE); d.rectangle((x + 12, HZ - 26, x + 15, HZ + 8), fill=(190, 206, 226))
    for x, ph, sp, wob, sz, ci in CONF:
        u = (ph + tg * sp) % 1.0
        y = -20 + u * (HZ - 20); xx = x + 40 * math.sin(u * 6 + wob)
        col = (PINK, GOLD, WHITE)[ci]; a = tg * 2.2 + wob
        w2 = sz * abs(math.cos(a)) + 1.5
        d.polygon([(xx - w2, y - sz * 0.5), (xx + w2, y - sz * 0.8), (xx + w2, y + sz * 0.5), (xx - w2, y + sz * 0.8)], fill=col + (200,))
    return im

def rrect(d, box, r, **kw): d.rounded_rectangle(box, radius=r, **kw)

# ---------- right marker board (problem, vertical) ----------
BX0, BX1, BY0, BY1 = 1560, 1850, 56, 800
def vtext(d, x, y, text, f, fill, step):
    for ch in text:
        if ch == "ー":
            b = f.size; d.rounded_rectangle((x - b * 0.07, y - b * 0.36, x + b * 0.07, y + b * 0.36), radius=4, fill=fill)
        else:
            d.text((x, y), ch, font=f, fill=fill, anchor="mm")
        y += step
def board(d, tg, ok=False):
    rrect(d, (BX0 + 8, BY0 + 10, BX1 + 8, BY1 + 10), 26, fill=(20, 40, 90, 70))
    rrect(d, (BX0, BY0, BX1, BY1), 26, fill=WHITE, outline=NAVY, width=6)
    d.rounded_rectangle((BX0, BY0, BX1, BY0 + 84), radius=26, fill=NAVY); d.rectangle((BX0, BY0 + 50, BX1, BY0 + 84), fill=NAVY)
    d.text(((BX0 + BX1) / 2, BY0 + 42), "ウマ娘" if not ok else "確認OK", font=bk(44), fill=WHITE, anchor="mm")
    if ok:
        vtext(d, (BX0 + BX1) / 2, BY0 + 170, "引き継ぎ完了", bk(92), TURF, 100); return
    vtext(d, BX1 - 86, BY0 + 150, "連携パスワード", bk(78), NAVY, 80)
    vtext(d, BX0 + 82, BY0 + 150, "が無効に", bk(78), RED, 84)
    th = (tg % 3.0); sc = 1.0 + 0.22 * max(0.0, 1 - th / 0.35)
    cx, cy, rr = BX0 + 80, BY1 - 96, 58 * sc
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=RED, width=9)
    d.text((cx, cy - 2), "無効", font=bk(int(42 * sc)), fill=RED, anchor="mm")
    rrect(d, (BX0, BY1 + 14, BX1, BY1 + 74), 22, fill=NAVY)
    d.text(((BX0 + BX1) / 2, BY1 + 42), "12/7までの設定分", font=bk(32), fill=WHITE, anchor="mm")

# ---------- number-cloth card ----------
CX0, CX1, CY0, CY1 = 70, 1490, 150, 800
def chip_w(text, f): return int(tl(text, f)) + 64
def card(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im, "RGBA")
    rrect(d, (CX0 + 10, CY0 + 12, CX1 + 10, CY1 + 12), 34, fill=(20, 40, 90, 70))
    rrect(d, (CX0, CY0, CX1, CY1), 34, fill=WHITE, outline=NAVY, width=6)
    d.rounded_rectangle((CX0 + 6, CY0 + 6, CX1 - 6, CY0 + 34), radius=24, fill=PINK)
    q = 1.0 if first else ease(t / 0.35); a = int(255 * q)
    # numeral block
    nx0, ny0 = CX0 + 50, CY0 + 70
    rrect(d, (nx0, ny0, nx0 + 210, ny0 + 210), 26, fill=NAVY)
    d.text((nx0 + 105, ny0 + 96), str(i + 1), font=bk(170), fill=WHITE + (a,), anchor="mm")
    d.text((nx0 + 105, ny0 + 250), f"対処 {i + 1} / 4", font=bk(36), fill=GREY, anchor="mm")
    tx = nx0 + 260
    lines = s["title"].split("\n"); f = fit(max(lines, key=len), bk, 78, CX1 - tx - 50)
    for k, ln in enumerate(lines):
        d.text((tx, ny0 + (104 if len(lines) == 1 else 52) + k * 100), ln, font=f, fill=NAVY + (a,), anchor="lm")
    # path chips pop in
    fc = bk(46); x = CX0 + 60; y = CY0 + 400; last = 0.0
    n = len(s["path"])
    for k, c in enumerate(s["path"]):
        st = -9 if first else 0.45 + k * 0.5
        p = (t - st) / 0.32
        w = chip_w(c, fc)
        if p > 0:
            sc = back(min(1.0, p)); key = k == n - 1
            cx = x + w / 2; hw = w / 2 * sc; hh = 42 * sc
            if key:
                g = 0.5 + 0.5 * math.sin(tg * 4.0)
                if p >= 1: rrect(d, (cx - hw - 8 - 6 * g, y - hh - 8 - 6 * g, cx + hw + 8 + 6 * g, y + hh + 8 + 6 * g), 54, outline=PINK + (int(90 + 120 * g),), width=5)
                rrect(d, (cx - hw, y - hh, cx + hw, y + hh), 44, fill=PINK)
                d.text((cx, y - 3), c, font=bk(int(46 * sc)), fill=WHITE, anchor="mm")
            else:
                rrect(d, (cx - hw, y - hh, cx + hw, y + hh), 44, fill=PALE, outline=NAVY, width=4)
                d.text((cx, y - 3), c, font=bk(int(46 * sc)), fill=NAVY, anchor="mm")
            if k < n - 1 and p >= 1:
                d.text((x + w + 27, y - 4), "›", font=bk(60), fill=GREY, anchor="mm")
        x += w + 54; last = st + 0.32
    # action lines slide up
    for k, r in enumerate(s["acts"]):
        st = -9 if first else last + 0.35 + k * 0.7
        p = ease((t - st) / 0.45)
        if p <= 0: continue
        yy = CY0 + 508 + k * 74 + int(26 * (1 - p)); al = int(255 * p)
        d.ellipse((CX0 + 62, yy - 11, CX0 + 84, yy + 11), fill=(PINK if k == 0 else GOLD) + (al,))
        d.text((CX0 + 106, yy - 2), r, font=fit(r, bd, 46, CX1 - CX0 - 170), fill=NAVY + (al,), anchor="lm")
        last = st + 0.45

def why(d, s, t, D, first):
    ws = max(1.2 if first else 3.4, D * 0.55)
    p = ease((t - ws) / 0.6)
    if p <= 0: return
    y0 = HZ - 2 + 0; al = int(240 * p)
    rrect(d, (CX0, 812, CX1, 878), 22, fill=NAVY + (al,))
    d.text((CX0 + 34, 843), s["why"], font=fit(s["why"], bd, 38, CX1 - CX0 - 68), fill=WHITE + (int(255 * p),), anchor="lm")

# ---------- course strip ----------
LX0, LX1, LY = 150, 1770, 968
def course(d, i, t, D, tg, final=False):
    rrect(d, (LX0 - 80, LY - 66, LX1 + 80, LY + 70), 30, fill=(255, 255, 255, 236), outline=NAVY, width=5)
    d.line((LX0, LY + 24, LX1, LY + 24), fill=(196, 208, 230), width=12)
    prog = 1.0 if final else (i + min(1.0, t / (D * 0.9))) / 4
    xr = LX0 + (LX1 - LX0) * prog
    d.line((LX0, LY + 24, xr, LY + 24), fill=GOLD, width=12)
    for k in range(4):
        px = LX0 + (LX1 - LX0) * (k + 1) / 4
        done = final or k < i or (k == i and t > D * 0.9)
        col = GOLD if done else (NAVY if k == i else GREY)
        d.rectangle((px - 5, LY - 40, px + 5, LY + 30), fill=col)
        d.ellipse((px - 30, LY - 62, px + 30, LY - 2), fill=col)
        if done:
            p = 1.0 if (final or k < i) else (t - D * 0.9) / 0.3
            check(d, px, LY - 32, 34, p, NAVY, w=7)
        else:
            d.text((px, LY - 34), str(k + 1), font=bk(38), fill=WHITE, anchor="mm")
        lab = ("再設定", "入力", "アカウント連携", "消さない")[k]
        d.text((px - 46, LY + 24), lab, font=bk(28), fill=NAVY if (done or k == i) else GREY, anchor="rm")
    # running marker (plain gold pennant on a short stick)
    bob = 5 * math.sin(tg * 9)
    d.rectangle((xr - 3, LY - 30 + bob, xr + 3, LY + 30), fill=NAVY)
    d.polygon([(xr + 3, LY - 30 + bob), (xr + 50, LY - 14 + bob), (xr + 3, LY + 2 + bob)], fill=PINK)

def label(d):
    rrect(d, (CX0, 56, CX0 + 900, 122), 33, fill=NAVY)
    d.text((CX0 + 450, 87), "12/23 サービス再開後｜データ連携できない時", font=bk(38), fill=WHITE, anchor="mm")

def step_draw(i, s, t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
    label(d); board(d, tg)
    card(im, i, s, t, D, tg, i == 0)
    d = ImageDraw.Draw(im, "RGBA"); why(d, s, t, D, i == 0); course(d, i, t, D, tg)
    return im

def outro_draw(t, D, tg):
    im = backdrop(tg); d = ImageDraw.Draw(im, "RGBA")
    label(d); board(d, tg, ok=t > 0.5)
    rrect(d, (CX0 + 10, CY0 + 12, CX1 + 10, CY1 + 12), 34, fill=(20, 40, 90, 70))
    rrect(d, (CX0, CY0, CX1, CY1), 34, fill=WHITE, outline=NAVY, width=6)
    d.rounded_rectangle((CX0 + 6, CY0 + 6, CX1 - 6, CY0 + 34), radius=24, fill=GOLD)
    d.text(((CX0 + CX1) / 2, CY0 + 190), "何番で引き継げましたか？", font=bk(104), fill=NAVY, anchor="mm")
    p = back(min(1.0, max(0.0, (t - 0.5) / 0.4)))
    if p > 0:
        w = 760 * p; cx = (CX0 + CX1) / 2
        rrect(d, (cx - w / 2, CY0 + 340, cx + w / 2, CY0 + 460), 60, fill=PINK)
        d.text((cx, CY0 + 396), "コメントで教えてください", font=bk(int(56 * p) + 1), fill=WHITE, anchor="mm")
    d.text(((CX0 + CX1) / 2, CY0 + 560), "新しい連携パスワードは、他の人に教えないこと", font=bd(40), fill=GREY, anchor="mm")
    course(d, 4, t, D, tg, final=True)
    return im.convert("RGB")

def bed_skip(tt):
    beat = 60 / 126; ph = tt % beat; bi = (tt // beat).astype(int)
    scale = np.array((392.0, 493.88, 587.33, 659.25, 587.33, 493.88, 440.0, 523.25, 659.25, 783.99, 659.25, 523.25, 349.23, 440.0, 523.25, 587.33))
    half = beat / 2; hi = (tt // half).astype(int) % len(scale); on = tt % half
    f = scale[hi]
    pl = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-on * 11) * (0.7 + 0.3 * (hi % 2 == 0))
    bassn = np.array((98.0, 98.0, 110.0, 130.81, 87.31, 87.31, 98.0, 146.83))[(bi // 2) % 8]
    bass = np.sin(2 * np.pi * bassn * tt) * np.exp(-ph * 3.2) * 0.55
    rng = np.random.default_rng(2); noise = rng.uniform(-1, 1, len(tt))
    clap = noise * np.exp(-ph * 38) * (bi % 2 == 1) * 0.22
    bar = tt % (beat * 4)
    stab = (np.sin(2 * np.pi * 392.0 * bar) + np.sin(2 * np.pi * 493.88 * bar) + np.sin(2 * np.pi * 587.33 * bar)) * np.exp(-bar * 4.5) * 0.14
    return pl * 0.5 + bass + clap + stab

def thumb(path):
    STATE["total"] = 60
    im = backdrop(7.0); d = ImageDraw.Draw(im, "RGBA")
    rrect(d, (70, 70, 1850, 640), 40, fill=WHITE, outline=NAVY, width=8)
    d.text((130, 190), "連携パスワード", font=bk(200), fill=NAVY, anchor="lm")
    d.text((130, 430), "が無効に", font=bk(220), fill=RED, anchor="lm")
    rrect(d, (1180, 330, 1790, 560), 50, fill=PINK); d.text((1485, 440), "再設定のやり方", font=bk(76), fill=WHITE, anchor="mm")
    rrect(d, (70, 690, 900, 800), 40, fill=NAVY); d.text((485, 742), "ウマ娘｜12/23 再開後", font=bk(60), fill=WHITE, anchor="mm")
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 2.0, 15, 19.0)),
                       ("c", step_draw(2, STEPS[2], 12.5, 14, 40.0)), ("d", step_draw(3, STEPS[3], 13.9, 15, 46.0)), ("e", outro_draw(2.5, 4, 60.0))):
            im.convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_skip, -30)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
