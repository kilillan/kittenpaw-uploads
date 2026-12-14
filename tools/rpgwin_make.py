"""RPG command-window theme (Dragon Quest Monsters 4: online play will not connect). Japanese.
Usage: rpgwin_make.py
Look: a bright adventure field: sky-blue gradient, soft sun, three layers of rolling green hills, drifting clouds.
Over it sit classic JRPG style windows (deep navy, white double border, generic, no game art). Noto Sans CJK Black
for window text, gold for the cursor and ticks, red only for the symptom.
Layout: symptom window TOP-LEFT (always on screen, blinking mark); progress orbs TOP-RIGHT; a COMMAND MENU window on
the left listing the four fixes with a blinking gold cursor that hops down one row per fix (done rows get a tick);
the big MAIN window on the right shows the fix title and platform rows whose menu paths are TYPED letter by letter;
a MESSAGE window along the bottom types the 'why' line and ends with a bobbing arrow.
Light motion: slow pan over the hills, drifting clouds, cursor blink, typewriter text, bobbing arrow.
Music: light chiptune march (square lead, triangle bass).
"""
import sys, os, math
sys.path.insert(0, "/home/claude/tts")
import numpy as np
from PIL import Image, ImageDraw
from kp_common import *

NAME = "dqm4_tsushin_JA"
O = f"{B}/{NAME}"; os.makedirs(O, exist_ok=True)
def blk(s): return font(CJK + "NotoSansCJK-Black.ttc", s)
def bld(s): return font(CJK + "NotoSansCJK-Bold.ttc", s)
def med(s): return font(CJK + "NotoSansCJK-Medium.ttc", s)

W, H = 1920, 1080
NAVY = (14, 18, 46); WHITE = (248, 248, 252); GOLD = (255, 206, 84); RED = (255, 92, 92); DIM = (150, 160, 200)
SKY1 = (92, 172, 238); SKY2 = (196, 232, 250); MINT = (130, 230, 170)
SYMPTOM = "通信できない"
VOICE, SPEED = "jf_alpha", 1.22
STEPS = [
    dict(cmd="ソフトの更新", title="ソフトを最新にする",
         rows=[("Switch 2 / Switch", "HOMEでソフトを選ぶ › ＋ボタン › ソフトの更新 › インターネットで更新"),
               ("PS5", "ソフトを選ぶ › OPTIONSボタン › アップデートを確認"),
               ("Steam", "Steamを再起動 › ダウンロードに更新がないか確認")],
         why="オンラインで遊ぶには、ソフトが最新バージョンになっている必要があります。",
         say="ドラクエモンスターズフォーで、通信できない時。ひとつめ、ソフトを最新にします。スイッチはプラスボタンから、ソフトの更新。ピーエスファイブはオプションボタンから、アップデートを確認。古いバージョンのままでは、つながりません。"),
    dict(cmd="加入の確認", title="有料サービスの加入を確認",
         rows=[("加入が必要", "ランクマッチ・プライベートマッチ・共闘「みんなで」"),
               ("加入なしでOK", "共闘「ひとりで」・通信ショップ・他国マスター"),
               ("Steam版", "有料オンラインサービスへの加入は不要")],
         why="Switchは Nintendo Switch Online、PS5は PS Plus。加入したアカウントかも確認。",
         say="ふたつめ、有料サービスの加入を確認。ランクマッチ、プライベートマッチ、みんなで遊ぶ共闘には、ニンテンドースイッチオンラインか、プレイステーションプラスが必要です。スチーム版は、加入なしで遊べます。"),
    dict(cmd="接続テスト", title="本体の接続テストをする",
         rows=[("Switch 2 / Switch", "設定 › インターネット › 接続テスト"),
               ("PS5", "設定 › ネットワーク › 接続状況 › インターネット接続を診断"),
               ("エラーが出たら", "ルーターの電源を30秒抜いて、入れ直す")],
         why="ゲームではなく、家の回線や本体の接続が原因かどうかを切り分けられます。",
         say="みっつめ、本体の接続テスト。スイッチは、設定、インターネット、接続テスト。ピーエスファイブは、設定、ネットワーク、接続状況から診断します。エラーが出たら、ルーターの電源を、さんじゅうびょう抜いて、入れ直します。"),
    dict(cmd="モードをそろえる", title="ふたりのモードをそろえる",
         rows=[("対戦", "ふたりとも同じ「プライベートマッチ」を開く"),
               ("共闘", "「ひとりで」ではなく「みんなで」を選ぶ"),
               ("それでも", "ゲームを終了して、同じモードに入り直す")],
         why="片方が対戦、もう片方が共闘を開いていると、フレンドと合流できません。",
         say="よっつめ、フレンドと会えない時は、モードをそろえます。片方が対戦、片方が共闘だと、合流できません。共闘は、みんなで、を選びます。"),
]
OUT = dict(cmd="さいごに", title="まだ直らない時は",
           rows=[("時間をずらす", "混みやすい夜（20時〜24時）を避けて、もう一度"),
                 ("公式を確認", "スクウェア・エニックスのサポート情報、各機種の障害情報"),
                 ("コメント", "何番で直ったか、教えてください")],
           why="サーバーが混んでいるだけの時は、時間をおくとつながることがあります。",
           say="だめなら、夜の混む時間を避けて、もう一度。何番で直りましたか。コメントで教えてください。")

