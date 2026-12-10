import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageChops
# Top5tech: 5 iPhone Notes tricks. "Risograph zine" theme: off-white stock with grain, fluorescent pink + riso blue
# two-ink with misregistered headlines, drifting halftone dot clouds. Gelasio serif headlines, DM Sans body.
# Layout: five folder tabs as progress on top, big outlined number + title, phone tilted left/right in the middle,
# menu path as highlighter strokes below. Transition: two ink rollers (pink then blue) sweep down.
# Music: lo-fi boom-bap with soft electric-piano chords. Count-down #5 -> #1. Voice bf_emma.
B="/home/claude/tts"; O=f"{B}/top5_notes"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
_fc={}
def _find(d,key=None):
    fs=sorted(f for f in os.listdir(f"{GF}/{d}") if f.endswith(".ttf") and "italic" not in f.lower())
    return f"{GF}/{d}/{fs[0]}"
GEL=_find("gelasio"); DMS=_find("dmsans")
def _f(p,s,w):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        try:
            vals=[w if a.get("name") in (b"Weight","Weight") else a["default"] for a in f.get_variation_axes()]
            f.set_variation_by_axes(vals)
        except Exception: pass
        _fc[k]=f
    return _fc[k]
def hd(s): return _f(GEL,s,700)
def bb(s): return _f(DMS,s,800)
def bm(s): return _f(DMS,s,500)
PAPER_C=(244,238,226); PINK=(255,72,150); BLUE=(28,70,180); YEL=(255,214,40); INK=(22,24,52); WHITE=(255,255,255)
GREY=(124,124,134); NY=(222,160,0); SCR=(252,251,247); LINE=(224,222,214)

ITEMS=[
 dict(n=5,title="Quick Note",sub="Save it before it is gone",
  path=["Share button","New Quick Note"],
  say="Five. Found something you will forget? Tap Share, then New Quick Note. It lands straight in Notes."),
 dict(n=4,title="Pocket scanner",sub="Paper becomes a PDF",
  path=["Notes","Attachments","Scan Documents"],
  say="Four. Open a note, tap Attachments, then Scan Documents. Your paper page is saved as a P D F."),
 dict(n=3,title="Sums solve",sub="No calculator needed",
  path=["Open a note","Type 48 × 3 =","Tap =, then Solve"],
  say="Three. Type a sum with an equals sign. If the answer is not there, tap the equals sign, then Solve."),
 dict(n=2,title="Lock it",sub="For private notes only",
  path=["Open the note","Note Actions button","Lock"],
  say="Two. For private stuff, open the note, tap Note Actions, then Lock. You can even use Face I D."),
 dict(n=1,title="It writes for you",sub="iPhone 12 or later",
  path=["Attachments","Record Audio","Record","Transcription"],
  say="Number one. Attachments, Record Audio, Record. Now tap Transcription and watch your words appear. iPhone twelve or later, supported languages."),
]
HOOK_SAY="Five iPhone Notes tricks. Number one types while you talk."
OUT_SAY="Which one did you not know? Comment below."
URL="kittenpawtutorials.com/en/iphone-notes-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="bf_emma",speed=1.2,lang="en-gb"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.15)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.2))
segs.append(("outro",None,say(OUT_SAY),0.25,2.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); fx=np.zeros_like(v)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf) or a0<0: return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def tone(f,dur,decay,harm,att=0.01):
    x=np.arange(int(dur*SR))/SR
    s=sum(a*np.sin(2*np.pi*f*h*x*(1+0.0015*np.sin(2*np.pi*4*x))) for h,a in harm)
    return s*np.exp(-x*decay)*np.minimum(1,x/att)*np.minimum(1,(dur-x)/0.03)
rng=np.random.default_rng(11)
def kick():
    x=np.arange(int(0.22*SR))/SR
    return np.sin(2*np.pi*(52*x+60*(1-np.exp(-x*28))/28))*np.exp(-x*14)
def hat(a=1.0):
    x=np.arange(int(0.05*SR))/SR; n=rng.standard_normal(len(x)); n=np.diff(n,prepend=0)
    return n*np.exp(-x*90)*a
