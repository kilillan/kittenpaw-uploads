"""Night-sky star path theme (アズールプロミリア PC版: エラーコード4551・黒い画面で起動しない). Japanese.
Usage: starpath_make.py [frames|voice]
Look: a deep indigo night sky for a fantasy open-world RPG about star spirits. Teal and rose aurora bands drift
slowly, about 170 stars twinkle, a shooting star crosses now and then. Noto Serif CJK for titles (storybook feel),
Noto Sans CJK for the menu words. Amber ONLY for the error code, star gold ONLY for the thing to press, mint for done.
No logos, characters or game art: only sky, stars and glass panels drawn by code.
Layout: CENTRE STAGE menu path drawn as a constellation: each menu item is a star on a zigzag line and its label is
typed out letter by letter; the key star flares gold and its label grows. TOP LEFT a hexagon badge keeps the error code
on screen for the whole video with the on-screen message next to it. RIGHT a tall glass panel carries the reason.
BOTTOM four stars joined by a line are the progress: finished fixes turn mint, the current one pulses.
Motion: drifting aurora, twinkling stars, shooting star, line drawn between stars, typewriter labels, flaring key star,
a big outlined numeral that slides in.
Music: dreamy celesta arpeggio in A major pentatonic over a slow warm pad with a soft low pulse. No drums.
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kp_common import *

NAME = "azur_promilia_pc_4551_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def sk(s): return font(CJK + "NotoSerifCJK-Black.ttc", s)
def sb(s): return font(CJK + "NotoSerifCJK-Bold.ttc", s)
def jb(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def jm(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)
def jk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)

W, H = 1920, 1080
WHITE = (244, 246, 255); MIST = (170, 180, 226); AMBER = (255, 176, 56); GOLD = (255, 224, 120); MINT = (120, 236, 196)
GLASS = (30, 34, 84); ROSE = (255, 140, 190)
VOICE, SPEED = "jf_alpha", 1.3

STEPS = [
    dict(short="ランチャー再起動", title="ランチャーを閉じて更新", key=2,
         rows=["Yostar公式ランチャーを完全に終了", "もう一度ランチャーを開く", "最新バージョンに更新"],
         why="黒い画面はバージョン1.0.2で直ったという報告があります",
         say="アズプロのピーシー版で、エラーコード、ヨンゴーゴーイチが出て起動しない時は、まずランチャーを完全に終了して、開き直し、最新バージョンに更新します。"
             "黒い画面は、バージョン、イッテンゼロテンニで直った、という報告があります。"),
    dict(short="ファイル検証", title="PCを再起動してファイル検証", key=1,
         rows=["パソコンを再起動", "ランチャーで「ファイル検証」", "エラーが出たら再ダウンロード", "空き容量は120GB以上"],
         why="こわれたファイルや足りないファイルを入れ直せます",
         say="二つ目。パソコンを再起動してから、ランチャーで、ファイル検証を実行します。エラーが出たら、再ダウンロードしてください。"
             "空き容量は、ひゃくにじゅうギガ以上が目安です。"),
    dict(short="スマートアプリ コントロール", title="スマート アプリ コントロールをオフ", key=3,
         rows=["設定 › プライバシーとセキュリティ", "Windows セキュリティを開く", "アプリとブラウザー コントロール", "スマート アプリ コントロールの設定 › オフ"],
         why="Windows 11の保護機能がゲームのファイルを止めていることがあります。PC全体の保護が弱くなる点に注意",
         say="それでも、ヨンゴーゴーイチが出るなら、ウィンドウズイレブンの、スマートアプリコントロールが、ゲームのファイルを止めている可能性があります。"
             "ウィンドウズセキュリティの、アプリとブラウザーコントロールから、スマートアプリコントロールの設定を開き、オフにします。"
             "パソコン全体の保護は弱くなります。"),
    dict(short="半角英数のユーザー", title="半角英数のユーザーで起動", key=1,
         rows=["設定 › アカウント › 他のユーザー", "半角英数字の名前でユーザーを追加", "そのユーザーでサインインして起動"],
         why="ユーザー名が日本語だと読み込みに失敗することがあります",
         say="黒い画面のまま動かない時は、半角英数字の名前で、新しいウィンドウズユーザーを作り、そこから起動します。"
             "ユーザー名が日本語だと、読み込みに失敗することがあるためです。"),
]
OUTRO = "どれも、プレイヤーの報告にもとづく対処です。何番で直ったか、コメントで教えてください。"

rng = np.random.default_rng(4551)
def _base():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array((10, 12, 44), float); b = np.array((46, 30, 92), float)
    arr = a + (b - a) * y ** 1.4 + np.zeros((H, W, 3)) + rng.normal(0, 1.0, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))
BASE = _base()
def _band(col, w, h, a):
    im = Image.new("RGBA", (w, h), col + (0,)); ImageDraw.Draw(im).ellipse((w * 0.1, h * 0.3, w * 0.9, h * 0.7), fill=col + (a,))
    return im.filter(ImageFilter.GaussianBlur(h * 0.16))
BANDS = [(_band((60, 220, 200), 1500, 520, 70), 520, 250, 0.0), (_band((255, 120, 190), 1300, 460, 55), 1450, 520, 2.1), (_band((120, 140, 255), 1400, 500, 60), 800, 900, 4.0)]
STARS = [(rng.integers(0, W), rng.integers(0, H), rng.uniform(1.0, 3.2), rng.uniform(0, 6.28), rng.uniform(0.8, 2.6)) for _ in range(170)]

def backdrop(tg):
    im = BASE.copy()
    for bl, cx, cy, ph in BANDS:
        x = cx + 170 * math.sin(tg * 0.09 + ph); y = cy + 70 * math.cos(tg * 0.07 + ph * 1.3)
        im.paste(bl, (int(x - bl.width / 2), int(y - bl.height / 2)), bl)
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, ph, sp in STARS:
        a = int(70 + 170 * (0.5 + 0.5 * math.sin(tg * sp + ph)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 240, 255, a))
    s = (tg % 9.0) / 1.1
    if s < 1:
        x = 1900 - 900 * s; y = 90 + 330 * s
        for k in range(14):
            d.ellipse((x + k * 11 - 3, y - k * 4 - 3, x + k * 11 + 3, y - k * 4 + 3), fill=(255, 255, 255, int(220 * (1 - k / 14) * math.sin(math.pi * s))))
    return im, d

def glass(d, box, r=26, a=170, outline=(120, 132, 220), ow=3):
    d.rounded_rectangle(box, r, fill=GLASS + (a,), outline=outline + (min(255, a + 60),), width=ow)

def star(d, cx, cy, r, col, a=255):
    pts = []
    for k in range(8):
        ang = -math.pi / 2 + k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.36
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (a,))

# ---------- persistent error badge ----------
def badge(d, tg, idx, final=False):
    cx, cy, r = 190, 150, 118
    pts = [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    d.polygon(pts, fill=(54, 34, 20, 230)); d.line(pts + [pts[0]], fill=AMBER + (255,), width=6)
    d.text((cx, cy - 58), "エラーコード", font=jb(26), fill=AMBER, anchor="mm")
    d.text((cx, cy + 8), "4551", font=jk(82), fill=AMBER, anchor="mm")
    d.text((cx, cy + 66), "起動しない", font=jb(26), fill=WHITE, anchor="mm")
    d.text((340, 112), "アズプロ PC版（Windows）", font=sb(46), fill=WHITE, anchor="lm")
    d.text((340, 176), "unityplayer.dll ロードにエラーが発生しました ／ 黒い画面", font=jm(32), fill=MIST, anchor="lm")
    lab = "対処 4つ" if final else f"対処 {idx + 1} / 4"
    d.text((W - 80, 112), lab, font=sk(56), fill=MINT if final else GOLD, anchor="rm")
    d.text((W - 80, 176), "プレイヤー報告の対処（公式発表ではありません）", font=jm(26), fill=MIST, anchor="rm")

# ---------- bottom constellation progress ----------
def progress(d, idx, t, D, tg, final=False):
    xs = [250 + k * 473 for k in range(4)]; y = 1000
    for k in range(3):
        done = final or k < idx
        d.line((xs[k] + 30, y, xs[k + 1] - 30, y), fill=(MINT if done else (90, 100, 170)) + (255,), width=4)
        if k == idx and not final:
            p = min(1, t / D); d.line((xs[k] + 30, y, xs[k] + 30 + (xs[k + 1] - xs[k] - 60) * p, y), fill=GOLD + (255,), width=4)
    for k, s in enumerate(STEPS):
        done = final or k < idx; cur = k == idx and not final
        r = 24 + (6 * (0.5 + 0.5 * math.sin(tg * 4)) if cur else 0)
        star(d, xs[k], y, r, MINT if done else (GOLD if cur else (110, 120, 190)))
        d.text((xs[k], y - 46), f"{k + 1} {s['short']}", font=jb(25), fill=WHITE if (cur or done) else MIST, anchor="mm")

# ---------- centre: constellation menu path ----------
PX0, PX1 = 110, 1290
def step_drawer(i):
    s = STEPS[i]; n = len(s["rows"])
    def draw(t, D, tg):
        first = i == 0
        im, d = backdrop(tg)
        badge(d, tg, i); progress(d, i, t, D, tg)
        # numeral + title
        p = 1.0 if first else ease(t / 0.5)
        d.text((PX0 - int(120 * (1 - p)), 352), str(i + 1), font=sk(150), fill=None, anchor="lm", stroke_width=4, stroke_fill=GOLD + (int(255 * p),))
        q = 1.0 if first else ease((t - 0.15) / 0.45)
        d.text((PX0 + 130, 352 + int(24 * (1 - q))), s["title"], font=fit(s["title"], sk, 78, PX1 - PX0 - 140), fill=WHITE + (int(255 * q),), anchor="lm")
        # path
        span0 = 0.0 if first else 0.55; span1 = D * 0.6; gap = min(118, 440 / n); y0 = 470
        pos = [(PX0 + 50 + (70 if k % 2 else 0), y0 + k * gap + gap / 2) for k in range(n)]
        for k, c in enumerate(s["rows"]):
            tk = span0 + (span1 - span0) * k / n
            q = 1.0 if (first and k == 0) else ease((t - tk) / 0.35)
            if q <= 0: continue
            x, y = pos[k]; a = int(255 * q); key = k == s["key"]
            if k > 0:
                px, py = pos[k - 1]
                d.line((px, py, px + (x - px) * q, py + (y - py) * q), fill=(150, 165, 255, 200), width=4)
            kq = ease((t - tk - 0.5) / 0.45) if key else 0
            g = (0.5 + 0.5 * math.sin(tg * 3.8)) * kq
            if kq > 0:
                for rr, al in ((54, 40), (40, 70)):
                    d.ellipse((x - rr - 8 * g, y - rr - 8 * g, x + rr + 8 * g, y + rr + 8 * g), fill=GOLD + (int(al * kq),))
            star(d, x, y, 22 + 12 * kq + 4 * g, GOLD if kq > 0.3 else WHITE, a)
            nchar = len(c) if (first and k == 0) else int(max(0, t - tk) * 34)
            txt = c[:nchar]
            fsz = 50 + int(8 * kq); f = fit(c, jk if key else jb, fsz, PX1 - x - 70)
            if kq > 0:
                wbox = tl(c, f) + 56
                d.rounded_rectangle((x + 44, y - 44, x + 44 + wbox, y + 44), 22, fill=(70, 56, 20, int(200 * kq)), outline=GOLD + (int(255 * kq),), width=3)
            d.text((x + 72, y - 3), txt, font=f, fill=(GOLD if kq > 0.3 else WHITE) + (a,), anchor="lm")
        # reason panel (right)
        q = ease((t - D * 0.55) / 0.6)
        if q > 0:
            a = int(255 * q); x0 = 1350 + int(50 * (1 - q)); x1 = W - 80 + int(50 * (1 - q))
            f, lines = wrap(s["why"], jm, 40, x1 - x0 - 80, 9, cjk=True)
            glass(d, (x0, 300, x1, 446 + len(lines) * 60 + 10), a=int(175 * q))
            star(d, x0 + 56, 362, 20, MINT, a)
            d.text((x0 + 92, 360), "なぜ直る？", font=sb(40), fill=MINT + (a,), anchor="lm")
            for j, ln in enumerate(lines):
                d.text((x0 + 40, 446 + j * 60), ln, font=f, fill=WHITE + (a,), anchor="lm")
        return im
    return draw

def outro(t, D, tg):
    im, d = backdrop(tg); badge(d, tg, 4, True); progress(d, 4, t, D, tg, True)
    d.text((W / 2, 340), "何番で直りましたか？", font=sk(96), fill=WHITE, anchor="mm")
    hot = int(t / 0.8) % 4
    for k, s in enumerate(STEPS):
        q = back(min(1, max(0, (t - 0.15 - k * 0.12) / 0.4)))
        if q <= 0: continue
        cx = 300 + k * 440; cy = 580 + int(40 * (1 - q)); on = k == hot
        glass(d, (cx - 200, cy - 130, cx + 200, cy + 130), a=210, outline=GOLD if on else (120, 132, 220), ow=6 if on else 3)
        d.text((cx, cy - 40), str(k + 1), font=sk(110), fill=GOLD if on else WHITE, anchor="mm")
        d.text((cx, cy + 70), s["short"], font=fit(s["short"], jb, 34, 360), fill=WHITE, anchor="mm")
    d.text((W / 2, 800), "公式発表ではなく、プレイヤーの報告にもとづく対処です", font=jm(36), fill=MIST, anchor="mm")
    d.text((W / 2, 880), "コメントで教えてください", font=sb(50), fill=MINT, anchor="mm")
    return im

def bed_celesta(tt):
    scale = np.array((440.0, 493.88, 554.37, 659.25, 739.99, 880.0))
    pat = np.array((0, 2, 3, 5, 4, 3, 2, 1, 0, 3, 2, 4, 5, 3, 1, 2))
    st = 0.36; k = (tt // st).astype(int) % 16; on = tt % st
    f = scale[pat[k]]
    cel = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.0 * tt) * np.exp(-on * 18)) * np.exp(-on * 5.5) * np.minimum(1, on / 0.004)
    roots = np.array((110.0, 92.5, 82.41, 98.0))[(tt // 5.76).astype(int) % 4]
    pad = (np.sin(2 * np.pi * roots * tt) + 0.6 * np.sin(2 * np.pi * roots * 1.5 * tt) + 0.4 * np.sin(2 * np.pi * roots * 2 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 5.76))
    return cel * 0.5 + pad * 0.28

def thumb(path):
    im, d = backdrop(3.0)
    d.text((90, 150), "アズプロ PC版", font=sk(120), fill=WHITE, anchor="lm")
    d.text((90, 470), "4551", font=jk(420), fill=AMBER, anchor="lm")
    d.text((90, 800), "起動しない時の直し方4つ", font=sk(130), fill=GOLD, anchor="lm")
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    thumb(f"{O}/{NAME}_pil_thumb.jpg")
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for nm_, fn, t, D in (("a", step_drawer(0), 0.0, 20), ("a2", step_drawer(0), 7.0, 20), ("b", step_drawer(0), 18.0, 20), ("c", step_drawer(1), 12.0, 14),
                              ("d", step_drawer(2), 18.0, 20), ("e", step_drawer(3), 1.0, 12), ("e2", step_drawer(3), 11.0, 12), ("f", outro, 3.0, 8)):
            fn(t, D, t + 11).convert("RGB").save(f"{O}/test_{nm_}.jpg", quality=85)
        sys.exit()
    segs = [seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.3) for i, s in enumerate(STEPS)]
    segs.append(seg(say(OUTRO, VOICE, SPEED, "JA"), 0.2, 1.1))
    print("segments", [round(len(a) / SR, 1) for a in segs], round(sum(len(a) for a in segs) / SR, 1))
    if len(sys.argv) > 1 and sys.argv[1] == "voice": sys.exit()
    out, tot, marks = render(O, NAME, W, H, segs, [step_drawer(i) for i in range(4)] + [outro], bed_celesta, -30)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks], [round(x, 2) for x in marks])
