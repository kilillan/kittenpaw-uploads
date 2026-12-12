"""Soft-bloom settings theme (Windows 11 KB5135566: Bluetooth hands-free calling broken, fixed by KB5143899). Japanese.
Usage: bloom_make.py
Look: light desktop: pale blue-grey base with slow drifting blue/violet blurred ribbons, white rounded 'settings'
cards with soft shadows. Noto Sans CJK Black/Bold. Accent blue, green ticks, amber for the KB number.
Layout: checklist that fills in. LEFT: the four fixes as a list; finished ones get a green tick, the current one is
expanded and highlighted. RIGHT: one large panel with the breadcrumb typed out, a big key value, and a mock control
(progress bar / build box / toggle / call button) that animates. The symptom sits TOP-LEFT in a pill with the KB
number badge next to it.
Motion: drifting ribbons, typed breadcrumb, progress fill, toggle slide, tick draw.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win11_bluetooth_call_kb5135566_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

BASE = (233, 239, 248); INK = (22, 30, 48); SUB = (92, 104, 128); BLUE = (0, 103, 214); GRN = (16, 150, 96); AMB = (214, 120, 0); WHITE = (255, 255, 255); LINE = (214, 222, 236)
SYM = "Bluetoothで通話できない"
KB = "KB5135566"
VOICE, SPEED = "jf_alpha", 1.17
W, H = 1920, 1080

STEPS = [
    dict(title="Windows Updateで修正版を入れる", short="修正版を入れる",
         crumb="設定 › Windows Update › 更新プログラムのチェック", big="KB5143899", note="12月11日配信の修正版。入れたら再起動", kind="bar",
         say="ウィンドウズイレブンの十二月の更新のあと、ブルートゥースで通話ができない時の直し方です。対処法いち。設定の、ウィンドウズアップデートで、更新プログラムのチェックを押します。ケービー、ゴーイチヨンサン、ハチキューキューを入れて、再起動。これがマイクロソフトの修正版です。"),
    dict(title="ビルド番号で入ったか確認", short="ビルド番号を確認",
         crumb="Win + R › winver › OS ビルド", big="末尾 .10253 以上", note="26100 / 26200 / 26300 のどれでも同じ", kind="build",
         say="対処法に。入ったか確認します。ウィンドウズキーとアールを押して、ウィンバーと入力。オーエスビルドの末尾が、イチゼロニーゴーサン以上なら、修正済みです。"),
    dict(title="出てこない時は一時停止を解除", short="一時停止を解除",
         crumb="設定 › Windows Update › 更新の再開", big="更新の再開", note="再開したら、もう一度チェック", kind="toggle",
         say="対処法さん。修正版が出てこない時は、更新を一時停止していないか見てください。ウィンドウズアップデートの画面で、更新の再開を押してから、もう一度チェックします。"),
    dict(title="通話タブでつながるか確認", short="通話を確認",
         crumb="スマートフォン連携 › 通話", big="通話だけが対象", note="スピーカーやヘッドホンの再生は対象外", kind="call",
         say="対処法よん。再起動したら、スマートフォン連携の通話タブを開いて、発信できるか確認します。この不具合は通話だけが対象です。スピーカーやヘッドホンの音が出ない場合は、原因が別にあります。"),
]
OUTRO = dict(tip="セキュリティ更新は消さずに、修正版を入れるのが安全",
             say="セキュリティ更新は消さずに、修正版を入れるのが安全です。何番で直ったか、コメントで教えてください。")

def ribbons(Wd, Hd):
    s = 4; im = Image.new("RGB", (Wd // s, Hd // s), BASE); d = ImageDraw.Draw(im)
    for (cx, cy, rx, ry, col) in ((0.78, 0.2, 0.42, 0.3, (150, 190, 255)), (0.95, 0.75, 0.36, 0.4, (190, 170, 255)), (0.15, 0.9, 0.4, 0.3, (160, 215, 250)), (0.45, 0.1, 0.3, 0.16, (205, 225, 255))):
        d.ellipse(((cx - rx) * Wd / s, (cy - ry) * Hd / s, (cx + rx) * Wd / s, (cy + ry) * Hd / s), fill=col)
    return im.filter(ImageFilter.GaussianBlur(46)).resize((Wd, Hd), Image.BILINEAR)
BG = ribbons(int(W * 1.1), int(H * 1.1))

def rr(d, box, r, **k): d.rounded_rectangle(box, radius=r, **k)
def card(d, box, r=28, fill=WHITE, outline=LINE):
    x0, y0, x1, y1 = box
    rr(d, (x0 + 4, y0 + 8, x1 + 4, y1 + 10), r, fill=(206, 214, 230))
    rr(d, box, r, fill=fill, outline=outline, width=2)

def header(im, tg):
    d = ImageDraw.Draw(im)
    f = blk(52); w = tl(SYM, f)
    rr(d, (56, 44, 56 + w + 72, 136), 46, fill=INK)
    d.text((92, 88), SYM, font=f, fill=WHITE, anchor="lm")
    x = 56 + w + 72 + 24; f2 = blk(44); w2 = tl(KB, f2)
    rr(d, (x, 50, x + w2 + 52, 130), 40, fill=WHITE, outline=AMB, width=5)
    d.text((x + 26, 88), KB, font=f2, fill=AMB, anchor="lm")
    d.text((W - 60, 88), "Windows 11  ·  2026年12月の更新", font=med(34), fill=SUB, anchor="rm")

def listcol(im, i, t, tg, first):
    d = ImageDraw.Draw(im)
    y = 190
    for k, s in enumerate(STEPS):
        cur = k == i; h = 200 if cur else 128
        box = (56, y, 620, y + h)
        card(d, box, 26, fill=(WHITE if not cur else (236, 244, 255)), outline=(BLUE if cur else LINE))
        if cur: rr(d, (56, y, 70, y + h), 6, fill=BLUE)
        cx = 122; cy = y + (64 if not cur else 70)
        if k < i:
            d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=GRN); check(d, cx, cy, 34, ease(t / 0.5) if k == i - 1 else 1, WHITE, 8)
        else:
            d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(BLUE if cur else WHITE), outline=(BLUE if cur else LINE), width=4)
            d.text((cx, cy - 2), str(k + 1), font=blk(40), fill=(WHITE if cur else SUB), anchor="mm")
        d.text((178, cy - 2), s["short"], font=fit(s["short"], blk if cur else bld, 44 if cur else 38, 420), fill=(INK if k <= i else SUB), anchor="lm")
        if cur:
            d.text((88, y + 150), f"対処法 {k + 1} / {len(STEPS)}", font=med(30), fill=BLUE, anchor="lm")
            p = min(1, t / max(0.1, STATE.get("D", 10)))
            rr(d, (300, y + 142, 590, y + 158), 8, fill=LINE); rr(d, (300, y + 142, 300 + max(16, int(290 * p)), y + 158), 8, fill=BLUE)
        y += h + 22

def mock(d, s, t, tg, box):
    x0, y0, x1, y1 = box; cx = (x0 + x1) // 2
    if s["kind"] == "bar":
        p = ease((t - 2.5) / 5.0)
        d.text((x0, y0 + 10), "ダウンロードしてインストール中", font=med(34), fill=SUB, anchor="la")
        d.text((x1, y0 + 10), f"{int(p * 100)}%", font=blk(38), fill=BLUE, anchor="ra")
        rr(d, (x0, y0 + 70, x1, y0 + 100), 15, fill=LINE); rr(d, (x0, y0 + 70, x0 + max(30, int((x1 - x0) * p)), y0 + 100), 15, fill=BLUE)
        if p >= 1:
            a = back((t - 7.6) / 0.4); bw = 320
            rr(d, (x1 - bw, y0 + 124, x1, y0 + 196), 16, fill=BLUE); d.text((x1 - bw / 2, y0 + 158), "今すぐ再起動", font=bld(36), fill=WHITE, anchor="mm")
    elif s["kind"] == "build":
        rr(d, (x0, y0, x1, y0 + 190), 18, fill=(246, 248, 252), outline=LINE, width=2)
        d.text((x0 + 30, y0 + 46), "Windows のバージョン情報", font=med(30), fill=SUB, anchor="lm")
        txt = "OS ビルド 26200."; f = bld(58)
        n = int(max(0, (t - 2.0) * 14)); tail = "10253"[:n]
        d.text((x0 + 30, y0 + 122), txt, font=f, fill=INK, anchor="lm")
        d.text((x0 + 30 + tl(txt, f), y0 + 122), tail, font=blk(60), fill=GRN, anchor="lm")
        if n >= 5:
            px = x0 + 30 + tl(txt, f) + tl("10253", blk(60)) + 60
            d.ellipse((px - 34, y0 + 88, px + 34, y0 + 156), fill=GRN); check(d, px, y0 + 122, 34, ease((t - 2.5) / 0.5), WHITE, 8)
    elif s["kind"] == "toggle":
        p = ease((t - 3.2) / 0.5)
        rr(d, (x0, y0, x1, y0 + 150), 18, fill=(246, 248, 252), outline=LINE, width=2)
        d.text((x0 + 30, y0 + 74), "更新の一時停止" if p < 0.5 else "最新の状態を確認中", font=bld(44), fill=INK, anchor="lm")
        bw = 300; g = 6 * math.sin(tg * 5) if p < 0.5 else 0
        rr(d, (x1 - bw - 30 - g, y0 + 34 - g, x1 - 30 + g, y0 + 116 + g), 16, fill=(BLUE if p < 0.5 else GRN))
        d.text((x1 - 30 - bw / 2, y0 + 73), "更新の再開" if p < 0.5 else "再開しました", font=bld(38), fill=WHITE, anchor="mm")
    else:
        # dial pad dots + green call button; side note for audio devices
        p = ease((t - 2.6) / 0.6)
        for r in range(3):
            for c in range(3):
                x = x0 + 60 + c * 96; y = y0 + 30 + r * 70
                d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(246, 248, 252), outline=LINE, width=3)
        g = 5 * math.sin(tg * 5)
        d.ellipse((x0 + 380 - g, y0 + 34 - g, x0 + 520 + g, y0 + 174 + g), fill=(GRN if p > 0.5 else (170, 180, 196)))
        hx, hy = x0 + 450, y0 + 104
        d.arc((hx - 44, hy - 30, hx + 44, hy + 58), 200, 340, fill=WHITE, width=16)
        d.text((x0 + 560, y0 + 70), "発信できれば解決" if p > 0.5 else "ダイヤルパッドを確認", font=bld(40), fill=INK, anchor="lm")
        d.text((x0 + 560, y0 + 132), "つながるのに通話だけ不可、が特徴", font=fit("つながるのに通話だけ不可、が特徴", med, 30, x1 - x0 - 570), fill=SUB, anchor="lm")

def panel(im, i, s, t, D, tg, first):
    d = ImageDraw.Draw(im)
    X0, Y0, X1, Y1 = 670, 190, W - 56, H - 60
    card(d, (X0, Y0, X1, Y1), 34)
    d.text((X0 + 56, Y0 + 74), s["title"], font=fit(s["title"], blk, 66, X1 - X0 - 112), fill=INK, anchor="lm")
    d.line([(X0 + 56, Y0 + 132), (X1 - 56, Y0 + 132)], fill=LINE, width=3)
    # typed breadcrumb
    cps = 22; n = len(s["crumb"]) if first else int(max(0, (t - 0.4) * cps))
    f = fit(s["crumb"], bld, 46, X1 - X0 - 112); txt = s["crumb"][:n]
    segs = txt.split(" › "); x = X0 + 56; y = Y0 + 200; total = s["crumb"].split(" › ")
    for k, sg in enumerate(segs):
        last = (k == len(total) - 1) and len(segs) == len(total) and sg == total[-1]
        if last:
            x += 22; w = tl(sg, f); rr(d, (x - 16, y - 40, x + w + 16, y + 40), 14, fill=BLUE); d.text((x, y), sg, font=f, fill=WHITE, anchor="lm"); x += w + 16
        else:
            d.text((x, y), sg, font=f, fill=INK, anchor="lm"); x += tl(sg, f)
        if k < len(segs) - 1:
            d.text((x + 14, y), "›", font=f, fill=SUB, anchor="lm"); x += tl(" › ", f) + 6
    if n < len(s["crumb"]) and int(tg * 6) % 2 == 0: d.rectangle((x + 6, y - 30, x + 12, y + 30), fill=BLUE)
    # big key value
    bs = 0.3 if first else 1.6
    p = back((t - bs) / 0.5) if t > bs else 0
    if p > 0:
        fb = fit(s["big"], blk, int(128 * min(1.04, p)), X1 - X0 - 112)
        d.text((X0 + 56, Y0 + 340), s["big"], font=fb, fill=AMB if i == 0 else INK, anchor="lm")
        d.text((X0 + 60, Y0 + 440), s["note"], font=fit(s["note"], med, 38, X1 - X0 - 112), fill=SUB, anchor="lm")
    mock(d, s, t, tg, (X0 + 56, Y0 + 520, X1 - 56, Y1 - 40))

def base(tg):
    return pan(BG, W, H, tg / STATE["total"], zoom=0.08, dx=0.8, dy=0.5).convert("RGB")

def step_draw(i, s, t, D, tg):
    im = base(tg); STATE["D"] = D; first = i == 0
    header(im, tg); listcol(im, i, t, tg, first); panel(im, i, s, t, D, tg, first)
    return im

def outro_draw(t, D, tg):
    im = base(tg); header(im, tg); d = ImageDraw.Draw(im)
    for k, s in enumerate(STEPS):
        p = ease((t - 0.1 - k * 0.22) / 0.4)
        if p <= 0: continue
        y = 200 + k * 150 + int(40 * (1 - p)); card(d, (56, y, W - 56, y + 124), 26)
        d.ellipse((96, y + 26, 168, y + 98), fill=GRN); check(d, 132, y + 62, 36, ease((t - 0.5 - k * 0.22) / 0.4), WHITE, 8)
        d.text((204, y + 58), s["title"], font=fit(s["title"], blk, 52, 900), fill=INK, anchor="lm")
        d.text((W - 96, y + 60), s["crumb"], font=fit(s["crumb"], med, 30, 700), fill=SUB, anchor="rm")
    a = ease((t - 1.3) / 0.5)
    if a > 0:
        y = 820 + int(30 * (1 - a)); rr(d, (56, y, W - 56, y + 130), 30, fill=BLUE)
        d.text((W / 2, y + 62), OUTRO["tip"], font=fit(OUTRO["tip"], blk, 54, W - 240), fill=WHITE, anchor="mm")
    return im

def thumb():
    """PIL fallback thumbnail (the Canva one is used when available)."""
    TW, TH = 1280, 720
    im = ribbons(TW, TH); d = ImageDraw.Draw(im)
    d.text((60, 90), "Windows 11  12月の更新", font=blk(54), fill=INK, anchor="lm")
    d.text((60, 250), "Bluetooth通話", font=blk(150), fill=INK, anchor="lm")
    d.text((60, 420), "ができない", font=blk(150), fill=(210, 40, 60), anchor="lm")
    rr(d, (60, 540, 700, 660), 30, fill=BLUE); d.text((380, 596), "直し方 4つ", font=blk(76), fill=WHITE, anchor="mm")
    rr(d, (740, 540, 1220, 660), 30, fill=WHITE, outline=AMB, width=8); d.text((980, 596), "KB5135566", font=blk(64), fill=AMB, anchor="mm")
    im.save(f"{O}/{NAME}_pil_thumb.jpg", quality=92)

def bed_soft(tt):
    # light, airy desk-chime loop: glassy bell arpeggio over a soft major pad
    beat = 0.5
    chords = ((261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (196.0, 246.94, 293.66, 392.0))
    idx = (tt // (beat * 8)).astype(int) % 4; step = (tt // beat).astype(int) % 4; ph = tt % beat
    arp = np.zeros_like(tt); pad = np.zeros_like(tt)
    for j in range(4):
        f = np.array([c[j] for c in chords])[idx]
        arp += np.where(step == j, np.sin(2 * np.pi * f * 2 * tt) * np.exp(-ph * 6), 0) * 0.3
        pad += np.sin(2 * np.pi * f * 0.5 * tt) * 0.14
    return arp + pad

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_soft, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
