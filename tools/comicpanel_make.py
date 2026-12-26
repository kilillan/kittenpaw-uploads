"""Comic panel / arcade fight-night theme (MARVEL Tokon: Fighting Souls on PC: error 0xc0000142 on launch). Japanese.
Usage: comicpanel_make.py [frames]
Look: a printed comic page under arcade lights: crimson paper with drifting black halftone dots, white speed lines
that turn slowly behind everything, thick black ink borders. Crimson, ink black, comic yellow for the thing to act
on, white panels, one cyan accent only for 'done'. Anton for the code and numerals, Noto Sans CJK Black for Japanese.
No logos, characters, heroes or game art.
Layout: TOP a four-segment round gauge that fills as fixes finish. Under it a slanted black banner with the fix number
and title that SLAMS in from the left. MIDDLE three comic panels side by side, one instruction each, that SLAM in one
after another (scale overshoot); the key panel is yellow and shakes a little. BOTTOM LEFT the reason strip.
BOTTOM RIGHT a jagged burst with the exact error code for the whole video (it pulses).
Motion: drifting halftone, turning speed lines, panel slams, shaking key panel, pulsing burst, filling gauge.
Music: fast arcade pulse: square bass in eighth notes, kick on the beat, a short noise hat off the beat.
"""
import sys, os, math, re
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "marvel_tokon_0xc0000142_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def bk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bd(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def an(s): return font(GF + "/anton/Anton-Regular.ttf", s)
CRIM = (196, 22, 40); CRIM2 = (120, 8, 26); INK = (16, 14, 18); YEL = (255, 222, 40); WHITE = (255, 255, 255)
CYAN = (70, 214, 255); PAPER = (252, 248, 236)
W, H = 1920, 1080
CODE = "0xc0000142"
VOICE, SPEED = "jf_alpha", 1.22
STEPS = [
    dict(short="更新", title="ゲームを最新版に更新", key=1,
         rows=["Steamを完全に終了して開き直す", "ライブラリ › MARVEL Tōkon › アップデート", "12月14日の更新で公式に修正済み"],
         why="理由：起動時の0xc0000142は、12月14日のアップデートで修正されたと告知されています。",
         say="マーベルトウコンが、エラー、ゼロエックスシー、ゼロ四つ、イチヨンニで起動しない時は、まずゲームを更新します。"
             "このエラーは、十二月十四日のアップデートで公式に修正されました。スチームを開き直して、更新を入れてください。"),
    dict(short="整合性", title="ゲームファイルの整合性を確認", key=2,
         rows=["ライブラリでゲームを右クリック › プロパティ", "インストール済みファイル", "ゲームファイルの整合性を確認"],
         why="理由：壊れたファイルや足りないファイルだけを、自動で入れ直してくれます。",
         say="まだ出るなら、ゲームを右クリックして、プロパティ、インストール済みファイル、ゲームファイルの整合性を確認。"
             "壊れたファイルだけが入れ直されます。"),
    dict(short="SDK", title="PlayStation PC SDKを入れ直す", key=2,
         rows=["設定 › アプリ › インストールされているアプリ › PlayStation PC SDK をアンインストール",
               "ゲームフォルダ › Binaries › Win64 › Prerequisites › PSPCRUNTIME", "中のインストーラーを管理者として実行"],
         why="注意：これはユーザー報告の方法で、効果には個人差があります。",
         say="三つ目は、プレイステーション、ピーシー、エスディーケーの入れ直しです。ウィンドウズの設定からアンインストールして、"
             "ゲームフォルダの中のインストーラーを、管理者として実行します。効果には個人差があります。"),
    dict(short="C++修復", title="Visual C++ を修復する", key=2,
         rows=["設定 › アプリ › インストールされているアプリ", "Microsoft Visual C++ 2015-2022 Redistributable", "… › 変更 › 修復 › PCを再起動"],
         why="理由：0xc0000142は、起動に必要な部品を読み込めなかった時に出るエラーです。",
         say="最後に、インストールされているアプリで、ビジュアル、シープラスプラスを選び、変更、修復。終わったらパソコンを再起動します。"),
]
OUTRO = dict(say="何番で直ったか、コメントで教えてください。")