# ---------- field background ----------
rng = np.random.default_rng(1215)
BW, BH = 2112, 1188
def _field():
    im = Image.new("RGB", (BW, BH)); d = ImageDraw.Draw(im)
    for y in range(BH):
        t = min(1, y / (BH * 0.72)); d.line([(0, y), (BW, y)], fill=tuple(int(SKY1[i] + (SKY2[i] - SKY1[i]) * t) for i in range(3)))
    for r in range(260, 60, -8):
        a = (260 - r) / 200; c = tuple(int(SKY2[i] + (255 - SKY2[i]) * a * 0.9) for i in range(3))
        d.ellipse((1650 - r, 250 - r, 1650 + r, 250 + r), fill=c)
    for (base, amp, per, ph, col) in ((700, 70, 900, 0.3, (126, 200, 140)), (790, 60, 640, 1.9, (92, 178, 110)), (900, 46, 1100, 4.0, (62, 150, 84))):
        pts = [(x, base + amp * math.sin(x / per * 2 * math.pi + ph) + amp * 0.4 * math.sin(x / (per * 0.37) + ph * 2)) for x in range(0, BW + 8, 8)]
        d.polygon(pts + [(BW, BH), (0, BH)], fill=col)
    for _ in range(900):
        x, y = rng.uniform(0, BW), rng.uniform(930, BH); d.line([(x, y), (x + rng.uniform(-3, 3), y - rng.uniform(6, 16))], fill=(48, 128, 70), width=2)
    return im
BG = _field()
CLOUDS = [(rng.uniform(0, W + 400), rng.uniform(210, 520), rng.uniform(0.7, 1.5), rng.uniform(8, 22)) for _ in range(7)]

def clouds(d, tg):
    for (x0, y, s, sp) in CLOUDS:
        x = (x0 + tg * sp) % (W + 500) - 250
        for (ox, oy, r) in ((0, 0, 54), (60, -22, 66), (128, 0, 56), (64, 14, 60), (-48, 12, 40), (180, 12, 40)):
            d.ellipse((x + (ox - r) * s, y + (oy - r * 0.62) * s, x + (ox + r) * s, y + (oy + r * 0.62) * s), fill=(255, 255, 255))

def window(im, box, alpha=236):
    x0, y0, x1, y1 = box
    ov = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), 18, fill=NAVY + (alpha,), outline=WHITE + (255,), width=6)
    od.rounded_rectangle((12, 12, x1 - x0 - 13, y1 - y0 - 13), 10, outline=(255, 255, 255, 90), width=2)
    im.paste(ov, (x0, y0), ov)

