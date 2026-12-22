"""Case-file desk theme (白銀の城 スマホ版, Android / iPhone: 黒い画面のまま動かない・落ちる). Japanese.
Usage: casefile_make.py [frames]
Look: LIGHT, a detective's desk in daylight: ivory paper with a faint navy survey grid and a soft band of window light
that drifts across. Navy ink, silver edges, crimson only for the symptom and the stamp, teal only for 'done', amber
highlighter for the line to act on. Noto Serif CJK Black titles, Noto Sans CJK rows.
Layout: LEFT a tall smartphone whose screen is black: the symptom text stays on that screen for the whole video, a
loading ring keeps turning under it, and four small check rows on the screen get ticked as fixes finish.
RIGHT a white case-file card: navy tab '対処 n / 4', serif title, three rows that SLIDE IN from the right; the key row is
swept by an amber highlighter that then breathes. A rotated crimson stamp sits on the card corner. BOTTOM-RIGHT the
reason line fades in on a ruled strip.
Motion: drifting light band, turning loading ring, sliding rows, highlighter sweep, pulsing ring on the current check.
Music: soft walking bass, brushed tick and sparse vibraphone notes (quiet detective-office mood).
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "silver_palace_sumaho_ochiru_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def sf_(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def sb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def sk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def sm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
PAPER = (241, 238, 230); CARD = (253, 252, 248); NAVY = (22, 34, 66); INK2 = (70, 82, 112)
SILVER = (168, 176, 192); CRIM = (190, 30, 52); TEAL = (0, 150, 136); AMBER = (255, 214, 92)
SCREEN = (7, 8, 12)
SYM1 = "黒い画面のまま"; SYM2 = "落ちる・起動しない"
VOICE, SPEED = "jf_alpha", 1.24
CHECKS = ["ストア更新", "本体更新", "空き容量", "対応機種"]
STEPS = [
    dict(title="Google Play ストアを更新", lines=["Playストア › 右上のアイコン › 設定", "基本情報 › Google Play ストアを更新", "v50 以降にしてからゲームを起動"], key=1,
         why="事前ダウンロード後に黒い画面が続くAndroidは、ストアが古いことが原因と案内されています。",
         say="はくぎんのしろがスマホで黒い画面のまま、または落ちる時。ひとつめ。アンドロイドは、プレイストアの右上のアイコンから設定、基本情報と進み、グーグルプレイストアを更新、を押します。ストアが古いと黒い画面が続くためです。"),
    dict(title="ゲーム本体を最新版にする", lines=["ストアで「白銀の城」を開いて更新", "Ver.1.0.1.8 で強制終了を修正", "対象：Snapdragon 870 / 865 の一部"], key=0,
         why="12月15日の更新で、キャラ切り替え時にアプリが落ちる不具合が直っています。",
         say="ふたつめ。ゲーム本体を更新します。バージョンいってんぜろてんいちてんはちで、スナップドラゴンはちななぜろと、はちろくごの一部で、キャラ切り替え時に落ちる不具合が直りました。"),
    dict(title="空き容量を確保する", lines=["iPhone・iPad：40GB 以上", "Android：35GB 以上", "残りのデータはゲーム内でダウンロード"], key=2,
         why="ストアに出る容量は一部だけ。足りないと、ダウンロードの途中で止まったり落ちたりします。",
         say="みっつめ。空き容量です。アイフォンはよんじゅうギガ、アンドロイドはさんじゅうごギガ以上を空けます。残りのデータはゲーム内でダウンロードされるので、足りないと途中で止まります。"),
    dict(title="対応機種か確かめる", lines=["iPhone 13 Pro 以上 ・ メモリ 6GB", "Android：Snapdragon 8 Gen 1 以上 ・ 8GB", "「Compiling shaders」は閉じずに待つ"], key=2,
         why="最低スペックに届かない端末は落ちやすいまま。シェーダーの準備中は故障ではありません。",
         say="よっつめ。対応機種か確かめます。アイフォンはサーティーンプロ以上、アンドロイドはスナップドラゴンエイトジェンワン以上が目安です。コンパイリングシェーダーズ、の表示中は故障ではないので、閉じずに待ちます。"),
]
RECAP = ["Google Play ストアを更新", "ゲーム本体を最新版に", "空き容量 40GB / 35GB", "対応機種を確認"]
OUTRO = "直らない時は、再起動して、ほかのアプリを閉じてみてください。くわしくはブログへ。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(1214)
def mix(a, b, p): p = max(0.0, min(1.0, p)); return tuple(int(a[k] + (b[k] - a[k]) * p) for k in range(3))

def _paper():
    n = rng.normal(0, 2.2, (H, W)).astype("float32")
    a = np.stack([PAPER[0] + n, PAPER[1] + n, PAPER[2] + n], -1)
    im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(226, 226, 224) if x % 300 else (208, 212, 220), width=1 if x % 300 else 2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(226, 226, 224) if y % 300 else (208, 212, 220), width=1 if y % 300 else 2)
    return im
BG = _paper()
def _band():
    b = Image.new("L", (900, H), 0); d = ImageDraw.Draw(b)
    d.polygon([(380, 0), (620, 0), (520, H), (280, H)], fill=120)
    d.polygon([(660, 0), (720, 0), (620, H), (560, H)], fill=70)
    return b.filter(ImageFilter.GaussianBlur(40))
BAND = _band(); WHITE = Image.new("RGB", (900, H), (255, 255, 255))

def backdrop(tg):
    im = BG.copy()
    x = int(-500 + ((tg * 46) % (W + 900)))
    im.paste(WHITE, (x, 0), BAND)
    return im

# ---------- phone ----------
PX0, PY0, PX1, PY1 = 110, 60, 570, 1020
def _phone_shadow():
    s = Image.new("RGBA", (PX1 - PX0 + 120, PY1 - PY0 + 120), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((60, 70, PX1 - PX0 + 60, PY1 - PY0 + 70), 64, fill=(20, 30, 60, 120))
    return s.filter(ImageFilter.GaussianBlur(22))
PSH = _phone_shadow()

def phone(im, idx, tg, el=9.0, all_done=False):
    im.paste(PSH, (PX0 - 60, PY0 - 60), PSH); d = ImageDraw.Draw(im)
    d.rounded_rectangle((PX0, PY0, PX1, PY1), 64, fill=(30, 36, 52), outline=SILVER, width=8)
    d.rounded_rectangle((PX0 + 22, PY0 + 22, PX1 - 22, PY1 - 22), 44, fill=SCREEN)
    cx = (PX0 + PX1) // 2
    d.rounded_rectangle((cx - 60, PY0 + 40, cx + 60, PY0 + 68), 14, fill=(30, 36, 52))
    # symptom (always visible)
    d.rounded_rectangle((PX0 + 50, PY0 + 110, PX1 - 50, PY0 + 290), 18, outline=CRIM, width=4, fill=(34, 8, 14))
    d.text((cx, PY0 + 165), SYM1, font=fit(SYM1, sk, 52, PX1 - PX0 - 130), fill=(255, 255, 255), anchor="mm")
    d.text((cx, PY0 + 238), SYM2, font=fit(SYM2, sk, 44, PX1 - PX0 - 130), fill=(255, 120, 136), anchor="mm")
    # loading ring
    cy = PY0 + 420; R = 62
    for k in range(12):
        a = k / 12 * 2 * math.pi
        head = (tg * 1.1) % 1.0 * 12
        dist = (head - k) % 12
        br = max(0.12, 1 - dist / 9)
        col = mix(SCREEN, TEAL if all_done else (220, 226, 240), 1.0 if all_done else br)
        x = cx + R * math.cos(a - math.pi / 2); y = cy + R * math.sin(a - math.pi / 2); r = 9
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    if all_done: check(d, cx, cy + 2, 50, 1, TEAL, 10)
    # check rows
    for k, lab in enumerate(CHECKS):
        y = PY0 + 560 + k * 86; done = k < idx or all_done; cur = k == idx and not all_done
        bx = PX0 + 92
        if cur:
            pr = 26 + 5 * (0.5 + 0.5 * math.sin(tg * 4.4))
            d.ellipse((bx - pr, y - pr, bx + pr, y + pr), outline=(255, 255, 255), width=4)
        tp = ease((el - 0.15) / 0.5) if (k == idx - 1 and not all_done) else 1.0
        d.ellipse((bx - 20, y - 20, bx + 20, y + 20), fill=mix((40, 46, 62), TEAL, tp) if done else (40, 46, 62))
        if done: check(d, bx, y + 1, 22, tp, (255, 255, 255), 5)
        else: d.text((bx, y - 1), str(k + 1), font=sk(24), fill=(255, 255, 255) if cur else (130, 138, 156), anchor="mm")
        d.text((bx + 46, y - 2), lab, font=sb(38), fill=(150, 232, 222) if done else ((255, 255, 255) if cur else (120, 128, 146)), anchor="lm")
    d.text((cx, PY1 - 62), "白銀の城 スマホ版", font=sm(28), fill=(120, 128, 146), anchor="mm")

# ---------- case-file card ----------
CX0, CY0, CX1, CY1 = 650, 60, 1850, 790
def _card_shadow():
    s = Image.new("RGBA", (CX1 - CX0 + 100, CY1 - CY0 + 100), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((50, 58, CX1 - CX0 + 50, CY1 - CY0 + 58), 20, fill=(20, 30, 60, 90))
    return s.filter(ImageFilter.GaussianBlur(18))
CSH = _card_shadow()
def _stamp():
    s = Image.new("RGBA", (250, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((6, 6, 244, 94), 12, outline=CRIM + (235,), width=6)
    d.rounded_rectangle((16, 16, 234, 84), 8, outline=CRIM + (235,), width=2)
    d.text((125, 48), "対処法 4つ", font=sf_(38), fill=CRIM + (235,), anchor="mm")
    return s.rotate(-8, expand=True, resample=Image.BICUBIC)
STAMP = _stamp()

def card(im, tag, title, tp=1.0):
    im.paste(CSH, (CX0 - 50, CY0 - 50), CSH); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 20, fill=CARD, outline=(206, 210, 220), width=3)
    d.rectangle((CX0, CY0 + 20, CX0 + 14, CY1 - 20), fill=NAVY)
    d.rounded_rectangle((CX0 + 60, CY0 + 44, CX0 + 360, CY0 + 128), 12, fill=NAVY)
    d.text((CX0 + 210, CY0 + 84), tag, font=sk(50), fill=(255, 255, 255), anchor="mm")
    f = fit(title, sf_, 80, CX1 - CX0 - 130)
    d.text((CX0 + 60, CY0 + 226), title, font=f, fill=mix(CARD, NAVY, tp), anchor="lm")
    d.line([(CX0 + 60, CY0 + 290), (CX1 - 60, CY0 + 290)], fill=NAVY, width=5)
    d.line([(CX0 + 60, CY0 + 300), (CX1 - 60, CY0 + 300)], fill=SILVER, width=2)
    im.paste(STAMP, (CX1 - 310, CY0 + 10), STAMP)

def row(im, j, text, el, key, tg):
    p = ease(el / 0.4)
    if p <= 0.02: return
    d = ImageDraw.Draw(im)
    cy = CY0 + 380 + j * 124; x0 = CX0 + 70 + int(110 * (1 - p)); x1 = CX1 - 70
    f = fit(text, sk if key else sb, 58 if key else 52, x1 - (CX0 + 70) - 90)
    if key:
        hp = ease((el - 0.55) / 0.5)
        if hp > 0:
            tw = tl(text, f) + 40; br = 0.82 + 0.18 * math.sin(tg * 4.0)
            d.rounded_rectangle((x0 + 62, cy - 44, x0 + 62 + tw * hp, cy + 44), 10, fill=mix(CARD, AMBER, br))
    d.rounded_rectangle((x0, cy - 12, x0 + 24, cy + 12), 4, fill=mix(CARD, CRIM if key else NAVY, p))
    d.text((x0 + 80, cy - 3), text, font=f, fill=mix(CARD, NAVY if key else INK2, p), anchor="lm")
    if j < 2: d.line([(CX0 + 70, cy + 62), (x1, cy + 62)], fill=(228, 230, 236), width=2)

WY0 = 836
def why(im, text, p, label="理由"):
    if p <= 0: return
    d = ImageDraw.Draw(im)
    d.line([(CX0, WY0), (CX0 + (CX1 - CX0) * p, WY0)], fill=mix(PAPER, NAVY, p), width=4)
    d.text((CX0 + 4, WY0 + 62), label, font=sf_(50), fill=mix(PAPER, CRIM, p), anchor="lm")
    fw, wl = wrap(text, sm, 42, CX1 - CX0 - 170, lines=2, cjk=True)
    for q, l in enumerate(wl):
        d.text((CX0 + 160, WY0 + 62 + q * 58), l, font=fw, fill=mix(PAPER, NAVY, p), anchor="lm")

def step_drawer(i):
    s = STEPS[i]
    def draw(t, dur, tg):
        im = backdrop(tg); phone(im, i, tg, t)
        card(im, f"対処 {i + 1} / 4", s["title"], 1.0 if i == 0 else ease(t / 0.45))
        n = len(s["lines"]); span = max(2.4, dur - 4.0)
        for j, ln in enumerate(s["lines"]):
            t0 = (0.35 if i else 0.0) + j * span / n * 0.8
            el = t - t0
            if i == 0 and j == 0: el = max(el, 0.6)
            if el > 0: row(im, j, ln, el, j == s["key"], tg)
        why(im, s["why"], ease((t - ((0.35 if i else 0.0) + span * 0.82)) / 0.6))
        return im
    return draw

def outro(t, dur, tg):
    im = backdrop(tg); phone(im, 4, tg, t, all_done=t > 0.5)
    card(im, "まとめ", "何番で直りましたか？")
    d = ImageDraw.Draw(im)
    for k, r in enumerate(RECAP):
        p = ease((t - 0.25 - k * 0.3) / 0.4)
        if p <= 0: continue
        y = CY0 + 362 + k * 100; x = CX0 + 110
        d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=mix(CARD, NAVY, p))
        d.text((x, y - 2), str(k + 1), font=sk(44), fill=mix(CARD, (255, 255, 255), p), anchor="mm")
        d.text((x + 70, y - 3), r, font=fit(r, sb, 56, 820), fill=mix(CARD, NAVY, p), anchor="lm")
        check(d, CX1 - 130, y, 44, ease((t - 0.7 - k * 0.3) / 0.4), TEAL, 9)
    why(im, "直った番号をコメントで教えてください。くわしい手順はブログにあります。", ease((t - 1.6) / 0.6), "次へ")
    return im

def bed_office(tt):
    bassn = np.array((110.0, 123.47, 130.81, 146.83, 164.81, 146.83, 130.81, 123.47, 98.0, 110.0, 123.47, 146.83, 130.81, 123.47, 110.0, 103.83))
    st = 0.5; idx = (tt // st).astype(int) % len(bassn); on = tt % st
    f = bassn[idx]
    bass = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-on * 4.5)
    r2 = np.random.default_rng(7).normal(0, 1, len(tt))
    hat = r2 * np.exp(-(tt % 0.25) * 60) * (0.5 + 0.5 * ((tt // 0.25).astype(int) % 2))
    vib = np.array((440.0, 523.25, 659.25, 587.33, 493.88, 523.25, 392.0, 440.0))
    vst = 2.0; vf = vib[(tt // vst).astype(int) % len(vib)]; von = tt % vst
    vb = np.sin(2 * np.pi * vf * tt) * (1 + 0.25 * np.sin(2 * np.pi * 5.5 * tt)) * np.exp(-von * 1.6)
    return bass * 0.55 + hat * 0.06 + vb * 0.3

def thumb(path):
    im = BG.copy().resize((1280, 720)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 150, 1240, 470), 26, fill=SCREEN, outline=SILVER, width=8)
    d.text((640, 240), "黒い画面・落ちる", font=fit("黒い画面・落ちる", sk, 150, 1120), fill=(255, 255, 255), anchor="mm")
    d.text((640, 390), "起動しない時の直し方", font=fit("起動しない時の直し方", sk, 96, 1120), fill=(255, 120, 136), anchor="mm")
    d.rounded_rectangle((40, 40, 520, 124), 12, fill=NAVY); d.text((280, 80), "白銀の城 スマホ版", font=sk(48), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((820, 520, 1240, 680), 18, outline=CRIM, width=9, fill=CARD)
    d.text((1030, 598), "直し方4つ", font=sf_(88), fill=CRIM, anchor="mm")
    d.text((60, 600), "Android・iPhone", font=sk(76), fill=NAVY, anchor="lm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, fn, t in (("a", step_drawer(0), 0.0), ("b", step_drawer(1), 7.0), ("c", step_drawer(2), 11.0), ("d", step_drawer(3), 4.0), ("e", outro, 4.0)):
            fn(t, 13.0, t + 3).convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.25, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.25, 0.9))
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_office, -29)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