def paper():
    yy = np.linspace(0, 1, H + 80)[:, None, None]; xx = np.linspace(0, 1, W + 120)[None, :, None]
    a = np.array(CRIM, np.float32) * (1 - 0.55 * yy) + np.array(CRIM2, np.float32) * 0.55 * yy
    a = a * (0.8 + 0.2 * (1 - np.abs(xx - 0.5) * 2) ** 1.0) + np.zeros((H + 80, W + 120, 3), np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
BG = paper()

def backdrop(tg):
    f = min(1.0, tg / max(1.0, STATE.get("total", 60)))
    im = pan(BG, W, H, f, zoom=0.04, dx=0.4, dy=0.2)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # turning speed lines from a point low on the right
    cx, cy = 1500, 760
    for k in range(40):
        a0 = tg * 0.05 + k * 2 * math.pi / 40; a1 = a0 + 0.035 + 0.02 * math.sin(k * 1.7)
        r0, r1 = 300 + 60 * math.sin(k * 2.3), 2400
        d.polygon([(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                   (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1))], fill=(255, 255, 255, 22))
    # halftone dots, drifting diagonally, bigger toward the lower left
    sp = 44; ox = (tg * 14) % sp; oy = (tg * 9) % sp
    for gy in range(-1, H // sp + 2):
        for gx in range(-1, W // sp + 2):
            x = gx * sp + ox + (sp / 2 if gy % 2 else 0); y = gy * sp + oy
            u = (1 - x / W) * 0.55 + (y / H) * 0.6
            r = 13 * max(0.0, u - 0.25)
            if r > 1.2: d.ellipse((x - r, y - r, x + r, y + r), fill=(12, 6, 10, 120))
    im.paste(ov, (0, 0), ov)
    return im

def gauge(d, i, t, D, final=False):
    x0, x1, y0, y1 = 60, 1860, 40, 96
    d.text((x0, y0 - 2), "", font=bd(10), fill=WHITE)
    seg_w = (x1 - x0 - 3 * 14) / 4
    for k in range(4):
        sx = x0 + k * (seg_w + 14)
        d.polygon([(sx + 22, y0), (sx + seg_w, y0), (sx + seg_w - 22, y1), (sx, y1)], fill=INK)
        fr = 1.0 if (k < i or final) else (min(1.0, t / D) if k == i else 0.0)
        if fr > 0:
            ex = sx + 8 + (seg_w - 16) * fr
            col = CYAN if (k < i or final) else YEL
            d.polygon([(sx + 26, y0 + 7), (ex + 14, y0 + 7), (ex - 6, y1 - 7), (sx + 8, y1 - 7)], fill=col)
        lab = f"{k + 1}  {STEPS[k]['short']}"
        d.text((sx + seg_w / 2, (y0 + y1) / 2 - 2), lab, font=bk(30), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=INK)

def burst(im, tg, ok=False):
    d = ImageDraw.Draw(im)
    cx, cy = 1560, 938; g = 0.5 + 0.5 * math.sin(tg * 3.4)
    pts = []; n = 26
    for k in range(n * 2):
        a = k * math.pi / n + 0.04 * math.sin(tg * 1.3)
        rx = (330 if k % 2 == 0 else 268) * (1 + 0.025 * g); ry = (132 if k % 2 == 0 else 100) * (1 + 0.025 * g)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    d.polygon([(x + 9, y + 10) for x, y in pts], fill=INK)
    d.polygon(pts, fill=YEL if not ok else CYAN, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=7)
    if ok:
        d.text((cx, cy - 4), "起動OK？", font=bk(84), fill=INK, anchor="mm")
    else:
        d.text((cx, cy - 74), "起動エラー", font=bk(32), fill=CRIM, anchor="mm")
        d.text((cx, cy + 18), CODE, font=an(100), fill=INK, anchor="mm")

def toks(text): return re.findall(r"[A-Za-z0-9+\-.:ōŌ]+|[ァ-ヶー]+|\s|.", text)
def cwrap(text, ff, size, maxw, lines):
    while True:
        f = ff(size); out = [""]
        for w in toks(text):
            if tl(out[-1] + w, f) <= maxw: out[-1] += w
            else: out.append(w.strip())
        out = [o.strip() for o in out if o.strip()]
        if len(out) <= lines or size <= 24: return f, out
        size -= 2

PW, PH = 576, 388
_pc = {}
def panel_img(i, k):
    if (i, k) in _pc: return _pc[(i, k)]
    s = STEPS[i]; key = k == s["key"]
    im = Image.new("RGBA", (PW + 40, PH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sk = 26
    quad = [(20 + sk, 20), (20 + PW, 20), (20 + PW - sk, 20 + PH), (20, 20 + PH)]
    d.polygon([(x + 12, y + 14) for x, y in quad], fill=INK + (255,))
    d.polygon(quad, fill=(YEL if key else PAPER) + (255,))
    d.line(quad + [quad[0]], fill=INK + (255,), width=9, joint="curve")
    d.polygon([(20 + sk, 20), (20 + sk + 92, 20), (20 + sk + 76, 96), (20 + sk - 6, 96)], fill=INK + (255,))
    d.text((20 + sk + 42, 56), "ABC"[k], font=an(54), fill=(YEL if not key else WHITE) + (255,), anchor="mm")
    f, ls = cwrap(s["rows"][k], bk, 46, PW - 110, 5)
    lh = int(f.size * 1.32); y0 = 20 + PH / 2 + 34 - lh * (len(ls) - 1) / 2
    for j, ln in enumerate(ls):
        d.text((20 + PW / 2, y0 + j * lh), ln, font=f, fill=INK + (255,), anchor="mm")
    _pc[(i, k)] = im
    return im

def banner(im, i, s, t, first):
    q = 1.0 if first else back(min(1.0, t / 0.38))
    lay = Image.new("RGBA", (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(40 + 14, 36), (1880 + 14, 20), (1848 + 14, 206), (8 + 14, 222)], fill=(60, 4, 14, 255))
    d.polygon([(40, 22), (1880, 6), (1848, 192), (8, 208)], fill=INK + (255,))
    d.polygon([(40, 22), (330, 19), (298, 205), (8, 208)], fill=YEL + (255,))
    d.text((170, 108), f"FIX {i + 1}", font=an(120), fill=INK + (255,), anchor="mm")
    d.text((380, 104), s["title"], font=fit(s["title"], bk, 98, 1400), fill=WHITE + (255,), anchor="lm")
    x = int(-W * (1 - q))
    im.paste(lay, (x, 118), lay)

def step_draw(i, s, t, D, tg):
    first = i == 0
    im = backdrop(tg).convert("RGBA"); d = ImageDraw.Draw(im)
    gauge(d, i, t, D)
    banner(im, i, s, t, first)
    for k in range(3):
        st = -9 if first else 0.55 + k * min(1.9, D * 0.16)
        p = (t - st) / 0.34
        if p <= 0: continue
        sc = 1.0 if p >= 1 else 1.0 + 0.75 * (1 - back(p))
        pim = panel_img(i, k)
        cx = 60 + PW / 2 + k * (PW + 36); cy = 380 + PH / 2
        if k == s["key"] and p >= 1:
            cx += 5 * math.sin(tg * 9.0); cy += 4 * math.sin(tg * 7.3 + 1)
            sc = 1.0 + 0.025 * math.sin(tg * 4.2)
        if abs(sc - 1) > 0.003:
            pim = pim.resize((int(pim.width * sc), int(pim.height * sc)), Image.BILINEAR)
        if p < 1:
            a = pim.getchannel("A").point(lambda v, m=min(1.0, p * 2.2): int(v * m)); pim = pim.copy(); pim.putalpha(a)
        im.alpha_composite(pim, (int(cx - pim.width / 2), int(cy - pim.height / 2)))
    d = ImageDraw.Draw(im)
    ws = 0.9 if first else max(0.55 + 3 * min(1.9, D * 0.16), D * 0.5)
    p = ease((t - ws) / 0.5)
    if p > 0:
        x0, y0, x1, y1 = 60, 846, 1180, 1030
        off = int(40 * (1 - p))
        d.polygon([(x0 + 18, y0 + off), (x1, y0 + off), (x1 - 18, y1 + off), (x0, y1 + off)], fill=INK + (int(235 * p),))
        f, ls = cwrap(s["why"], bd, 40, x1 - x0 - 90, 3)
        lh = int(f.size * 1.36); yy = (y0 + y1) / 2 + off - lh * (len(ls) - 1) / 2
        for j, ln in enumerate(ls):
            d.text((x0 + 48, yy + j * lh), ln, font=f, fill=WHITE + (int(255 * p),), anchor="lm")
    burst(im, tg)
    return im.convert("RGB")

def outro_draw(t, D, tg):
    im = backdrop(tg).convert("RGBA"); d = ImageDraw.Draw(im)
    gauge(d, 4, t, D, final=True)
    q = back(min(1.0, t / 0.4))
    lay = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(90, 30), (1830, 0), (1790, 520), (50, 550)], fill=INK + (255,))
    ld.text((960, 190), "何番で直りましたか？", font=bk(150), fill=YEL + (255,), anchor="mm")
    ld.text((960, 380), "番号をコメントで教えてください", font=bk(84), fill=WHITE + (255,), anchor="mm")
    im.paste(lay, (int(-W * (1 - q)), 200), lay)
    burst(im, tg, ok=t > 0.6)
    return im.convert("RGB")

def bed_arcade(tt):
    beat = 60 / 148; e = beat / 2
    roots = np.array((82.41, 82.41, 98.0, 73.42))[(tt // (beat * 4)).astype(int) % 4]
    ph = tt % e; oct_ = np.where((tt // e).astype(int) % 4 == 3, 2.0, 1.0)
    sq = np.sign(np.sin(2 * np.pi * roots * oct_ * tt)) * np.exp(-ph * 9) * 0.32
    sq += np.sin(2 * np.pi * roots * tt) * 0.3 * np.exp(-ph * 5)
    kp = tt % beat; kick = np.sin(2 * np.pi * (46 + 90 * np.exp(-kp * 34)) * kp) * np.exp(-kp * 9) * 0.7
    rng = np.random.default_rng(3); nz = rng.uniform(-1, 1, len(tt))
    hp = (tt + e) % beat; hat = nz * np.exp(-hp * 60) * 0.12
    lead_n = np.array((659.3, 0, 587.3, 659.3, 0, 784.0, 659.3, 0))[(tt // e).astype(int) % 8]
    lead = np.sign(np.sin(2 * np.pi * lead_n * tt)) * np.exp(-ph * 14) * 0.07 * (lead_n > 0)
    return sq + kick + hat + lead

def thumb(path):
    STATE["total"] = 60
    im = backdrop(7.0).convert("RGBA").resize((1280, 720)); d = ImageDraw.Draw(im)
    d.polygon([(30, 60), (1250, 40), (1230, 330), (10, 350)], fill=INK)
    d.text((640, 195), CODE, font=an(250), fill=YEL, anchor="mm")
    d.polygon([(60, 400), (760, 390), (740, 560), (40, 570)], fill=YEL); d.text((400, 478), "直し方4つ", font=bk(110), fill=INK, anchor="mm")
    d.text((60, 640), "MARVEL Tōkon  PC版 起動エラー", font=bk(50), fill=WHITE, anchor="lm")
    im.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        STATE["total"] = 60
        for nm, im in (("a", step_draw(0, STEPS[0], 0.0, 15, 0.0)), ("b", step_draw(1, STEPS[1], 0.75, 15, 19.0)),
                       ("c", step_draw(2, STEPS[2], 12.5, 16, 40.0)), ("d", step_draw(3, STEPS[3], 9.9, 13, 46.0)), ("e", outro_draw(2.5, 4, 60.0))):
            im.convert("RGB").save(f"{O}/test_{nm}.jpg", quality=85)
        sys.exit()
    parts, drawers = [], []
    for i, s in enumerate(STEPS):
        parts.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.3, 0.5))
        drawers.append(lambda t, D, tg, i=i, s=s: step_draw(i, s, t, D, tg))
    parts.append(seg(say(OUTRO["say"], VOICE, SPEED, "JA"), 0.25, 1.6)); drawers.append(outro_draw)
    out, tot, marks = render(O, NAME, W, H, parts, drawers, bed_arcade, -31)
    print("long", round(tot, 1), [f"{int(x//60)}:{int(x%60):02d}" for x in marks])
