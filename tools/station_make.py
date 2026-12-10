"""Night station departure-board theme (iPhone 「アップデートを検証できません」). Japanese.
Usage: station_make.py
Look: night platform: deep slate with drifting warm bokeh lights, yellow tactile-paving strip along the bottom edge,
amber / green dot-matrix LED text (rendered as real dots with glow), white station-sign card, teal line colour.
Layout: LED departure board across the TOP (symptom message always lit in amber; the current fix title TYPES IN dot by
dot in green on the second row). CENTER = station-name-sign card: number badge + title + 'why' on the left, menu path on the
right where rows slide in from the right like an arriving train, key row zooms with an amber highlight then gets a tick;
coloured band at the card bottom shows 'つぎ' (next fix). BOTTOM = route map line with 4 stations + 完了; a marker glides
to the current station, passed stations fill in. Light motion: slow pan over the bokeh, pulsing current station.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "iphone_update_verify_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

SLATE = (18, 24, 32); BOARD = (12, 12, 14); AMBER = (255, 168, 38); GREEN = (90, 235, 120); TEAL = (0, 150, 140)
SIGN = (246, 246, 240); INK = (26, 30, 36); MUTE = (120, 128, 138); YEL = (240, 200, 40); WHITE = (245, 245, 245)

MSG = "アップデートを検証できません"
VOICE, SPEED = "jf_alpha", 1.1
STEPS = [
    dict(title="回線を変えてやり直す", tl2="回線を変えて\nやり直す", short="回線", key=2,
         rows=["設定", "Wi-Fi", "オフ › オン ／ 別のWi-Fiへ", "一般 › ソフトウェアアップデート"],
         why="検証にはAppleのサーバーとの\n通信が必要",
         say="回線を変えます。ワイファイをオフにしてオンに。だめなら別のワイファイで、もう一度ソフトウェアアップデートへ。検証には通信が必要なので、これで通ることが多いです。"),
    dict(title="アップデートを削除して入れ直す", tl2="アップデートを\n削除して入れ直す", short="削除", key=4,
         rows=["設定", "一般", "iPhoneストレージ", "一覧の iOS をタップ", "アップデートを削除"],
         why="途中で壊れたファイルを消して\n新しく取り直せる",
         say="ふたつめ。アップデートを消して、入れ直します。設定、一般、アイフォーンストレージ。アイオーエスを選んで、アップデートを削除。再起動して、ダウンロードし直します。壊れたファイルも、これで消えます。"),
    dict(title="空き容量と電源を確保", tl2="空き容量と\n電源を確保", short="容量", key=2,
         rows=["設定 › 一般 › iPhoneストレージ", "使わないアプリを削除", "充電器につないだまま再開"],
         why="空きが足りないと\n準備の途中で止まる",
         say="みっつめ。空き容量と電源。足りないと途中で止まるので、使わないアプリを消して、充電しながら進めます。"),
    dict(title="パソコンからアップデート", tl2="パソコンから\nアップデート", short="PC", key=3,
         rows=["ケーブルでパソコンに接続", "Mac：Finder ／ Windows：Appleデバイス", "iPhoneを選ぶ", "「アップデート」を選ぶ"],
         why="「復元」ではなく「アップデート」\nならデータは残る",
         say="最後はパソコンから。ケーブルでつないで、マックはファインダー、ウィンドウズはアップルデバイスアプリで、アップデートを選択。復元ではないので、データは消えません。"),
]
HOOK = "アップデートを検証できません。アップルのサーバーと確認がとれなかった、という意味です。ひとつめ。"
OUTRO_SAY = "何番で直ったか、コメントで教えてください。"

W, H = 1920, 1080

# ---------- LED dot matrix ----------
_led = {}
def led(text, col, rows=20, pitch=5, unlit=True):
    k = (text, col, rows, pitch, unlit)
    if k in _led: return _led[k]
    f = bld(rows)
    w = max(1, int(tl(text, f)) + 2)
    base = Image.new("L", (w, rows + 4), 0)
    ImageDraw.Draw(base).text((1, (rows + 4) // 2), text, font=f, fill=255, anchor="lm")
    a = (np.array(base) > 110).astype(np.float32)
    yy, xx = np.mgrid[0:pitch, 0:pitch]
    dot = (((xx - (pitch - 1) / 2) ** 2 + (yy - (pitch - 1) / 2) ** 2) <= (pitch * 0.42) ** 2).astype(np.float32)
    big = np.kron(a, dot)
    alpha = Image.fromarray((big * 255).astype(np.uint8))
    glow = alpha.filter(ImageFilter.GaussianBlur(pitch * 0.9))
    img = Image.new("RGBA", alpha.size, col + (0,))
    ga = np.maximum(np.array(alpha, np.float32), np.array(glow, np.float32) * 0.55)
    img.putalpha(Image.fromarray(ga.clip(0, 255).astype(np.uint8)))
    cw = [int(tl(text[:i], f)) * pitch for i in range(len(text) + 1)]
    _led[k] = (img, cw)
    return _led[k]

def dotfield(w, h, pitch=5):
    yy, xx = np.mgrid[0:h, 0:w]
    m = (((xx % pitch) - (pitch - 1) / 2) ** 2 + ((yy % pitch) - (pitch - 1) / 2) ** 2) <= (pitch * 0.42) ** 2
    arr = np.zeros((h, w, 3), np.uint8); arr[:] = BOARD; arr[m] = (34, 30, 26)
    return Image.fromarray(arr)
BOARD_W, BOARD_H = 1800, 250
DOTS = dotfield(BOARD_W - 300, 200)

# ---------- background ----------
def platform(Wb, Hb, seed=11):
    rng = np.random.default_rng(seed)
    yy = np.linspace(0, 1, Hb)[:, None, None]
    top = np.array((14, 20, 30), np.float32); bot = np.array((30, 36, 46), np.float32)
    arr = (top * (1 - yy) + bot * yy) * np.ones((1, Wb, 1), np.float32)
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    lay = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(70):
        x = rng.uniform(0, Wb); y = rng.uniform(0, Hb * 0.9); r = rng.uniform(14, 60)
        c = [(255, 190, 110), (255, 230, 170), (120, 200, 255), (255, 150, 90)][rng.integers(0, 4)]
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(rng.uniform(18, 55)),))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    im.paste(lay, (0, 0), lay)
    return im
BG = platform(int(W * 1.1), int(H * 1.1))

def paving(im):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1046, W, H), fill=YEL)
    for x in range(14, W, 28):
        for y in (1056, 1070):
            d.ellipse((x - 6, y - 5, x + 6, y + 5), fill=(255, 220, 80), outline=(200, 160, 20))

# ---------- board ----------
def board(im, title_txt, t, tg, typing_start=0.0, instant=False):
    x0, y0 = 60, 28
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 - 10, y0 - 10, x0 + BOARD_W + 10, y0 + BOARD_H + 10), 18, fill=(52, 56, 62))
    d.rounded_rectangle((x0, y0, x0 + BOARD_W, y0 + BOARD_H), 12, fill=BOARD)
    # left label block
    d.rounded_rectangle((x0 + 20, y0 + 22, x0 + 270, y0 + 120), 10, fill=(20, 70, 160))
    d.text((x0 + 145, y0 + 71), "iPhone", font=blk(48), fill=WHITE, anchor="mm")
    d.rounded_rectangle((x0 + 20, y0 + 134, x0 + 270, y0 + 228), 10, fill=(40, 44, 52))
    d.text((x0 + 145, y0 + 181), "対処法", font=blk(44), fill=GREEN, anchor="mm")
    im.paste(DOTS, (x0 + 290, y0 + 25))
    # row 1: symptom (always lit) with gentle flicker in brightness
    img, _ = led(MSG, AMBER, rows=20, pitch=5)
    im.paste(img, (x0 + 300, y0 + 22), img)
    # row 2: typed title
    img2, cw = led(title_txt, GREEN, rows=16, pitch=5)
    n = len(title_txt)
    if instant: k = n
    else: k = int(max(0, min(n, (t - typing_start) / 0.06)))
    if k > 0:
        cr = img2.crop((0, 0, min(img2.width, cw[k] + 6), img2.height))
        im.paste(cr, (x0 + 300, y0 + 140), cr)
    if k < n and int(tg * 4) % 2 == 0:
        cx = x0 + 300 + cw[k] + 8
        d.rectangle((cx, y0 + 148, cx + 22, y0 + 220), fill=GREEN)

# ---------- station sign card ----------
CX0, CY0, CX1, CY1 = 60, 320, 1860, 830
def card(im, i, s, t, first):
    p = 1 if first else ease(t / 0.4)
    ox = int(80 * (1 - p))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((CX0 + 10 + ox, CY0 + 16, CX1 + 10 + ox, CY1 + 16), 26, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0 + ox, CY0, CX1 + ox, CY1), 26, fill=SIGN)
    # bottom line-colour band (station sign)
    d.rounded_rectangle((CX0 + ox, CY1 - 86, CX1 + ox, CY1), 26, fill=TEAL); d.rectangle((CX0 + ox, CY1 - 86, CX1 + ox, CY1 - 40), fill=TEAL)
    d.line([(CX0 + ox, CY1 - 90), (CX1 + ox, CY1 - 90)], fill=INK, width=4)
    nxt = STEPS[i + 1]["title"] if i + 1 < len(STEPS) else "完了"
    d.text((CX1 - 40 + ox, CY1 - 45), f"つぎ  {nxt}  ›", font=bld(34), fill=WHITE, anchor="rm")
    d.text((CX0 + 40 + ox, CY1 - 45), f"{i + 1} / {len(STEPS)}", font=bld(34), fill=(200, 240, 236), anchor="lm")
    # left: number badge + title
    bx, by = CX0 + 50 + ox, CY0 + 50
    d.rounded_rectangle((bx, by, bx + 150, by + 150), 22, fill=WHITE, outline=TEAL, width=10)
    d.text((bx + 75, by + 30), "FIX", font=bld(26), fill=TEAL, anchor="mm")
    d.text((bx + 75, by + 92), f"{i + 1:02d}", font=blk(72), fill=INK, anchor="mm")
    lines = s["tl2"].split("\n"); f = fit(max(lines, key=lambda x: tl(x, blk(54))), blk, 54, 410)
    lh = f.size + 12; ty = by + 75 - (len(lines) * lh - 12) / 2
    for j, ln in enumerate(lines):
        d.text((bx + 180, ty + j * lh), ln, font=f, fill=INK, anchor="lt")
    # divider
    d.line([(CX0 + 700 + ox, CY0 + 40), (CX0 + 700 + ox, CY1 - 120)], fill=(210, 212, 206), width=3)

def why(im, s, t, start, ox=0):
    q = ease((t - start) / 0.5)
    if q <= 0: return
    d = ImageDraw.Draw(im)
    x, y = CX0 + 50 + ox, CY0 + 250
    col = tuple(int(c * q + SIGN[j] * (1 - q)) for j, c in enumerate((255, 238, 200)))
    d.rounded_rectangle((x, y, x + 610, y + 140), 16, fill=col)
    d.text((x + 24, y + 32), "なぜ効く？", font=bld(28), fill=(200, 110, 0), anchor="lm")
    ls = s["why"].split("\n"); f = fit(max(ls, key=lambda x: tl(x, bld(34))), bld, 34, 565)
    for j, ln in enumerate(ls):
        d.text((x + 24, y + 62 + j * (f.size + 8)), ln, font=f, fill=INK, anchor="lt")

def path(im, s, t, t0):
    d = ImageDraw.Draw(im)
    rows = s["rows"]; n = len(rows)
    x0 = CX0 + 760; top = CY0 + 50; avail = (CY1 - 120) - top
    sh = min(96, avail / n); fz = int(min(44, sh * 0.46))
    yy = top + (avail - sh * n) / 2
    t_done = t0 + n * 0.45
    for k, r in enumerate(rows):
        q = ease((t - t0 - k * 0.45) / 0.4)
        if q <= 0: continue
        cy = yy + k * sh + sh / 2
        ox = int(260 * (1 - back(q)) if q < 1 else 0)
        iskey = k == s["key"]; kp = ease((t - t_done) / 0.45) if iskey else 0
        z = 1 + 0.1 * kp + 0.025 * math.sin(t * 5) * kp
        fnt = blk(int(fz * z)) if iskey else bld(fz)
        f2 = fit(r, (blk if iskey else bld), int(fz * z), 940)
        w = tl(r, f2); cx = x0 + 70 + ox
        # stop marker
        d.ellipse((x0 + 14 + ox, cy - 15, x0 + 44 + ox, cy + 15), fill=AMBER if iskey else TEAL, outline=INK, width=3)
        if k < n - 1 and q >= 1:
            d.line([(x0 + 29, cy + 18), (x0 + 29, cy + sh - 18)], fill=TEAL, width=6)
        if kp > 0:
            d.rounded_rectangle((cx - 18, cy - f2.size * 0.78, cx + w + 18, cy + f2.size * 0.78), 14, fill=AMBER)
        c = tuple(int(v * q + SIGN[j] * (1 - q)) for j, v in enumerate(INK))
        d.text((cx, cy), r, font=f2, fill=c, anchor="lm")
        if iskey:
            tq = ease((t - t_done - 0.35) / 0.4)
            if tq > 0:
                bx = min(cx + w + 70, CX1 - 50)
                d.ellipse((bx - 28, cy - 28, bx + 28, cy + 28), fill=(40, 170, 90)); check(d, bx, cy, 28, tq, WHITE, 7)
    return t_done

# ---------- route map ----------
RX = [200, 560, 920, 1280, 1700]
RY = 940
def route(im, pos, tg, cur):
    d = ImageDraw.Draw(im)
    d.line([(RX[0], RY), (RX[-1], RY)], fill=(70, 80, 92), width=14)
    # passed part
    seg = int(pos); fr = pos - seg
    xe = RX[min(seg, 4)] + ((RX[min(seg + 1, 4)] - RX[min(seg, 4)]) * fr if seg < 4 else 0)
    d.line([(RX[0], RY), (xe, RY)], fill=TEAL, width=14)
    labels = [s["short"] for s in STEPS] + ["完了"]
    for k, x in enumerate(RX):
        passed = k < pos - 0.01
        here = abs(k - pos) < 0.02
        r = 24
        if here:
            pr = 8 + 6 * (0.5 + 0.5 * math.sin(tg * 5))
            d.ellipse((x - r - pr, RY - r - pr, x + r + pr, RY + r + pr), outline=AMBER, width=4)
        d.ellipse((x - r, RY - r, x + r, RY + r), fill=TEAL if passed or here else (40, 46, 56), outline=WHITE, width=5)
        lab = labels[k]
        d.text((x, RY + 52), lab, font=blk(34) if here else bld(30), fill=WHITE if here else (170, 178, 188), anchor="mm")
    # marker (generic rounded car)
    mx = xe
    d.rounded_rectangle((mx - 46, RY - 86, mx + 46, RY - 40), 14, fill=WHITE, outline=TEAL, width=5)
    for wx in (-26, 0, 26):
        d.rectangle((mx + wx - 9, RY - 76, mx + wx + 9, RY - 60), fill=(120, 190, 230))
    d.polygon([(mx - 10, RY - 38), (mx + 10, RY - 38), (mx, RY - 28)], fill=WHITE)

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.25, dy=0.08)
    first = i == 0
    t0 = -3.0 if first else 0.7
    board(im, f"{i + 1}  {s['title']}", t, tg, typing_start=0.2, instant=first)
    card(im, i, s, t, first)
    td = path(im, s, t, t0)
    why(im, s, t, max(0.4 if first else 1.2, min(D * 0.55, td + 0.4)))
    pos = i if first else (i - 1) + ease(t / 1.0)
    route(im, pos, tg, i)
    paving(im)
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.06, dx=0.25, dy=0.08)
    board(im, "まとめ  この順番で試そう", t, tg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 26, fill=SIGN)
    d.rounded_rectangle((CX0, CY1 - 86, CX1, CY1), 26, fill=TEAL); d.rectangle((CX0, CY1 - 86, CX1, CY1 - 40), fill=TEAL)
    d.text(((CX0 + CX1) / 2, CY1 - 45), "何番で直ったか、コメントで教えてください", font=bld(38), fill=WHITE, anchor="mm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        cx = CX0 + 260 + k * 430; cy = CY0 + 200
        sc = 0.7 + 0.3 * back(p)
        r = int(120 * sc)
        d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), 30, fill=WHITE, outline=TEAL, width=10)
        d.text((cx, cy - 40 * sc), f"{k + 1:02d}", font=blk(int(64 * sc)), fill=INK, anchor="mm")
        d.text((cx, cy + 45 * sc), s["short"], font=blk(int(48 * sc)), fill=TEAL, anchor="mm")
        if k < 3 and p >= 1: d.text((cx + 215, cy), "›", font=blk(80), fill=MUTE, anchor="mm")
    route(im, 3 + ease(t / 1.0), tg, 4)
    paving(im)
    return im

def thumb():
    TW, TH = 1280, 720
    im = platform(TW, TH, seed=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 40, 1250, 300), 18, fill=(52, 56, 62)); d.rounded_rectangle((40, 50, 1240, 290), 12, fill=BOARD)
    d.rounded_rectangle((60, 70, 300, 150), 10, fill=(20, 70, 160)); d.text((180, 110), "iPhone", font=blk(48), fill=WHITE, anchor="mm")
    img, _ = led(MSG, AMBER, rows=14, pitch=6)
    sc = min(1.0, 1150 / img.width)
    img = img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)
    im.paste(img, (640 - img.width // 2, 165), img)
    d.text((40, 420), "直し方", font=blk(150), fill=WHITE, anchor="lm")
    d.text((530, 430), "4つ", font=blk(170), fill=AMBER, anchor="lm")
    d.text((44, 560), "iOSアップデートが進まない時に", font=bld(54), fill=(220, 226, 232), anchor="lm")
    d.rectangle((0, 650, TW, TH), fill=YEL)
    for x in range(14, TW, 28):
        for y in (668, 690):
            d.ellipse((x - 6, y - 5, x + 6, y + 5), fill=(255, 220, 80), outline=(200, 160, 20))
    st = Image.new("RGBA", (330, 190), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, 326, 186), 36, fill=TEAL, outline=WHITE, width=8)
    sd.text((165, 95), "解決", font=blk(110), fill=WHITE, anchor="mm")
    st = st.rotate(-7, expand=True, resample=Image.BICUBIC); im.paste(st, (900, 360), st)
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    if len(sys.argv) > 1 and sys.argv[1] == "thumb": sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.45))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO_SAY, VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_airy, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