def rim():
    x=np.arange(int(0.12*SR))/SR; n=rng.standard_normal(len(x)); n=n-np.convolve(n,np.ones(10)/10,"same")
    return (n*0.7+np.sin(2*np.pi*330*x))*np.exp(-x*38)
beat=60/84
CH=[(174.6,220,261.6,329.6),(164.8,196,246.9,293.7),(146.8,174.6,220,261.6),(130.8,164.8,196,246.9)]
for bar in range(int(TOT/(beat*4))+1):
    t0=bar*beat*4; c=CH[bar%4]
    for off,g in ((0,1.0),(2.5,0.6)):
        for j,f in enumerate(c): add(mus,t0+off*beat+j*0.018,tone(f*1.0,beat*1.6,2.2,[(1,1),(2,0.2),(4,0.07)],0.02)*0.2*g)
    add(mus,t0,tone(c[0]/2,beat*1.5,2.5,[(1,1),(2,0.25)])*0.55)
    add(mus,t0+2.5*beat,tone(c[0]/2,beat,3,[(1,1)])*0.4)
    for q in (0,1.75,2.5): add(mus,t0+q*beat,kick()*0.55)
    for q in (1,3): add(mus,t0+q*beat,rim()*0.18)
    for e in range(8): add(mus,t0+e*beat/2+(0.05 if e%2 else 0),hat(0.09 if e%2 else 0.06))
mus*=10**(-18/20)
for k,(st,en) in enumerate(bounds[1:],1):
    n=int(0.3*SR); x=np.arange(n)/SR
    nz=rng.standard_normal(n); nz=np.convolve(nz,np.ones(8)/8,"same")
    add(fx,max(0,st-0.05),nz*np.sin(np.pi*x/0.3)**2*0.14)
    if segs[k][0]=="item":
        add(fx,st+(en-st)*0.72,tone(987.8,0.3,13,[(1,1),(2,0.2)])*0.09)
        add(fx,st+(en-st)*0.72+0.08,tone(1318.5,0.35,11,[(1,1)])*0.09)
env=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.5))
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
def riso(d,xy,s,f,anchor="mm",main=BLUE,off=PINK,k=7):
    x,y=xy
    d.text((x+k,y+k),s,font=f,fill=off,anchor=anchor)
    d.text((x,y),s,font=f,fill=main,anchor=anchor)

