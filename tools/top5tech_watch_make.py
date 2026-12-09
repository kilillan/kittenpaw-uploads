import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 Apple Watch tricks. "Trail map" theme: deep pine green with drifting topographic contour lines,
# signal orange + sand + glacier mint. Bitter slab headlines, Roboto body. Layout: wooden trail-sign countdown across
# the top, big generic smartwatch on a strap in the middle, menu path as waypoints joined by a dashed trail BELOW,
# altitude-style progress dots. Transition: diagonal mountain-ridge wipe. Music: kalimba plucks + soft hand drum.
# Count-down #5 -> #1. Voice am_michael.
B="/home/claude/tts"; O=f"{B}/top5_watch"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
def _find(d):
    fs=sorted(f for f in os.listdir(f"{GF}/{d}") if f.endswith(".ttf") and "italic" not in f.lower())
    return f"{GF}/{d}/{fs[0]}"
BIT=_find("bitter"); ROB=_find("roboto")
_fc={}
def _f(p,s,w):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        try:
            axes=f.get_variation_axes()
            vals=[]
            for a in axes:
                nm=a.get("name",b"")
                if nm in (b"Weight","Weight"): vals.append(w)
                else: vals.append(a["default"])
            f.set_variation_by_axes(vals)
        except Exception: pass
        _fc[k]=f
    return _fc[k]
def hd(s): return _f(BIT,s,850)
def bb(s): return _f(ROB,s,800)
def bm(s): return _f(ROB,s,500)
PINE=(16,58,50); PINE2=(28,82,68); LINE=(48,108,88); SAND=(244,232,204); ORANGE=(255,122,40); MINT=(150,232,200)
INK=(14,24,22); WHITE=(255,255,255); WOOD=(176,118,66); WOOD2=(142,92,50); BLK=(6,8,10); CARD=(38,40,44); GREY=(160,164,170); GREEN=(52,199,89); RED=(255,69,58); SKIN=(232,176,138); SKIN2=(204,148,112)

ITEMS=[
 dict(n=5,title="Feel the time",sub="No peeking needed",kind="taptic",
  path=["Settings","Clock","Taptic Time"],note="Then hold two fingers on the watch face",
  say="Five. Feel the time. In Settings, Clock, turn on Taptic Time. Then hold two fingers on the watch face."),
 dict(n=4,title="Palm = hush",sub="Silence an alert fast",kind="cover",
  path=["Settings","Gestures","Cover to Mute"],note="On by default. Cover for 3 seconds",
  say="Four. Noisy timer? Rest your palm on the screen for three seconds. It's on by default."),
 dict(n=3,title="Flash your iPhone",sub="Find it in the dark",kind="ping",
  path=["Side button","Control Center","Hold Ping iPhone"],note="Your iPhone makes a sound and flashes",
  say="Three. Lost phone in the dark? Press the side button, then hold Ping iPhone. It beeps and flashes."),
 dict(n=2,title="Flick it away",sub="Hands full? No problem",kind="flick",
  path=["Settings","Gestures","Wrist Flick"],note="Turn your wrist over and back",
  say="Two. Hands full? Turn your wrist over and back, and the alert is gone."),
 dict(n=1,title="Double tap",sub="Answer without the screen",kind="double",
  path=["Settings","Tap Gestures"],note="Pinch finger and thumb twice",
  say="Number one. Call coming in? Pinch finger and thumb twice to answer. Find it under Tap Gestures."),
]
HOOK_SAY="Five Apple Watch tricks. Number one answers a call without touching the screen."
OUT_SAY="Which one did you not know? Comment below."
URL="kittenpawtutorials.com/en/apple-watch-hidden-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.18,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.22,0.25))
segs.append(("outro",None,say(OUT_SAY),0.25,2.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); fx=np.zeros_like(v)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf): return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def kal(f,dur=0.9):
    x=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*f*x)+0.3*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*11)+0.2*np.sin(2*np.pi*f*2*x)*np.exp(-x*7))*np.exp(-x*5.5)*np.minimum(1,x/0.003)
