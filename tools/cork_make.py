"""Corkboard sticky-note theme (Windows 11 Wi-Fi won't connect / missing). Japanese.
Usage: cork_make.py
Look: warm cork texture, pastel sticky notes with push pins, red marker circles, kraft-paper tag; Noto Sans CJK.
Layout: four sticky notes. The CURRENT fix's note is pinned large in the center-left (it zooms out of a small note on the right
rail with a slight rotation), the menu path is written on it line by line (fade + slide), and the key line gets a red marker
circle that draws itself. Notes already done get a green check stamp on the right rail. Symptom = red rubber stamp TOP-RIGHT
with a Wi-Fi icon whose bars fill as the fixes progress. Light motion: notes sway gently, slow zoom.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "win11_wifi_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)

CORK = (196, 150, 98); INK = (38, 34, 40); RED = (214, 46, 46); GREEN = (40, 150, 80)
NOTES = [(255, 236, 120), (170, 226, 255), (255, 190, 210), (190, 240, 170)]

SYM = "Wi-Fiにつながらない"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="機内モードとWi-Fiを確認", card="機内モードと|Wi-Fiを確認", lines=["Windowsキー + A", "機内モードをオフ", "Wi-Fiをオンにする"], key=1,
         why="キーボードの機内モードキーで、気づかずオンになっていることも",
         say="ウィンドウズ・イレブンでワイファイにつながらない時は、まずウィンドウズキーとエーで、機内モードがオフ、ワイファイがオンになっているか確認します。"),
    dict(title="ルーターとパソコンを再起動", card="ルーターと|パソコンを|再起動", lines=["ルーターの電源を抜く", "30秒待ってからさし直す", "パソコンを再起動"], key=1,
         why="ルーターが熱や長時間の動作で、不安定になっていることがあります",
         say="次は、ルーターの電源を抜いて、三十秒待ってからさし直します。そのあと、パソコンも再起動しましょう。"),
    dict(title="ネットワークをリセット", card="ネットワークを|リセット", lines=["設定 › ネットワークとインターネット", "ネットワークの詳細設定", "ネットワークのリセット › 今すぐリセット"], key=2,
         why="ネットワークの設定をまとめて初期状態に戻します",
         say="それでもだめなら、ネットワークのリセット。設定、ネットワークとインターネット、ネットワークの詳細設定から、今すぐリセットを選びます。終わったら、ワイファイのパスワードを入れ直してください。"),
    dict(title="Wi-Fiドライバーを入れ直す", card="Wi-Fiドライバー|を入れ直す", lines=["スタートを右クリック › デバイスマネージャー", "ネットワーク アダプター", "ドライバーの更新、またはアンインストールして再起動"], key=2,
         why="再起動すると、Windowsがドライバーを自動で入れ直します",
         say="最後は、ドライバー。スタートを右クリックして、デバイスマネージャー、ネットワークアダプターから、ワイファイのドライバーを更新します。直らなければ、アンインストールして再起動です。"),
]
OUTRO = dict(tip="スマホのテザリングでつながるか試すと、原因がルーターかパソコンか分かります",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def cork(W, H, seed=6):
    rng = np.random.default_rng(seed)
    base = np.array(CORK, np.float32)
    n1 = rng.normal(0, 1, (H // 4 + 1, W // 4 + 1)).astype(np.float32)
    n1 = np.kron(n1, np.ones((4, 4), np.float32))[:H, :W]
    n2 = rng.normal(0, 1, (H, W)).astype(np.float32)
    arr = base[None, None, :] + (n1 * 14 + n2 * 8)[..., None] * np.array([1, 0.85, 0.6])
    speck = rng.random((H, W)) > 0.985
    arr[speck] *= 0.65
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = ((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2
    arr *= (1 - r * 0.7)[..., None]
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(110, 74, 40), width=24)
    return im
BG = cork(int(W * 1.06), int(H * 1.06))

def note(size, col, rot):
    w, h = size
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((34, 40, w + 34, h + 40), fill=(40, 20, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, w + 24, h + 24), fill=col + (255,))
    d.rectangle((24, 24, w + 24, 24 + h * 0.12), fill=tuple(max(0, c - 18) for c in col) + (255,))
    return im, d

def pin(d, x, y, col=(220, 40, 40)):
    d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=col); d.ellipse((x - 8, y - 12, x + 2, y - 2), fill=(255, 200, 200))

def big_note(im, i, s, t, D, tg, first):
    p = 1 if first else ease(t / 0.6)
    w, h = 1080, 700
    sc = 0.3 + 0.7 * p
    nim, d = note((w, h), NOTES[i], 0)
    d.text((84, 110), f"対処法 {i + 1}", font=bld(40), fill=(120, 90, 60), anchor="lm")
    d.text((84, 190), s["title"], font=fit(s["title"], blk, 72, w - 100), fill=INK, anchor="lm")
    t0 = -10 if first else 0.8
    for k, ln in enumerate(s["lines"]):
        q = ease((t - t0 - k * 0.6) / 0.4)
        if q <= 0: continue
        y = 330 + k * 120
        f = fit(ln, bld, 50, w - 160)
        col = tuple(int(INK[j] * q + NOTES[i][j] * (1 - q)) for j in range(3))
        d.text((110 + int(40 * (1 - q)), y), "・" + ln, font=f, fill=col, anchor="lm")
        if k == s["key"]:
            cp = ease((t - t0 - len(s["lines"]) * 0.6) / 0.7) if not first else min(1, t / 0.7)
            if cp > 0:
                tw = tl("・" + ln, f)
                bb = (90, y - 50, 130 + tw + 20, y + 50)
                d.arc(bb, 200, 200 + 360 * cp, fill=RED, width=8)
    pin(d, w / 2 + 24, 40)
    rot = 1.5 * math.sin(tg * 0.8) - 2 * (1 - p)
    nim = nim.rotate(rot, expand=True, resample=Image.BICUBIC)
    nim = nim.resize((int(nim.width * sc), int(nim.height * sc)), Image.BICUBIC)
    cx = int(80 + (1 - p) * 1300 + nim.width * 0)
    cy = int(220 + (1 - p) * 300)
    im.paste(nim, (cx, cy), nim)

def rail(im, cur, tg, done_all=False):
    for k in range(4):
        if k == cur and not done_all: continue
        nim, d = note((300, 170), NOTES[k], 0)
        d.text((70, 105), f"{k + 1}", font=blk(80), fill=INK, anchor="lm")
        d.text((130, 108), "対処法", font=bld(30), fill=(120, 90, 60), anchor="lm")
        pin(d, 174, 36, (60, 110, 200))
        if k < cur or done_all:
            d.ellipse((230, 90, 300, 160), outline=GREEN, width=6); check(d, 265, 125, 36, 1.0, GREEN, 6)
        r = (-3 + 2 * k) + 0.8 * math.sin(tg * 0.9 + k)
        nim = nim.rotate(r, expand=True, resample=Image.BICUBIC)
        im.paste(nim, (1500, 250 + k * 190), nim)

def wifi_icon(d, cx, cy, n, col, dim):
    for k in range(3):
        r = 30 + k * 30
        d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=col if k < n else dim, width=12)
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=col if n > 0 else dim)

def stamp(im, tg, n, ok=False):
    s = Image.new("RGBA", (520, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    col = GREEN if ok else RED
    d.rounded_rectangle((6, 6, 514, 164), 20, outline=col, width=8)
    wifi_icon(d, 90, 120, n, col, (200, 150, 140))
    d.text((170, 90), "つながった！" if ok else SYM, font=fit(SYM, blk, 44, 330), fill=col, anchor="lm")
    s = s.rotate(-5 + 1.0 * math.sin(tg * 2), expand=True, resample=Image.BICUBIC)
    im.paste(s, (1370, 30), s)

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    tag = Image.new("RGBA", (1240, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    d.polygon([(0, 55), (40, 0), (1240, 0), (1240, 110), (40, 110)], fill=(222, 196, 150, 255))
    d.ellipse((22, 45, 42, 65), fill=CORK)
    d.text((70, 55), "ポイント：" + txt, font=fit("ポイント：" + txt, bld, 36, 1140), fill=INK, anchor="lm")
    x = 80 - int(1300 * (1 - p))
    im.paste(tag, (x, 950), tag)

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.1).convert("RGBA")
    first = i == 0
    rail(im, i, tg)
    stamp(im, tg, i)
    big_note(im, i, s, t, D, tg, first)
    why(im, s["why"], t, max(0.6 if first else 1.4, D * 0.55))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.04, dx=0.1, dy=0.1).convert("RGBA")
    d = ImageDraw.Draw(im)
    for k in range(4):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        nim, nd = note((380, 380), NOTES[k], 0)
        nd.text((60, 120), f"{k + 1}", font=blk(110), fill=INK, anchor="lm")
        lines = STEPS[k]["card"].split("|"); f = blk(40)
        for j, ln in enumerate(lines): nd.text((60, 250 + j * 54), ln, font=f, fill=INK, anchor="lm")
        pin(nd, 214, 36)
        nim = nim.rotate(-4 + 3 * k, expand=True, resample=Image.BICUBIC)
        im.paste(nim, (80 + k * 450, 260 + int(60 * (1 - p))), nim)
    stamp(im, tg, 3, ok=t > 0.8)
    why(im, OUTRO["tip"], t, 1.3)
    return im

def thumb():
    TW, TH = 1280, 720
    im = cork(TW, TH, seed=9).convert("RGBA")
    nim, d = note((760, 500), NOTES[0], 0)
    d.text((70, 170), "Windows 11", font=blk(70), fill=(60, 90, 160), anchor="lm")
    d.text((70, 300), "Wi-Fiに", font=blk(120), fill=INK, anchor="lm")
    d.text((70, 440), "つながらない", font=blk(110), fill=RED, anchor="lm")
    pin(d, 404, 40)
    nim = nim.rotate(-3, expand=True, resample=Image.BICUBIC); im.paste(nim, (20, 40), nim)
    n2, d2 = note((380, 300), NOTES[3], 0)
    wifi_icon(d2, 210, 210, 1, RED, (170, 160, 150))
    d2.text((60, 270), "4つの直し方", font=blk(52), fill=INK, anchor="lm")
    pin(d2, 214, 36, (60, 110, 200))
    n2 = n2.rotate(5, expand=True, resample=Image.BICUBIC); im.paste(n2, (840, 300), n2)
    im.convert("RGB").save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_soft(tt):
    notes = (261.63, 329.63, 392.0, 493.88, 440.0, 392.0, 329.63, 293.66)
    st = 0.5; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx]
    k = (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * f * 3 * tt)) * np.exp(-on * 4) * 0.35
    pad = np.sin(2 * np.pi * np.array((130.81, 110.0, 146.83, 98.0))[(tt // 4.0).astype(int) % 4] * tt) * 0.3
    return k + pad

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_soft, -32)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