# paper with grain
_r=np.random.default_rng(4)
_p=np.zeros((H,W,3),np.float32)+np.array(PAPER_C,np.float32)+_r.normal(0,7,(H,W,1))
PAPER=Image.fromarray(np.clip(_p,0,255).astype(np.uint8))
def halftone(col,R):
    im=Image.new("RGBA",(2*R,2*R),(0,0,0,0)); d=ImageDraw.Draw(im)
    for j in range(0,2*R,30):
        for i in range(0,2*R,30):
            x=i+(15 if (j//30)%2 else 0); q=math.hypot(x-R,j-R)/R
            if q<1:
                r=13*(1-q)+1
                d.ellipse((x-r,j-r,x+r,j+r),fill=col+(150,))
    return im
DOTS=[(halftone(PINK,330),-160,330,0.5),(halftone(BLUE,380),700,760,0.37),(halftone(PINK,260),760,40,0.61),(halftone(BLUE,300),-170,1380,0.44)]
def bg(t):
    im=PAPER.copy()
    for k,(sp,x,y,s) in enumerate(DOTS):
        im.paste(sp,(int(x+45*math.sin(t*s+k)),int(y+55*math.cos(t*s*0.8+k*2))),sp)
    return im

# ---------- phone ----------
PW,PH=660,930
def row(d,y,label,hi=False,t=0,h=100,x0=24,x1=PW-24):
    d.rounded_rectangle((x0,y,x1,y+h),22,fill=(255,224,238) if hi else WHITE,outline=PINK if hi else LINE,width=int(7+2*math.sin(t*8)) if hi else 3)
    d.text((x0+34,y+h/2),label,font=fit(label,bb if hi else bm,40,x1-x0-70),fill=INK,anchor="lm")
def tap(d,x,y,t):
    q=(t*1.5)%1; r=32; rr=int(r+6+40*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=BLUE,width=max(2,int(9*(1-q))))
    d.ellipse((x-r,y-r,x+r,y+r),fill=(28,70,180,100),outline=BLUE,width=6)
def bar(d,back_="Notes",dots=True,hi=False,t=0):
    d.line([(52,84),(36,100),(52,116)],fill=NY,width=7,joint="curve")
    d.text((68,100),back_,font=bm(34),fill=NY,anchor="lm")
    if dots:
        d.ellipse((PW-112,68,PW-48,132),fill=PINK if hi else None,outline=PINK if hi else NY,width=5)
        for k in range(3): d.ellipse((PW-98+k*15,96,PW-90+k*15,104),fill=WHITE if hi else NY)
def clip(d,x,y,col):
    d.rounded_rectangle((x-13,y-30,x+13,y+30),13,outline=col,width=6)
    d.rounded_rectangle((x-4,y-16,x+9,y+20),6,outline=col,width=5)
def tools(d,hi=False,t=0):
    y=PH-90
    d.rounded_rectangle((60,y-52,PW-60,y+52),52,fill=WHITE,outline=LINE,width=3)
    for k,x in enumerate((150,270,390,510)):
        if k==1:
            if hi: d.ellipse((x-46,y-46,x+46,y+46),fill=(255,224,238),outline=PINK,width=6)
            clip(d,x,y,PINK if hi else NY)
        elif k==0: 
            for j in range(3):
                d.ellipse((x-26,y-22+j*20,x-18,y-14+j*20),fill=NY); d.line((x-8,y-18+j*20,x+26,y-18+j*20),fill=NY,width=5)
        elif k==2: d.line((x-20,y+20,x+18,y-18),fill=NY,width=10)
        else:
            d.rounded_rectangle((x-24,y-18,x+18,y+24),6,outline=NY,width=5); d.line((x-4,y+6,x+26,y-26),fill=NY,width=7)
def lines(d,y,n,w=PW):
    for k in range(n):
        d.rounded_rectangle((40,y+k*46,w-60-(k*73)%190,y+k*46+16),8,fill=(214,212,206))
def sheet(d,q,rows,hi,t,title=None):
    y=int(PH-ease(q/0.4)*(len(rows)*112+130))
    d.rounded_rectangle((0,y,PW,PH+60),44,fill=(236,235,230))
    d.rounded_rectangle((PW//2-45,y+16,PW//2+45,y+26),5,fill=GREY)
    for k,l in enumerate(rows): row(d,y+60+k*112,l,hi=(l==hi),t=t)
    if q>0.45: tap(d,PW-100,y+110+rows.index(hi)*112,t)

def screen(d,i,p,t):
    d.rectangle((0,0,PW,PH),fill=SCR)
    if i is None:
        d.text((40,160),"Notes",font=bb(70),fill=INK,anchor="lm")
        for k,l in enumerate(["Gift ideas","Wi-Fi at the cabin","Recipe: soup","Meeting at 3","Packing list"]):
            y=230+k*128
            d.rounded_rectangle((26,y,PW-26,y+112),24,fill=WHITE,outline=LINE,width=3)
            d.text((56,y+38),l,font=bb(38),fill=INK,anchor="lm")
            d.rounded_rectangle((56,y+72,420-(k*47)%130,y+86),7,fill=(214,212,206))
        return
    if i==0:
        # web page then share sheet
        d.rounded_rectangle((30,70,PW-30,134),32,fill=(232,231,226))
        d.text((PW//2,102),"recipes.example",font=bm(30),fill=GREY,anchor="mm")
        d.rounded_rectangle((40,170,PW-40,440),26,fill=(190,208,245))
        d.ellipse((230,215,430,415),fill=YEL,outline=INK,width=6)
        d.text((40,490),"Ten minute soup",font=bb(50),fill=INK,anchor="lm"); lines(d,540,6)
        if p<0.4:
            q=p/0.4
            x,y=PW-110,PH-100
            d.ellipse((x-60,y-60,x+60,y+60),fill=WHITE,outline=PINK,width=6)
            d.rounded_rectangle((x-26,y-8,x+26,y+36),8,outline=INK,width=6)
            d.line((x,y+10,x,y-38),fill=INK,width=6); d.line([(x-16,y-22),(x,y-38),(x+16,y-22)],fill=INK,width=6)
            if q>0.3: tap(d,x,y,t)
        elif p<0.74:
            sheet(d,(p-0.4)/0.34,["Copy","New Quick Note","Add Bookmark"],"New Quick Note",t)
        else:
            a=back((p-0.74)/0.16)
            y=int(PH-430*a)
            d.rounded_rectangle((60,y,PW-30,y+390),36,fill=(255,246,196),outline=INK,width=6)
            d.text((100,y+60),"Quick Note",font=bb(48),fill=INK,anchor="lm")
            d.text((100,y+140),"Ten minute soup",font=bm(40),fill=INK,anchor="lm")
            d.rounded_rectangle((100,y+190,PW-70,y+290),20,fill=WHITE,outline=LINE,width=3)
            d.text((130,y+240),"recipes.example",font=bm(34),fill=BLUE,anchor="lm")
        return
    if i==1:
        if p<0.64:
            bar(d); d.text((40,190),"Receipts",font=bb(56),fill=INK,anchor="lm"); lines(d,250,4); tools(d,True,t)
            if p<0.3:
                if p>0.08: tap(d,270,PH-90,t)
            else: sheet(d,(p-0.3)/0.34,["Scan Text","Scan Documents","Record Audio"],"Scan Documents",t)
        else:
            u=(p-0.64)/0.36
            d.rectangle((0,0,PW,PH),fill=(48,50,62))
            d.polygon([(130,150),(540,185),(520,730),(105,700)],fill=WHITE)
            d.text((320,250),"RECEIPT",font=bb(46),fill=INK,anchor="mm")
            for k in range(7):
                d.rounded_rectangle((170,320+k*50,430-(k*61)%130,336+k*50),8,fill=(188,188,194))
                d.rounded_rectangle((450,322+k*50,495,338+k*50),8,fill=(188,188,194))
            c=(255,200,0)
            d.polygon([(130,150),(540,185),(520,730),(105,700)],outline=c,width=12,fill=(255,214,40,int(70*(1-ease(u/0.5)))))
            for x,y in ((130,150),(540,185),(520,730),(105,700)): d.ellipse((x-20,y-20,x+20,y+20),fill=c)
            a=back((u-0.4)/0.35)
            if a>0.05:
                y=PH-150
                d.rounded_rectangle((PW//2-int(220*a),y-60,PW//2+int(220*a),y+60),60,fill=PINK)
                if a>0.8: d.text((PW//2,y),"Saved as PDF",font=bb(46),fill=WHITE,anchor="mm")
        return
    if i==2:
        bar(d); d.text((40,190),"Party budget",font=bb(54),fill=INK,anchor="lm")
        d.text((40,280),"Snacks for three",font=bm(42),fill=GREY,anchor="lm")
        s="48 × 3 ="; n=int(len(s)*min(1,p/0.4))
        f=bb(96); d.text((40,420),s[:n],font=f,fill=INK,anchor="lm")
        x=40+tw(s[:n],f)
        if n<len(s) or (int(t*2)%2==0 and p<0.5): d.rectangle((x+10,372,x+18,468),fill=NY)
        if 0.46<p<0.72:
            tap(d,40+tw(s,f)-26,420,t)
            d.rounded_rectangle((300,500,500,590),24,fill=INK); d.text((400,545),"Solve",font=bb(44),fill=WHITE,anchor="mm")
        if p>=0.72:
            a=back((p-0.72)/0.16)
            d.text((40+tw(s,f)+30,420),"144",font=bb(max(10,int(96*a))),fill=NY,anchor="lm")
        # keypad
        for k,c in enumerate("123456789×0="):
            x=40+(k%3)*196; y=620+(k//3)*72
            d.rounded_rectangle((x,y,x+184,y+62),16,fill=WHITE,outline=LINE,width=3)
            d.text((x+92,y+31),c,font=bm(38),fill=INK,anchor="mm")
        return
    if i==3:
        if p<0.74:
            bar(d,hi=True,t=t); d.text((40,190),"Gift ideas",font=bb(56),fill=INK,anchor="lm"); lines(d,250,7)
            if p<0.3:
                if p>0.08: tap(d,PW-80,100,t)
            else:
                q=(p-0.3)/0.44; a=ease(q/0.35)
                x0=int(PW-24-430*a); y0=160
                d.rounded_rectangle((x0,y0,PW-24,y0+int(380*a)+10),30,fill=(238,237,232),outline=INK,width=4)
                if a>0.95:
                    for k,l in enumerate(["Pin","Lock","Delete"]):
                        row(d,y0+20+k*118,l,hi=(l=="Lock"),t=t,x0=x0+16,x1=PW-40)
                    if q>0.5: tap(d,PW-110,y0+188,t)
        else:
            u=(p-0.74)/0.26; bar(d)
            cx=PW//2; cy=430; a=back(u/0.5)
            lift=int(40*(1-ease((u-0.2)/0.4)))
            d.arc((cx-80,cy-190-lift,cx+80,cy-10-lift),180,360,fill=BLUE,width=30)
            d.line((cx-65,cy-100-lift,cx-65,cy-40),fill=BLUE,width=30); d.line((cx+65,cy-100-lift,cx+65,cy-40-lift),fill=BLUE,width=30)
            s=int(135*max(0.1,a))
            d.rounded_rectangle((cx-s,cy-50,cx+s,cy+170),36,fill=PINK)
            d.ellipse((cx-26,cy+20,cx+26,cy+72),fill=WHITE); d.rectangle((cx-10,cy+60,cx+10,cy+120),fill=WHITE)
            d.text((cx,cy+260),"This note is locked",font=bb(48),fill=INK,anchor="mm")
            d.rounded_rectangle((cx-140,cy+310,cx+140,cy+400),45,fill=BLUE); d.text((cx,cy+355),"View Note",font=bb(40),fill=WHITE,anchor="mm")
        return
    # record + transcript
    if p<0.22:
        bar(d); d.text((40,190),"Ideas",font=bb(56),fill=INK,anchor="lm"); lines(d,250,3); tools(d,True,t); tap(d,270,PH-90,t)
    elif p<0.42:
        bar(d); d.text((40,190),"Ideas",font=bb(56),fill=INK,anchor="lm"); lines(d,250,3); tools(d,True,t)
        sheet(d,(p-0.22)/0.2,["Scan Documents","Record Audio"],"Record Audio",t)
    else:
        u=(p-0.42)/0.58
        d.text((PW//2,100),"New Recording",font=bb(42),fill=INK,anchor="mm")
        for k in range(30):
            h=12+abs(math.sin(k*0.9+t*9)*math.sin(k*0.37+t*3.1))*110
            x=45+k*19.5; d.rounded_rectangle((x,230-h/2,x+10,230+h/2),5,fill=PINK)
        d.rounded_rectangle((26,330,PW-26,700),28,fill=WHITE,outline=BLUE,width=5)
        d.text((56,372),"Transcription",font=bb(36),fill=BLUE,anchor="lm")
        words="Remember to book the table for Friday and bring the blue folder to class".split()
        shown=words[:int(len(words)*min(1,u/0.75))]
        f=bm(46); x,y=56,450
        for w_ in shown:
            if x+tw(w_,f)>PW-56: x=56; y+=64
            d.text((x,y),w_,font=f,fill=INK,anchor="lm"); x+=tw(w_+" ",f)
        r=64+6*math.sin(t*6)
        d.ellipse((PW//2-r,810-r,PW//2+r,810+r),outline=INK,width=7)
        d.rounded_rectangle((PW//2-30,780,PW//2+30,840),12,fill=PINK)

def phone(im,i,p,t,cx,cy,ang,scale=1.0):
    pad=50
    layer=Image.new("RGBA",(PW+2*pad,PH+2*pad),(0,0,0,0)); d=ImageDraw.Draw(layer,"RGBA")
    d.rounded_rectangle((pad-20+26,pad-20+30,pad+PW+20+26,pad+PH+20+30),100,fill=PINK+(255,))
    d.rounded_rectangle((pad-20,pad-20,pad+PW+20,pad+PH+20),100,fill=INK)
    scr=Image.new("RGB",(PW,PH),SCR); sd=ImageDraw.Draw(scr,"RGBA")
    screen(sd,i,p,t)
    sd.rounded_rectangle((PW//2-80,16,PW//2+80,54),19,fill=INK)
    mask=Image.new("L",(PW,PH),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,PW-1,PH-1),80,fill=255)
    layer.paste(scr,(pad,pad),mask)
    if scale!=1: layer=layer.resize((int(layer.width*scale),int(layer.height*scale)),Image.LANCZOS)
    layer=layer.rotate(ang,resample=Image.BICUBIC,expand=True)
    im.paste(layer,(int(cx-layer.width/2),int(cy-layer.height/2)),layer)

def tabs(d,cur,t):
    for k in range(5):
        x=40+k*202; on=k==cur
        y=34 if on else 58
        col=PINK if on else (BLUE if k<cur else (212,206,196))
        d.rounded_rectangle((x,y,x+190,140),26,fill=col)
        d.rectangle((x,112,x+190,140),fill=col)
        d.text((x+95,(y+128)//2),str(5-k),font=hd(60 if on else 44),fill=WHITE,anchor="mm")
    d.rectangle((0,134,W,148),fill=INK)

def header(d,it,lt):
    b=back((lt-0.08)/0.4)
    ox=int((1-b)*-300)
    riso(d,(150+ox,310),str(it["n"]),hd(300),main=BLUE,off=PINK,k=12)
    x=300+int((1-ease((lt-0.12)/0.35))*800)
    riso(d,(x,276),it["title"],fit(it["title"],hd,100,730),anchor="lm",main=INK,off=PINK,k=5)
    f=fit(it["sub"],bb,44,690); wd=tw(it["sub"],f)
    d.rectangle((x,352,x+wd+44,420),fill=BLUE)
    d.text((x+22,386),it["sub"],font=f,fill=WHITE,anchor="lm")

def path_block(im,it,lt,dur):
    d=ImageDraw.Draw(im,"RGBA"); n=len(it["path"])
    gap=96; y0=1448
    h=n*gap+30
    d.rounded_rectangle((60,y0+14,1040,y0+h+14),30,fill=BLUE)
    d.rounded_rectangle((44,y0,1024,y0+h),30,fill=WHITE,outline=INK,width=6)
    for k,step in enumerate(it["path"]):
        a=ease((lt-0.2-k*dur*0.13)/0.4)
        if a<=0: continue
        y=y0+63+k*gap; f=fit(step,bb,56,800)
        wd=tw(step,f)
        d.polygon([(168,y-34),(168+(wd+44)*a,y-40),(168+(wd+36)*a,y+34),(160,y+40)],fill=(YEL+(255,)) if k==n-1 else (255,170,208,255))
        d.ellipse((78,y-34,146,y+34),fill=INK)
        d.text((112,y),str(k+1),font=bb(38),fill=WHITE,anchor="mm")
        d.text((186,y),step,font=f,fill=INK,anchor="lm")
    if it["path"][-1]=="Lock" or it["path"][0]=="Attachments": pass

def roller(im,lt):
    if lt>=0.36: return im
    d=ImageDraw.Draw(im); q=lt/0.36
    for col,delay in ((PINK,0.0),(BLUE,0.18)):
        # band leaves downward, revealing the new scene
        top=int(-120+(H+260)*max(0,q-delay)/(1-0.18))
        if top<H:
            d.rectangle((0,max(0,top),W,H),fill=col) if col==PINK and q<0.18 else d.rectangle((0,top,W,top+520),fill=col)
            d.rounded_rectangle((-20,top-46,W+20,top+26),36,fill=INK)
    return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=bg(t); p=lt/dur
    side=1 if i%2==0 else -1
    dy=int((1-ease((lt-0.05)/0.45))*260)
    phone(im,i,p,t,540+side*14,932+dy+7*math.sin(t*1.5),side*2.6+0.4*math.sin(t*0.9),0.98)
    path_block(im,it,lt,dur)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,150),fill=PAPER_C); tabs(d,i,t); header(d,it,lt)
    return roller(im,lt)

def title_block(d,lt):
    a=1+0.16*(1-ease(lt/0.3))
    riso(d,(205,290),"5",hd(int(380*a)),main=PINK,off=BLUE,k=14)
    riso(d,(380,200),"iPhone",fit("iPhone",hd,150,640),anchor="lm",main=INK,off=PINK,k=8)
    riso(d,(380,365),"Notes",fit("Notes",hd,170,640),anchor="lm",main=BLUE,off=PINK,k=8)
    d.rectangle((380,452,800,530),fill=INK); d.text((590,491),"TRICKS",font=bb(60),fill=YEL,anchor="mm")

def hook_frame(lt,dur,t):
    im=bg(t)
    phone(im,None,0,t,540,1105+int(8*math.sin(t*2)),-3.5,0.95)
    d=ImageDraw.Draw(im)
    title_block(d,lt)
    b=back((lt-0.5)/0.4)
    if b>0.05:
        y=1600+int((1-b)*160)
        d.rounded_rectangle((86,y+16,1018,y+226),36,fill=BLUE)
        d.rounded_rectangle((70,y,1000,y+210),36,fill=YEL,outline=INK,width=8)
        d.text((535,y+68),"No. 1 types",font=hd(80),fill=INK,anchor="mm")
        d.text((535,y+152),"while you talk",font=hd(80),fill=INK,anchor="mm")
    return im

NAMES=["New Quick Note","Scan Documents","Sums with =","Lock a note","Live transcription"]
def outro_frame(lt,dur,t):
    im=bg(t); d=ImageDraw.Draw(im)
    riso(d,(540,150),"All five",hd(130),main=BLUE,off=PINK,k=9)
    for k,nm in enumerate(NAMES):
        a=ease((lt-0.1-k*0.08)/0.3)
        if a<=0: continue
        y=268+k*112; x=int((1-a)*1000)
        d.rounded_rectangle((90+x,y,990+x,y+94),22,fill=WHITE,outline=INK,width=5)
        d.rounded_rectangle((104+x,y+12,176+x,y+82),16,fill=PINK if k%2==0 else BLUE)
        d.text((140+x,y+47),str(5-k),font=bb(44),fill=WHITE,anchor="mm")
        d.text((204+x,y+47),nm,font=fit(nm,bb,46,760),fill=INK,anchor="lm")
    b=back((lt-0.45)/0.4)
    if b>0.05:
        y=902+int((1-b)*80)
        riso(d,(540,y),"Which one did you",hd(80),main=INK,off=PINK,k=5)
        riso(d,(540,y+98),"not know?",hd(80),main=INK,off=PINK,k=5)
        d.text((540,y+196),"Comment below",font=bb(60),fill=BLUE,anchor="mm")
    u=ease((lt-0.55)/0.35)
    if u>0:
        y=1200+int((1-u)*90)
        d.rounded_rectangle((56,y+16,1046,y+386),34,fill=PINK)
        d.rounded_rectangle((36,y,1026,y+370),34,fill=WHITE,outline=INK,width=9)
        d.text((531,y+90),"Full guide:",font=hd(96),fill=BLUE,anchor="mm")
        d.rectangle((90,y+164,972,y+176),fill=YEL)
        host,path=URL.split("/",1)
        d.text((531,y+234),host,font=fit(host,bb,68,920),fill=INK,anchor="mm")
        d.text((531,y+312),"/"+path,font=fit("/"+path,bb,68,920),fill=INK,anchor="mm")
    return roller(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.6)
    phone(im,4,0.97,1.3,540,1105,-3.5,0.95)
    d=ImageDraw.Draw(im); title_block(d,1)
    d.rounded_rectangle((86,1616,1018,1826),36,fill=BLUE)
    d.rounded_rectangle((70,1600,1000,1810),36,fill=YEL,outline=INK,width=8)
    d.text((535,1668),"Hidden in",font=hd(80),fill=INK,anchor="mm")
    d.text((535,1752),"plain sight",font=hd(80),fill=INK,anchor="mm")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    fr=[0.04,0.25,0.55,0.93]
    sh=Image.new("RGB",(360*7,640*4),WHITE)
    for k,(st,en) in enumerate(bounds):
        for j,q in enumerate(fr): sh.paste(frame(st+(en-st)*q).resize((360,640)),(360*k,640*j))
    sh.save(f"{O}/sheet.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