def drum(f,dur=0.25):
    x=np.arange(int(dur*SR))/SR
    return np.sin(2*np.pi*(f*x+30*(1-np.exp(-x*30))/30))*np.exp(-x*18)
beat=60/104
PAT=[[293.66,440,587.33,440,659.25,440,587.33,440],[246.94,369.99,493.88,369.99,587.33,369.99,493.88,369.99],
     [196,293.66,392,493.88,587.33,493.88,392,293.66],[220,329.63,440,554.37,659.25,554.37,440,329.63]]
for bar in range(int(TOT/(beat*4))+1):
    t0=bar*beat*4
    for q,f in enumerate(PAT[bar%4]): add(mus,t0+q*beat/2,kal(f)*(0.42 if q%2==0 else 0.26))
    for q,f in ((0,85),(1.5,140),(2,85),(3,140),(3.5,140)): add(mus,t0+q*beat,drum(f)*(0.5 if f<100 else 0.22))
mus*=10**(-19/20)
for k,(st,en) in enumerate(bounds[1:],1):
    n=int(0.3*SR); x=np.arange(n)/SR
    nz=np.random.default_rng(k+7).standard_normal(n); nz=np.convolve(nz,np.ones(10)/10,"same")
    add(fx,max(0,st-0.08),nz*np.sin(np.pi*x/x[-1])**2*0.1)
    if segs[k][0]=="item":
        for off in (0.62,0.69): add(fx,st+(en-st)*off,kal(1567.98,0.25)*0.09)
