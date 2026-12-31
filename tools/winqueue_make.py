"""Update-queue daylight theme (Windows 11: Windows Update が「ダウンロード待ち」のまま進まない). Japanese.
Usage: winqueue_make.py [frames|voice]
Look: a bright desk in daylight. Pale sky-blue to white paper with three big soft colour clouds (blue, lilac, mint)
that drift slowly. White rounded cards with soft shadows, Noto Sans CJK text. Blue ONLY for the thing to press,
orange ONLY for the symptom ("ダウンロード待ち"), green for finished. An invented, generic update list (no real UI
copied, no logos, no wallpaper art).
Layout: SPLIT SCREEN symptom vs fix. LEFT a mock update queue: three waiting rows with blinking dots and a greyed-out
button, plus a small strip where an icon ACTS OUT the fix (pause turns to play, a switch flips off, a gear turns,
a restart arrow spins). RIGHT the fix number in a blue disc, the title, and the steps as cards that fade and slide in
from the right; the key card turns blue and gently zooms. TOP LEFT a pill keeps the symptom on screen for the whole
video. BOTTOM a four-part progress bar that fills while each fix is explained and turns green when it is done.
In the outro the queue finally starts downloading and the button turns blue.
Motion: drifting clouds, turning clock hand in the symptom pill, blinking dots, acting icon, sliding cards, zooming
key card, filling progress bar.
Music: soft glassy mallet pattern in C major over a warm pad. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "windows_update_download_machi_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def jk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def jb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def jm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
INK = (22, 34, 52); GREY = (104, 118, 138); LINE = (208, 219, 232); CARD = (255, 255, 255)
BLUE = (0, 103, 214); BLUE2 = (223, 236, 252); ORANGE = (224, 104, 0); ORANGE2 = (255, 240, 222); GREEN = (22, 160, 96); OFF = (224, 228, 234)
VOICE, SPEED = "jf_alpha", 1.3

STEPS = [
    dict(short="一時停止→再開", title="一時停止して、すぐ再開", key=2, act="一時停止 → 再開",
         rows=["設定 › Windows Update", "更新の一時停止 › 1週間一時停止", "「更新の再開」を押す", "少し待ってボタンを確認"],
         why="更新のチェックが最初からやり直され、ボタンが押せるようになります",
         say="ウィンドウズアップデートが、ダウンロード待ちのまま進まない時は、更新を一時停止して、すぐ再開します。"
             "設定のウィンドウズアップデートで、一週間一時停止を選び、続けて、更新の再開を押してください。"
             "更新のチェックがやり直されて、ボタンが押せるようになります。"),
    dict(short="従量制課金オフ", title="従量制課金接続をオフ", key=2, act="従量制課金接続：オフ",
         rows=["設定 › ネットワークとインターネット", "Wi-Fi › 接続中のネットワークのプロパティ", "従量制課金接続：オフ"],
         why="オンのままだと通信量を節約するため、大きな更新が待たされます",
         say="二つ目は、従量制課金接続です。設定の、ネットワークとインターネットから、ワイファイのプロパティを開き、"
             "従量制課金接続をオフにします。オンのままだと、大きな更新が待たされます。"),
    dict(short="自動で修復", title="トラブルシューティングを実行", key=2, act="トラブルシューティング：実行",
         rows=["設定 › システム › トラブルシューティング", "その他のトラブルシューティング ツール", "Windows Update の「実行する」"],
         why="更新に使うサービスを点検し、止まっていれば動かし直してくれます",
         say="三つ目は、自動修復です。設定、システム、トラブルシューティング、その他のトラブルシューティングツールと進み、"
             "ウィンドウズアップデートの、実行する、を押します。止まったサービスを、動かし直してくれます。"),
    dict(short="再起動", title="PCを再起動してチェック", key=0, act="再起動 → 更新のチェック",
         rows=["スタート › 電源 › 再起動", "設定 › Windows Update", "「更新プログラムのチェック」を押す"],
         why="再起動待ちの別の更新が、後ろの更新を止めていることがあります",
         say="最後は再起動です。スタートの電源から、再起動を選び、起動したら、更新プログラムのチェックを押します。"
             "再起動待ちの更新が、後ろを止めていることがあるからです。"),
]
OUTRO = "だめな時は、空き容量も確認してください。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(101)
def _base():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array((228, 240, 253), float); b = np.array((250, 252, 255), float)
    arr = a + (b - a) * y + np.zeros((H, W, 3)) + rng.normal(0, 0.8, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()
def _blob(col, r, a):
    im = Image.new("RGBA", (r * 2, r * 2), col + (0,)); ImageDraw.Draw(im).ellipse((r * 0.25, r * 0.25, r * 1.75, r * 1.75), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.22))
BLOBS = [(_blob((120, 180, 255), 520, 120), 1500, 180, 0.0), (_blob((196, 178, 255), 460, 90), 300, 900, 2.0), (_blob((150, 232, 208), 420, 90), 1100, 980, 4.0)]

def backdrop(tg):
    im = BASE.copy()
    for bl, cx, cy, ph in BLOBS:
        x = cx + 150 * math.sin(tg * 0.11 + ph); y = cy + 90 * math.cos(tg * 0.08 + ph * 1.3)
        im.paste(bl, (int(x - bl.width / 2), int(y - bl.height / 2)), bl)
    return im, ImageDraw.Draw(im, "RGBA")

def card(d, box, r=28, fill=CARD, a=255, outline=None, ow=3, shadow=True):
    x0, y0, x1, y1 = box
    if shadow and a > 60:
        for k, al in ((14, 10), (8, 16), (3, 22)):
            d.rounded_rectangle((x0 - k / 2, y0 + k, x1 + k / 2, y1 + k * 1.6), r + k, fill=(40, 70, 120, int(al * a / 255)))
    d.rounded_rectangle(box, r, fill=fill + (a,), outline=(outline + (a,)) if outline else None, width=ow)

# ---------- persistent symptom pill + counter ----------
def topbar(d, tg, idx, final=False):
    card(d, (70, 46, 1056, 146), 50, ORANGE2, outline=ORANGE, ow=5)
    cx, cy = 126, 96
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=ORANGE + (255,), width=6)
    ang = tg * 1.6
    d.line((cx, cy, cx + 20 * math.sin(ang), cy - 20 * math.cos(ang)), fill=ORANGE + (255,), width=6)
    d.line((cx, cy, cx, cy - 13), fill=ORANGE + (255,), width=6)
    d.text((176, 94), "「ダウンロード待ち」のまま進まない", font=jk(50), fill=ORANGE, anchor="lm")
    d.text((W - 70, 70), "Windows 11 ｜ Windows Update", font=jm(34), fill=GREY, anchor="rm")
    if final: d.text((W - 70, 122), "対処 4つ 完了", font=jk(46), fill=GREEN, anchor="rm")
    else:
        d.text((W - 70, 122), f"対処 {idx + 1} / 4", font=jk(46), fill=BLUE, anchor="rm")

# ---------- left: mock queue ----------
LX0, LY0, LX1, LY1 = 70, 190, 800, 930
ITEMS = ["累積更新プログラム", "セキュリティ更新プログラム", "ドライバー更新プログラム"]
def icon_act(d, i, t, D, tg, cx, cy):
    if i == 0:
        q = ease((t - D * 0.5) / 0.5)
        if q < 1:
            a = int(255 * (1 - q)); d.rounded_rectangle((cx - 24, cy - 30, cx - 6, cy + 30), 5, fill=BLUE + (a,)); d.rounded_rectangle((cx + 6, cy - 30, cx + 24, cy + 30), 5, fill=BLUE + (a,))
        if q > 0:
            d.polygon([(cx - 20, cy - 32), (cx - 20, cy + 32), (cx + 30, cy)], fill=GREEN + (int(255 * q),))
    elif i == 1:
        q = ease((t - D * 0.5) / 0.5)
        col = tuple(int(BLUE[k] + (150 - BLUE[k]) * q) for k in range(3))
        d.rounded_rectangle((cx - 50, cy - 27, cx + 50, cy + 27), 27, fill=col + (255,))
        kx = cx + 23 - 46 * q; d.ellipse((kx - 20, cy - 20, kx + 20, cy + 20), fill=(255, 255, 255, 255))
    elif i == 2:
        a0 = tg * 1.4
        for k in range(8):
            a = a0 + k * math.pi / 4
            d.line((cx + 22 * math.cos(a), cy + 22 * math.sin(a), cx + 38 * math.cos(a), cy + 38 * math.sin(a)), fill=BLUE + (255,), width=13)
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=BLUE + (255,)); d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=BLUE2 + (255,))
    else:
        a0 = (tg * 150) % 360
        d.arc((cx - 32, cy - 32, cx + 32, cy + 32), a0, a0 + 290, fill=BLUE + (255,), width=10)
        a = math.radians(a0 + 290); px, py = cx + 32 * math.cos(a), cy + 32 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        d.polygon([(px + tx * 22, py + ty * 22), (px - ty * 15 - tx * 4, py + tx * 15 - ty * 4), (px + ty * 15 - tx * 4, py - tx * 15 - ty * 4)], fill=BLUE + (255,))

def queue(d, i, t, D, tg, final=False):
    card(d, (LX0, LY0, LX1, LY1))
    d.text((LX0 + 44, LY0 + 58), "Windows Update", font=jk(44), fill=INK, anchor="lm")
    d.text((LX0 + 44, LY0 + 112), "利用可能な更新プログラム", font=jm(29), fill=GREY, anchor="lm")
    for k, nm in enumerate(ITEMS):
        y = LY0 + 190 + k * 104
        d.rounded_rectangle((LX0 + 40, y - 40, LX1 - 40, y + 44), 16, fill=(244, 248, 253, 255))
        d.rounded_rectangle((LX0 + 58, y - 24, LX0 + 110, y + 28), 12, fill=BLUE2 + (255,))
        ax = LX0 + 84
        d.line((ax, y - 12, ax, y + 12), fill=BLUE + (255,), width=6); d.polygon([(ax - 12, y + 4), (ax + 12, y + 4), (ax, y + 19)], fill=BLUE + (255,))
        d.text((LX0 + 130, y - 16), nm, font=jb(31), fill=INK, anchor="lm")
        if final:
            pc = min(100, int(max(0, t - 0.3 - k * 0.5) * (30 - k * 6)))
            d.rounded_rectangle((LX0 + 130, y + 14, LX1 - 190, y + 26), 6, fill=OFF + (255,))
            if pc > 0: d.rounded_rectangle((LX0 + 130, y + 14, LX0 + 130 + (LX1 - 320 - LX0) * pc / 100, y + 26), 6, fill=BLUE + (255,))
            d.text((LX1 - 60, y + 20), f"{pc}%", font=jb(28), fill=BLUE, anchor="rm")
        else:
            nd = int(tg * 2.5 + k) % 4
            d.text((LX0 + 130, y + 20), "ダウンロード待ち" + "・" * nd, font=jb(26), fill=ORANGE, anchor="lm")
    by = LY0 + 468
    lab = "すべてダウンロードしてインストール"
    if final:
        g = 0.5 + 0.5 * math.sin(tg * 4); e = 4 * g
        d.rounded_rectangle((LX0 + 40 - e, by - e, LX1 - 40 + e, by + 76 + e), 16, fill=BLUE + (255,))
        d.text(((LX0 + LX1) / 2, by + 37), lab, font=jb(31), fill=(255, 255, 255), anchor="mm")
    else:
        d.rounded_rectangle((LX0 + 40, by, LX1 - 40, by + 76), 16, fill=OFF + (255,))
        d.text(((LX0 + LX1) / 2, by + 37), lab, font=jb(31), fill=(150, 158, 170), anchor="mm")
        d.text(((LX0 + LX1) / 2, by + 102), "↑ ボタンが灰色で押せない", font=jm(26), fill=ORANGE, anchor="mm")
    sy = LY1 - 126
    if final:
        d.rounded_rectangle((LX0 + 40, sy, LX1 - 40, LY1 - 30), 20, fill=(228, 246, 236, 255))
        check(d, LX0 + 104, sy + 48, 44, ease((t - 0.3) / 0.6), GREEN, 9)
        d.text((LX0 + 170, sy + 46), "ダウンロードが始まれば成功", font=jb(32), fill=GREEN, anchor="lm")
    else:
        d.rounded_rectangle((LX0 + 40, sy, LX1 - 40, LY1 - 30), 20, fill=BLUE2 + (255,))
        icon_act(d, i, t, D, tg, LX0 + 108, sy + 48)
        d.text((LX0 + 180, sy + 46), STEPS[i]["act"], font=fit(STEPS[i]["act"], jb, 34, 440), fill=BLUE, anchor="lm")

# ---------- bottom progress ----------
def progress(d, idx, t, D, final=False):
    x0, x1, y0, y1 = 70, W - 70, 972, 1020; gap = 14; w = (x1 - x0 - gap * 3) / 4
    for k, s in enumerate(STEPS):
        xa = x0 + k * (w + gap); done = final or k < idx
        d.rounded_rectangle((xa, y0, xa + w, y1), 24, fill=(GREEN if done else (214, 224, 236)) + (255,))
        if k == idx and not final:
            p = max(0.04, min(1, t / D)); d.rounded_rectangle((xa, y0, xa + max(48, w * p), y1), 24, fill=BLUE + (255,))
        col = (255, 255, 255) if (done or k == idx) else GREY
        d.text((xa + w / 2, (y0 + y1) / 2 - 1), f"{k + 1}  {s['short']}", font=jb(26), fill=col, anchor="mm")

# ---------- right: fix ----------
RX0, RX1 = 870, W - 70
def step_drawer(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg)
        topbar(d, tg, i); queue(d, i, t, D, tg); progress(d, i, t, D)
        p = 1.0 if first else back(min(1, t / 0.45))
        r = int(64 * p)
        d.ellipse((RX0 + 64 - r, 262 - r, RX0 + 64 + r, 262 + r), fill=BLUE + (255,))
        if p > 0.5: d.text((RX0 + 64, 258), str(i + 1), font=jk(88), fill=(255, 255, 255), anchor="mm")
        q = 1.0 if first else ease((t - 0.1) / 0.4)
        d.text((RX0 + 156 + int(40 * (1 - q)), 260), s["title"], font=fit(s["title"], jk, 76, RX1 - RX0 - 160), fill=INK + (int(255 * q),), anchor="lm")
        span0 = 0.0 if first else 0.5; span1 = D * 0.58; rh = 96; gp = 16; y0 = 366
        for k, c in enumerate(s["rows"]):
            tk = span0 + (span1 - span0) * k / n
            q = 1.0 if (first and k == 0) else ease((t - tk) / 0.4)
            if q <= 0: continue
            a = int(255 * q); off = int(70 * (1 - q)); y = y0 + k * (rh + gp); key = k == s["key"]
            kq = ease((t - tk - 0.45) / 0.4) if key else 0
            g = (0.5 + 0.5 * math.sin(tg * 3.6)) * kq; e = 7 * g + 3 * kq
            box = (RX0 + off - e, y - e, RX1 + off + e, y + rh + e)
            if key and kq > 0:
                fillc = tuple(int(CARD[j] + (BLUE[j] - CARD[j]) * kq) for j in range(3))
                card(d, box, 22, fillc, a)
                txtc = tuple(int(INK[j] + (255 - INK[j]) * kq) for j in range(3))
            else:
                card(d, box, 22, CARD, a, outline=LINE, ow=3); txtc = INK
            d.ellipse((RX0 + off + 22, y + rh / 2 - 24, RX0 + off + 70, y + rh / 2 + 24), fill=(BLUE2 if not (key and kq > 0.5) else (255, 255, 255)) + (a,))
            d.text((RX0 + off + 46, y + rh / 2 - 2), str(k + 1), font=jk(30), fill=BLUE + (a,), anchor="mm")
            d.text((RX0 + off + 92, y + rh / 2 - 2), c, font=fit(c, jb, 44 + int(3 * kq), RX1 - RX0 - 120), fill=txtc + (a,), anchor="lm")
        q = ease((t - D * 0.66) / 0.5)
        if q > 0:
            y = y0 + n * (rh + gp) + 14; a = int(255 * q)
            d.rounded_rectangle((RX0, y, RX0 + 100, y + 52), 14, fill=GREEN + (a,))
            d.text((RX0 + 50, y + 24), "理由", font=jb(30), fill=(255, 255, 255, a), anchor="mm")
            f, lines = wrap(s["why"], jm, 37, RX1 - RX0 - 124, 2, cjk=True)
            for j, ln in enumerate(lines):
                d.text((RX0 + 122 + int(20 * (1 - q)), y + 24 + j * 48), ln, font=f, fill=INK + (a,), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); topbar(d, tg, 4, True); queue(d, 3, t, D, tg, True); progress(d, 4, t, D, True)
    d.text(((RX0 + RX1) / 2, 262), "何番で直りましたか？", font=jk(84), fill=INK, anchor="mm")
    hot = int(t / 0.7) % 4
    for k, s in enumerate(STEPS):
        q = back(min(1, max(0, (t - 0.15 - k * 0.12) / 0.4)))
        if q <= 0: continue
        cx = RX0 + 240 + (k % 2) * 500; cy = 450 + (k // 2) * 190 + int(40 * (1 - q)); on = k == hot
        card(d, (cx - 230, cy - 78, cx + 230, cy + 78), 26, BLUE if on else CARD, outline=None if on else LINE)
        d.text((cx - 190, cy - 2), str(k + 1), font=jk(92), fill=(255, 255, 255) if on else BLUE, anchor="lm")
        d.text((cx - 110, cy - 2), s["short"], font=fit(s["short"], jb, 40, 320), fill=(255, 255, 255) if on else INK, anchor="lm")
    d.text(((RX0 + RX1) / 2, 770), "直らない時は、ドライブの空き容量も確認", font=jm(38), fill=GREY, anchor="mm")
    d.text(((RX0 + RX1) / 2, 850), "コメントで教えてください", font=jb(44), fill=BLUE, anchor="mm")
    return im

def bed_glass(tt):
    chords = ((261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (196.0, 246.94, 293.66, 392.0))
    bar = 3.2; idx = (tt // bar).astype(int) % 4; st = 0.4; k = (tt // st).astype(int) % 8; on = tt % st
    order = np.array((0, 2, 1, 3, 2, 1, 3, 2))[k]
    f = np.array(chords)[idx, order] * 2
    mal = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-on * 20)) * np.exp(-on * 6) * np.minimum(1, on / 0.004)
    pad = sum(np.sin(2 * np.pi * np.array([c[j] for c in chords])[idx] * 0.5 * tt) for j in (0, 2)) * 0.22
    return mal * 0.55 + pad

def thumb(path):
    im, d = backdrop(3.0)
    card(d, (80, 70, 760, 170), 50, BLUE); d.text((420, 118), "Windows 11 ｜ Windows Update", font=jb(42), fill=(255, 255, 255), anchor="mm")
    d.text((80, 400), "ダウンロード待ち", font=jk(220), fill=ORANGE, anchor="lm")
    d.text((80, 680), "進まない時の直し方4つ", font=jk(150), fill=INK, anchor="lm")
    d.rounded_rectangle((80, 840, 1500, 960), 30, fill=OFF + (255,)); d.text((790, 898), "すべてダウンロードしてインストール", font=jb(64), fill=(150, 158, 170), anchor="mm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 20), ("a2", step_drawer(0), 6.0, 20), ("b", step_drawer(0), 18.0, 20), ("c", step_drawer(1), 12.0, 14),
                              ("d", step_drawer(2), 12.0, 14), ("e", step_drawer(3), 1.2, 13), ("e2", step_drawer(3), 12.0, 13), ("f", outro, 3.0, 8)):
            fn(t, D, t + 11).save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_glass, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
