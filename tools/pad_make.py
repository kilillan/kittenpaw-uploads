"""Teal-and-cream sticker theme (PS5 controller won't connect / respond). Japanese.
Usage: pad_make.py
Look: deep teal background with a soft dot halftone and drifting rounded 'sticker' shapes, cream + mustard + coral,
Noto SERIF CJK Black for headlines (a first for the channel), Noto Sans for body.
Layout: big generic gamepad illustration on the RIGHT (no brand shapes or logos); for each fix a magnifier circle ZOOMS onto
the part that matters (USB port, cable, back reset hole with a pin poking in, wireless waves). Left = cream card with the fix
title and a numbered 'route' of menu items that drop in one by one (bounce). Symptom ribbon at the BOTTOM-CENTER.
Light motion: gamepad floats, magnifier pulses, sticker shapes drift.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "ps5_controller_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def ser(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

TEAL = (14, 62, 72); TEAL2 = (22, 86, 98); CREAM = (255, 244, 224); MUST = (255, 201, 60); CORAL = (255, 112, 100)
INK = (20, 40, 48); DIM = (120, 140, 140); PADC = (238, 240, 244); PADD = (40, 46, 56)

SYM = "PS5コントローラーが接続できない・反応しない"
VOICE, SPEED = "jf_alpha", 1.05
STEPS = [
    dict(title="USBケーブルで|つないでPSボタン", rows=["付属のUSBケーブルで本体とつなぐ", "コントローラーのPSボタンを押す", "ランプが点灯すれば接続完了"], key=1, spot="usb",
         why="ケーブル接続で、ペアリングを登録し直せます",
         say="まずは、ユーエスビーケーブルでピーエスファイブとつないで、ピーエスボタンを押します。これだけで、ペアリングが登録し直されます。"),
    dict(title="ケーブルと|USB端子を変える", rows=["データ通信できるケーブルを使う", "本体の別のUSB端子に差す", "端子のホコリを取る"], key=0, spot="cable",
         why="充電専用ケーブルでは、データが通りません",
         say="反応しないときは、ケーブルを疑います。充電専用のケーブルでは、ペアリングができません。付属のケーブルか、データ通信対応のものを使い、別の端子にも差してみましょう。"),
    dict(title="背面の|リセットボタンを押す", rows=["PS5の電源を切る", "背面の小さな穴（L2ボタンの近く）", "細いピンで約5秒押す", "USBでつないでPSボタン"], key=2, spot="reset",
         why="コントローラーの設定だけを初期状態に戻します",
         say="それでもだめなら、コントローラーのリセット。本体の電源を切り、背面の、エルツーボタンの近くにある小さな穴を、細いピンで約五秒押します。そのあと、ケーブルでつないでピーエスボタンです。"),
    dict(title="コントローラーの|ソフトを更新", rows=["設定", "アクセサリー", "コントローラー（一般）", "ワイヤレスコントローラーのデバイスソフトウェア"], key=3, spot="wave",
         why="接続の不具合が、更新で直ることがあります",
         say="最後に、コントローラー側のソフトも最新に。設定、アクセサリー、コントローラー一般から、デバイスソフトウェアを更新します。"),
]
HOOK = "ピーエスファイブのコントローラーがつながらない時。ひとつめ。"
OUTRO = dict(tip="リセットしても直らなければ、別の本体やPCで試して故障か確認",
             say="何番で直ったか、コメントで教えてください。")

W, H = 1920, 1080

def teal_bg(W, H, seed=7):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .7) / W) ** 2 + ((yy - H * .45) / H) ** 2)
    arr = np.zeros((H, W, 3), np.float32) + np.array(TEAL, np.float32)
    arr += (np.exp(-r * 3) * 30)[..., None] * np.array([0.3, 1.0, 1.0])
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 28):
        for x in range((y // 28 % 2) * 14, W, 28):
            rr = 2.2 + 1.6 * (x / W)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 14))
    return im
BG = teal_bg(int(W * 1.08), int(H * 1.08))
rng = np.random.default_rng(3)
STK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.uniform(0, 6.28), k % 3) for k in range(9)]

def stickers(im, tg):
    d = ImageDraw.Draw(im, "RGBA")
    cols = [(255, 201, 60, 34), (255, 112, 100, 30), (255, 244, 224, 22)]
    for (x, y, s, ph, c) in STK:
        xx = x + 30 * math.sin(tg * 0.3 + ph); yy = y + 20 * math.cos(tg * 0.25 + ph)
        d.rounded_rectangle((xx - s, yy - s * 0.6, xx + s, yy + s * 0.6), int(s * 0.5), fill=cols[c])

PC = (1370, 500)
def gamepad(im, tg, spot, t, back=False):
    d = ImageDraw.Draw(im)
    cx, cy = PC[0], PC[1] + 10 * math.sin(tg * 1.2)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((cx - 380, cy - 140, cx + 380, cy + 170), 150, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(26)); im.paste(sh, (12, 30), sh); d = ImageDraw.Draw(im)
    # grips + body (generic)
    d.ellipse((cx - 400, cy - 60, cx - 140, cy + 300), fill=PADC)
    d.ellipse((cx + 140, cy - 60, cx + 400, cy + 300), fill=PADC)
    d.rounded_rectangle((cx - 360, cy - 150, cx + 360, cy + 140), 120, fill=PADC)
    # shoulder buttons
    d.rounded_rectangle((cx - 330, cy - 190, cx - 150, cy - 130), 30, fill=PADD)
    d.rounded_rectangle((cx + 150, cy - 190, cx + 330, cy - 130), 30, fill=PADD)
    d.text((cx - 240, cy - 160), "R2" if back else "L2", font=blk(30), fill=PADC, anchor="mm")
    d.text((cx + 240, cy - 160), "L2" if back else "R2", font=blk(30), fill=PADC, anchor="mm")
    if back:
        d.text((cx, cy - 40), "背面", font=ser(64), fill=PADD, anchor="mm")
        hx, hy = cx + 170, cy - 95
        d.ellipse((hx - 9, hy - 9, hx + 9, hy + 9), fill=PADD)
        return (hx, hy)
    # usb port
    d.rounded_rectangle((cx - 40, cy - 158, cx + 40, cy - 140), 6, fill=PADD)
    # dpad / face buttons / sticks
    for dx, dy in ((0, -40), (0, 40), (-40, 0), (40, 0)):
        d.rounded_rectangle((cx - 250 + dx - 18, cy - 30 + dy - 18, cx - 250 + dx + 18, cy - 30 + dy + 18), 6, fill=PADD)
    for dx, dy in ((0, -45), (0, 45), (-45, 0), (45, 0)):
        d.ellipse((cx + 250 + dx - 22, cy - 30 + dy - 22, cx + 250 + dx + 22, cy - 30 + dy + 22), fill=PADD)
    for sx in (-110, 110):
        d.ellipse((cx + sx - 50, cy + 30, cx + sx + 50, cy + 130), fill=PADD); d.ellipse((cx + sx - 30, cy + 50, cx + sx + 30, cy + 110), fill=(70, 78, 90))
    d.rounded_rectangle((cx - 120, cy - 120, cx + 120, cy - 10), 30, fill=(214, 218, 226))
    d.ellipse((cx - 22, cy + 60, cx + 22, cy + 104), fill=MUST if spot == "usb" and t > 1.0 and int(t * 3) % 2 else PADD)
    d.text((cx, cy + 82), "PS", font=blk(18), fill=PADC, anchor="mm")
    return None

def magnifier(im, tg, spot, t, D):
    d = ImageDraw.Draw(im)
    cx, cy = PC[0], PC[1] + 10 * math.sin(tg * 1.2)
    p = ease((t - 0.3) / 0.6) if spot != "usb" else 1.0
    if p <= 0: return
    pulse = 1 + 0.03 * math.sin(t * 4)
    if spot in ("usb", "cable"):
        tx, ty = cx, cy - 150
        mx, my = cx - 330, cy - 280
    elif spot == "wave":
        tx, ty = cx, cy - 60
        mx, my = cx + 300, cy - 330
    else:
        return
    R = 120 * p * pulse
    d.line([(tx, ty), (mx, my)], fill=MUST, width=5)
    d.ellipse((mx - R - 8, my - R - 8, mx + R + 8, my + R + 8), fill=MUST)
    d.ellipse((mx - R, my - R, mx + R, my + R), fill=CREAM)
    if p > 0.7:
        if spot == "usb" or spot == "cable":
            # zoomed port + plug sliding in
            d.rounded_rectangle((mx - 70, my + 10, mx + 70, my + 50), 10, fill=PADD)
            q = ease((t - 1.0) / 0.8)
            py = my - 50 + 50 * q
            col = CORAL if spot == "cable" else (60, 66, 78)
            d.rounded_rectangle((mx - 46, py - 30, mx + 46, py + 30), 10, fill=col)
            d.rectangle((mx - 14, py - 70, mx + 14, py - 30), fill=col)
            if spot == "cable":
                d.rounded_rectangle((mx + R + 20, my - 28, mx + R + 280, my + 28), 28, fill=CORAL)
                d.text((mx + R + 150, my), "データ通信対応？", font=bld(30), fill=CREAM, anchor="mm")
        else:
            for k in range(3):
                rr = 30 + k * 28 + 8 * ((t * 2 + k * 0.3) % 1)
                d.arc((mx - rr, my - rr + 30, mx + rr, my + rr + 30), 220, 320, fill=TEAL2, width=8)
            d.ellipse((mx - 12, my + 18, mx + 12, my + 42), fill=TEAL2)
            d.text((mx, my + 80), "最新に更新", font=bld(26), fill=INK, anchor="mm")

def pin(im, hole, t):
    d = ImageDraw.Draw(im)
    hx, hy = hole
    q = ease((t - 0.8) / 0.8)
    L = 260
    ex, ey = hx + 200 - 190 * q, hy - 200 + 190 * q
    d.line([(ex, ey), (ex + L * 0.7, ey - L * 0.7)], fill=(180, 186, 196), width=10)
    d.ellipse((ex + L * 0.7 - 26, ey - L * 0.7 - 26, ex + L * 0.7 + 26, ey - L * 0.7 + 26), fill=CORAL)
    if q >= 1:
        secs = min(5, int((t - 1.6) / 0.6) + 1) if t > 1.6 else 0
        d.ellipse((hx - 120, hy - 260, hx + 20, hy - 120), fill=MUST)
        d.text((hx - 50, hy - 190), f"{secs}秒" if secs else "", font=blk(48), fill=INK, anchor="mm")
    pr = 16 + 6 * math.sin(t * 5)
    d.ellipse((hx - pr, hy - pr, hx + pr, hy + pr), outline=CORAL, width=5)

def card(im, i, s, t, first):
    d = ImageDraw.Draw(im)
    p = 1 if first else ease(t / 0.45)
    x0, y0, x1, y1 = 60, 60 - int(30 * (1 - p)), 860, 860
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 18, x1 + 10, y1 + 18), 40, fill=(0, 0, 0, 80))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=CREAM)
    d.ellipse((x0 + 40, y0 + 40, x0 + 160, y0 + 160), fill=CORAL)
    d.text((x0 + 100, y0 + 100), str(i + 1), font=ser(80), fill=CREAM, anchor="mm")
    d.text((x0 + 190, y0 + 70), "対処法", font=bld(32), fill=DIM, anchor="lm")
    lines = s["title"].split("|"); f = ser(min(fit(ln, ser, 64, x1 - x0 - 230).size for ln in lines))
    for k, ln in enumerate(lines):
        d.text((x0 + 190, y0 + 135 + k * 76), ln, font=f, fill=INK, anchor="lm")
    rows = s["rows"]; n = len(rows)
    ystart = y0 + 330; step_h = min(120, (y1 - 40 - ystart) / n)
    per = 0.45
    t0 = -10 if first else 0.6
    for k, r in enumerate(rows):
        q = (t - t0 - k * per) / 0.4
        if q <= 0: continue
        bq = back(q)
        y = ystart + k * step_h - 40 * (1 - min(1, bq))
        iskey = k == s["key"]
        kp = ease((t - t0 - n * per) / 0.4) if iskey else 0
        if kp > 0:
            d.rounded_rectangle((x0 + 30, y - 6, x1 - 30, y + step_h - 18), 24, fill=tuple(int(MUST[j] * kp + CREAM[j] * (1 - kp)) for j in range(3)))
        d.rounded_rectangle((x0 + 50, y + 10, x0 + 100, y + 60), 14, fill=TEAL)
        d.text((x0 + 75, y + 35), str(k + 1), font=blk(30), fill=CREAM, anchor="mm")
        d.text((x0 + 125, y + 35), r, font=fit(r, blk if iskey else bld, 40, x1 - x0 - 180), fill=INK, anchor="lm")
        if k < n - 1:
            d.line([(x0 + 75, y + 64), (x0 + 75, y + step_h + 6)], fill=TEAL2, width=4)

def ribbon(im, tg):
    d = ImageDraw.Draw(im)
    fz = fit(SYM, blk, 46, 840).size; w = tl(SYM, blk(fz)) + 100
    x0 = 1390 - w / 2; y0 = 930
    pr = 3 + 3 * (0.5 + 0.5 * math.sin(tg * 3))
    d.rounded_rectangle((x0 - pr, y0 - pr, x0 + w + pr, y0 + 100 + pr), 50, outline=CORAL, width=4)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 100), 46, fill=INK)
    d.text((x0 + w / 2, y0 + 50), SYM, font=blk(fz), fill=CREAM, anchor="mm")

def why(im, txt, t, start):
    p = ease((t - start) / 0.5)
    if p <= 0: return
    d = ImageDraw.Draw(im)
    x0, y0 = 60, 900 + int(30 * (1 - p))
    d.text((x0 + 10, y0 + 20), "なぜ効く？", font=ser(34), fill=MUST, anchor="lm")
    d.text((x0 + 10, y0 + 80), txt, font=fit(txt, bld, 36, 760), fill=CREAM, anchor="lm")

def step_draw(i, s, t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=-0.2, dy=0.1)
    stickers(im, tg)
    first = i == 0
    hole = gamepad(im, tg, s["spot"], t, back=s["spot"] == "reset")
    if hole: pin(im, hole, t)
    else: magnifier(im, tg, s["spot"], t, D)
    card(im, i, s, t, first)
    ribbon(im, tg)
    why(im, s["why"], t, max(0.4 if first else 1.2, D * 0.5))
    return im

def outro_draw(t, D, tg):
    im = pan(BG, W, H, tg / STATE["total"], zoom=0.05, dx=-0.2, dy=0.1)
    stickers(im, tg)
    gamepad(im, tg, "", t)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 60, 860, 860
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=CREAM)
    d.text((x0 + 50, y0 + 90), "この順番で試そう", font=ser(64), fill=INK, anchor="lm")
    for k, s in enumerate(STEPS):
        p = ease((t - 0.2 - k * 0.3) / 0.35)
        if p <= 0: continue
        y = y0 + 220 + k * 140 - int(30 * (1 - p))
        d.ellipse((x0 + 50, y, x0 + 130, y + 80), fill=CORAL)
        check(d, x0 + 90, y + 40, 36, ease((t - 0.5 - k * 0.3) / 0.4), CREAM, 8)
        d.text((x0 + 160, y + 40), s["title"].replace("|", ""), font=fit(s["title"].replace("|", ""), bld, 42, 620), fill=INK, anchor="lm")
    ribbon(im, tg)
    why(im, OUTRO["tip"], t, 1.4)
    return im

def thumb():
    TW, TH = 1280, 720
    im = teal_bg(TW, TH, seed=12)
    global PC
    old = PC; PC = (1090, 470)
    gamepad(im, 0, "", 0)
    PC = old
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 40, 330, 110), 35, fill=CORAL); d.text((190, 75), "PS5", font=blk(48), fill=CREAM, anchor="mm")
    d.text((50, 230), "コントローラーが", font=ser(78), fill=CREAM, anchor="lm")
    d.text((50, 360), "つながらない", font=ser(104), fill=MUST, anchor="lm")
    d.rounded_rectangle((50, 470, 640, 570), 50, fill=CREAM)
    d.text((345, 520), "リセット方法も解説", font=blk(56), fill=INK, anchor="mm")
    d.text((50, 650), "反応しない時の4つの直し方", font=bld(44), fill=CREAM, anchor="lm")
    im.save(f"{O}/{NAME}_thumb.jpg", quality=92)

def bed_chip(tt):
    notes = (523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.0, 698.46)
    st = 0.25; idx = (tt // st).astype(int) % len(notes); on = tt % st
    f = np.array(notes)[idx] / 2
    sq = np.sign(np.sin(2 * np.pi * f * tt)) * np.exp(-on * 10) * 0.25
    bass = np.sin(2 * np.pi * np.array((130.81, 146.83, 174.61, 130.81))[(tt // 2.0).astype(int) % 4] * tt) * 0.5
    return sq + bass

if __name__ == "__main__":
    thumb()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        txt = (HOOK + s["say"]) if i == 0 else s["say"]
        parts.append(seg(say(txt, VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.0)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_chip, -34)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