def typed(text, p):
    n = int(len(text) * max(0.0, min(1.0, p)) + 0.0001); return text[:n]

def scene(spec, idx, last=False):
    def draw(t, dur, tg):
        f = tg / max(1e-6, STATE.get("total", 60))
        im = pan(BG, W, H, f, zoom=0.06, dx=0.9, dy=0.4); d = ImageDraw.Draw(im)
        clouds(d, tg)
        # --- symptom window (top-left) ---
        window(im, (60, 44, 930, 214)); d = ImageDraw.Draw(im)
        d.text((100, 84), "ドラクエモンスターズ4（DQM4）　オンライン対戦・共闘", font=bld(27), fill=DIM, anchor="lm")
        bl = 0.5 + 0.5 * math.sin(tg * 5.0)
        d.ellipse((100, 122, 156, 178), fill=tuple(int(120 + (RED[i] - 120) * bl) if i == 0 else int(RED[i] * (0.5 + 0.5 * bl)) for i in range(3)))
        d.text((128, 148), "！", font=blk(40), fill=WHITE, anchor="mm")
        d.text((180, 150), SYMPTOM, font=blk(72), fill=RED if not last else WHITE, anchor="lm")
        d.text((640, 158), "の直し方", font=blk(46), fill=WHITE, anchor="lm")
        # --- progress orbs (top-right) ---
        window(im, (1330, 44, 1860, 214)); d = ImageDraw.Draw(im)
        d.text((1372, 88), "なおしかた", font=bld(30), fill=DIM, anchor="lm")
        d.text((1818, 88), f"{min(idx + 1, 4)} / 4" if not last else "まとめ", font=blk(36), fill=GOLD, anchor="rm")
        for k in range(4):
            cx = 1404 + k * 128; done = k < idx or last
            cur = (k == idx and not last)
            r = 30 + (4 * math.sin(tg * 4) if cur else 0)
            d.ellipse((cx - r, 156 - r, cx + r, 156 + r), fill=GOLD if (done or cur) else (40, 48, 92), outline=WHITE, width=4)
            if done: check(d, cx + 2, 156, 28, 1.0, NAVY, 7)
            else: d.text((cx, 154), str(k + 1), font=blk(34), fill=NAVY if cur else DIM, anchor="mm")
            if k < 3: d.line([(cx + 38, 156), (cx + 90, 156)], fill=WHITE, width=4)
        # --- command menu (left) ---
        window(im, (60, 250, 620, 800)); d = ImageDraw.Draw(im)
        d.text((104, 302), "さくせん", font=bld(32), fill=DIM, anchor="lm")
        d.line([(100, 334), (580, 334)], fill=(255, 255, 255), width=2)
        cur_y_prev = 396 + max(0, idx - 1) * 104; cur_y_new = 396 + min(idx, 3) * 104
        cy = cur_y_prev + (cur_y_new - cur_y_prev) * back(t / 0.45) if (idx > 0 and not last) else cur_y_new
        for k, s in enumerate(STEPS):
            y = 396 + k * 104; done = k < idx or last; cur = (k == idx and not last)
            col = WHITE if cur else ((170, 178, 214) if done else (120, 130, 176))
            ff = fit(s["cmd"], blk, 46 if cur else 42, 340)
            d.text((176, y), s["cmd"], font=ff, fill=col, anchor="lm")
            if done: check(d, 548, y, 30, 1.0, MINT, 8)
        if not last and (math.sin(tg * 7) > -0.35):
            d.polygon([(110, cy - 22), (110, cy + 22), (150, cy)], fill=GOLD)
        # --- main window (right) ---
        window(im, (660, 250, 1860, 800)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((704, 290, 874, 370), 12, fill=GOLD)
        d.text((789, 329), f"その{idx + 1}" if not last else "＋", font=blk(46), fill=NAVY, anchor="mm")
        d.text((904, 330), spec["title"], font=fit(spec["title"], blk, 68, 910), fill=WHITE, anchor="lm")
        d.line([(704, 398), (1816, 398)], fill=WHITE, width=3)
        n = len(spec["rows"]); span = max(1.5, dur - 2.6)
        for k, (tag, path) in enumerate(spec["rows"]):
            t0 = 0.35 + k * span / n * 0.85
            if t < t0: continue
            y = 452 + k * 120
            tp = ease((t - t0) / 0.25)
            ft = fit(tag, blk, 32, 300)
            tw = int(tl(tag, ft)) + 44
            d.rounded_rectangle((704, y - 30, 704 + tw * tp, y + 30), 10, fill=(52, 70, 150), outline=WHITE, width=3)
            if tp > 0.8: d.text((704 + tw / 2, y - 1), tag, font=ft, fill=WHITE, anchor="mm")
            fp = fit(path, bld, 40, 1090)
            shown = typed(path, (t - t0 - 0.2) / max(0.6, min(1.6, len(path) * 0.045)))
            d.text((716, y + 60), shown, font=fp, fill=GOLD if k == 0 and not last else WHITE, anchor="lm")
            if 0 < len(shown) < len(path):
                cxp = 716 + tl(shown, fp); d.rectangle((cxp + 4, y + 42, cxp + 22, y + 80), fill=WHITE)
        # --- message window (bottom) ---
        window(im, (60, 836, 1860, 1036)); d = ImageDraw.Draw(im)
        d.text((104, 884), "なぜ？" if not last else "ヒント", font=blk(34), fill=GOLD, anchor="lm")
        fw, lines = wrap(spec["why"], bld, 42, 1560, lines=2, cjk=True)
        full = "\n".join(lines); shown = typed(full, (t - 1.2) / 2.2)
        for j, ln in enumerate(shown.split("\n")):
            d.text((250, 902 + j * 62 if len(lines) > 1 else 936), ln, font=fw, fill=WHITE, anchor="lm")
        if len(shown) == len(full):
            by = 1004 + 5 * math.sin(tg * 6)
            d.polygon([(1790, by - 12), (1826, by - 12), (1808, by + 10)], fill=GOLD)
        return im
    return draw

def bed_chip(tt):
    # light chiptune march: square lead, triangle bass, soft noise hat
    beat = 0.25
    mel = (523.25, 0, 659.25, 783.99, 659.25, 0, 587.33, 0, 698.46, 0, 587.33, 493.88, 523.25, 0, 392.0, 0,
           440.0, 0, 523.25, 659.25, 587.33, 0, 493.88, 0, 523.25, 587.33, 659.25, 587.33, 523.25, 0, 0, 0)
    idx = (tt // beat).astype(int) % len(mel); on = tt % beat
    f = np.array(mel)[idx]
    lead = np.sign(np.sin(2 * np.pi * f * tt)) * (f > 0) * np.exp(-on * 5) * 0.35
    bassn = (130.81, 130.81, 174.61, 196.0, 110.0, 146.83, 196.0, 130.81)
    bi = (tt // (beat * 4)).astype(int) % len(bassn); bon = tt % (beat * 2)
    fb = np.array(bassn)[bi]
    tri = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * fb * tt)) * np.exp(-bon * 3)
    noise = np.random.default_rng(5).normal(0, 1, len(tt)) * np.exp(-((tt + beat) % (beat * 2)) * 60) * 0.12
    return lead + tri * 0.8 + noise

if __name__ == "__main__":
    segs = []
    for i, s in enumerate(STEPS):
        segs.append(seg(say(s["say"], VOICE, SPEED, "JA"), 0.05 if i == 0 else 0.2, 0.25))
    segs.append(seg(say(OUT["say"], VOICE, SPEED, "JA"), 0.25, 1.0))
    drawers = [scene(s, i) for i, s in enumerate(STEPS)] + [scene(OUT, 4, last=True)]
    out, tot, marks = render(O, NAME, W, H, segs, drawers, bed_chip, -31)
    print(out, round(tot, 1), [f"{int(x // 60)}:{int(x % 60):02d}" for x in marks])