env=np.minimum(1,np.minimum(tt/0.4,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.8; return 1+(c+1)*(x-1)**3+c*(x-1)**2
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

# topographic background: pre-rendered oversized sheet that drifts
def make_topo():
    w,h=W+240,H+240
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    field=np.zeros_like(xx)
    rng=np.random.default_rng(11)
    for _ in range(14):
        cx,cy=rng.uniform(0,w),rng.uniform(0,h); r=rng.uniform(170,420); a=rng.uniform(-1,1.4)
        field+=a*np.exp(-((xx-cx)**2+(yy-cy)**2)/(r*r))
    lv=field*9
    fr=np.abs(lv-np.round(lv))
    gy,gx=np.gradient(lv); g=np.sqrt(gx*gx+gy*gy)+1e-6
    m=np.clip(2.2-fr/g,0,1)[...,None]
    base=np.array(PINE,np.float32); line=np.array(LINE,np.float32)
    return Image.fromarray((base*(1-m)+line*m).astype(np.uint8))
TOPO=make_topo()
def bg(t):
    ox=int(120+110*math.sin(t*0.17)); oy=int(120+110*math.cos(t*0.13))
    return TOPO.crop((ox,oy,ox+W,oy+H))

def ridge_wipe(im,lt):
    if lt>=0.42: return im
    q=ease(lt/0.42); d=ImageDraw.Draw(im)
    peaks=[0,150,60,230,90,190,20,170,80,210,40]
    x_off=int(q*(W+900))
    for col,shift in ((ORANGE,0),(SAND,150)):
        pts=[(x_off-shift-p-(i*0),i*H/(len(peaks)-1)) for i,p in enumerate(peaks)]
        pts=[(x+ (H-y)*0.18,y) for x,y in pts]
        d.polygon(pts+[(W+900,H),(W+900,0)],fill=col)
    return im

def sign(im,n,title,sub,lt,t):
    s=Image.new("RGBA",(1040,340),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.polygon([(14,34),(940,22),(1022,170),(940,316),(14,304)],fill=(8,30,26,150))
    d.polygon([(8,20),(930,8),(1012,156),(930,300),(8,290)],fill=WOOD,outline=INK)
    for y in (80,150,225): d.line((30,y,930,y-6),fill=WOOD2,width=4)
    d.ellipse((34,66,244,276),fill=ORANGE,outline=INK,width=8)
    d.text((139,100),"NO.",font=bb(34),fill=INK,anchor="mm")
    d.text((139,188),str(n),font=hd(140),fill=INK,anchor="mm")
    d.text((282,118),title,font=fit(title,hd,92,650),fill=WHITE,anchor="lm",stroke_width=3,stroke_fill=INK)
    d.text((286,214),sub,font=fit(sub,bm,48,640),fill=SAND,anchor="lm",stroke_width=2,stroke_fill=INK)
    ox=int((1-back((lt-0.2)/0.45))*-1100)
    ang=0.7*math.sin(t*1.7)
    s=s.rotate(ang,resample=Image.BICUBIC)
    im.paste(s,(24+ox,50),s)

# ---------- watch ----------
WX,WY,WW,WH=230,520,620,730
SX0,SY0,SX1,SY1=WX+38,WY+42,WX+WW-38,WY+WH-42
CX=(SX0+SX1)//2; CY=(SY0+SY1)//2
def finger(d,x,y,t,r=38):
    q=(t*1.4)%1; rr=int(r+8+44*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=ORANGE,width=max(2,int(10*(1-q))))
    d.ellipse((x-r,y-r,x+r,y+r),outline=ORANGE,width=10)
def toggle(d,x,y,on):
    d.rounded_rectangle((x,y,x+104,y+60),30,fill=GREEN if on else (90,92,98))
    kx=x+74 if on else x+30
    d.ellipse((kx-25,y+5,kx+25,y+55),fill=WHITE)
def row(d,y,label,hi=False,tog=None,chev=False,check=False,h=116,t=0):
    d.rounded_rectangle((SX0+18,y,SX1-18,y+h),36,fill=CARD,outline=ORANGE if hi else None,width=int(7+2*math.sin(t*7)) if hi else 0)
    room=SX1-SX0-100-(130 if tog is not None else 50)
    d.text((SX0+46,y+h/2),label,font=fit(label,bb if hi else bm,44,room),fill=WHITE,anchor="lm")
    if tog is not None: toggle(d,SX1-142,y+h//2-30,tog)
    if chev: d.line([(SX1-70,y+h/2-18),(SX1-50,y+h/2),(SX1-70,y+h/2+18)],fill=GREY,width=7,joint="curve")
    if check: d.line([(SX1-88,y+h/2),(SX1-70,y+h/2+18),(SX1-42,y+h/2-20)],fill=GREEN,width=9,joint="curve")
def header(d,s):
    d.text((CX,SY0+62),s,font=fit(s,bb,48,SX1-SX0-80),fill=MINT,anchor="mm")
def settings_menu(d,hi_label,p,t,rows):
    header(d,"Settings")
    off=int((1-ease(p/0.16))*220)
    for k,l in enumerate(rows):
        row(d,SY0+130+k*132+off,l,hi=(l==hi_label),chev=True,t=t)
    if p>0.08: finger(d,SX1-130,SY0+130+rows.index(hi_label)*132+58+off,t)

def clockface(d,t):
    d.text((CX,CY-60),"10:09",font=hd(150),fill=WHITE,anchor="mm")
    d.text((CX,CY+60),"WED 9",font=bb(44),fill=ORANGE,anchor="mm")
    for k in range(60):
        if k<=int((t*8)%60):
            x=SX0+70+k*((SX1-SX0-140)/59); d.line((x,CY+140,x,CY+170),fill=MINT,width=4)

def call_screen(d,answered,t):
    if not answered:
        d.text((CX,SY0+90),"Incoming call",font=bm(40),fill=GREY,anchor="mm")
        d.ellipse((CX-80,SY0+150,CX+80,SY0+310),fill=(110,120,150)); d.text((CX,SY0+228),"A",font=bb(84),fill=WHITE,anchor="mm")
        d.text((CX,SY0+370),"Alex",font=bb(64),fill=WHITE,anchor="mm")
        pul=int(8*abs(math.sin(t*6)))
        for x,c in ((CX-120,RED),(CX+120,GREEN)):
            r=70+(pul if c==GREEN else 0)
            d.ellipse((x-r,SY1-190-r+40,x+r,SY1-190+r+40),fill=c)
        d.rounded_rectangle((CX-156,SY1-162,CX-84,SY1-138),12,fill=WHITE)
        d.arc((CX+88,SY1-182,CX+152,SY1-118),90,180,fill=WHITE,width=16)
    else:
        d.text((CX,SY0+110),"Alex",font=bb(70),fill=WHITE,anchor="mm")
        s=int(t*2)%60
        d.text((CX,SY0+190),f"00:{(s%5)+1:02d}",font=bm(48),fill=GREEN,anchor="mm")
        for k in range(11):
            hh=20+int(90*abs(math.sin(t*7+k*0.9)))
            x=CX-200+k*40; d.rounded_rectangle((x-11,CY+30-hh,x+11,CY+30+hh),11,fill=MINT)
        d.ellipse((CX-74,SY1-200,CX+74,SY1-52),fill=RED); d.rounded_rectangle((CX-40,SY1-139,CX+40,SY1-113),13,fill=WHITE)

def msg_screen(d,dx):
    d.rounded_rectangle((SX0+24+dx,SY0+120,SX1-24+dx,SY1-110),48,fill=CARD)
    d.ellipse((SX0+60+dx,SY0+155,SX0+140+dx,SY0+235),fill=GREEN)
    d.text((SX0+170+dx,SY0+195),"Messages",font=bm(38),fill=GREY,anchor="lm")
    d.text((SX0+60+dx,SY0+300),"Jordan",font=bb(56),fill=WHITE,anchor="lm")
    d.text((SX0+60+dx,SY0+385),"Running 5 min late,",font=bm(40),fill=WHITE,anchor="lm")
    d.text((SX0+60+dx,SY0+440),"save me a seat!",font=bm(40),fill=WHITE,anchor="lm")

def screen(d,it,p,t):
    k=it["kind"]
    if k=="taptic":
        if p<0.25: settings_menu(d,"Clock",p,t,["General","Clock","Gestures"])
        elif p<0.55:
            header(d,"Clock")
            on=p>0.37
            row(d,SY0+130,"Chimes",tog=False)
            row(d,SY0+262,"Taptic Time",hi=True,tog=on,t=t)
            d.text((CX,SY0+450),"Pattern: Digits",font=bm(40),fill=GREY,anchor="mm")
            if 0.3<p<0.46: finger(d,SX1-90,SY0+320,t)
        else:
            clockface(d,t)
            if p>0.6:
                for j,x in enumerate((CX-90,CX+90)): finger(d,x,CY+230,t,44)
    elif k=="cover":
        if p<0.24: settings_menu(d,"Gestures",p,t,["Clock","Gestures","Sounds"])
        elif p<0.48:
            header(d,"Gestures")
            row(d,SY0+130,"Wrist Flick",tog=True)
            row(d,SY0+262,"Cover to Mute",hi=True,tog=True,t=t)
            d.text((CX,SY0+450),"On by default",font=bm(40),fill=GREY,anchor="mm")
        else:
            muted=p>0.8
            d.text((CX,SY0+110),"Timer",font=bm(46),fill=ORANGE,anchor="mm")
            d.text((CX,CY-40),"0:00",font=hd(170),fill=WHITE if muted or int(t*4)%2 else ORANGE,anchor="mm")
            if muted:
                d.rounded_rectangle((CX-160,CY+120,CX+160,CY+220),50,fill=GREEN); d.text((CX,CY+169),"Silenced",font=bb(52),fill=INK,anchor="mm")
            else:
                d.text((CX,CY+150),"Beeping...",font=bm(46),fill=GREY,anchor="mm")
    elif k=="ping":
        if p<0.2:
            clockface(d,t); d.text((CX,SY1-70),"Press side button",font=bb(40),fill=MINT,anchor="mm")
        else:
            hold=p>0.45
            labs=["wifi","batt","silent","ping","focus","water"]
            for j,l in enumerate(labs):
                cx=SX0+150+(j%2)*244; cy=SY0+130+(j//2)*200
                hi=l=="ping"
                d.rounded_rectangle((cx-108,cy-82,cx+108,cy+82),60,fill=ORANGE if hi and hold else CARD,outline=ORANGE if hi else None,width=8 if hi else 0)
                c=WHITE
                if l=="ping":
                    d.rounded_rectangle((cx-24,cy-46,cx+24,cy+46),10,outline=c,width=7)
                    for r in (50,74):
                        d.arc((cx-r,cy-r+6,cx+r,cy+r-6),-35,35,fill=c,width=6); d.arc((cx-r,cy-r+6,cx+r,cy+r-6),145,215,fill=c,width=6)
                elif l=="wifi":
                    for r in (18,36,54): d.arc((cx-r,cy+24-r,cx+r,cy+24+r),225,315,fill=c,width=8)
                    d.ellipse((cx-7,cy+17,cx+7,cy+31),fill=c)
                elif l=="batt": d.text((cx,cy),"82%",font=bb(46),fill=c,anchor="mm")
                elif l=="silent":
                    d.pieslice((cx-34,cy-36,cx+34,cy+36),180,360,fill=c); d.rectangle((cx-34,cy,cx+34,cy+22),fill=c); d.ellipse((cx-10,cy+26,cx+10,cy+44),fill=c); d.line((cx-42,cy-40,cx+42,cy+40),fill=RED,width=9)
                elif l=="focus":
                    d.ellipse((cx-34,cy-34,cx+34,cy+34),fill=c); d.ellipse((cx-8,cy-48,cx+52,cy+14),fill=CARD)
                else:
                    d.polygon([(cx,cy-42),(cx-26,cy+4),(cx+26,cy+4)],fill=c); d.ellipse((cx-28,cy-14,cx+28,cy+42),fill=c)
            if p>0.3: finger(d,SX0+150+244+50,SY0+130+200+40,t if not hold else 0.2)
    elif k=="flick":
        if p<0.22: settings_menu(d,"Gestures",p,t,["Clock","Gestures","Sounds"])
        elif p<0.46:
            header(d,"Gestures")
            row(d,SY0+130,"Wrist Flick",hi=True,tog=True,t=t)
            row(d,SY0+262,"Cover to Mute",tog=True)
            d.text((CX,SY0+450),"On by default",font=bm(40),fill=GREY,anchor="mm")
        else:
            if p<0.72: msg_screen(d,0)
            elif p<0.82: msg_screen(d,int(ease((p-0.72)/0.1)*700))
            else: clockface(d,t)
    else:
        if p<0.26:
            header(d,"Settings")
            off=int((1-ease(p/0.16))*220)
            for j,l in enumerate(["Clock","Tap Gestures","Sounds"]):
                row(d,SY0+130+j*132+off,l,hi=j==1,chev=True,t=t)
            if p>0.08: finger(d,SX1-130,SY0+320+off,t)
        elif p<0.45:
            header(d,"Tap Gestures")
            d.text((SX0+46,SY0+140),"Playback",font=bm(36),fill=GREY,anchor="lm")
            row(d,SY0+180,"Play/Pause",check=True)
            row(d,SY0+312,"Skip")
            row(d,SY0+470,"Off")
        else:
            call_screen(d,p>0.7,t)

def watch_body(it,p,t):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    # strap
    for y0,y1 in ((WY-150,WY+60),(WY+WH-60,WY+WH+80)):
        d.rounded_rectangle((WX+110,y0,WX+WW-110,y1),44,fill=ORANGE,outline=INK,width=7)
        for x in (WX+170,WX+WW-170): d.line((x,y0+20,x,y1-20),fill=(214,92,22),width=6)
    d.rounded_rectangle((WX+16,WY+22,WX+WW+16,WY+WH+22),170,fill=(4,20,16,110))
    # crown and side button
    d.rounded_rectangle((WX+WW-12,WY+160,WX+WW+40,WY+300),22,fill=(190,196,200),outline=INK,width=6)
    pressed=it is not None and it["kind"]=="ping" and 0.08<p<0.2
    bx=0 if not pressed else -14
    d.rounded_rectangle((WX+WW-12+bx,WY+360,WX+WW+20+bx,WY+540),16,fill=ORANGE if pressed else (160,168,172),outline=INK,width=6)
    d.rounded_rectangle((WX,WY,WX+WW,WY+WH),170,fill=(200,206,210),outline=INK,width=8)
    d.rounded_rectangle((WX+18,WY+18,WX+WW-18,WY+WH-18),155,fill=BLK)
    scr=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(scr)
    sd.rectangle((SX0,SY0,SX1,SY1),fill=BLK)
    if it is not None: screen(sd,it,p,t)
    else: clockface(sd,t)
    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).rounded_rectangle((SX0,SY0,SX1,SY1),132,fill=255)
    layer.paste(scr,(0,0),Image.composite(scr.split()[3],Image.new("L",(W,H),0),mask))
    return layer

def palm(im,x,y):
    s=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(s)
    for j,(dx,ln) in enumerate(((-240,250),(-100,330),(40,350),(180,290))):
        d.rounded_rectangle((x+dx-62,y-ln,x+dx+62,y+40),62,fill=SKIN,outline=SKIN2,width=7)
    d.rounded_rectangle((x-300,y-70,x+250,y+330),150,fill=SKIN)
    d.rounded_rectangle((x+200,y+20,x+440,y+150),64,fill=SKIN,outline=SKIN2,width=7)
    d.arc((x-180,y+20,x+160,y+260),200,300,fill=SKIN2,width=9)
    im.paste(s,(0,0),s)

def pinch(im,p,t):
    # a hand (palm, curled fingers, index + thumb) tapping together twice, beside the call screen
    gap=84.0
    for c in (0.57,0.65):
        x=abs(p-c)/0.035
        if x<1: gap=min(gap,84*x)
    s=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(s)
    x0,y0=24,975
    d.ellipse((x0,y0-40,x0+330,y0+290),fill=(8,30,26,225),outline=ORANGE,width=8)
    def limb(pts,w):
        d.line(pts,fill=SKIN,width=w,joint="curve")
        for px,py in (pts[0],pts[-1]): d.ellipse((px-w/2,py-w/2,px+w/2,py+w/2),fill=SKIN)
    for j in range(3):
        yy=y0+45+j*0
        limb([(x0+70+j*34,y0+70-j*22),(x0+128+j*30,y0+38-j*14)],40)
    d.ellipse((x0+40,y0+55,x0+175,y0+210),fill=SKIN)
    limb([(x0+40,y0+175),(x0+8,y0+215)],70)
    tx,ty_=x0+262,y0+125
    limb([(x0+110,y0+80),(x0+215,y0+55),(tx,ty_-gap/2-18)],46)
    limb([(x0+110,y0+170),(x0+200,y0+195),(tx,ty_+gap/2+20)],52)
    if gap<24:
        for ang in (-60,-30,0,30,60):
            ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
            d.line((tx+ca*36,ty_+sa*36,tx+ca*66,ty_+sa*66),fill=WHITE,width=9)
    d.text((x0+165,y0+250),"tap tap",font=hd(48),fill=WHITE,anchor="mm")
    im.paste(s,(0,0),s)

def phone_flash(im,p,t):
    s=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(s)
    x,y=870,1030
    on=int(t*5)%2==0
    if on:
        for r,a in ((190,60),(130,100),(85,170)): d.ellipse((x+50-r,y+60-r,x+50+r,y+60+r),fill=(255,248,200,a))
    d.rounded_rectangle((x,y,x+170,y+320),36,fill=(60,66,76),outline=INK,width=7)
    d.rounded_rectangle((x+22,y+24,x+102,y+104),22,fill=(40,44,52))
    d.ellipse((x+36,y+38,x+70,y+72),fill=BLK)
    d.ellipse((x+70,y+68,x+94,y+92),fill=WHITE if on else (130,130,120))
    for r in (50,90,130):
        d.arc((x-r,y+160-r,x+r,y+160+r),150,210,fill=ORANGE,width=9)
    im.paste(s,(0,0),s)

def watch(im,it,p,t,dy):
    layer=watch_body(it,p,t)
    ang=0.0; dx=0
    if it and it["kind"]=="flick" and 0.56<p<0.8:
        q=(p-0.56)/0.24; ang=34*math.sin(q*math.pi*2) if q<1 else 0
        d=ImageDraw.Draw(layer)
        for r in (410,450):
            d.arc((CX-r,CY-r,CX+r,CY+r),-30,30,fill=SAND,width=9); d.arc((CX-r,CY-r,CX+r,CY+r),150,210,fill=SAND,width=9)
    if ang: layer=layer.rotate(ang,resample=Image.BICUBIC,center=(CX,CY))
    if it and it["kind"]=="taptic" and p>0.66:
        d=ImageDraw.Draw(im); q=(t*2.2)%1
        for j in range(3):
            r=360+int(((q+j/3)%1)*150)
            d.arc((CX-r,CY-r+dy,CX+r,CY+r+dy),-28,28,fill=MINT,width=10); d.arc((CX-r,CY-r+dy,CX+r,CY+r+dy),152,208,fill=MINT,width=10)
    im.paste(layer,(0,dy),layer)
    if it and it["kind"]=="cover" and p>0.56:
        a=ease((p-0.56)/0.12); out=ease((p-0.86)/0.1)
        yy=int(1950-a*950+out*1100)
        if out<1: palm(im,CX-10,yy)
    if it and it["kind"]=="ping" and p>0.55: phone_flash(im,p,t)
    if it and it["kind"]=="double" and p>0.48: pinch(im,p,t)

def trail(d,it,lt,dur):
    y0=1385
    d.rounded_rectangle((50,y0,1030,y0+410),40,fill=SAND,outline=INK,width=7)
    path=it["path"]; n=len(path)
    colw=920/n
    xs=[80+colw*(k+0.5) for k in range(n)]
    prog=max(0,min(1,(lt-0.45)/(dur*0.42)))*(n-1)
    wy=y0+105
    for k in range(n-1):
        for s in range(14):
            a=xs[k]+(xs[k+1]-xs[k])*s/14; b=xs[k]+(xs[k+1]-xs[k])*(s+0.55)/14
            d.line((a,wy,b,wy),fill=ORANGE if prog>=k+(s+1)/14 else (186,172,140),width=11)
    for k,x in enumerate(xs):
        on=prog>=k-0.01
        r=46 if on else 38
        d.ellipse((x-r,wy-r,x+r,wy+r),fill=ORANGE if on else WHITE,outline=INK,width=7)
        d.text((x,wy),str(k+1),font=hd(46),fill=INK,anchor="mm")
        words=path[k].split(); f=bb(48)
        lines=[path[k]]
        if tw(path[k],f)>colw-24 and len(words)>1:
            cut=(len(words)+1)//2; lines=[" ".join(words[:cut])," ".join(words[cut:])]
        for j,l in enumerate(lines):
            d.text((x,y0+194+j*54),l,font=fit(l,bb,48,colw-20),fill=INK if on else (140,130,104),anchor="mm")
    d.rounded_rectangle((76,y0+296,1004,y0+384),30,fill=PINE)
    d.text((540,y0+339),it["note"],font=fit(it["note"],bb,44,890),fill=WHITE,anchor="mm")

def dots(d,i):
    for k in range(5):
        x=540+(k-2)*70; y=1842-k*6
        d.ellipse((x-13,y-13,x+13,y+13),fill=ORANGE if k<=i else PINE,outline=SAND,width=4)

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=bg(t); p=lt/dur
    dy=int((1-ease((lt-0.12)/0.5))*300)+int(8*math.sin(t*1.5))
    watch(im,it,p,t,dy)
    sign(im,it["n"],it["title"],it["sub"],lt,t)
    d=ImageDraw.Draw(im)
    trail(d,it,lt,dur)
    dots(d,i)
    return ridge_wipe(im,lt)

def title_block(d,lt):
    a=1+0.16*(1-ease(lt/0.3))
    d.text((205,235),"5",font=hd(int(390*a)),fill=ORANGE,anchor="mm",stroke_width=8,stroke_fill=INK)
    d.text((395,150),"Apple",font=hd(170),fill=WHITE,anchor="lm",stroke_width=6,stroke_fill=INK)
    d.text((395,325),"Watch",font=hd(170),fill=WHITE,anchor="lm",stroke_width=6,stroke_fill=INK)
    d.text((W//2,495),"tricks on your wrist",font=fit("tricks on your wrist",hd,92,960),fill=SAND,anchor="mm",stroke_width=5,stroke_fill=INK)

def hook_frame(lt,dur,t):
    im=bg(t)
    layer=watch_body(None,0,t)
    layer=layer.rotate(6*math.sin(t*2.4),resample=Image.BICUBIC,center=(CX,CY))
    im.paste(layer,(0,170),layer)
    d=ImageDraw.Draw(im)
    title_block(d,lt)
    b=back((lt-0.9)/0.4)
    if b>0.05:
        y=1520+int((1-b)*140)
        d.rounded_rectangle((60,y,1020,y+250),44,fill=ORANGE,outline=INK,width=8)
        d.text((W//2,y+78),"No. 1 answers a call",font=fit("No. 1 answers a call",hd,76,880),fill=INK,anchor="mm")
        d.text((W//2,y+174),"without touching it",font=fit("without touching it",hd,76,880),fill=WHITE,anchor="mm",stroke_width=4,stroke_fill=INK)
    return im

NAMES=["Taptic Time","Cover to Mute","Flash your iPhone","Wrist Flick","Double Tap"]
def outro_frame(lt,dur,t):
    im=bg(t); d=ImageDraw.Draw(im)
    d.text((W//2,140),"The whole trail",font=hd(100),fill=WHITE,anchor="mm",stroke_width=5,stroke_fill=INK)
    for k,nm in enumerate(NAMES):
        a=ease((lt-0.15-k*0.09)/0.3)
        if a<=0: continue
        y=250+k*118; x=110+int((1-a)*1000)
        if k<4:
            for s in range(3): d.ellipse((x+48,y+96+s*10,x+56,y+104+s*10),fill=SAND)
        d.rounded_rectangle((x+110,y,x+860,y+96),26,fill=SAND,outline=INK,width=6)
        d.ellipse((x+6,y+2,x+98,y+94),fill=ORANGE,outline=INK,width=6)
        d.text((x+52,y+47),str(5-k),font=hd(52),fill=INK,anchor="mm")
        d.text((x+146,y+48),nm,font=bb(52),fill=INK,anchor="lm")
    b=back((lt-0.55)/0.4)
    if b>0.05:
        y=880+int((1-b)*80)
        d.text((W//2,y+40),"Which one did you not know?",font=fit("Which one did you not know?",hd,70,960),fill=WHITE,anchor="mm",stroke_width=4,stroke_fill=INK)
        d.text((W//2,y+145),"Comment below",font=hd(84),fill=ORANGE,anchor="mm",stroke_width=5,stroke_fill=INK)
    u=ease((lt-0.7)/0.4)
    if u>0:
        y=1140+int((1-u)*90)
        d.rounded_rectangle((40,y,1040,y+350),44,fill=WHITE,outline=ORANGE,width=12)
        d.text((W//2,y+100),"Full guide:",font=hd(100),fill=PINE,anchor="mm")
        d.line((120,y+180,960,y+180),fill=ORANGE,width=7)
        d.text((W//2,y+262),URL,font=fit(URL,bb,64,930),fill=INK,anchor="mm")
        # flag marker
        fx_,fy=540,1700
        d.line((fx_-40,fy+80,fx_-40,fy-110),fill=SAND,width=12)
        w=int(14*math.sin(t*5))
        d.polygon([(fx_-34,fy-110),(fx_+110,fy-80+w),(fx_-34,fy-30)],fill=ORANGE,outline=INK)
    return ridge_wipe(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.3)
    layer=watch_body(ITEMS[4],0.6,0.2)
    im.paste(layer,(0,170),layer)
    d=ImageDraw.Draw(im); title_block(d,1)
    d.rounded_rectangle((60,1520,1020,1760),44,fill=ORANGE,outline=INK,width=8)
    d.text((W//2,1640),"NO TOUCH?",font=hd(130),fill=INK,anchor="mm")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    fr=[0.12,0.36,0.62,0.9]
    sheet=Image.new("RGB",(360*7,640*4),WHITE)
    for k,(st,en) in enumerate(bounds):
        for j,q in enumerate(fr): sheet.paste(frame(st+(en-st)*q).resize((360,640)),(360*k,640*j))
    sheet.save(f"{O}/sheet.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
