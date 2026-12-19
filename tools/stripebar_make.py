"""Stuck progress bar theme (Windows 11: 12月の更新 KB5135566 が 0x800f081f で失敗、99%で止まる). Japanese.
Usage: stripebar_make.py
Look: DARK, like a late-night install screen: charcoal navy with slow diagonal light bands, one teal accent for
progress, warm yellow for the item to press, coral red only for the error, green only for 'done'.
Noto Sans CJK Black for titles, Noto Sans CJK Bold for rows, DejaVu Sans Mono for the code and the percentage.
(Deliberately the opposite of the light 'ring' look used for the English video on the same update.)
Layout: TOP a wide barber-pole progress bar that climbs to 99% and falls back, with the error code plate at top right
for the whole video. LEFT a CHECKLIST of all four fixes that fills in (current row grows and gets a yellow spine,
finished rows get a tick). RIGHT a detail card: step number, title, three rows that FADE in; the row to press has a
PULSING yellow frame. The reason line sits in a teal strip at the foot of the card.
Motion: sliding diagonal bands, moving bar stripes, bar retry, fading rows, pulsing frame, ticks drawing in.
Music: mellow minor-seventh arpeggio on a soft triangle wave with a quiet kick.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win11_0x800f081f_kb5135566_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def mono(s): return font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)

W, H = 1920, 1080
BG = (20, 24, 38); CARD = (32, 38, 58); CARD2 = (42, 50, 76); TEAL = (40, 208, 196); YEL = (255, 206, 64); CORAL = (255, 92, 92)
GREEN = (84, 214, 124); WHITE = (244, 246, 252); MUTE = (140, 150, 178)
ERR = "0x800f081f"
VOICE, SPEED = "jf_alpha", 1.2
STEPS = [
    dict(short="もう一度更新する", title="更新をもう一度チェック", lines=["電源とインターネットにつなぐ", "設定 › Windows Update", "「更新プログラムのチェック」"], key=2,
         why="12月17日から、Windows Update経由の自動修復が始まっています。",
         say="ウィンドウズの更新が、ゼロエックス、はちゼロゼロ、エフ、ゼロはちいち、エフ、で失敗する時。ひとつめ。電源とネットにつないで、更新プログラムのチェックをもう一度押します。自動修復の配信が始まっているので、これだけで入ることがあります。"),
    dict(short="手動で修復する", title="回復メニューから修復する", lines=["設定 › システム › 回復", "Windows Update で問題を解決する", "「今すぐ再インストール」"], key=2,
         why="今のWindowsを入れ直す修復です。アプリやファイルは残ります。",
         say="ふたつめ。だめなら手動で修復します。設定、システム、回復と進み、今すぐ再インストールを押します。名前はこわいですが、アプリやファイルは残ります。"),
    dict(short="修復できない時", title="ボタンがない・進まない時", lines=["会社や学校のPCは管理者に相談", "TPM 2.0 非対応PCは修復版が入らない", "その場合は上書きインストール"], key=1,
         why="要件を満たさないPCでは「問題の修正」のまま止まると報告されています。",
         say="みっつめ。ボタンがない時。会社や学校のパソコンは管理者に相談します。ウィンドウズイレブンの要件を満たさない古いパソコンは、修復版が入らないので、上書きインストールが必要です。"),
    dict(short="再起動して更新", title="再起動してもう一度更新", lines=["修復が終わったら再起動", "設定 › Windows Update", "KB5135566 か KB5143899 が入る"], key=2,
         why="更新の履歴で「正しくインストールされました」になれば完了です。",
         say="よっつめ。修復が終わったら再起動して、もう一度チェック。じゅうにがつの更新が最後まで入れば完了です。"),
]
OUTRO = "くわしい手順は概要欄のブログへ。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(81)
def _base():
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    v = 1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2
    a = np.stack([np.full((H, W), c, "float32") * v for c in BG], -1) + rng.normal(0, 1.0, (H, W, 3))
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
BASE = _base()
def _bands():
    im = Image.new("RGBA", (W + 800, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(-4, 12):
        x = k * 400; wd = 120 if k % 2 else 60
        d.polygon([(x, H), (x + wd, H), (x + wd + 500, 0), (x + 500, 0)], fill=(90, 120, 200, 16 if k % 2 else 26))
    return im.filter(ImageFilter.GaussianBlur(8))
BANDS = _bands()
def backdrop(tg):
    im = BASE.copy(); x = int(tg * 34) % 800
    c = BANDS.crop((x, 0, x + W, H)); im.paste(c, (0, 0), c)
    return im

BX0, BX1, BY0, BY1 = 80, 1180, 70, 150
def topbar(im, tg, done=False):
    d = ImageDraw.Draw(im)
    d.text((BX0, 40), "Windows 11 ｜ 12月の更新プログラム KB5135566", font=bd(32), fill=MUTE, anchor="lm")
    d.rounded_rectangle((BX0, BY0, BX1, BY1), 40, fill=CARD2)
    if done: pct = 100
    else:
        cyc = (tg % 5.0) / 5.0
        pct = 91 + 8 * ease(cyc / 0.55) if cyc < 0.8 else 99 - 8 * ease((cyc - 0.8) / 0.2)
        if 0.55 <= cyc < 0.8: pct = 99
    fw = int((BX1 - BX0) * pct / 100); col = GREEN if done else TEAL
    bar = Image.new("RGBA", (BX1 - BX0, BY1 - BY0), (0, 0, 0, 0)); bdw = ImageDraw.Draw(bar)
    bdw.rectangle((0, 0, fw, BY1 - BY0), fill=col + (255,))
    off = int(tg * 60) % 80
    for x in range(-160 + off, fw + 80, 80):
        bdw.polygon([(x, BY1 - BY0), (x + 36, BY1 - BY0), (x + 36 + 80, 0), (x + 80, 0)], fill=(255, 255, 255, 46))
    bdw.rectangle((fw, 0, BX1 - BX0, BY1 - BY0), fill=(0, 0, 0, 0))
    mask = Image.new("L", bar.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, bar.width - 1, bar.height - 1), 40, fill=255)
    al = np.minimum(np.array(bar.split()[3]), np.array(mask)); bar.putalpha(Image.fromarray(al))
    im.paste(bar, (BX0, BY0), bar)
    shake = 0 if done else (3 * math.sin(tg * 40) if 0.6 <= (tg % 5.0) / 5.0 < 0.8 else 0)
    d.text((BX1 + 30 + shake, 108), f"{int(pct)}%", font=mono(70), fill=GREEN if done else WHITE, anchor="lm")
    # error plate
    pc = GREEN if done else CORAL
    d.rounded_rectangle((1400, 40, 1840, 170), 20, fill=CARD, outline=pc, width=6)
    d.text((1620, 70), "インストール完了" if done else "インストール エラー", font=bk(30), fill=pc, anchor="mm")
    d.text((1620, 124), ERR, font=mono(62), fill=WHITE, anchor="mm")
    d.text((BX0, 196), "インストールできました" if done else "ダウンロードは終わるのに、99%まで進んで失敗する", font=bd(36), fill=GREEN if done else YEL, anchor="lm")

LX0, LX1, LY0 = 80, 660, 260
def checklist(im, idx, t, tg, all_done=False):
    d = ImageDraw.Draw(im)
    d.text((LX0, LY0 + 6), "対処法 4つ", font=bk(40), fill=TEAL, anchor="lm")
    y = LY0 + 60
    for k, s in enumerate(STEPS):
        cur = k == idx and not all_done; done = k < idx or all_done
        h = 210 if cur else 130
        d.rounded_rectangle((LX0, y, LX1, y + h - 18), 18, fill=CARD2 if cur else CARD)
        if cur: d.rounded_rectangle((LX0, y, LX0 + 14, y + h - 18), 7, fill=YEL)
        cy = y + (h - 18) // 2; bx = LX0 + 70
        d.rounded_rectangle((bx - 30, cy - 30, bx + 30, cy + 30), 10, outline=GREEN if done else (YEL if cur else MUTE), width=5)
        if done:
            p = 1.0 if (k < idx - 1 or all_done and t > 1.2) else ease((t - (0.1 if not all_done else 0.2 + k * 0.2)) / 0.4)
            check(d, bx, cy, 34, p, GREEN, 8)
        f = fit(s["short"], bk, 50 if cur else 40, LX1 - LX0 - 170)
        d.text((LX0 + 124, cy - (26 if cur else 0) - 2), s["short"], font=f, fill=WHITE if cur else (MUTE if not done else (170, 210, 180)), anchor="lm")
        if cur: d.text((LX0 + 126, cy + 40), f"いまここ  {k + 1} / 4", font=bd(30), fill=YEL, anchor="lm")
        y += h

RX0, RX1, RY0, RY1 = 720, 1840, 260, 1030
def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); topbar(im, tg); checklist(im, i, t, tg)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((RX0, RY0, RX1, RY1), 26, fill=CARD, outline=CARD2, width=4)
        d.rounded_rectangle((RX0 + 44, RY0 + 44, RX0 + 164, RY0 + 164), 24, fill=TEAL)
        d.text((RX0 + 104, RY0 + 100), str(i + 1), font=mono(92), fill=BG, anchor="mm")
        d.text((RX0 + 200, RY0 + 66), "対処法", font=bd(34), fill=TEAL, anchor="lm")
        d.text((RX0 + 198, RY0 + 124), s["title"], font=fit(s["title"], bk, 68, RX1 - RX0 - 250), fill=WHITE, anchor="lm")
        n = len(s["lines"]); span = max(2.4, dur - 3.4)
        t0s = [(0.4 if i else 0.0) + j * span / n * 0.8 for j in range(n)]
        for j, ln in enumerate(s["lines"]):
            p = 1.0 if (i == 0 and j == 0) else ease((t - t0s[j]) / 0.6)
            if p <= 0: continue
            y = RY0 + 270 + j * 130; key = j == s["key"]
            row = tuple(int(CARD[k] + (CARD2[k] - CARD[k]) * p) for k in range(3))
            d.rounded_rectangle((RX0 + 44, y - 52, RX1 - 44, y + 52), 16, fill=row)
            f = fit(ln, bk if key else bd, 52 if key else 48, RX1 - RX0 - (350 if key else 240))
            tc = YEL if key else WHITE
            d.text((RX0 + 84, y - 2), str(j + 1), font=mono(40), fill=tuple(int(row[k] + (TEAL[k] - row[k]) * p) for k in range(3)), anchor="lm")
            d.text((RX0 + 140, y - 4), ln, font=f, fill=tuple(int(row[k] + (tc[k] - row[k]) * p) for k in range(3)), anchor="lm")
            if key and p >= 1:
                pu = 0.5 + 0.5 * math.sin((t - t0s[j]) * 5.5); g = int(6 * pu)
                d.rounded_rectangle((RX0 + 44 - g, y - 52 - g, RX1 - 44 + g, y + 52 + g), 16 + g, outline=tuple(int(YEL[k] * (0.55 + 0.45 * pu)) for k in range(3)), width=6)
                d.text((RX1 - 84, y - 2), "押す" if "「" in ln else "確認", font=bk(34), fill=YEL, anchor="rm")
        pw = ease((t - ((0.4 if i else 0.0) + span * 0.9)) / 0.6)
        if pw > 0:
            sc = tuple(int(CARD[k] + ((18, 70, 76)[k] - CARD[k]) * pw) for k in range(3))
            d.rounded_rectangle((RX0 + 44, RY1 - 120, RX1 - 44, RY1 - 36), 16, fill=sc)
            fw, wl = wrap(s["why"], bd, 38, RX1 - RX0 - 150, lines=1, cjk=True)
            d.text((RX0 + 76, RY1 - 80), wl[0], font=fw, fill=tuple(int(sc[k] + ((190, 250, 244)[k] - sc[k]) * pw) for k in range(3)), anchor="lm")
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); topbar(im, tg, t > 0.6); checklist(im, 4, t, tg, True)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((RX0, RY0, RX1, RY1), 26, fill=CARD, outline=CARD2, width=4)
    d.text((RX0 + 60, RY0 + 80), "まとめ", font=bk(56), fill=TEAL, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.3 - k * 0.3) / 0.5)
        if p <= 0: continue
        y = RY0 + 200 + k * 100
        d.text((RX0 + 70, y), str(k + 1), font=mono(48), fill=tuple(int(CARD[q] + (TEAL[q] - CARD[q]) * p) for q in range(3)), anchor="lm")
        d.text((RX0 + 130, y - 3), s["title"], font=bd(50), fill=tuple(int(CARD[q] + (WHITE[q] - CARD[q]) * p) for q in range(3)), anchor="lm")
    p = ease((t - 1.8) / 0.6)
    if p > 0:
        d.rounded_rectangle((RX0 + 44, RY1 - 170, RX1 - 44, RY1 - 50), 18, fill=tuple(int(CARD[q] + (YEL[q] - CARD[q]) * p) for q in range(3)))
        d.text(((RX0 + RX1) // 2, RY1 - 112), "何番で直ったか、コメントで教えてください", font=bk(46), fill=tuple(int(CARD[q] + (BG[q] - CARD[q]) * p) for q in range(3)), anchor="mm")
    return im

def bed_night(tt):
    chords = ((220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (196.0, 246.94, 293.66, 369.99), (164.81, 207.65, 246.94, 329.63))
    bar = 3.2; ci = (tt // bar).astype(int) % 4; st = 0.4; k = ((tt % bar) // st).astype(int) % 8; on = tt % st
    order = np.array((0, 1, 2, 3, 2, 1, 2, 3)); f = np.array(chords)[ci, order[k]]
    ph = (f * tt) % 1.0; tri = 2 * np.abs(2 * ph - 1) - 1
    arp = tri * np.exp(-on * 4.5)
    bass = np.sin(2 * np.pi * np.array([c[0] / 2 for c in chords])[ci] * tt) * 0.5
    kp = tt % 1.6; kick = np.sin(2 * np.pi * (45 + 70 * np.exp(-kp * 28)) * kp) * np.exp(-kp * 8) * 0.5
    return arp * 0.45 + bass * 0.6 + kick

def thumb(path):
    im = backdrop(2.0).resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((48, 44, 400, 136), 16, fill=CORAL); d.text((224, 88), "更新エラー", font=bk(60), fill=WHITE, anchor="mm")
    d.text((1232, 90), "Windows 11 12月の更新", font=bd(40), fill=MUTE, anchor="rm")
    f = fit(ERR, mono, 210, 1180)
    d.text((48, 290), ERR, font=f, fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=BG)
    bx0, bx1, by0, by1 = 48, 900, 430, 520
    bar = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0)); b2 = ImageDraw.Draw(bar)
    b2.rounded_rectangle((0, 0, bx1 - bx0 - 1, by1 - by0 - 1), 44, fill=CARD2 + (255,))
    fill = Image.new("RGBA", bar.size, (0, 0, 0, 0)); f2 = ImageDraw.Draw(fill); fw = int((bx1 - bx0) * 0.97)
    f2.rounded_rectangle((0, 0, fw, by1 - by0 - 1), 44, fill=TEAL + (255,))
    st = Image.new("RGBA", bar.size, (0, 0, 0, 0)); s2 = ImageDraw.Draw(st)
    for x in range(-100, fw, 90): s2.polygon([(x, 90), (x + 40, 90), (x + 130, 0), (x + 90, 0)], fill=(255, 255, 255, 60))
    st.putalpha(Image.fromarray(np.minimum(np.array(st.split()[3]), np.array(fill.split()[3]))))
    bar.alpha_composite(fill); bar.alpha_composite(st); im.paste(bar, (bx0, by0), bar)
    d.text((930, 474), "99%", font=mono(130), fill=WHITE, anchor="lm")
    d.rounded_rectangle((48, 560, 560, 690), 20, fill=YEL); d.text((304, 620), "直し方4つ", font=bk(92), fill=BG, anchor="mm")
    d.text((600, 626), "公式の修復手順", font=bk(64), fill=WHITE, anchor="lm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_thumb.jpg")
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_night, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
