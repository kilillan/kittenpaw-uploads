import os, sys, math, subprocess, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 Samsung Galaxy features nobody turns on. Sunflower yellow + black + magenta, Fira Sans italic,
# breadcrumb chips on top, Android-style mockup with slow push-in, shutter-bar transitions, halftone motion.
B="/home/claude/tts"; O=f"{B}/top5_galaxy"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
FD="/usr/share/fonts/truetype/google-fonts/ofl/firasans/"
_fc={}
def F(name,s):
    k=(name,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(FD+f"FiraSans-{name}.ttf",s)
    return _fc[k]
def hb(s): return F("BlackItalic",s)
def eb(s): return F("ExtraBold",s)
def sb(s): return F("SemiBold",s)
def md(s): return F("Medium",s)
YEL=(255,206,46); YEL2=(255,184,28); BLK=(22,22,26); MAG=(232,30,120); COB=(40,110,255); WHITE=(255,255,255)
SCR=(242,242,246); CARD=(255,255,255); TXT=(24,24,30); SUBT=(120,120,132)

ITEMS=[
 dict(n=5,title="Lift to wake",path=["Settings","Advanced features","Motions and gestures","Lift to wake"],screen="Motions and gestures",
  rows=["Lift to wake","Double tap to turn on screen","Double tap to turn off screen","Keep screen on while viewing"],hit=0,kind="toggle",
  why="Pick it up, screen lights up",
  say="Five. Lift to wake, under Motions and gestures. Pick up your phone and the screen comes on."),
 dict(n=4,title="Extra dim",path=["Settings","Accessibility","Vision enhancements","Extra dim"],screen="Vision enhancements",
  rows=["High contrast theme","Remove animations","Extra dim","Magnifier"],hit=2,kind="toggle",
  why="Darker than lowest brightness",
  say="Four. Extra dim, in Vision enhancements. Darker than the lowest brightness, great in bed."),
 dict(n=3,title="Side button double press",path=["Settings","Advanced features","Side button","Double press"],screen="Side button",
  rows=["Double press","Quick launch camera","Open app","Flashlight"],hit=0,kind="toggle",pick=3,
  why="Two clicks, instant flashlight",short="Side button double press",
  say="Three. Side button. Turn on Double press, pick Flashlight. Two clicks and you can see."),
 dict(n=2,title="Palm swipe to capture",path=["Settings","Advanced features","Palm swipe to capture"],screen="Advanced features",
  rows=["Side button","Motions and gestures","Palm swipe to capture","Video call effects"],hit=2,kind="toggle",
  why="Swipe your hand for a screenshot",
  say="Two. Palm swipe to capture. Slide the side of your hand across the screen for a screenshot."),
 dict(n=1,title="Battery protection",path=["Settings","Battery","Battery protection"],screen="Battery protection",
  rows=["Basic","Adaptive","Maximum"],hit=1,kind="radio",
  why="Stops charging early, battery lasts longer",
  say="And number one. Battery protection. Pick Adaptive or Maximum, so charging stops early and your battery ages slower."),
]
HOOK_SAY="Five Samsung features nobody turns on. Number one saves your battery."
OUT_SAY="So which one was new to you? Comment below."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.3,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.15,0.3))
segs.append(("outro",None,say(OUT_SAY),0.15,1.9))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: funky muted bass + offbeat hat + snappy clap, 100 bpm, E minor-ish
BPM=100; bt=60/BPM; mus=np.zeros_like(v)
bass=[82.41,82.41,98.0,110.0,123.47,110.0,98.0,73.42]
n16=int(bt/4*SR); x=np.arange(n16)/SR
for i in range(int(TOT/(bt/4))+1):
    a0=int(i*bt/4*SR); a1=min(len(v),a0+n16)
    if a0>=len(v): break
    if i%4 in (0,3) or i%8==6:
        f=bass[(i//4)%8]; note=np.tanh(2.2*np.sin(2*np.pi*f*x))*np.exp(-x*14); mus[a0:a1]+=note[:a1-a0]*0.55
    if i%4==2:
        hh=np.random.default_rng(i).normal(0,1,n16)*np.exp(-x*90); mus[a0:a1]+=hh[:a1-a0]*0.12
    if i%16 in (4,12):
        cl=np.random.default_rng(i+7).normal(0,1,n16)*np.exp(-x*35)*(1+np.sin(2*np.pi*1800*x)*0.3); mus[a0:a1]+=cl[:a1-a0]*0.22
    if i%16==0:
        k=np.sin(2*np.pi*(55+90*np.exp(-x*28))*x)*np.exp(-x*12); mus[a0:a1]+=k[:a1-a0]*0.7
mus*=10**(-29/20)
FLIP=[]
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind=="item": FLIP.append(st+(en-st)*0.55)
fx=np.zeros_like(v)
for f in FLIP:  # soft "pop" when toggle flips
    i0=int(f*SR); m=int(0.08*SR); xx=np.arange(m)/SR
    fx[i0:i0+m]+=np.sin(2*np.pi*(900-500*xx/0.08)*xx)*np.exp(-xx*45)*0.16
for st,_ in bounds[1:]:  # shutter thunk
    i0=int(st*SR); m=int(0.12*SR); xx=np.arange(m)/SR
    fx[i0:i0+m]+=np.sin(2*np.pi*140*xx)*np.exp(-xx*40)*0.18
env=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.2))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eio(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>18 and tw(s,ff(size))>maxw: size-=2
    return ff(size)
def wrap(s,ff,size,maxw,maxlines=2):
    while True:
        f=ff(size); lines=[""]
        for w_ in s.split():
            c=(lines[-1]+" "+w_).strip()
            if tw(c,f)<=maxw: lines[-1]=c
            else: lines.append(w_)
        if len(lines)<=maxlines or size<28: return f,lines
        size-=4

base=Image.new("RGB",(W,H),YEL); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(YEL,YEL2,(y/H)**1.3))
base=base.convert("RGBA")
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # halftone dot field drifting up-right, dots grow toward the bottom-right corner
    off=(t*24)%60
    for gy in range(-60,H+60,60):
        for gx in range(-60,W+60,60):
            x=gx+off+(30 if (gy//60)%2 else 0); y=gy-off
            r=1.5+9*max(0,(x/W+y/H)-0.9)
            if r>2: d.ellipse((x-r,y-r,x+r,y+r),fill=BLK+(26,))
    # moving speed stripes on the left edge
    for k in range(3):
        y=(k*640+t*140)%(H+400)-200
        d.polygon([(0,y),(90,y-90),(90,y-50),(0,y+40)],fill=MAG+(60,))
    im.alpha_composite(lay); return im

# ---- generic Android-style settings mockup ----
PW,PH=640,1000
def phone(it,on,pulse):
    im=Image.new("RGBA",(PW+60,PH+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((34,46,PW+34,PH+46),66,fill=(80,50,0,110)); sh=sh.filter(ImageFilter.GaussianBlur(16)); im.alpha_composite(sh)
    d.rounded_rectangle((30,30,PW+30,PH+30),66,fill=BLK); d.rounded_rectangle((42,42,PW+18,PH+18),56,fill=SCR)
    d.ellipse((30+PW//2-14,62,30+PW//2+14,90),fill=BLK)  # punch-hole camera
    d.text((88,78),"12:30",font=sb(26),fill=TXT,anchor="lm")
    d.rounded_rectangle((PW-60,68,PW-18,88),6,outline=TXT,width=3); d.rectangle((PW-56,72,PW-36,84),fill=TXT)
    # big header, collapsed style
    f,lines=wrap(it["screen"],eb,56,PW-110,2); y=210
    for ln in lines: d.text((80,y),ln,font=f,fill=TXT,anchor="lm"); y+=f.size+8
    d.text((70,140),"‹",font=md(60),fill=TXT,anchor="lm")
    y+=40; RH=118; rows=it["rows"]; n=len(rows)
    d.rounded_rectangle((60,y,PW,y+n*RH),34,fill=CARD)
    hy=None
    for r,name in enumerate(rows):
        ry=y+r*RH; cy=ry+RH//2
        if r: d.line([(96,ry),(PW-36,ry)],fill=(232,232,238),width=2)
        is_hit=r==it["hit"]
        if is_hit: hy=cy
        col=TXT if is_hit else SUBT
        fnt=fit(name,sb if is_hit else md,36 if is_hit else 32,PW-280)
        if it["kind"]=="radio":
            sel=(r==it["hit"] and on>0.5) or (r==0 and on<=0.5)
            d.ellipse((96,cy-20,136,cy+20),outline=COB if sel else (190,190,200),width=5)
            if sel: d.ellipse((106,cy-10,126,cy+10),fill=COB)
            d.text((160,cy),name,font=fnt,fill=col,anchor="lm")
        else:
            if it.get("pick") is not None and r>0:
                # sub options of Double press, radio-ish
                sel=r==it["pick"] and on>0.5
                d.ellipse((100,cy-16,132,cy+16),outline=COB if sel else (200,200,208),width=4)
                if sel: d.ellipse((108,cy-8,124,cy+8),fill=COB)
                d.text((152,cy),name,font=fit(name,sb if sel else md,32,PW-230),fill=TXT if sel else SUBT,anchor="lm")
                continue
            d.text((96,cy),name,font=fnt,fill=col,anchor="lm")
            # switch
            sx=PW-130; s_on=on if is_hit else (0.0 if r%2 else 1.0)
            if not is_hit: s_on=0.0
            d.rounded_rectangle((sx,cy-24,sx+84,cy+24),24,fill=lerp((200,200,210),COB,s_on))
            kx=sx+5+int(36*s_on); d.ellipse((kx,cy-19,kx+38,cy+19),fill=WHITE)
    d.text((70,y+n*RH+46),"Illustration, not a real screenshot",font=md(22),fill=(150,150,160),anchor="lm")
    # highlight ring on the key row
    if pulse>0:
        lay=Image.new("RGBA",im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay); g=int(6*math.sin(pulse*8))
        ld.rounded_rectangle((52-g,hy-RH//2-6-g,PW+8+g,hy+RH//2+6+g),36,outline=MAG+(230,),width=8)
        im.alpha_composite(lay)
    return im,hy

def chips(im,path,prog,y0):
    """breadcrumb chips that pop in left to right and wrap"""
    d=ImageDraw.Draw(im); x=60; y=y0; n=len(path); LH=92
    for i,p in enumerate(path):
        a=max(0,min(1,prog*n-i))
        if a<=0: break
        last=i==n-1
        f=eb(40) if last else sb(36)
        w=tw(p,f)+48
        if x+w>W-60: x=60; y+=LH
        s=back(a*1.4)
        cw=int(w*min(1,s)); ch=int(70*min(1.08,s))
        cy=y+35
        fill=MAG if last else BLK
        d.rounded_rectangle((x,cy-ch//2,x+max(cw,10),cy+ch//2),35,fill=fill)
        if a>0.5: d.text((x+24,cy),p,font=f,fill=WHITE,anchor="lm")
        x+=w+10
        if i<n-1 and a>0.6:
            d.text((x+2,cy),"›",font=eb(48),fill=BLK,anchor="lm"); x+=36
    return y+LH

def shutter(im,lt):
    # black bars close from both sides at the segment start then open
    if lt>0.34: return im
    p=1-eio(lt/0.34); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    nb=6; bh=H/nb
    for k in range(nb):
        w=int(W*p*(1.0-0.08*k))
        if k%2: d.rectangle((W-w,int(k*bh),W,int((k+1)*bh)+1),fill=BLK+(255,))
        else: d.rectangle((0,int(k*bh),w,int((k+1)*bh)+1),fill=BLK+(255,))
    im.alpha_composite(lay); return im

def outline_num(n,size):
    f=hb(size); im=Image.new("RGBA",(int(size*0.9),int(size*1.15)),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((im.width//2,im.height//2),str(n),font=f,fill=(0,0,0,0),anchor="mm",stroke_width=10,stroke_fill=BLK+(255,))
    return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t)
    flip=dur*0.55
    # giant outlined number, right side, slowly drifting
    num=outline_num(it["n"],760); a=ease(lt/0.5)
    im.alpha_composite(num,(W-num.width+80+int((1-a)*300),640+int(14*math.sin(t*1.1))))
    d=ImageDraw.Draw(im)
    # top: counter + title
    d.rounded_rectangle((60,110,330,170),30,fill=BLK); d.text((195,140),f"FEATURE {it['n']} / 5",font=eb(30),fill=YEL,anchor="mm")
    f,ls=wrap(it["title"],hb,92,W-120,2); y=200
    for ln in ls: d.text((60-int((1-a)*80),y),ln,font=f,fill=BLK,anchor="lt"); y+=f.size+18
    # breadcrumb
    yb=chips(im,it["path"],min(1,max(0,(lt-0.2)/(dur*0.45))),y+30)
    # phone with slow push-in, then zoom toward the key row after the flip
    on=ease((lt-flip)/0.25); pulse=(lt-flip*0.6) if lt>flip*0.6 else 0
    ph,hy=phone(it,on,pulse)
    s_in=ease((lt-0.05)/0.5); z=0.93+0.04*(lt/dur)+0.05*eio((lt-flip)/0.6)
    phs=ph.resize((int(ph.width*z),int(ph.height*z)),Image.LANCZOS)
    px=60+int((1-s_in)*-900); py=max(yb+10,620)+int(8*math.sin(t*1.7))
    # keep phone above the bottom band
    py=min(py,1620-phs.height+40)
    im.alpha_composite(phs,(px,py)); d=ImageDraw.Draw(im)
    if lt>flip:  # tap burst at the key row
        r=ease((lt-flip)/0.45); cx=px+int((PW-60)*z); cy=py+int(hy*z)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        for k in range(8):
            ang=k*math.pi/4; r0=40+70*r; r1=r0+30*(1-r)
            ld.line([(cx+r0*math.cos(ang),cy+r0*math.sin(ang)),(cx+r1*math.cos(ang),cy+r1*math.sin(ang))],fill=MAG+(int(255*(1-r)),),width=8)
        im.alpha_composite(lay); d=ImageDraw.Draw(im)
    # bottom band: why line
    b=ease((lt-flip)/0.4); by=1660+int((1-b)*300)
    if by<H:
        d.rectangle((0,by,W,H),fill=BLK)
        f2=fit(it["why"],eb,52,W-140); d.text((70,by+90),it["why"],font=f2,fill=YEL,anchor="lm")
    # progress dots
    for k in range(5):
        x=W-90-k*44; done=(4-k)<i; cur=(4-k)==i
        d.ellipse((x-14,74-14,x+14,74+14),fill=MAG if cur else (BLK if done else None),outline=BLK,width=4)
    return shutter(im,lt)

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.35)
    # top black slab, tilted
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    ld.polygon([(0,0),(W,0),(W,880),(0,980)],fill=BLK+(255,)); im.alpha_composite(lay); d=ImageDraw.Draw(im)
    s=0.9+0.1*back(a)+0.015*math.sin(t*3)
    f5=hb(int(520*s)); d.text((W//2-190,470),"5",font=f5,fill=YEL,anchor="mm")
    d.text((W//2+150,360),"SAMSUNG",font=fit("SAMSUNG",hb,96,520),fill=WHITE,anchor="mm")
    d.text((W//2+150,470),"GALAXY",font=fit("GALAXY",hb,96,520),fill=WHITE,anchor="mm")
    d.text((W//2+150,580),"FEATURES",font=fit("FEATURES",hb,96,520),fill=MAG,anchor="mm")
    d.text((W//2,1120),"NOBODY",font=hb(150),fill=BLK,anchor="mm")
    d.text((W//2,1270),"TURNS ON",font=hb(150),fill=BLK,anchor="mm")
    # three switches flicking on in sequence
    for k in range(3):
        x=W//2-270+k*190; on=ease((lt-0.4-k*0.25)/0.2); cy=1450
        d.rounded_rectangle((x,cy-40,x+150,cy+40),40,fill=lerp((60,60,70),COB,on))
        kx=x+8+int(70*on); d.ellipse((kx,cy-32,kx+64,cy+32),fill=WHITE)
    d.rounded_rectangle((W//2-330,1580,W//2+330,1680),50,fill=MAG)
    d.text((W//2,1630),"#1 saves your battery",font=eb(50),fill=WHITE,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((60,150),"YOUR GALAXY",font=hb(96),fill=BLK,anchor="lt"); d.text((60,260),"CHECKLIST",font=hb(96),fill=MAG,anchor="lt")
    for k,it in enumerate(ITEMS):
        y=430+k*130; a=ease((lt-k*0.12)/0.3); xo=int((1-a)*1200)
        d.rounded_rectangle((60+xo,y,W-60+xo,y+108),24,fill=BLK)
        c=ease((lt-0.35-k*0.12)/0.2)
        bx=100+xo; d.rounded_rectangle((bx,y+26,bx+56,y+82),12,outline=YEL,width=5)
        if c>0: d.line([(bx+10,y+54),(bx+24,y+54+12*c),(bx+24+22*c,y+54-22*c)],fill=YEL,width=8)
        d.text((190+xo,y+54),f"#{it['n']}  {it.get('short',it['title'])}",font=fit(f"#{it['n']}  {it.get('short',it['title'])}",eb,46,W-320),fill=WHITE,anchor="lm")
    b=back((lt-0.9)/0.5); y0=1140
    if lt>0.9:
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((60,y0,W-60,y0+380),48,fill=MAG+(255,))
        card=lay.crop((0,y0,W,y0+380)); sc=max(0.05,b); card=card.resize((W,max(1,int(380*sc))))
        im.alpha_composite(card,(0,y0+(380-card.height)//2)); d=ImageDraw.Draw(im)
        if b>0.8:
            d.text((W//2,y0+110),"Which one did you",font=hb(70),fill=WHITE,anchor="mm")
            d.text((W//2,y0+200),"not know?",font=hb(70),fill=YEL,anchor="mm")
            d.text((W//2,y0+300),"Comment below",font=eb(50),fill=WHITE,anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=shutter(outro_frame(lt,dur,t),lt)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):.1f}.png")
    sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
hook_frame(3.0,4,1.0).convert("RGB").save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
