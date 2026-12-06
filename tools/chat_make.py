"""Pastel chat-bubble theme (LINE notifications not arriving). Japanese.
Usage: chat_make.py
Look: peach-to-lavender pastel gradient with floating soft round bubbles, deep plum ink, coral accents (deliberately NOT the
app's brand colour, no logos). Layout: a generic phone lock screen on the RIGHT (bell with a slash + 'つうちが来ない' = the symptom,
always visible) that receives sliding notification banners in the outro. LEFT = a chat thread: each step arrives as a chat
message, first a '...' typing indicator bubble, then the message pops in (overshoot); the key step bubble is coral.
Fix title sits as a header pill at the top-left. Light motion: bubbles float, typing dots bounce, phone gently tilts.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "line_notify_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

PEACH = (255, 222, 206); LAV = (222, 210, 255); PLUM = (70, 40, 90); CORAL = (255, 110, 100); WHITE = (255, 255, 255); DIM = (150, 130, 160)

SYM = "LINEの通知が来ない"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="LINEアプリの通知をオン", msgs=["ホーム › 設定（歯車）› 通知", "「通知」をオンにする", "トークごとの通知オフも確認"], key=1, card="LINEの|通知をオン",
         why="LINE側でオフだと、スマホの設定に関係なく届きません",
         say="ラインの通知が来ない時は、まずアプリの中の設定から。ホーム、設定、通知で、通知がオンになっているか確認します。トークごとの通知オフにも注意です。"),
    dict(title="スマホの通知設定を確認", msgs=["iPhone：設定 › 通知 › LINE", "「通知を許可」をオン", "Android：設定 › アプリ › LINE › 通知"], key=1, card="スマホの|通知設定",
         why="スマホ側で止めていると、LINEは通知を出せません",
         say="次は、スマホ本体の設定。アイフォンなら、設定、通知、ラインで、通知を許可をオン。アンドロイドは、設定、アプリ、ラインの通知です。"),
    dict(title="集中モードと省電力をオフ", msgs=["集中モード・おやすみモードをオフ", "低電力モード・省電力をオフ", "Androidはバッテリーの最適化から外す"], key=0, card="集中モード|省電力をオフ",
         why="通知を止めたり、アプリを眠らせたりする機能です",
         say="それでも来なければ、集中モードやおやすみモード、省電力の設定を確認。通知を止めたり、アプリを眠らせたりしてしまいます。"),
    dict(title="アプリを更新して再起動", msgs=["App Store・Google PlayでLINEを更新", "スマホのOSも最新に", "スマホを再起動"], key=2, card="更新して|再起動",
         why="古いバージョンの不具合が、更新で直ることがあります",
         say="最後に、ラインとスマホを最新にして、再起動します。古いバージョンの不具合が、これで直ることがあります。"),
]
OUTRO = dict(tip="一度LINEを開いて、通知が届くか自分で試すと安心です",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def pastel(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (xx / W * 0.6 + yy / H * 0.4)[..., None]
    arr = np.array(PEACH, np.float32) * (1 - t) + np.array(LAV, np.float32) * t
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
BG = pastel(W, H)
rng = np.random.default_rng(5)
FLOAT = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 90), rng.uniform(0, 6)) for _ in range(14)]

def floaters(im, tg):
    d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, ph) in FLOAT:
        yy = (y - tg * 25 * (r / 60)) % (H + 200) - 100
        xx = x + 20 * math.sin(tg * 0.5 + ph)
        d.rounded_rectangle((xx - r, yy - r * 0.7, xx + r, yy + r * 0.7), int(r * 0.6), fill=(255, 255, 255, 60))

def phone(im, tg, ok, t):
    ph = Image.new("RGBA", (520, 980), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((20, 20, 500, 960), 70, fill=PLUM)
    d.rounded_rectangle((36, 36, 484, 944), 58, fill=(46, 30, 66))
    d.rounded_rectangle((200, 56, 320, 90), 17, fill=(20, 10, 30))
    d.text((260, 200), "12:00", font=blk(110), fill=WHITE, anchor="mm")
    d.text((260, 290), "12月 金曜日", font=med(32), fill=(210, 200, 230), anchor="mm")
    if not ok:
        cx, cy = 260, 560
        d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(70, 50, 96))
        d.pieslice((cx - 50, cy - 60, cx + 50, cy + 40), 180, 360, fill=WHITE)
        d.rectangle((cx - 50, cy - 10, cx + 50, cy + 30), fill=WHITE)
        d.rectangle((cx - 62, cy + 30, cx + 62, cy + 44), fill=WHITE)
        d.ellipse((cx - 14, cy + 48, cx + 14, cy + 70), fill=WHITE)
        d.line([(cx - 80, cy - 80), (cx + 80, cy + 80)], fill=CORAL, width=14)
        d.text((260, 740), SYM, font=fit(SYM, blk, 44, 420), fill=WHITE, anchor="mm")
        d.text((260, 800), "通知 0件", font=bld(34), fill=(200, 180, 220), anchor="mm")
    else:
        for k in range(3):
            q = ease((t - 0.6 - k * 0.4) / 0.4)
            if q <= 0: continue
            y = 400 + k * 150
            x = 60 + int(300 * (1 - q))
            d.rounded_rectangle((x, y, x + 400, y + 120), 28, fill=(255, 255, 255, 235))
            d.rounded_rectangle((x + 20, y + 25, x + 90, y + 95), 18, fill=CORAL)
            d.text((x + 110, y + 40), "新着メッセージ", font=bld(30), fill=PLUM, anchor="lm")
            d.text((x + 110, y + 82), "通知が届きました", font=med(26), fill=DIM, anchor="lm")
    rot = 2 * math.sin(tg * 0.7)
    ph = ph.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(ph, (1360, 40), ph)

def header(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else back(t / 0.5)
    f = blk(64); w = tl(s["title"], f) + 230
    x0 = 60 - int(400 * (1 - min(1, p)))
    d.rounded_rectangle((x0, 50, x0 + w, 170), 60, fill=PLUM)
    d.ellipse((x0 + 20, 62, x0 + 116, 158), fill=CORAL)
    d.text((x0 + 68, 110), str(i + 1), font=blk(60), fill=WHITE, anchor="mm")
    d.text((x0 + 140, 110), s["title"], font=f, fill=WHITE, anchor="lm")

def typing(d, x, y, t):
    d.rounded_rectangle((x, y, x + 150, y + 80), 40, fill=WHITE)
    for k in range(3):
        b = 8 * max(0, math.sin(t * 9 - k * 0.8))
        d.ellipse((x + 30 + k * 35 - 9, y + 40 - 9 - b, x + 30 + k * 35 + 9, y + 40 + 9 - b), fill=DIM)

def thread(im, s, t, first):
    d = ImageDraw.Draw(im)
    t0 = -10 if first else 0.6; per = 0.9
    y = 230
    n = len(s["msgs"])
    for k, m in enumerate(s["msgs"]):
        st = t0 + k * per
        if t < st: break
        iskey = k == s["key"]
        if t < st + 0.45 and not first:
            typing(d, 120, y, t)
            break
        q = (t - st - (0 if first else 0.45)) / 0.3
        sc = back(min(1, q)) if q < 1 else 1
        f = fit(m, bld, 50, 1080)
        w = tl(m, f) + 90; h = 120
        bub = Image.new("RGBA", (int(w) + 40, h + 40), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
        col = CORAL if iskey and t > t0 + n * per else WHITE
        bd.rounded_rectangle((20, 20, w + 20, h + 20), 56, fill=col)
        bd.polygon([(30, h - 10), (6, h + 34), (70, h + 8)], fill=col)
        bd.text((65, 20 + h / 2), m, font=f, fill=WHITE if col == CORAL else PLUM, anchor="lm")
        if sc != 1:
            bub = bub.resize((max(1, int(bub.width * sc)), max(1, int(bub.height * sc))), Image.BICUBIC)
        im.paste(bub, (100, int(y + (h + 40) * (1 - sc) / 2)), bub)
        d = ImageDraw.Draw(im)
        y += 165

def why(im, txt, t, start, pre="なぜ？ "):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    s = pre + txt
    f = fit(s, bld, 36, 1160)
    d.rounded_rectangle((60, 900, 60 + (tl(s, f) + 70) * p, 990), 45, fill=PLUM)
    if p > 0.7: d.text((95, 945), s, font=f, fill=WHITE, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = BG.copy()
    floaters(im, tg)
    first = i == 0
    phone(im, tg, False, t)
    header(im, i, s, t, first)
    thread(im, s, t, first)
    why(im, s["why"], t, max(0.6 if first else 1.8, D * 0.62))
    return im

def outro_draw(t, D, tg):
    im = BG.copy()
    floaters(im, tg)
    phone(im, tg, True, t)
    d = ImageDraw.Draw(im)
    d.text((80, 120), "この順番でチェック", font=blk(72), fill=PLUM, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        x = 70 + (k % 2) * 620; y = 240 + (k // 2) * 320 + int(30 * (1 - p))
        d.rounded_rectangle((x, y, x + 580, y + 280), 50, fill=WHITE)
        d.ellipse((x + 30, y + 30, x + 120, y + 120), fill=CORAL); check(d, x + 75, y + 75, 40, ease((t - 0.5 - k * 0.3) / 0.4), WHITE, 8)
        for j, ln in enumerate(s["card"].split("|")):
            d.text((x + 150, y + 75 + j * 70), ln, font=blk(50), fill=PLUM, anchor="lm")
    why(im, OUTRO["tip"], t, 1.4, pre="ひとこと：")
    return im

def thumb():
    TW, TH = 1280, 720
    im = pastel(TW, TH); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 300, 110), 35, fill=PLUM); d.text((175, 75), "LINE", font=blk(48), fill=WHITE, anchor="mm")
    d.text((50, 230), "通知が", font=blk(150), fill=PLUM, anchor="lm")
    d.text((50, 400), "来ない", font=blk(170), fill=CORAL, anchor="lm")
    d.rounded_rectangle((50, 520, 640, 610), 45, fill=WHITE); d.text((345, 565), "4つの設定を確認", font=blk(54), fill=PLUM, anchor="mm")
    d.text((50, 670), "iPhone・Android対応", font=bld(40), fill=PLUM, anchor="lm")
    cx, cy = 1010, 330
    d.ellipse((cx - 200, cy - 200, cx + 200, cy + 200), fill=WHITE)
    d.pieslice((cx - 90, cy - 110, cx + 90, cy + 70), 180, 360, fill=PLUM)
    d.rectangle((cx - 90, cy - 20, cx + 90, cy + 50), fill=PLUM)
    d.rectangle((cx - 110, cy + 50, cx + 110, cy + 76), fill=PLUM)
    d.ellipse((cx - 26, cy + 84, cx + 26, cy + 124), fill=PLUM)
    d.line([(cx - 150, cy - 150), (cx + 150, cy + 150)], fill=CORAL, width=26)
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_airy, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
